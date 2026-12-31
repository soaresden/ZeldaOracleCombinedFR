"""Portail de la grotte des boss, et graine Mojo dans l'inventaire (Colibri78, issue 15, 31/12/2026).

- portail : on entre À PIED par la porte du premier donjon. Aventure pas finie : pas de portail.
  Aventure finie : le portail est là, partie liée ou non, coffres de la première Grotte du Héros
  ouverts ou non (dans Seasons, la porte mène alors à une autre grotte). Répondre non : rien ne se
  passe. Répondre oui : les 8 salles, puis retour au portail d'où l'on vient, et on peut sortir ;
- graine : graine Mojo obtenue, chaque page du menu Start puis l'écran Progression et les options :
  la graine n'est dessinée que sur la 2e page (et pendant les défilements qui la montrent).

Usage : python fr/test_portail_boss.py [rom]      (code de retour 1 s'il y a des anomalies)
ZOC_IMAGES=<dossier> : y enregistre aussi les écrans.
"""
import faulthandler, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CASE = os.environ.get('ZOC_CASE')
# portail <partie liée> <coffres ouverts>
CASES = ['%s %s' % c for c in [('ages', 'portail00'), ('ages', 'portail10'), ('seasons', 'portail00'), ('seasons', 'portail01'),
                               ('seasons', 'portail10'), ('ages', 'graine'), ('seasons', 'graine')]]

if not CASE:
    def launch(case):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], capture_output=True, encoding='utf-8',
                           errors='replace', env=dict(os.environ, ZOC_CASE=case, PYTHONIOENCODING='utf-8'))
        lines = [l for l in p.stdout.splitlines() if l.startswith(case)]
        return lines[-1] if lines else '%s ANOMALIE : émulateur figé %s' % (case, p.stderr.strip()[-300:])
    with ThreadPoolExecutor(min(7, max(2, (os.cpu_count() or 4) // 2))) as pool:
        out = list(pool.map(launch, CASES))
    print('\n'.join(out))
    bad = sum(' ok ' not in l for l in out)
    print('\n%d anomalie(s)' % bad)
    sys.exit(1 if bad else 0)

faulthandler.dump_traceback_later(150, exit=True)
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
from PIL import Image
import test_gasha as G

game, kind = CASE.split()
bugs, pics = [], []
t = G.Test(game)
b, pb = t.m, t.r.pb


def shot():
    pb.tick(3, True)
    pics.append(pb.screen.image.convert('RGB').copy())


def report(detail):
    if os.environ.get('ZOC_IMAGES') and pics:
        W = Image.new('RGB', (164 * 6, 148 * ((len(pics) + 5) // 6)), 'magenta')
        for i, p in enumerate(pics):
            W.paste(p, (i % 6 * 164, i // 6 * 148))
        W.resize((W.width * 2, W.height * 2), 0).save(os.path.join(os.environ['ZOC_IMAGES'], CASE.replace(' ', '_') + '.png'))
    print('%s %s %s' % (CASE, 'ANOMALIE' if bugs else 'ok', ' ; '.join(bugs) or detail), flush=True)
    os._exit(0)


def bug(ok, what):
    if not ok:
        bugs.append(what)
    return ok


here = lambda: (t.g('wActiveGroup'), t.g('wActiveRoom'))
link = lambda: (b[0xd00b], b[0xd00d])
SUBID = {'ages': 2, 'seasons': 3}[game]


def portal():
    """Position (y, x) du portail des boss, ou None."""
    for h in range(0xd040, 0xe040, 0x100):
        if b[h] and b[h + 1] == 0x7e and b[h + 2] == SUBID and b[h + 4]:
            return b[h + 0xb], b[h + 0xd]


def settle(n=60):
    for _ in range(60):
        if t.g('wScrollMode') == 1 and not t.g('wPaletteThread_mode') and not t.g('wWarpTransition2'):
            break
        t.tick(5)
    t.tick(n)


def hold(k, n):
    pb.button_press(k)
    t.tick(n)
    pb.button_release(k)


def enter():
    """Par la porte, à pied."""
    t.warp(0, *{'ages': (0x48, 0x31), 'seasons': (0xd4, 0x64)}[game])
    pb.button_press('up')
    for _ in range(40):
        t.tick(5)
        if here()[0] > 1:
            break
    pb.button_release('up')
    settle(200)
    return here()


def walk(y, x):
    """Marche jusqu'au portail : monter de l'escalier, longer la rangée sans statue, puis droit dessus."""
    lane = min(y, 0x68)
    for _ in range(400):
        if t.g('wTextIsActive'):
            return True
        ly, lx = link()
        if abs(lx - x) > 24 and abs(ly - lane) > 1:
            hold('up' if ly > lane else 'down', 2)
        elif abs(lx - x) > 1:
            hold('left' if lx > x else 'right', 2)
        elif abs(ly - y) > 1:
            hold('up' if ly > y else 'down', 2)
        else:
            t.tick(4)
    return False


def answer(yes):
    t.tick(60)
    for _ in range(12):                      # jusqu'à la question
        if not yes:
            t.press('right', 6)
            t.press('down', 6)
        t.press('a', 20)
        if not t.g('wTextIsActive'):
            break


if kind.startswith('portail'):
    linked, chests = int(kind[-2]), int(kind[-1])
    t.s('wIsLinkedGame', linked)
    for r in (3, 5, 6):                      # les 3 coffres de la première Grotte du Héros
        q = t.a('wGroup4Flags') + r
        b[q] = b[q] | 0x20 if chests else b[q] & 0xdf
    t.s('wFileIsCompleted', 0)
    enter()
    bug(portal() is None, 'portail avant la fin de l’aventure')
    t.s('wFileIsCompleted', 1 + linked)
    room = enter()
    shot()
    want = (5, 0x30) if game == 'seasons' and (linked or chests) else (4, 0x04)
    bug(room == want, 'salle %x:%02x' % room)
    at = portal()
    if not bug(at is not None, 'pas de portail dans la salle %x:%02x' % room):
        report('')
    for yes in (0, 1):
        t.s('wLinkHealth', 12)
        if not bug(walk(*at), 'portail pas atteint à pied, Link en %02x,%02x' % link()):
            report('')
        t.tick(40)
        shot()
        answer(yes)
        t.tick(10)
        if not yes:
            t.tick(120)
            bug(here() == room and not t.g('wFrBossRush') and not t.g('wTextIsActive'), 'non : parti quand même')
            hold('right', 16)
    for _ in range(40):
        if t.g('wFrBossRush'):
            break
        t.tick(5)
    seen = []
    for n in range(1, 9):
        for _ in range(80):
            t.tick(5)
            if t.g('wFrBossRush') == n and here() not in seen and here() != room and t.g('wScrollMode') == 1 and not t.g('wPaletteThread_mode'):
                break
        seen.append(here())
        t.tick(20)
        if n in (1, 8):
            shot()
        t.s('wLinkHealth', 12)
        t.s('wNumEnemies', 0)                # boss vaincu : le drapeau que pose le jeu
        t.s('wFrBossRushFlags', t.g('wFrBossRushFlags') | 0x80)
        for _ in range(100):
            t.tick(5)
            t.s('wNumEnemies', 0)
            if t.g('wTextIsActive'):         # certains boss parlent
                t.press('a', 10)
            if t.g('wFrBossRush') != n:
                break
        else:
            bug(False, 'bloqué au boss %d, salle %x:%02x' % ((n,) + here()))
            report('')
    bug(len(set(seen)) == 8, 'salles des boss : %s' % seen)
    for _ in range(100):
        t.tick(5)
        if t.g('wTextIsActive'):
            break
    settle()
    shot()
    bug(here() == room, 'retour en salle %x:%02x' % here())
    bug(portal() == at, 'portail absent au retour')
    for _ in range(12):
        if not t.g('wFrBossRush') and not t.g('wTextIsActive'):
            break
        t.press('a', 60)
    bug(not t.g('wFrBossRush'), 'grotte pas terminée')
    bug(t.g('wNumUnappraisedRingsBcd') == 1, 'anneau pas reçu')
    t.tick(60)
    shot()
    # sortir à pied : vers le milieu de la salle, puis tout en bas
    for _ in range(200):
        ly, lx = link()
        if here() != room:
            break
        if t.g('wTextIsActive'):
            t.press('a', 20)
        elif abs(lx - 0x78) > 2:
            hold('up' if ly > 0x68 else 'down', 2) if abs(ly - 0x68) > 1 else hold('left' if lx > 0x78 else 'right', 2)
        else:
            hold('down', 6)
    settle()
    shot()
    bug(here()[0] == 0, 'pas sorti : salle %x:%02x' % here())
    report('salle %x:%02x, portail en %02x,%02x, retour et sortie' % (room + at))

# ---- graine
t.s('wFileIsCompleted', 1)
b[t.a('wObtainedTreasureFlags') + 0x36 // 8] |= 1 << 0x36 % 8          # TREASURE_MAKU_SEED
t.s('wEssencesObtained', 0xff)
b[t.a('wObtainedTreasureFlags') + 0x40 // 8] |= 1 << 0x40 % 8
for i, v in enumerate((0x11, 0x19, 0x06)):                            # Harpe, sacoche, boomerang
    t.s('wInventoryStorage', v, i + 4)
    b[t.a('wObtainedTreasureFlags') + v // 8] |= 1 << v % 8
SEED = {'ages': {(0xfe, 0x0f), (0xfe, 0x2f), (0xfa, 0x0b), (0xfc, 0x0b)}, 'seasons': {(0xfe, 0x0c), (0xfe, 0x2c), (0xfa, 0x0f), (0xfc, 0x0f)}}[game]


def seed():
    """x de la graine sur l'écran, ou None."""
    s = [(b[0xfe00 + 4 * i + 1], b[0xfe00 + 4 * i]) for i in range(40) if (b[0xfe00 + 4 * i + 2], b[0xfe00 + 4 * i + 3]) in SEED and 0 < b[0xfe00 + 4 * i] < 160]
    return min(s)[0] if len(s) == 4 else None


def watch(key, frames):
    """Appuie, puis relève la graine et le menu à chaque image."""
    pb.button(key, 4)
    got = []
    for i in range(frames):
        t.tick(1)
        got.append((t.g('wOpenedMenuType'), t.g('wInventorySubmenu'), t.g('wMenuActiveState'), t.g('wSubmenuState'), seed()))
        if i in (6, 12):
            shot()
    shot()
    return got


t.warp(*t.start)
first = watch('start', 90)
bug(first[-1][0] == 1 and first[-1][4] is None, 'page 1 : graine %s' % (first[-1],))
second = watch('select', 60)
bug(second[-1][1] == 1 and second[-1][4] is not None, 'page 2 : pas de graine %s' % (second[-1],))
stay = second[-1][4]
third = watch('select', 60)
bug(third[-1][1] == 2 and third[-1][4] is None, 'page 3 : graine %s' % (third[-1],))
xs = [g[4] for g in third if g[4] is not None]
bug(all(p >= q for p, q in zip(xs, xs[1:])), 'défilement de la graine vers la page 3 : %s' % xs)
progress = watch('select', 90)
bug(progress[-1][0] == 0x0a, 'écran Progression pas ouvert %s' % (progress[-1],))
xs = [g[4] for g in progress if g[4] is not None]
bug(not xs, 'graine dessinée %d images pendant le passage à l’écran Progression' % len(xs))
options = watch('select', 90)
bug(options[-1][0] not in (0, 1, 0x0a) and not any(g[4] is not None for g in options), 'options %s' % (options[-1],))
t.press('b', 60)
for _ in range(6):
    if t.g('wOpenedMenuType'):
        t.press('start', 60)
bug(not t.g('wOpenedMenuType'), 'menu resté ouvert')
report('graine seulement en page 2 (x = %02x)' % (stay or 0))
