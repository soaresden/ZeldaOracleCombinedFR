"""Sous-menu des graines (Sacoche, Lance-pierres, Lance-graines) quand la graine choisie
n'est plus possédée : les Tokays volent les Graines Braise et Mystère, mais pas le
Lance-pierres venu de Saisons. Le jeu cherchait la graine sans fin (inventaire gelé).
Toutes les combinaisons : 2 jeux x 3 objets x 5 graines choisies x 31 ensembles possédés,
puis la vraie scène du vol sur la plage du Croissant (Ages 1:aa).

Usage : python fr/test_graines_volees.py [rom]
"""
import io
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
OBJETS = {0x19: 'wSatchelSelectedSeeds', 0x0f: 'wShooterSelectedSeeds', 0x13: 'wSlingshotSelectedSeeds'}
PARTS = 4


def one(game, part):
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    pb, m, A = r.pb, r.pb.memory, r.addr
    m[A('wGlobalFlags') + 1] |= 4; m[A('wGlobalFlags') + 2] |= 4
    m[A('wMenuDisabled')] = 0; m[A('wDisabledObjects')] = 0
    F = A('wObtainedTreasureFlags') + 4
    for t in OBJETS:
        m[A('wObtainedTreasureFlags') + (t >> 3)] |= 1 << (t & 7)
    for n in ('Ember', 'Scent', 'Pegasus', 'Gale', 'Mystery'):
        m[A('wNum%sSeeds' % n)] = 0x20
    for n in ('Slingshot', 'SeedSatchel'):
        m[A('w%sLevel' % n)] = 1
    m[A('wInventorySubmenu0CursorPos')] = 0
    s = io.BytesIO(); pb.save_state(s)
    n = bad = 0
    cas = [(t, ch, pos) for t in OBJETS for ch in range(5) for pos in range(1, 32)]
    for t, ch, pos in cas[part::PARTS]:
        s.seek(0); pb.load_state(s)
        if not r.places:    # MBC5 seulement (pas la version 2 Mo)
            m[0x3000] = game == 'seasons'
        for i in range(18):
            m[A('wInventoryB') + i] = 0
        m[A('wInventoryB') + 2] = t                 # rangé dans la 1re case
        m[A(OBJETS[t])] = ch
        m[F] = m[F] & 0xe0 | pos
        why = ''
        pb.button('start', 4); pb.tick(50, False)
        if m[A('wOpenedMenuType')] != 1:
            why = "l'inventaire ne s'ouvre pas"
        pb.button('b', 4); pb.tick(50, False)       # équiper : ouvre le choix s'il y a 2 graines ou plus
        choix = bin(pos).count('1') > 1
        if choix:
            pb.button('b', 4); pb.tick(50, False)   # prendre la graine montrée
        if not why and m[A('wInventoryB')] != t:
            why = "l'objet n'est pas équipé"
        g = m[A(OBJETS[t])]
        if not why and choix and not pos >> g & 1:
            why = 'graine %d choisie sans la posséder' % g
        if not why and choix and pos >> ch & 1 and g != ch:
            why = 'le choix commence sur la graine %d au lieu de %d' % (g, ch)
        pb.button('start', 4); pb.tick(60, False)
        if m[A('wOpenedMenuType')]:
            why = 'inventaire gelé'
        n += 1
        if why:
            bad += 1
            if bad <= 3:
                print('  %s objet %02x, choisie %d, possédées %s : %s' % (game, t, ch, format(pos, '05b')[::-1], why))
    print('%s %d/%d %d essais %d anomalies' % (game, part, PARTS, n, bad), flush=True)
    os._exit(0)


def vol(ch):
    """la scène du vol, Lance-pierres rangé et réglé sur la graine ch"""
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner('ages')
    pb, m, A = r.pb, r.pb.memory, r.addr
    m[A('wGlobalFlags') + 1] |= 4; m[A('wGlobalFlags') + 2] |= 4
    m[A('wMenuDisabled')] = 0; m[A('wDisabledObjects')] = 0
    F, sac = A('wObtainedTreasureFlags'), [5, 1, 0x19, 3, 0x16, 0x17, 0x15, 0x11, 0x13, 6]
    for i in range(18):
        m[A('wInventoryB') + i] = sac[i] if i < len(sac) else 0
    for t in sac + [0x20, 0x21, 0x22, 0x23, 0x24]:
        m[F + (t >> 3)] |= 1 << (t & 7)
    for n in ('Ember', 'Scent', 'Pegasus', 'Gale', 'Mystery'):
        m[A('wNum%sSeeds' % n)] = 0x20
    for n in ('Sword', 'Shield', 'Slingshot', 'SeedSatchel', 'Bracelet', 'Feather', 'Boomerang'):
        m[A('w%sLevel' % n)] = 1
    m[A('wSlingshotSelectedSeeds')] = m[A('wShooterSelectedSeeds')] = ch
    inv = lambda: [m[A('wInventoryB') + i] for i in range(18)]
    for k, v in (('wWarpDestGroup', 0x81), ('wWarpDestRoom', 0xaa), ('wWarpDestPos', 0x42), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
        m[A(k)] = v
    for i in range(260):
        pb.tick(20, False)
        if m[A('wTextIsActive')]:
            pb.button('a', 4)
        if i > 30 and not (m[A('wDisabledObjects')] or m[A('wMenuDisabled')]) and 5 not in inv():
            break
    why, want = '', ch if ch in (1, 2, 3) else 1
    if 0x19 in inv() or m[F + 4] & 0x11:
        why = "les Tokays n'ont pas volé les graines"
    elif (m[A('wSlingshotSelectedSeeds')], m[A('wShooterSelectedSeeds')]) != (want, want):
        why = 'graines choisies %d %d' % (m[A('wSlingshotSelectedSeeds')], m[A('wShooterSelectedSeeds')])
    pb.button('start', 4); pb.tick(60, False)
    m[A('wInventorySubmenu0CursorPos')] = inv()[2:].index(0x13); pb.tick(20, False)
    for _ in range(2):
        pb.button('b', 4); pb.tick(60, False)
    pb.button('start', 4); pb.tick(80, False)
    if m[A('wOpenedMenuType')]:
        why = 'inventaire gelé'
    elif not why and (inv()[0] != 0x13 or m[A('wSlingshotSelectedSeeds')] != want):
        why = 'Lance-pierres pas équipé'
    print('vol, graine %d : %s 1 essais %d anomalies' % (ch, why or 'OK', bool(why)), flush=True)
    os._exit(0)


def main():
    def run(c):
        p = subprocess.run([sys.executable, '-u', os.path.abspath(__file__), rom], env=dict(os.environ, PYTHONIOENCODING='utf-8', ZOC_GRAINES='%s %d' % c),
                           capture_output=True, text=True, encoding='utf-8')
        return [l for l in (p.stdout + p.stderr).splitlines() if 'Warning' not in l]
    bad = 0
    with ThreadPoolExecutor(8) as ex:
        for out in ex.map(run, [(g, i) for g in ('ages', 'seasons') for i in range(PARTS)] + [('vol', i) for i in range(5)]):
            print('\n'.join(out), flush=True)
            bad += int(out[-1].split()[-2]) if out and out[-1].endswith('anomalies') else 1
    print('%d anomalie(s)' % bad)
    return bad


if os.environ.get('ZOC_GRAINES'):
    g, i = os.environ['ZOC_GRAINES'].split()
    vol(int(i)) if g == 'vol' else one(g, int(i))
sys.exit(1 if main() else 0)
