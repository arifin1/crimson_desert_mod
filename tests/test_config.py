import json

import pytest

from crimson_bag_patcher import cli
from crimson_bag_patcher.backup import BackupStore
from crimson_bag_patcher.config import current_values, dump, load_request
from crimson_bag_patcher.game import find_inventory_tables
from crimson_bag_patcher.patcher import apply, plan
from fakegame import build_game
from test_patcher import limits
from crimson_bag_patcher.tables import SlotLimits


def write(tmp_path, data, name='c.json'):
    p = tmp_path / name
    p.write_text(json.dumps(data) if not isinstance(data, str) else data, encoding='utf-8')
    return p


def test_load_request(tmp_path):
    p = write(tmp_path, {'_comment': 'x', 'Character': {'start': 600, 'max': 999}, 'CampWareHouse': {'max': 2000}})
    assert load_request(p) == {'Character': (600, 999), 'CampWareHouse': (None, 2000)}


@pytest.mark.parametrize('data', [
    '{not json', [], {}, {'_only': 1}, {'Character': 5}, {'Character': {}},
    {'Character': {'start': 0}}, {'Character': {'max': 70000}}, {'Character': {'max': '9'}},
    {'Character': {'max': True}}, {'Character': {'size': 10}},
])
def test_load_request_rejects(tmp_path, data):
    with pytest.raises(ValueError):
        load_request(write(tmp_path, data))


def test_several_inventories_in_one_table(tmp_path):
    game = build_game(tmp_path)
    changes = plan(find_inventory_tables(game), {'Character': (600, 999), 'CampWareHouse': (None, 2000),
                                                 'XamacaWareHouse': (50, None)})
    assert [(c.table.location, len(c.rows)) for c in changes] == [('0008', 2), ('dlc/dlc_01/0008', 2)]
    apply(changes, BackupStore(tmp_path / 'b', game))
    assert limits(game)['0008'] == SlotLimits(600, 999)
    assert limits(game, 'CampWareHouse') == {'0008': SlotLimits(240, 2000)}
    assert limits(game, 'XamacaWareHouse') == {'dlc/dlc_01/0008': SlotLimits(50, 1000)}


def test_dump_then_apply_round_trip(tmp_path):
    game = build_game(tmp_path)
    out = tmp_path / 'inv.json'
    dump(find_inventory_tables(game), out)
    data = json.loads(out.read_text(encoding='utf-8'))
    assert data['Character'] == {'start': 50, 'max': 240}
    assert data['XamacaWareHouse'] == {'start': 10, 'max': 1000}
    assert load_request(out)  # a dump is a valid config
    # applying an unedited dump changes nothing
    assert not any(c.needed for c in plan(find_inventory_tables(game), load_request(out)))


def test_current_values_prefers_dlc(tmp_path):
    game = build_game(tmp_path)
    apply(plan(find_inventory_tables(game)[1:], {'Character': (70, 300)}), BackupStore(tmp_path / 'b', game))
    assert current_values(find_inventory_tables(game))['Character'] == {'start': 70, 'max': 300}


def test_cli_dump_and_apply(tmp_path, monkeypatch, capsys):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    common = ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]
    out = tmp_path / 'inv.json'
    assert cli.main(common + ['dump', '-o', str(out)]) == 0
    data = json.loads(out.read_text(encoding='utf-8'))
    data['Character'] = {'start': 600, 'max': 999}
    out.write_text(json.dumps(data), encoding='utf-8')
    assert cli.main(common + ['apply', str(out), '-y']) == 0
    assert limits(game)['dlc/dlc_01/0008'] == SlotLimits(600, 999)
    assert cli.main(common + ['apply', str(write(tmp_path, {'Nope': {'max': 5}})), '-y']) == 1
    assert 'unknown inventory' in capsys.readouterr().err
