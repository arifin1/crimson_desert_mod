import json

import pytest

tk = pytest.importorskip('tkinter')

from crimson_bag_patcher import gui, session  # noqa: E402
from crimson_bag_patcher.backup import BackupStore  # noqa: E402
from fakegame import build_game  # noqa: E402


@pytest.fixture(scope='module')
def tk_root():
    # One Tk for all tests: creating many in one process fails now and then on Windows.
    try:
        r = tk.Tk()
    except tk.TclError as e:
        pytest.skip(f'no display: {e}')
    r.withdraw()
    yield r
    r.destroy()


@pytest.fixture
def root(tk_root):
    yield tk_root
    for child in tk_root.winfo_children():
        child.destroy()


@pytest.fixture
def make_app(root, tmp_path, monkeypatch):
    monkeypatch.setattr(gui, 'is_game_running', lambda: False)
    game = build_game(tmp_path)

    def make(config=None):
        path = tmp_path / 'config.json'
        if config is not None:
            path.write_text(json.dumps(config), encoding='utf-8')
        app = gui.App(root, game, tmp_path / 'backups', path, sync=True)
        app.ask = lambda q: True
        app.error = lambda text: pytest.fail(text)
        return app
    return make, game, tmp_path


def rows(tree):
    return {i: tree.item(i, 'values') for i in tree.get_children()}


def test_shows_inventories_and_items(make_app):
    make, _, _ = make_app
    app = make()
    inv = rows(app.inv_tree)
    assert list(inv)[0] == 'Character'  # the bag comes first
    assert inv['Character'] == ('50 / 240', '50 / 240', 'original')
    items = rows(app.item_tree)
    assert items['Sword'] == ('1', '100', '')
    assert items['Necklace'][2].startswith('1800 (30 min)')


def test_loads_config_json_and_previews_it(make_app):
    make, _, _ = make_app
    app = make({'Character': {'start': 600, 'max': 999}, 'item_stack_size': 999, 'item_durabilities': {'sword': 5}})
    assert app.stack_on.get() and app.stack_var.get() == '999'
    assert rows(app.inv_tree)['Character'][2] == '600 / 999'
    items = rows(app.item_tree)
    assert items['Arrow'][0] == '100 → 999'
    assert items['Sword'][1] == '100 → 5'  # names are matched case-insensitively
    assert 'Sword' in app.durabilities


def test_apply_and_revert(make_app):
    make, game, tmp_path = make_app
    app = make()
    app.inventories['Character'] = (600, 999)
    app.dur_on.set(True)
    app.dur_var.set('1000')
    app.apply()
    store = BackupStore(tmp_path / 'backups', game)
    v = session.read_values(game, store)
    assert v.inventories['Character'] == {'start': 600, 'max': 999}
    assert v.items['Sword']['durability'] == 1000
    saved = json.loads((tmp_path / 'config.json').read_text(encoding='utf-8'))
    assert saved['Character'] == {'start': 600, 'max': 999} and saved['item_durability'] == 1000
    assert rows(app.inv_tree)['Character'][1] == '600 / 999'  # reloaded after applying

    app.revert()
    v = session.read_values(game, store)
    assert v.inventories['Character'] == {'start': 50, 'max': 240}
    assert app.inventories['Character'] == (600, 999)  # settings stay in the window


def test_prefills_from_a_patched_game(make_app):
    make, game, tmp_path = make_app
    store = BackupStore(tmp_path / 'backups', game)
    session.apply_config(game, store, session.Config({'Character': (600, 999)},
                                                     session.ItemRequest(stack_size=999)))
    app = make()  # no config.json
    assert app.inventories == {'Character': (600, 999)}
    assert app.stack_on.get() and app.stack_var.get() == '999'


def test_bad_value_is_reported_not_applied(make_app):
    make, game, _ = make_app
    app = make()
    errors = []
    app.error = errors.append
    app.stack_on.set(True)
    app.stack_var.set('lots')
    before = {p: p.read_bytes() for p in game.rglob('*.paz')}
    app.apply()
    assert errors and 'whole number' in errors[0]
    assert {p: p.read_bytes() for p in game.rglob('*.paz')} == before


def test_filter_and_search(make_app):
    make, _, _ = make_app
    app = make()
    app.show_var.set(gui.SHOW_OPTIONS[3])  # gear
    app.refresh_items()
    assert set(rows(app.item_tree)) == {'Sword', 'Plate_Helm'}
    app.show_var.set(gui.SHOW_OPTIONS[0])
    app.search_var.set('app')
    app.refresh_items()
    assert set(rows(app.item_tree)) == {'Apple'}


def test_parsers():
    assert gui.parse_whole('1,000', 1, 5000, 'x') == 1000
    assert gui.parse_whole(' ', 1, 5, 'x') is None
    with pytest.raises(ValueError):
        gui.parse_whole('0', 1, 5, 'x')
    assert gui.parse_seconds('0,5', 'x') == 0.5
    with pytest.raises(ValueError):
        gui.parse_seconds('-1', 'x')
