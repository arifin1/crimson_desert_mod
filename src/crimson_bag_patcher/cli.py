"""Command line: `crimson-bag status | patch | restore`."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import List, Optional

from . import __version__
from .backup import BackupStore, default_backup_dir
from .game import find_game_dir, find_inventory_tables, is_game_running
from .patcher import apply, plan
from .tables import LIMIT, read_limits
from .game import decode_entry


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

    s = sub.add_parser('restore', help='put the original game files back')
    s.add_argument('--force', action='store_true', help='restore even if the game was updated since the backup')
    s.add_argument('-y', '--yes', action='store_true', help='do not ask for confirmation')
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


def main(argv: Optional[List[str]] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        game = find_game_dir(args.game)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        return 1
    print(f'Game: {game}')
    store = BackupStore(args.backup_dir or default_backup_dir(), game)

    if args.command == 'status':
        return _status(game, args.inventory, args.all)

    if is_game_running():
        print('Close Crimson Desert first.', file=sys.stderr)
        return 1

    if args.command == 'patch':
        if args.start is None and args.maximum is None:
            print('Give --start and/or --max.', file=sys.stderr)
            return 2
        try:
            changes = plan(find_inventory_tables(game), args.inventory, args.start, args.maximum)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 1
        for c in changes:
            print(f'  {c.table.location}/{c.table.name} {c.row.name}: '
                  f'start {c.old.start} -> {c.new.start}, max {c.old.max} -> {c.new.max}')
        if not any(c.needed for c in changes):
            print('Already set; nothing to do.')
            return 0
        print(f'Backups go to {store.root}')
        if not args.yes and not _confirm('Patch the game files?'):
            print('Cancelled.')
            return 1
        for paz in apply(changes, store, _Progress()):
            print(f'  patched {paz}')
        print('Done. Steam "Verify integrity of game files" or `crimson-bag restore` undoes it.')
        return 0

    if args.command == 'restore':
        entries = store.entries()
        if not entries:
            print('No backups found.')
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
