"""Voyage dans le temps, Ages (Colibri78, issue 15, 31/12/2026) : le décor se brouillait pendant la dissolution.

Les 21 téléporteurs (Mélodie des Échos jouée à côté, puis Link marche dessus), et les Mélodies des
Courants et des Âges jouées ailleurs. Pendant toute la dissolution, image par image : le plan du
décor ne bouge pas, et aucun dessin étranger n'arrive dans les tuiles du décor. Puis Link arrive
dans la même salle, à l'autre époque.

Usage : python fr/test_teleporteurs.py [rom]      (code de retour 1 s'il y a des anomalies)
ZOC_IMAGES=<dossier> : y enregistre aussi les écrans.
"""
import faulthandler, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CASE = os.environ.get('ZOC_CASE')
# époque, salle, y et x du téléporteur ; puis, si l'endroit d'à côté ne va pas, où jouer (y, x)
PORTALS = [(0, 0x13, 0x48, 0x28, 0x68, 0x28), (0, 0x13, 0x48, 0x78, 0x68, 0x78), (0, 0x0b, 0x48, 0x78), (0, 0x1b, 0x28, 0x48),
           (0, 0x1d, 0x28, 0x48), (0, 0x20, 0x28, 0x48), (0, 0x39, 0x28, 0x28), (0, 0x3a, 0x28, 0x18, 0x48, 0x28),
           (0, 0x3c, 0x68, 0x18), (0, 0x41, 0x28, 0x78), (0, 0x51, 0x48, 0x48), (0, 0x68, 0x18, 0x38),
           (0, 0xa9, 0x58, 0x78), (0, 0xcd, 0x28, 0x68), (1, 0x1b, 0x28, 0x48), (1, 0x20, 0x28, 0x18),
           (1, 0x41, 0x28, 0x78), (1, 0x48, 0x48, 0x58), (1, 0x51, 0x48, 0x48), (1, 0xcd, 0x48, 0x58), (1, 0xd9, 0x18, 0x88)]
GROUPS = 7
CASES = ['echos%d' % i for i in range(GROUPS)] + ['courants', 'ages']

if not CASE:
    def launch(case):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], capture_output=True, encoding='utf-8',
                           errors='replace', env=dict(os.environ, ZOC_CASE=case, PYTHONIOENCODING='utf-8'))
        lines = [l for l in p.stdout.splitlines() if l.startswith(case + ' ')]
        return lines[-1] if lines else '%s ANOMALIE : émulateur figé %s' % (case, p.stderr.strip()[-300:])
    with ThreadPoolExecutor(min(8, max(2, (os.cpu_count() or 4) // 2))) as pool:
        out = list(pool.map(launch, CASES))
    print('\n'.join(out))
    bad = sum(' ok ' not in l for l in out)
    print('\n%d anomalie(s)' % bad)
    sys.exit(1 if bad else 0)

faulthandler.dump_traceback_later(150, exit=True)
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
from PIL import Image
import test_gasha as G

CUTSCENE_INDEX, TIMEWARP, PORTAL_SPOT = 0xc2ef, 0x1b, 0xd7
bugs, rows = [], []
t = G.Test('ages')
b, pb = t.m, t.r.pb
for n in (0x11, 0x25, 0x26, 0x27):           # Harpe et ses trois mélodies
    b[t.a('wObtainedTreasureFlags') + n // 8] |= 1 << n % 8
for n in ('wLinkHealth', 'wLinkMaxHealth'):   # les salles ont des ennemis
    t.s(n, 0x40)
b[t.a('wPresentRoomFlags') + 0x3a] |= 0x40    # l'Arbre Maku y parle la première fois, sur fond noir
t.s('wInventoryB', 0)
t.s('wInventoryA', 0x11)
MAPS = [(bank, a) for bank in (0, 1) for a in (0x9800, 0x9c00)]
maps = lambda: [bytes(b[bank, a:a + 0x3ff]) for bank, a in MAPS]
tiles = lambda: bytes(b[0, 0x9000:0x9800])


def go(y, x):
    b[0xd00b], b[0xd00d] = y, x


def travel(song, group, room, y, x, py=None, px=None):
    name = '%x:%02x (%02x,%02x)' % (group, room, y, x)
    if py is None:
        py, px = y, x + 0x18 if x < 0x60 else x - 0x18
    t.warp(group, room, (py & 0xf0) | px >> 4)
    b[t.a('wRoomLayout') + ((y & 0xf0) | x >> 4)] = PORTAL_SPOT     # certains sont cachés : terre, pierre, buisson
    t.tick(30)
    t.s('wNumEnemies', 0)
    t.s('wSelectedHarpSong', song)
    go(py, px)
    t.tick(4)
    t.press('a', 20)
    if song == 1:
        for _ in range(120):
            t.tick(5)
            if not t.g('wDisabledObjects') and not t.g('wLinkPlayingInstrument'):
                break
        t.tick(30)
        go(y, x)
    pics, seen, wrong, first, lit = [], 0, set(), None, 0
    for _ in range(900):
        before = first or (maps(), tiles())
        pb.tick(1, True)
        if b[CUTSCENE_INDEX] == TIMEWARP and t.g('wCutsceneState') == 1:
            first, seen = before, seen + 1
            if sum(u != v for q, w in zip(first[0], maps()) for u, v in zip(q, w)) > 40:    # (l'eau et les fleurs bougent)
                wrong.add('plan du décor écrasé')
            if sum(v & ~u & 0xff != 0 for u, v in zip(first[1], tiles())) > 300:
                wrong.add('dessins étrangers')
            if seen in (1, 8, 14, 20, 30, 40):
                pics.append(pb.screen.image.convert('RGB').copy())
        elif seen and b[CUTSCENE_INDEX] != TIMEWARP and t.g('wScrollMode') == 1 and not t.g('wPaletteThread_mode'):
            break
    t.tick(30)
    pb.tick(1, True)
    pics.append(pb.screen.image.convert('RGB').copy())
    rows.append(pics)
    here = t.g('wActiveGroup'), t.g('wActiveRoom')
    if not seen:
        wrong = {'pas de voyage'}
    elif here != (group ^ 1, room):
        wrong.add('arrivée en %x:%02x' % here)
    if wrong:
        bugs.append('%s : %s' % (name, ', '.join(sorted(wrong))))


if CASE.startswith('echos'):
    todo = [(1,) + p for p in PORTALS[int(CASE[5:])::GROUPS]]
elif CASE == 'courants':                     # du passé vers le présent
    todo = [(2,) + PORTALS[i] for i in (17, 16, 19)]
else:                                        # dans les deux sens
    todo = [(3,) + PORTALS[i] for i in (6, 17, 13)]
for p in todo:
    travel(*p)
if os.environ.get('ZOC_IMAGES'):
    W = Image.new('RGB', (164 * max(map(len, rows)), 148 * len(rows)), 'magenta')
    for i, r in enumerate(rows):
        for k, p in enumerate(r):
            W.paste(p, (k * 164, i * 148))
    W.save(os.path.join(os.environ['ZOC_IMAGES'], CASE + '.png'))
print('%s %s %s' % (CASE, 'ANOMALIE' if bugs else 'ok', ' ; '.join(bugs) or '%d voyages' % len(todo)), flush=True)
os._exit(0)
