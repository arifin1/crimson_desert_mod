"""Reader for Crimson Desert .pamt archive indexes (game version 2.06 layout).

A group folder (e.g. `0008`) holds one `0.pamt` index and the `N.paz`
archives it describes. Layout as reverse-engineered for 2.06:

    u32 self checksum (PaChecksum of everything from byte 12)
    u32 paz count, u32 unknown
    per paz: u32 index, u32 PaChecksum of the .paz, u32 size
    u32 size + folder name tree
    u32 size + file name tree
    u32 count + folder records (u32 hash, u32 folder ref, u32 first file, u32 file count)
    u32 count + file records (u32 name ref, u32 offset, u32 stored size, u32 size, u32 flags)
    u32 size + NUL-separated extension table

Name tree entries are: LEB128 distance back to the parent entry (0 = root),
u8 length, name bytes. A full name is the parent chain joined together.
File flags: byte 0 = paz index, byte 2 low nibble 2 = LZ4, high nibble 3 =
encrypted, byte 3 = index into the extension table.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple


@dataclass(frozen=True)
class PazInfo:
    index: int
    checksum: int
    size: int


@dataclass(frozen=True)
class Entry:
    path: str
    paz_path: Path
    offset: int
    stored_size: int
    size: int
    lz4: bool
    encrypted: bool

    @property
    def compressed(self) -> bool:
        return self.lz4 and self.stored_size != self.size


@dataclass
class Pamt:
    group_dir: Path
    paz: List[PazInfo]
    entries: List[Entry]

    def find(self, path: str) -> Optional[Entry]:
        return next((e for e in self.entries if e.path == path), None)

    def gaps(self, paz_path: Path) -> List[Tuple[int, int]]:
        """Byte ranges of `paz_path` that no entry uses, as (offset, length)."""
        spans = sorted((e.offset, e.offset + e.stored_size) for e in self.entries if e.paz_path == paz_path)
        out, pos = [], 0
        for start, end in spans:
            if start > pos:
                out.append((pos, start - pos))
            pos = max(pos, end)
        size = Path(paz_path).stat().st_size
        if size > pos:
            out.append((pos, size - pos))
        return out


def _varint(buf: bytes, off: int) -> Tuple[int, int]:
    value = shift = 0
    while True:
        b = buf[off]; off += 1
        value |= (b & 0x7F) << shift
        shift += 7
        if not b & 0x80:
            return value, off


def _tree(data: bytes, off: int, size: int) -> Dict[int, Tuple[Optional[int], str]]:
    start, end, nodes = off, off + size, {}
    while off < end:
        rel = off - start
        back, off = _varint(data, off)
        n = data[off]; off += 1
        nodes[rel] = (rel - back if back else None, data[off:off + n].decode('utf-8', 'replace'))
        off += n
    return nodes


def _name(nodes, ref) -> str:
    parts = []
    while ref is not None and ref in nodes and len(parts) < 256:
        parent, name = nodes[ref]
        parts.append(name)
        ref = parent
    return ''.join(reversed(parts))


def read_pamt(group_dir: Path) -> Pamt:
    """Parse `<group_dir>/0.pamt`."""
    group_dir = Path(group_dir)
    data = (group_dir / '0.pamt').read_bytes()
    paz_count = struct.unpack_from('<I', data, 4)[0]
    paz = [PazInfo(*struct.unpack_from('<III', data, 12 + 12 * i)) for i in range(paz_count)]
    off = 12 + 12 * paz_count

    size = struct.unpack_from('<I', data, off)[0]; off += 4
    folders = _tree(data, off, size); off += size
    size = struct.unpack_from('<I', data, off)[0]; off += 4
    names = _tree(data, off, size); off += size

    count = struct.unpack_from('<I', data, off)[0]; off += 4
    folder_of: Dict[int, str] = {}
    for i in range(count):
        _, ref, first, n = struct.unpack_from('<IIII', data, off + 16 * i)
        folder = _name(folders, ref)
        for k in range(first, first + n):
            folder_of[k] = folder
    off += 16 * count

    count = struct.unpack_from('<I', data, off)[0]; off += 4
    records = [struct.unpack_from('<IIIII', data, off + 20 * i) for i in range(count)]
    off += 20 * count
    size = struct.unpack_from('<I', data, off)[0]
    exts = [e.decode('utf-8', 'replace') for e in data[off + 4:off + 4 + size].split(b'\0')]

    entries = []
    for i, (ref, offset, stored, orig, flags) in enumerate(records):
        ext_i = flags >> 24
        name = _name(names, ref) + (exts[ext_i] if ext_i < len(exts) else f'.ext{ext_i}')
        entries.append(Entry(
            path=f"{folder_of.get(i, '')}/{name}",
            paz_path=group_dir / f'{flags & 0xFF}.paz',
            offset=offset, stored_size=stored, size=orig,
            lz4=((flags >> 16) & 0x0F) == 2,
            encrypted=((flags >> 20) & 0x0F) == 3,
        ))
    return Pamt(group_dir, paz, entries)
