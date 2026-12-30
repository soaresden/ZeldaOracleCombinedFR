"""Titre de l'écran « Progression » (menu Start, après la 3e page de l'inventaire).

C'est la planche en bois de la liste des codes (« LISTE SECRET » : gfx_0e264f), avec un autre mot écrit dessus dans
chaque langue. Les lettres viennent des titres des 5 langues des ROMs EU ; le bois sous les lettres aussi (d'une langue
à l'autre, elles n'en cachent pas les mêmes points). P et F, qui n'y sont pas, sont tirés de R et de E.

Écrit gfx_compressible/common/gfx_progress.bin et sa version compressée (precompressed/...). À lancer après import_fr_gfx.py.

Usage : python fr/make_progress_title.py [--lang=fr|en|de|it|es] [aperçu.png]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import import_fr_gfx as eu  # noqa: E402
from patch_newgame_menu import to_data, to_pixels  # noqa: E402

WORDS = {'en': 'PROGRESS', 'fr': 'PROGRESSION', 'de': 'FORTSCHRITT', 'it': 'PROGRESSI', 'es': 'PROGRESO'}
TITLES = ['SECRETLIST', 'LISTESECRET', 'GEHEIMNISSE', 'LISTASEGRETI', 'LISTASECRETOS']      # EN FR DE IT ES
PICTURE = os.path.join(eu.DISASM, 'gfx_compressible', 'common', 'gfx_progress.bin')     # le Makefile suit cette liste
OUT = os.path.join(eu.DISASM, 'precompressed', 'gfx_compressible', 'common', 'gfx_progress.cmp')
BLACK = 3
FIRST, COUNT = 7, 15            # colonnes de tuiles à charger (gfxHeaders.s : $87e0, taille $1d)
LEFT, RIGHT = 68, 172           # l'intérieur de la planche


def titles():
    """L'image du titre dans les 5 langues : pixels[y][x]"""
    out = []
    for i in range(5):
        eu.LANG = i
        kind, data = eu.french_images('ages')['gfx_0e264f']
        if kind == 'cmp':
            data = eu.decompressGfxData(data, 1, 0x2f, data[0])[1]
        out.append(to_pixels(bytes(data)))
    return out


def letters(px, word):
    """Découpe le mot : une lettre = des colonnes qui se suivent avec du noir"""
    dark = [x for x in range(LEFT, RIGHT) if any(px[y][x] == BLACK for y in range(16))]
    spans = []
    for x in dark:
        if spans and spans[-1][1] == x - 1:
            spans[-1][1] = x
        else:
            spans.append([x, x])
    assert len(spans) == len(word), (word, spans)
    return {c: [[px[y][x] == BLACK for x in range(a, b + 1)] for y in range(16)] for c, (a, b) in zip(word, spans)}


def main():
    code = next((a[7:] for a in sys.argv if a.startswith('--lang=')), 'fr')
    pics, glyphs = titles(), {}
    for px, word in zip(pics, TITLES):
        for c, g in letters(px, word).items():
            glyphs.setdefault(c, g)
    rows = [y for y in range(16) if any(glyphs['E'][y])]
    half = (rows[0] + rows[-1]) // 2
    glyphs['F'] = [row[:] if y < rows[-1] - 1 else [c and x < 2 for x, c in enumerate(glyphs['E'][rows[-3]])]
                   for y, row in enumerate(glyphs['E'])]
    for y in range(rows[-1] + 1, 16):
        glyphs['F'][y] = [False] * len(glyphs['E'][0])
    stem = [x < 2 for x in range(len(glyphs['R'][0]))]
    foot = next(y for y in range(half, 16) if glyphs['R'][y][:2] == [True, True] and not all(glyphs['R'][y][2:4]))
    glyphs['P'] = [row[:] if y < foot else [c and s for c, s in zip(row, stem)] for y, row in enumerate(glyphs['R'])]

    wood = [[next((px[y][x] for px in pics if px[y][x] != BLACK), 1) if LEFT <= x < RIGHT else pics[0][y][x]
             for x in range(len(pics[0][0]))] for y in range(16)]
    word = WORDS[code]
    width = sum(len(glyphs[c][0]) + 1 for c in word) - 1
    x = (FIRST * 8 + 2 + 175 - width) // 2 + 1
    assert x >= LEFT and x + width <= RIGHT, width
    for c in word:
        for y in range(16):
            for i, on in enumerate(glyphs[c][y]):
                if on:
                    wood[y][x + i] = BLACK
        x += len(glyphs[c][0]) + 1
    part = [row[FIRST * 8:(FIRST + COUNT) * 8] for row in wood]
    raw = bytes(to_data(part))
    data = eu.compress(raw)
    for path, content in ((PICTURE, raw), (OUT, data)):
        with open(path, 'wb') as f:
            f.write(content)
    print('%s : %d points de large, %d octets' % (word, width, len(data)))
    preview = [a for a in sys.argv[1:] if not a.startswith('--')]
    if preview:
        from PIL import Image
        im = Image.new('L', (len(wood[0]), 16))
        im.putdata([(255, 170, 85, 0)[v] for row in wood for v in row])
        im.resize((im.width * 5, 80), 0).save(preview[0])


if __name__ == "__main__":
    main()
