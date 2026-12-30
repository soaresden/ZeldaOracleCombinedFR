"""Dessins signalés dans l'issue 15 (Colibri78), dans les deux jeux :
- prix : dans chaque boutique, les bons chiffres, et les icônes de l'autre jeu dans la barre
  d'état (Gants Magnétiques, Baguette, Harpe) intactes, avant et après l'inventaire ;
- fenetre : fenêtre des graines ouverte de plusieurs cases, Harpe dans chaque autre case :
  fenêtre unie, sans rayures ni morceau de Harpe ;
- minerai : le Minerai Fou montre le minerai, pas la cape ;
- anneau : évaluer un anneau dans une grande salle : même image que dans une petite, et la
  caméra revient à sa place ;
- fichiers : au choix de la partie, Link tient la Baguette (Seasons d'abord) ou la Harpe (Ages
  d'abord), avec Din ou Nayru une fois l'aventure finie ; triforce seulement en mode héros.

Usage : python fr/test_issue15.py [rom]      (code de retour 1 s'il y a des anomalies)
ZOC_IMAGES=<dossier> : y enregistre aussi les écrans.
"""
import faulthandler, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CASE = os.environ.get('ZOC_CASE')
CASES = ['%s %s' % (g, k) for g in ('ages', 'seasons') for k in ('prix', 'fenetre0', 'fenetre1', 'minerai', 'anneau')] + ['ages fichiers']

if not CASE:
    def launch(case):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], capture_output=True, encoding='utf-8',
                           errors='replace', env=dict(os.environ, ZOC_CASE=case, PYTHONIOENCODING='utf-8'))
        lines = [l for l in p.stdout.splitlines() if l.startswith(case)]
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
import numpy as np
from PIL import Image
import test_gasha as G

game, kind = CASE.split()
SHOPS = {'ages': [(2, 0x5e, 0x75), (2, 0x7e, 0x75), (3, 0xfe, 0x75), (3, 0xed, 0x75)],
         'seasons': [(3, 0xa6, 0x75), (3, 0xaf, 0x65), (3, 0xb0, 0x65), (3, 0x9c, 0x75)]}
PRICES = {'ages': [[30, 10], [300, 300, 500], [100, 100, 100], [300, 300]],
          'seasons': [[20, 30, 10], [100, 100, 100], [300, 300, 200], []]}
bugs, pics = [], []


def report(detail):
    if os.environ.get('ZOC_IMAGES') and pics:
        W = Image.new('RGB', (164 * 6, 148 * ((len(pics) + 5) // 6)), 'magenta')
        for i, p in enumerate(pics):
            W.paste(Image.fromarray(p), (i % 6 * 164, i // 6 * 148))
        W.resize((W.width * 2, W.height * 2), 0).save(os.path.join(os.environ['ZOC_IMAGES'], CASE.replace(' ', '_') + '.png'))
    print('%s %s %s' % (CASE, 'ANOMALIE' if bugs else 'ok', ' ; '.join(bugs) or detail), flush=True)
    os._exit(0)


def bug(ok, what):
    if not ok:
        bugs.append(what)


def screen(pb):
    pb.tick(1, True)
    return np.array(pb.screen.image.convert('RGB'))


def asset(*path):
    return open(os.path.join(ROOT, 'oracles-disasm', *path), 'rb').read()


if kind == 'fichiers':
    r = G.T.Runner(game)
    pb = r.pb
    pb.stop(save=False)
    from pyboy import PyBoy
    pb = PyBoy(rom, window='null', cgb=True, sound_emulated=True, sound_volume=0)
    pb.set_emulation_speed(0)
    for step in G.T.BOOT.split(','):
        pb.tick(int(step[1:]), False) if step[0] == 'w' else (pb.button(step[1:], 4), pb.tick(12, False))
    files, seen = r.addr('w4FileDisplayVariables'), {}
    for linked in (0, 1):
        for done in (0, 1):
            for hero in (0, 1):
                for n, v in enumerate((0x10, 0x10, 0x10, 0x10, 0, 0, linked | 2 * linked, done | 2 * hero)):
                    pb.memory[4, files + n] = v
                pb.tick(40, False)
                pics.append(screen(pb))
                oam = [tuple(pb.memory[0xfe00 + 4 * i + k] for k in range(4)) for i in range(40)]
                oam = [o for o in oam if 0 < o[0] < 160]
                seen[linked, done, hero] = {o[2] for o in oam if 0x46 <= o[0] <= 0x4e + 16 and o[1] < 0x78}
    link = {k: v for k, v in seen.items() if not k[2]}
    bug(len({frozenset(v) for v in link.values()}) == 4, 'dessins de Link identiques : %s' % link)
    rod, harp = {0x1a, 0x1c}, {0x14}
    bug(all(seen[k[0], k[1], 0] == v or k[2] for k, v in seen.items()), 'triforce hors du mode héros')
    bug(rod <= seen[1, 0, 0] and harp <= seen[0, 0, 0], 'Baguette ou Harpe absente : %s' % link)
    report('Baguette, Harpe, Din, Nayru')

t = G.Test(game)
b = t.m


def give(n):
    b[t.a('wObtainedTreasureFlags') + n // 8] |= 1 << n % 8


def equip(items, ab):
    t.s('wInventoryB', ab[0])
    t.s('wInventoryA', ab[1])
    for i in range(16):
        t.s('wInventoryStorage', items[i] if i < len(items) else 0, i)
    for i in list(items) + list(ab) + list(range(0x20, 0x28)):
        give(i)
    t.s('wSelectedHarpSong', 2)
    t.s('wObtainedSeasons', 0x0f)
    for i in range(5):
        t.s('wNumEmberSeeds', 0x50, i)
    t.s('wStatusBarNeedsRefresh', 0xff)


def close():
    for _ in range(6):
        if not t.g('wOpenedMenuType'):
            return
        t.press('start', 60)
    bug(False, 'inventaire resté ouvert')


if kind == 'prix':
    digits = asset('gfx', 'common', 'gfx_fr_shop_digits.bin')
    extra, where = asset('gfx', game, 'gfx_fr_hud_extra.bin'), 0x92c0 if game == 'ages' else 0x9320
    done = 0
    for ab in ((0x08, 0x11), (0x07, 0x08)):
        equip([0x05, 0x19], ab)
        for lv in ('wSwordLevel', 'wSeedSatchelLevel'):
            t.s(lv, 1)
        for shop, want in zip(SHOPS[game], PRICES[game]):
            t.warp(*shop)
            for when in ('entrée', 'après l’inventaire'):
                t.tick(60)
                pics.append(screen(t.r.pb))
                here = '%x:%02x (%s)' % (shop[0], shop[1], when)
                # les prix, lus sur l'écran : chaque chiffre reconnu par sa forme
                img = pics[-1][16:112] if not b[0, 0x3ff6] else pics[-1][:96]
                dark = (img.astype(int).sum(2) < 120)
                found = []
                for y in range(0, img.shape[0] - 7, 8):
                    row = ''
                    for x in range(0, 160, 8):
                        cell = dark[y:y + 8, x:x + 8]
                        hit = [d for d in range(10) if all(int(''.join('01'[int(c)] for c in cell[k]), 2) == digits[16 * (d + 1) + 2 * k] for k in range(8))]
                        row += str(hit[0]) if hit else ' '
                    found += [int(v) for v in row.split() if len(v) > 1]
                bug(found == want, 'prix %s au lieu de %s, %s' % (found, want, here))
                bug(bytes(b[0, where:where + len(extra)]) == extra, 'icônes de la barre abîmées, ' + here)
                done += 1
                if when == 'entrée':
                    t.press('start', 60)
                    bug(t.g('wOpenedMenuType') == 1, 'inventaire pas ouvert, ' + here)
                    close()
    report('%d écrans de boutique' % done)

if kind.startswith('fenetre'):
    base = [0x03, 0x06, 0x0a, 0x15, 0x16, 0x0e, 0x17, 0x13, 0x0d, 0x08, 0x04, 0x0c, 0x02, 0x0f, 0]
    n = 0

    def window(pos, harp):
        items = base[:]
        for i, v in sorted([(pos, 0x19)] + ([] if harp is None else [(harp, 0x11)])):
            items.insert(i, v)
        equip(items[:16], (0x01, 0x05))
        t.s('wInventorySubmenu', 0)
        t.s('wInventorySubmenu0CursorPos', pos)
        t.press('start', 60)
        for _ in range(4):                  # un appui pendant que le texte se dessine est ignoré
            t.press('a', 60)
            if t.g('wInventory.cbb8'):
                break
        p = screen(t.r.pb)
        t.press('b', 20)
        close()
        # la fenêtre : tout le rectangle qui diffère de l'inventaire
        y = (32 if pos >= 8 else 72) - (16 if b[0, 0x3ff6] else 0)
        return p, p[y:y + 32, 16:144]

    for pos in (0, 6) if kind[-1] == '0' else (9, 15):
        p, ref = window(pos, None)
        pics.append(p)
        plain = ref[:4].reshape(-1, 3)
        bug((plain == plain[0]).all() and plain[0].astype(int).sum() < 450, 'fenêtre mal repérée, case %d' % pos)
        for harp in range(16):
            if harp == pos:
                continue
            p, w = window(pos, harp)
            n += 1
            # PyBoy laisse voir un sprite sous un autre sprite caché par le décor, ce qu'une
            # vraie console ne fait pas : ne compter que ce qui dépasse sur la couleur 0
            # (le fond de la fenêtre de Seasons ; celle d'Ages est en couleur 1).
            if ((w != ref).any(2) & (ref == plain[0]).all(2)).any() and game == 'seasons':
                bug(False, 'harpe visible sous la fenêtre (graines case %d, harpe case %d)' % (pos, harp))
                pics.append(p)
        pics.append(p)
    report('%d fenêtres' % n)

if kind == 'minerai':
    equip([0x05, 0x19], (0x1e, 0x05))
    t.warp(*G.PLACES[game][0])
    right = t.r.rom_read('spr_item_icons_1', 0x160)[0x140:]
    t.r.pb.button('b', 4)
    ok = False
    for _ in range(12):
        t.tick(2)
        ok = ok or bytes(b[1, 0x8520:0x8540]) == right
    pics.append(screen(t.r.pb))
    bug(ok, 'dessin du Minerai Fou incorrect')
    report('minerai')

if kind == 'anneau':
    if not b[0, 0x3fd9]:
        report('option éteinte')
    import test_anneaux as A
    looks = []
    sym = open(os.path.join(G.T.syms_folder(), game + '.sym')).read()     # mémoire haute : 0000ffaa
    camera = [int(sym.split(' ' + n + '\n')[0][-4:], 16) for n in ('hCameraY', 'hCameraX')]
    for place in (G.PLACES[game][0], G.PLACES[game][2]):
        t = A.Test(game)
        b = t.m
        t.warp(*place)
        for d in (('right',) * 3 if place[0] == 4 else ()):
            t.r.pb.button(d, 60)
            t.tick(64)
        cam = lambda: [b[a] for a in camera]
        before = cam()
        t.clear()
        t.give(3)       # évalué par la question qui s'affiche tout de suite
        t.give(4)       # par l'inventaire
        t.tick(5)
        t.s('wFrRingNew', 0)
        t.close_text()
        t.inventory_page2()
        t.s('wInventorySubmenu1CursorPos', 0x0e)
        t.tick(4)
        look = []
        for _ in range(6):
            t.press('a', 220)      # le temps que tout le texte s'affiche
            look.append(screen(t.r.pb))
        pics += look
        # la boîte de texte, sans la flèche « suite » qui clignote en bas à droite
        looks.append([(p[16:] if not b[0, 0x3ff6] else p[:128])[80:, :142] for p in look])
        for i in range(16):
            if not t.g('wOpenedMenuType'):
                break
            t.press('a' if t.g('wTextIsActive') else 'b', 60)
        t.tick(30)
        pics.append(screen(t.r.pb))
        bug(not t.g('wOpenedMenuType'), 'menu resté ouvert')
        bug(cam() == before, 'caméra %s au lieu de %s après le menu' % (cam(), before))
    bug(any(before), 'salle trop petite : caméra à 0')
    diff = [i for i, (x, y) in enumerate(zip(*looks)) if not (x == y).all()]
    bug(not diff, 'textes mal placés dans la grande salle (écrans %s)' % diff)
    report('même affichage dans une grande salle')
