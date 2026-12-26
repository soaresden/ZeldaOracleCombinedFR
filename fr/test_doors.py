"""Portes vers l'autre jeu, chez Vasu (OPT_DOORS_PLACE = 0), dans la bibliothèque
de Farore (1) ou aux deux endroits (2), ouvertes dès le début (OPT_DOORS_LATER = 0)
ou une fois le jeu fini ou dans la partie liée (1, noté « + » ; « 0+ » = comme à
l'origine), dans les deux jeux, en marchant vraiment : avertissement « Non » puis
« Oui », passage dans l'autre jeu, retour au bon endroit, sortie normale de la
salle, mur quand la porte est ailleurs ou pas encore ouverte.
Captures dans out/shots_doors/.

Usage : python fr/test_doors.py [rom]
"""
import faulthandler
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
SHOTS = os.path.join(ROOT, 'out', 'shots_doors')
OTHER = {'ages': 'seasons', 'seasons': 'ages'}
VASU = {'ages': (2, 0xee), 'seasons': (3, 0x91)}
FARORE = {'ages': (5, 0xcf), 'seasons': (4, 0xe8)}
# x devant la porte vers l'autre jeu, puis devant la sortie normale
VASU_X = {'ages': (0x70, 0x30), 'seasons': (0x30, 0x70)}
# jeu, option, lieu, action, état de la partie
CASES = ['%s %s %s' % (g, l, t) for g in ('ages', 'seasons') for l in ('0 vasu', '1 farore', '2 vasu', '2 farore') for t in ('passage', 'sortie')]
CASES += ['%s %s' % (g, c) for g in ('ages', 'seasons') for c in (
    '0 farore mur', '1 vasu mur', '1 vasu mur fini',
    '0+ vasu mur', '0+ vasu passage fini', '0+ vasu passage liée', '0+ vasu sortie', '0+ vasu sortie fini', '0+ farore mur', '0+ farore mur fini',
    '1+ farore mur', '1+ farore passage fini', '1+ farore passage liée', '1+ farore sortie', '1+ farore sortie fini', '1+ vasu mur', '1+ vasu mur fini', '1+ vasu mur liée',
    '2+ vasu mur', '2+ farore mur', '2+ vasu passage fini', '2+ farore passage fini', '2+ vasu passage liée', '2+ farore passage liée')]


def one(name):
    game, opt, lieu, act, etat = (name.split() + [''])[:5]
    opt, later, farore = int(opt[0]), opt.endswith('+'), lieu == 'farore'
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick = r.pb.memory, r.pb.tick
    m[0, 0x3ffc], m[0, 0x3ffd] = opt, later
    n = [0]
    A = lambda s: r.addr(s)
    where = lambda: (m[A('wActiveGroup')], m[A('wActiveRoom')])
    FINI = {'ages': 0x14, 'seasons': 0x28}[game]     # GLOBALFLAG_FINISHEDGAME
    m[A('wIsLinkedGame')] = etat == 'liée'
    if etat == 'fini':
        m[A('wGlobalFlags') + (FINI >> 3)] |= 1 << (FINI & 7)

    def shot(label):
        tick(1, True)
        os.makedirs(SHOTS, exist_ok=True)
        r.pb.screen.image.convert('RGB').save(os.path.join(SHOTS, '%s_%d_%s.png' % (name.replace(' ', '_').replace('+', 'plus'), n[0], label)))
        n[0] += 1

    def goto(place, x):
        g, rm = place
        big = place == FARORE[r.game]
        for k, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', rm), ('wWarpDestPos', 0x85 if big else 0x55),
                     ('wWarpTransition', 1), ('wWarpTransition2', 3)):
            m[A(k)] = v
        tick(250, False)
        assert where() == place, 'salle %s au lieu de %s' % (where(), place)
        m[0xd00b], m[0xd00d] = 0x88 if big else 0x60, x
        tick(10, False)

    def down(frames=400, until=lambda: False):
        r.pb.button_press('down')
        for _ in range(frames):
            tick(1, False)
            if until():
                break
        r.pb.button_release('down')

    def cross():
        """Passe la porte ; renvoie True si on est arrivé dans l'autre jeu"""
        place = FARORE[r.game] if farore else VASU[r.game]
        x = 0x58 if farore else VASU_X[r.game][0]
        swapped = []
        bank, addr = 0, A('wSwapGame')
        asked = False
        for answer in ('non', 'oui'):
            goto(place, x)
            shot('devant')
            down(until=lambda: m[A('wTextIsActive')] or m[addr] or where() != place)
            for _ in range(400):
                tick(1, False)
                if m[addr]:
                    swapped.append(1)
                    break
                if m[A('wTextIsActive')]:
                    break
            if swapped:
                break
            if not m[A('wTextIsActive')]:
                return 'ni question ni passage, en %02x:%02x' % where()
            asked = True
            shot('question')
            assert where() == place, 'question posée ailleurs : %02x:%02x' % where()
            # page après page (leur nombre dépend de la langue), jusqu'à la fin du texte
            for _ in range(8):
                tick(150, False)
                if answer == 'non':
                    r.pb.button('right', 4); tick(20, False)
                shot('page')
                r.pb.button('a', 4)
                for _ in range(120):
                    tick(1, False)
                    if m[addr]:
                        swapped.append(1)
                        break
                if swapped or not m[A('wTextIsActive')]:
                    break
            for _ in range(0 if swapped else 200):
                tick(1, False)
                if m[addr]:
                    swapped.append(1)
                    break
            if answer == 'non':
                if swapped:
                    return '« Non » fait passer quand même'
                if where() != place or m[A('wTextIsActive')] or m[A('wDisabledObjects')]:
                    shot('bloque')
                    return '« Non » ne rend pas la main (%02x:%02x texte %02x gel %02x)' % (where() + (m[A('wTextIsActive')], m[A('wDisabledObjects')]))
            if swapped:
                break
        if not swapped:
            return '« Oui » ne fait pas passer'
        tick(500, False)
        r.set_game(OTHER[r.game])
        return ''

    if act == 'mur':
        place = FARORE[game] if farore else VASU[game]
        goto(place, 0x58 if farore else VASU_X[game][0])
        shot('mur')
        down(200, lambda: where() != place)
        shot('mur')
        return '' if where() == place and not m[A('wTextIsActive')] else 'la porte murée laisse passer'
    if act == 'sortie':
        place = FARORE[game] if farore else VASU[game]
        goto(place, 0xc8 if farore else VASU_X[game][1])
        down(300, lambda: where() != place)
        tick(200, False)
        shot('dehors')
        return '' if where() != place and not m[A('wSwapGame')] else 'la sortie normale ne marche plus (%02x:%02x)' % where()
    why = cross()
    if why:
        return why
    shot('autre_jeu')
    # une partie neuve commence par son introduction : on la passe comme les autres tests
    calm = 0
    for _ in range(900):
        r.run('w20,pa' if m[A('wTextIsActive')] else 'w20')
        calm = 0 if where()[0] or m[A('wTextIsActive')] or m[A('wDisabledObjects')] or m[A('wMenuDisabled')] else calm + 1
        if calm > 12:
            break
    shot('apres_intro')
    why = cross()
    if why:
        return 'dans l\'autre jeu : ' + why
    tick(200, False)
    shot('retour')
    y, x = m[0xd00b], m[0xd00d]
    want = FARORE[game] if farore else (0, 0x58 if game == 'ages' else 0xe8)
    if where() != want:
        return 'retour en %02x:%02x au lieu de %02x:%02x' % (where() + want)
    r.pb.button_press('up'); tick(20, False); r.pb.button_release('up'); r.pb.button_press('down' if not farore else 'up'); tick(20, False)
    r.pb.button_release('up'); r.pb.button_release('down')
    if (m[0xd00b], m[0xd00d]) == (y, x):
        return 'Link ne bouge pas au retour'
    return ''


def main():
    env = dict(os.environ, PYTHONIOENCODING='utf-8')

    def run(c):
        p = subprocess.run([sys.executable, '-u', os.path.abspath(__file__), rom], env=dict(env, ZOC_DOORS=c),
                           capture_output=True, text=True, encoding='utf-8')
        out = [l for l in (p.stdout + p.stderr).splitlines() if 'Warning' not in l]
        return c, out[-1] if out else 'arrêt %d' % p.returncode
    bad = 0
    with ThreadPoolExecutor(8) as ex:
        for c, line in ex.map(run, CASES):
            ok = line == 'OK'
            bad += not ok
            print('%-32s %s' % (c, line), flush=True)
    print('%d anomalie(s)' % bad)
    return bad


if os.environ.get('ZOC_DOORS'):
    faulthandler.dump_traceback_later(100, exit=True)
    res = one(os.environ['ZOC_DOORS'])
    print(res or 'OK', flush=True)
    os._exit(0)
sys.exit(1 if main() else 0)
