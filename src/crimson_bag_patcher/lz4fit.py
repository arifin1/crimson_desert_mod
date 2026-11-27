"""Re-encode an LZ4 block to an exact size.

An archive entry has to keep its stored size, otherwise the .pamt index
would need to change. The edited table is compressed normally (which comes
out the same size or a bit smaller) and then padded back to the original size
by turning the tail ends of matches into literals. The result still
decompresses to exactly the same bytes.
"""
from __future__ import annotations

import struct
from typing import List

import lz4.block

Sequence = List  # [literals: bytes, match offset: int, match length: int]


def parse_sequences(block: bytes) -> List[Sequence]:
    """Split an LZ4 block into sequences. The last one has no match (0, 0)."""
    seqs, i = [], 0
    while i < len(block):
        token = block[i]; i += 1
        lit = token >> 4
        if lit == 15:
            while True:
                b = block[i]; i += 1; lit += b
                if b != 255:
                    break
        lits = block[i:i + lit]; i += lit
        if i >= len(block):
            seqs.append([lits, 0, 0])
            break
        off = struct.unpack_from('<H', block, i)[0]; i += 2
        ml = token & 15
        if ml == 15:
            while True:
                b = block[i]; i += 1; ml += b
                if b != 255:
                    break
        seqs.append([lits, off, ml + 4])
    return seqs


def _length_bytes(n: int) -> bytes:
    out, n = bytearray(), n - 15
    while n >= 255:
        out.append(255); n -= 255
    out.append(n)
    return bytes(out)


def serialize(seqs: List[Sequence]) -> bytes:
    out = bytearray()
    for lits, off, ml in seqs:
        L = len(lits)
        m = ml - 4 if ml else 0
        out.append((min(L, 15) << 4) | min(m, 15))
        if L >= 15:
            out += _length_bytes(L)
        out += lits
        if ml:
            out += struct.pack('<H', off)
            if m >= 15:
                out += _length_bytes(m)
    return bytes(out)


def _grow(block: bytes, plain: bytes, target: int) -> bytes:
    seqs = parse_sequences(block)
    size = len(serialize(seqs))
    pos = 0
    for idx in range(len(seqs) - 1):
        lits, _, ml = seqs[idx]
        pos += len(lits)
        while size < target and ml > 4:
            ml -= 1
            seqs[idx][2] = ml
            seqs[idx + 1][0] = plain[pos + ml:pos + ml + 1] + seqs[idx + 1][0]
            new_size = len(serialize(seqs))
            if new_size > target:  # a length byte boundary overshot: undo
                seqs[idx][2] = ml + 1
                seqs[idx + 1][0] = seqs[idx + 1][0][1:]
                break
            size = new_size
        pos += seqs[idx][2]
        if size == target:
            break
    return serialize(seqs)


def fit_to_size(plain: bytes, target: int) -> bytes:
    """LZ4-compress `plain` into a block of exactly `target` bytes.

    Raises ValueError if no exact fit was found.
    """
    # Different settings split the data into different matches; one of them
    # usually lands within reach of the target.
    attempts = [{}] + [{'mode': 'high_compression', 'compression': c} for c in (12, 9, 6, 3)]
    for kwargs in attempts:
        base = lz4.block.compress(plain, store_size=False, **kwargs)
        if len(base) > target:
            continue
        out = _grow(base, plain, target)
        if len(out) == target and lz4.block.decompress(out, uncompressed_size=len(plain)) == plain:
            return out
    raise ValueError(f'could not re-encode the table to exactly {target} bytes')
