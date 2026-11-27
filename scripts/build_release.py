"""Build crimson-bag.exe and the release zip.

Usage (from the repository root, with the dev venv active):
    pip install -e .[release]
    python scripts/build_release.py

Output: dist/crimson-bag.exe and dist/crimson-desert-mod-v<version>-windows.zip
containing the .exe, config.json (the sample config) and README.txt.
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
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--onefile', '--console', '--clean', '--noconfirm',
                    '--name', 'crimson-bag', '--paths', str(ROOT / 'src'),
                    '--distpath', str(dist), '--workpath', str(build), '--specpath', str(build),
                    str(ROOT / 'scripts' / 'entry.py')], check=True)
    exe = dist / 'crimson-bag.exe'
    out = dist / f'crimson-desert-mod-v{__version__}-windows.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(exe, 'crimson-desert-mod/crimson-bag.exe')
        z.writestr('crimson-desert-mod/config.json', SAMPLE_CONFIG)
        z.writestr('crimson-desert-mod/README.txt',
                   (ROOT / 'scripts' / 'README.txt').read_text(encoding='utf-8').replace('\n', '\r\n'))
    shutil.rmtree(build, ignore_errors=True)
    print(f'Built {exe} ({exe.stat().st_size // 1024} KiB)')
    print(f'Built {out} ({out.stat().st_size // 1024} KiB)')


if __name__ == '__main__':
    main()
