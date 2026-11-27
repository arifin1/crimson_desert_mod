"""JSON config of slot limits: read it into a patch request, or dump the game's values.

Format: inventory name -> {"start": N, "max": N}. Either field may be left
out to keep the game's value. Keys starting with "_" are ignored, so notes
can go in "_comment".

    {
      "_comment": "bag size = start + expansions bought, capped at max",
      "Character": {"start": 600, "max": 999},
      "CampWareHouse": {"max": 2000},
      "item_stack_size": 999
    }

"item_stack_size" raises every stackable item below it to that size, and
"item_stacks" sets exact sizes per item, e.g. {"Arrow": 5000} (see items.py).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .game import InventoryTable, decode_entry
from .patcher import Request
from .tables import LIMIT, read_limits


STACK_KEY = 'item_stack_size'
ITEMS_KEY = 'item_stacks'


@dataclass
class Config:
    inventories: Request
    item_stack_size: Optional[int] = None
    item_stacks: Dict[str, int] = field(default_factory=dict)


def load_request(path: Path) -> Request:
    """Read only the inventory part of a config file."""
    return load_config(path).inventories


def load_config(path: Path) -> Config:
    """Read a config file. Raises ValueError with a readable message if invalid."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as e:
        raise ValueError(f'{path}: not valid JSON ({e})') from None
    if not isinstance(data, dict):
        raise ValueError(f'{path}: expected an object of inventory names')
    request: Request = {}
    stack = data.pop(STACK_KEY, None)
    if stack is not None and (not isinstance(stack, int) or isinstance(stack, bool) or stack < 2):
        raise ValueError(f'{path}: {STACK_KEY} must be a whole number of at least 2')
    per_item = data.pop(ITEMS_KEY, None) or {}
    if not isinstance(per_item, dict):
        raise ValueError(f'{path}: {ITEMS_KEY} must be like {{"Arrow": 5000}}')
    for name, n in per_item.items():
        if not isinstance(n, int) or isinstance(n, bool) or n < 1:
            raise ValueError(f'{path}: {ITEMS_KEY}.{name} must be a whole number of at least 1')
    for name, value in data.items():
        if name.startswith('_'):
            continue
        if not isinstance(value, dict) or not set(value) <= {'start', 'max'} or not value:
            raise ValueError(f'{path}: {name!r} must be like {{"start": 600, "max": 999}}')
        for field, n in value.items():
            if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= LIMIT:
                raise ValueError(f'{path}: {name}.{field} must be a whole number from 1 to {LIMIT}')
        request[name] = (value.get('start'), value.get('max'))
    if not request and stack is None and not per_item:
        raise ValueError(f'{path}: nothing to change')
    return Config(request, stack, per_item)


def current_values(tables: List[InventoryTable]) -> Dict[str, Dict[str, int]]:
    """The game's current limits per inventory name (DLC copies override the base)."""
    out: Dict[str, Dict[str, int]] = {}
    for table in tables:  # base tables come first, so DLC values win, as in game
        body = decode_entry(table.body)
        for row in table.rows:
            lim = read_limits(body, row)
            out[row.name] = {'start': lim.start, 'max': lim.max}
    return out


def dump(tables: List[InventoryTable], path: Path, item_stacks: Optional[Dict[str, int]] = None) -> None:
    """Write the game's current values as an editable config file.

    `item_stacks` (item name -> stack size) is added under "item_stacks"
    when given."""
    data = {'_comment': 'Slot limits per inventory. In game: size = start + expansions bought, capped at max. '
                        'Remove entries you do not want to change, then run: crimson-bag apply <this file>'}
    data.update(current_values(tables))
    if item_stacks is not None:
        data[ITEMS_KEY] = item_stacks
    Path(path).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
