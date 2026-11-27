"""The inventory static-info table: names, slot starts and slot caps.

Tables come in pairs. `<name>.staticinfoheader` lists the rows (key, name,
offset and size of the record in the body) and `<name>.staticinfobody` holds
the records. Header layout: a row count (u16, or u32 in some tables), then
per row: key (4, 2, 1 or 8 bytes), u32 name length, name, u32 offset, u32
size. The width is found by trying each until the header is consumed exactly.

In an inventory record, the first u16 is the inventory key, the u16 at +11
is the starting slot count and the u16 at +17 is the maximum slot count.
In game, size = start + expansions bought (stored in the save), capped at max.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from typing import List

START_OFFSET = 11
MAX_OFFSET = 17
LIMIT = 0xFFFF


@dataclass(frozen=True)
class Row:
    key: int
    name: str
    offset: int
    size: int


@dataclass(frozen=True)
class SlotLimits:
    start: int
    max: int


def parse_header(data: bytes) -> List[Row]:
    """Parse a .staticinfoheader. Raises ValueError if the layout is unknown."""
    for count_size, fmt in ((2, '<H'), (4, '<I')):
        if len(data) < count_size:
            continue
        count = struct.unpack_from(fmt, data, 0)[0]
        for key_size in (4, 2, 1, 8):
            off, rows = count_size, []
            try:
                for _ in range(count):
                    key = int.from_bytes(data[off:off + key_size], 'little')
                    n = struct.unpack_from('<I', data, off + key_size)[0]
                    if n > 4096:
                        raise ValueError
                    name = data[off + key_size + 4:off + key_size + 4 + n].decode('utf-8')
                    off += key_size + 4 + n
                    o, s = struct.unpack_from('<II', data, off)
                    off += 8
                    rows.append(Row(key, name, o, s))
            except (struct.error, ValueError, UnicodeDecodeError):
                continue
            if off == len(data):
                return rows
    raise ValueError('unrecognised table header layout')


def _check(body: bytes, row: Row) -> None:
    if row.offset + MAX_OFFSET + 2 > len(body) or row.size < MAX_OFFSET + 2:
        raise ValueError(f'{row.name}: record out of range')
    if struct.unpack_from('<H', body, row.offset)[0] != row.key & 0xFFFF:
        raise ValueError(f'{row.name}: record does not start with its key; unknown table version')


def read_limits(body: bytes, row: Row) -> SlotLimits:
    """Read the start and max slot counts of one inventory row."""
    _check(body, row)
    return SlotLimits(struct.unpack_from('<H', body, row.offset + START_OFFSET)[0],
                      struct.unpack_from('<H', body, row.offset + MAX_OFFSET)[0])


def write_limits(body: bytearray, row: Row, limits: SlotLimits) -> None:
    """Write new start and max slot counts into `body` in place."""
    _check(body, row)
    for value in (limits.start, limits.max):
        if not 1 <= value <= LIMIT:
            raise ValueError(f'slot counts must be between 1 and {LIMIT}')
    if limits.start > limits.max:
        raise ValueError('start cannot be larger than max')
    struct.pack_into('<H', body, row.offset + START_OFFSET, limits.start)
    struct.pack_into('<H', body, row.offset + MAX_OFFSET, limits.max)
