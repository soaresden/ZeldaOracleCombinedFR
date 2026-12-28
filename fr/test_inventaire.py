"""Inventaire commun : rien ne doit disparaître ni réapparaître.
 generique  : le générique de fin de Seasons ne touche pas aux objets rangés
 boomerang  : le jeu du boomerang (caverne dorée) rend les objets à leur place
 perte      : un objet perdu dans un jeu est perdu dans l'autre (et on peut le racheter)
 reparation : une partie abîmée par la v1.9 (objets effacés) est réparée au chargement
 bombes     : le sac de bombes s'arrête à 99
 sons       : un son qui n'existe pas ne fige pas le jeu

Usage : python fr/test_inventaire.py [rom] [cas,cas...]    (ZOC_SYMS = dossier des .sym d'une autre version)
Sans liste, les cas tournent en parallèle. Code de retour 1 s'il y a des anomalies.
"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CAS = ['generique', 'boomerang', 'perte-ages', 'perte-seasons', 'reparation-ages', 'reparation-seasons', 'bombes', 'sons-ages', 'sons-seasons']
if len(sys.argv) < 3:
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    ps = [(c, subprocess.Popen([sys.executable, '-u', __file__, rom, c], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)) for c in CAS]
    bad = 0
    for c, p in ps:
        o = p.communicate()[0].decode('utf-8', 'replace')
        print('\n'.join(l for l in o.splitlines() if 'Warning' not in l)); bad += p.returncode != 0
    print('%d anomalie(s)' % bad); sys.exit(bad > 0)
cas = sys.argv[2]
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T
jeu = 'ages' if cas.endswith('ages') else 'seasons'
ram = os.path.join(ROOT, 'fr', 'test_data', 'v1.9-abimee-%s.ram' % jeu) if cas.startswith('reparation') else None
r = T.Runner(jeu, ram); m = r.pb.memory; A = r.addr
N = 22
inv = lambda: [m[A('wInventoryB') + i] for i in range(N)]
flag = lambda t: m[A('wObtainedTreasureFlags') + (t >> 3)] >> (t & 7) & 1
OBJ = [0x05, 0x01, 0x03, 0x06, 0x17, 0x16, 0x19, 0x08, 0x13, 0x07, 0x0a, 0x04, 0x0f, 0x11, 0x0d, 0x15]


def remplir(objets=OBJ):
    for i in range(4): m[A('wObtainedTreasureFlags') + i] = 0
    for i in range(N):
        m[A('wInventoryB') + i] = objets[i] if i < len(objets) else 0
    for t in list(objets) + [2]: m[A('wObtainedTreasureFlags') + (t >> 3)] |= 1 << (t & 7)
    m[A('wSwordLevel')] = m[A('wShieldLevel')] = m[A('wBoomerangLevel')] = 1; m[A('wSeedSatchelLevel')] = 1
    m[A('wNumBombs')] = m[A('wMaxBombs')] = 0x10


pb = []
hx = lambda l: ' '.join('%02x' % x for x in l)
if cas == 'generique':
    # Dernier tableau du générique (étape 1, état 4) : c'est là que l'inventaire est touché
    remplir(); avant = inv(); vu = [avant]
    m[0xcbc1], m[0xcbc2], m[0xcbb4], m[0xcfde] = 1, 4, 0x0b, 1; m[A('wPaletteThread_mode')] = 0
    r.callbank('_endgameCutsceneHandler_0a_stage1'); vu.append(inv())
    print('generique  : étape', m[0xcbc1], '| avant', hx(avant[:8]), '| après', hx(vu[-1][:8]))
    if m[0xcbc1] != 2: pb.append("le générique n'a pas avancé")
    if vu[-1][2:] != avant[2:]: pb.append('objets rangés effacés : ' + hx(sorted(set(avant[2:]) - set(vu[-1]))))
elif cas == 'boomerang':
    remplir([t for t in OBJ if t != 6]); avant = inv()
    m[0xff8b] = 6; r.callbank('putAwayLinksItems', 2); pendant = inv()
    r.callbank('seasonsFunc_15_5cf7'); apres = inv()
    print('boomerang  : avant', hx(avant[:6]), '| pendant', hx(pendant[:6]), '| après', hx(apres))
    if apres != avant: pb.append('inventaire changé')
elif cas.startswith('perte'):
    remplir(); r.swap(); r.swap()
    f1 = flag(1); r.call('loseTreasure', a=1); r.pb.tick(2, False)
    r.swap()
    print('%-11s: bouclier perdu en %s -> dans l\'autre jeu : case %s, drapeau %d' % (cas, jeu, 1 in inv(), flag(1)))
    if flag(1) or 1 in inv(): pb.append('encore possédé dans l\'autre jeu')
    if not all(flag(t) for t in OBJ if t != 1): pb.append('un autre objet a perdu son drapeau')
    r.call('giveTreasure', a=1, c=1); r.pb.tick(2, False)
    if inv().count(1) != 1 or not flag(1): pb.append('rachat raté')
    r.swap()
    if inv().count(1) != 1 or not flag(1): pb.append('bouclier racheté absent au retour')
    if inv().count(5) != 1: pb.append('épée')
elif cas.startswith('reparation'):
    # Sauvegarde faite avec la v1.9 par fr/abimer_v19.py : sacoche et bracelet effacés,
    # deuxième épée, bouclier mangé par un Like-Like, sac de bombes à $b0
    ap = inv(); print('%-18s: après chargement %s | sac %02x' % (cas, hx(ap), m[A('wMaxBombs')]))
    if not all(ap.count(t) == 1 for t in OBJ if t != 1): pb.append('objets manquants ou en double')
    if 1 in ap: pb.append('le bouclier perdu est revenu')
    if m[A('wMaxBombs')] != 0x99: pb.append('sac')
    r.swap(); r.swap()
    if sorted(inv()) != sorted(ap): pb.append('changé après deux échanges')
elif cas == 'bombes':
    for g, fs in (('seasons', ['unluckySailor_increaseBombCapacityAndCount']), ('ages', ['tokayGiveBombUpgrade'])):
        if r.game != g: r.swap()
        m[A('wNumBombs')] = m[A('wMaxBombs')] = 0x10; suite = []
        for _ in range(7): r.callbank(fs[0]); suite.append(m[A('wMaxBombs')])
        print('bombes     :', g, hx(suite))
        if suite != [0x30, 0x50, 0x70, 0x90, 0x99, 0x99, 0x99]: pb.append(g + ' : capacité fausse')
elif cas.startswith('sons'):
    ie = m[0xffff]; mauvais = []
    import io
    f = io.BytesIO(); r.pb.save_state(f)
    for s in range(0xd0, 0x100):
        if 0xf0 <= s <= 0xfc: continue
        f.seek(0); r.pb.load_state(f)
        if r.game == 'seasons' and not r.places: m[0x3000] = 1    # MBC5 seulement (pas la version 2 Mo)
        r.call('playSound', a=s); r.pb.tick(40, False); c = m[A('wFrameCounter')]; r.pb.tick(7, False)
        if m[0xffff] != ie or m[A('wFrameCounter')] == c: mauvais.append(s)
    print('%-11s: figent %s' % (cas, hx(mauvais) or 'aucun'))
    if mauvais: pb.append('sons qui figent le jeu')
for p in pb: print('  ANOMALIE', cas, ':', p)
sys.stdout.flush(); os._exit(bool(pb))
