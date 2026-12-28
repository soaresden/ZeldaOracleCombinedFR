"""Jeux séparés, barre d'état en bas : l'inventaire ne doit pas se brouiller (BGB, un émulateur fidèle
au temps de copie vers l'écran ; PyBoy ne montre pas ce défaut).

La même partie, les mêmes touches, barre en haut puis en bas : équiper trois objets dans l'inventaire
doit donner la même image, au décalage de 16 lignes près.

Usage : BGB=chemin/bgb64.exe python fr/test_hud_bgb.py ages|seasons ROM.gbc DOSSIER
BGB n'est pas dans le dépôt : https://bgb.bircd.org
"""
import io
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BGB = os.environ.get('BGB')
HUD = 0x3ff0        # OPT_HUD_BOTTOM des jeux séparés (oracles-hud/code/hudOptions.s)
BIT = {'right': 0x10, 'left': 0x20, 'up': 0x40, 'down': 0x80, 'a': 1, 'b': 2, 'select': 4, 'start': 8}
BOOT = [900, ('start', 150), ('start', 60), ('a', 60), ('a', 60), ('a', 300)]
ITEMS = [5, 1, 3, 6, 0x15, 0x17]    # épée, bouclier, bombes, bracelet, pelle, plume
INTRO_DONE = 0x0a                   # GLOBALFLAG_INTRO_DONE
LIMIT = 250                         # flèches et curseur qui clignotent ; un écran brouillé : des milliers


def symbols(game):
    out = {}
    for line in open(os.path.join(ROOT, 'oracles-hud', game + '.sym'), encoding='latin1'):
        m = re.match(r'([0-9a-f]+):([0-9a-f]{4}) (\S+)', line)
        if m:
            out.setdefault(m[3], int(m[2], 16))
    return out


def save(game, rom, out):
    """Une partie neuve, passé l'intro, six objets, enregistrée par le menu du jeu."""
    from pyboy import PyBoy
    s = symbols(game)
    pb = PyBoy(rom, window='null', cgb=True, sound_emulated=True, sound_volume=0, ram_file=io.BytesIO(b'\xff' * 0x8000))
    pb.set_emulation_speed(0)
    m = pb.memory

    def press(b, n):
        pb.button(b, 4)
        pb.tick(n, True)
    pb.tick(900, False)
    for b, n in [('start', 150), ('start', 60), ('a', 60), ('a', 60), ('a', 10), ('start', 40), ('a', 60), ('a', 200)]:
        press(b, n)
    for i in range(260):
        press('a' if i % 3 else 'start', 30)
        if m[s['wOpenedMenuType']]:
            press('b', 60)
    for i, item in enumerate(ITEMS):
        m[s['wInventoryB'] + i] = item
        m[s['wObtainedTreasureFlags'] + item // 8] |= 1 << item % 8
    for name in ('wSwordLevel', 'wShieldLevel'):
        m[s[name]] = 1
    m[s['wNumBombs']] = 0x10
    m[s['wGlobalFlags'] + INTRO_DONE // 8] |= 1 << INTRO_DONE % 8
    group, room = m[s['wActiveGroup']], m[s['wActiveRoom']]
    for i, v in ((0, group), (1, room), (3, 2), (4, 0x48), (5, 0x48)):     # wDeathRespawnBuffer : reprendre ici
        m[s['wDeathRespawnBuffer'] + i] = v
    call(pb, s, 'saveFile')
    pb.screen.image.convert('RGB').save(os.path.join(out, game + '_sauve.png'))
    path = os.path.join(out, game + '.sav')
    open(path, 'wb').write(bytes(m[0, 0xa000 + i] for i in range(0x2000)))
    pb.stop(save=False)
    return path


def call(pb, s, name):
    """Appelle une fonction de la banque 0 entre deux images, comme le jeu (retour factice en $3fe8)."""
    st = {}

    def inject(_):
        if st:
            return
        r = pb.register_file
        st['regs'] = (r.SP, r.PC, r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
        r.SP -= 2
        pb.memory[r.SP], pb.memory[r.SP + 1] = 0xe8, 0x3f
        r.PC = s[name]

    def back(_):
        r = pb.register_file
        r.SP, r.PC, r.A, r.F, r.B, r.C, r.D, r.E, r.HL = st['regs']
        st['done'] = True
    pb.hook_register(0, s['_mainLoop_nextThread'], inject, None)
    pb.hook_register(0, 0x3fe8, back, None)
    pb.tick(60, True)
    assert st.get('done'), name + " n'est pas revenue"


def play(rom, sav, out, steps):
    def win(p):
        return os.path.abspath(p).replace('/', '\\')
    keys = bytearray()
    for st in steps:
        keys += bytes(st) if isinstance(st, int) else bytes([BIT[st[0]]]) * 4 + bytes(st[1])
    open(out + '.dem', 'wb').write(keys)
    subprocess.run([BGB, '-headless', '-runfast', '-nowriteini', '-rom', win(rom), '-loadbatt', win(sav), '-nobattsave',
                    '-set', 'SystemMode=1', '-demoplay', win(out + '.dem'), '-screenonexit', win(out + '.bmp')],
                   timeout=100, cwd=os.path.dirname(BGB))
    return out + '.bmp'


def main():
    from PIL import Image, ImageChops
    game, rom, out = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
    os.makedirs(out, exist_ok=True)
    if not BGB or not os.path.exists(BGB):
        print('BGB absent (variable BGB) : test sauté')
        return
    data = bytearray(open(rom, 'rb').read())
    assert data[0x3fe0:0x3fe8] == b'ZOCHUDOP'
    roms = []
    for on in (0, 1):
        data[HUD] = on
        roms.append(os.path.join(out, '%s_%s.gbc' % (game, 'bas' if on else 'haut')))
        open(roms[-1], 'wb').write(data)
    sav = save(game, rom, out)
    bag = [('start', 60), ('a', 30), ('right', 12), ('a', 31), ('right', 12), ('b', 33), ('start', 80)]
    steps = [('la partie', [])] + [('inventaire %d' % n, bag[:n]) for n in range(1, len(bag) + 1)]
    with ThreadPoolExecutor(6) as ex:
        files = list(ex.map(lambda j: play(roms[j[1]], sav, os.path.join(out, '%s%d_%02d' % (game, j[1], j[0])), BOOT + steps[j[0]][1]),
                            [(k, r) for k in range(len(steps)) for r in (0, 1)]))

    def count(a, b):
        return sum(1 for p in ImageChops.difference(a, b).convert('L').tobytes() if p)
    bad, sheet = 0, Image.new('RGB', (163 * len(steps), 291), 'white')
    for k, (name, _) in enumerate(steps):
        top, low = (Image.open(files[2 * k + r]).convert('RGB').resize((160, 144), 0) for r in (0, 1))
        sheet.paste(top, (163 * k, 0))
        sheet.paste(low, (163 * k, 147))
        shifted = count(top.crop((0, 16, 160, 144)), low.crop((0, 0, 160, 128))) + count(
            top.crop((0, 0, 160, 16)), low.crop((0, 128, 160, 144)))
        n = min(count(top, low), shifted)
        bad += n >= LIMIT
        print('%s %s : %d points différents' % ('ok  ' if n < LIMIT else 'RATÉ', name, n))
    sheet.save(os.path.join(out, game + '.png'))
    print('%s : %s' % (game, 'tout est bon' if not bad else '%d écrans brouillés' % bad))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
