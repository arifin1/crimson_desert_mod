"""Everything the desktop UI does with the game, kept free of any UI code so it
can be tested: read the values, work out the settings already in the game,
preview what a setting will produce, apply settings and revert.

Two kinds of values are read:
  * the values in the game right now, and
  * the original values, read from the backups the tool made before its
    first patch (or the game itself if it was never patched).

`apply_config` normally starts from the original files, so the game ends up
as "original + these settings". Without that, the patch rules (stack sizes
and durability only go up, cooldowns only go down) would stack on top of
whatever was applied before.
"""
from __future__ import annotations

import dataclasses
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional

from .backup import BackupStore
from .config import Config, config_to_dict, current_values as inventory_values
from .game import InventoryTable, find_inventory_tables
from .items import ItemRequest, current_values as item_values, find_item_tables, plan_items
from .patcher import Progress, apply, plan

import json

Log = Optional[Callable[[str], None]]
Values = Dict[str, Dict[str, float]]


@dataclass
class GameValues:
    """Inventory limits ({name: {"start", "max"}}) and item values
    ({name: {"stack"[, "durability"][, "cooldown_seconds"]}}), now and originally."""
    inventories: Dict[str, Dict[str, int]]
    original_inventories: Dict[str, Dict[str, int]]
    items: Values
    original_items: Values
    has_backups: bool


def original_tables(tables: List[InventoryTable], store: BackupStore,
                    cache: Optional[dict] = None) -> List[InventoryTable]:
    """The same tables, read from the backups where a matching backup exists."""
    cache = {} if cache is None else cache
    out = []
    for t in tables:
        body, header = t.body, t.header
        src = store.original(body.paz_path, cache)
        if src:
            body = dataclasses.replace(body, paz_path=src)
        src = store.original(header.paz_path, cache)
        if src:
            header = dataclasses.replace(header, paz_path=src)
        out.append(dataclasses.replace(t, body=body, header=header))
    return out


def read_values(game: Path, store: BackupStore) -> GameValues:
    """Read every inventory limit and item value, now and originally."""
    inv, items = find_inventory_tables(game), find_item_tables(game)
    cache: dict = {}
    orig_inv, orig_items = original_tables(inv, store, cache), original_tables(items, store, cache)
    has_backups = any(a.body != b.body or a.header != b.header
                      for a, b in zip(inv + items, orig_inv + orig_items))
    now_inv, now_items = inventory_values(inv), item_values(items)
    if not has_backups:
        return GameValues(now_inv, now_inv, now_items, now_items, False)
    return GameValues(now_inv, inventory_values(orig_inv), now_items, item_values(orig_items), True)


def _ms(seconds: float) -> int:
    return int(round(seconds * 1000))


def preview(name: str, original: Dict[str, float], req: ItemRequest) -> Dict[str, float]:
    """What `req` turns one item's original values into (the same rules as plan_items)."""
    key = name.lower()
    stacks = {k.lower(): v for k, v in req.stacks.items()}
    durs = {k.lower(): v for k, v in req.durabilities.items()}
    cools = {k.lower(): v for k, v in req.cooldowns.items()}
    out = dict(original)
    old = original['stack']
    if key in stacks:
        out['stack'] = stacks[key]
    elif req.stack_size is not None and 1 < old < req.stack_size:
        out['stack'] = req.stack_size
    if 'durability' in original and (req.durability is not None or key in durs):
        out['durability'] = durs.get(key, max(original['durability'], req.durability or 0))
    if 'cooldown_seconds' in original and (req.cooldown_seconds is not None or key in cools):
        old_ms = _ms(original['cooldown_seconds'])
        if key in cools:
            new = _ms(cools[key])
        else:
            new = min(old_ms, _ms(req.cooldown_seconds))
        if new != old_ms:
            out['cooldown_seconds'] = max(new, 1) / 1000
    return out


def _infer_field(field: str, setting: str, original: Values, now: Values):
    """Best (global value, per-item values) that reproduces `now[*][field]` from `original`."""
    changed = {n: v[field] for n, v in now.items()
               if n in original and field in v and field in original[n] and v[field] != original[n][field]}
    if not changed:
        return None, {}
    # Cost = number of settings needed. On a tie, a global value wins: it is
    # what the player most likely set, and it also covers items added later.
    best_global, best, best_cost = None, dict(changed), len(changed)
    for candidate, _ in Counter(changed.values()).most_common(3):
        if field == 'stack' and candidate < 2:
            continue
        req = ItemRequest(**{setting: candidate})
        overrides = {n: now[n][field] for n, o in original.items()
                     if n in now and field in o and preview(n, o, req)[field] != now[n][field]}
        if 1 + len(overrides) <= best_cost:
            best_global, best, best_cost = candidate, overrides, 1 + len(overrides)
    return best_global, best


def infer_config(values: GameValues) -> Config:
    """The settings that turn the original values into the values in the game now."""
    request = {}
    for name, now in values.inventories.items():
        if values.original_inventories.get(name, now) != now:
            request[name] = (now['start'], now['max'])
    o, n = values.original_items, values.items
    stack, stacks = _infer_field('stack', 'stack_size', o, n)
    dur, durs = _infer_field('durability', 'durability', o, n)
    cool, cools = _infer_field('cooldown_seconds', 'cooldown_seconds', o, n)
    return Config(request, ItemRequest(stack_size=stack, stacks=stacks, durability=dur, durabilities=durs,
                                       cooldown_seconds=cool, cooldowns=cools))


def save_config(config: Config, path: Path) -> None:
    """Write `config` as a JSON file that `crimson-bag apply` can read."""
    data = {'_comment': 'Made by the Crimson Desert Game Data Mod window. '
                        'It can also be applied with: crimson-bag apply <this file>'}
    data.update(config_to_dict(config))
    Path(path).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def _say(log: Log, lines: List[str], text: str) -> None:
    lines.append(text)
    if log:
        log(text)


def revert(game: Path, store: BackupStore, log: Log = None) -> List[str]:
    """Put every backed-up file back. Raises IOError if a backup is damaged."""
    lines: List[str] = []
    entries = store.entries()
    if not entries:
        _say(log, lines, 'No backups: the game files were never changed by this tool.')
        return lines
    for r in store.restore_all():
        if 'damaged' in r.status:
            raise IOError(f'{r.path}: {r.status}. Use Steam "Verify integrity of game files" instead.')
        _say(log, lines, f'{r.path}: {r.status}')
    return lines


def apply_config(game: Path, store: BackupStore, config: Config, from_original: bool = True,
                 progress: Progress = None, log: Log = None) -> List[str]:
    """Apply `config` to the game, backing files up first. Returns the log lines.

    With `from_original`, the original files are put back first, so values
    the config doesn't mention return to the game's own values."""
    lines: List[str] = []
    if from_original and store.entries():
        _say(log, lines, 'Starting from the original game files...')
        for line in revert(game, store):
            _say(log, lines, '  ' + line)
    changes = plan(find_inventory_tables(game), config.inventories) if config.inventories else []
    items = plan_items(find_item_tables(game), config.items) if not config.items.empty() else []
    for c in changes:
        for r in c.rows:
            if r.old != r.new:
                _say(log, lines, f'{c.table.location}/{c.table.name} {r.row.name}: start {r.old.start} -> '
                                 f'{r.new.start}, max {r.old.max} -> {r.new.max}')
    for s in items:
        if s.needed:
            _say(log, lines, f'{s.table.location}/{s.table.name}: {s.count("stack")} stack, '
                             f'{s.count("durability")} durability, {s.count("cooldown")} cooldown changes')
    everything = changes + items
    if not any(c.needed for c in everything):
        _say(log, lines, 'Nothing to change: the game already has these values.')
        return lines
    for paz in apply(everything, store, progress):
        _say(log, lines, f'Patched {paz}')
    _say(log, lines, 'Done. Start the game to use the new values.')
    return lines
