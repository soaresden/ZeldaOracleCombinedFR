"""Test de l'évaluation des anneaux à distance (OPT_REMOTE_APPRAISAL).

Dans chaque jeu :
1. option éteinte, ou avant la première visite chez Vasu : aucune question, A sur les anneaux de
   l'inventaire n'ouvre rien, et la question n'arrive pas plus tard ;
2. les 64 anneaux, un par un : question, 20 Rubis, bon nom, bonne description, anneau dans la
   liste ; puis une deuxième fois : racheté 30 Rubis ; avec et sans « moins de répétition » ;
3. répondre non, pas assez de Rubis, plusieurs anneaux d'un coup, liste pleine (64) ;
4. pas de question pendant une course avec Maple, un saut, une cinématique ou un autre texte ;
5. depuis l'inventaire : A sur les anneaux ouvre l'évaluation de Vasu, puis retour au jeu, le
   même écran qu'avant ;
6. le 100e anneau évalué à distance : un seul message, puis Vasu donne l'anneau.

Usage : python fr/test_anneaux.py [rom] [ages|seasons]
Code de retour 1 s'il y a des anomalies.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

GAMES = [a for a in sys.argv[1:] if a in ('ages', 'seasons')]
sys.argv = [a for a in sys.argv if a not in ('ages', 'seasons')]
import test_gasha as G

APPRAISAL, LESS_GRIND, HUD_BOTTOM = 0x3fd9, 0x3fff, 0x3ff6
ASK = {'ages': 0x355, 'seasons': 0x34e}                             # puis POOR et GIFT
NAME, KEEP, KNOWN = 0x301c, 0x3017, 0x3007
VASU = {'ages': (2, 0xee, 0x55), 'seasons': (3, 0x91, 0x55)}


def bcd(n):
    return n // 10 << 4 | n % 10


class Test(G.Test):
    def __init__(self, game):
        super().__init__(game)
        self.ask = ASK[game]
        self.poor, self.gift = self.ask + 1, self.ask + 2
        self.flag(8, True)          # Vasu a donné la Boîte à Anneaux
        self.names = []

    def flag(self, n, on=None):
        a = self.a('wGlobalFlags') + n // 8
        if on is not None:
            self.m[a] = self.m[a] & ~(1 << n % 8) | (on << n % 8)
        return self.m[a] >> n % 8 & 1

    def rupees(self, v=None):
        if v is not None:
            self.s('wNumRupees', bcd(v % 100))
            self.s('wNumRupees', bcd(v // 100), 1)
        return int('%02x%02x' % (self.g('wNumRupees', 1), self.g('wNumRupees')))

    def rings(self):
        return [v for v in (self.g('wUnappraisedRings', i) for i in range(64)) if v != 0xff]

    def owned(self, n, on=None):
        i = n // 8
        if on is not None:
            self.s('wRingsObtained', self.g('wRingsObtained', i) & ~(1 << n % 8) | (on << n % 8), i)
        return self.g('wRingsObtained', i) >> n % 8 & 1

    def clear(self):
        for i in range(64):
            self.s('wUnappraisedRings', 0xff, i)
        for i in range(8):
            self.s('wRingsObtained', 0, i)
        self.r.callbank('realignUnappraisedRings')
        for n in ('wNumRingsAppraised', 'wFrRingNew', 'wFrRingState', 'wFrRingGiftTold'):
            self.s(n, 0)
        self.flag(9, False)
        self.rupees(500)
        self.shown.clear()

    def give(self, n):
        self.r.call('giveTreasure', a=0x2d, c=n)

    def wait_text(self, n=70):
        for _ in range(n):
            if self.g('wTextIsActive'):
                return self.shown[-1]
            self.tick(1)
        return 0

    def finish(self, no=False):
        """Ferme tous les textes ; répond oui (ou non) à la question. Rend la liste des textes."""
        for _ in range(400):
            if not self.wait_text(40):
                break
            if no and self.shown[-1] == self.ask:      # sans effet tant que les réponses ne sont pas là
                self.tick(50)
                self.press('right', 6)
            self.press('a', 5)
            if self.shown[-1] == NAME:
                self.names.append(self.g('wTextSubstitutions', 2))
        else:
            self.check(False, 'textes sans fin')
        out, self.shown[:] = list(self.shown), []
        return out

    # ---- essais
    def test_off(self):
        for option, vasu in ((0, 1), (1, 0)):
            self.clear()
            self.m[0, APPRAISAL] = option
            self.flag(8, bool(vasu))
            self.give(5)
            self.check(not self.wait_text(), 'question, option %d, Vasu %d' % (option, vasu))
            self.check(self.rings() == [0x45] and self.rupees() == 500, 'anneau perdu')
            self.inventory()
            self.check(self.g('wOpenedMenuType') == 1, 'A dans l\'inventaire, option %d, Vasu %d' % (option, vasu))
            self.close_menu()
            self.flag(8, True)
            self.check(not self.wait_text(), 'question en retard, option %d, Vasu %d' % (option, vasu))
            self.m[0, APPRAISAL] = 1
            self.shown.clear()

    def inventory(self):
        self.inventory_page2()
        self.s('wInventorySubmenu1CursorPos', 0xe)
        self.press('a', 60)

    def test_all(self):
        for less in (0, 1):
            self.m[0, LESS_GRIND] = less
            self.clear()
            for n in list(range(64)):
                self.s('wNumRingsAppraised', 3)
                for known in (0, 1):
                    self.rupees(500)
                    self.names.clear()
                    self.give(n)
                    seen = self.finish()
                    want = [self.ask] + ([] if known and less else [NAME, 0x3080 + n]) + [KNOWN if known else KEEP]
                    self.check(seen == want, 'anneau %02x (déjà %d) : textes %s' % (n, known, ' '.join('%04x' % t for t in seen)))
                    self.check(set(self.names) <= {0x40 + n}, 'anneau %02x : nom %s' % (n, self.names))
                    self.check(self.rupees() == (510 if known else 480), 'anneau %02x : %d Rubis' % (n, self.rupees()))
                    self.check(self.owned(n) and not self.rings() and not self.g('wNumUnappraisedRingsBcd'), 'anneau %02x : liste' % n)
                self.check(self.g('wNumRingsAppraised') == 5, 'nombre d\'anneaux évalués')
        self.m[0, LESS_GRIND] = 0

    def test_choice(self):
        self.clear()
        self.give(7)
        self.check(self.finish(no=True) == [self.ask] and self.rupees() == 500 and self.rings() == [0x47], 'réponse non')
        self.check(not self.wait_text(), 'question répétée après non')
        self.rupees(19)
        self.give(8)
        self.check(self.finish() == [self.poor] and self.rupees() == 19 and self.rings() == [0x47, 0x48], 'pas assez de Rubis')
        self.rupees(20)
        self.give(9)
        self.check(self.finish()[0] == self.ask and self.rupees() == 0 and self.rings() == [0x47, 0x48] and self.owned(9), '20 Rubis tout juste')
        # deux d'un coup : les deux derniers, et pas les anciens
        self.rupees(500)
        self.give(10)
        self.give(11)
        seen = self.finish()
        self.check(seen.count(self.ask) == 2 and self.rings() == [0x47, 0x48] and self.owned(10) and self.owned(11), 'deux anneaux d\'un coup : %s' % seen)
        # liste pleine : le 65e remplace un double
        self.clear()
        for i in range(64):
            self.s('wUnappraisedRings', 0x40 | (i % 40), i)
        self.r.callbank('realignUnappraisedRings')
        self.give(50)
        self.finish()
        self.check(self.owned(50) and len(self.rings()) == 63 and self.g('wNumUnappraisedRingsBcd') == 0x63, 'liste pleine : %d' % len(self.rings()))

    def test_when(self):
        """Une variable à la fois, forcée juste avant le code des anneaux."""
        # (interBankCall : le code des anneaux est dans une banque > 255 dans Seasons, sans hook possible)
        a, busy = self.a('interBankCall'), []

        def force(_):
            for name in busy:
                self.s(name, 1)
        self.r.pb.hook_register(0, a, force, None)
        self.clear()
        busy[:] = ['wDisabledObjects']      # comme pendant le texte qui annonce l'anneau
        self.tick(5)
        self.give(3)
        for name in ('wIsMaplePresent', 'wLinkInAir', 'wDisabledObjects', 'wMenuDisabled', 'wDisableLinkCollisionsAndMenu', 'wLinkPlayingInstrument'):
            busy[:] = [name]
            self.tick(50)
            self.check(not self.g('wTextIsActive') and self.g('wFrRingNew') == 1, 'question malgré %s' % name)
            busy[:] = []
            self.s(name, 0)
        self.r.pb.hook_deregister(0, a)
        self.check(self.wait_text() == self.ask, 'question oubliée après une pause')
        self.finish()

    def test_menu(self):
        for place in G.PLACES[self.game]:
            self.warp(*place)
            self.clear()
            for n in (4, 5, 4):
                self.give(n)
                self.finish(no=True)
            self.r.pb.tick(1, True)
            before = {self.shot() for _ in range(24) if not self.tick(7)}
            self.inventory()
            self.tick(60)
            self.check(self.g('wOpenedMenuType') == 4 and self.g('wRingMenu_mode') == 0, 'évaluation non ouverte en %x:%02x' % place[:2])
            self.shown.clear()
            for _ in range(300):
                if self.g('wOpenedMenuType') != 4:
                    break
                # le curseur reste sur la case vidée : aller sur le premier anneau
                slot = self.g('wRingMenu.ringListCursorIndex')
                if self.g('wSubmenuState') == 0 and self.g('wUnappraisedRings', slot) == 0xff:
                    self.press('right', 12)
                self.press('a', 12)
            self.tick(90)
            self.check(not self.g('wOpenedMenuType') and not self.rings(), 'évaluation non finie en %x:%02x' % place[:2])
            self.check(self.owned(4) and self.owned(5) and self.rupees() == 470, 'anneaux du menu, %d Rubis' % self.rupees())
            self.check(not self.g('wTextIsActive'), 'texte après le menu')
            self.check({self.shot() for _ in range(24) if not self.tick(7)} & before, 'écran différent en %x:%02x' % place[:2])
            # sans anneau à évaluer : rien ; fermer sans choisir : rien de payé
            self.inventory()
            self.check(self.g('wOpenedMenuType') == 1, 'évaluation ouverte sans anneau')
            self.close_menu()
            self.give(6)
            self.finish(no=True)
            self.inventory()
            self.tick(60)
            for _ in range(10):
                if self.g('wOpenedMenuType') != 4 or self.g('wMenuLoadState') != 1:
                    break
                self.press('b', 20)
            self.tick(90)
            self.check(not self.g('wOpenedMenuType') and self.rings() == [0x46] and self.rupees() == 470, 'menu fermé avec B')

    def shot(self):
        self.r.pb.tick(1, True)
        rows = slice(0, 120) if self.m[0, HUD_BOTTOM] else slice(24, None)     # sans la barre d'état et ses Rubis
        return self.r.pb.screen.ndarray[rows, :, :3].tobytes()

    def test_gift(self):
        for less, n, ring in ((0, 99, 20), (1, 49, 21)):
            self.m[0, LESS_GRIND] = less
            self.warp(*self.start)
            self.clear()
            self.s('wNumRingsAppraised', n - 1)
            self.give(ring)
            seen = self.finish()
            self.check(self.gift not in seen and not self.flag(9), 'cadeau trop tôt (%d)' % n)
            self.give(ring + 2)
            seen = self.finish()
            self.check(seen[-1] == self.gift and seen.count(self.gift) == 1 and self.flag(9), 'message du cadeau (%d) : %s' % (n, seen))
            self.give(ring + 4)
            self.check(self.gift not in self.finish(), 'message du cadeau répété')
            # chez Vasu
            self.warp(*VASU[self.game])
            self.check(not self.wait_text(), 'texte en entrant chez Vasu')
            for b, n in (('left', 8), ('up', 40)):
                self.r.pb.button(b, n)
                self.tick(n + 6)
            # il le donne déjà évalué (nom et description), comme dans le jeu d'origine
            for _ in range(300):
                if self.owned(0x38) and not self.g('wTextIsActive'):
                    break
                self.press('a', 8)
            print('  %s : chez Vasu : %s' % (self.game, ' '.join('%04x' % t for t in self.shown)))
            self.check(not self.flag(9) and self.owned(0x38) and not self.rings(), 'anneau de Vasu : %s, drapeau %d' % (self.rings(), self.flag(9)))
            for b in ('down', 'down'):
                self.press(b, 40)
            self.check(self.shown[:1] == [0x3038 if not less else self.shown[0]] and 0x30b8 in self.shown and self.gift not in self.finish(), 'Vasu : textes')
        self.m[0, LESS_GRIND] = 0

    TESTS = ('off', 'all', 'choice', 'when', 'menu', 'gift')

    def run(self):
        for name in self.TESTS:
            n = len(self.errors)
            getattr(self, 'test_' + name)()
            print('  %s : %-10s %s' % (self.game, name, 'OK' if n == len(self.errors) else '%d anomalie(s)' % (len(self.errors) - n)), flush=True)
        return len(self.errors)


def one(game):
    import subprocess
    p = subprocess.run([sys.executable, os.path.abspath(__file__)] + sys.argv[1:] + [game], capture_output=True, text=True, encoding='utf-8', errors='replace', env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    print('\n'.join(l for l in (p.stdout + p.stderr).split('\n') if l.strip() and 'Warning' not in l), flush=True)
    return p.returncode


if __name__ == '__main__':
    if GAMES:
        n = Test(GAMES[0]).run()
        sys.stdout.flush()
        os._exit(1 if n else 0)
    with ThreadPoolExecutor(2) as ex:
        bad = sum(ex.map(one, ('ages', 'seasons')))
    print('Anneaux évalués à distance : %s' % ('ANOMALIES' if bad else 'tout est bon'))
    sys.exit(1 if bad else 0)
