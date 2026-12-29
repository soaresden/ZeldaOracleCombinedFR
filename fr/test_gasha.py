"""Test des Graines Gasha à distance (OPT_REMOTE_GASHA) et des repères de la carte (OPT_MAP_COORDS).

Dans chaque jeu :
1. option éteinte : pas de message, la case Graine Gasha de l'inventaire n'ouvre rien, A sur la
   carte ne propose rien ; repères : des lettres et des numéros seulement si l'option est cochée ;
2. rien de découvert : liste vide, A ne fait rien ; une seule terre découverte : la seule choisie ;
3. planter les 16 graines depuis la liste, puis plus de graine : pas de question ;
4. les 16 noix mûrissent : 16 messages, un seul par noix ;
5. récolter les 16 depuis la liste, puis jusqu'à avoir vu tous les cadeaux possibles ;
6. la même chose depuis la carte normale, et rien sur une case pas encore découverte ;
7. dans l'écran où est Link : « c'est juste ici », puis planter et récolter comme avant ;
8. ouvrir et fermer la liste dehors, dans une maison et dans un donjon : l'écran redevient le même ;
   jamais plus de 40 sprites.

Usage : python fr/test_gasha.py [rom] [ages|seasons]
Code de retour 1 s'il y a des anomalies.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

GAMES = [a for a in sys.argv[1:] if a in ('ages', 'seasons')]
sys.argv = [a for a in sys.argv if a not in ('ages', 'seasons')]
import test_items as T

COORDS, REMOTE, SOFT_SOIL = 0x3fda, 0x3fdb, 0x3feb
ROOMS = {'ages': [0x05, 0x2c, 0x30, 0x7b, 0x90, 0xad, 0xcb, 0xd7, 0x01, 0x0a, 0x28, 0x34, 0x55, 0x95, 0xd0, 0xca],
         'seasons': [0x1f, 0x22, 0x38, 0x3b, 0x44, 0x3f, 0x75, 0x80, 0x89, 0x95, 0xa6, 0xac, 0xc0, 0xef, 0xf0, 0xc8]}
# dehors, maison, donjon : (groupe, salle, position)
PLACES = {'ages': [(0, 0x8a, 0x45), (2, 0xe9, 0x45), (4, 0x24, 0x97)], 'seasons': [(0, 0xe6, 0x65), (3, 0xa6, 0x45), (4, 0x39, 0x97)]}
VISIBLE = {'ages': {3, 12}, 'seasons': {0, 10, 13, 14, 15}}      # terres visibles sans creuser
BURIED = {'ages': 0x353, 'seasons': 0x34c}                          # TX_FR_GASHA_BURIED
REWARDS = {0x03, 0x04, 0x05, 0x06, 0x07, 0x08}    # TX_3503 à TX_3508


class Test:
    def __init__(self, game):
        self.r = T.Runner(game)
        self.game, self.m, self.errors = game, self.r.pb.memory, []
        self.m[self.a('wGlobalFlags') + 1] |= 4      # débuts de partie passés
        self.m[self.a('wGlobalFlags') + 2] |= 4
        self.start = PLACES[game][0]
        self.buried = BURIED[game]
        self.shown = []                              # textes demandés à showText
        self.r.pb.hook_register(0, self.a('showText'), lambda _: self.shown.append(self.r.pb.register_file.B << 8 | self.r.pb.register_file.C), None)
        self.warp(*self.start)
        for t in (0x34, 0x32):                       # Graines Gasha, carte
            self.m[self.a('wObtainedTreasureFlags') + t // 8] |= 1 << (t & 7)

    def a(self, name):
        return self.r.addr(name)

    def g(self, name, i=0):
        return self.m[self.a(name) + i]

    def s(self, name, v, i=0):
        self.m[self.a(name) + i] = v

    def check(self, ok, what):
        if not ok:
            self.errors.append(what)
            print('  %s : ANOMALIE %s' % (self.game, what), flush=True)

    def tick(self, n):
        self.r.pb.tick(n, False)

    def press(self, b, n=20):
        self.r.pb.button(b, 4)
        self.tick(n)

    def warp(self, group, room, pos):
        for k, v in (('wWarpDestGroup', 0x80 | group), ('wWarpDestRoom', room), ('wWarpDestPos', pos), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
            self.s(k, v)
        self.tick(220)
        self.s('wMenuDisabled', 0)
        self.s('wDisabledObjects', 0)
        here = self.g('wActiveGroup'), self.g('wActiveRoom')
        assert here == (group, room), 'salle %x:%02x au lieu de %x:%02x' % (here + (group, room))

    # ---- état des terres meubles
    def flags(self, i):
        return self.a('wPresentRoomFlags' if self.game == 'seasons' or i < 8 else 'wPastRoomFlags') + ROOMS[self.game][i]

    def visit(self, spots, found=0x90):
        """Écrans visités ; found = 0x10 : terres encore cachées (sauf celles visibles d'emblée)."""
        for i in range(16):
            self.m[self.flags(i)] = self.m[self.flags(i)] & 0x6f | (found if i in spots else 0)

    def planted(self):
        return self.g('wGashaSpotsPlantedBitset') | self.g('wGashaSpotsPlantedBitset', 1) << 8

    def plant(self, spots, count):
        v = sum(1 << i for i in spots)
        self.s('wGashaSpotsPlantedBitset', v & 0xff)
        self.s('wGashaSpotsPlantedBitset', v >> 8, 1)
        for i in range(16):
            self.s('wGashaSpotKillCounters', count, i)

    # ---- textes et menus
    def text(self):
        """Dernier texte demandé, s'il est encore affiché (0 : aucun)."""
        return self.shown[-1] if self.g('wTextIsActive') and self.shown else 0

    def close_text(self):
        for _ in range(60):
            if not self.g('wTextIsActive'):
                return self.tick(4)
            self.press('a', 8)
        self.check(False, 'texte qui ne se ferme pas')

    def answer_yes(self):
        """Répond oui à la question, puis rend le texte qui suit (0 : aucun)."""
        for _ in range(60):
            if self.g('wMenuActiveState') != 3 and (self.g('wMenuActiveState') != 4 or self.g('wSubmenuState') != 2):
                break
            self.press('a', 8)
        self.tick(6)
        return self.text()

    def inventory_page2(self):
        """Deuxième page de l'inventaire (une touche pendant un fondu ne compte pas)."""
        for b in ('start', 'select'):
            self.press(b, 60)
            for _ in range(20):
                if self.g('wPaletteThread_mode') == 0 and self.g('wMenuActiveState') == 1:
                    break
                self.tick(5)

    def open_list(self):
        self.inventory_page2()
        self.s('wInventorySubmenu1CursorPos', 4)
        self.press('a', 60)
        for _ in range(12):
            if self.g('wPaletteThread_mode') == 0:
                break
            self.tick(5)
        return self.g('wOpenedMenuType') == 2 and self.g('wMenuActiveState') == 4

    def close_menu(self):
        self.press('start' if self.g('wOpenedMenuType') == 1 else 'b', 60)
        for _ in range(12):
            if not self.g('wOpenedMenuType') and not self.g('wPaletteThread_mode'):
                return self.tick(4)
            self.tick(5)
        self.check(False, 'menu qui ne se ferme pas')

    def spot(self):
        return self.g('wMapMenu.warpIndex')

    def go(self, i):
        for _ in range(17):
            if self.spot() == i:
                break
            self.press('down', 14)
            for _ in range(40):
                if not self.g('wPaletteThread_mode') and self.g('wSubmenuState') and self.g('wMenuActiveState') == 4:
                    break
                self.tick(4)
        ok = self.spot() == i and self.g('wMapMenu.cursorIndex') == ROOMS[self.game][i]
        self.check(ok, 'curseur : terre %d au lieu de %d' % (self.spot(), i))
        if self.game == 'ages':
            self.check(self.g('wMapMenu.mode') == i // 8, 'époque de la carte pour la terre %d' % i)
        sprites = sum(1 for k in range(40) if 0 < self.m[0xfe00 + k * 4] < 160)
        self.check(sprites < 40, '%d sprites' % sprites)

    def font(self):
        """Les lettres sont-elles au-dessus de la carte ?"""
        first = {self.m[0, 0x9800 + y * 32 + x] for y in range(3) for x in range(6)}
        return {0xc0, 0xc1, 0xc2} <= first

    # ---- essais
    def test_off(self):
        self.visit(range(16))
        self.m[0, REMOTE] = 0
        self.plant([0, 1], 50)
        self.tick(60)
        self.check(not self.g('wTextIsActive') and self.g('wGashaSpotKillCounters') == 50, 'option éteinte : message')
        self.inventory_page2()
        self.s('wInventorySubmenu1CursorPos', 4)
        self.press('a', 60)
        self.check(self.g('wOpenedMenuType') == 1, "option éteinte : l'inventaire ouvre autre chose")
        self.close_menu()
        for on in (0, 1):
            self.m[0, COORDS] = on
            self.press('select', 90)
            self.check(self.font() == bool(on), 'repères de la carte, option %d' % on)
            self.map_cursor(0)
            self.press('a', 20)
            self.check(self.g('wMenuActiveState') == 1 and self.text() >> 8 != 0x35, 'option éteinte : question sur la carte')
            self.close_text()
            self.check(self.planted() == 3, 'option éteinte : récolte')
            self.close_menu()
        self.m[0, REMOTE] = 1
        self.plant([], 0)

    def map_cursor(self, i):
        self.s('wMapMenu.cursorIndex', ROOMS[self.game][i])
        self.tick(4)

    def test_discovered(self):
        self.visit([])
        self.check(self.open_list(), 'liste non ouverte')
        self.check(self.spot() == 0xff, 'terre choisie alors que rien n\'est découvert')
        for b in ('a', 'down', 'up', 'left', 'right'):
            self.press(b, 14)
        self.check(self.spot() == 0xff and not self.text() and self.g('wSubmenuState') == 1, 'liste vide : une touche agit')
        self.close_menu()
        for only in (6, 13):
            self.visit([only])
            self.check(self.open_list() and self.spot() == only, 'seule terre découverte : %d, choisie : %d' % (only, self.spot()))
            for b in ('down', 'up', 'left', 'right'):
                self.press(b, 40)
                self.check(self.spot() == only, 'le curseur va sur une terre pas découverte (%d)' % self.spot())
            self.close_menu()
        # carte normale : rien sur une case pas découverte
        self.visit([])
        self.press('select', 90)
        self.map_cursor(0)
        self.press('a', 20)
        self.check(not self.text() and self.g('wMenuActiveState') == 1, 'la carte parle d\'une terre pas découverte')
        self.close_menu()

        # écrans visités, terres encore cachées : seules les visibles sont proposées
        self.visit(range(16), 0x10)
        self.check(self.open_list(), 'liste non ouverte')
        seen = {self.spot()}
        for _ in range(16):
            self.press('down', 14)
            self.tick(60 if self.game == 'ages' else 0)
            seen.add(self.spot())
        self.check(seen == VISIBLE[self.game], 'terres proposées sans être déterrées : %s' % sorted(seen))
        self.close_menu()
        hidden = min(set(range(8)) - VISIBLE[self.game])
        for soil in (0, 1):              # la case « Terre meuble sur la carte » dit où creuser
            self.m[0, SOFT_SOIL] = soil
            self.press('select', 90)
            self.map_cursor(hidden)
            self.shown.clear()
            self.press('a', 20)
            self.check(self.g('wMenuActiveState') == 1 and (self.shown == [self.buried]) == bool(soil), 'terre cachée, option %d : %s' % (soil, self.shown))
            self.close_text()
            self.close_menu()
        self.m[0, SOFT_SOIL] = 0
        self.plant([hidden], 7)          # plantée : toujours dans la liste
        self.check(self.open_list(), 'liste non ouverte')
        self.go(hidden)
        self.close_menu()
        self.plant([], 0)
        self.visit(range(16))

    def test_all(self):
        self.s('wNumGashaSeeds', 0x16)
        self.plant([], 0x77)
        self.check(self.open_list(), 'liste non ouverte')
        for i in range(16):
            self.go(i)
            self.press('a', 20)
            self.check(self.g('wSubmenuState') == 2, 'pas de question pour planter (%d)' % i)
            self.check(self.answer_yes() == 0 and self.planted() >> i & 1 and self.g('wGashaSpotKillCounters', i) == 0, 'graine %d non plantée' % i)
        self.check(self.g('wNumGashaSeeds') == 0 and self.planted() == 0xffff, 'graines restantes %x' % self.g('wNumGashaSeeds'))
        self.press('a', 20)
        self.check(self.g('wSubmenuState') == 1 and self.text() >> 8 == 0x35 or self.text() != 0, 'pas de texte pour la graine qui pousse')
        n = self.g('wTextNumberSubstitution')
        self.check(n == 0x40, 'reste %x ennemis au lieu de 40' % n)
        self.close_text()
        self.close_menu()
        # plus de graine : la liste s'ouvre toujours, sans question
        self.s('wGashaSpotsPlantedBitset', 0xfe)
        self.check(self.open_list(), 'liste non ouverte sans graine')
        self.go(0)
        self.press('a', 20)
        self.check(self.g('wSubmenuState') == 1 and self.text() == 0x3509, 'question alors qu\'il n\'y a plus de graine')
        self.close_text()
        self.close_menu()

        # 16 noix mûrissent
        self.plant(range(16), 39)
        self.tick(40)
        self.check(not self.g('wTextIsActive'), 'message avant 40 ennemis')
        self.plant(range(16), 40)
        self.shown.clear()
        for _ in range(400):
            self.press('a', 8)
            if not self.g('wTextIsActive') and all(self.g('wGashaSpotKillCounters', i) & 0x80 for i in range(16)):
                break
        self.tick(60)
        seen = len(self.shown)
        self.check(seen == 16 and not self.g('wTextIsActive'), '%d messages pour 16 noix' % seen)

        # récolte depuis la liste
        self.s('wGashaSpotFlags', 0)
        got, tries = {}, 0
        while tries < 6 and (tries == 0 or set(got) < REWARDS):
            self.plant(range(16), 0xc0)
            self.s('wGashaMaturity', (0, 0x30, 0x60, 0x90, 0xc0, 0xff)[tries])
            self.s('wGashaMaturity', tries % 2, 1)
            self.check(self.open_list(), 'liste non ouverte')
            for i in range(16):
                self.go(i)
                self.s('wLinkHealth', 4)
                for k in range(64):
                    self.s('wUnappraisedRings', 0xff, k)
                self.s('wNumRupees', 0)
                self.s('wNumRupees', 0, 1)
                self.s('wNumHeartPieces', 1)
                potion = self.a('wObtainedTreasureFlags') + 0x2f // 8
                self.m[potion] &= 0x7f
                self.press('a', 20)
                self.check(self.g('wSubmenuState') == 2, 'pas de question pour récolter (%d)' % i)
                t = self.answer_yes()
                got[t & 0xff] = got.get(t & 0xff, 0) + 1
                self.check(t >> 8 == 0x35 and not self.planted() >> i & 1, 'récolte %d : texte %04x' % (i, t))
                effect = {0x3503: self.g('wNumHeartPieces') == 2, 0x3504: self.g('wUnappraisedRings') != 0xff, 0x3505: self.m[potion] & 0x80,
                          0x3506: self.g('wNumRupees', 1) == 2, 0x3507: self.g('wLinkHealth') > 4 or self.g('wDisplayedHearts') > 4, 0x3508: True}
                self.check(effect.get(t), 'cadeau %04x sans effet' % t)
                self.close_text()
            self.check(self.planted() == 0, 'noix restantes')
            self.close_menu()
            tries += 1
        print('  %s : cadeaux %s' % (self.game, ' '.join('TX_35%02x×%d' % k for k in sorted(got.items()))), flush=True)
        self.check(set(got) <= REWARDS and 0x04 in got, 'cadeaux %s' % sorted(got))
        # le Quart de Cœur : meilleure terre, longue partie
        for _ in range(60):
            if 0x03 in got:
                break
            self.plant([7, 15], 0xc0)
            self.s('wGashaMaturity', 0xff)
            self.s('wGashaMaturity', 0xff, 1)
            self.s('wGashaSpotFlags', 1)
            self.check(self.open_list(), 'liste non ouverte')
            self.go(7)
            self.s('wNumHeartPieces', 3)
            before = self.g('wLinkMaxHealth')
            self.press('a', 20)
            t = self.answer_yes()
            got[t & 0xff] = 1
            self.close_text()
            if t == 0x3503:
                self.check(self.g('wNumHeartPieces') == 0 and self.g('wLinkMaxHealth') == before + 4, '4e Quart de Cœur : %d quarts, %d cœurs' % (self.g('wNumHeartPieces'), self.g('wLinkMaxHealth') // 4))
            self.close_menu()
        self.check(0x03 in got, 'jamais de Quart de Cœur')

    def test_map(self):
        self.s('wNumGashaSeeds', 0x05)
        self.plant([], 0)
        self.press('select', 90)
        mode = self.g('wMapMenu.mode')
        self.check(mode == 0, 'carte %d' % mode)
        self.map_cursor(3)
        self.press('a', 20)
        self.check(self.g('wMenuActiveState') == 3, 'carte : pas de question')
        self.answer_yes()
        self.check(self.planted() == 8 and self.g('wNumGashaSeeds') == 4 and self.g('wMenuActiveState') == 1, 'carte : graine non plantée')
        self.s('wGashaSpotKillCounters', 0xff, 3)
        self.press('a', 20)
        self.check(self.answer_yes() >> 8 == 0x35 and self.planted() == 0, 'carte : noix non récoltée')
        self.close_text()
        self.press('a', 20)      # non : rien ne change
        self.tick(170)
        self.press('right', 12)
        self.press('a', 20)
        self.check(self.g('wSelectedTextOption') == 1 and self.g('wMenuActiveState') == 1, 'carte : « non » pas compris')
        self.check(self.planted() == 0 and self.g('wNumGashaSeeds') == 4, 'carte : « non » plante quand même')
        self.close_text()
        self.close_menu()

    def test_here(self):
        def soil():
            return [0xd040 + k * 256 for k in range(16) if self.m[0xd040 + k * 256] and self.m[0xd041 + k * 256] == 0xb6]
        self.plant([], 0)
        spot = 2                                             # terre déterrée (sous un buisson)
        room = ROOMS[self.game][spot]
        self.warp(0, room, 0x45)
        spots = soil()
        self.check(len(spots) == 1, 'terre meuble absente de l\'écran')
        y, x = self.m[spots[0] + 0xb], self.m[spots[0] + 0xd]
        here = 0, room, (y & 0xf0) + 0x10 | x >> 4           # juste en dessous
        self.warp(*here)
        self.check(self.open_list(), 'liste non ouverte')
        self.go(spot)
        self.press('a', 20)
        self.check(self.g('wSubmenuState') == 1 and self.text(), 'question dans l\'écran où est Link')
        self.close_text()
        self.close_menu()
        seeds = self.g('wNumGashaSeeds')
        spots = soil()
        self.m[spots[0] + 0x31] = 1      # A devant la terre
        self.tick(20)
        self.check(self.text() == 0x3500, 'planter sur place : texte %04x' % self.text())
        self.close_text()
        self.tick(20)
        self.check(self.planted() == 1 << spot and self.g('wNumGashaSeeds') == seeds - 1, 'planter sur place')
        self.s('wGashaSpotKillCounters', 0xc0, spot)
        self.warp(*self.start)
        self.warp(*here)
        spots = soil()
        self.check(len(spots) == 1, 'noix absente de l\'écran')
        if spots:
            self.shown.clear()
            for _ in range(150):
                if self.m[spots[0] + 4] == 3:
                    self.m[spots[0] + 0x2a] = 0xff   # coup d'épée
                self.press('a', 8)
                texts = set(self.shown)
                if texts and self.planted() == 0 and not self.g('wDisabledObjects') and not self.g('wTextIsActive'):
                    break
            self.check(self.planted() == 0 and {t & 0xff for t in texts} & REWARDS and not self.g('wDisabledObjects'), 'récolte sur place : %s' % [hex(t) for t in texts])
        self.s('wMenuDisabled', 0)
        self.s('wDisabledObjects', 0)

    def test_places(self):
        def screen():
            self.r.pb.tick(1, True)
            raw = self.r.pb.screen.ndarray[:, :, :3].astype('uint32')
            return raw[:, :, 0] << 16 | raw[:, :, 1] << 8 | raw[:, :, 2]

        def settings():
            return tuple(self.g(n) for n in ('wTilesetFlags', 'wMinimapGroup', 'wActiveGroup', 'wActiveRoom'))
        self.plant([1, 2, 9], 0xc0)
        for place in PLACES[self.game]:
            self.warp(*place)
            self.press('select', 90)
            if self.g('wOpenedMenuType'):
                self.close_menu()
            before, seen = settings(), [screen()]
            for _ in range(24):          # tout ce qui peut s'afficher ici (eau, fleurs, personnages)
                self.tick(7)
                seen.append(screen())
            self.check(self.open_list(), 'liste non ouverte en %x:%02x' % place[:2])
            for b in ('down', 'left', 'up', 'right'):
                self.press(b, 60)
            self.close_menu()
            self.tick(30)
            after, new = screen(), None
            for old in seen:
                new = (after != old) if new is None else new & (after != old)
            self.check(settings() == before, 'réglages changés en %x:%02x' % place[:2])
            self.check(new.mean() < 0.01, 'écran différent en %x:%02x (%.1f %%)' % (place[:2] + (new.mean() * 100,)))

    def run(self):
        for name in ('off', 'discovered', 'all', 'map', 'here', 'places'):
            n = len(self.errors)
            try:
                getattr(self, 'test_' + name)()
            except AssertionError as e:
                self.check(False, '%s : %s' % (name, e))
            print('  %s : %-10s %s' % (self.game, name, 'OK' if n == len(self.errors) else '%d anomalie(s)' % (len(self.errors) - n)), flush=True)
        return len(self.errors)


def one(game):
    import subprocess
    p = subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:] + [game], capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    out = '\n'.join(l for l in (p.stdout + p.stderr).split('\n') if l.strip() and 'Warning' not in l)
    print(out, flush=True)
    return p.returncode


if __name__ == '__main__':
    if GAMES:
        n = Test(GAMES[0]).run()
        sys.stdout.flush()
        os._exit(1 if n else 0)
    with ThreadPoolExecutor(2) as ex:
        bad = sum(ex.map(one, ('ages', 'seasons')))
    print('Graines Gasha à distance : %s' % ('ANOMALIES' if bad else 'tout est bon'))
    sys.exit(1 if bad else 0)
