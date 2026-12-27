"""Fin des deux aventures, jouée depuis le générique :
- la première demande s'il faut sauvegarder : « Oui » marque la partie finie (1) ;
- la partie liée n'enregistre rien dans les jeux d'origine : le hack note sa fin (2)
  et la défaite de Ganon dans la dernière sauvegarde, et seulement elle.
Ces marques font apparaître la grotte des boss (salle 4:04) et le bouton « Héros ».

Usage : python fr/test_fins.py [rom]      (code de retour 1 s'il y a des anomalies)
"""
import faulthandler, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CASE = os.environ.get('ZOC_CASE')
CASES = ['%s %s' % (g, k) for g in ('ages', 'seasons') for k in ('seule', 'liée', 'portail')]

if not CASE:
    def launch(case):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], capture_output=True, encoding='utf-8',
                           errors='replace', env=dict(os.environ, ZOC_CASE=case, PYTHONIOENCODING='utf-8'))
        lines = [l for l in p.stdout.splitlines() if l.startswith(case)]
        return lines[-1] if lines else '%s ANOMALIE : émulateur figé' % case
    with ThreadPoolExecutor(6) as pool:
        out = list(pool.map(launch, CASES))
    print('\n'.join(out))
    bad = sum(' ok ' not in l for l in out)
    print('\n%d anomalie(s)' % bad)
    sys.exit(1 if bad else 0)

faulthandler.dump_traceback_later(110, exit=True)
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T

game, kind = CASE.split()
r = T.Runner(game)
m, A, pb = r.pb.memory, r.addr, r.pb


def report(ok, detail):
    print('%s %s %s' % (CASE, 'ok' if ok else 'ANOMALIE', detail), flush=True)
    os._exit(0)


if kind == 'portail':
    seen = []
    for mark in (0, 1, 2):
        m[A('wFileIsCompleted')] = mark
        for n, v in (('wWarpDestGroup', 0x84), ('wWarpDestRoom', 0x04), ('wWarpDestPos', 0x63),
                     ('wWarpTransition', 1), ('wWarpTransition2', 3)):
            m[A(n)] = v
        pb.tick(250, False)
        seen.append(any(m[1, 0xd040 + x * 0x100] and m[1, 0xd041 + x * 0x100] == 0x7e for x in range(16)))
    on = bool(m[0, 0x3fdc])   # option éteinte : jamais de portail
    report(seen == [False, on, on], 'portail des boss : %s (option %s)' % (seen, 'allumée' if on else 'éteinte'))

linked = kind == 'liée'
m[A('wIsLinkedGame')] = int(linked)
bank, base = 2 if game == 'ages' else 3, A('wFileStart')
SLOTS = (0xa010, 0xa560, 0xaab0)


def cart(name):
    return [m[bank, s + A(name) - base] for s in SLOTS]


m[A('wCutsceneTrigger')] = 0x0a
began = False
for n in range(1600):
    pb.tick(16, False)
    began = began or m[0xc2ef] == 0x0a
    if any(cart('wFileIsCompleted')) or began and m[0xc2ef] == 0:
        break
    if m[A('wTextIsActive')]:
        pb.button('right', 4)
        pb.tick(10, False)
        pb.button('a', 4)
        pb.tick(20, False)
    elif n % 10 == 0:
        pb.button('a' if n % 20 else 'start', 4)
        pb.tick(8, False)
pb.tick(60, False)
done, ganon = max(cart('wFileIsCompleted')), max(x & 4 for x in cart('wGlobalFlags')) >> 2
full = m[0, 0x3ffe]
report((done, ganon) == ((2, full) if linked else (1, 0)), 'dans la sauvegarde : finie %d, Ganon %d' % (done, ganon))
