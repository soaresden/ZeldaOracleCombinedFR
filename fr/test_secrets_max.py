"""Secrets entre les jeux avec un équipement déjà au maximum (« doublons ») :
objets et améliorations déjà obtenus dans l'autre jeu. Chaque échange doit se
terminer (drapeau DONE) sans laisser Link ou le menu bloqués, et aucun niveau
ne doit dépasser ce que les tables du jeu prévoient.
(Bugs signalés sur romhacking.net en v1.6 : blocage pendant les échanges de
secrets en double, bip de vie faible au-delà de 16 cœurs.)

Chaque échange tourne dans son propre processus (limite de temps : un jeu planté
peut figer l'émulateur).

Usage : python fr/test_secrets_max.py [rom] [filtre]
Code de retour 1 s'il y a des anomalies.
"""
import faulthandler, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
only = sys.argv[2] if len(sys.argv) > 2 else ''
ONE = os.environ.get('ZOC_CASE')   # cas joué par ce processus (sinon : tous, en parallèle)
SHOTS = os.environ.get('SHOTS')   # dossier : une capture à la fin de chaque cas
sys.argv = ['x', rom]
sys.path.insert(0, os.path.join(ROOT, 'fr'))
import test_items as T

# Drapeaux globaux : (premier BEGAN, premier DONE) des secrets nés dans chaque jeu
AGES_SECRETS, SEASONS_SECRETS = (0x50, 0x5a), (0x64, 0x6e)
FINISHED = {'ages': 0x14, 'seasons': 0x28}
OTHER_FLAGS = {'ages': 0xa550 + 0xc6ca - 0xc5b0, 'seasons': 0xa000 + 0xc6d0 - 0xc5b0}
FARORE = {'ages': (5, 0xcf), 'seasons': (4, 0xe8)}
TIMEOUT = 90   # large : un PC chargé suffit à dépasser 25 s
problems = []


class Case:
    def __init__(self, game):
        self.game = game
        self.r = T.Runner(game)
        self.m = self.r.pb.memory
        self.A = self.r.addr
        self.rnd = random.Random(1)
        self.m[self.A('wIsLinkedGame')] = 1
        if game == 'ages':
            self.setflag(0x0a)
        subids = T.object_subids(self.r)
        for t in range(1, 0x20):
            if t in T.NOT_IN_GAME[game] or t == 0x0c or not subids.get(t):
                continue
            self.r.call('giveTreasure', a=t, c=subids[t][0][1])
            self.r.pb.tick(2, False)
        for t in (0x0c, 0x20, 0x21, 0x22, 0x23, 0x24, 0x2c):
            self.r.call('giveTreasure', a=t, c=1)
            self.r.pb.tick(2, False)
        self.start = {}

    def setflag(self, n, on=True):
        a = self.A('wGlobalFlags') + (n >> 3)
        self.m[a] = self.m[a] | 1 << (n & 7) if on else self.m[a] & ~(1 << (n & 7)) & 0xff

    def flag(self, n):
        return bool(self.m[self.A('wGlobalFlags') + (n >> 3)] & 1 << (n & 7))

    def setother(self, n, on=True):
        a = OTHER_FLAGS[self.game] + (n >> 3)
        v = self.m[0, a]
        self.m[0, a] = v | 1 << (n & 7) if on else v & ~(1 << (n & 7)) & 0xff

    def levels(self, satchel=3, hearts=16):
        for name, v in (('wSwordLevel', 3), ('wShieldLevel', 3), ('wSeedSatchelLevel', satchel),
                        ('wRingBoxLevel', 3), ('wMaxBombs', 0x50), ('wNumBombs', 0x50),
                        ('wLinkMaxHealth', hearts * 4), ('wLinkHealth', hearts * 4)):
            self.m[self.A(name)] = v
        for i in range(5):
            self.m[self.A('wNumEmberSeeds') + i] = 0x99

    def warp(self, group, room, pos=0x55):
        for n, v in (('wWarpDestGroup', 0x80 | group), ('wWarpDestRoom', room), ('wWarpDestPos', pos),
                     ('wWarpTransition', 1), ('wWarpTransition2', 3)):
            self.m[self.A(n)] = v
        self.r.pb.tick(250, False)

    def place(self, y, x, face='up'):
        self.m[0xd00b], self.m[0xd00d] = y, x
        self.r.pb.button_press(face)
        self.r.pb.tick(4, False)
        self.r.pb.button_release(face)
        self.r.pb.tick(4, False)

    def walk_up(self, y, x):
        self.m[0xd00b], self.m[0xd00d] = y, x
        self.r.pb.button_press('up')
        self.r.pb.tick(30, False)
        self.r.pb.button_release('up')
        self.r.pb.tick(4, False)

    def press(self, b, n=8):
        self.r.pb.button(b, 4)
        self.r.pb.tick(n, False)

    def locked(self):
        return bool(self.m[self.A('wDisabledObjects')] or self.m[self.A('wMenuDisabled')] or self.m[self.A('wTextIsActive')])

    def talk(self, frames, until=None):
        """Répond aux textes ; vrai dès que Link est libre 60 images de suite (et until())."""
        free = 0
        for _ in range(frames // 8):
            if self.m[self.A('wTextIsActive')]:
                if self.rnd.random() < .25:
                    self.press('down')
                self.press('a')
                free = 0
            else:
                self.r.pb.tick(8, False)
                free = 0 if self.locked() else free + 8
            if free >= 60 and (until is None or until()):
                return True
        return False

    def report(self, name, ok, more=''):
        m = self.m
        lv = 'sacoche %d épée %d bouclier %d anneaux %d cœurs %d bombes %02x' % tuple(
            m[self.A(n)] // d for n, d in (('wSeedSatchelLevel', 1), ('wSwordLevel', 1), ('wShieldLevel', 1),
                                           ('wRingBoxLevel', 1), ('wLinkMaxHealth', 4), ('wMaxBombs', 1)))
        if m[self.A('wSeedSatchelLevel')] > 3 or m[self.A('wSwordLevel')] > 3 or m[self.A('wShieldLevel')] > 3 \
                or m[self.A('wRingBoxLevel')] > 3:
            ok, more = False, more + ' NIVEAU HORS TABLE'
        line = '%-8s %-34s %s [%s] texte %02x objets %02x menu %02x%s' % (
            self.game, name, 'ok' if ok else 'ANOMALIE', lv, m[self.A('wTextIsActive')],
            m[self.A('wDisabledObjects')], m[self.A('wMenuDisabled')], more)
        print(line, flush=True)
        if not ok:
            problems.append(line)
        if SHOTS:
            self.r.pb.tick(1, True)
            self.r.pb.screen.image.convert('RGB').save(os.path.join(SHOTS, '%s_%s.png' % (self.game, name.replace(' ', '_'))))


NAMES = ('épée', 'cœur', 'bombchus', None, 'bouclier', 'bombes', None, 'sacoche', 'épée Biggoron', 'coffre à anneaux')


def farore(game, i):
    """Secret de retour dit à Farore (automatique), tout au maximum."""
    began, done = AGES_SECRETS if game == 'ages' else SEASONS_SECRETS
    c = Case(game)
    c.setother(done + i)
    c.setflag(began + i)
    c.levels()
    c.m[c.A('wInventoryB')] = c.m[c.A('wInventoryB') + 1] = 0   # mains vides : sinon A pose une bombe après le dialogue
    c.warp(*FARORE[game], pos=0x65)
    c.place(0x3c, 0x58)
    c.press('a')
    ok = c.talk(3000, lambda: c.flag(done + i) or c.flag(0x2c))
    if ok and not c.flag(done + i):
        # Coffre : apparaît en $75, à ouvrir par en dessous
        c.walk_up(0x9c, 0x58)
        c.press('a')
        ok = c.talk(2000, lambda: c.flag(done + i))
    elif c.m[c.A('wOpenedMenuType')] == 6:
        # Farore a rendu la main et le test lui a reparlé : écran de saisie, normal
        ok = c.flag(done + i)
    c.report('Farore %s' % NAMES[i], ok, '' if c.flag(done + i) else ' (échange pas terminé)')


def tingle(upgrades):
    """Tingle après N améliorations de la sacoche (il y en a 5 dans les deux jeux)."""
    name = 'Tingle, %d améliorations' % upgrades
    c = Case('ages')
    began, done = SEASONS_SECRETS
    c.setflag(FINISHED['ages'])
    c.setother(began + 7)
    c.setflag(0x1b)   # Tingle déjà rencontré, carte de l'île déjà reçue
    c.r.call('giveTreasure', a=0x54, c=0)
    c.r.pb.tick(4, False)
    c.levels()
    c.warp(0, 0x79, 0x44)
    for x in range(16):
        b = 0xd040 + x * 0x100
        if c.m[b] and c.m[b + 1] == 0xc8:
            break
    else:
        return c.report(name, False, ' Tingle absent')
    for y in range(16):   # ballon ($d0-$df, partie) : on l'enlève, comme quand il éclate
        if c.m[0xd0c0 + y * 0x100] and c.m[0xd0d6 + y * 0x100] == 0x40 and c.m[0xd0d7 + y * 0x100] == b >> 8:
            for k in range(0x40):
                c.m[0xd0c0 + y * 0x100 + k] = 0
    c.m[b + 4] = 2
    for _ in range(80):   # attendre qu'il ait fini de tomber
        c.r.pb.tick(10, False)
        if c.m[b + 4] == 4 and c.m[b + 0xf] == 0:
            break
    c.r.pb.tick(30, False)
    if c.m[b + 4] != 4:
        return c.report(name, False, ' Tingle pas au sol, état %d' % c.m[b + 4])
    c.levels(satchel=1)
    for _ in range(upgrades):
        c.r.call('giveTreasure', a=0x19, c=1)
        c.r.pb.tick(4, False)
    c.m[c.A('wInventoryB')] = c.m[c.A('wInventoryB') + 1] = 0   # mains vides : A sert à parler
    c.walk_up(c.m[b + 0xb] + 0x0c, c.m[b + 0xd])
    c.press('a')
    spoke = False
    for _ in range(30):
        spoke = spoke or bool(c.m[c.A('wTextIsActive')])
        c.r.pb.tick(2, False)
    ok = c.talk(2500)
    c.report(name, ok and spoke, '' if spoke else ' (pas de texte)')


def beep(game):
    """Bip de vie faible : jamais à pleine vie, toujours à un cœur."""
    c = Case(game)
    c.warp(*FARORE[game], pos=0x65)   # salle sans ennemis ni scène en cours
    heard = []
    c.r.pb.hook_register(0, c.A('playSound'), lambda _: heard.append(c.r.pb.register_file.A), None)
    bad = []
    for hearts in (3, 14, 16, 17, 20, 24, 29):
        for health in (hearts * 4, hearts * 4 - 8, 4):
            c.m[c.A('wLinkMaxHealth')], c.m[c.A('wLinkHealth')] = hearts * 4, health
            heard.clear()
            c.r.pb.tick(140, False)
            low = 4 * (health - 1) < hearts * 4 and not c.m[0, 0x3fee]   # OPT_NO_BEEP : jamais de bip
            if (0x60 in heard) != low:
                bad.append('%d/%d' % (health, hearts * 4))
    c.report('bip de vie faible', not bad, ' ' + ' '.join(bad) if bad else '')


def load(game):
    """Vieille sauvegarde avec une sacoche au-delà du niveau 3 : réparée au chargement."""
    c = Case(game)
    c.levels(satchel=5)
    c.r.call('saveFile')
    c.r.pb.tick(4, False)
    c.levels(satchel=1)
    c.r.call('loadFile')
    c.r.pb.tick(4, False)
    n = c.m[c.A('wSeedSatchelLevel')]
    c.report('vieille sauvegarde', n == 3, ' (niveau relu : %d)' % n)


TESTS = {'Farore %s (%s)' % (NAMES[i], g): (farore, g, i) for g in ('ages', 'seasons') for i in range(10) if NAMES[i]}
TESTS.update({'bip de vie (%s)' % g: (beep, g) for g in ('ages', 'seasons')})
TESTS.update({'Tingle, %d améliorations' % n: (tingle, n) for n in (1, 2, 3, 4)})
TESTS.update({'vieille sauvegarde (%s)' % g: (load, g) for g in ('ages', 'seasons')})
with open(rom, 'rb') as f:
    f.seek(0x3ff5)   # OPT_AUTO_SECRETS éteinte : ces personnages demandent de taper le code, rien à échanger ici
    if not f.read(1)[0]:
        TESTS = {k: v for k, v in TESTS.items() if not k.startswith(('Farore', 'Tingle, 1 '))}

if ONE:
    faulthandler.dump_traceback_later(TIMEOUT - 5, exit=True)
    func, *args = TESTS[ONE]
    func(*args)
    sys.stdout.flush()
    os._exit(1 if problems else 0)


def launch(name):
    env = dict(os.environ, ZOC_CASE=name, PYTHONIOENCODING='utf-8')
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], env=env, capture_output=True,
                           encoding='utf-8', errors='replace', timeout=TIMEOUT)
        return name, p.returncode, p.stdout.strip() or (p.stderr.strip().splitlines() or ['?'])[-1]
    except subprocess.TimeoutExpired:
        return name, 1, 'émulateur figé'


with ThreadPoolExecutor(8) as pool:
    for name, code, out in pool.map(launch, [n for n in TESTS if only in n]):
        if code and 'ANOMALIE' not in out:
            out = '%s ANOMALIE : %s' % (name, out)
        print(out, flush=True)
        if code:
            problems.append(name)
print('\n%d anomalie(s)' % len(problems))
for p in problems:
    print(p)
sys.exit(1 if problems else 0)
