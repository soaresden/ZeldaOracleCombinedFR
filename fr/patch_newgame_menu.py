"""Menu « nouvelle partie » : remplace les trois boutons (NOUVEAU JEU / SECRETS /
GAME LINK...) par deux boutons larges qui donnent l'ordre des deux jeux :
« AGES -> SEASONS » et « SEASONS -> AGES ». Les lettres sont celles de la police
du menu (dessinées ci-dessous, relevées dans la version française), posées sur le
bois des boutons. Même disposition dans les 5 langues. Les icônes des jeux sont
des sprites (gfx_fr_order_icons, code/bank2.s).

Un troisième bouton, « HÉROS » (dans la langue de la ROM), n'apparaît que quand les
deux jeux ont été finis (code/crossworldExtras.s, frCheckHeroUnlocked).

À lancer après import_fr_gfx.py.

Usage : python fr/patch_newgame_menu.py [--lang=fr|en|de|it|es] [aperçu.png]
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISASM = os.path.join(ROOT, 'oracles-disasm')
sys.path.insert(0, os.path.join(DISASM, 'tools'))
from common import decompressGfxData  # noqa: E402

CMP = os.path.join(DISASM, 'precompressed', 'gfx_compressible', 'common', 'gfx_newfilescreen.cmp')
SIZE = 0x67
NEW_SIZE = 0x7f  # avec le bouton du héros (à garder égal aux gfxHeaders.s, $a7)
BLACK = 3
# Boutons : (première colonne, nombre de colonnes) dans la bande de tuiles 8x16.
# La 1re colonne de chaque bouton est le séparateur « | ».
BUTTONS = [(16, 12), (28, 12), (40, 12)]
TEXT_ROWS = range(4, 15)  # lignes des lettres (0-2 : bordure, 3 et 15 : bois)
# Les deux boutons larges : colonnes de tuiles, et x de chaque élément du 1er
# bouton (« i » : place d'une icône, à garder égale aux sprites de code/bank2.s)
WIDE = 17
ORDERS = [('AGES', 'SEASONS'), ('SEASONS', 'AGES')]
HERO = {'en': 'HERO', 'fr': 'HÉROS', 'de': 'HELD', 'it': 'EROE', 'es': 'HÉROE'}

# Lettres du menu, lignes 4 à 14 de la bande
GLYPHS = {
    'A': ['.####.', '######', '##..##', '##..##', '##..##', '##..##', '######', '######', '##..##', '##..##', '##..##'],
    'G': ['.####.', '######', '##..##', '##..##', '##....', '##.###', '##.###', '##..##', '##..##', '######', '.####.'],
    'E': ['#####', '#####', '##...', '##...', '#####', '#####', '##...', '##...', '##...', '#####', '#####'],
    'S': ['.#####', '######', '##....', '##....', '#####.', '.#####', '....##', '....##', '....##', '######', '#####.'],
    'H': ['##..##', '##..##', '##..##', '##..##', '######', '######', '##..##', '##..##', '##..##', '##..##', '##..##'],
    'É': ['...##', '..##.', '.....', '#####', '#####', '##...', '#####', '#####', '##...', '#####', '#####'],
    'R': ['#####.', '######', '##..##', '##..##', '##..##', '######', '#####.', '##.##.', '##..##', '##..##', '##..##'],
    'L': ['##...', '##...', '##...', '##...', '##...', '##...', '##...', '##...', '##...', '#####', '#####'],
    'D': ['#####.', '######', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '######', '#####.'],
    '>': ['.......', '.......', '.......', '....#..', '....##.', '#######', '....##.', '....#..', '.......', '.......', '.......'],
    'O': ['.####.', '######', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '##..##', '######', '.####.'],
    'N': ['#...##', '##..##', '###.##', '######', '######', '######', '##.###', '##..##', '##..##', '##..##', '##..##'],
}


def to_pixels(data):
    """Bande de colonnes 8x16 -> pixels[y][x] (valeurs 0-3)."""
    cols = len(data) // 32
    px = [[0] * (cols * 8) for _ in range(16)]
    for c in range(cols):
        for half in range(2):
            t = c * 2 + half
            for y in range(8):
                lo, hi = data[t * 16 + y * 2], data[t * 16 + y * 2 + 1]
                for x in range(8):
                    px[half * 8 + y][c * 8 + x] = ((lo >> (7 - x)) & 1) | (((hi >> (7 - x)) & 1) << 1)
    return px


def to_data(px):
    cols = len(px[0]) // 8
    out = bytearray(cols * 32)
    for c in range(cols):
        for half in range(2):
            t = c * 2 + half
            for y in range(8):
                lo = hi = 0
                for x in range(8):
                    v = px[half * 8 + y][c * 8 + x]
                    lo |= (v & 1) << (7 - x)
                    hi |= (v >> 1) << (7 - x)
                out[t * 16 + y * 2], out[t * 16 + y * 2 + 1] = lo, hi
    return out


def wood(px, button):
    """Fond du bouton sans texte : on remplace le noir par le bois de la ligne voisine."""
    first, ncols = button
    x0, x1 = (first + 1) * 8, (first + ncols) * 8
    out = [row[x0:x1] for row in px]
    for x in range(x1 - x0):
        if px[3][x0 + x] == BLACK:
            continue  # séparateur
        for y in TEXT_ROWS:
            if out[y][x] == BLACK:
                # bois pris 6 pixels plus loin (motif diagonal du bois)
                src = (x + 6) % (x1 - x0)
                k = 0
                while (px[y][x0 + src] == BLACK or px[3][x0 + src] == BLACK) and k < 40:
                    src = (src + 6) % (x1 - x0)
                    k += 1
                out[y][x] = px[y][x0 + src]
    return out


def main():
    lang = next((a[7:] for a in sys.argv if a.startswith('--lang=')), 'fr')
    with open(CMP, 'rb') as f:
        raw = f.read()
    data = decompressGfxData(raw, 1, SIZE, raw[0])[1]
    px = to_pixels(data)

    # Bois d'un bouton large : bord gauche, intérieur du bouton répété, bord droit
    first, ncols = BUTTONS[0]
    inner = wood(px, BUTTONS[0])
    left = [row[first * 8:(first + 1) * 8] for row in px]
    n = (ncols - 1) * 8
    # raccord le moins visible entre deux morceaux de bois
    def seam(c):
        return sum(inner[y][n - 9] != inner[y][c - 1] for y in range(3, 16)) \
            + sum(inner[y][n - 8] != inner[y][c] for y in range(3, 16))
    need = WIDE * 8 - 8 - n
    cut = min(range(1, n - 8 - need), key=seam)
    band = [left[y] + inner[y][:n - 8] + inner[y][cut:cut + need] + inner[y][n - 8:] for y in range(16)]
    assert all(len(row) == WIDE * 8 for row in band)

    for k, order in enumerate(ORDERS):
        bg = [row[:] for row in band]

        def put(ch, x):
            for gy, row in enumerate(GLYPHS[ch]):
                for gx, c in enumerate(row):
                    if c == '#':
                        bg[TEXT_ROWS[0] + gy][x + gx] = BLACK
            return x + len(GLYPHS[ch][0])

        icons = []
        words = [sum(len(GLYPHS[ch][0]) + 1 for ch in w) - 1 for w in order]
        total = 8 + 2 + words[0] + 4 + 7 + 4 + 8 + 2 + words[1]
        x = (WIDE * 8 - total) // 2
        for w, word in enumerate(order):
            icons.append(x)
            x += 8 + 2
            for ch in word:
                x = put(ch, x) + 1
            if w == 0:
                x = put('>', x + 3) + 4
        print('  %s : icônes à x = %s (largeur %d)' % (' -> '.join(order), icons, total))
        x0 = (16 + k * WIDE) * 8
        for y in range(16):
            px[y][x0:x0 + WIDE * 8] = bg[y]

    # Bouton du héros : 12 colonnes ajoutées après les autres
    word = HERO[lang]
    bg = [left[y] + inner[y] for y in range(16)]
    total = 16 + 4 + sum(len(GLYPHS[ch][0]) + 1 for ch in word) - 1
    x = icon = (len(bg[0]) - total) // 2
    x += 16 + 4
    for ch in word:
        for gy, row in enumerate(GLYPHS[ch]):
            for gx, c in enumerate(row):
                if c == '#':
                    bg[TEXT_ROWS[0] + gy][x + gx] = BLACK
        x += len(GLYPHS[ch][0]) + 1
    print('  %s : Triforce à x = %d (largeur %d)' % (word, icon, total))
    for y in range(16):
        px[y] += bg[y]

    new = bytes(to_data(px))
    assert len(new) == (NEW_SIZE + 1) * 16
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = os.path.join(tmp, 'in.bin'), os.path.join(tmp, 'out.cmp')
        with open(src, 'wb') as f:
            f.write(new)
        subprocess.run([sys.executable, os.path.join(DISASM, 'tools', 'build', 'compressGfx.py'), src, dst],
                       check=True, stdout=subprocess.DEVNULL)
        with open(dst, 'rb') as f:
            cmp = f.read()
    assert decompressGfxData(cmp, 1, NEW_SIZE, cmp[0])[1] == new
    with open(CMP, 'wb') as f:
        f.write(cmp)

    preview = [a for a in sys.argv[1:] if not a.startswith('--')]
    if preview:
        from PIL import Image
        im = Image.new('L', (len(px[0]), 16))
        for y in range(16):
            for x in range(len(px[0])):
                im.putpixel((x, y), (255, 170, 85, 0)[px[y][x]])
        im.resize((im.width * 3, 48), Image.NEAREST).save(preview[0])
    print('menu nouvelle partie : AGES -> SEASONS / SEASONS -> AGES')


if __name__ == '__main__':
    main()
