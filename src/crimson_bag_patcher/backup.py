"""Backups of the original .paz files, so every patch can be undone.

A backup is taken the first time a .paz is patched and never overwritten
while it still matches the game. If a game update changed the group's
0.pamt since the backup was made, the old backup no longer fits that index;
the current .paz is then the new original and is backed up again.

Note that a patched .paz has the same PaChecksum as the original by design,
so backups are identified by SHA-256 instead.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional


def default_backup_dir() -> Path:
    base = os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_DATA_HOME') or str(Path.home() / '.local' / 'share')
    return Path(base) / 'crimson-bag-patcher' / 'backups'


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class RestoreResult:
    path: str
    status: str  # "restored", "would restore", "unchanged", "skipped: <reason>"


class BackupStore:
    """Backups for one game install, kept under `root` with a manifest."""

    def __init__(self, root: Path, game: Path):
        self.root = Path(root)
        self.game = Path(game)
        self.manifest_path = self.root / 'manifest.json'

    def _load(self) -> Dict[str, dict]:
        if self.manifest_path.is_file():
            return json.loads(self.manifest_path.read_text(encoding='utf-8')).get('files', {})
        return {}

    def _save(self, files: Dict[str, dict]) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        tmp = self.manifest_path.with_suffix('.tmp')
        tmp.write_text(json.dumps({'game': str(self.game), 'files': files}, indent=1), encoding='utf-8')
        os.replace(tmp, self.manifest_path)

    def _rel(self, path: Path) -> str:
        return Path(path).resolve().relative_to(self.game.resolve()).as_posix()

    def backup_path(self, rel: str) -> Path:
        return self.root / rel

    def ensure(self, paz: Path) -> Path:
        """Make sure an up-to-date backup of `paz` exists; return its path."""
        rel = self._rel(paz)
        pamt = Path(paz).parent / '0.pamt'
        files = self._load()
        info = files.get(rel)
        dst = self.backup_path(rel)
        pamt_hash = sha256_file(pamt)
        if info and info['pamt_sha256'] == pamt_hash and dst.is_file() and dst.stat().st_size == info['size']:
            return dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + '.partial')
        shutil.copy2(paz, tmp)
        digest = sha256_file(tmp)
        if digest != sha256_file(paz):
            tmp.unlink()
            raise IOError(f'backup of {paz} did not verify')
        os.replace(tmp, dst)
        files[rel] = {'sha256': digest, 'size': dst.stat().st_size, 'pamt_sha256': pamt_hash}
        self._save(files)
        return dst

    def entries(self) -> Dict[str, dict]:
        return self._load()

    def original(self, paz: Path, _pamt_hashes: Optional[Dict[Path, str]] = None) -> Optional[Path]:
        """The backup of `paz` if it still belongs to the installed game, else None.

        A backup belongs to the game while the group's 0.pamt is unchanged
        (no game update since). Only the size is checked here, not the full
        SHA-256, so this is cheap enough to call when reading values.
        `_pamt_hashes` caches 0.pamt hashes between calls."""
        try:
            rel = self._rel(paz)
        except ValueError:
            return None
        info = self._load().get(rel)
        dst = self.backup_path(rel)
        if not info or not dst.is_file() or dst.stat().st_size != info['size']:
            return None
        pamt = Path(paz).parent / '0.pamt'
        cache = _pamt_hashes if _pamt_hashes is not None else {}
        if pamt not in cache:
            cache[pamt] = sha256_file(pamt)
        return dst if cache[pamt] == info['pamt_sha256'] else None

    def restore_all(self, force: bool = False, dry_run: bool = False) -> List[RestoreResult]:
        """Copy every backup back into the game folder.

        A backup is skipped if the group's 0.pamt changed since it was taken
        (a game update), unless `force` is set. With `dry_run`, nothing is
        copied and the would-be result is reported as "would restore".
        """
        results = []
        for rel, info in self._load().items():
            src, dst = self.backup_path(rel), self.game / rel
            if not src.is_file() or sha256_file(src) != info['sha256']:
                results.append(RestoreResult(rel, 'skipped: backup missing or damaged'))
                continue
            if not force and sha256_file(dst.parent / '0.pamt') != info['pamt_sha256']:
                results.append(RestoreResult(rel, 'skipped: game was updated since the backup'))
                continue
            if dst.is_file() and sha256_file(dst) == info['sha256']:
                results.append(RestoreResult(rel, 'unchanged'))
                continue
            if dry_run:
                results.append(RestoreResult(rel, 'would restore'))
                continue
            shutil.copy2(src, dst)
            results.append(RestoreResult(rel, 'restored'))
        return results
