"""Fabrique fr/test_data/v1.9-abimee-<jeu>.ram : une partie de la v1.9 où des objets rangés
ont été effacés (générique de Seasons, jeu du boomerang). Sert à test_inventaire.py.

Usage : ZOC_SYMS=<dossier des .sym de la v1.9> python fr/abimer_v19.py <rom v1.9> ages|seasons
"""
import io, os, sys
rom, jeu = sys.argv[1:3]; sys.argv = ['x', rom]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T
r = T.Runner(jeu); m = r.pb.memory; A = r.addr
OBJ = [0x05, 0x01, 0x03, 0x06, 0x17, 0x16, 0x19, 0x08, 0x13, 0x07, 0x0a, 0x04, 0x0f, 0x11, 0x0d, 0x15]
def remplir():
    for i in range(22): m[A('wInventoryB') + i] = OBJ[i] if i < len(OBJ) else 0
    for t in OBJ: m[A('wObtainedTreasureFlags') + (t >> 3)] |= 1 << (t & 7)
    for n in ('wSwordLevel', 'wShieldLevel', 'wBoomerangLevel', 'wSeedSatchelLevel', 'wBraceletLevel', 'wFeatherLevel'): m[A(n)] = 1
remplir(); r.swap(); r.swap(); r.call('saveFileInGame'); r.pb.tick(20, False)
r.call('loseTreasure', a=1); r.pb.tick(2, False)
i = A('wInventoryB'); print([hex(m[i + k]) for k in range(16)])
m[i + 5] = m[i + 6] = 0; m[i + 16] = 5; m[A('wMaxBombs')] = 0xb0
r.call('saveFileInGame'); r.pb.tick(60, False)
f = io.BytesIO(); f.close = lambda: None; r.pb.stop(ram_file=f); d = f.getvalue()
p = os.path.join(ROOT, 'fr', 'test_data', 'v1.9-abimee-%s.ram' % jeu); os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, 'wb').write(d); print(p, len(d)); sys.stdout.flush(); os._exit(0)
