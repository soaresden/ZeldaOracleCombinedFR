"""binjgb est compilé avec 16 Mo de mémoire : trop peu pour une cartouche de 8 Mo. On change seulement ce nombre
dans binjgb.wasm (64 Mo, pris au fur et à mesure). À relancer si on remplace l'émulateur.

binjgb is built with 16 MB of memory, not enough for an 8 MB cartridge: this only changes that number (to 64 MB).
"""
import os

ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jeu', 'emulateur', 'binjgb.wasm')
PAGES = 1024                                                # de 64 Ko


def leb(d, p):
    r = s = 0
    while True:
        b = d[p]
        p += 1
        r |= (b & 127) << s
        s += 7
        if not b & 128:
            return r, p


d = bytearray(open(ICI, 'rb').read())
p = 8
while p < len(d):
    sorte = d[p]
    taille, debut = leb(d, p + 1)
    if sorte == 5:                                          # la section « memory » : une mémoire, minimum = maximum
        mini, fin = leb(d, debut + 2)
        maxi, fin = leb(d, fin)
        assert d[debut] == 1 and d[debut + 1] == 1 and mini == maxi and fin == debut + taille and taille == 6, 'binjgb.wasm a changé'
        d[debut + 2:fin] = bytes([PAGES & 127 | 128, PAGES >> 7]) * 2
        open(ICI, 'wb').write(d)
        print('mémoire : %d Ko -> %d Ko' % (mini * 64, PAGES * 64))
        break
    p = debut + taille
