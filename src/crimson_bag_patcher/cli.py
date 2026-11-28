"""Command line: `crimson-bag status | patch | apply | stack | durability | cooldown | dump | revert | gui`."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import List, Optional

from . import __version__
from .backup import BackupStore, default_backup_dir
from .config import dump, load_config
from .game import decode_entry, find_game_dir, find_inventory_tables, is_game_running
from .items import ItemRequest, current_values as item_values, find_item_tables, plan_items
from .patcher import apply, plan
from .tables import LIMIT, read_limits


def _slot_count(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError('must be a whole number')
    if not 1 <= value <= LIMIT:
        raise argparse.ArgumentTypeError(f'must be between 1 and {LIMIT}')
    return value


class _Progress:
    """Prints a single updating progress line while a big .paz is hashed."""

    def __init__(self):
        self.last = 0.0

    def __call__(self, name: str, done: int, total: int) -> None:
        now = time.monotonic()
        if now - self.last >= 0.5 or done == total:
            self.last = now
            print(f'\r  reading {name}: {done * 100 // max(total, 1):3d}%', end='' if done < total else '\n', flush=True)


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog='crimson-bag', description='Change inventory slot limits in Crimson Desert.')
    p.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    p.add_argument('--game', type=Path, help='game folder (default: found through Steam)')
    p.add_argument('--backup-dir', type=Path, default=None, help=f'where backups go (default: {default_backup_dir()})')
    sub = p.add_subparsers(dest='command', required=True)

    s = sub.add_parser('status', help='show slot limits')
    s.add_argument('--inventory', default='Character', help='inventory to show (default: Character)')
    s.add_argument('--all', action='store_true', help='show every inventory')

    s = sub.add_parser('patch', help='set slot limits (backs up first)')
    s.add_argument('--inventory', default='Character', help='inventory to change (default: Character, the bag)')
    s.add_argument('--start', type=_slot_count, help='starting slot count')
    s.add_argument('--max', type=_slot_count, dest='maximum', help='maximum slot count')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('apply', help='set slot limits from a JSON config (backs up first)')
    s.add_argument('config', type=Path, help='JSON file: {"Character": {"start": 600, "max": 999}, ...}')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('stack', help='raise every stackable item to a stack size (backs up first)')
    s.add_argument('size', type=int, help='new stack size, e.g. 999')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('durability', help='raise every gear durability to a value (backs up first)')
    s.add_argument('value', type=int, help='new durability, e.g. 1000 (weapons are 100 by default)')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('cooldown', help='lower every item cooldown to at most this many seconds (backs up first)')
    s.add_argument('seconds', type=float, help='new longest cooldown, e.g. 0')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('dump', help="write the game's current limits to an editable JSON config")
    s.add_argument('-o', '--output', type=Path, default=Path('inventory.json'), help='file to write (default: inventory.json)')
    s.add_argument('--items', action='store_true', help="also write every item's stack size, durability and cooldown")

    s = sub.add_parser('revert', aliases=['restore'], help='undo every change: put the original game files back')
    s.add_argument('--list', action='store_true', help='only show what would be put back')
    s.add_argument('--force', action='store_true', help='revert even if the game was updated since the backup')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')

    s = sub.add_parser('gui', help='open the settings window')
    s.add_argument('--config', type=Path, default=None, help='settings file (default: config.json next to the program)')
    return p


def _confirm(question: str) -> bool:
    try:
        return input(f'{question} [y/N] ').strip().lower() in ('y', 'yes')
    except EOFError:
        return False


def _status(game: Path, inventory: str, show_all: bool) -> int:
    tables = find_inventory_tables(game)
    if not tables:
        print('No inventory tables found.', file=sys.stderr)
        return 1
    print(f'{"table":44} {"inventory":28} {"start":>6} {"max":>6}')
    shown = 0
    for t in tables:
        body = decode_entry(t.body)
        for row in t.rows:
            if show_all or row.name.lower() == inventory.lower():
                lim = read_limits(body, row)
                print(f'{t.location + "/" + t.name:44} {row.name:28} {lim.start:6} {lim.max:6}')
                shown += 1
    if not shown:
        print(f'No inventory named {inventory!r}. Use --all to list them.', file=sys.stderr)
        return 1
    return 0


def _patch(game: Path, store: BackupStore, request, items: ItemRequest, yes: bool) -> int:
    try:
        changes = plan(find_inventory_tables(game), request) if request else []
        stacks = plan_items(find_item_tables(game), items) if not items.empty() else []
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    for c in changes:
        for r in c.rows:
            mark = '' if r.old != r.new else '  (unchanged)'
            print(f'  {c.table.location}/{c.table.name} {r.row.name}: '
                  f'start {r.old.start} -> {r.new.start}, max {r.old.max} -> {r.new.max}{mark}')
    for s in stacks:
        print(f'  {s.table.location}/{s.table.name}: {s.count("stack")} stack, '
              f'{s.count("durability")} durability, {s.count("cooldown")} cooldown changes')
    changes = changes + stacks
    if not any(c.needed for c in changes):
        print('Already set; nothing to do.')
        return 0
    print(f'Backups go to {store.root}')
    if not yes and not _confirm('Patch the game files?'):
        print('Cancelled.')
        return 1
    for paz in apply(changes, store, _Progress()):
        print(f'  patched {paz}')
    print('Done. `crimson-bag revert` (or Steam "Verify integrity of game files") undoes it.')
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if not argv:  # double-clicked: apply config.json next to the program
        from . import easy
        return easy.run(main, easy.program_dir(), pause=bool(getattr(sys, 'frozen', False)))
    args = _parser().parse_args(argv)
    if args.command == 'gui':
        from . import gui
        extra = [] if args.game is None else ['--game', str(args.game)]
        extra += [] if args.backup_dir is None else ['--backup-dir', str(args.backup_dir)]
        extra += [] if args.config is None else ['--config', str(args.config)]
        return gui.main(extra)
    try:
        game = find_game_dir(args.game)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 1
    print(f'Game: {game}')
    store = BackupStore(args.backup_dir or default_backup_dir(), game)

    if args.command == 'status':
        return _status(game, args.inventory, args.all)

    if args.command == 'dump':
        dump(find_inventory_tables(game), args.output,
             item_values(find_item_tables(game)) if args.items else None)
        print(f'Wrote {args.output}. Edit it, then run: crimson-bag apply {args.output}')
        return 0

    listing_only = args.command in ('revert', 'restore') and args.list
    if not listing_only and is_game_running():
        print('Close Crimson Desert first.', file=sys.stderr)
        return 1

    if args.command in ('patch', 'apply', 'stack', 'durability', 'cooldown'):
        request, items = {}, ItemRequest()
        if args.command == 'patch':
            if args.start is None and args.maximum is None:
                print('Give --start and/or --max.', file=sys.stderr)
                return 2
            request = {args.inventory: (args.start, args.maximum)}
        elif args.command == 'stack':
            items.stack_size = args.size
        elif args.command == 'durability':
            items.durability = args.value
        elif args.command == 'cooldown':
            items.cooldown_seconds = args.seconds
        else:
            try:
                config = load_config(args.config)
            except (OSError, ValueError) as e:
                print(e, file=sys.stderr)
                return 1
            request, items = config.inventories, config.items
        return _patch(game, store, request, items, args.yes)

    if args.command in ('revert', 'restore'):
        entries = store.entries()
        if not entries:
            print('No backups found.')
            return 1
        if args.list:
            print(f'Backups in {store.root}:')
            for r in store.restore_all(force=args.force, dry_run=True):
                print(f'  {r.path}: {r.status}')
            return 0
            return 1
        if not args.yes and not _confirm(f'Restore {len(entries)} file(s) from {store.root}?'):
            print('Cancelled.')
            return 1
        failed = False
        for r in store.restore_all(force=args.force):
            print(f'  {r.path}: {r.status}')
            failed |= r.status.startswith('skipped')
        return 1 if failed else 0
    return 2


if __name__ == '__main__':
    sys.exit(main())
