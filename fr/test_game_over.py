"""La mort de Link, dans les deux jeux : l'écran « Game Over » s'affiche, et ses trois choix marchent.
- « Continuer » et « Sauv. & cont. » : Link revient, le jeu tourne et il peut marcher ;
- « Sauv. & quit. » : retour à l'écran titre ;
- le compteur de morts augmente d'un ; seuls les deux derniers choix écrivent la sauvegarde.

Usage : python fr/test_game_over.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
CHOICES = ['Continuer', 'Sauv. & cont.', 'Sauv. & quit.']
ROOMS = {'ages': (0, 0x8a, 0x45), 'seasons': (0, 0xa7, 0x45)}


def play(game, choice):
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick, A = r.pb.memory, r.pb.tick, r.addr
    g, s, pos = ROOMS[game]
    m[A('wGlobalFlags') + 1] |= 4                           # GLOBALFLAG_INTRO_DONE
    for k, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', s), ('wWarpDestPos', pos), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
        m[A(k)] = v
    tick(200, False)
    saves, resets = [], []
    r.pb.hook_register(0, A('saveFileInGame'), lambda _: saves.append(1), None)
    r.pb.hook_register(0, A('resetGame'), lambda _: resets.append(1), None)
    deaths, bad = m[A('wDeathCounter')], []
    m[A('wLinkHealth')] = 0
    for _ in range(120):                                    # Link tombe, puis l'écran apparaît
        tick(10, False)
        if m[A('wSaveQuitMenu.gameOver')] and m[A('wSaveQuitMenu.state')] == 1 and not m[A('wPaletteThread_mode')]:
            break
    else:
        bad.append("pas d'écran Game Over")
    if m[A('wDeathCounter')] != deaths + 1:
        bad.append('compteur de morts %x -> %x' % (deaths, m[A('wDeathCounter')]))
    for _ in range(choice):
        r.pb.button('down', 4)
        tick(20, False)
    if m[A('wSaveQuitMenu.cursorIndex')] != choice:
        bad.append('curseur sur %d' % m[A('wSaveQuitMenu.cursorIndex')])
    r.pb.button('a', 4)
    tick(600, True)
    if bool(saves) != (choice > 0):
        bad.append('sauvegarde écrite %d fois' % len(saves))
    if choice == 2:
        if not resets:
            bad.append("pas de retour à l'écran titre")
    else:
        if m[A('wActiveGroup')] != g:
            bad.append('réveil ailleurs')
        x, y, n = m[0xd00d], m[0xd00b], m[A('wFrameCounter')]
        far = 0
        for button in ('left', 'right', 'up', 'down'):      # un côté au moins est libre
            r.pb.button_press(button)
            tick(30, False)
            r.pb.button_release(button)
            far = max(far, abs(m[0xd00d] - x) + abs(m[0xd00b] - y))
        if far < 8 or not m[0xd000] or m[A('wLinkHealth')] < 4:
            bad.append('Link ne bouge pas (%d pixels, vie %d)' % (far, m[A('wLinkHealth')]))
        if m[A('wFrameCounter')] == n:
            bad.append('jeu arrêté')
    if os.environ.get('ZOC_SHOTS'):
        r.pb.screen.image.save(os.path.join(os.environ['ZOC_SHOTS'], 'game_over_%s_%d.png' % (game, choice)))
    print('%s %-8s %-14s %s' % ('RATÉ' if bad else 'OK  ', game, CHOICES[choice], ', '.join(bad)))
    return bool(bad)


if __name__ == '__main__':
    if len(sys.argv) > 3:
        code = play(sys.argv[2], int(sys.argv[3]))
        sys.stdout.flush()
        os._exit(code)
    jobs = [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, rom, g, str(c)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for g in ROOMS for c in range(3)]
    codes = []
    for p in jobs:
        out, err = p.communicate()
        print(out.decode('utf-8', 'replace').strip() or err.decode('utf-8', 'replace')[-600:])
        codes.append(p.returncode)
    print('Tout est bon.' if not any(codes) else 'Il y a des ratés.')
    sys.exit(any(codes))
