import json
from pathlib import Path

from crimson_bag_patcher import cli, easy
from crimson_bag_patcher.config import load_config

ROOT = Path(__file__).resolve().parents[1]


def test_sample_matches_examples_file():
    assert easy.SAMPLE_CONFIG == (ROOT / 'examples' / 'sample.json').read_text(encoding='utf-8').replace('\r\n', '\n')


def test_sample_is_a_valid_config(tmp_path):
    p = tmp_path / 'c.json'
    p.write_text(easy.SAMPLE_CONFIG, encoding='utf-8')
    c = load_config(p)
    assert c.inventories['Character'] == (600, 999)
    assert c.items.stack_size == 999 and c.items.durability == 1000


def test_first_run_writes_config(tmp_path):
    calls = []
    assert easy.run(lambda a: calls.append(a) or 0, tmp_path, pause=False) == 0
    assert (tmp_path / 'config.json').read_text(encoding='utf-8') == easy.SAMPLE_CONFIG
    assert calls == []  # nothing applied on the first run


def test_second_run_applies_config(tmp_path):
    (tmp_path / 'config.json').write_text(json.dumps({'item_stack_size': 50}), encoding='utf-8')
    calls = []
    assert easy.run(lambda a: calls.append(a) or 7, tmp_path, pause=False) == 7
    assert calls == [['apply', str(tmp_path / 'config.json')]]


def test_pause_waits_for_enter(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr('builtins.input', lambda prompt='': asked.append(prompt) or '')
    easy.run(lambda a: 0, tmp_path, pause=True)
    assert asked


def test_no_arguments_uses_easy_mode(tmp_path, monkeypatch):
    monkeypatch.setattr(easy, 'program_dir', lambda: tmp_path)
    assert cli.main([]) == 0
    assert (tmp_path / 'config.json').exists()
