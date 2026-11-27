"""Item stack sizes in the `iteminfo` table (base and DLC copies).

An iteminfo record starts with the u32 item key; the u64 at +11 is the
maximum stack size. Values seen in 2.06: 1 (gear and other single items),
5, 10, 20, 50, 99, 100, 999, 10000, 100000 and 9e18 (money-like items).

`plan_stacks` raises every stackable item (stack above 1) that is below the
requested size. Single items stay single, and larger stacks are never
lowered.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .game import InventoryTable, decode_entry, find_inventory_tables, read_entry
from .lz4fit import fit_to_size
from .tables import Row

STEM = 'iteminfo'
STACK_OFFSET = 11
MAX_STACK = 2 ** 63 - 1


@dataclass
class StackChange:
    """Stack edits for one iteminfo table, re-encoded as one block."""
    table: InventoryTable
    changed: Dict[str, int]  # item name -> old stack size
    new_stored: bytes

    @property
    def needed(self) -> bool:
        return bool(self.changed)


def find_item_tables(game: Path) -> List[InventoryTable]:
    return find_inventory_tables(game, stem=STEM)


def read_stack(body: bytes, row: Row) -> int:
    if struct.unpack_from('<I', body, row.offset)[0] != row.key & 0xFFFFFFFF:
        raise ValueError(f'{row.name}: record does not start with its key; unknown table version')
    return struct.unpack_from('<Q', body, row.offset + STACK_OFFSET)[0]


def current_stacks(tables: List[InventoryTable]) -> Dict[str, int]:
    """Stack size per item name (DLC copies override the base, as in game)."""
    out: Dict[str, int] = {}
    for table in tables:
        body = decode_entry(table.body)
        for row in table.rows:
            out[row.name] = read_stack(body, row)
    return out


def plan_stacks(tables: List[InventoryTable], size: Optional[int] = None,
                per_item: Optional[Dict[str, int]] = None) -> List[StackChange]:
    """Plan stack changes in every item table.

    `size` raises every stackable item below it to it. `per_item` sets exact
    stack sizes by item name (case-insensitive) and wins over `size`.
    """
    if size is not None and not 2 <= size <= MAX_STACK:
        raise ValueError('stack size must be at least 2')
    exact = {name.lower(): n for name, n in (per_item or {}).items()}
    for name, n in exact.items():
        if not 1 <= n <= MAX_STACK:
            raise ValueError(f'{name}: stack size must be at least 1')
    known = {r.name.lower() for t in tables for r in t.rows}
    unknown = sorted(n for n in exact if n not in known)
    if unknown:
        raise ValueError(f'unknown item {", ".join(map(repr, unknown))} (see `crimson-bag dump --items`)')
    changes = []
    for table in tables:
        body = bytearray(decode_entry(table.body))
        changed = {}
        for row in table.rows:
            old = read_stack(body, row)
            new = exact.get(row.name.lower(), size if size is not None and 1 < old < size else old)
            if new != old:
                struct.pack_into('<Q', body, row.offset + STACK_OFFSET, new)
                changed[row.name] = old
        if not changed:
            stored = read_entry(table.body)
        elif table.body.compressed:
            stored = fit_to_size(bytes(body), table.body.stored_size)
        else:
            stored = bytes(body)
        changes.append(StackChange(table, changed, stored))
    return changes
