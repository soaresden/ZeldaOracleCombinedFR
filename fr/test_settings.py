"""Test des réglages choisis dans le jeu (oracles-disasm/code/crossworldSettings.s) : la langue et la place de la
barre d'état.

depart  : sauvegarde vide : l'écran des drapeaux s'affiche ; chaque langue se choisit et reste après extinction ; il ne
          revient plus, sauf avec Select tenu ; Start ne l'évite pas la première fois.
page    : dans chaque jeu : Select après la 3e page de l'inventaire ; changer la barre, la langue ; revenir à la 1re page ;
          l'inventaire est dans la nouvelle langue ; l'écran de jeu est le même que dans une ROM réglée ainsi d'office ;
          le réglage est gardé dans l'autre jeu ; les fichiers de la cartouche ne changent pas.
abime   : un réglage illisible n'est pas pris (l'écran revient) ; effacer un fichier ne l'efface pas.

Usage : python fr/test_settings.py [rom]      (code de retour 1 s'il y a des anomalies ; ZOC_IMAGES=<dossier> : les écrans)
"""
import faulthandler
import io
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc.gbc')
CASES = ['depart', 'abime'] + ['page %s %d' % (g, n) for g in ('ages', 'seasons') for n in (0, 1)]
case = os.environ.get('ZOC_CASE')
if not case:
    def launch(name):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], capture_output=True, encoding='utf-8',
                           errors='replace', env=dict(os.environ, ZOC_CASE=name, PYTHONIOENCODING='utf-8'))
        lines = [x for x in p.stdout.splitlines() if x.startswith(name)]
        return '\n'.join(lines) or '%s ANOMALIE : %s' % (name, p.stderr.strip()[-600:])
    with ThreadPoolExecutor(6) as pool:
        out = list(pool.map(launch, CASES))
    print('\n'.join(out))
    bad = sum('ANOMALIE' in x for x in out)
    print('%d anomalie(s)' % bad)
    sys.exit(bad > 0)

faulthandler.dump_traceback_later(170, exit=True)
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import numpy as np
from PIL import Image
from pyboy import PyBoy
import test_items as T

LANGUAGE, BAR = 0x3fd8, 0x3ff6
A = {name: a for name, (b, a) in T.load_syms('ages').items()}
bugs, pics = [], []
TITLES = {}


def check(ok, what):
    if not ok:
        bugs.append(what)


def rom_with(language, bar):
    data = bytearray(open(rom, 'rb').read())
    data[LANGUAGE], data[BAR] = language, bar
    return io.BytesIO(data)


class Sram(io.BytesIO):
    def close(self):
        pass


def start(ram=None, source=None):
    pb = PyBoy(source or rom, window='null', cgb=True, sound_emulated=True, sound_volume=0,
               ram_file=io.BytesIO(ram or bytes(0x8000)))
    pb.set_emulation_speed(0)
    return pb


def stop(pb):
    f = Sram()
    pb.stop(ram_file=f)
    return f.getvalue()


def shot(pb):
    pb.tick(1, True)
    im = np.array(pb.screen.image.convert('RGB'))
    pics.append(im)
    return im


def key(pb, name, n=24):
    pb.button(name, 4)
    pb.tick(n, False)


def settings(pb):
    return pb.memory[A['wFrLanguage']], int(pb.memory[A['wFrHudAtBottom']] != 0)


def end(detail):
    if os.environ.get('ZOC_IMAGES') and pics:
        W = Image.new('RGB', (164 * 6, 148 * ((len(pics) + 5) // 6)), 'magenta')
        for i, p in enumerate(pics):
            W.paste(Image.fromarray(p), (i % 6 * 164, i // 6 * 148))
        W.save(os.path.join(os.environ['ZOC_IMAGES'], 'settings_%s.png' % case.replace(' ', '_')))
    print('%s : %s' % (case, 'ANOMALIE ' + ' ; '.join(bugs) if bugs else 'ok, ' + detail), flush=True)
    os._exit(bool(bugs))


STAGE = 0xc2e6
if case == 'depart':
    seen = []
    for n in range(5):
        pb = start()
        for _ in range(6):
            key(pb, 'start', 70)        # Start pendant les logos n'évite pas l'écran
            if pb.memory[STAGE] == 5:
                break
        pb.tick(60, False)
        check(pb.memory[STAGE] == 5, 'pas d\'écran au 1er départ')
        moves = ['right'] * n if n < 3 else ['left'] * (5 - n)
        for k in moves:
            key(pb, k)
        if n % 2:
            key(pb, 'down')
            key(pb, 'right')
        seen.append(shot(pb))
        check(settings(pb) == (n, n % 2), 'choix %d : %s' % (n, settings(pb)))
        key(pb, 'a' if n % 2 else 'start', 90)
        check(pb.memory[STAGE] == 2, 'le film ne suit pas')
        ram = stop(pb)
        pb = start(ram)
        pb.tick(480, False)
        check(pb.memory[STAGE] == 2 and settings(pb) == (n, n % 2), '2e départ : étape %d, %s' % (pb.memory[STAGE], settings(pb)))
        for _ in range(2):
            key(pb, 'start', 150)
        shot(pb)                        # choix du fichier, dans la langue
        stop(pb)
    check(len({s.tobytes() for s in seen}) == 5, 'écrans identiques')
    pb = start(ram)
    pb.button_press('select')
    pb.tick(480, False)
    check(pb.memory[STAGE] == 5, 'Select tenu : pas d\'écran')
    check(settings(pb) == (4, 0), 'Select tenu : %s' % (settings(pb),))
    pb.button_release('select')
    stop(pb)
    pb = start(None, rom_with(3, 1))    # langue donnée d'office : pas de question
    pb.tick(480, False)
    check(pb.memory[STAGE] == 2 and settings(pb) == (2, 1), 'langue d\'office : %s' % (settings(pb),))
    stop(pb)
    end('5 langues, gardées après extinction')

if case == 'abime':
    good = bytes.fromhex('5a4f43310201') + bytes([0x5d])
    for name, i, v, asked in (('bon', 0, 0x5a, 2), ('signature', 1, 0, 5), ('langue', 4, 9, 5), ('somme', 6, 0, 5)):
        ram = bytearray(0x8000)
        ram[0x5ff0:0x5ff7] = good
        ram[0x5ff0 + i] = v
        pb = start(bytes(ram))
        pb.tick(480, False)
        check(pb.memory[STAGE] == asked, '%s : étape %d' % (name, pb.memory[STAGE]))
        stop(pb)
    # Nouvelle partie, copie, effacement : le réglage reste
    ram = bytearray(0x8000)
    ram[0x5ff0:0x5ff7] = good
    pb = start(bytes(ram))
    for step in T.NEW_GAME['ages'].split(','):
        if step[0] == 'w':
            pb.tick(int(step[1:]), False)
        else:
            key(pb, step[1:], 12)
    ram = stop(pb)
    check(ram[0x5ff0:0x5ff7] == good, 'réglage perdu : nouvelle partie')
    check(any(ram[0x4010:0x4560]), 'pas de fichier créé')
    pb = start(ram)
    pb.tick(1300, False)
    for k in 'start start'.split():
        key(pb, k, 150)
    shot(pb)
    for k in 'down down down right a'.split():      # effacer...
        key(pb, k, 40)
    shot(pb)
    for k in 'a a a'.split():
        key(pb, k, 60)
        shot(pb)
    after = stop(pb)
    check(after[0x5ff0:0x5ff7] == good, 'réglage perdu : effacement')
    end('fichier effacé : %s' % (after[0x4010:0x4560] != ram[0x4010:0x4560]))


def scene(r):
    """L'écran de jeu, Link immobile"""
    r.pb.tick(60, False)
    return shot(r.pb)


def warp(r, group, room, pos):
    m = r.pb.memory
    for k, v in (('wWarpDestGroup', 0x80 | group), ('wWarpDestRoom', room), ('wWarpDestPos', pos),
                 ('wWarpTransition', 1), ('wWarpTransition2', 3)):
        m[r.addr(k)] = v
    r.pb.tick(220, False)
    m[r.addr('wMenuDisabled')] = m[r.addr('wDisabledObjects')] = 0
    assert (m[r.addr('wActiveGroup')], m[r.addr('wActiveRoom')]) == (group, room), 'salle'


def same(r, want):
    """Points différents avec l'écran `want` : les personnages bougent, la plus proche de 30 images"""
    best = 99999
    for _ in range(30):
        r.pb.tick(3, True)
        im = np.array(r.pb.screen.image.convert('RGB'))
        best = min(best, int((im != want).any(2).sum()))
    return best


def runner(game, language, bar):
    """Une partie dans une ROM dont le réglage est donné d'office"""
    path = os.path.join(ROOT, 'out', 'v24' if os.path.isdir(os.path.join(ROOT, 'out', 'v24')) else '',
                        'reglee-%s-%d-%d-%d.gbc' % (game, language, bar, os.getpid()))
    open(path, 'wb').write(rom_with(language, bar).getvalue())
    old, T.ROM = T.ROM, path
    try:
        r = T.Runner(game)
    finally:
        T.ROM = old
        os.remove(path)
    m = r.pb.memory
    m[r.addr('wGlobalFlags') + 1] |= 4      # débuts de partie passés
    m[r.addr('wGlobalFlags') + 2] |= 4
    warp(r, *PLACES[game])
    return r


# Une boutique : le même écran d'un essai à l'autre (rien ne bouge)
PLACES = {'ages': (2, 0xe9, 0x45), 'seasons': (3, 0xa6, 0x45)}


_, game, first = case.split()
first = int(first)
# Départ : anglais, barre en haut (0) ou espagnol, barre en bas (1) ; arrivée : l'inverse
r = runner(game, 1 + 4 * first, first)
want = runner(game, 5 - 4 * first, 1 - first)
m = r.pb.memory
menu, state = r.addr('wOpenedMenuType'), r.addr('wMenuActiveState')
before = scene(r)


def wait(ok, what):
    for _ in range(40):
        if ok():
            r.pb.tick(20, False)
            return
        r.pb.tick(6, False)
    check(False, what)


def to_page():
    key(r.pb, 'start', 60)
    wait(lambda: m[menu] == 1 and m[state] == 1, 'inventaire')
    for _ in range(3):
        key(r.pb, 'select', 50)
    wait(lambda: m[menu] == 0x0a and m[0xcbb3] == 1, 'écran Progression')
    r.pb.tick(40, False)
    key(r.pb, 'select', 50)
    wait(lambda: m[menu] == 0x0b and m[state] == 2, 'page des options')


to_page()
shot(r.pb)
key(r.pb, 'left' if first == 0 else 'right')            # la langue : tour complet dans l'autre sens
check(settings(r.pb)[0] == 4 - 4 * first, 'langue %s' % (settings(r.pb),))
shot(r.pb)
key(r.pb, 'down')
key(r.pb, 'left' if first else 'right')
check(settings(r.pb) == (4 - 4 * first, 1 - first), 'barre %s' % (settings(r.pb),))
shot(r.pb)
key(r.pb, 'select', 40)
wait(lambda: m[menu] == 1 and m[state] == 1, 'retour à l\'inventaire')
key(want.pb, 'start', 60)
want.pb.tick(200, False)
r.pb.tick(200, False)
a, b = shot(r.pb), shot(want.pb)
check((a != b).any(2).sum() < 700, 'inventaire différent (%d points)' % (a != b).any(2).sum())    # (le nom défile)
key(r.pb, 'start', 60)
key(want.pb, 'start', 60)
wait(lambda: m[menu] == 0, 'retour au jeu')
a, b = scene(r), scene(want)
n = same(r, b)
check(n == 0, 'écran de jeu différent (%d points)' % n)
# Quitter depuis la page, avec B
to_page()
key(r.pb, 'b', 60)
wait(lambda: m[menu] == 0, 'retour au jeu depuis la page')
c = scene(r)
n = same(r, b)
check(n == 0, 'écran de jeu différent après B (%d points)' % n)
# L'autre jeu
r.swap()
r.pb.tick(120, False)
check(settings(r.pb) == (4 - 4 * first, 1 - first), 'autre jeu : %s' % (settings(r.pb),))
shot(r.pb)
ram = stop(r.pb)
check(ram[0x5ff0:0x5ff4] == b'ZOC1' and (ram[0x5ff4], ram[0x5ff5]) == (4 - 4 * first, 1 - first), 'cartouche')
pb = start(ram)
pb.tick(480, False)
check(settings(pb) == (4 - 4 * first, 1 - first), 'après extinction : %s' % (settings(pb),))
end('%s -> %s' % ('barre en bas, espagnol' if first else 'barre en haut, anglais', 'l\'inverse'))
