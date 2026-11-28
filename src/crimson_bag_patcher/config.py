"""JSON config: read it into patch requests, or dump the game's current values.

Inventory entries are `name -> {"start": N, "max": N}` (either field may be
left out to keep the game's value). Item settings use these keys:

    item_stack_size        raise every stackable item below N to N
    item_stacks            exact stack size per item, e.g. {"Arrow": 5000}
    item_durability        raise every gear durability below N to N
    item_durabilities      exact durability per item
    item_cooldown_seconds  lower every item cooldown above N seconds to N
    item_cooldowns         exact cooldown in seconds per item

Keys starting with "_" are ignored, so notes can go in "_comment".

    {
      "Character": {"start": 600, "max": 999},
      "item_stack_size": 999,
      "item_durability": 1000,
      "item_cooldown_seconds": 1
    }
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .game import InventoryTable, decode_entry
from .items import ItemRequest
from .patcher import Request
from .tables import LIMIT, read_limits

STACK_KEY = 'item_stack_size'
ITEMS_KEY = 'item_stacks'
DURABILITY_KEY = 'item_durability'
DURABILITIES_KEY = 'item_durabilities'
COOLDOWN_KEY = 'item_cooldown_seconds'
COOLDOWNS_KEY = 'item_cooldowns'


@dataclass
class Config:
    inventories: Request
    items: ItemRequest = field(default_factory=ItemRequest)

    # Shortcuts kept for callers of the first version.
    @property
    def item_stack_size(self) -> Optional[int]:
        return self.items.stack_size

    @property
    def item_stacks(self) -> Dict[str, int]:
        return self.items.stacks


def _whole(path, key, value, low):
    if not isinstance(value, int) or isinstance(value, bool) or value < low:
        raise ValueError(f'{path}: {key} must be a whole number of at least {low}')
    return value


def _seconds(path, key, value):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise ValueError(f'{path}: {key} must be a number of seconds (0 or more)')
    return float(value)


def _per_item(path, data, key, check):
    value = data.pop(key, None) or {}
    if not isinstance(value, dict):
        raise ValueError(f'{path}: {key} must be like {{"Arrow": 5000}}')
    return {name: check(path, f'{key}.{name}', v) for name, v in value.items()}


def load_request(path: Path) -> Request:
    """Read only the inventory part of a config file."""
    return load_config(path).inventories


def load_config(path: Path) -> Config:
    """Read a config file. Raises ValueError with a readable message if invalid."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as e:
        raise ValueError(f'{path}: not valid JSON ({e})') from None
    return parse_config(data, path)


def parse_config(data, source='config', allow_empty: bool = False) -> Config:
    """Turn a decoded JSON object into a Config. `source` names it in error messages.

    An empty config is an error unless `allow_empty` (the UI starts from one)."""
    path = source
    if not isinstance(data, dict):
        raise ValueError(f'{path}: expected a JSON object')
    data = dict(data)

    items = ItemRequest()
    if data.get(STACK_KEY) is not None:
        items.stack_size = _whole(path, STACK_KEY, data.pop(STACK_KEY), 2)
    if data.get(DURABILITY_KEY) is not None:
        items.durability = _whole(path, DURABILITY_KEY, data.pop(DURABILITY_KEY), 1)
    if data.get(COOLDOWN_KEY) is not None:
        items.cooldown_seconds = _seconds(path, COOLDOWN_KEY, data.pop(COOLDOWN_KEY))
    items.stacks = _per_item(path, data, ITEMS_KEY, lambda p, k, v: _whole(p, k, v, 1))
    items.durabilities = _per_item(path, data, DURABILITIES_KEY, lambda p, k, v: _whole(p, k, v, 1))
    items.cooldowns = _per_item(path, data, COOLDOWNS_KEY, _seconds)
    for key in (STACK_KEY, DURABILITY_KEY, COOLDOWN_KEY):
        data.pop(key, None)  # explicit nulls

    request: Request = {}
    for name, value in data.items():
        if name.startswith('_'):
            continue
        if not isinstance(value, dict) or not set(value) <= {'start', 'max'} or not value:
            raise ValueError(f'{path}: {name!r} must be like {{"start": 600, "max": 999}}')
        for fname, n in value.items():
            if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= LIMIT:
                raise ValueError(f'{path}: {name}.{fname} must be a whole number from 1 to {LIMIT}')
        request[name] = (value.get('start'), value.get('max'))
    if not request and items.empty() and not allow_empty:
        raise ValueError(f'{path}: nothing to change')
    return Config(request, items)


def config_to_dict(config: Config) -> dict:
    """The JSON form of a config, as `parse_config` reads it. Unset values are left out."""
    data: dict = {}
    for name, (start, mx) in config.inventories.items():
        entry = {}
        if start is not None:
            entry['start'] = start
        if mx is not None:
            entry['max'] = mx
        if entry:
            data[name] = entry
    it = config.items
    for key, value in ((STACK_KEY, it.stack_size), (ITEMS_KEY, it.stacks),
                       (DURABILITY_KEY, it.durability), (DURABILITIES_KEY, it.durabilities),
                       (COOLDOWN_KEY, it.cooldown_seconds), (COOLDOWNS_KEY, it.cooldowns)):
        if value is not None and value != {}:
            if key in (COOLDOWN_KEY, COOLDOWNS_KEY):  # 1.0 -> 1 keeps the file tidy
                value = _tidy(value)
            data[key] = value
    return data


def _tidy(value):
    if isinstance(value, dict):
        return {k: _tidy(v) for k, v in value.items()}
    return int(value) if float(value).is_integer() else value


def current_values(tables: List[InventoryTable]) -> Dict[str, Dict[str, int]]:
    """The game's current limits per inventory name (DLC copies override the base)."""
    out: Dict[str, Dict[str, int]] = {}
    for table in tables:  # base tables come first, so DLC values win, as in game
        body = decode_entry(table.body)
        for row in table.rows:
            lim = read_limits(body, row)
            out[row.name] = {'start': lim.start, 'max': lim.max}
    return out


def dump(tables: List[InventoryTable], path: Path, item_values: Optional[Dict[str, Dict[str, float]]] = None) -> None:
    """Write the game's current values as an editable config file.

    `item_values` (item name -> {"stack", "durability", "cooldown_seconds"},
    from items.current_values) adds the per-item maps when given. A plain
    {name: stack} map is accepted too."""
    data: dict = {'_comment': 'Inventory slot limits (size = start + expansions bought, capped at max) and item values. '
                              'Remove entries you do not want to change, then run: crimson-bag apply <this file>'}
    data.update(current_values(tables))
    if item_values is not None:
        stacks, durs, cools = {}, {}, {}
        for name, v in item_values.items():
            if not isinstance(v, dict):
                v = {'stack': v}
            stacks[name] = v['stack']
            if 'durability' in v:
                durs[name] = v['durability']
            if 'cooldown_seconds' in v:
                cools[name] = v['cooldown_seconds']
        data[ITEMS_KEY] = stacks
        data[DURABILITIES_KEY] = durs
        data[COOLDOWNS_KEY] = cools
    Path(path).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
