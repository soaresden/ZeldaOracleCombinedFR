"""Seasons : tables de sauts qui étaient restées en adresses d'origine alors que
le code a bougé dans le hack.
- Façade (mini-boss du donjon 2) : une attaque sur quatre sautait n'importe où,
  le boss restait figé (GitHub, issue #6) ;
- les personnages de la fin (interaction $a9).

Usage : python fr/test_facade.py [rom]      (code de retour 1 s'il y a des anomalies)
"""
import faulthandler, os, sys
faulthandler.dump_traceback_later(60, exit=True)   # un jeu planté peut figer l'émulateur
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T

problems = []
r = T.Runner('seasons')
m, A = r.pb.memory, r.addr


def check(name, ok, detail):
    print('%-34s %s  %s' % (name, 'ok' if ok else 'ANOMALIE', detail), flush=True)
    if not ok:
        problems.append(name)


for n, v in (('wWarpDestGroup', 0x84), ('wWarpDestRoom', 0x21), ('wWarpDestPos', 0x87),
             ('wWarpTransition', 1), ('wWarpTransition2', 3)):
    m[A(n)] = v
r.pb.tick(250, False)
boss = next((0xd080 + x * 0x100 for x in range(16) if m[0xd080 + x * 0x100] and m[0xd081 + x * 0x100] == 0x71), None)
if boss is None:
    check('Façade présent', False, 'salle %02x' % m[A('wActiveRoom')])
else:
    m[A('wLinkMaxHealth')] = 0x40
    for attack in range(3):
        # Attendre le début d'une attaque, choisir laquelle, et suivre le cycle complet
        seen, spawned = [], set()
        for _ in range(2500):
            m[A('wLinkHealth')] = 0x40
            m[0xd00b], m[0xd00d] = 0x88, 0x78
            if m[boss + 4] in (9, 10):
                m[boss + 3] = attack
            r.pb.tick(1, False)
            k = (m[boss + 4], m[boss + 5])
            if not seen or seen[-1] != k:
                seen.append(k)
            if m[boss + 4] == 0xb:
                spawned |= {m[0xd0c1 + x * 0x100] for x in range(16) if m[0xd0c0 + x * 0x100]}
                spawned |= {0x100 | m[0xd081 + x * 0x100] for x in range(16)
                            if m[0xd080 + x * 0x100] and 0xd080 + x * 0x100 != boss}
            if (0xb, 1) in seen and seen[-1][0] == 9:
                break
        states = [s for s, _ in seen]
        ok = 0xb in states and 0xc in states and states[-1] == 9 and spawned
        check('Façade, attaque %d' % attack, ok, 'états %s, lancé %s' % (
            ' '.join('%x.%x' % k for k in seen[-9:]), ' '.join('%03x' % s for s in sorted(spawned)) or 'rien'))

# Personnages de la fin : la scène avance avec $cfc0
for subid in (0, 1, 3):
    b = 0xdd40
    for i in range(0x40):
        m[b + i] = 0
    m[0xcfc0] = 0
    m[b + 0xb], m[b + 0xd], m[b + 2], m[b + 1], m[b] = 0x58, 0x58, subid, 0xa9, 1
    path = []
    for i in range(400):
        m[0xcfc0] = 0 if i < 30 else 1 if i < 60 else 2
        r.pb.tick(1, False)
        k = (m[b + 4], m[b + 5])
        if not path or path[-1] != k:
            path.append(k)
    check('fin de Seasons, personnage %d' % subid, path[-1] == (1, 5), ' '.join('%x.%x' % k for k in path))
    m[b] = 0

print('\n%d anomalie(s)' % len(problems))
sys.stdout.flush()
os._exit(1 if problems else 0)
