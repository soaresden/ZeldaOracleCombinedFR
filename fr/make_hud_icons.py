"""Icônes des jeux : sablier = Ages, soleil = Seasons. Dessins de
pixelarchivist (issue 2 de ZeldaOracleCombinedFR). Couleurs (palette de la
barre) : 0 = blanc, 1 = rouge, 2 = fond, 3 = noir.

- gfx/ages|seasons/gfx_fr_hud_icon.bin : l'icône du jeu en cours, dans la barre
  d'état (option « icône de jeu »), tuile $3f.
- gfx/common/gfx_fr_map_heart.bin : cœur 8x16 (palette 5 de la carte, rouge) qui
  marque sur la carte les quarts de cœur pas encore pris (tuiles $6c-$6d), puis la
  pousse qui marque la terre meuble (tuiles $6e-$6f).
- gfx/common/gfx_fr_door_icons.bin : sablier puis soleil gravés sur la
  dalle (16x8) devant les portes de la boutique de Vasu (option « icônes des
  portes »), tuiles $3a-$3d. Porte de gauche = Ages, droite = Seasons
  dans les deux jeux.
- gfx/common/gfx_fr_shop_digits.bin : une case vide puis les chiffres 0 à 9 des prix des
  boutiques (tuiles $20-$2a), repris de gfx_inventory_hud_1 : à part, ils ne gênent plus
  les dessins de la barre d'état ($2c-$36).
- gfx/common/gfx_fr_order_icons.bin : sprites 8x16 du choix de partie (ordre des
  deux jeux) : sablier, soleil, flèche, sablier éteint, soleil éteint. Couleurs :
  1 = noir, 2 = rouge, 3 = clair, 0 = transparent.

Usage : python fr/make_hud_icons.py
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ICONS = {
    'ages': [          # sablier
        '22222222',
        '23333333',
        '23222223',
        '22312132',
        '22231322',
        '22321232',
        '23111113',
        '23333333',
    ],
    'seasons': [       # soleil
        '22222222',
        '23223223',
        '22331332',
        '22312132',
        '23122213',
        '22312132',
        '22331332',
        '23223223',
    ],
}

# Dalles 16x8 devant les portes de la boutique de Vasu : 0 = clair, 1 = sol, 2 = foncé
# (palette 3 du décor de la boutique, même rôle dans les deux jeux).
DOOR_TILES = {
    'ages': [
        '1111222222221111',
        '1111211111121111',
        '1111121001211111',
        '1111112112111111',
        '1111121001211111',
        '1111210000121111',
        '1111222222221111',
        '1111111111111111',
    ],
    'seasons': [
        '1111211221121111',
        '1111122112211111',
        '1111121001211111',
        '1112210000122111',
        '1111121001211111',
        '1111122112211111',
        '1111211221121111',
        '1111111111111111',
    ],
}


def to_2bpp(rows):
    out = bytearray()
    for row in rows:
        lo = hi = 0
        for x, c in enumerate(row):
            v = int(c)
            lo |= (v & 1) << (7 - x)
            hi |= (v >> 1) << (7 - x)
        out += bytes([lo, hi])
    return bytes(out)


def write(path, data):
    path = os.path.join(ROOT, 'oracles-disasm', 'gfx', *path)
    with open(path, 'wb') as f:
        f.write(data)
    print(path)


for game, rows in ICONS.items():
    write((game, 'gfx_fr_hud_icon.bin'), to_2bpp(rows))

door = b''
for game in ('ages', 'seasons'):
    wide = DOOR_TILES[game]
    door += to_2bpp([r[:8] for r in wide]) + to_2bpp([r[8:] for r in wide])
write(('common', 'gfx_fr_door_icons.bin'), door)

# Cœur de la carte : 8x16 (deux tuiles l'une sous l'autre), centré. 1 = rouge,
# 2 = rouge foncé, 3 = noir (palette de sprites 5 de la carte), 0 = transparent.
MAP_HEART = [
    '00000000',
    '00000000',
    '00000000',
    '00000000',
    '03303300',
    '31131130',
    '31111130',
    '31111130',
    '03121300',
    '00313000',
    '00030000',
    '00000000',
    '00000000',
    '00000000',
    '00000000',
    '00000000',
]
# Pousse verte, terre meuble où planter une noix Gasha (tuiles $6e-$6f)
MAP_SPROUT = [
    '00000000',
    '00000000',
    '00000000',
    '00000000',
    '03300330',
    '31133113',
    '31113113',
    '03131130',
    '00311300',
    '00033000',
    '03333330',
    '32222223',
    '03333330',
    '00000000',
    '00000000',
    '00000000',
]
write(('common', 'gfx_fr_map_heart.bin'), b''.join(to_2bpp(t) for d in (MAP_HEART, MAP_SPROUT) for t in (d[:8], d[8:])))

# Seasons : le S des gants magnétiques et la harpe de la barre d'état (tuiles $5b-$5f de
# gfx_extra_hud), recopiés en $32-$36 : la boîte de texte écrit dans les tuiles $40-$7f
write(('seasons', 'gfx_fr_hud_extra.bin'), bytes.fromhex(
    '00ff7eff60ff7eff06ff7eff00ff00ff'
    '00ff35ff2aff3fff7bceffaef5bfe4bf'
    'ffbfeabfeabfff9f55ff35ff0eff00ff'
    '00e080e080e080e0c060e0a0e0a0e0a0'
    'e0a0e0a0e0a0e02040e080e000e000e0'
))

# Prix des boutiques : case vide, puis les chiffres (couleur 3 sur couleur 0)
DIGITS = ['0000000000000000', '003c666666663c00', '0018381818181800', '003c66063c607e00', '003c660c06663c00',
          '000c1c3c6c7e0c00', '007c607c06067c00', '003c607c66663c00', '007e060c18181800', '003c663c66663c00',
          '003c66663e063c00']
write(('common', 'gfx_fr_shop_digits.bin'), b''.join(bytes([v, v]) for d in DIGITS for v in bytes.fromhex(d)))

# Choix de partie : le dessin de la barre d'état en sprite (rouge -> 2, blanc -> 3,
# noir -> 1), et sa version « éteinte » (silhouette d'une seule couleur)
EMPTY = ['0' * 8] * 8
ARROW = [
    '00000000',
    '00001000',
    '00001100',
    '11111110',
    '00001100',
    '00001000',
    '00000000',
    '00000000',
]


def order_icon(game, off):
    rows = [r.translate(str.maketrans('0123', '0202' if off else '3201')) for r in ICONS[game]]
    return to_2bpp(rows) + to_2bpp(EMPTY)


write(('common', 'gfx_fr_order_icons.bin'),
      order_icon('ages', False) + order_icon('seasons', False) + to_2bpp(ARROW) + to_2bpp(EMPTY)
      + order_icon('ages', True) + order_icon('seasons', True))
