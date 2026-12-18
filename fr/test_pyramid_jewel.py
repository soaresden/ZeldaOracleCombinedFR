"""Seasons en partie liée, grotte sous-marine de Sunken City (salle 5:$12) :
après la scène de Vire (drapeau de salle bit 5), le Joyau Pyramide ($73) doit
réapparaître tant que Link ne l'a pas, même :
1. si Link a déjà la Pousse d'Odeur d'Ages ($4d, l'ancien numéro du joyau) ;
2. si la sauvegarde a le bit 7 de la salle (mis par l'ancien test faux) ;
et ne plus apparaître 3. une fois le joyau ramassé, 4. une fois posé sur la
porte des ruines de Tarm.
(Bug signalé en v1.6 : Vire posait une Pousse d'Odeur, partie bloquée.)

Usage : python fr/test_pyramid_jewel.py [rom]
Code de retour 1 s'il y a des anomalies.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T

PYRAMID, SEEDLING = 0x73, 0x4d
r = T.Runner('seasons')
m = r.pb.memory
A = r.addr
problems = []


def set_treasure(t, on=True):
    a = A('wObtainedTreasureFlags') + (t >> 3)
    if on:
        m[a] |= 1 << (t & 7)
    else:
        m[a] &= ~(1 << (t & 7)) & 0xff


def warp(group, room, pos=0x55):
    m[A('wWarpDestGroup')] = 0x80 | group
    m[A('wWarpDestRoom')] = room
    m[A('wWarpDestPos')] = pos
    m[A('wWarpTransition')] = 1
    m[A('wWarpTransition2')] = 3
    r.pb.tick(250, False)


def treasures():
    res = []
    for x in range(16):
        b = 0xd040 + x * 0x100
        if m[b] and m[b + 1] == 0x60:
            res.append(m[b - 0x40 + 0x70])   # var30 = numéro du trésor (subid = graphisme)
    return res


m[A('wIsLinkedGame')] = 1
room = A('wGroup5Flags') + 0x12
cases = [
    ('pousse d\'odeur déjà obtenue, bit 7 mis (sauvegarde bloquée)', True, 0xa0, False, False, True),
    ('sans pousse, après la scène de Vire', False, 0x20, False, False, True),
    ('joyau déjà ramassé', True, 0xa0, True, False, False),
    ('joyau posé sur la porte des ruines', True, 0xa0, False, True, False),
]
for name, seedling, flags, have, inserted, expect in cases:
    set_treasure(SEEDLING, seedling)
    set_treasure(PYRAMID, have)
    m[A('wInsertedJewels')] = 0x02 if inserted else 0
    m[room] = flags
    warp(0, 0x48)
    m[room] = flags
    warp(5, 0x12)
    t = treasures()
    ok = (PYRAMID in t) == expect and SEEDLING not in t
    print('%-60s trésors %s -> %s' % (name, ['%02x' % x for x in t], 'ok' if ok else 'ANOMALIE'))
    if not ok:
        problems.append(name)

print('\n%d anomalie(s)' % len(problems))
for p in problems:
    print(p)
r.pb.stop(save=False)
sys.exit(1 if problems else 0)
