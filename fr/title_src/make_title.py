"""Écran titre combiné d'après l'image de pixelarchivist (issue 2 du dépôt
ZeldaOracleCombinedFR), découpée pour la Game Boy Color :

- fond : fr/title_combined.png (8 palettes, choisies par fit_palettes.py), fait
  avec pixelarchivist_bg.png (son image sans les sprites) et nos crédits ;
- sprites : gfx/ages/spr_titlecombo.bin et code/ages/titleComboSprites.s (graine
  de droite et PRESS START du jeu d'origine, tige et feuilles de gauche, bouts
  arrondis du bandeau, nom en jaune dans les crédits). 10 sprites par ligne au
  plus : la graine de gauche est donc dans le fond.

Ensuite : python fr/import_title.py
Usage : python fr/title_src/make_title.py
"""
import os
import re
import subprocess
import sys
from collections import Counter

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DISASM = os.path.join(ROOT, 'oracles-disasm')
OUT = os.path.join(ROOT, 'fr', 'title_combined.png')

# Petite police des crédits, 5 pixels de haut
FONT = {
    'A': ['010', '101', '111', '101', '101'], 'B': ['110', '101', '110', '101', '110'],
    'C': ['011', '100', '100', '100', '011'], 'D': ['110', '101', '101', '101', '110'],
    'E': ['111', '100', '110', '100', '111'], 'F': ['111', '100', '110', '100', '100'],
    'G': ['011', '100', '101', '101', '011'], 'H': ['101', '101', '111', '101', '101'],
    'I': ['111', '010', '010', '010', '111'], 'J': ['001', '001', '001', '101', '010'],
    'L': ['100', '100', '100', '100', '111'], 'M': ['10001', '11011', '10101', '10001', '10001'],
    'N': ['110', '101', '101', '101', '101'], 'O': ['010', '101', '101', '101', '010'],
    'P': ['110', '101', '110', '100', '100'], 'R': ['110', '101', '110', '101', '101'],
    'S': ['011', '100', '010', '001', '110'], 'T': ['111', '010', '010', '010', '010'],
    'U': ['101', '101', '101', '101', '111'], 'W': ['10001', '10001', '10101', '11011', '10001'],
    'Y': ['101', '101', '010', '010', '010'], '0': ['111', '101', '101', '101', '111'],
    '1': ['010', '110', '010', '010', '111'], '2': ['110', '001', '010', '100', '111'],
    '-': ['000', '000', '111', '000', '000'], ' ': ['00'] * 5,
    '(': ['01', '10', '10', '10', '01'], ')': ['10', '01', '01', '01', '10'],
}
WHITE, SHADOW, YELLOW, NAVY = (224, 240, 248), (112, 96, 32), (248, 240, 56), (0, 80, 168)
ORANGE, BLUE = (240, 104, 0), (80, 144, 248)
TINTS = {(248, 128, 24): ORANGE, (248, 160, 72): ORANGE, (248, 200, 128): ORANGE,
         (128, 176, 248): BLUE, (176, 208, 248): BLUE, (240, 240, 248): BLUE}

# Sprites d'origine (y, x, tuile, attributs), palettes d'origine de Seasons
SEED = [(0x51, 0x7a, 0x56, 4), (0x50, 0x82, 0x74, 4), (0x58, 0x7a, 0x6a, 7), (0x58, 0x82, 0x6c, 7),
        (0x58, 0x8a, 0x6e, 7), (0x48, 0x90, 0x62, 4), (0x44, 0x8d, 0x68, 4), (0x54, 0x8a, 0x54, 3),
        (0x54, 0x82, 0x52, 3), (0x54, 0x7a, 0x50, 3), (0x40, 0x85, 0x66, 4), (0x40, 0x7f, 0x64, 4),
        (0x41, 0x70, 0x60, 4), (0x54, 0x76, 0x5a, 4), (0x44, 0x68, 0x5e, 0x24)]
PRESS = [(0x80, 0x2c, 0x38, 0), (0x80, 0x34, 0x3a, 0), (0x80, 0x3c, 0x3c, 0), (0x80, 0x44, 0x3e, 0),
         (0x80, 0x4c, 0x3e, 0), (0x80, 0x5c, 0x3e, 1), (0x80, 0x64, 0x40, 1), (0x80, 0x6c, 0x42, 1),
         (0x80, 0x74, 0x3a, 1), (0x80, 0x7c, 0x40, 1)]
PALETTES = [  # 3 couleurs chacune, la première est transparente
    [(0, 48, 80), (24, 128, 144), (80, 192, 224)],       # 0 PRESS
    [(0, 80, 168), (128, 152, 144), (248, 240, 56)],     # 1 START et SOARESDEN
    None,                                                # 2 bout gauche du bandeau
    [(248, 96, 240), (224, 56, 152), (120, 40, 80)],     # 3 graine
    [(72, 216, 104), (72, 144, 80), (8, 80, 56)],        # 4 feuilles
    None,                                                # 5 bout droit
    [(136, 192, 88), (72, 120, 40), (56, 56, 0)],        # 6 tige et feuilles de gauche
    [(48, 184, 232), (56, 112, 160), (176, 48, 128)],    # 7 graine
]


def dist(a, b):
    return sum((p - q) ** 2 * k for p, q, k in zip(a, b, (3, 6, 1)))


def text(s, x, y, put):
    for ch in s:
        for color, dy in (('shadow', 1), ('text', 0)):
            for gy, row in enumerate(FONT[ch]):
                for gx, bit in enumerate(row):
                    if bit == '1':
                        put(x + gx, y + gy + dy, color)
        x += len(FONT[ch][0]) + 1
    return x


def main():
    full = Image.open(os.path.join(HERE, 'pixelarchivist_title.png')).convert('RGB')
    bg = Image.open(os.path.join(HERE, 'pixelarchivist_bg.png')).convert('RGB')
    clean = bg.copy()

    # --- Fond : crédits à la place du ©, sur un fond uni dans leurs tuiles
    letters, name = {}, {}
    def put(d):
        return lambda x, y, c: d.__setitem__((x, y), c) if c == 'text' or d.get((x, y)) != 'text' else None
    width = lambda s: sum(len(FONT[c][0]) + 1 for c in s) - 1
    line = 'ORIGINAL MOD BY DANIEL JIANORAN'
    text(line, (160 - width(line)) // 2, 129, put(letters))
    x0 = text('FOLLOW-UP BY ', 3, 137, put(letters))
    text('SOARESDEN', x0, 137, put(name))
    copy = '(C)2001 NINTENDO'
    text(copy, 160 - 4 - width(copy), 137, put(letters))
    used = {(x // 8, y // 8) for x, y in list(letters) + list(name)}
    old = {(tx, 16) for tx in range(4, 16)} | {(tx, 17) for tx in range(4, 16)}   # ancien ©
    for tx, ty in used | old:
        for y in range(8):
            for x in range(8):
                bg.putpixel((tx * 8 + x, ty * 8 + y), ORANGE if tx < 10 else BLUE)
    for p, c in letters.items():
        bg.putpixel(p, WHITE if c == 'text' else SHADOW)
    # Tuiles à cheval sur un dessin et le tourbillon : tourbillon uni
    for ty in range(18):
        for tx in range(20):
            box = [(tx * 8 + x, ty * 8 + y) for y in range(8) for x in range(8)]
            cols = {bg.getpixel(p) for p in box}
            if len(cols) <= 4 or not any(c not in TINTS and c not in (ORANGE, BLUE, WHITE) for c in cols):
                continue
            under = ty == 13   # sous le bandeau, c'est son ombre (une ligne) qui laisse la place
            flat = ORANGE if tx < 10 else BLUE
            for p in box:
                c = bg.getpixel(p)
                bg.putpixel(p, TINTS.get(c, c) if not under else c if c in TINTS or c == WHITE else flat)
    tmp = OUT + '.tmp.png'
    bg.save(tmp)
    subprocess.run([sys.executable, os.path.join(HERE, 'fit_palettes.py'), tmp, OUT, '4,8,8,11'], check=True)   # la graine de gauche compte plus
    os.remove(tmp)

    # --- Sprites
    sheet = Image.open(os.path.join(DISASM, 'gfx_compressible', 'common', 'spr_titlescreen_sprites.png')).convert('L')
    shades = sorted(set(sheet.get_flattened_data()))
    tiles, objs, press = [], [], []

    def add(rows, out, y, x, attr):
        """rows : 16 lignes de 8 numéros de couleur (0 = transparent)"""
        data = bytearray()
        for row in rows:
            data += bytes([sum((v & 1) << (7 - i) for i, v in enumerate(row)),
                           sum((v >> 1) << (7 - i) for i, v in enumerate(row))])
        data = bytes(data)
        if data not in tiles:
            tiles.append(data)
        out.append((y, x, tiles.index(data) * 2, attr))

    def original(t):
        k = (t - 0x38) // 2
        return [[shades.index(sheet.getpixel((k % 16 * 8 + x, k // 16 * 16 + y))) for x in range(8)] for y in range(16)]

    def cut(x0, y0, pal, inside):
        """Sprite découpé dans l'image : pixels pour lesquels inside(x, y)"""
        return [[1 + min(range(3), key=lambda k: dist(PALETTES[pal][k], full.getpixel((x, y)))) if inside(x, y) else 0
                 for x in range(x0, x0 + 8)] for y in range(y0, y0 + 16)]

    for y, x, t, a in SEED:
        rows = original(t)
        for j in range(16):
            if y - 16 + j >= 85:   # derrière le bandeau
                rows[j] = [0] * 8
        add(rows, objs, y, x, a)
    # Graine de gauche : les feuilles du dessus, puis la tige
    differs = lambda x, y: y < 85 and full.getpixel((x, y)) != clean.getpixel((x, y))
    add(cut(0x32, 0x41, 6, differs), objs, 0x51, 0x3a, 6)
    for x in (61, 69):
        add(cut(x, 49, 6, lambda x, y: x < 80 and differs(x, y)), objs, 49 + 16, x + 8, 6)
    # Bouts arrondis du bandeau
    plain = (ORANGE, BLUE) + tuple(TINTS)
    for pal, x, step in ((2, 0, 1), (5, 152, -1)):
        def inside(px, py):
            if not 85 <= py < (104 if pal == 2 else 107):   # à gauche, pas de couleur pour l'ombre
                return False
            row = range(x, px + 1) if step > 0 else range(x + 7, px - 1, -1)
            return any(full.getpixel((k, py)) not in plain for k in row)
        count = Counter(full.getpixel((px, py)) for px in range(x, x + 8) for py in range(85, 107) if inside(px, py))
        PALETTES[pal] = [c for c, _ in count.most_common(3)]
        print('bandeau', count.most_common(6))
        for y in (85, 91):   # le second finit au bas du bandeau, avant la ligne de PRESS START
            add(cut(x, y, pal, inside), objs, y + 16, x + 8, pal)
    # SOARESDEN en jaune
    left = min(x for x, y in name)
    for x in range(left, max(x for x, y in name) + 1, 8):
        rows = [[{'text': 3, 'shadow': 1, None: 0}[name.get((x + i, 137 + j))] for i in range(8)] for j in range(16)]
        add(rows, objs, 137 + 16, x + 8, 1)
    for y, x, t, a in PRESS:
        add(original(t), press, y, x, a)

    lines = Counter(y for sy, *_ in objs + press for y in range(sy, sy + 16))
    assert max(lines.values()) <= 10, 'plus de 10 sprites sur une ligne : %s' % lines.most_common(3)
    assert len(objs) + len(press) <= 40 and len(tiles) <= 64
    with open(os.path.join(DISASM, 'gfx', 'ages', 'spr_titlecombo.bin'), 'wb') as f:
        f.write(b''.join(tiles))
    s = ['; Generated by fr/title_src/make_title.py, do not edit.',
         '; Sprites of the combined titlescreen (drawn by pixelarchivist).',
         '.define FR_TITLECOMBO_SPR_TILES %d' % (len(tiles) * 2), '']
    for label, group in (('titleComboSprites', objs), ('titleComboPressStartSprites', press)):
        s += [label + ':', '\t.db $%02x' % len(group)] + ['\t.db $%02x $%02x $%02x $%02x' % o for o in group] + ['']
    with open(os.path.join(DISASM, 'code', 'ages', 'titleComboSprites.s'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(s))
    p = ['paletteDataTitleComboSpr:', '; FR: sprites of the combined titlescreen (fr/title_src/make_title.py)']
    for pal in PALETTES:
        p += ['\tm_RGB16 $%02x $%02x $%02x' % tuple(v >> 3 for v in c) for c in [ORANGE] + pal] + ['']
    path = os.path.join(DISASM, 'data', 'ages', 'paletteData.s')
    d = open(path, encoding='utf-8').read()
    d = re.sub(r'paletteDataTitleComboSpr:.*?(?=paletteData4058:)', '', d, flags=re.S)
    d = d.replace('paletteData4058:', '\n'.join(p) + '\npaletteData4058:', 1)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(d)

    # Aperçu
    view = Image.open(OUT).convert('RGB')
    for y, x, t, a in reversed(objs + press):
        for j in range(16):
            lo, hi = tiles[t // 2][j * 2:j * 2 + 2]
            for i in range(8):
                k = 7 - i if not a & 0x20 else i
                v = (lo >> k & 1) | (hi >> k & 1) << 1
                if v and 0 <= x - 8 + i < 160 and 0 <= y - 16 + j < 144:
                    view.putpixel((x - 8 + i, y - 16 + j), PALETTES[a & 7][v - 1])
    if len(sys.argv) > 1:
        view.save(sys.argv[1])
    print('%d tuiles 8x16, %d sprites, %d par ligne au plus' % (len(tiles), len(objs + press), max(lines.values())))


main()
