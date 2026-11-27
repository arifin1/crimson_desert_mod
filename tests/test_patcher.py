import pytest

from crimson_bag_patcher import cli
from crimson_bag_patcher.backup import BackupStore
from crimson_bag_patcher.checksum import checksum_file
from crimson_bag_patcher.game import decode_entry, find_inventory_tables
from crimson_bag_patcher.pamt import read_pamt
from crimson_bag_patcher.patcher import apply, plan
from crimson_bag_patcher.tables import SlotLimits, read_limits
from fakegame import build_game


def limits(game, inventory='Character'):
    out = {}
    for t in find_inventory_tables(game):
        row = t.row(inventory)
        if row:
            out[t.location] = read_limits(decode_entry(t.body), row)
    return out


def snapshot(game):
    return {p.relative_to(game).as_posix(): p.read_bytes() for p in game.rglob('*') if p.is_file()}


def test_patch_both_tables_and_keep_checksums(tmp_path):
    game = build_game(tmp_path)
    before = snapshot(game)
    store = BackupStore(tmp_path / 'backups', game)

    changes = plan(find_inventory_tables(game), {'Character': (600, 999)})
    assert len(changes) == 2
    patched = apply(changes, store)
    assert len(patched) == 2

    assert limits(game) == {'0008': SlotLimits(600, 999), 'dlc/dlc_01/0008': SlotLimits(600, 999)}
    assert limits(game, 'CampWareHouse') == {'0008': SlotLimits(240, 1000)}  # untouched
    after = snapshot(game)
    for rel, data in before.items():
        if rel.endswith('.pamt'):
            assert after[rel] == data  # index never changes
    for group in ('0008', 'dlc/dlc_01/0008'):
        paz = game / group / '0.paz'
        assert after[f'{group}/0.paz'] != before[f'{group}/0.paz']
        assert checksum_file(paz) == read_pamt(game / group).paz[0].checksum

    results = store.restore_all()
    assert sorted(r.status for r in results) == ['restored', 'restored']
    assert snapshot(game) == before


def test_only_start_or_only_max(tmp_path):
    game = build_game(tmp_path)
    store = BackupStore(tmp_path / 'b', game)
    apply(plan(find_inventory_tables(game), {'Character': (None, 500)}), store)
    assert limits(game)['0008'] == SlotLimits(50, 500)
    apply(plan(find_inventory_tables(game), {'character': (300, None)}), store)  # name is case-insensitive
    assert limits(game)['0008'] == SlotLimits(300, 500)
    # backups still hold the true originals after two patches
    store.restore_all()
    assert limits(game)['0008'] == SlotLimits(50, 240)


def test_other_inventory(tmp_path):
    game = build_game(tmp_path)
    apply(plan(find_inventory_tables(game), {'CampWareHouse': (1000, 1000)}), BackupStore(tmp_path / 'b', game))
    assert limits(game, 'CampWareHouse') == {'0008': SlotLimits(1000, 1000)}
    assert limits(game)['0008'] == SlotLimits(50, 240)


def test_bad_requests(tmp_path):
    game = build_game(tmp_path)
    tables = find_inventory_tables(game)
    with pytest.raises(ValueError, match='start cannot be larger'):
        plan(tables, {'Character': (300, None)})  # current max is 240
    with pytest.raises(ValueError, match='unknown inventory'):
        plan(tables, {'Nope': (10, 10)})


def test_cli_patch_status_restore(tmp_path, capsys, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    common = ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]
    assert cli.main(common + ['patch', '--start', '600', '--max', '999', '-y']) == 0
    assert cli.main(common + ['status']) == 0
    out = capsys.readouterr().out
    assert out.count('Character') >= 2 and '600' in out and '999' in out
    assert cli.main(common + ['patch', '--start', '600', '--max', '999', '-y']) == 0
    assert 'nothing to do' in capsys.readouterr().out
    assert cli.main(common + ['restore', '-y']) == 0
    assert limits(game)['0008'] == SlotLimits(50, 240)


def test_cli_refuses_while_game_runs(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: True)
    assert cli.main(['--game', str(game), 'patch', '--max', '999', '-y']) == 1


def test_cli_needs_a_value(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    assert cli.main(['--game', str(game), '--backup-dir', str(tmp_path / 'b'), 'patch']) == 2
