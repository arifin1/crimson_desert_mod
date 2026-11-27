import pytest

from crimson_bag_patcher.checksum import checksum_file
from crimson_bag_patcher.game import decode_entry, find_inventory_tables, group_dirs
from crimson_bag_patcher.pamt import read_pamt
from crimson_bag_patcher.tables import Row, SlotLimits, parse_header, read_limits, write_limits
from fakegame import build_game, build_inventory


def test_header_round_trip():
    header, body = build_inventory([(2, 'Character', 50, 240), (9, 'WareHouse', 240, 240)])
    rows = parse_header(header)
    assert [(r.key, r.name) for r in rows] == [(2, 'Character'), (9, 'WareHouse')]
    assert read_limits(body, rows[0]) == SlotLimits(50, 240)
    assert read_limits(body, rows[1]) == SlotLimits(240, 240)


def test_write_limits_validates():
    header, body = build_inventory([(2, 'Character', 50, 240)])
    row = parse_header(header)[0]
    buf = bytearray(body)
    write_limits(buf, row, SlotLimits(600, 999))
    assert read_limits(buf, row) == SlotLimits(600, 999)
    with pytest.raises(ValueError):
        write_limits(buf, row, SlotLimits(500, 400))
    with pytest.raises(ValueError):
        write_limits(buf, row, SlotLimits(0, 10))


def test_key_mismatch_is_rejected():
    _, body = build_inventory([(2, 'Character', 50, 240)])
    with pytest.raises(ValueError):
        read_limits(body, Row(7, 'Character', 0, 100))


def test_bad_header_raises():
    with pytest.raises(ValueError):
        parse_header(b'\x05\x00garbage')


def test_pamt_lists_entries_and_checksum(tmp_path):
    game = build_game(tmp_path)
    pamt = read_pamt(game / '0008')
    paths = {e.path for e in pamt.entries}
    assert 'gamedata/binarystaticinfo__/bin/inventory.staticinfobody' in paths
    assert pamt.paz[0].checksum == checksum_file(game / '0008' / '0.paz')
    assert pamt.gaps(game / '0008' / '0.paz')


def test_finds_base_and_dlc_tables(tmp_path):
    game = build_game(tmp_path)
    assert [g.name for g in group_dirs(game)] == ['0000', '0008', '0009', '0008']
    tables = find_inventory_tables(game)
    assert [(t.location, t.name) for t in tables] == [
        ('0008', 'inventory'), ('dlc/dlc_01/0008', 'inventory.dlc_01')]
    body = decode_entry(tables[1].body)
    assert read_limits(body, tables[1].row('character')) == SlotLimits(50, 240)
