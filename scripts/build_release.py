"""Build crimson-bag.exe and the release zip.

Usage (from the repository root, with the dev venv active):
    pip install -e .[release]
    python scripts/build_release.py

Output: dist/CrimsonDesertMod.exe (the settings window), dist/crimson-bag.exe
(command line) and dist/crimson-desert-mod-v<version>-windows.zip containing
both, config.json (the sample config) and README.txt.
"""
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from crimson_bag_patcher import __version__  # noqa: E402
from crimson_bag_patcher.easy import SAMPLE_CONFIG  # noqa: E402


def main() -> None:
    dist, build = ROOT / 'dist', ROOT / 'build'
    for name, mode, entry in (('crimson-bag', '--console', 'entry.py'),
                              ('CrimsonDesertMod', '--windowed', 'gui_entry.py')):
        subprocess.run([sys.executable, '-m', 'PyInstaller', '--onefile', mode, '--clean', '--noconfirm',
                        '--name', name, '--paths', str(ROOT / 'src'),
                        '--distpath', str(dist), '--workpath', str(build), '--specpath', str(build),
                        str(ROOT / 'scripts' / entry)], check=True)
    exe, gui_exe = dist / 'crimson-bag.exe', dist / 'CrimsonDesertMod.exe'
    out = dist / f'crimson-desert-mod-v{__version__}-windows.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(gui_exe, 'crimson-desert-mod/CrimsonDesertMod.exe')
        z.write(exe, 'crimson-desert-mod/crimson-bag.exe')
        z.writestr('crimson-desert-mod/config.json', SAMPLE_CONFIG)
        z.writestr('crimson-desert-mod/README.txt',
                   (ROOT / 'scripts' / 'README.txt').read_text(encoding='utf-8').replace('\n', '\r\n'))
    shutil.rmtree(build, ignore_errors=True)
    for f in (gui_exe, exe):
        print(f'Built {f} ({f.stat().st_size // 1024} KiB)')
    print(f'Built {out} ({out.stat().st_size // 1024} KiB)')


if __name__ == '__main__':
    main()
