"""Builds a tiny fake game install (groups with 0.pamt + 0.paz) for tests."""
from __future__ import annotations

import random
import struct
from pathlib import Path
from typing import List, Tuple

import lz4.block

from crimson_bag_patcher.checksum import pa_checksum

TABLE_DIR = 'gamedata/binarystaticinfo__/bin'
EXTS = ['.staticinfobody', '.staticinfoheader', '.bin']


def build_inventory(rows: List[Tuple[int, str, int, int]]) -> Tuple[bytes, bytes]:
    """Return (header, body) for rows of (key, name, start, max)."""
    body, header = bytearray(), bytearray(struct.pack('<H', len(rows)))
    for key, name, start, mx in rows:
        rec = bytearray(struct.pack('<H', key)) + bytes([1, 0, 0, 0, 0, 0, 1, 1, 1])
        rec += struct.pack('<H', start) + bytes([0xD0, 0x90, 0x36, 0x28]) + struct.pack('<H', mx)
        # Partly repetitive, partly varied, like the real records.
        varied = random.Random(key).randbytes(300)
        rec += varied + (b'filler-' + name.encode()) * 10 + varied[:150] + bytes(range(256))
        header += struct.pack('<II', key, len(name)) + name.encode() + struct.pack('<II', len(body), len(rec))
        body += rec
    return bytes(header), bytes(body)


def build_items(rows) -> Tuple[bytes, bytes]:
    """Return (header, body) for iteminfo rows of
    (key, name, stack size[, durability or None[, cooldown ms]])."""
    body, header = bytearray(), bytearray(struct.pack('<H', len(rows)))
    for i, row in enumerate(rows):
        key, name, stack = row[:3]
        durability = row[3] if len(row) > 3 else None
        cooldown = row[4] if len(row) > 4 else 0
        rec = bytearray(struct.pack('<II', key, i)) + b'\x00\xff\xff' + struct.pack('<Q', stack)
        varied = random.Random(key).randbytes(200)
        rec += varied + (b'item-' + name.encode()) * 10
        if durability is not None:  # same layout as the real maxEndurance block + repair list
            rec += b'\x01' + struct.pack('<HQ', durability, 40000) + b'\0\0' + struct.pack('<I', 1)
            rec += struct.pack('<IQ', 0x0F4242, 2000) + bytes(9)
        rec += b'\x01' + struct.pack('<QQQ', cooldown, cooldown, cooldown) + b'\0\0'
        rec += struct.pack('<IHH', 2, 0x46F7, 0x476C) + bytes(4)
        rec += varied[:100]
        header += struct.pack('<II', key, len(name)) + name.encode() + struct.pack('<II', len(body), len(rec))
        body += rec
    return bytes(header), bytes(body)


def _tree(names: List[str]) -> Tuple[bytes, List[int]]:
    out, refs = bytearray(), []
    for n in names:
        refs.append(len(out))
        out += b'\x00' + bytes([len(n)]) + n.encode()
    return bytes(out), refs


def build_group(group: Path, files: List[Tuple[str, str, int, bytes]], gap: int = 48) -> None:
    """Write 0.paz and 0.pamt. files: (folder, stem, ext index, contents).

    Every entry is LZ4-compressed and followed by `gap` zero bytes."""
    group.mkdir(parents=True, exist_ok=True)
    paz = bytearray()
    records = []
    for i, (_, _, ext, data) in enumerate(files):
        stored = lz4.block.compress(data, store_size=False)
        records.append((len(paz), len(stored), len(data), ext))
        paz += stored
        paz += bytes(-len(paz) % 16 + gap)
    paz += b'\x01' * 16  # a non-zero tail so the end of file is not padding
    (group / '0.paz').write_bytes(paz)

    folders = sorted({f for f, *_ in files})
    folder_tree, folder_refs = _tree(folders)
    name_tree, name_refs = _tree([stem for _, stem, _, _ in files])
    folder_recs = bytearray()
    order = []
    for fi, folder in enumerate(folders):
        idx = [i for i, f in enumerate(files) if f[0] == folder]
        folder_recs += struct.pack('<IIII', 0, folder_refs[fi], len(order), len(idx))
        order += idx
    file_recs = bytearray()
    for i in order:
        off, stored, size, ext = records[i]
        file_recs += struct.pack('<IIIII', name_refs[i], off, stored, size, (ext << 24) | (2 << 16))
    ext_table = '\0'.join(EXTS).encode()

    body = bytearray(struct.pack('<II', 1, 0x610E0232))
    body += struct.pack('<III', 0, pa_checksum(bytes(paz)), len(paz))
    body += struct.pack('<I', len(folder_tree)) + folder_tree
    body += struct.pack('<I', len(name_tree)) + name_tree
    body += struct.pack('<I', len(folders)) + folder_recs
    body += struct.pack('<I', len(order)) + file_recs
    body += struct.pack('<I', len(ext_table)) + ext_table
    pamt = bytearray(struct.pack('<I', 0)) + body
    struct.pack_into('<I', pamt, 0, pa_checksum(bytes(pamt[12:])))
    (group / '0.pamt').write_bytes(pamt)


def build_game(root: Path) -> Path:
    """A game with a base inventory table and a DLC override table."""
    game = root / 'Crimson Desert'
    base_h, base_b = build_inventory([(1, 'Money', 20, 240), (2, 'Character', 50, 240), (8, 'CampWareHouse', 240, 1000)])
    build_group(game / '0008', [
        ('gamedata/other', 'something', 2, b'unrelated data ' * 500),
        (TABLE_DIR, 'inventory', 0, base_b),
        (TABLE_DIR, 'inventory', 1, base_h),
        (TABLE_DIR, 'zzz_after', 2, b'more data after the table ' * 300),
    ])
    items_h, items_b = build_items([(50001, 'Arrow', 100), (10, 'Sword', 1, 100), (11, 'Apple', 50, None, 1000),
                                    (12, 'Gold', 9 * 10 ** 18), (15, 'Necklace', 1, None, 1800000),
                                    (16, 'Plate_Helm', 1, 40)])
    build_group(game / '0009', [
        (TABLE_DIR, 'iteminfo', 0, items_b),
        (TABLE_DIR, 'iteminfo', 1, items_h),
    ])
    dlc_h, dlc_b = build_inventory([(2, 'Character', 50, 240), (22, 'XamacaWareHouse', 10, 1000)])
    dlc_ih, dlc_ib = build_items([(50001, 'Arrow', 100), (13, 'Shield', 1), (14, 'Herb', 5)])
    build_group(game / 'dlc' / 'dlc_01' / '0008', [
        (TABLE_DIR, 'inventory.dlc_01', 0, dlc_b),
        (TABLE_DIR, 'inventory.dlc_01', 1, dlc_h),
        (TABLE_DIR, 'iteminfo.dlc_01', 0, dlc_ib),
        (TABLE_DIR, 'iteminfo.dlc_01', 1, dlc_ih),
    ])
    build_group(game / '0000', [('ui', 'nothing', 2, b'x' * 100)])
    return game
