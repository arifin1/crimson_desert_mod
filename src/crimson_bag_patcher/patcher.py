"""Planning and applying a slot-limit change to every inventory table.

For each table that has the requested inventory row:
  1. decode the body, write the new start/max into the row,
  2. re-encode it to exactly its old stored size (lz4fit), so the entry keeps
     its place and size and the .pamt index stays valid,
  3. write it into the .paz in place, and
  4. overwrite one 12-byte block of zero padding after it so the .paz keeps
     its PaChecksum (checksum.forge_block).
The .pamt and meta/0.papgt are never modified.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from . import checksum
from .backup import BackupStore
from .game import InventoryTable, decode_entry, read_entry
from .lz4fit import fit_to_size
from .tables import Row, SlotLimits, read_limits, write_limits

Progress = Optional[Callable[[str, int, int], None]]
FORGE_SEARCH = 64 << 20  # look for padding within 64 MiB after the edit


#: Requested values per inventory name: (start, max); None keeps the current value.
Request = Dict[str, Tuple[Optional[int], Optional[int]]]


@dataclass
class RowChange:
    row: Row
    old: SlotLimits
    new: SlotLimits


@dataclass
class PlannedChange:
    """Everything that changes in one table, re-encoded as a single block."""
    table: InventoryTable
    rows: List[RowChange]
    new_stored: bytes  # replacement for the entry's stored bytes

    @property
    def needed(self) -> bool:
        return any(r.old != r.new for r in self.rows)


def plan(tables: List[InventoryTable], request: Request) -> List[PlannedChange]:
    """Work out the changes for every table containing a requested inventory.

    Names are case-insensitive. Raises ValueError for bad values or for a
    name no table has.
    """
    known = {r.name.lower() for t in tables for r in t.rows}
    unknown = [n for n in request if n.lower() not in known]
    if unknown:
        names = sorted({r.name for t in tables for r in t.rows})
        raise ValueError(f'unknown inventory {", ".join(map(repr, unknown))}; choose from: {", ".join(names)}')
    changes = []
    for table in tables:
        body = bytearray(decode_entry(table.body))
        rows = []
        for name, (start, maximum) in request.items():
            row = table.row(name)
            if row is None:
                continue
            old = read_limits(body, row)
            new = SlotLimits(old.start if start is None else start, old.max if maximum is None else maximum)
            try:
                write_limits(body, row, new)  # validates the values
            except ValueError as e:
                raise ValueError(f'{row.name}: {e}') from None
            rows.append(RowChange(row, old, new))
        if not rows:
            continue
        if not any(r.old != r.new for r in rows):
            stored = read_entry(table.body)
        elif not table.body.compressed:
            stored = bytes(body)
        else:
            stored = fit_to_size(bytes(body), table.body.stored_size)
        changes.append(PlannedChange(table, rows, stored))
    return changes


def _find_forge_block(paz: Path, gaps: List[Tuple[int, int]], after: int) -> int:
    """First 12-byte-aligned, all-zero block of unused padding after `after`."""
    size = paz.stat().st_size
    limit = checksum.mixed_length(size)  # the block must not be part of the tail
    with open(paz, 'rb') as f:
        for start, length in gaps:
            if start + length <= after:
                continue
            if start > after + FORGE_SEARCH:
                break
            lo = max(start, after)
            k = -(-lo // checksum.BLOCK) * checksum.BLOCK
            while k + checksum.BLOCK <= min(start + length, limit):
                f.seek(k)
                if f.read(checksum.BLOCK) == bytes(checksum.BLOCK):
                    return k
                k += checksum.BLOCK
    raise ValueError(f'no free padding found in {paz.name} to keep its checksum')


def patch_paz(paz: Path, edits: List[Tuple[int, bytes]], gaps: List[Tuple[int, int]],
              progress: Progress = None) -> int:
    """Apply `edits` (offset, bytes) to `paz` in place, keeping its PaChecksum.

    Returns the offset of the padding block that was changed.
    """
    paz = Path(paz)
    first = min(o for o, _ in edits)
    end = max(o + len(d) for o, d in edits)
    forge_at = _find_forge_block(paz, gaps, end)
    span_start = first // checksum.BLOCK * checksum.BLOCK

    prefix = checksum.state_at(paz, span_start,
                               (lambda d, t: progress(paz.name, d, t)) if progress else None)
    with open(paz, 'rb') as f:
        f.seek(span_start)
        original = f.read(forge_at + checksum.BLOCK - span_start)
    modified = bytearray(original)
    for off, data in edits:
        modified[off - span_start:off - span_start + len(data)] = data
    rel = forge_at - span_start
    block = checksum.forge_block(prefix, original, bytes(modified), rel)
    modified[rel:rel + checksum.BLOCK] = block

    st = paz.stat()
    with open(paz, 'r+b') as f:
        for off, data in edits:
            f.seek(off)
            f.write(data)
        f.seek(forge_at)
        f.write(block)
    os.utime(paz, ns=(st.st_atime_ns, st.st_mtime_ns))  # keep the file times

    with open(paz, 'rb') as f:  # verify what is on disk
        f.seek(span_start)
        written = f.read(len(modified))
    if written != bytes(modified) or checksum.advance(prefix, written) != checksum.advance(prefix, original):
        raise IOError(f'verification of {paz} failed; restore from backup')
    return forge_at


def apply(changes: List[PlannedChange], store: BackupStore, progress: Progress = None) -> List[Path]:
    """Back up and patch every .paz touched by `changes`. Returns the files patched."""
    by_paz: Dict[Path, List[PlannedChange]] = {}
    for c in changes:
        if c.needed:
            by_paz.setdefault(c.table.body.paz_path, []).append(c)
    done = []
    for paz, group in by_paz.items():
        store.ensure(paz)
        edits = [(c.table.body.offset, c.new_stored) for c in group]
        patch_paz(paz, edits, group[0].table.pamt.gaps(paz), progress)
        done.append(paz)
    return done
