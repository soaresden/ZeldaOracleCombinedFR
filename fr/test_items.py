"""Test automatique des objets, dans les deux jeux de la ROM combinée (PyBoy).

1. Obtention : pour chaque objet d'inventaire ($01-$1f) et chaque variante
   (subid) que le jeu peut donner (data/<jeu>/treasureObjectData.s : coffres,
   scripts, boutiques), le test part d'un inventaire vide, appelle la vraie
   fonction giveTreasure avec le même paramètre que le jeu, puis vérifie que
   l'objet est dans l'inventaire et que le menu l'affiche avec sa propre ligne
   (loadTreasureDisplayData) : sinon le menu montre un autre objet, comme la
   plume affichée en lance-pierres quand son niveau vaut 0.
2. Niveau 0 : chaque objet à niveaux (épée, bouclier, bracelet, plume,
   boomerang, grappin) est donné puis son niveau remis à 0 ; le menu doit
   toujours le montrer (c'était la plume affichée en lance-pierres).
3. Objets de donjon : dans chaque donjon (1 à 8), carte, boussole, clé du
   boss et petite clé ; l'inventaire ne doit pas bouger et le bon bit doit être
   mis (la carte d'Ages écrivait dans la 1re case : pelle devenue plume).
4. Aller-retour : tous les objets d'un jeu sont donnés, puis le jeu change
   d'aventure comme par la porte de Vasu (wSwapGame) ; les objets doivent être
   là et bien affichés dans l'autre jeu, puis de nouveau dans le premier.

Usage : python fr/test_items.py [rom]   (par défaut out/zoc-fr.gbc)
Code de retour 1 s'il y a des anomalies.
"""
import os
import re
import sys

from pyboy import PyBoy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIS = os.path.join(ROOT, 'oracles-disasm')
ROM = [a for a in sys.argv[1:] if not a.startswith('--')][0] if [a for a in sys.argv[1:] if not a.startswith('--')] else os.path.join(ROOT, 'out', 'zoc-fr.gbc')

BOOT = 'w1300,pstart,w150,pstart,w150'
NEW_GAME = {
    'ages': BOOT + ',pa,w60,pa,w60,pa,w20,pa,w20,pstart,w30,pa,w90,pa,w60,pa,w200' + ',pa,w50' * 30,
    'seasons': BOOT + ',pa,w60,pdown,w20,pa,w60,pa,w20,pa,w20,pstart,w30,pa,w90,pa,w60,pa,w200' + ',pa,w50' * 40,
}
LOAD_GAME = BOOT + ',pa,w60,pa,w60,pa,w300'
OTHER = {'ages': 'seasons', 'seasons': 'ages'}
SWAP_VALUE = {'ages': 0x03, 'seasons': 0x02}   # wSwapGame : SRAMBANK_SEASONS / SRAMBANK_AGES
BANK_BASE = {'ages': 0, 'seasons': 0x100}      # Seasons : banques $100-$1ff de la ROM combinée
SENTINEL = 0x3fe8                               # retour factice (zone d'options, jamais exécutée)
# Objets qui n'existent pas dans un jeu (leurs données y sont des restes)
NOT_IN_GAME = {'ages': {0x07, 0x08, 0x13, 0x1e}, 'seasons': {0x04, 0x0a, 0x0f, 0x11}}

# Variables remises à zéro avant chaque objet (niveaux, munitions, choix)
RESET_VARS = (r'^w(Sword|Shield|Bracelet|Feather|Boomerang|Slingshot|SwitchHook|SeedSatchel)Level$|'
              r'^wMagnetGlovePolarity$|^wFluteIcon$|^wSelectedHarpSong$|^w(Satchel|Shooter|Slingshot)SelectedSeeds$|'
              r'^wNumBombs$|^wMaxBombs$|^wNumBombchus$|^wTuniNutState$')

TREASURE_NAMES = {}
for _line in open(os.path.join(DIS, 'constants', 'treasure.s')):
    _m = re.match(r'\s*TREASURE_(\w+)\s+db\s*;\s*\$([0-9a-f]{2})', _line)
    if _m and int(_m.group(2), 16) < 0x20:
        TREASURE_NAMES[int(_m.group(2), 16)] = _m.group(1).lower()


def syms_folder():
    """Dossier des .sym de la ROM testée : ZOC_SYMS (autre version), sinon ceux de sa langue
    (out/zoc-<langue>.gbc, copiés par build_all.sh), sinon la dernière compilation"""
    if 'ZOC_SYMS' in os.environ:
        return os.environ['ZOC_SYMS']
    m = re.match(r'zoc-(\w\w)\.gbc$', os.path.basename(ROM))
    folder = os.path.join(ROOT, 'out', 'syms', m.group(1) if m else '')
    return folder if m and os.path.exists(os.path.join(folder, 'ages.sym')) else DIS


def load_syms(game):
    syms = {}
    for line in open(os.path.join(syms_folder(), game + '.sym')):
        m = re.match(r'([0-9a-f]{2}):([0-9a-f]{4}) (\S+)', line)
        if m:
            # Même nom dans plusieurs banques (ex. loadTreasureDisplayData) : la banque 0 d'abord
            name, bank = m.group(3), int(m.group(1), 16)
            if name not in syms or bank == 0:
                syms[name] = (bank, int(m.group(2), 16))
    return syms


class Runner:
    """Une partie dans PyBoy ; self.game change avec l'aventure en cours."""

    def __init__(self, game, ram=None):
        """ram : fichier de sauvegarde à charger au lieu de créer une partie."""
        self.rom = open(ROM, 'rb').read()
        self.places = {}    # version 2 Mo (MBC3) : banques rangées autrement, voir <rom>.map
        if os.path.exists(ROM + '.map'):
            for line in open(ROM + '.map'):
                g, bank, where = line.split()
                self.places[g, int(bank, 16)] = int(where, 16)
        self.all_syms = {g: load_syms(g) for g in ('ages', 'seasons')}
        self.set_game(game)
        self.pb = PyBoy(ROM, window='null', cgb=True, sound_emulated=True, sound_volume=0,
                        **({'ram_file': open(ram, 'rb')} if ram else {}))
        self.pb.set_emulation_speed(0)
        self.run(LOAD_GAME if ram else NEW_GAME[game])

    def set_game(self, game):
        self.game, self.syms = game, self.all_syms[game]

    def addr(self, name):
        return self.syms[name][1]

    def rom_bank(self, bank):
        return self.places[self.game, bank] if self.places else bank + BANK_BASE[self.game]

    def rom_read(self, name, n):
        bank, a = self.syms[name]
        if bank:
            bank = self.rom_bank(bank)
        off = bank * 0x4000 + (a - 0x4000 if a >= 0x4000 else a)
        return self.rom[off:off + n]

    def rom_at(self, bank, a, n):
        off = self.rom_bank(bank) * 0x4000 + a - 0x4000
        return self.rom[off:off + n]

    def run(self, steps):
        for step in steps.split(','):
            if step[0] == 'w':
                self.pb.tick(int(step[1:]), False)
            elif step[0] == 'p':
                self.pb.button(step[1:], 4)
                self.pb.tick(12, False)

    def call(self, func, a=0, c=0, e=None, hl=None):
        """Appelle une fonction de la banque 0 entre deux images, comme le jeu."""
        pb, st = self.pb, {'armed': True, 'done': False}

        def inject(_):
            if not st['armed']:
                return
            st['armed'] = False
            r = pb.register_file
            st['saved'] = (r.SP, r.PC, r.A, r.F, r.B, r.C, r.D, r.E, r.HL)
            r.SP -= 2
            pb.memory[r.SP] = SENTINEL & 0xff
            pb.memory[r.SP + 1] = SENTINEL >> 8
            r.A, r.C = a, c
            if e is not None:
                r.E = e
            if hl is not None:
                r.HL = hl
            r.PC = self.addr(func)

        def back(_):
            r = pb.register_file
            st['out'] = (r.A, r.C, r.HL)
            r.SP, r.PC, r.A, r.F, r.B, r.C, r.D, r.E, r.HL = st['saved']
            st['done'] = True

        pb.hook_register(0, self.addr('_mainLoop_nextThread'), inject, None)
        pb.hook_register(0, SENTINEL, back, None)
        for _ in range(60):
            pb.tick(1, False)
            if st['done']:
                break
        pb.hook_deregister(0, self.addr('_mainLoop_nextThread'))
        pb.hook_deregister(0, SENTINEL)
        assert st['done'], func
        return st['out']

    def callbank(self, func, skip=0):
        """Appelle une fonction d'une banque (callab), en sautant `skip` octets."""
        bank, a = self.syms[func]
        return self.call('interBankCall', e=bank, hl=a + skip)

    def reset_inventory(self):
        m = self.pb.memory
        for i in range(18):
            m[self.addr('wInventoryB') + i] = 0
        for i in range(4):   # drapeaux des objets $00-$1f
            m[self.addr('wObtainedTreasureFlags') + i] = 0
        for name in self.syms:
            if re.match(RESET_VARS, name):
                m[self.addr(name)] = 0

    def inventory(self):
        return [self.pb.memory[self.addr('wInventoryB') + i] for i in range(18)]

    def display(self, t):
        """Les 7 octets que le menu affiche pour l'objet t."""
        hl = self.call('loadTreasureDisplayData', a=t)[2]
        return bytes(self.pb.memory[hl + i] for i in range(7))

    def swap(self):
        """Change d'aventure comme la porte de Vasu, puis attend que l'autre jeu tourne."""
        other = OTHER[self.game]
        self.pb.memory[self.addr('wSwapGame')] = SWAP_VALUE[self.game]
        for _ in range(40):
            self.run('w30,pa')
        self.set_game(other)
        cur = self.pb.memory[self.addr('wCurrentGame')]
        assert cur == (0 if other == 'ages' else 1), 'changement de jeu raté'


# ---- Tables du jeu en cours (lues dans la ROM)

def object_subids(r):
    """{trésor: [(subid, paramètre)]} lu dans treasureObjectData."""
    bank, base = r.syms['treasureObjectData']
    raw = r.rom_at(bank, base, 0x80 * 4)
    ptrs = {}
    targets = set()
    for t in range(0x80):
        e = raw[t * 4:t * 4 + 4]
        if e[0] & 0x80:
            ptrs[t] = e[1] | e[2] << 8
            targets.add(ptrs[t])
    targets = sorted(targets)
    out = {}
    for t in range(1, 0x20):
        if t in ptrs:
            p = ptrs[t]
            n = (min([x for x in targets if x > p] + [p + 0x40]) - p) // 4
            out[t] = [(i, r.rom_at(bank, p + i * 4 + 1, 1)[0]) for i in range(n)]
        else:
            e = raw[t * 4:t * 4 + 4]
            out[t] = [(0, e[1])] if (e[0] or e[3]) else []
    return out


def sub_tables(r):
    """[(nom, adresse, fin)] des sous-tables de treasureDisplayData2."""
    labels = sorted((a, n.split('@', 1)[1]) for n, (b, a) in r.syms.items()
                    if n.startswith('treasureDisplayData2@'))
    bank, start = r.syms['treasureDisplayData2']
    size = int([l for l in open(os.path.join(DIS, r.game + '.sym'))
                if l.strip().endswith(' _sizeof_treasureDisplayData2')][0].split()[0], 16)
    return [(n, a, labels[i + 1][0] if i + 1 < len(labels) else start + size)
            for i, (a, n) in enumerate(labels)]


def expected_tables(r, t):
    """Sous-tables où l'objet t a le droit d'être affiché."""
    raw = r.rom_read('treasureDisplayData1', 0x40)
    ptrs = r.rom_read('treasureDisplayData2', 0x20)
    by_addr = {a: n for n, a, _ in sub_tables(r)}
    want = set()
    for i in range(0, 0x40, 3):
        if raw[i] == 0:
            break
        if raw[i] == t:
            e = raw[i + 2]
            p = ptrs[e * 2] | ptrs[e * 2 + 1] << 8
            # Les pointeurs « - 7 » (niveau 1 = première ligne) visent 7 octets avant
            want.add(by_addr.get(p) or by_addr.get(p + 7) or '?')
    return want or {'standardData'}


def find_rows(r, data):
    bank = r.syms['treasureDisplayData2'][0]
    found = []
    for name, a, b in sub_tables(r):
        blob = r.rom_at(bank, a, b - a)
        for k in range(0, len(blob) - 6, 7):
            if blob[k:k + 7] == data:
                found.append((name, k // 7))
    return found


def check(r, t, data):
    """'' si l'affichage de t est bon, sinon la raison."""
    rows = find_rows(r, data)
    want = expected_tables(r, t)
    ok = any(n in want for n, _ in rows)
    if ok and want == {'standardData'}:
        ok = data[0] in (t, 0)
    if ok:
        return ''
    return 'affiche %s au lieu de %s' % (
        ', '.join('%s[%d]' % x for x in rows) or 'une ligne inconnue', '/'.join(sorted(want)))


def describe(r, t, data):
    rows = find_rows(r, data)
    return '%s (sprite %02x, texte %02x)' % (
        ', '.join('%s[%d]' % x for x in rows) or '?', data[1], data[6])


def where(inv, t):
    return 'B' if inv[0] == t else 'A' if inv[1] == t else ('case %d' % (inv.index(t) - 2)) if t in inv else 'absent'


# ---- Tests

def test_obtain(game, problems):
    print('== %s : obtention de chaque objet' % game, flush=True)
    r = Runner(game)
    subids = object_subids(r)
    for t in range(1, 0x20):
        if t in NOT_IN_GAME[game]:
            continue
        for subid, param in subids.get(t, []):
            r.reset_inventory()
            r.call('giveTreasure', a=t, c=param)
            r.pb.tick(2, False)
            w = where(r.inventory(), t)
            data = r.display(t)
            line = '%-7s %-16s %02x/%d param %02x  %-7s %s' % (
                game, TREASURE_NAMES.get(t, '?'), t, subid, param, w, describe(r, t, data))
            print(line, flush=True)
            why = check(r, t, data)
            if w == 'absent':
                why = (why + ' ; ' if why else '') + 'pas dans l\'inventaire'
            if why:
                problems.append('%s  <-- %s' % (line, why))
    r.pb.stop(save=False)


LEVEL_ITEMS = (0x01, 0x05, 0x06, 0x0a, 0x16, 0x17)   # bouclier, épée, boomerang, grappin, bracelet, plume


def test_level_zero(game, problems):
    print('== %s : objets à niveaux avec un niveau 0' % game, flush=True)
    r = Runner(game)
    subids = object_subids(r)
    table1 = r.rom_read('treasureDisplayData1', 0x40)
    for t in LEVEL_ITEMS:
        if t in NOT_IN_GAME[game] or not subids.get(t):
            continue
        r.reset_inventory()
        r.call('giveTreasure', a=t, c=subids[t][0][1])
        r.pb.tick(2, False)
        for i in range(0, 0x40, 3):
            if table1[i] == t:
                r.pb.memory[0xc600 + table1[i + 1]] = 0
                break
        data = r.display(t)
        line = '%-7s %-16s %02x niveau 0  %s' % (game, TREASURE_NAMES.get(t, '?'), t, describe(r, t, data))
        print(line, flush=True)
        why = check(r, t, data)
        if why:
            problems.append('%s  <-- %s' % (line, why))
    r.pb.stop(save=False)


DUNGEON_ITEMS = ((0x33, 'wDungeonMaps', 'carte'), (0x32, 'wDungeonCompasses', 'boussole'),
                 (0x31, 'wDungeonBossKeys', 'clé du boss'))


def test_dungeon_items(game, problems):
    print('== %s : objets de donjon' % game, flush=True)
    r = Runner(game)
    m = r.pb.memory
    r.reset_inventory()
    for t, c in ((0x05, 1), (0x19, 1), (0x16, 1), (0x15, 0), (0x06, 1), (0x17, 1)):
        if t not in NOT_IN_GAME[game]:
            r.call('giveTreasure', a=t, c=c)
            r.pb.tick(2, False)
    before = r.inventory()
    for d in range(1, 9):
        m[r.addr('wDungeonIndex')] = d
        for t, var, name in DUNGEON_ITEMS:
            for i in range(2):
                m[r.addr(var) + i] = 0
            r.call('giveTreasure', a=t, c=0)
            r.pb.tick(2, False)
            bits = m[r.addr(var)] | m[r.addr(var) + 1] << 8
            ok_bit = bits == 1 << d
            inv = r.inventory()
            line = '%-7s donjon %d %-12s bits %04x  inventaire %s' % (
                game, d, name, bits, 'intact' if inv == before else 'MODIFIÉ ' + ' '.join('%02x' % x for x in inv[:6]))
            print(line, flush=True)
            if not ok_bit or inv != before:
                problems.append(line)
                for i, v in enumerate(before):   # remet l'inventaire pour la suite
                    m[r.addr('wInventoryB') + i] = v
        keys = r.addr('wDungeonSmallKeys') + d
        m[keys] = 0
        r.call('giveTreasure', a=0x30, c=1)
        r.pb.tick(2, False)
        if m[keys] != 1 or r.inventory() != before:
            problems.append('%-7s donjon %d petite clé : %d clé(s), inventaire %s' % (
                game, d, m[keys], 'intact' if r.inventory() == before else 'MODIFIÉ'))
    r.pb.stop(save=False)


def test_round_trip(first, problems):
    print('== aller-retour : objets de %s' % first, flush=True)
    r = Runner(first)
    subids = object_subids(r)
    r.reset_inventory()
    given = []
    for t in range(1, 0x20):
        if t in NOT_IN_GAME[first] or t == 0x0c or not subids.get(t):
            continue
        r.call('giveTreasure', a=t, c=subids[t][0][1])
        r.pb.tick(2, False)
        given.append(t)
    # Bagues : les 8 octets des bagues obtenues, les 5 cases de la boîte, la liste
    # des bagues à faire estimer (le hack d'origine n'en copiait qu'une partie)
    m = r.pb.memory
    rings = [0x01, 0x80, 0x22, 0x40, 0x09, 0x10, 0x00, 0xc4]
    box = [0x05, 0x17, 0x2a, 0xff, 0x3c]
    unappraised = [0x48, 0x63, 0xff]
    for i, v in enumerate(rings):
        m[r.addr('wRingsObtained') + i] = v
    for i, v in enumerate(box):
        m[r.addr('wRingBoxContents') + i] = v
    for i, v in enumerate(unappraised):
        m[r.addr('wUnappraisedRings') + i] = v
    m[r.addr('wNumUnappraisedRingsBcd')] = 0x02
    # Ce que porte le code de liaison des jeux d'origine (ZoraGen : Hero, Child,
    # ID, Behavior, Friend, Free Ring Given) + les rubis
    link = {'wGameID': [0x34, 0x12], 'wLinkName': [0x44, 0x65, 0x6e, 0x69, 0x73],
            'wKidName': [0x54, 0x6f, 0x74, 0x6f, 0x00, 0x00], 'wChildStatus': [0x2d],
            'wAnimalCompanion': [0x0c], 'wObtainedRingBox': [0x01], 'wNumRupees': [0x99, 0x01],
            'wDeathCounter': [0x12, 0x01], 'wTotalEnemiesKilled': [0x34, 0x02], 'wTotalRupeesCollected': [0x56, 0x03]}
    for name, values in link.items():
        for i, v in enumerate(values):
            m[r.addr(name) + i] = v
    # Retour vers le premier jeu depuis un jeu où le gamin n'a pas de nom (et
    # l'ID n'est pas décidé) : ils ne doivent pas effacer ceux du premier jeu
    for step in (first, OTHER[first], first):
        if step != r.game:
            if step == first:
                for n, size in (('wGameID', 2), ('wKidName', 7)):   # wKidName + wChildStatus
                    for i in range(size):
                        m[r.addr(n) + i] = 0
            r.swap()
        got = {n: [m[r.addr(n) + i] for i in range(len(v))] for n, v in link.items()}
        bad = [n for n in link if got[n] != link[n]]
        print('%-7s code de liaison %s' % (r.game, 'ok' if not bad else 'DIFFERENT : ' + ' '.join(
            '%s=%s' % (n, ' '.join('%02x' % x for x in got[n])) for n in bad)), flush=True)
        if bad:
            problems.append('aller-retour depuis %s : %s différent(s) dans %s' % (first, ', '.join(bad), r.game))
        got = ([m[r.addr('wRingsObtained') + i] for i in range(8)],
               [m[r.addr('wRingBoxContents') + i] for i in range(5)],
               [m[r.addr('wUnappraisedRings') + i] for i in range(3)])
        ok = got == (rings, box, unappraised)
        line = '%-7s bagues %s  boîte %s  à estimer %s' % (
            r.game, ' '.join('%02x' % x for x in got[0]), ' '.join('%02x' % x for x in got[1]),
            ' '.join('%02x' % x for x in got[2]))
        print(line + ('' if ok else '  <-- différent'), flush=True)
        if not ok:
            problems.append('aller-retour depuis %s : %s' % (first, line))
        inv = r.inventory()
        for t in given:
            w = where(inv, t)
            if t in NOT_IN_GAME[r.game]:
                line = '%-7s %-16s %02x  %-7s (objet de l\'autre jeu)' % (r.game, TREASURE_NAMES.get(t, '?'), t, w)
                print(line, flush=True)
                continue
            data = r.display(t)
            line = '%-7s %-16s %02x  %-7s %s' % (r.game, TREASURE_NAMES.get(t, '?'), t, w, describe(r, t, data))
            print(line, flush=True)
            why = check(r, t, data)
            if w == 'absent':
                why = (why + ' ; ' if why else '') + 'perdu'
            if why:
                problems.append('aller-retour depuis %s : %s  <-- %s' % (first, line, why))
    r.pb.stop(save=False)


def main():
    problems = []
    quick = {'--donjons': test_dungeon_items,      # seulement les objets de donjon
             '--aller-retour': test_round_trip}     # seulement les changements de jeu
    for flag, test in quick.items():
        if flag not in sys.argv:
            continue
        for game in ('ages', 'seasons'):
            test(game, problems)
        print('\n%d anomalie(s)' % len(problems))
        for p in problems:
            print(p)
        sys.exit(1 if problems else 0)
    for game in ('ages', 'seasons'):
        test_obtain(game, problems)
    for game in ('ages', 'seasons'):
        test_level_zero(game, problems)
    for game in ('ages', 'seasons'):
        test_dungeon_items(game, problems)
    for game in ('ages', 'seasons'):
        test_round_trip(game, problems)
    print('\n%d anomalie(s)' % len(problems))
    for p in problems:
        print(p)
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
