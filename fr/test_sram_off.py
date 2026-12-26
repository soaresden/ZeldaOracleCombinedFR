"""Filet de sécurité (frRestoreSram, code/bank0.s) : le jeu combiné exécute du code depuis la
RAM de la cartouche. Une écriture entre $0000 et $1fff (pointeur nul, sans effet dans les jeux
d'origine) la coupait et le jeu plantait, jusqu'à la v2.0. Ici on la coupe exprès des centaines
de fois pendant que Link marche et se bat : la partie doit continuer.

Usage : python fr/test_sram_off.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
ROOMS = {'ages': [(0, 0x8a), (0, 0x78), (4, 0x20), (4, 0x40), (1, 0x48), (5, 0x30)],
         'seasons': [(0, 0xe6), (0, 0xd8), (4, 0x20), (4, 0x50), (1, 0x30), (5, 0x20)]}
CASES = ['%s %d' % (g, s) for g in ROOMS for s in (1, 2)]
# Coupures au milieu du code aussi : au début de ces routines très appelées
HOOKS = ('getRandomNumber', 'objectApplySpeed', 'interBankCall', 'checkGlobalFlag')


def one(case):
    game, seed = case.split()
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, A, rng, cuts, armed = r.pb.memory, r.addr, random.Random(int(seed)), [0], [0]

    def cut(_=None):
        if armed[0]:
            armed[0] = 0
            cuts[0] += 1
            m[rng.randrange(0x80)] = rng.choice((0, 1, 2, 8, 0x30))
    for name in HOOKS:
        if A(name) < 0x4000:
            r.pb.hook_register(0, A(name), cut, None)
    m[A('wGlobalFlags') + 1] |= 4
    m[A('wGlobalFlags') + 2] |= 4
    for n, v in (('wMenuDisabled', 0), ('wInventoryB', 5), ('wSwordLevel', 1), ('wLinkMaxHealth', 80)):
        m[A(n)] = v
    last, still = None, 0
    for f in range(600):
        if f % 100 == 0:
            group, room = ROOMS[game][f // 100]
            for n, v in (('wWarpDestGroup', 0x80 | group), ('wWarpDestRoom', room), ('wWarpDestPos', 0x45), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
                m[A(n)] = v
        armed[0] = rng.random() < .7
        if rng.random() < .2:
            cut()
        way = rng.choice(('up', 'down', 'left', 'right'))
        r.pb.button_press(way)
        if rng.random() < .5:
            r.pb.button('b', 3)
        r.pb.tick(8, False)
        r.pb.button_release(way)
        m[A('wLinkHealth')] = 80
        still = still + 1 if m[A('wFrameCounter')] == last else 0
        last = m[A('wFrameCounter')]
        if still > 30:
            return 'le jeu plante après %d coupures' % cuts[0]
    return '' if cuts[0] > 200 and m[A('wActiveGroup')] == ROOMS[game][5][0] else 'test sans effet (%d coupures)' % cuts[0]


if __name__ == '__main__':
    if len(sys.argv) > 2:
        case = sys.argv[2]
        try:
            why = one(case)
        except Exception as e:
            why = 'erreur : %r' % e
        print('%-12s %s' % (case, why or 'OK'))
        sys.stdout.flush()
        os._exit(1 if why else 0)

    def run(c):
        try:
            p = subprocess.run([sys.executable, __file__, rom, c], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=90)
            return p.returncode, p.stdout.decode('utf-8', 'replace')
        except subprocess.TimeoutExpired:
            return 1, '%-12s émulateur bloqué' % c
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(run, CASES))
    for code, out in res:
        print('\n'.join(l for l in out.splitlines() if 'Warn' not in l))
    bad = sum(1 for code, _ in res if code)
    print('%d/%d OK' % (len(CASES) - bad, len(CASES)))
    sys.exit(bad > 0)
