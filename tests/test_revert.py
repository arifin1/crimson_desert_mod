import json

from crimson_bag_patcher import cli
from fakegame import build_game


def snapshot(game):
    return {p.relative_to(game).as_posix(): p.read_bytes() for p in game.rglob('*') if p.is_file()}


def setup(tmp_path, monkeypatch):
    game = build_game(tmp_path)
    monkeypatch.setattr(cli, 'is_game_running', lambda: False)
    return game, ['--game', str(game), '--backup-dir', str(tmp_path / 'b')]


def test_revert_undoes_everything(tmp_path, monkeypatch):
    game, common = setup(tmp_path, monkeypatch)
    before = snapshot(game)
    cfg = tmp_path / 'c.json'
    cfg.write_text(json.dumps({'Character': {'start': 600, 'max': 999}, 'item_stack_size': 999,
                               'item_durability': 1000, 'item_cooldown_seconds': 0}), encoding='utf-8')
    assert cli.main(common + ['apply', str(cfg), '-y']) == 0
    assert snapshot(game) != before
    assert cli.main(common + ['revert', '-y']) == 0
    assert snapshot(game) == before


def test_revert_list_changes_nothing(tmp_path, monkeypatch, capsys):
    game, common = setup(tmp_path, monkeypatch)
    assert cli.main(common + ['stack', '999', '-y']) == 0
    patched = snapshot(game)
    capsys.readouterr()
    assert cli.main(common + ['revert', '--list']) == 0
    assert 'would restore' in capsys.readouterr().out
    assert snapshot(game) == patched


def test_restore_alias_still_works(tmp_path, monkeypatch):
    game, common = setup(tmp_path, monkeypatch)
    before = snapshot(game)
    assert cli.main(common + ['durability', '500', '-y']) == 0
    assert cli.main(common + ['restore', '-y']) == 0
    assert snapshot(game) == before


def test_revert_without_backups(tmp_path, monkeypatch):
    _, common = setup(tmp_path, monkeypatch)
    assert cli.main(common + ['revert', '-y']) == 1
