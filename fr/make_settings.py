"""La page « Options » du jeu (oracles-disasm/code/crossworldSettings.s) : les cinq drapeaux, puis deux petits écrans
(fr/reglages.txt), la barre d'état en haut sur l'un, en bas sur l'autre. Un seul mot, le titre, écrit dans chaque langue.

La ROM de 2 Mo n'a qu'une langue : pas de drapeaux, et le titre dans la langue de --lang (ou ZOC_LANG).

Écrit oracles-disasm/code/crossworldSettingsGfx.s : les dessins compressés (decompressGraphics), les couleurs, les cadres.

Usage : python fr/make_settings.py [--lang=xx] [APERCU.png]
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

import lang as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISASM = os.path.join(ROOT, 'oracles-disasm')
sys.path.insert(0, os.path.join(DISASM, 'tools', 'build'))
import tightText  # noqa: E402

W, H = 160, 144
SHIFT = 4                       # tout l'écran est décalé de 4 pixels (SCX) : drapeaux et petits écrans sont centrés
TITLES = {'en': 'OPTIONS', 'fr': 'OPTIONS', 'de': 'OPTIONEN', 'it': 'OPZIONI', 'es': 'OPCIONES'}
TITLE_COLUMN, TITLE_WIDTH = 4, 11       # en tuiles, sur deux rangées
FLAG_STEP, COLUMNS, COLS, ROWS = 4, (2, 11), 6, 5
LAYOUTS = {'8': (2, 6, 10), '2': (4, None, 8)}  # rangées du titre, des drapeaux, des petits écrans
WHITE = (248, 248, 240)
COLORS = {                      # les couleurs de chaque drapeau, dans l'ordre de la palette
    'en': {'w': WHITE, 'b': (0, 40, 136), 'r': (216, 16, 40)},
    'fr': {'w': WHITE, 'b': (0, 64, 176), 'r': (232, 24, 48)},
    'de': {'w': WHITE, 'k': (8, 8, 8), 'r': (216, 0, 16), 'y': (255, 200, 0)},
    'it': {'w': WHITE, 'g': (0, 144, 72), 'r': (208, 40, 48)},
    'es': {'w': WHITE, 'r': (192, 16, 32), 'y': (255, 192, 0)},
}
TEXT, BAR, FIELD = 0, 1, 2
PALETTES = [
    [(0, 0, 0), (96, 96, 112), (160, 160, 176), (248, 200, 64)],       # le fond, le trait, le titre
    [(248, 240, 200), (224, 32, 40), (48, 96, 216), (16, 16, 16)],     # la barre
    [(248, 224, 152), (56, 168, 64), (56, 120, 232), (16, 24, 16)],    # l'image
]
INK = {'barre': '.rbk', 'image': '.vbk'}
# Le cadre autour du choix : d'or sur la rangée où l'on est, gris sur l'autre
SPRITES = [{'d': (248, 176, 32), 'D': (255, 240, 144), 'k': (0, 0, 0)},
           {'d': (88, 88, 104), 'D': (152, 152, 168), 'k': (0, 0, 0)}]


def read_art():
    art = {}
    for line in open(os.path.join(ROOT, 'fr', 'reglages.txt'), encoding='utf-8').read().split('\n'):
        if line.startswith('@'):
            name, size = line[1:].split()
            art[name] = []
        elif line and not line.startswith('#'):
            assert len(line) == int(size.split('x')[0]), '%s : %r' % (name, line)
            art[name].append(line)
    return art


def rows2bpp(tile):
    for y in range(len(tile) // 8):
        row = tile[y * 8:y * 8 + 8]
        yield sum((c & 1) << (7 - x) for x, c in enumerate(row))
        yield sum((c >> 1) << (7 - x) for x, c in enumerate(row))


def tile_at(px, tx, ty):
    return tuple(px[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8))


def title(text, glyphs, widths):
    """Les tuiles du titre, au milieu de l'écran"""
    px = [[0] * (TITLE_WIDTH * 8) for _ in range(16)]
    total = sum(widths[ord(c)] for c in text)
    x = W // 2 - SHIFT - TITLE_COLUMN * 8 - total // 2
    for ch in text:
        for y in range(16):
            for i in range(8):
                if glyphs[ord(ch) * 16 + y] >> (7 - i) & 1:
                    px[y][x + i] = 3
        x += widths[ord(ch)]
    return [tile_at(px, tx, ty) for ty in (0, 1) for tx in range(TITLE_WIDTH)]


def screen(art, layout):
    """Les couleurs (0 à 3) de tout l'écran sans le titre, et la palette de chaque tuile"""
    _, flag_row, first = LAYOUTS[layout]
    px, pal = [[0] * W for _ in range(H)], [[TEXT] * 20 for _ in range(18)]
    if flag_row is not None:
        for n, code in enumerate(L.LANGS):
            letters = list(COLORS[code])
            for y, line in enumerate(art[code]):
                for x, c in enumerate(line):
                    px[flag_row * 8 + y][n * FLAG_STEP * 8 + x] = letters.index(c)
                    pal[flag_row + y // 8][n * FLAG_STEP + x // 8] = len(PALETTES) + n
    for col, bar_row in zip(COLUMNS, (0, ROWS - 1)):
        x0, y0 = col * 8, first * 8
        for y in range(-2, ROWS * 8 + 2):               # un trait autour, à un pixel
            for x in range(-2, COLS * 8 + 2):
                if x in (-2, COLS * 8 + 1) or y in (-2, ROWS * 8 + 1):
                    px[y0 + y][x0 + x] = 1
        for name, row in (('barre', bar_row), ('image', 0 if bar_row else 1)):
            lines = art[name]
            if name == 'barre' and bar_row:             # (en bas, son trait noir est au-dessus)
                lines = lines[-1:] + lines[:-1]
            for y, line in enumerate(lines):
                for x, c in enumerate(line):
                    px[y0 + row * 8 + y][x0 + x] = INK[name].index(c)
                    pal[first + row + y // 8][col + x // 8] = BAR if name == 'barre' else FIELD
    return px, pal


def frame(x, y, width, height, margin, palette):
    """Le cadre : son coin, retourné ($20 gauche-droite, $40 haut-bas ; 16 lignes de haut)"""
    return [(y - margin + dy * (height + 2 * margin - 16) + 16, x + SHIFT - margin + dx * (width + 2 * margin - 8) + 8,
             0, 0x20 * dx | 0x40 * dy | palette) for dy in (0, 1) for dx in (0, 1)]


def db(data, per=20):
    data = list(data)
    return ['\t.db ' + ' '.join('$%02x' % b for b in data[i:i + per]) for i in range(0, len(data), per)]


def packed(label, data):
    """Un dessin compressé : son format, sa taille (en blocs de 16, moins un), ses octets"""
    data = bytes(data)
    data += bytes(-len(data) % 16)
    with tempfile.TemporaryDirectory() as d:
        src, dest = os.path.join(d, 'a.bin'), os.path.join(d, 'a.cmp')
        open(src, 'wb').write(data)
        subprocess.run([sys.executable, 'compressGfx.py', src, dest], check=True,
                       cwd=os.path.join(DISASM, 'tools', 'build'), stdout=subprocess.DEVNULL)
        out = open(dest, 'rb').read()
    packed.total += len(out) + 1
    return [label + ':', '\t.db $%02x $%02x' % (out[0] << 6, len(data) // 16 - 1)] + db(out[1:])


packed.total = 0


def rgb15(c):
    return '$%04x' % (c[0] >> 3 | c[1] >> 3 << 5 | c[2] >> 3 << 10)


def main():
    art = read_art()
    im = Image.open(os.path.join(DISASM, 'gfx', 'common', 'gfx_font.png')).convert('L')
    font = bytearray()
    for c in range(im.width // 8 * (im.height // 16)):
        x0, y0 = c % (im.width // 8) * 8, c // (im.width // 8) * 16
        for y in range(16):
            font.append(sum((im.getpixel((x0 + x, y0 + y)) < 128) << (7 - x) for x in range(8)))
    glyphs, widths = tightText.font(bytes(font))
    own = L.current()[0]
    out = ['; Generated by fr/make_settings.py (language of the 2 MiB rom: %s), do not edit.' % own]
    shown = {}
    for layout in ('2', '8'):
        title_row, flag_row, first = LAYOUTS[layout]
        langs = list(L.LANGS) if layout == '8' else [own]
        px, pal = screen(art, layout)
        tiles, index = [(0,) * 64], {(0,) * 64: 0}
        base = 2 * TITLE_WIDTH                  # les tuiles du titre d'abord
        rows = []
        for ty in range(18):
            row = []
            for tx in range(20):
                t = tile_at(px, tx, ty)
                if t not in index:
                    index[t] = len(tiles)
                    tiles.append(t)
                row.append(0x80 + base + index[t])
            if ty in (title_row, title_row + 1):
                row[TITLE_COLUMN:TITLE_COLUMN + TITLE_WIDTH] = range(0x80 + (ty - title_row) * TITLE_WIDTH,
                                                                     0x80 + (ty - title_row + 1) * TITLE_WIDTH)
            rows.append(row + [0x80 + base] * 12)
        assert base + len(tiles) <= 128
        packed.total = 0
        out.append('.ifdef CART_MBC3' if layout == '2' else '.else')
        out += packed('frSettingsTiles', (b for t in tiles for b in rows2bpp(t)))
        out += packed('frSettingsMap', (t for r in rows for t in r))
        out += packed('frSettingsAttributes', (p for r in pal for p in r + [TEXT] * 12))
        out.append('frSettingsTitles:')
        out += ['\t.dw @%s' % code for code in langs]
        for code in langs:
            out += packed('@' + code, (b for t in title(TITLES[code], glyphs, widths) for b in rows2bpp(t)))
        colors = PALETTES + [list(COLORS[c].values()) for c in langs if layout == '8']
        out.append('frSettingsBgPalettes:')
        out += ['\t.dw ' + ' '.join(rgb15(c) for c in (p + [(0, 0, 0)] * 4)[:4]) for p in colors]
        out += ['frSettingsBgPalettesEnd:', '.define FR_SETTINGS_TITLE_SIZE %d' % (base * 16)]
        frames = [('frSettingsBarFrame', frame(COLUMNS[0] * 8, first * 8, COLS * 8, ROWS * 8, 6, 0))]
        if layout == '8':
            frames.append(('frSettingsFlagFrame', frame(0, flag_row * 8, 24, 16, 4, 0)))
        for name, sprites in frames:
            for grey in (0, 1):
                out += [name + ('Grey' if grey else '') + ':', '\t.db %d' % len(sprites)]
                out += ['\t.db $%02x $%02x $%02x $%02x' % (y, x, t, a | grey) for y, x, t, a in sprites]
        print('page des options, %s Mo : %d tuiles, %d octets' % (layout, len(tiles), packed.total))
        shown[layout] = (rows, pal, tiles, colors, langs, frames)
    out.append('.endif')
    corner = [('.' + 'dDk').index(c) for r in art['coin'] for c in r] + [0] * 64
    out += packed('frSettingsSprites', rows2bpp(corner))
    out += ['frSettingsSpritePalettes:'] + ['\t.dw $0000 ' + ' '.join(rgb15(p[c]) for c in 'dDk') for p in SPRITES]
    out.append('.define FR_SETTINGS_APART %d ; from one small screen to the other, in pixels' % ((COLUMNS[1] - COLUMNS[0]) * 8))
    out.append('.define FR_SETTINGS_SHIFT %d' % SHIFT)
    with open(os.path.join(DISASM, 'code', 'crossworldSettingsGfx.s'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')

    preview = next((a for a in sys.argv[1:] if a.endswith('.png')), None)
    if preview:
        sheet = Image.new('RGB', (W * 2, H))
        for n, layout in enumerate('82'):
            rows, pal, tiles, colors, langs, frames = shown[layout]
            words = title(TITLES[own if layout == '2' else 'fr'], glyphs, widths)
            for y in range(H):
                for x in range(W):
                    c, r = (x - SHIFT) // 8 % 32, y // 8
                    t = rows[r][c] - 0x80
                    tile = words[t] if t < 2 * TITLE_WIDTH else tiles[t - 2 * TITLE_WIDTH]
                    sheet.putpixel((n * W + x, y), colors[(pal[r] + [0] * 12)[c]][tile[y % 8 * 8 + (x - SHIFT) % 8]])
            for name, sprites in frames:
                for y, x, t, a in sprites:
                    for i in range(128):
                        c = corner[i]
                        X = x - 8 + (7 - i % 8 if a & 0x20 else i % 8)
                        Y = y - 16 + (15 - i // 8 if a & 0x40 else i // 8)
                        if c and 0 <= X < W:
                            sheet.putpixel((n * W + X, Y), SPRITES[0]['dDk'[c - 1]])
        sheet.resize((W * 6, H * 3), 0).save(preview)


main()
