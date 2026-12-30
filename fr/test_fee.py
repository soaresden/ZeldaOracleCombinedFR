"""La Grande Fée, dans les deux jeux : elle remplit tous les cœurs et rend la main, même avec plus de 16 cœurs.
Les jeux d'origine en ont 16 au plus ; ici Link peut en avoir jusqu'à 25. Jusqu'à la v2.3, avec plus de
16 cœurs à rendre, ses petits cœurs tournaient sans fin et Link restait figé.

Usage : python fr/test_fee.py [rom]   (ZOC_SYMS : dossier des .sym d'une autre version)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
FOUNTAIN = {'ages': (2, 0x6e, 0x65), 'seasons': (4, 0xeb, 0x97)}
GREAT_FAIRY = 0x38
# cœurs max et cœurs restants, en quarts
CASES = [(12, 2), (56, 1), (64, 2), (84, 3), (84, 60), (100, 1), (100, 40)]


def play(game):
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick, A = r.pb.memory, r.pb.tick, r.addr
    m[A('wGlobalFlags') + 1] |= 4                           # GLOBALFLAG_INTRO_DONE
    fairy = lambda: next((a for a in range(0xd080, 0xe000, 0x100) if m[a] and m[a + 1] == GREAT_FAIRY), None)
    bad = 0
    for most, left in CASES:
        m[A('wMenuDisabled')] = m[A('wDisabledObjects')] = 0   # l'intro de Seasons le laisse interdit
        for g, s, pos in ((0, 0x8a, 0x45), FOUNTAIN[game]):
            for k, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', s), ('wWarpDestPos', pos), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
                m[A(k)] = v
            m[A('wLinkMaxHealth')], m[A('wLinkHealth')], m[A('wDisplayedHearts')] = most, left, left
            tick(150, False)
        seen, frames = fairy() is not None, 0
        # la Fée s'en va une fois Link soigné
        while fairy() is not None and frames < 1500:
            if m[A('wTextIsActive')]:
                r.pb.button('a', 4)
            elif not m[A('wDisabledObjects')]:
                r.pb.button('up', 10)
            tick(16, False)
            frames += 16
        x = m[0xd00b]
        r.pb.button_press('down')
        tick(12, False)
        r.pb.button_release('down')
        ok = seen and fairy() is None and m[A('wLinkHealth')] == most and not m[A('wMenuDisabled')] and m[0xd00b] > x
        bad += not ok
        print('%s %-8s %4.1f cœurs sur %4.1f -> %4.1f, en %d images%s' % ('OK  ' if ok else 'RATÉ', game, left / 4, most / 4, m[A('wLinkHealth')] / 4, frames, '' if ok else ' (Fée %s, menu %02x)' % (seen, m[A('wMenuDisabled')])))
    return bad


if __name__ == '__main__':
    if len(sys.argv) > 2:
        code = play(sys.argv[2])
        sys.stdout.flush()
        os._exit(code > 0)
    jobs = [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, rom, g], stdout=subprocess.PIPE, stderr=subprocess.PIPE) for g in FOUNTAIN]
    codes = []
    for p in jobs:
        out, err = p.communicate()
        print(out.decode('utf-8', 'replace').strip() or err.decode('utf-8', 'replace')[-600:])
        codes.append(p.returncode)
    print('Tout est bon.' if not any(codes) else 'Il y a des ratés.')
    sys.exit(any(codes))
