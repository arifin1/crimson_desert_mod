"""PaChecksum, the archive checksum Crimson Desert stores for every .paz file.

It is Pearl Abyss's variant of Bob Jenkins' lookup3: a 96-bit state (a, b, c)
mixed once per 12-byte block, with a different seed and final step. The game
keeps each .paz file's checksum in its group's 0.pamt and refuses a .paz that
no longer matches.

The block mix is invertible, which is what makes in-place patching possible
(see `forge_block`): after editing a file we overwrite one 12-byte block of
unused padding so that the state after that block is the same as before, and
therefore the checksum of the whole file is unchanged.
"""
from __future__ import annotations

import struct
from pathlib import Path
from typing import Callable, Optional, Tuple

State = Tuple[int, int, int]

MASK = 0xFFFFFFFF
SEED = 0x2145E233
BLOCK = 12
_CHUNK = BLOCK * (1 << 20)  # 12 MiB reads


def _rol(x: int, k: int) -> int:
    return ((x << k) | (x >> (32 - k))) & MASK


def _ror(x: int, k: int) -> int:
    return ((x >> k) | (x << (32 - k))) & MASK


def initial_state(length: int) -> State:
    """Starting state for data of `length` bytes."""
    v = (length - SEED) & MASK
    return v, v, v


def mix(a: int, b: int, c: int) -> State:
    """One lookup3 block mix (applied after adding a block's three words)."""
    a = ((a - c) & MASK) ^ _rol(c, 4); c = (c + b) & MASK
    b = ((b - a) & MASK) ^ _rol(a, 6); a = (a + c) & MASK
    c = ((c - b) & MASK) ^ _rol(b, 8); b = (b + a) & MASK
    a = ((a - c) & MASK) ^ _rol(c, 16); c = (c + b) & MASK
    b = ((b - a) & MASK) ^ _rol(a, 19); a = (a + c) & MASK
    c = ((c - b) & MASK) ^ _rol(b, 4); b = (b + a) & MASK
    return a, b, c


def unmix(a: int, b: int, c: int) -> State:
    """Exact inverse of `mix`."""
    b = (b - a) & MASK; c = ((c ^ _rol(b, 4)) + b) & MASK
    a = (a - c) & MASK; b = ((b ^ _rol(a, 19)) + a) & MASK
    c = (c - b) & MASK; a = ((a ^ _rol(c, 16)) + c) & MASK
    b = (b - a) & MASK; c = ((c ^ _rol(b, 8)) + b) & MASK
    a = (a - c) & MASK; b = ((b ^ _rol(a, 6)) + a) & MASK
    c = (c - b) & MASK; a = ((a ^ _rol(c, 4)) + c) & MASK
    return a, b, c


def advance(state: State, data) -> State:
    """Feed whole 12-byte blocks of `data` (length must be a multiple of 12)."""
    if len(data) % BLOCK:
        raise ValueError('advance() needs a multiple of 12 bytes')
    a, b, c = state
    M = MASK
    # mix() inlined: this loop runs ~80 million times for a 1 GB archive.
    for x, y, z in struct.iter_unpack('<III', data):
        a = (a + x) & M; b = (b + y) & M; c = (c + z) & M
        a = ((a - c) & M) ^ (((c << 4) | (c >> 28)) & M); c = (c + b) & M
        b = ((b - a) & M) ^ (((a << 6) | (a >> 26)) & M); a = (a + c) & M
        c = ((c - b) & M) ^ (((b << 8) | (b >> 24)) & M); b = (b + a) & M
        a = ((a - c) & M) ^ (((c << 16) | (c >> 16)) & M); c = (c + b) & M
        b = ((b - a) & M) ^ (((a << 19) | (a >> 13)) & M); a = (a + c) & M
        c = ((c - b) & M) ^ (((b << 4) | (b >> 28)) & M); b = (b + a) & M
    return a, b, c


def finish(state: State, tail: bytes) -> int:
    """Add the last 1-12 bytes (zero padded) and run the final step."""
    t = bytes(tail) + bytes(BLOCK - len(tail))
    x, y, z = struct.unpack('<III', t)
    a, b, c = (state[0] + x) & MASK, (state[1] + y) & MASK, (state[2] + z) & MASK
    v82 = ((b ^ c) - _rol(b, 14)) & MASK
    v83 = ((a ^ v82) - _rol(v82, 11)) & MASK
    v84 = ((v83 ^ b) - _ror(v83, 7)) & MASK
    v85 = ((v84 ^ v82) - _rol(v84, 16)) & MASK
    v86 = _rol(v85, 4)
    t2 = ((v83 ^ v85) - v86) & MASK
    v87 = ((t2 ^ v84) - _rol(t2, 14)) & MASK
    return ((v87 ^ v85) - _ror(v87, 8)) & MASK


def mixed_length(length: int) -> int:
    """Bytes processed as full blocks; the rest (1-12 bytes) is the tail.

    Like lookup3, a length that is an exact multiple of 12 keeps its last
    block as the tail."""
    return (length - 1) // BLOCK * BLOCK if length else 0


def pa_checksum(data: bytes) -> int:
    """PaChecksum of an in-memory buffer."""
    n = len(data)
    if n == 0:
        return 0
    view = memoryview(data)
    full = mixed_length(n)
    return finish(advance(initial_state(n), view[:full]), view[full:])


def state_at(path: Path, end: int, progress: Optional[Callable[[int, int], None]] = None) -> State:
    """State after the first `end` bytes of a file (`end` multiple of 12)."""
    length = Path(path).stat().st_size
    state = initial_state(length)
    done = 0
    with open(path, 'rb') as f:
        while done < end:
            chunk = f.read(min(_CHUNK, end - done))
            if not chunk:
                raise ValueError('file shorter than expected')
            state = advance(state, chunk)
            done += len(chunk)
            if progress:
                progress(done, end)
    return state


def checksum_file(path: Path, progress: Optional[Callable[[int, int], None]] = None) -> int:
    """PaChecksum of a whole file, read in chunks."""
    length = Path(path).stat().st_size
    if length == 0:
        return 0
    full = mixed_length(length)
    state = state_at(path, full, progress)
    with open(path, 'rb') as f:
        f.seek(full)
        return finish(state, f.read())


def forge_block(prefix: State, original: bytes, modified: bytes, forge_at: int) -> bytes:
    """Return the 12 bytes to place at `forge_at` so the checksum is kept.

    `original` and `modified` are the same span of the file before and after
    the edit, starting at a 12-byte boundary whose state is `prefix` and
    ending right after the forge block (so their length is forge_at + 12).
    The edit must lie entirely before `forge_at`.
    """
    if forge_at % BLOCK or len(original) != forge_at + BLOCK or len(modified) != len(original):
        raise ValueError('bad forge span')
    target = advance(prefix, original)
    want = unmix(*target)  # state needed right after adding the forge words
    have = advance(prefix, modified[:forge_at])
    words = [(w - h) & MASK for w, h in zip(want, have)]
    block = struct.pack('<III', *words)
    if advance(have, block) != target:  # cannot happen unless mix/unmix disagree
        raise AssertionError('forge self-check failed')
    return block
