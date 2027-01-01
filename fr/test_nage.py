"""La nage avec le costume de sirène, option « Nager sans marteler les touches » (OPT_HOLD_SWIM) coupée
puis active, dans les deux jeux, à la surface et sous l'eau (Ages) :
- tapoter la direction (huit coups) va aussi loin option active que coupée : jusqu'à la v2.2, l'option
  freinait Link à chaque relâché (9 pixels au lieu de 55) ;
- option active, garder la direction appuyée va au moins aussi loin que tapoter ; coupée, un seul coup.

Usage : python fr/test_nage.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
OPT_HOLD_SWIM = 0x3fed
# jeu : [(nom, groupe, salle, ligne)] : des lignes entières d'eau profonde, ou libres sous l'eau
PLACES = {'ages': [('la mer', 0, 0x9b, 2), ("l'eau", 0, 0x23, 5), ("sous l'eau", 2, 0xaa, 1), ("sous l'eau (passé)", 3, 0x9b, 1)],
          'seasons': [("l'eau", 0, 0xa5, 3), ("l'eau (2)", 0, 0x4b, 3)]}


def play(game):
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick, A = r.pb.memory, r.pb.tick, r.addr
    m[A('wGlobalFlags') + 1] |= 4                           # GLOBALFLAG_INTRO_DONE
    for t in (0x2e, 0x4a):                                  # les palmes, le costume de sirène
        m[A('wObtainedTreasureFlags') + t // 8] |= 1 << t % 8
    bad = 0

    def measure(group, room, line, held, wait):
        # (repartir d'une autre salle : Link y arrive toujours pareil)
        for g, s, pos in ((0, 0x8a, 0x45), (group, room, line << 4 | 1)):
            for k, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', s), ('wWarpDestPos', pos), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
                m[A(k)] = v
            tick(150 + wait, False)
        where = m[A('wActiveGroup')], m[A('wActiveRoom')]
        if where != (group, room):
            return None
        m[0xd00b], m[0xd00d] = line * 16 + 8, 0x10
        tick(60, False)
        m[A('wLinkHealth')] = m[A('wLinkMaxHealth')]
        x = m[0xd00d]
        if held:
            r.pb.button_press('right')
            tick(96, False)
            r.pb.button_release('right')
        else:
            for _ in range(8):
                r.pb.button_press('right')
                tick(4, False)
                r.pb.button_release('right')
                tick(8, False)
        return m[0xd00d] - x

    def swim(group, room, line, held):
        """la médiane de cinq mesures : après un changement de salle, l'émulateur et le jeu sont parfois décalés
        d'une fraction d'image, un coup dure alors trois ou cinq images et la distance change (option active ou pas)"""
        d = [measure(group, room, line, held, wait) for wait in ((0,) if held else (0, 7, 14, 21, 28))]
        return None if None in d else sorted(d)[len(d) // 2]

    for name, group, room, line in PLACES[game]:
        d = {}
        for option in (0, 1):
            m[0, OPT_HOLD_SWIM] = option
            assert m[0, OPT_HOLD_SWIM] == option
            for held in (False, True):
                d[option, held] = swim(group, room, line, held)
        if None in d.values():
            ok = False
        else:
            ok = d[0, False] > 30 and abs(d[1, False] - d[0, False]) <= 3 and d[1, True] >= d[0, False] * .9 and d[0, True] < d[0, False]
        bad += not ok
        print('%s %-8s %-20s option coupée : tapoter %s, garder %s ; active : tapoter %s, garder %s'
              % ('OK  ' if ok else 'RATÉ', game, name, d[0, False], d[0, True], d[1, False], d[1, True]))
    return bad


if __name__ == '__main__':
    if len(sys.argv) > 2:
        code = play(sys.argv[2])
        sys.stdout.flush()
        os._exit(code > 0)
    jobs = [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, rom, g], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for g in PLACES]
    codes = []
    for p in jobs:
        out, err = p.communicate()
        print(out.decode('utf-8', 'replace').strip() or err.decode('utf-8', 'replace')[-600:])
        codes.append(p.returncode)
    print('Tout est bon.' if not any(codes) else 'Il y a des ratés.')
    sys.exit(any(codes))
