import random

import pytest

from crimson_bag_patcher import checksum

# Reference values from an independent implementation that matches the
# checksums stored in the real game's .pamt files.
VECTORS = {0: 0x0, 1: 0x19CF2D6F, 11: 0xDE96103B, 12: 0x56C102E9, 13: 0x34B5A548,
           24: 0x8FFACF34, 25: 0x74C7F120, 100: 0x4BD7FCE1}


def sample(n):
    return bytes((i * 37 + 11) & 255 for i in range(n))


@pytest.mark.parametrize('n,expected', VECTORS.items())
def test_known_values(n, expected):
    assert checksum.pa_checksum(sample(n)) == expected


def test_unmix_inverts_mix():
    rng = random.Random(1)
    for _ in range(1000):
        s = tuple(rng.getrandbits(32) for _ in range(3))
        assert checksum.unmix(*checksum.mix(*s)) == s


def test_checksum_file_matches_memory(tmp_path):
    data = random.Random(2).randbytes(12 * 1000 + 7)
    p = tmp_path / 'f.bin'
    p.write_bytes(data)
    assert checksum.checksum_file(p) == checksum.pa_checksum(data)


def test_forge_keeps_checksum():
    rng = random.Random(3)
    data = bytearray(rng.randbytes(12 * 500 + 5))
    data[12 * 300:12 * 301] = bytes(12)
    before = checksum.pa_checksum(bytes(data))
    span_start, forge_at = 12 * 100, 12 * 300
    modified = bytearray(data)
    modified[12 * 100 + 5:12 * 100 + 50] = rng.randbytes(45)  # the edit
    prefix = checksum.advance(checksum.initial_state(len(data)), bytes(data[:span_start]))
    block = checksum.forge_block(prefix, bytes(data[span_start:forge_at + 12]),
                                 bytes(modified[span_start:forge_at + 12]), forge_at - span_start)
    modified[forge_at:forge_at + 12] = block
    assert modified != data
    assert checksum.pa_checksum(bytes(modified)) == before


def test_forge_rejects_bad_span():
    with pytest.raises(ValueError):
        checksum.forge_block((0, 0, 0), bytes(24), bytes(24), 5)
