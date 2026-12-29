"""Aperçus animés de la page web (docs/previews/<option>_<on|off>[_<langue>].gif) : pour les options
qui se comprennent mieux en mouvement. Joue la ROM dans PyBoy, comme fr/make_previews.py.

Une image du jeu sur 4 (15 par seconde), 160 x 144, arrêts trop longs raccourcis.

Usage : python fr/make_gifs.py <rom> <langue|commun> [aperçu ...]
  langue : aperçus avec du texte (remote_gasha, remote_appraisal), un fichier par langue
  commun : aperçus sans texte
"""
import os
import sys

ROM, LANG, WANTED = sys.argv[1], sys.argv[2], sys.argv[3:]
sys.argv = [sys.argv[0], ROM]
import test_gasha as G
from PIL import Image

OUT = os.environ.get('GIF_OUT') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'docs', 'previews')
STEP = 4
LONGEST = 1400        # ms : une image arrêtée plus longtemps est raccourcie


class Film(G.Test):
    """Une partie d'Ages dont on garde les images."""

    def __init__(self, options):
        super().__init__('ages')
        for offset, value in options.items():
            self.m[0, offset] = value
        self.images, self.on = [], False
        for name, value in (('wTextSpeed', 4), ('wLinkHealth', 40), ('wLinkMaxHealth', 40), ('wNumRupees', 0x50), ('wStatusBarNeedsRefresh', 0xff)):
            self.s(name, value)
        self.tick(60)

    def tick(self, n):
        if not getattr(self, 'on', False):
            return super().tick(n)
        while n > 0:
            k = min(STEP, n)
            self.r.pb.tick(k, True)
            self.images.append((self.r.pb.screen.image.convert('RGB').copy(), k * 1000 / 59.73))
            n -= k

    def hold(self, button, n):
        self.r.pb.button_press(button)
        self.tick(n)
        self.r.pb.button_release(button)
        self.tick(4)

    def save(self, name):
        frames = []
        for im, ms in self.images:
            if frames and frames[-1][0].tobytes() == im.tobytes():
                frames[-1][1] += ms
            else:
                frames.append([im, ms])
        colors = sorted({c for im, _ in frames for _, c in im.getcolors(1 << 16)})
        assert len(colors) <= 255, '%s : %d couleurs' % (name, len(colors))
        pal = Image.new('P', (1, 1))
        pal.putpalette([v for c in colors for v in c] + [0] * (768 - 3 * len(colors)))
        index = {c: i for i, c in enumerate(colors)}
        pages, times = [], []
        for im, ms in frames:
            page = Image.new('P', im.size)
            page.putpalette(pal.getpalette())
            page.putdata([index[c] for c in im.getdata()])
            pages.append(page)
            times.append(max(20, round(min(ms, LONGEST) / 10) * 10))
        path = os.path.join(OUT, name + '.gif')
        pages[0].save(path, save_all=True, append_images=pages[1:], duration=times, loop=0, optimize=False, disposal=1)
        print('%s : %d images, %.1f s, %d Ko, %d couleurs' % (name, len(pages), sum(times) / 1000, os.path.getsize(path) // 1024, len(colors)), flush=True)
        self.r.pb.stop(save=False)

    def visit_all(self):
        for name in ('wPresentRoomFlags', 'wPastRoomFlags'):
            for i in range(256):
                self.s(name, self.g(name, i) | 0x10, i)


def remote_gasha():
    """Inventaire, A sur les graines, liste, planter, puis ouvrir une noix mûre."""
    f = Film({G.REMOTE: 1, G.COORDS: 1, G.SOFT_SOIL: 0})
    f.visit_all()
    f.visit([1, 3, 5, 6, 7])
    f.visit_all()
    f.s('wNumGashaSeeds', 3)
    f.plant([1, 5, 7], 0)
    for i, n in ((1, 12), (5, 31), (7, 40 | 0x80)):
        f.s('wGashaSpotKillCounters', n, i)
    f.press('start', 60)
    f.press('select', 60)
    f.s('wInventorySubmenu1CursorPos', 4)
    f.tick(30)
    f.on = True
    f.tick(45)
    f.press('a', 100)
    f.press('down', 45)
    f.answer('Planter ?')
    for _ in range(16):
        if f.spot() == 7:
            break
        f.press('down', 45)
    f.answer('Ouvrir la noix ?')
    assert f.g('wTextIsActive'), 'pas de cadeau'
    f.tick(110)
    f.save('remote_gasha_on_' + LANG)


def remote_appraisal():
    """Un coffre (salle 0:91), l'anneau, puis son évaluation sur place."""
    f = Film({0x3fd9: 1, 0x3fff: 0})
    f.s('wGlobalFlags', f.g('wGlobalFlags', 1) | 1, 1)
    f.warp(0, 0x91, 0x55)
    f.on = True
    f.tick(20)
    f.hold('up', 52)
    f.press('a', 110)                     # le coffre, puis le texte de l'anneau
    assert f.g('wTextIsActive'), 'coffre pas ouvert'
    for _ in range(40):
        f.press('a', 44)
        if f.quiet():
            break
    f.tick(20)
    f.save('remote_appraisal_on_' + LANG)


def quiet(self):
    """Fin des textes (la question arrive un peu après le premier)."""
    self.tick(28)
    return not self.g('wTextIsActive') and not self.g('wFrRingNew') and not self.g('wFrRingState')


Film.quiet = quiet


def answer(self, what):
    """A ouvre la question, on la lit, A répond oui."""
    self.press('a', 8)
    assert self.g('wTextIsActive'), 'pas de question : ' + what
    for _ in range(30):                   # le texte s'écrit, puis les deux réponses
        self.tick(4)
    self.press('a', 60)


Film.answer = answer


def blinking(name, options, prepare):
    """Une icône qui clignote sur la carte : un tour complet du clignotement."""
    for on in (1, 0):
        f = Film({**options, BLINK[name]: on})
        f.visit_all()
        prepare(f)
        f.press('select', 150)
        while f.g('wFrameCounter') & 0x3f:
            f.tick(1)
        if on:
            f.on = True
            f.tick(64)
            f.save(name + '_on')
        else:
            f.tick(8)
            still(f, name + '_off')


BLINK = {'soft_soil': G.SOFT_SOIL, 'map_hearts': 0x3ffa}


def still(f, name):
    f.r.pb.tick(1, True)
    f.r.pb.screen.image.convert('RGB').resize((320, 288), Image.NEAREST).save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, flush=True)
    f.r.pb.stop(save=False)


def soft_soil():
    blinking('soft_soil', {G.COORDS: 0, G.REMOTE: 0}, lambda f: f.visit(range(16)) or f.plant([0, 4], 5))


def map_hearts():
    blinking('map_hearts', {G.COORDS: 0, G.REMOTE: 0}, lambda f: None)


def map_coords():
    for on in (1, 0):
        f = Film({G.COORDS: on, G.REMOTE: 0})
        f.visit_all()
        f.press('select', 150)
        still(f, 'map_coords_' + ('on' if on else 'off'))


def remote_off():
    """Sans les options : la même liste n'existe pas (carte normale), et il faut aller chez Vasu."""
    f = Film({G.COORDS: 1, G.REMOTE: 0, G.SOFT_SOIL: 0})
    f.visit_all()
    f.press('select', 150)
    still(f, 'remote_gasha_off')
    f = Film({0x3fd9: 0})
    f.warp(2, 0xee, 0x55)
    f.press('left', 14)
    f.hold('up', 30)
    still(f, 'remote_appraisal_off')


def ring_attacks():
    """Anneau Octo : le caillou part avec l'option, et rien ne se passe sans."""
    for on in (1, 0):
        f = Film({0x3fdd: on})
        f.s('wActiveRing', 0x2a)
        f.warp(0, 0x48, 0x45)
        f.hold('right', 6)
        f.on = True
        f.tick(24)
        for _ in range(3):
            f.press('a', 56)
        f.save('ring_attacks_' + ('on' if on else 'off'))


def hold_swim():
    """La même course : A gardé appuyé."""
    for on in (1, 0):
        f = Film({0x3fed: on})
        f.r.call('giveTreasure', a=0x2e, c=0)         # Palmes
        f.r.call('giveTreasure', a=0x4a, c=1)         # Habit de Sirène
        f.warp(0, 0xb8, 0x41)
        f.tick(60)
        f.r.pb.button_press('right')
        f.tick(10)
        f.on = True
        f.r.pb.button_press('a')
        f.tick(110)
        f.on = False
        f.save('hold_swim_' + ('on' if on else 'off'))


if __name__ == '__main__':
    todo = {'commun': ['soft_soil', 'map_hearts', 'map_coords', 'remote_off', 'ring_attacks', 'hold_swim']}.get(LANG, ['remote_gasha', 'remote_appraisal'])
    for name in WANTED or todo:
        globals()[name]()
    sys.stdout.flush()
    os._exit(0)
