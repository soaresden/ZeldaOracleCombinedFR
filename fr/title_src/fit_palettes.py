"""Réduit une image 160x144 aux contraintes du fond de la Game Boy Color : 8
palettes de 4 couleurs, une palette par tuile 8x8, 384 tuiles au plus.

Part de plusieurs tirages de 8 palettes, puis alterne « chaque tuile choisit sa
palette » et « chaque palette reprend les 4 couleurs qui abîment le moins ses
tuiles », et garde le meilleur résultat.

Usage : python fr/title_src/fit_palettes.py entrée.png sortie.png [x0,y0,x1,y1]
  x0,y0,x1,y1 : tuiles qui comptent plus que les autres (x1, y1 non compris)
"""
import itertools
import random
import sys
from collections import Counter

import numpy as np
from PIL import Image

# Couleurs presque identiques dans l'image : ramenées à la première
MERGE = {(112, 104, 32): (112, 96, 32), (80, 192, 224): (96, 192, 224), (48, 184, 232): (96, 192, 224),
         (240, 240, 248): (224, 240, 248), (232, 248, 248): (224, 240, 248), (248, 248, 232): (224, 240, 248),
         (208, 120, 0): (192, 112, 0), (232, 184, 0): (208, 176, 0)}
RUNS, ROUNDS = 400, 15
WEIGHT = 5


def main():
    im = Image.open(sys.argv[1]).convert('RGB').point(lambda v: v & 0xf8)
    px = [[MERGE.get(im.getpixel((tx * 8 + x, ty * 8 + y)), im.getpixel((tx * 8 + x, ty * 8 + y)))
           for y in range(8) for x in range(8)] for ty in range(18) for tx in range(20)]
    colors = sorted({c for t in px for c in t})
    index = {c: i for i, c in enumerate(colors)}
    n = len(colors)
    count = np.zeros((360, n))
    for i, t in enumerate(px):
        for c, k in Counter(t).items():
            count[i, index[c]] = k
    if len(sys.argv) > 3:
        x0, y0, x1, y1 = map(int, sys.argv[3].split(','))
        for i in range(360):
            if x0 <= i % 20 < x1 and y0 <= i // 20 < y1:
                count[i] *= WEIGHT
    rgb = np.array(colors, float)
    # Distance avec la luminosité mise en avant (les contours comptent plus que la teinte)
    lum = rgb @ np.array([.3, .59, .11])
    dist = ((rgb[:, None] - rgb[None]) ** 2 @ np.array([.3, .59, .11])) + (lum[:, None] - lum[None]) ** 2

    def tile_errors(pal):
        return count @ dist[:, list(pal)].min(axis=1)

    sets = [tuple(np.nonzero(count[i])[0]) for i in range(360)]
    small = sorted({s for s in sets if len(s) <= 4}, key=len, reverse=True)
    best = (1e18, None)
    for run in range(RUNS):
        rnd = random.Random(run)
        pals = []
        for s in rnd.sample([s for s in small if len(s) >= 3], 8):
            pals.append(tuple(s))
        for _ in range(ROUNDS):
            errors = np.stack([tile_errors(p) for p in pals])
            choice = errors.argmin(axis=0)
            new = []
            for k in range(8):
                mine = count[choice == k]
                if not len(mine):   # palette inutile : la donner à la tuile la plus abîmée
                    worst = int(errors.min(axis=0).argmax())
                    new.append(tuple(np.argsort(-count[worst])[:4]))
                    continue
                total = mine.sum(axis=0)
                cand = [c for c in np.argsort(-total)[:11] if total[c]]
                combos = list(itertools.combinations(cand, min(4, len(cand))))
                cost = [float(total @ dist[:, list(c)].min(axis=1)) for c in combos]
                new.append(combos[int(np.argmin(cost))])
            if new == pals:
                break
            pals = new
        errors = np.stack([tile_errors(p) for p in pals])
        total = errors.min(axis=0).sum()
        if total < best[0]:
            best = (total, pals, errors.argmin(axis=0))
    total, pals, choice = best
    out = Image.new('RGB', (160, 144))
    changed = 0
    for i, t in enumerate(px):
        pal = [colors[c] for c in pals[choice[i]]]
        changed += any(c not in pal for c in t)
        for k, c in enumerate(t):
            q = pal[int(dist[index[c], list(pals[choice[i]])].argmin())]
            out.putpixel((i % 20 * 8 + k % 8, i // 20 * 8 + k // 8), q)
    out.save(sys.argv[2])
    tiles = {out.crop((x * 8, y * 8, x * 8 + 8, y * 8 + 8)).tobytes() for x in range(20) for y in range(18)}
    print('erreur %d, %d tuiles retouchées, %d tuiles différentes' % (total, changed, len(tiles)))
    for p in pals:
        print([colors[c] for c in p])


main()
