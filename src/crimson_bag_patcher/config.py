"""JSON config of slot limits: read it into a patch request, or dump the game's values.

Format: inventory name -> {"start": N, "max": N}. Either field may be left
out to keep the game's value. Keys starting with "_" are ignored, so notes
can go in "_comment".

    {
      "_comment": "bag size = start + expansions bought, capped at max",
      "Character": {"start": 600, "max": 999},
      "CampWareHouse": {"max": 2000}
    }
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from .game import InventoryTable, decode_entry
from .patcher import Request
from .tables import LIMIT, read_limits


def load_request(path: Path) -> Request:
    """Read a config file. Raises ValueError with a readable message if invalid."""
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as e:
        raise ValueError(f'{path}: not valid JSON ({e})') from None
    if not isinstance(data, dict):
        raise ValueError(f'{path}: expected an object of inventory names')
    request: Request = {}
    for name, value in data.items():
        if name.startswith('_'):
            continue
        if not isinstance(value, dict) or not set(value) <= {'start', 'max'} or not value:
            raise ValueError(f'{path}: {name!r} must be like {{"start": 600, "max": 999}}')
        for field, n in value.items():
            if not isinstance(n, int) or isinstance(n, bool) or not 1 <= n <= LIMIT:
                raise ValueError(f'{path}: {name}.{field} must be a whole number from 1 to {LIMIT}')
        request[name] = (value.get('start'), value.get('max'))
    if not request:
        raise ValueError(f'{path}: no inventories listed')
    return request


def current_values(tables: List[InventoryTable]) -> Dict[str, Dict[str, int]]:
    """The game's current limits per inventory name (DLC copies override the base)."""
    out: Dict[str, Dict[str, int]] = {}
    for table in tables:  # base tables come first, so DLC values win, as in game
        body = decode_entry(table.body)
        for row in table.rows:
            lim = read_limits(body, row)
            out[row.name] = {'start': lim.start, 'max': lim.max}
    return out


def dump(tables: List[InventoryTable], path: Path) -> None:
    """Write the game's current limits as an editable config file."""
    data = {'_comment': 'Slot limits per inventory. In game: size = start + expansions bought, capped at max. '
                        'Remove inventories you do not want to change, then run: crimson-bag apply <this file>'}
    data.update(current_values(tables))
    Path(path).write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
