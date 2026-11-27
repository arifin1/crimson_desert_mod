"""Render the promo images for Nexus / GitHub into docs/media/.

    pip install pillow
    python scripts/make_media.py

header.png   1300x372   Nexus banner
1-features.png, 2-before-after.png, 3-config.png, 4-terminal.png   1920x1080 gallery
Uses Windows fonts (Segoe UI, Consolas). No game art is used.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs' / 'media'
FONTS = Path(r'C:\Windows\Fonts')

BG = (16, 14, 18)
PANEL = (30, 26, 32)
PANEL2 = (40, 34, 42)
RED = (196, 30, 58)
RED_DARK = (110, 16, 32)
TEXT = (238, 232, 230)
MUTED = (160, 150, 150)
GREEN = (110, 200, 120)
GOLD = (230, 180, 90)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def bold(size):
    return font('segoeuib.ttf', size)


def regular(size):
    return font('segoeui.ttf', size)


def mono(size):
    return font('consola.ttf', size)


def backdrop(w, h):
    """Dark background with a soft crimson glow from the left and a thin accent line."""
    img = Image.new('RGB', (w, h), BG)
    glow = Image.new('L', (w, h), 0)
    gd = ImageDraw.Draw(glow)
    for i in range(60):
        r = int(h * 1.4 * (1 - i / 60))
        gd.ellipse((-r // 2 - w // 6, h // 2 - r, r - w // 6, h // 2 + r), fill=int(70 * i / 60))
    img.paste(Image.new('RGB', (w, h), RED_DARK), mask=glow)
    d = ImageDraw.Draw(img)
    d.rectangle((0, h - 6, w, h), fill=RED)
    return img, d


def chip(d, x, y, text, f, fg=TEXT, bg=PANEL2, pad=(18, 8)):
    w = d.textlength(text, font=f)
    hgt = f.size + pad[1] * 2
    d.rounded_rectangle((x, y, x + w + pad[0] * 2, y + hgt + 4), radius=hgt // 2, fill=bg)
    d.text((x + pad[0], y + pad[1] - 2), text, font=f, fill=fg)
    return x + w + pad[0] * 2


def header():
    w, h = 1300, 372
    img, d = backdrop(w, h)
    d.text((60, 54), 'CRIMSON DESERT', font=bold(34), fill=RED)
    d.text((56, 92), 'Game Data Mod', font=bold(92), fill=TEXT)
    d.text((62, 212), 'Bigger bag  ·  Stack sizes  ·  Durability  ·  Cooldowns', font=regular(32), fill=MUTED)
    x = 62
    for t in ('One config file', 'Double-click to apply', 'One-command revert'):
        x = chip(d, x, 278, t, regular(24)) + 14
    # right side: the headline number
    d.text((1000, 70), 'BAG CAP', font=bold(26), fill=MUTED)
    d.text((990, 100), '240', font=bold(70), fill=MUTED)
    d.text((1112, 116), '→', font=bold(54), fill=RED)
    d.text((990, 178), '999+', font=bold(96), fill=TEXT)
    img.save(OUT / 'header.png')


def gallery_base(title, subtitle):
    img, d = backdrop(1920, 1080)
    d.text((100, 70), 'CRIMSON DESERT GAME DATA MOD', font=bold(30), fill=RED)
    d.text((96, 110), title, font=bold(76), fill=TEXT)
    d.text((100, 210), subtitle, font=regular(34), fill=MUTED)
    return img, d


def features():
    img, d = gallery_base('Change the limits you want', 'Everything in one JSON file, applied with a double-click.')
    cards = [
        ('Bag size', '240 → 999+', ['Start size and cap', 'Every inventory too:', 'warehouse, wagon, ship,', 'housing, DLC storage']),
        ('Stack sizes', '→ 999', ['All stackable items', 'or exact values per item', 'e.g. "Arrow": 5000']),
        ('Durability', '100 → 1000', ['Weapons, armor,', 'shields and tools', 'Only ever raised']),
        ('Cooldowns', '30 min → 1 s', ['Shorten or remove', 'item cooldowns', 'Only ever lowered']),
    ]
    x0, y0, cw, ch, gap = 100, 320, 410, 560, 30
    for i, (name, big, lines) in enumerate(cards):
        x = x0 + i * (cw + gap)
        d.rounded_rectangle((x, y0, x + cw, y0 + ch), radius=24, fill=PANEL)
        d.rectangle((x, y0 + 24, x + 8, y0 + 110), fill=RED)
        d.text((x + 40, y0 + 40), name, font=bold(44), fill=TEXT)
        d.text((x + 40, y0 + 120), big, font=bold(60), fill=GOLD)
        for j, line in enumerate(lines):
            d.text((x + 40, y0 + 250 + j * 52), line, font=regular(30), fill=MUTED)
    d.text((100, 920), 'Backs up every file first  ·  crimson-bag revert undoes everything  ·  Covers the DLC tables too',
           font=regular(32), fill=TEXT)
    img.save(OUT / '1-features.png')


def before_after():
    img, d = gallery_base('Vanilla vs. modded', 'Example values from the sample config. Set your own.')
    rows = [
        ('Bag (start / cap)', '50 / 240', '600 / 999'),
        ('Camp warehouse cap', '1000', '2000'),
        ('Wagon slots', '1 (cap 12)', '12'),
        ('Arrow stack', '100', '5000'),
        ('Other stackables', '5 – 100', '999'),
        ('Weapon durability', '100', '1000'),
        ('Plate armor durability', '40', '1000'),
        ('Accessory cooldowns', 'up to 2 h', '1 s'),
    ]
    x0, y0, w = 100, 310, 1720
    cols = (x0 + 40, x0 + 820, x0 + 1300)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 90), radius=18, fill=RED_DARK)
    for c, t in zip(cols, ('Setting', 'Vanilla', 'Modded')):
        d.text((c, y0 + 22), t, font=bold(38), fill=TEXT)
    for i, (a, b, c) in enumerate(rows):
        y = y0 + 100 + i * 80
        d.rounded_rectangle((x0, y, x0 + w, y + 70), radius=14, fill=PANEL if i % 2 == 0 else PANEL2)
        d.text((cols[0], y + 14), a, font=regular(34), fill=TEXT)
        d.text((cols[1], y + 14), b, font=regular(34), fill=MUTED)
        d.text((cols[2], y + 12), c, font=bold(36), fill=GREEN)
    img.save(OUT / '2-before-after.png')


def code_window(d, x, y, w, h, title, lines, f, colorize):
    d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=(22, 20, 26))
    d.rounded_rectangle((x, y, x + w, y + 56), radius=18, fill=PANEL2)
    d.rectangle((x, y + 38, x + w, y + 56), fill=PANEL2)
    for i, c in enumerate(((237, 106, 94), (245, 191, 79), (98, 197, 84))):
        d.ellipse((x + 24 + i * 32, y + 18, x + 44 + i * 32, y + 38), fill=c)
    d.text((x + 140, y + 12), title, font=regular(26), fill=MUTED)
    lh = int(f.size * 1.45)
    for i, line in enumerate(lines):
        colorize(d, x + 36, y + 80 + i * lh, line, f)


def config_image():
    img, d = gallery_base('One file to edit', 'Open config.json in Notepad, set your values, double-click crimson-bag.exe.')
    lines = [
        '{',
        '  "Character": {"start": 600, "max": 999},',
        '  "CampWareHouse": {"max": 2000},',
        '  "Wagon": {"start": 12},',
        '',
        '  "item_stack_size": 999,',
        '  "item_stacks": {"Arrow": 5000, "Apple": 200},',
        '',
        '  "item_durability": 1000,',
        '  "item_durabilities": {"Equip_Pickaxe": 5000},',
        '',
        '  "item_cooldown_seconds": 1,',
        '  "item_cooldowns": {"Tarif_Necklace": 60}',
        '}',
    ]

    def colorize(d, x, y, line, f):
        import re
        pos = 0
        for m in re.finditer(r'"[^"]*"|\d+', line):
            d.text((x + d.textlength(line[:pos], font=f), y), line[pos:m.start()], font=f, fill=TEXT)
            tok = m.group(0)
            is_key = tok.startswith('"') and line[m.end():m.end() + 1] == ':'
            color = (240, 130, 140) if is_key else ((150, 210, 140) if tok.startswith('"') else GOLD)
            d.text((x + d.textlength(line[:m.start()], font=f), y), tok, font=f, fill=color)
            pos = m.end()
        d.text((x + d.textlength(line[:pos], font=f), y), line[pos:], font=f, fill=TEXT)

    code_window(d, 100, 280, 1720, 770, 'config.json', lines, mono(33), colorize)
    img.save(OUT / '3-config.png')


def terminal_image():
    img, d = gallery_base('Safe by design', 'Backs up first, keeps the archive checksums intact, never touches signed files.')
    lines = (OUT / 'terminal.txt').read_text(encoding='utf-8').splitlines()

    def colorize(d, x, y, line, f):
        color = TEXT
        if line.startswith('>'):
            color = GOLD
        elif line.startswith('Done') or 'patched' in line:
            color = GREEN
        elif line.startswith('  ') and '->' in line or 'changes' in line:
            color = (200, 200, 210)
        elif line.startswith(('Game', 'Backups', 'Patch')):
            color = MUTED
        d.text((x, y), line, font=f, fill=color)

    code_window(d, 100, 280, 1720, 770, 'crimson-bag.exe', lines, mono(25), colorize)
    img.save(OUT / '4-terminal.png')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    header()
    features()
    before_after()
    config_image()
    terminal_image()
    for p in sorted(OUT.glob('*.png')):
        print(p, Image.open(p).size)


if __name__ == '__main__':
    main()
