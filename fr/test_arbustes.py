"""Arbustes à brûler, Ages (Colibri78, issue 15, 01/01/2027).

- 0:54 (levier du pont) : pas d'arbuste à côté du levier, comme dans la version européenne.
- 0:6b (cimetière Yoll) : l'arbuste brûlé ne repousse pas quand Link revient ; avant d'être brûlé, il est bien là.
- 0:48 : même règle que dans le jeu d'origine (sert de repère).

Usage : python fr/test_arbustes.py [rom]      (code de retour 1 s'il y a des anomalies)
ZOC_IMAGES=<dossier> : y enregistre aussi les écrans.
"""
import faulthandler, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
faulthandler.dump_traceback_later(150, exit=True)
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_gasha as G

BUSH, GROUND, EMBER = 0xce, 0x3a, 0x20
t = G.Test('ages')
b, pb = t.m, t.r.pb
for n in ('wLinkHealth', 'wLinkMaxHealth'):      # les salles ont des ennemis
    t.s(n, 0x40)
for n in (0x19, EMBER):                          # sacoche, graines Braise
    b[t.a('wObtainedTreasureFlags') + n // 8] |= 1 << n % 8
for n, v in (('wNumEmberSeeds', 0x20), ('wSeedSatchelLevel', 1), ('wSatchelSelectedSeeds', 0), ('wInventoryB', 0), ('wInventoryA', 0x19)):
    t.s(n, v)
tile = lambda pos: b[t.a('wRoomLayout') + pos]
flags = lambda room: b[t.a('wPresentRoomFlags') + room]


def photo(name):
    if os.environ.get('ZOC_IMAGES'):
        pb.tick(1, True)
        pb.screen.image.convert('RGB').resize((480, 432), 0).save(os.path.join(os.environ['ZOC_IMAGES'], name + '.png'))


def enter(room, pos):
    t.warp(0, room, pos)
    t.tick(40)
    t.s('wNumEnemies', 0)


enter(0x54, 0x66)
photo('levier')
t.check(tile(0x67) == GROUND, "0:54 : case à côté du levier = %02x" % tile(0x67))
t.check(tile(0x68) == 0x9f, '0:54 : levier = %02x' % tile(0x68))

for room, bush, beside in ((0x6b, 0x42, 0x41), (0x48, 0x68, 0x69)):
    enter(room, beside)
    photo('%02x-avant' % room)
    t.check(tile(bush) == BUSH, '0:%02x : pas d arbuste au départ (%02x)' % (room, tile(bush)))
    enter(0x58, 0x44)                            # sans y toucher : toujours là au retour
    enter(room, beside)
    t.check(tile(bush) == BUSH and not flags(room) & 2, '0:%02x : arbuste disparu sans être brûlé' % room)
    t.press('right' if beside < bush else 'left', 6)
    t.press('a', 10)
    t.tick(160)
    t.check(tile(bush) == GROUND, '0:%02x : arbuste pas brûlé (%02x)' % (room, tile(bush)))
    t.check(flags(room) & 2, '0:%02x : rien de retenu' % room)
    enter(0x58, 0x44)
    enter(room, beside)
    photo('%02x-retour' % room)
    t.check(tile(bush) == GROUND, '0:%02x : l arbuste a repoussé' % room)
print('%s %s' % ('ANOMALIE' if t.errors else 'ok', ' ; '.join(t.errors)), flush=True)
os._exit(1 if t.errors else 0)
