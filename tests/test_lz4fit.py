import struct

import lz4.block
import pytest

from crimson_bag_patcher.lz4fit import fit_to_size
from fakegame import build_inventory


def test_edited_table_fits_old_size():
    _, body = build_inventory([(2, 'Character', 50, 240), (8, 'Camp', 240, 1000)])
    stored = lz4.block.compress(body, store_size=False)
    edited = bytearray(body)
    struct.pack_into('<H', edited, 11, 600)
    struct.pack_into('<H', edited, 17, 999)
    out = fit_to_size(bytes(edited), len(stored))
    assert len(out) == len(stored)
    assert lz4.block.decompress(out, uncompressed_size=len(edited)) == bytes(edited)


def test_impossible_target_raises():
    data = bytes(range(256)) * 4
    with pytest.raises(ValueError):
        fit_to_size(data, 10)
