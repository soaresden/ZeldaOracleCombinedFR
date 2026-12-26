"""Graine Vent (téléport vers les arbres à graines) dans les deux jeux, présent et
passé : sans aucun arbre visité dans ce jeu (graines venues de l'autre aventure), le
menu cherchait un arbre sans fin et le jeu se figeait (écran blanc, jusqu'à la v1.9) ;
la graine ne doit alors rien faire. Avec un arbre visité, le menu s'ouvre et le
téléport marche.

Usage : python fr/test_gale.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
# jeu, groupe, salle de départ, case, arbre (salle)
PLACES = {'ages': (0, 0x8a, 0x45, 0x78), 'passe': (1, 0x48, 0x45, 0x78), 'seasons': (0, 0xe6, 0x65, 0xf8)}
CASES = ['%s %s' % (p, c) for p in PLACES for c in ('aucun', 'arbre')]


def one(name):
    lieu, cas = name.split()
    game = 'ages' if lieu == 'passe' else lieu
    group, room, pos, tree = PLACES[lieu]
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick, A = r.pb.memory, r.pb.tick, r.addr
    flags = A('wGlobalFlags')
    m[flags + 1] |= 4                                       # GLOBALFLAG_INTRO_DONE
    m[flags + 2] |= 4                                       # GLOBALFLAG_MAKU_TREE_SAVED
    rooms = A('wPastRoomFlags' if lieu == 'passe' else 'wPresentRoomFlags')
    for k, v in (('wWarpDestGroup', 0x80 | group), ('wWarpDestRoom', room), ('wWarpDestPos', pos), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
        m[A(k)] = v
    tick(250, False)
    where = lambda: (m[A('wActiveGroup')], m[A('wActiveRoom')])
    assert where() == (group, room), 'salle %x:%02x' % where()
    for i in range(0x100):
        m[rooms + i] &= 0xef
    if cas == 'arbre':
        m[rooms + tree] |= 0x10
    m[A('wInventoryB')] = 0x19                              # sacoche, graines Vent
    m[A('wSeedSatchelLevel')] = 1
    m[A('wNumGaleSeeds')] = 0x20
    m[A('wObtainedTreasureFlags') + 4] |= 0x1f
    m[A('wSatchelSelectedSeeds')] = 3
    m[A('wMenuDisabled')] = m[A('wDisabledObjects')] = 0
    m[A('wStatusBarNeedsRefresh')] = 0xff
    tick(20, False)
    r.pb.button('b', 6)
    menu = 0
    last, still = m[A('wFrameCounter')], 0
    for _ in range(500):
        tick(1, False)
        menu |= m[A('wOpenedMenuType')]
        still = 0 if m[A('wFrameCounter')] != last else still + 1
        last = m[A('wFrameCounter')]
    if still > 200:
        return 'le jeu est figé'
    if m[A('wNumGaleSeeds')] == 0x20:
        return 'la graine ne part pas'
    if cas == 'aucun':
        if menu:
            return 'le menu s\'ouvre sans arbre'
    else:
        if menu != 5:
            return 'le menu ne s\'ouvre pas (%d)' % menu
        for _ in range(12):
            r.pb.button('a', 4)
            tick(60, False)
        tick(200, False)
        if where() != (group, tree):
            return 'téléport raté : %x:%02x' % where()
    start, moved = (m[0xd00b], m[0xd00d]), False
    for way in ('left', 'right', 'down'):
        r.pb.button_press(way)
        tick(20, False)
        r.pb.button_release(way)
        moved |= start != (m[0xd00b], m[0xd00d])
    if m[A('wMenuDisabled')] or m[A('wDisabledObjects')] or not moved:
        return 'Link ne bouge plus (menu %d, objets %d)' % (m[A('wMenuDisabled')], m[A('wDisabledObjects')])
    return ''


if __name__ == '__main__':
    if len(sys.argv) > 2:
        case = sys.argv[2]
        try:
            why = one(case)
        except Exception as e:
            why = 'erreur : %r' % e
        print('%-16s %s' % (case, why or 'OK'))
        sys.stdout.flush()
        os._exit(1 if why else 0)
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda c: subprocess.run([sys.executable, __file__, rom, c], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL), CASES))
    for p in res:
        print('\n'.join(l for l in p.stdout.decode('utf-8', 'replace').splitlines() if 'Warn' not in l))
    bad = sum(1 for p in res if p.returncode)
    print('%d/%d OK' % (len(CASES) - bad, len(CASES)))
    sys.exit(bad > 0)
