"""Lettres resserrées : le texte qui défile en bas du menu Start (objets et anneaux), dans les deux jeux.
Chaque texte est lu en entier. À chaque image, son dessin doit être celui que donnent la police et ses largeurs,
et les lettres doivent être les mêmes qu'avec l'écriture d'origine.

Usage : python fr/test_texte_menu.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
OPT_TIGHT, RETURN = 0x3fef, 0x3fe8          # l'appel revient à une adresse que le jeu n'exécute jamais
SPACES = (0x20, 0x9e, 0x9f)
TEXTS = [('objet', i) for i in range(0x60)] + [('anneau', i) for i in range(0x40)]
ALL = (1 << 128) - 1


def play(game, tight):
    """{texte : lettres}, erreurs"""
    font = open(os.path.join(ROOT, 'oracles-disasm', 'build', 'frTightFont.bin'), 'rb').read()
    r = T.Runner(game)
    pb, m, A = r.pb, r.pb.memory, r.addr
    m[0, OPT_TIGHT] = tight
    m[A('wGlobalFlags') + 1] |= 4                           # GLOBALFLAG_INTRO_DONE
    m[A('wMenuDisabled')] = m[A('wDisabledObjects')] = 0
    pb.tick(20, False)
    pb.button('start', 4)
    pb.tick(60, False)
    assert m[A('wOpenedMenuType')] == 1, 'menu Start fermé'
    letters, want, errors, out = [], [0] * 16, [], {}

    def draw():
        c, x = m[7, 0xd0f6], m[7, 0xd0f4]
        letters.append(c)
        if x > 120:
            errors.append('lettre hors du cadre (%d)' % x)
        if c not in SPACES:
            for y in range(16):
                want[y] |= font[c * 16 + y] << 120 >> x

    def shift():
        want[:] = [y << 8 & ALL for y in want]

    def clear():
        want[:] = [0] * 16

    if tight:
        steps = {A(n): f for n, f in (('frTightDrawInvCharacter', draw), ('frTightShiftPen', shift), ('frTightCenterName', clear))}
        bank = r.syms['frTightShiftPen'][0]

        def call(_):
            if pb.register_file.HL in steps and pb.register_file.E == bank:
                steps[pb.register_file.HL]()
        pb.hook_register(0, A('interBankCall'), call, None)
    else:
        pb.hook_register(0, A('retrieveTextCharacter'), lambda _: letters.append(pb.register_file.A), None)

    def show(b, c):
        s = {}

        def enter(_):
            if s:
                return
            g = pb.register_file
            s['regs'] = (g.SP, g.PC, g.A, g.F, g.B, g.C, g.D, g.E, g.HL)
            g.SP -= 2
            m[g.SP], m[g.SP + 1] = RETURN & 255, RETURN >> 8
            g.B, g.C, g.PC = b, c, A('showTextOnInventoryMenu')

        def leave(_):
            g = pb.register_file
            g.SP, g.PC, g.A, g.F, g.B, g.C, g.D, g.E, g.HL = s['regs']
            s['done'] = 1
        pb.hook_register(0, A('_mainLoop_nextThread'), enter, None)
        pb.hook_register(0, RETURN, leave, None)
        for _ in range(60):
            pb.tick(1, False)
            if 'done' in s:
                break
        pb.hook_deregister(0, A('_mainLoop_nextThread'))
        pb.hook_deregister(0, RETURN)

    for kind, i in TEXTS:
        letters.clear()
        clear()
        if kind == 'anneau':
            m[A('wTextSubstitutions') + 2], m[A('wTextSubstitutions') + 3] = 0x40 + i, 0x80 + i
            show(0x30, 0xc1)
        else:
            show(9, i)
        before, whole = m[7, 0xd0c0], False
        for k in range(300):
            pb.tick(4, False)
            state = m[7, 0xd0c0]
            if tight:
                g = m[7, 0xd200:0xd400]
                got = [int.from_bytes(bytes(~(g[t * 32 + y * 2] & g[t * 32 + y * 2 + 1]) & 255 for t in range(16)), 'big') for y in range(16)]
                if got != want:
                    errors.append('%s %02x : dessin différent, image %d' % (kind, i, k))
                    break
            if state == 1 and before not in (0, 1):         # le texte repart du début
                whole = True
                break
            if not m[A('wTextIsActive')]:
                break
            before = state
        out[kind, i] = bytes(c for c in letters if c not in SPACES) if whole else None
    pb.stop(save=False)
    return out, errors


def one(game):
    tight, errors = play(game, 1)
    normal, _ = play(game, 0)
    for k in TEXTS:
        if tight[k] and normal[k] and tight[k] != normal[k]:
            errors.append('%s %02x : lettres différentes' % k)
    whole = sum(v is not None for v in tight.values())
    if whole < len(TEXTS) - 4:
        errors.append('%d textes sur %d lus en entier' % (whole, len(TEXTS)))
    print('%s %-8s %d textes lus en entier%s' % ('RATÉ' if errors else 'OK  ', game, whole, ''.join('\n  ' + e for e in errors[:12])))
    return bool(errors)


if __name__ == '__main__':
    if len(sys.argv) > 2:
        game = sys.argv[2]
        sys.argv = ['x', rom]
        sys.path.insert(0, os.path.join(ROOT, 'fr'))
        import test_items as T
        code = one(game)
        sys.stdout.flush()
        os._exit(code)
    jobs = [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, rom, g], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for g in ('ages', 'seasons')]
    codes = []
    for p in jobs:
        out, err = p.communicate()
        print(out.decode('utf-8', 'replace').strip() or err.decode('utf-8', 'replace')[-600:])
        codes.append(p.returncode)
    print('Tout est bon.' if not any(codes) else 'Il y a des ratés.')
    sys.exit(any(codes))
