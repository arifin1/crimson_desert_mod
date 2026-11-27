import json

import pytest

from crimson_bag_patcher import cli
from crimson_bag_patcher.backup import BackupStore
from crimson_bag_patcher.checksum import checksum_file
from crimson_bag_patcher.game import decode_entry
from crimson_bag_patcher.items import find_item_tables, plan_stacks, read_stack
from crimson_bag_patcher.pamt import read_pamt
from crimson_bag_patcher.patcher import apply
from fakegame import build_game


def stacks(game):
    out = {}
    for t in find_item_tables(game):
        body = decode_entry(t.body)
        out[t.location] = {r.name: read_stack(body, r) for r in t.rows}
    return out


def test_raises_only_stackable_items(tmp_path):
    game = build_game(tmp_path)
    changes = plan_stacks(find_item_tables(game), 999)
    assert [len(c.changed) for c in changes] == [2, 2]
    apply(changes, BackupStore(tmp_path / 'b', game))
    assert stacks(game) == {
        '0009': {'Arrow': 999, 'Sword': 1, 'Apple': 999, 'Gold': 9 * 10 ** 18, 'Necklace': 1, 'Plate_Helm': 1},
        'dlc/dlc_01/0008': {'Arrow': 999, 'Shield': 1, 'Herb': 999},
    }
    for group in ('0009', 'dlc/dlc_01/0008'):
        assert checksum_file(game / group / '0.paz') == read_pamt(game / group).paz[0].checksum


def test_never_lowers(tmp_path):
    game = build_game(tmp_path)
    changes = plan_stacks(find_item_tables(game), 60)
    assert [sorted(c.changed) for c in changes] == [['Apple'], ['Herb']]


def test_per_item_stacks_win(tmp_path):
    game = build_game(tmp_path)
    changes = plan_stacks(find_item_tables(game), 999, {'arrow': 5000, 'Sword': 3})
    apply(changes, BackupStore(tmp_path / 'b', game))
    s = stacks(game)
    assert s['0009'] == {'Arrow': 5000, 'Sword': 3, 'Apple': 999, 'Gold': 9 * 10 ** 18, 'Necklace': 1, 'Plate_Helm': 1}
    assert s['dlc/dlc_01/0008']['Arrow'] == 5000


def test_per_item_only_and_unknown(tmp_path):
    game = build_game(tmp_path)
    changes = plan_stacks(find_item_tables(game), per_item={'Herb': 40})
    assert [c.changed for c in changes] == [{}, {'Herb': ['stack 5 -> 40']}]
    with pytest.raises(ValueError, match='unknown item'):
        plan_stacks(find_item_tables(game), per_item={'Nope': 4})


def test_cli_dump_items_round_trip(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    common = ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]
    out = tmp_path / 'all.json'
    assert cli.main(common + ['dump', '--items', '-o', str(out)]) == 0
    data = json.loads(out.read_text(encoding='utf-8'))
    assert data['item_stacks']['Herb'] == 5 and data['item_stacks']['Arrow'] == 100
    data['item_stacks']['Herb'] = 77
    out.write_text(json.dumps(data), encoding='utf-8')
    assert cli.main(common + ['apply', str(out), '-y']) == 0
    assert stacks(game)['dlc/dlc_01/0008']['Herb'] == 77


def test_rejects_bad_size(tmp_path):
    with pytest.raises(ValueError):
        plan_stacks(find_item_tables(build_game(tmp_path)), 1)


def test_cli_stack_and_config(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    common = ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]
    assert cli.main(common + ['stack', '200', '-y']) == 0
    assert stacks(game)['0009']['Arrow'] == 200
    cfg = tmp_path / 'c.json'
    cfg.write_text(json.dumps({'Character': {'max': 999}, 'item_stack_size': 999}), encoding='utf-8')
    assert cli.main(common + ['apply', str(cfg), '-y']) == 0
    assert stacks(game)['dlc/dlc_01/0008']['Herb'] == 999  # inventory and items in the same .paz
    assert cli.main(common + ['restore', '-y']) == 0
    assert stacks(game)['0009']['Arrow'] == 100
