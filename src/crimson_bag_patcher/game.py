"""Locating the game, its archive groups and its inventory tables.

The base game keeps the inventory table in one group (currently `0008`).
The DLC folder (`dlc/dlc_01/...`) carries its own copy named
`inventory.dlc_01`, which overrides rows of the base table. Both copies need
the same change, so everything here works on every table it finds.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import lz4.block

from .pamt import Entry, Pamt, read_pamt
from .tables import Row, parse_header

GAME_FOLDER = 'Crimson Desert'
EXE_NAME = 'CrimsonDesert.exe'


@dataclass
class InventoryTable:
    """One inventory table (base or DLC) and where it is stored."""
    name: str
    pamt: Pamt
    body: Entry
    header: Entry
    rows: List[Row]
    location: str  # group folder relative to the game folder, e.g. "dlc/dlc_01/0008"

    def row(self, name: str) -> Optional[Row]:
        wanted = name.lower()
        return next((r for r in self.rows if r.name.lower() == wanted), None)


def steam_libraries() -> List[Path]:
    """Steam library folders listed in libraryfolders.vdf (Windows/Linux)."""
    roots = [Path(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')) / 'Steam',
             Path.home() / '.steam' / 'steam', Path.home() / '.local' / 'share' / 'Steam']
    libs: List[Path] = []
    for root in roots:
        vdf = root / 'steamapps' / 'libraryfolders.vdf'
        if vdf.is_file():
            for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(encoding='utf-8', errors='replace')):
                libs.append(Path(m.group(1).replace('\\\\', '\\')))
        if root.is_dir():
            libs.append(root)
    seen, out = set(), []
    for lib in libs:
        key = str(lib).lower()
        if key not in seen:
            seen.add(key)
            out.append(lib)
    return out


def is_game_dir(path: Path) -> bool:
    return any((p / '0.pamt').is_file() for p in Path(path).glob('[0-9][0-9][0-9][0-9]'))


def find_game_dir(explicit: Optional[Path] = None) -> Path:
    """Return the game folder: `explicit` if given, else search Steam."""
    if explicit:
        if not is_game_dir(explicit):
            raise FileNotFoundError(f'{explicit} does not look like a Crimson Desert install')
        return Path(explicit)
    for lib in steam_libraries():
        candidate = lib / 'steamapps' / 'common' / GAME_FOLDER
        if is_game_dir(candidate):
            return candidate
    raise FileNotFoundError('Crimson Desert not found in any Steam library; pass --game <folder>')


def group_dirs(game: Path) -> List[Path]:
    """Every archive group: `NNNN/` and `dlc/<name>/NNNN/`."""
    groups = sorted(p for p in Path(game).glob('[0-9][0-9][0-9][0-9]') if (p / '0.pamt').is_file())
    groups += sorted(p for p in Path(game).glob('dlc/*/[0-9][0-9][0-9][0-9]') if (p / '0.pamt').is_file())
    return groups


def read_entry(entry: Entry) -> bytes:
    """Return an entry's stored bytes, exactly as they are in the .paz."""
    with open(entry.paz_path, 'rb') as f:
        f.seek(entry.offset)
        data = f.read(entry.stored_size)
    if len(data) != entry.stored_size:
        raise ValueError(f'{entry.path}: archive is truncated')
    return data


def decode_entry(entry: Entry) -> bytes:
    """Return an entry's contents (decompressed)."""
    if entry.encrypted:
        raise ValueError(f'{entry.path} is encrypted; not supported')
    raw = read_entry(entry)
    return lz4.block.decompress(raw, uncompressed_size=entry.size) if entry.compressed else raw


def find_inventory_tables(game: Path, groups: Optional[Iterable[Path]] = None,
                          stem: str = 'inventory') -> List[InventoryTable]:
    """Find every copy of a static-info table (default: inventory), base first, then DLC."""
    pattern = re.compile(r'(^|/)(' + re.escape(stem) + r'(\.[^/]+)?)\.staticinfobody$')
    tables = []
    for group in groups if groups is not None else group_dirs(game):
        try:
            # The index lists every extension it uses, whole, in its extension
            # table. Skipping groups without this one avoids parsing ~4 million
            # entries (30+ s) for the two groups that hold tables.
            if b'staticinfobody' not in (Path(group) / '0.pamt').read_bytes():
                continue
            pamt = read_pamt(group)
        except Exception:  # an index we cannot read cannot hold our table either
            continue
        by_path: Dict[str, Entry] = {e.path: e for e in pamt.entries}
        for path, body in by_path.items():
            m = pattern.search(path)
            if not m:
                continue
            header = by_path.get(path[:-len('body')] + 'header')
            if header is None:
                continue
            try:
                location = Path(group).resolve().relative_to(Path(game).resolve()).as_posix()
            except ValueError:
                location = Path(group).as_posix()
            tables.append(InventoryTable(m.group(2), pamt, body, header,
                                         parse_header(decode_entry(header)), location))
    return tables


def is_game_running() -> bool:
    """True if CrimsonDesert.exe is running (Windows only; False elsewhere)."""
    if sys.platform != 'win32':
        return False
    try:
        out = subprocess.run(['tasklist', '/FI', f'IMAGENAME eq {EXE_NAME}', '/NH'],
                             capture_output=True, text=True, timeout=15).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return EXE_NAME.lower() in out.lower()
