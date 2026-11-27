"""Item values in the `iteminfo` table (base and DLC copies): stack size,
gear durability and item cooldowns.

Item records vary in length, so only the stack size sits at a fixed offset.
The other two fields are found by the structure around them, which was
checked to match exactly once per item in game version 2.06:

* Stack size: u64 at +11 (right after the u32 key, u32 index and 3 flag bytes).
  Values seen: 1 (gear and single items), 5-100, 999, 10000+, 9e18 (money).
* Durability (`maxEndurance`): u8 1, u16 durability, u64 40000 or 40001,
  2 zero bytes, then the repair list (u32 count, then 12-byte entries
  starting with an item key). Only gear has it: weapons 100, plate armor 40,
  fabric armor 25, shields and tools 50.
* Cooldown (`cooltime`): u8 1, then the same u64 three times (milliseconds),
  2 zero bytes, then a u32 list count of 1-64. Only items with a cooldown
  carry a non-zero value (food 1 s, some accessories 30 min, ...).

Rules: a stack size or durability is only ever raised, a cooldown only ever
lowered, unless an exact per-item value is given.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .game import InventoryTable, decode_entry, find_inventory_tables, read_entry
from .lz4fit import fit_to_size
from .tables import Row

STEM = 'iteminfo'
STACK_OFFSET = 11
MAX_STACK = 2 ** 63 - 1
MAX_DURABILITY = 0xFFFF
MAX_COOLDOWN_MS = 2 ** 63 - 1

_DURABILITY = re.compile(rb'\x01(..)([\x40\x41]\x9c\x00{6})\x00\x00([\x00-\x06])\x00\x00\x00', re.S)
_COOLDOWN = re.compile(rb'\x01((?!\x00{8}).{8})\1\1\x00\x00(....)', re.S)


@dataclass
class ItemRequest:
    """What to change. Sizes in item counts, durability in points, cooldowns in seconds."""
    stack_size: Optional[int] = None
    stacks: Dict[str, int] = field(default_factory=dict)
    durability: Optional[int] = None
    durabilities: Dict[str, int] = field(default_factory=dict)
    cooldown_seconds: Optional[float] = None
    cooldowns: Dict[str, float] = field(default_factory=dict)

    def empty(self) -> bool:
        return (self.stack_size is None and self.durability is None and self.cooldown_seconds is None
                and not self.stacks and not self.durabilities and not self.cooldowns)


@dataclass
class ItemChange:
    """Edits for one iteminfo table, re-encoded as one block."""
    table: InventoryTable
    changed: Dict[str, List[str]]  # item name -> descriptions of what changed
    new_stored: bytes

    @property
    def needed(self) -> bool:
        return bool(self.changed)

    def count(self, what: str) -> int:
        return sum(1 for d in self.changed.values() for x in d if x.startswith(what))


#: Backwards-compatible name.
StackChange = ItemChange


def find_item_tables(game: Path) -> List[InventoryTable]:
    return find_inventory_tables(game, stem=STEM)


def _record(body: bytes, row: Row) -> bytes:
    if struct.unpack_from('<I', body, row.offset)[0] != row.key & 0xFFFFFFFF:
        raise ValueError(f'{row.name}: record does not start with its key; unknown table version')
    return body[row.offset:row.offset + row.size]


def read_stack(body: bytes, row: Row) -> int:
    _record(body, row)
    return struct.unpack_from('<Q', body, row.offset + STACK_OFFSET)[0]


def durability_offset(body: bytes, row: Row) -> Optional[int]:
    """Absolute offset of the u16 durability, or None if the item has none."""
    rec = _record(body, row)
    hits = []
    for m in _DURABILITY.finditer(rec):
        count, entries = m.group(3)[0], m.end()
        if all(entries + 12 * i + 4 <= len(rec) and rec[entries + 12 * i + 2:entries + 12 * i + 4] == b'\x0f\x00'
               for i in range(count)):
            hits.append(m.start() + 1)
    return row.offset + hits[0] if len(hits) == 1 else None


def cooldown_offset(body: bytes, row: Row) -> Optional[int]:
    """Absolute offset of the first of the three u64 cooldowns (ms), or None."""
    rec = _record(body, row)
    hits = [m.start() + 1 for m in _COOLDOWN.finditer(rec) if 1 <= struct.unpack('<I', m.group(2))[0] <= 64]
    return row.offset + hits[0] if len(hits) == 1 else None


def read_durability(body: bytes, row: Row) -> Optional[int]:
    off = durability_offset(body, row)
    return None if off is None else struct.unpack_from('<H', body, off)[0]


def read_cooldown_ms(body: bytes, row: Row) -> Optional[int]:
    off = cooldown_offset(body, row)
    return None if off is None else struct.unpack_from('<Q', body, off)[0]


def current_stacks(tables: List[InventoryTable]) -> Dict[str, int]:
    """Stack size per item name (DLC copies override the base, as in game)."""
    out: Dict[str, int] = {}
    for table in tables:
        body = decode_entry(table.body)
        for row in table.rows:
            out[row.name] = read_stack(body, row)
    return out


def current_values(tables: List[InventoryTable]) -> Dict[str, Dict[str, float]]:
    """Per item: stack, plus durability and cooldown seconds where the item has them."""
    out: Dict[str, Dict[str, float]] = {}
    for table in tables:
        body = decode_entry(table.body)
        for row in table.rows:
            v: Dict[str, float] = {'stack': read_stack(body, row)}
            d = read_durability(body, row)
            if d is not None:
                v['durability'] = d
            c = read_cooldown_ms(body, row)
            if c is not None:
                v['cooldown_seconds'] = c / 1000
            out[row.name] = v
    return out


def _check_names(tables, *maps) -> None:
    known = {r.name.lower() for t in tables for r in t.rows}
    unknown = sorted({n for m in maps for n in m if n.lower() not in known})
    if unknown:
        raise ValueError(f'unknown item {", ".join(map(repr, unknown))} (see `crimson-bag dump --items`)')


def _ms(seconds: float) -> int:
    return int(round(seconds * 1000))


def plan_items(tables: List[InventoryTable], req: ItemRequest) -> List[ItemChange]:
    """Plan item changes in every item table."""
    if req.stack_size is not None and not 2 <= req.stack_size <= MAX_STACK:
        raise ValueError('stack size must be at least 2')
    if req.durability is not None and not 1 <= req.durability <= MAX_DURABILITY:
        raise ValueError(f'durability must be between 1 and {MAX_DURABILITY}')
    if req.cooldown_seconds is not None and req.cooldown_seconds < 0:
        raise ValueError('cooldown cannot be negative')
    for name, n in req.stacks.items():
        if not 1 <= n <= MAX_STACK:
            raise ValueError(f'{name}: stack size must be at least 1')
    for name, n in req.durabilities.items():
        if not 1 <= n <= MAX_DURABILITY:
            raise ValueError(f'{name}: durability must be between 1 and {MAX_DURABILITY}')
    for name, s in req.cooldowns.items():
        if s < 0:
            raise ValueError(f'{name}: cooldown cannot be negative')
    _check_names(tables, req.stacks, req.durabilities, req.cooldowns)
    stacks = {k.lower(): v for k, v in req.stacks.items()}
    durs = {k.lower(): v for k, v in req.durabilities.items()}
    cools = {k.lower(): _ms(v) for k, v in req.cooldowns.items()}
    cap_ms = None if req.cooldown_seconds is None else _ms(req.cooldown_seconds)

    changes = []
    for table in tables:
        body = bytearray(decode_entry(table.body))
        changed: Dict[str, List[str]] = {}
        for row in table.rows:
            key, notes = row.name.lower(), []
            old = read_stack(body, row)
            new = stacks.get(key, req.stack_size if req.stack_size is not None and 1 < old < req.stack_size else old)
            if new != old:
                struct.pack_into('<Q', body, row.offset + STACK_OFFSET, new)
                notes.append(f'stack {old} -> {new}')
            if req.durability is not None or key in durs:
                off = durability_offset(body, row)
                if off is None and key in durs:
                    raise ValueError(f'{row.name} has no durability')
                if off is not None:
                    old = struct.unpack_from('<H', body, off)[0]
                    new = durs.get(key, max(old, req.durability or 0))
                    if new != old:
                        struct.pack_into('<H', body, off, new)
                        notes.append(f'durability {old} -> {new}')
            if cap_ms is not None or key in cools:
                off = cooldown_offset(body, row)
                if off is None and key in cools:
                    raise ValueError(f'{row.name} has no cooldown')
                if off is not None:
                    old = struct.unpack_from('<Q', body, off)[0]
                    new = cools.get(key, min(old, cap_ms) if cap_ms is not None else old)
                    if new != old:
                        # The three copies always hold the same value; keep it that way.
                        # Zero would make the field unrecognisable to the locator, so use 1 ms.
                        new = max(new, 1)
                        struct.pack_into('<QQQ', body, off, new, new, new)
                        notes.append(f'cooldown {old / 1000:g}s -> {new / 1000:g}s')
            if notes:
                changed[row.name] = notes
        if not changed:
            stored = read_entry(table.body)
        elif table.body.compressed:
            stored = fit_to_size(bytes(body), table.body.stored_size)
        else:
            stored = bytes(body)
        changes.append(ItemChange(table, changed, stored))
    return changes


def plan_stacks(tables: List[InventoryTable], size: Optional[int] = None,
                per_item: Optional[Dict[str, int]] = None) -> List[ItemChange]:
    """Stack sizes only; see `plan_items`."""
    return plan_items(tables, ItemRequest(stack_size=size, stacks=dict(per_item or {})))
