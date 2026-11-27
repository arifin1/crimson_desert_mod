# Crimson Desert Inventory Mod

A command-line tool for changing the bag size, other inventory slot limits and item stack sizes in **Crimson Desert** (PC, game version 2.06). The Python package is `crimson-bag-patcher` and the command is `crimson-bag`.

The game normally caps the character bag at 240 slots. With this tool you can set both the starting size and the maximum, for the bag or for any other inventory, such as the camp warehouse, the wagon or housing storage.

> Unofficial fan tool, not affiliated with Pearl Abyss. It is for single-player use. It edits game files, so it backs them up first. Use it at your own risk.

## Install

You need Python 3.10 or newer.

```
pip install git+https://github.com/arifin1/crimson_desert_mod
```

You can also clone the repository and run `pip install .` inside it.

## Use

Close the game first.

```
crimson-bag status                         # bag limits
crimson-bag status --all                   # every inventory
crimson-bag patch --start 600 --max 999    # bag starts at 600, cap 999
crimson-bag patch --max 999                # only raise the cap
crimson-bag patch --inventory CampWareHouse --max 2000
crimson-bag stack 999                      # every stackable item stacks to 999
crimson-bag restore                        # put the original files back
```

| Option | Meaning |
| --- | --- |
| `--inventory NAME` | Which inventory to change. The default is `Character`, the bag. Use `status --all` to list the names. |
| `--start N` | Starting slot count, from 1 to 65535. |
| `--max N` | Maximum slot count, from 1 to 65535. It can't be lower than the start. |
| `-y` | Don't ask for confirmation. |
| `--game DIR` | The game folder. By default the tool finds it through Steam. |
| `--backup-dir DIR` | Where backups go. The default is `%LOCALAPPDATA%\crimson-bag-patcher\backups`. |

You can also run the tool with `python -m crimson_bag_patcher â€¦`.

### JSON config

To set several inventories at once, put them in a JSON file:

```json
{
  "Character": {"start": 600, "max": 999},
  "CampWareHouse": {"max": 2000},
  "Wagon": {"start": 12},
  "item_stack_size": 999,
  "item_stacks": {"Arrow": 5000, "Apple": 200}
}
```

```
crimson-bag dump -o inventory.json     # write your current values to edit
crimson-bag dump --items -o all.json   # also list every item's stack size
crimson-bag apply inventory.json       # apply everything in the file
```

- **Fields:** each entry takes `start`, `max` or both. A field you leave out keeps the game's value.
- **Stacks:** `item_stack_size` raises every stackable item below that size to it. Single items such as gear stay at 1, and bigger stacks (money and similar) are never lowered.
- **Per-item stacks:** `item_stacks` sets exact stack sizes by item name (not case-sensitive), and wins over `item_stack_size`. It can make any item stack, gear included. Use `dump --items` to see every item name.
- **Comments:** keys starting with `_` are ignored, so you can put notes in a `_comment` key.
- **Example:** [examples/inventory.json](examples/inventory.json) lists every inventory with its vanilla value, except the bag, which is set to 600/999.

### How big will my bag be?

In game, bag size = **start + expansions you've bought**, up to **max**. The expansions are stored in your save. For example, with `--start 600 --max 999` and 190 expansions bought, the bag holds 790 slots.

### Undo

Run `crimson-bag restore`. Steam's *Verify integrity of game files* also undoes the change.

A game update will usually undo it too; just run `patch` again afterwards.

## How it works

- The bag limits live in the `inventory` static-info table, inside the archive group `0008`. The DLC carries its own copy, `inventory.dlc_01`, which overrides the base table. The tool patches every copy it finds.
- The table is stored LZ4-compressed inside a `.paz` archive. The tool re-encodes the edited table to **exactly** its old compressed size, so its place in the archive and the `0.pamt` index stay valid.
- The game checks every `.paz` against a checksum stored in `0.pamt`. That checksum, *PaChecksum*, is a variant of Bob Jenkins' lookup3, and its block mix can be inverted. After the edit, the tool overwrites one 12-byte block of unused zero padding so the archive's checksum comes out unchanged.
- No index or signature file (`0.pamt`, `meta/0.papgt`) is ever modified.

Field layout of an inventory record: the u16 key is at offset 0, the start slot count (u16) at +11 and the max slot count (u16) at +17. The rest of the record isn't decoded yet.

Item records (`iteminfo`, with a DLC copy `iteminfo.dlc_01`) start with the u32 item key, and the u64 at +11 is the maximum stack size.

## Development

```
pip install -e .[dev]
pytest
```

The tests build a tiny fake game install, so they don't need the real game.

| Module | Purpose |
| --- | --- |
| `checksum.py` | PaChecksum, the inverse mix and the forging of the padding block |
| `pamt.py` | Reads the `.pamt` archive index (2.06 layout) |
| `lz4fit.py` | Re-encodes an LZ4 block to an exact size |
| `items.py` | Item stack sizes in `iteminfo` |
| `config.py` | Reads JSON configs and dumps the current values |
| `tables.py` | Static-info header parsing, and reading and writing slot limits |
| `game.py` | Finds the game, its archive groups and the inventory tables |
| `backup.py` | Keeps SHA-256-verified backups, plus restore |
| `patcher.py` | Plans and applies a change |
| `cli.py` | The command line |

## License

MIT
