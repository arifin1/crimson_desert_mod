# Crimson Desert Game Data Mod

![Crimson Desert Game Data Mod: bigger bag, stack sizes, durability, cooldowns](docs/media/header.png)

A command-line tool that edits **Crimson Desert**'s game data (PC, game version 2.06). It changes:
- the bag size and other inventory slot limits
- item stack sizes
- gear durability
- item cooldowns

Change the values in a settings window, or in one JSON file. The Python package is `crimson-bag-patcher`, the window is `crimson-bag-gui` (or `CrimsonDesertMod.exe`) and the command line is `crimson-bag`.

> Unofficial fan tool, not affiliated with Pearl Abyss. It is for single-player use. It edits game files, so it backs them up first. Use it at your own risk. Tested on game version **2.06**.

## Download (no Python needed)

1. Download `crimson-desert-mod-v<version>-windows.zip` from [Releases](https://github.com/arifin1/crimson_desert_mod/releases) and unzip it anywhere.
2. Close the game.
3. Double-click `CrimsonDesertMod.exe`, set the values you want and click **Apply to game**.
4. Start the game.

To undo everything, click **Revert game to original**, or use Steam's *Verify integrity of game files*.

If you'd rather edit a file: open `config.json` in Notepad, then double-click `crimson-bag.exe` and type `y`.

Windows SmartScreen may warn about the .exe because it isn't code-signed. Click *More info*, then *Run anyway*. You can also build it yourself from this source (see [Development](#development)).

## Settings window

![The Inventories tab](docs/media/window-inventories.png)

- **Inventories tab:** every inventory with its original slot limits, the limits in the game now, and the new ones. Double-click an inventory to change its start or max. Character is your bag.
- **Items tab:** at the top, one value for every item (stack size, durability, cooldown). Below it, all 8,000+ items with their original and new values, so you see exactly what will change. Search or filter the list, then double-click an item (or select several) to give it an exact value. Green rows change because of the top settings; blue rows have an exact value.
- **Apply to game:** backs up the files it changes, then patches them. Your settings are saved to `config.json` next to the program and load again next time.
- **Start from the original game values** (on by default): the game first goes back to its original files, then your settings are applied, so the game ends up exactly as the window shows. Turn it off to apply on top of what's in the game now.
- **Revert game to original:** puts the original files back. Your settings stay in the window.
- **First start:** with no `config.json`, the window fills itself in from the changes already in your game.
- **Load / Save settings:** the files are the same JSON the command line uses.

![The Items tab](docs/media/window-items.png)

## Install with Python

You need Python 3.10 or newer.

```
pip install git+https://github.com/arifin1/crimson_desert_mod
```

You can also clone the repository and run `pip install .` inside it. Then open the window with `crimson-bag-gui` (or `crimson-bag gui`).

## Quick start

Close the game first, then edit [examples/sample.json](examples/sample.json) and run:

```
crimson-bag apply examples/sample.json
```

The tool lists every change, asks for confirmation, backs up the files it will touch, and patches them. Start the game afterwards. To undo everything, run `crimson-bag revert`.

## Commands

```
crimson-bag status                         # bag limits
crimson-bag status --all                   # every inventory
crimson-bag patch --start 600 --max 999    # bag starts at 600, cap 999
crimson-bag patch --inventory CampWareHouse --max 2000
crimson-bag stack 999                      # every stackable item stacks to 999
crimson-bag durability 1000                # all gear durability at least 1000
crimson-bag cooldown 0                     # no item cooldown longer than 0 seconds
crimson-bag apply my.json                  # apply everything in a JSON config
crimson-bag dump -o my.json                # write current inventory values to edit
crimson-bag dump --items -o all.json       # also every item's stack, durability and cooldown
crimson-bag revert                         # undo everything: put the original files back
crimson-bag revert --list                  # show what revert would put back, change nothing
crimson-bag gui                            # open the settings window
```

| Option | Meaning |
| --- | --- |
| `--inventory NAME` | Which inventory `patch` changes. The default is `Character`, the bag. Use `status --all` to list the names. |
| `--start N` / `--max N` | Starting and maximum slot count, from 1 to 65535. The max can't be lower than the start. |
| `-y` | Don't ask for confirmation. |
| `--game DIR` | The game folder. By default the tool finds it through Steam. |
| `--backup-dir DIR` | Where backups go. The default is `%LOCALAPPDATA%\crimson-bag-patcher\backups`. |

You can also run the tool with `python -m crimson_bag_patcher ...`.

## JSON config

[examples/sample.json](examples/sample.json) shows every option:

```json
{
  "Character": {"start": 600, "max": 999},
  "CampWareHouse": {"max": 2000},

  "item_stack_size": 999,
  "item_stacks": {"Arrow": 5000, "Apple": 200},

  "item_durability": 1000,
  "item_durabilities": {"Equip_Pickaxe": 5000},

  "item_cooldown_seconds": 1,
  "item_cooldowns": {"Tarif_Necklace": 60}
}
```

| Key | What it does |
| --- | --- |
| *inventory name* | `{"start": N, "max": N}`. Either field can be left out to keep the game's value. |
| `item_stack_size` | Raises every stackable item below N to N. Single items such as gear stay at 1. Bigger stacks (money and similar) are never lowered. |
| `item_stacks` | Exact stack size per item. Wins over `item_stack_size`, and can make any item stack. |
| `item_durability` | Raises every gear durability below N to N (max 65535). Vanilla values: weapons 100, shields and tools 50, plate armor 40, fabric armor 25. |
| `item_durabilities` | Exact durability per item. |
| `item_cooldown_seconds` | Lowers every item cooldown above N seconds to N. Cooldowns are never raised. 0 is stored as 1 ms. |
| `item_cooldowns` | Exact cooldown in seconds per item. |

- **Names:** item and inventory names aren't case-sensitive. Use `dump --items` to see every item name with its current values. Unknown names are rejected before anything is written.
- **Comments:** keys starting with `_` are ignored, so you can put notes in a `_comment` key.
- **More examples:** [examples/inventory.json](examples/inventory.json) lists every inventory with its vanilla slot limits.

### How big will my bag be?

In game, bag size = **start + expansions you've bought**, up to **max**. The expansions are stored in your save. For example, with `--start 600 --max 999` and 190 expansions bought, the bag holds 790 slots.

### Revert

```
crimson-bag revert --list    # see what would be put back (works while the game runs)
crimson-bag revert           # undo every change
```

- **What it does:** copies the original archives back from the backups the tool made before its first patch. Each backup is checked against its SHA-256 first.
- **Backup location:** `%LOCALAPPDATA%\crimson-bag-patcher\backups`, or the folder given with `--backup-dir`.
- **After a game update:** a backup that no longer matches the game's index is skipped, because the update already replaced the file. `--force` restores it anyway.
- **Old name:** `restore` still works and does the same thing.
- **Without the tool:** Steam's *Verify integrity of game files* also undoes every change.

A game update will usually undo the changes too; run `apply` again afterwards.

## How it works

- **Where the values live:** they're in static-info tables (`inventory`, `iteminfo`) inside the game's `.paz` archives. The DLC carries its own copies (`inventory.dlc_01`, `iteminfo.dlc_01`) that override the base tables, so the tool patches every copy it finds.
- **Same size:** each table is stored LZ4-compressed. The tool re-encodes the edited table to **exactly** its old compressed size, so its place in the archive and the `0.pamt` index stay valid.
- **Same checksum:** the game checks every `.paz` against a checksum stored in `0.pamt`. That checksum, *PaChecksum*, is a variant of Bob Jenkins' lookup3, and its block mix can be inverted. After the edit, the tool overwrites one 12-byte block of unused zero padding so the archive's checksum comes out unchanged.
- **Untouched files:** no index or signature file (`0.pamt`, `meta/0.papgt`) is ever modified.

### Record layouts (2.06)

| Table | Field | Where |
| --- | --- | --- |
| `inventory` | key | u16 at +0 |
| `inventory` | start slots | u16 at +11 |
| `inventory` | max slots | u16 at +17 |
| `iteminfo` | key | u32 at +0 |
| `iteminfo` | max stack | u64 at +11 |
| `iteminfo` | durability (`maxEndurance`) | u8 `1`, **u16 durability**, u64 `40000`/`40001`, 2 zero bytes, then the repair list (u32 count, 12-byte entries starting with an item key). Gear only. |
| `iteminfo` | cooldown (`cooltime`) | u8 `1`, the **same u64 three times** (milliseconds), 2 zero bytes, then a u32 list count. Only items that have a cooldown. |

Item records vary in length, so durability and cooldown are found by the structure around them. Each pattern matches exactly once per item in 2.06: 1,013 items have durability and 672 have a cooldown.

## Development

```
pip install -e .[dev]
pytest
```

The tests build a tiny fake game install, so they don't need the real game. The window tests drive the real Tkinter window against it.

To build the Windows release (`dist/CrimsonDesertMod.exe`, `dist/crimson-bag.exe` and the zip):

```
pip install -e .[release]
python scripts/build_release.py
```

`crimson-bag.exe` run with no arguments goes into double-click mode (`easy.py`). It applies `config.json` next to the program, or writes the sample there first if the file is missing.

| Module | Purpose |
| --- | --- |
| `checksum.py` | PaChecksum, the inverse mix and the forging of the padding block |
| `pamt.py` | Reads the `.pamt` archive index (2.06 layout) |
| `lz4fit.py` | Re-encodes an LZ4 block to an exact size |
| `tables.py` | Static-info header parsing, and reading and writing slot limits |
| `items.py` | Item stack sizes, durability and cooldowns in `iteminfo` |
| `config.py` | Reads JSON configs and dumps the current values |
| `game.py` | Finds the game, its archive groups and the tables |
| `backup.py` | Keeps SHA-256-verified backups, plus restore |
| `patcher.py` | Plans and applies inventory changes and writes patched archives |
| `session.py` | What the window does, without UI code: reads original and current values, works out the settings already applied, previews results, applies and reverts |
| `gui.py` | The settings window (Tkinter, part of Python) |
| `cli.py` | The command line |
| `easy.py` | Double-click mode |

## Credits

This tool builds on research shared by the Crimson Desert modding community:
- [NattKh's Crimson Desert save editor and game mods](https://github.com/NattKh/CRIMSON-DESERT-SAVE-EDITOR-AND-GAME-MODS): the archive checksum chain and the save format
- [CrimsonDesertModdingTools](https://github.com/NattKh/CrimsonDesertModdingTools): the archive format and the table field names
- [CrimsonForge](https://github.com/hzeemr/crimsonforge): the PaChecksum algorithm
- [crimson-desert-unpacker](https://github.com/lazorr410/crimson-desert-unpacker): the archive layout

No code from these projects is included. The archive reader, checksum and patching code here were written from scratch for game version 2.06.

## License

MIT
