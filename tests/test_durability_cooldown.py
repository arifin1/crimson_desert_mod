import json

import pytest

from crimson_bag_patcher import cli
from crimson_bag_patcher.backup import BackupStore
from crimson_bag_patcher.checksum import checksum_file
from crimson_bag_patcher.config import load_config
from crimson_bag_patcher.game import decode_entry
from crimson_bag_patcher.items import (ItemRequest, current_values, find_item_tables, plan_items,
                                        read_cooldown_ms, read_durability)
from crimson_bag_patcher.pamt import read_pamt
from crimson_bag_patcher.patcher import apply
from fakegame import build_game


def values(game):
    t = find_item_tables(game)[0]
    body = decode_entry(t.body)
    return {r.name: (read_durability(body, r), read_cooldown_ms(body, r)) for r in t.rows}


def run(tmp_path, game, req):
    apply(plan_items(find_item_tables(game), req), BackupStore(tmp_path / 'b', game))


def test_reads_durability_and_cooldown(tmp_path):
    v = values(build_game(tmp_path))
    assert v['Sword'] == (100, None)
    assert v['Plate_Helm'] == (40, None)
    assert v['Apple'] == (None, 1000)
    assert v['Necklace'] == (None, 1800000)
    assert v['Arrow'] == (None, None)


def test_raise_durability(tmp_path):
    game = build_game(tmp_path)
    run(tmp_path, game, ItemRequest(durability=60))
    v = values(game)
    assert v['Sword'][0] == 100  # never lowered
    assert v['Plate_Helm'][0] == 60
    group = game / '0009'
    assert checksum_file(group / '0.paz') == read_pamt(group).paz[0].checksum


def test_lower_cooldowns(tmp_path):
    game = build_game(tmp_path)
    run(tmp_path, game, ItemRequest(cooldown_seconds=60))
    v = values(game)
    assert v['Apple'][1] == 1000  # never raised
    assert v['Necklace'][1] == 60000


def test_zero_cooldown_becomes_one_ms_and_stays_editable(tmp_path):
    game = build_game(tmp_path)
    run(tmp_path, game, ItemRequest(cooldown_seconds=0))
    assert values(game)['Necklace'][1] == 1
    run(tmp_path, game, ItemRequest(cooldowns={'Necklace': 5}))
    assert values(game)['Necklace'][1] == 5000


def test_per_item_values_win(tmp_path):
    game = build_game(tmp_path)
    run(tmp_path, game, ItemRequest(durability=500, durabilities={'Sword': 2000}, cooldowns={'apple': 0.5}))
    v = values(game)
    assert v['Sword'][0] == 2000 and v['Plate_Helm'][0] == 500 and v['Apple'][1] == 500


def test_bad_requests(tmp_path):
    tables = find_item_tables(build_game(tmp_path))
    with pytest.raises(ValueError, match='has no durability'):
        plan_items(tables, ItemRequest(durabilities={'Apple': 10}))
    with pytest.raises(ValueError, match='has no cooldown'):
        plan_items(tables, ItemRequest(cooldowns={'Sword': 1}))
    with pytest.raises(ValueError):
        plan_items(tables, ItemRequest(durability=70000))
    with pytest.raises(ValueError):
        plan_items(tables, ItemRequest(cooldown_seconds=-1))


def test_config_keys(tmp_path):
    p = tmp_path / 'c.json'
    p.write_text(json.dumps({'item_durability': 1000, 'item_durabilities': {'Sword': 5000},
                             'item_cooldown_seconds': 1.5, 'item_cooldowns': {'Apple': 0}}), encoding='utf-8')
    items = load_config(p).items
    assert (items.durability, items.durabilities, items.cooldown_seconds, items.cooldowns) == \
        (1000, {'Sword': 5000}, 1.5, {'Apple': 0.0})
    p.write_text(json.dumps({'item_cooldown_seconds': 'fast'}), encoding='utf-8')
    with pytest.raises(ValueError):
        load_config(p)


def test_cli_commands_and_dump(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    common = ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]
    assert cli.main(common + ['durability', '1000', '-y']) == 0
    assert cli.main(common + ['cooldown', '2', '-y']) == 0
    v = values(game)
    assert v['Sword'][0] == 1000 and v['Necklace'][1] == 2000
    out = tmp_path / 'all.json'
    assert cli.main(common + ['dump', '--items', '-o', str(out)]) == 0
    data = json.loads(out.read_text(encoding='utf-8'))
    assert data['item_durabilities']['Plate_Helm'] == 1000
    assert data['item_cooldowns']['Apple'] == 1.0
    assert 'Arrow' not in data['item_durabilities']
    assert current_values(find_item_tables(game))['Necklace']['cooldown_seconds'] == 2.0
