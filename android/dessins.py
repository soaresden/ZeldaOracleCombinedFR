"""L'habillage de l'appli Android (croix, boutons, logo, icône), en pixel art : à gauche Ages (violet et cyan,
le temps), à droite Seasons (rouge et or, les quatre saisons), comme sur l'écran titre du jeu.

Tout est dessiné ici, rien ne vient du jeu. Usage : python android/dessins.py
(le logo demande une police à empattements : Georgia, ou une autre dans la variable POLICE)
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ICI, 'jeu', 'img')
NOIR, CREME = (20, 12, 36), (255, 246, 224)
# du plus sombre au plus clair : corps du dessin, puis liseré
AGES, CYAN = [(38, 6, 74), (72, 14, 128), (104, 40, 172), (150, 92, 214)], [(28, 92, 148), (84, 184, 232), (190, 240, 255)]
SEASONS, OR = [(84, 0, 16), (150, 10, 22), (192, 36, 36), (232, 92, 72)], [(140, 92, 8), (226, 172, 28), (255, 232, 130)]
ORANGE, BLEU = [(216, 88, 0), (242, 116, 26), (255, 176, 74), (255, 214, 150)], [(56, 112, 216), (80, 146, 248), (150, 200, 252), (222, 242, 255)]
# printemps, été, automne, hiver (sombre, moyen, clair)
SAISONS = [[(196, 64, 128), (240, 120, 176), (255, 190, 220)], [(24, 120, 48), (64, 176, 72), (150, 224, 110)],
           [(184, 72, 8), (236, 124, 28), (255, 190, 90)], [(64, 128, 200), (128, 196, 244), (226, 246, 255)]]

LETTRES = {
    'A': '.###.|#...#|#...#|#####|#...#|#...#|#...#', 'B': '####.|#...#|#...#|####.|#...#|#...#|####.',
    'C': '.###.|#...#|#....|#....|#....|#...#|.###.', 'E': '#####|#....|#....|####.|#....|#....|#####',
    'G': '.###.|#...#|#....|#.###|#...#|#...#|.###.', 'L': '#....|#....|#....|#....|#....|#....|#####',
    'M': '#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#', 'N': '#...#|##..#|#.#.#|#.#.#|#..##|#...#|#...#',
    'O': '.###.|#...#|#...#|#...#|#...#|#...#|.###.', 'R': '####.|#...#|#...#|####.|#.#..|#..#.|#...#',
    'S': '.####|#....|#....|.###.|....#|....#|####.', 'T': '#####|..#..|..#..|..#..|..#..|..#..|..#..',
    'U': '#...#|#...#|#...#|#...#|#...#|#...#|.###.', '+': '.....|..#..|..#..|#####|..#..|..#..|.....', ' ': '...|...|...|...|...|...|...',
}
SABLIER = ['3333333', '.30003.', '.32223.', '..323..', '..303..', '.30203.', '.32223.', '3333333']
SOLEIL = ['...1...', '.1.1.1.', '..101..', '1100011', '..101..', '.1.1.1.', '...1...']


def image(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def contour(im, couleur=NOIR, coins=False):
    """Un trait d'un pixel autour du dessin."""
    w, h = im.size
    src, out = im.load(), im.copy()
    dst = out.load()
    autour = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if coins else [])
    for y in range(h):
        for x in range(w):
            if not src[x, y][3] and any(0 <= x + a < w and 0 <= y + b < h and src[x + a, y + b][3] for a, b in autour):
                dst[x, y] = couleur + (255,)
    return out


def mot(im, texte, x, y, couleur, ombre=None):
    for passe in (1, 0):
        px = x
        for lettre in texte:
            lignes = LETTRES[lettre].split('|')
            for j, ligne in enumerate(lignes):
                for i, c in enumerate(ligne):
                    if c == '#' and (ombre or not passe):
                        im.putpixel((px + i + passe, y + j + passe), (ombre if passe else couleur) + (255,))
            px += len(lignes[0]) + 1


def large(texte):
    return sum(len(LETTRES[c].split('|')[0]) + 1 for c in texte) - 1


def cote(x, n):
    """Le corps et le liseré selon le côté : Ages à gauche, Seasons à droite."""
    return (AGES, CYAN) if x < n / 2 else (SEASONS, OR)


def motif(im, dessin, x, y, couleurs):
    for j, ligne in enumerate(dessin):
        for i, c in enumerate(ligne):
            if c in couleurs:
                im.putpixel((x + i, y + j), couleurs[c] + (255,))


def croix():
    """La croix, moitié Ages, moitié Seasons ; au milieu, le sablier et le soleil partagés."""
    n, l = 62, 20
    im, a, b = image(n, n), (62 - 20) // 2, (62 + 20) // 2

    def dedans(x, y):
        if not (1 <= x < n - 1 and 1 <= y < n - 1 and (a <= x < b or a <= y < b)):
            return False
        for u, v in ((x, y), (y, x)):                       # bouts arrondis
            bout = min(u - 1, n - 2 - u)
            if not a <= u < b and bout < 3 and min(v - a, b - 1 - v) < 3 - bout:
                return False
        return True
    for y in range(n):
        for x in range(n):
            if not dedans(x, y):
                continue
            corps, bord = cote(x, n)
            d = next(k for k in range(1, 40) if not all(dedans(x + i, y + j) for i, j in ((k, 0), (-k, 0), (0, k), (0, -k))))
            haut = not dedans(x, y - d) or not dedans(x - d, y)
            if d <= 2:
                c = bord[2 if haut and d == 1 else 0 if not haut and d == 1 else 1]
            elif d == 3:
                c = corps[3] if haut else corps[0]
            else:
                c = corps[2 if (x + y) % 2 and y < n * 0.42 else 1]
            im.putpixel((x, y), c + (255,))
    # le médaillon du milieu
    m = (n - 1) / 2
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - m, y - m)
            if d < 9.6:
                gauche = x < n / 2
                c = NOIR if d > 8.7 else (CYAN if gauche else OR)[1 if y > m else 2] if d > 7.4 else (ORANGE if gauche else BLEU)[1 if d < 5.5 else 0]
                im.putpixel((x, y), c + (255,))
    motif(im, [l[:4] for l in SABLIER], 27, 27, {'3': CREME, '2': ORANGE[3], '0': ORANGE[0]})
    motif(im, [l[3:] for l in SOLEIL], 31, 27, {'1': CREME, '0': BLEU[3]})
    for t in range(4):
        fleche(im, t, CREME, NOIR)
    return contour(im)


def fleche(im, tour, couleur, ombre=None):
    """0 haut, 1 droite, 2 bas, 3 gauche."""
    n = im.size[0]
    points = [(30 - j + i, 8 + j) for j in range(6) for i in range(2 * j + 2)]
    for dy, c in ((1, ombre), (0, couleur)):
        for x, y in points if c else []:
            for _ in range(tour):
                x, y = n - 1 - y, x
            im.putpixel((x, y + dy), c + (255,))


def fleche_seule():
    im = image(62, 62)
    fleche(im, 0, OR[2])
    return contour(im, OR[0])


def bouton(lettre, peindre, bord):
    """Un rond de 40 : le liseré, le motif, puis la lettre sur un médaillon crème."""
    n = 40
    im, c = image(n, n), (40 - 1) / 2
    for y in range(n):
        for x in range(n):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy)
            if d > 18.6:
                continue
            if d > 15.6:
                k = bord[2] if dy + dx < -9 and d > 16.5 else bord[0] if dy + dx > 12 or d < 16.4 else bord[1]
            elif d > 14.8:
                k = NOIR
            elif d > 9.2:
                k = peindre(dx, dy, d)
            elif d > 8.2:
                k = NOIR
            else:
                k = CREME if dy < 4 else (238, 218, 186)
            im.putpixel((x, y), k + (255,))
    fonce = SEASONS[1] if lettre == 'A' else AGES[1]
    for j, ligne in enumerate(LETTRES[lettre].split('|')):
        for i, p in enumerate(ligne):
            if p == '#':
                for e in (0, 1):
                    im.putpixel((n // 2 - 3 + i + e, n // 2 - 4 + j), fonce + (255,))
    return contour(im)


def saisons(dx, dy, d):
    """A : la roue des quatre saisons."""
    if min(abs(dx - dy), abs(dx + dy)) < 1.1:
        return OR[1]
    q = 0 if dy < -abs(dx) else 1 if dx > abs(dy) else 2 if dy > abs(dx) else 3
    s = SAISONS[q]
    t = math.atan2(dy, dx) * 4
    return s[2] if (q == 0 and math.cos(t * 1.5) > 0.4 and d > 11) or (q == 3 and int(dx + dy * 3) % 4 == 0) or (q in (1, 2) and d > 13) else s[0] if d < 10.4 else s[1]


def cadran(dx, dy, d):
    """B : un cadran, et le tourbillon des portails du temps."""
    t = math.atan2(dy, dx)
    heure = abs((t / (math.pi / 6) + 0.5) % 1 - 0.5)
    if d > 12.6 and heure < 0.17:
        return CYAN[2]
    s = math.sin(t * 2 + d * 0.95)
    return AGES[3] if s > 0.75 else AGES[2] if s > 0.1 else AGES[1]


def pilule(texte, gauche, droite):
    """Start, Select, Menu : la plaque de l'écran titre."""
    w, h = large(texte) + 15, 17
    im = image(w, h)
    for y in range(1, h - 1):
        rentre = [5, 3, 2, 1, 1][min(y - 1, h - 2 - y)] if min(y - 1, h - 2 - y) < 5 else 0
        for x in range(1 + rentre, w - 1 - rentre):
            corps, bord = gauche if x < w / 2 else droite
            e = min(x - 1 - rentre, w - 2 - rentre - x)
            if y in (1, h - 2) or e == 0 or (e == 1 and rentre):
                c = bord[2 if y == 1 else 0 if y == h - 2 else 1]
            else:
                c = corps[3] if y == 2 else corps[2] if y < 6 else corps[0] if y == h - 3 else corps[1]
            im.putpixel((x, y), c + (255,))
    mot(im, texte, 8, 5, CREME, gauche[0][0] if gauche == droite else NOIR)
    return contour(im)


def emblemes():
    """Au-dessus de Menu : le sablier se retourne, le soleil tourne (4 images de 16 x 16)."""
    im = image(64, 16)
    gros = {'3': CYAN[1], '2': ORANGE[2], '0': CREME}
    motif(im, SABLIER, 4, 4, gros)
    motif(im, [l[::-1] for l in zip(*SABLIER)], 16 + 4, 4, gros)
    motif(im, SOLEIL, 32 + 4, 4, {'1': OR[1], '0': CREME})
    motif(im, ['1..1..1', '.1.1.1.', '..101..', '.10001.', '..101..', '.1.1.1.', '1..1..1'], 48 + 4, 4, {'1': OR[2], '0': CREME})
    return contour(contour(im), CREME)


def logo():
    """« Oracles », violet et cyan puis rouge et or, sur la plaque « Ages + Seasons »."""
    f = ImageFont.truetype(os.environ.get('POLICE', 'georgiab.ttf'), 23)
    masque = Image.new('L', (130, 40), 0)
    d, x = ImageDraw.Draw(masque), 4
    d.fontmode = '1'
    for c in 'ORACLES':
        d.text((x, 2), c, 255, f)
        x += int(d.textlength(c, f)) - 2
    masque = masque.crop(masque.getbbox())
    w, h = masque.size
    lettres = image(w + 6, h + 6)
    for y in range(h):
        for x in range(w):
            if masque.getpixel((x, y)):
                corps = AGES if x < w / 2 else SEASONS
                lettres.putpixel((x + 3, y + 3), corps[3 if y < h * 0.18 else 2 if y < h * 0.5 and (y < h * 0.4 or (x + y) % 2) else 1] + (255,))
    # les liserés : clair, puis de la couleur du côté, puis noir
    for rang in range(3):
        avant = lettres.copy()
        lettres = contour(lettres, NOIR, coins=rang == 1)
        for y in range(h + 6):
            for x in range(w + 6):
                if lettres.getpixel((x, y))[3] and not avant.getpixel((x, y))[3] and rang < 2:
                    lettres.putpixel((x, y), (CREME if rang == 0 else cote(x, w + 6)[1][1]) + (255,))
    plaque = pilule('AGES + SEASONS', (AGES, CYAN), (SEASONS, OR))
    im = image(max(w + 6, plaque.width), h + 6 + 15)
    im.alpha_composite(lettres, ((im.width - w - 6) // 2, 0))
    im.alpha_composite(plaque, ((im.width - plaque.width) // 2, h + 4))
    return im


def nuage(x, y):
    """Les coups de pinceau du fond de l'écran titre : 0 (plein) à 1 (blanc), autour du centre."""
    d, t = math.hypot(x, y), math.atan2(y, x)
    return (d - 0.62) * 1.5 + 0.22 * math.sin(d * 21 + math.sin(t * 3) * 2) + 0.13 * math.sin(t * 11 + d * 9)


def icone():
    """L'icône : le fond orange et bleu, et le médaillon sablier / soleil (fond et premier plan, 108 x 108 dp)."""
    n = 108
    fond, avant, c = image(n, n), image(n, n), (n - 1) / 2
    for y in range(n):
        for x in range(n):
            teinte = ORANGE if x < n / 2 else BLEU
            v = nuage((x - c) / 60, (y - c) / 60) + ((x + y) % 2) * 0.12
            fond.putpixel((x, y), teinte[1 if v < 0.12 else 2 if v < 0.45 else 3] + (255,))
            d = math.hypot(x - c, y - c)
            if d < 31:
                corps, bord = cote(x, n)
                k = NOIR if d > 29.8 or 24 < d < 25 else bord[2 if y < x * 0.4 + 24 else 1 if y < 78 else 0] if d >= 25 else corps[2 if y < 46 or (y < 50 and (x + y) % 2) else 1]
                avant.putpixel((x, y), k + (255,))
    demi = image(n, n)
    for dessin, ox, oy, coul, garde in ((SABLIER, 0, 0, {'3': CREME, '2': ORANGE[1], '0': ORANGE[3]}, True), (SOLEIL, 0, 0, {'1': OR[2], '0': CREME}, False)):
        for j, ligne in enumerate(dessin):
            for i, p in enumerate(ligne):
                if p not in coul or (i > 3 if garde else i < 3):
                    continue
                for yy in range(4):
                    for xx in range(4):
                        x, y = 40 + i * 4 + xx, (38 if garde else 40) + j * 4 + yy
                        if (x < 54) == garde:
                            demi.putpixel((x, y), coul[p] + (255,))
    avant.alpha_composite(contour(demi))
    for y in range(31, 77):
        avant.putpixel((53, y), NOIR + (255,))
        avant.putpixel((54, y), NOIR + (255,))
    return fond, avant


def main():
    A, S = (AGES, CYAN), (SEASONS, OR)
    dessins = {'croix': croix(), 'fleche': fleche_seule(), 'a': bouton('A', saisons, OR), 'b': bouton('B', cadran, CYAN),
               'select': pilule('SELECT', A, A), 'start': pilule('START', S, S), 'menu': pilule('MENU', A, S), 'embleme': emblemes(), 'logo': logo()}
    for nom, im in dessins.items():
        im.save(os.path.join(IMG, nom + '.png'), optimize=True)
        print(nom, im.size)
    for nom, im in zip(('icone_fond', 'icone_avant'), icone()):
        im.resize((432, 432), Image.NEAREST).save(os.path.join(ICI, 'res', 'drawable-nodpi', nom + '.png'), optimize=True)


if __name__ == '__main__':
    main()
