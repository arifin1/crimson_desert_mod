import json

import pytest

from crimson_bag_patcher import session
from crimson_bag_patcher.backup import BackupStore
from crimson_bag_patcher.config import Config, config_to_dict, load_config, parse_config
from crimson_bag_patcher.items import ItemRequest
from fakegame import build_game


@pytest.fixture
def game(tmp_path):
    return build_game(tmp_path)


@pytest.fixture
def store(tmp_path, game):
    return BackupStore(tmp_path / 'backups', game)


def apply(game, store, config, from_original=True):
    return session.apply_config(game, store, config, from_original=from_original)


def test_config_round_trip(tmp_path):
    config = Config({'Character': (600, 999), 'Wagon': (12, None)},
                    ItemRequest(stack_size=999, stacks={'Arrow': 5000}, durability=1000,
                                durabilities={'Sword': 7}, cooldown_seconds=1.5, cooldowns={'Apple': 0}))
    data = config_to_dict(config)
    assert data['Character'] == {'start': 600, 'max': 999}
    assert data['Wagon'] == {'start': 12}
    assert parse_config(json.loads(json.dumps(data))) == config
    path = tmp_path / 'c.json'
    session.save_config(config, path)
    assert load_config(path) == config


def test_empty_config_is_allowed_for_the_ui():
    assert parse_config({}, allow_empty=True) == Config({}, ItemRequest())
    with pytest.raises(ValueError):
        parse_config({})


def test_values_of_an_unpatched_game(game, store):
    v = session.read_values(game, store)
    assert v.inventories['Character'] == {'start': 50, 'max': 240}
    assert v.original_inventories == v.inventories
    assert v.items['Sword'] == {'stack': 1, 'durability': 100}
    assert v.items['Apple'] == {'stack': 50, 'cooldown_seconds': 1.0}
    assert v.original_items == v.items
    assert not v.has_backups


def test_original_values_come_from_the_backups(game, store):
    apply(game, store, Config({'Character': (600, 999)}, ItemRequest(stack_size=999)))
    v = session.read_values(game, store)
    assert v.has_backups
    assert v.inventories['Character'] == {'start': 600, 'max': 999}
    assert v.original_inventories['Character'] == {'start': 50, 'max': 240}
    assert v.items['Arrow']['stack'] == 999
    assert v.original_items['Arrow']['stack'] == 100


def test_apply_from_original_is_not_cumulative(game, store):
    apply(game, store, Config({'Character': (600, 999)}, ItemRequest(stack_size=999, durability=1000)))
    apply(game, store, Config({}, ItemRequest(stack_size=500)))
    v = session.read_values(game, store)
    assert v.inventories['Character'] == {'start': 50, 'max': 240}  # not in the new settings: back to original
    assert v.items['Arrow']['stack'] == 500  # lowered from 999: starts again from the original 100
    assert v.items['Sword']['durability'] == 100


def test_apply_on_top_keeps_earlier_changes(game, store):
    apply(game, store, Config({'Character': (600, 999)}, ItemRequest()))
    apply(game, store, Config({}, ItemRequest(stack_size=500)), from_original=False)
    v = session.read_values(game, store)
    assert v.inventories['Character'] == {'start': 600, 'max': 999}
    assert v.items['Arrow']['stack'] == 500


def test_apply_with_nothing_to_do(game, store):
    lines = apply(game, store, Config({}, ItemRequest()))
    assert any('nothing to change' in line.lower() for line in lines)


def test_apply_with_empty_settings_restores_the_original(game, store):
    before = {p: p.read_bytes() for p in game.rglob('*.paz')}
    apply(game, store, Config({'Character': (600, 999)}, ItemRequest(stack_size=999)))
    apply(game, store, Config({}, ItemRequest()))
    assert {p: p.read_bytes() for p in game.rglob('*.paz')} == before


def test_revert(game, store):
    before = {p: p.read_bytes() for p in game.rglob('*.paz')}
    apply(game, store, Config({'Character': (600, 999)}, ItemRequest(durability=1000)))
    session.revert(game, store)
    assert {p: p.read_bytes() for p in game.rglob('*.paz')} == before


def test_infer_config_from_a_patched_game(game, store):
    applied = Config({'Character': (600, 999)},
                     ItemRequest(stack_size=999, stacks={'Herb': 7}, durability=1000, cooldown_seconds=1))
    apply(game, store, applied)
    inferred = session.infer_config(session.read_values(game, store))
    assert inferred.inventories == {'Character': (600, 999)}
    assert inferred.items.stack_size == 999
    assert inferred.items.stacks == {'Herb': 7}
    assert inferred.items.durability == 1000
    assert inferred.items.cooldown_seconds == 1
    # Applying what was inferred gives the same game.
    after = {p: p.read_bytes() for p in game.rglob('*.paz')}
    apply(game, store, inferred)
    v = session.read_values(game, store)
    apply(game, store, applied)
    assert session.read_values(game, store) == v
    assert {p: p.read_bytes() for p in game.rglob('*.paz')} == after


def test_infer_config_of_an_unpatched_game(game, store):
    assert session.infer_config(session.read_values(game, store)) == Config({}, ItemRequest())


def test_preview_follows_the_patch_rules():
    req = ItemRequest(stack_size=999, stacks={'arrow': 5000}, durability=1000, durabilities={'Sword': 50},
                      cooldown_seconds=1, cooldowns={'Necklace': 60})
    p = session.preview
    assert p('Arrow', {'stack': 100}, req) == {'stack': 5000}
    assert p('Gem', {'stack': 1}, req) == {'stack': 1}  # single items stay single
    assert p('Gold', {'stack': 9 * 10 ** 18}, req) == {'stack': 9 * 10 ** 18}  # never lowered
    assert p('Herb', {'stack': 5}, req) == {'stack': 999}
    assert p('Sword', {'stack': 1, 'durability': 100}, req) == {'stack': 1, 'durability': 50}
    assert p('Helm', {'stack': 1, 'durability': 40}, req) == {'stack': 1, 'durability': 1000}
    assert p('Apple', {'stack': 50, 'cooldown_seconds': 30.0}, req)['cooldown_seconds'] == 1
    assert p('Necklace', {'stack': 1, 'cooldown_seconds': 1800.0}, req)['cooldown_seconds'] == 60
    assert p('Pill', {'stack': 1, 'cooldown_seconds': 0.5}, req)['cooldown_seconds'] == 0.5  # never raised
    assert p('Pill', {'stack': 1, 'cooldown_seconds': 0.5}, ItemRequest(cooldown_seconds=0))['cooldown_seconds'] == 0.001


def test_preview_matches_what_apply_writes(game, store):
    req = ItemRequest(stack_size=60, stacks={'Herb': 3}, durability=70, cooldown_seconds=0)
    original = session.read_values(game, store).items
    apply(game, store, Config({}, req))
    now = session.read_values(game, store).items
    assert {n: session.preview(n, v, req) for n, v in original.items()} == now
