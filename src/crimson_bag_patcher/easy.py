"""Double-click mode for players who don't use a terminal.

When the tool starts with no arguments (for example by double-clicking
crimson-bag.exe), it works with `config.json` next to the program:
  * if the file is missing, it writes the sample config there and explains
    how to edit it;
  * otherwise it applies the file, asking for confirmation first.
The window stays open at the end, so the player can read the result.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable

CONFIG_NAME = 'config.json'

#: Same content as examples/sample.json (a test keeps them identical).
SAMPLE_CONFIG = '''{
  "_comment": "Sample config showing every option. Run: crimson-bag apply examples/sample.json. Delete anything you don't want to change.",

  "_inventories": "Slot limits per inventory: in game, size = start + expansions bought, capped at max. Leave out start or max to keep the game's value.",
  "Character": {"start": 600, "max": 999},
  "CampWareHouse": {"max": 2000},
  "Wagon": {"start": 12},

  "_stacks": "item_stack_size raises every stackable item below it. item_stacks sets exact values per item and wins.",
  "item_stack_size": 999,
  "item_stacks": {"Arrow": 5000, "Apple": 200},

  "_durability": "item_durability raises gear durability below it (vanilla: weapons 100, shields and tools 50, plate armor 40, fabric armor 25). item_durabilities sets exact values per item and wins.",
  "item_durability": 1000,
  "item_durabilities": {"Equip_Pickaxe": 5000},

  "_cooldowns": "item_cooldown_seconds lowers every item cooldown above it (0 means effectively none). item_cooldowns sets exact seconds per item and wins.",
  "item_cooldown_seconds": 1,
  "item_cooldowns": {"Tarif_Necklace": 60}
}
'''


def program_dir() -> Path:
    """Folder of the .exe when frozen by PyInstaller, else the current folder."""
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path.cwd()


def run(main: Callable, folder: Path, pause: bool) -> int:
    """Apply `folder/config.json`, creating it from the sample if missing."""
    config = folder / CONFIG_NAME
    try:
        if not config.exists():
            config.write_text(SAMPLE_CONFIG, encoding='utf-8')
            print(f'Created {config}')
            print('Open it in a text editor (Notepad works), set the values you want,')
            print('save it, then run this program again.')
            print('To undo every change later, run:  crimson-bag revert')
            code = 0
        else:
            print(f'Using {config}')
            code = main(['apply', str(config)])
    except KeyboardInterrupt:
        code = 1
    if pause:
        try:
            input('\nPress Enter to close...')
        except EOFError:
            pass
    return code
