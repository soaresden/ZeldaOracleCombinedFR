"""Salles européennes ou américaines (OPT_US_ROOMS, 0 = Europe), dans les deux jeux.
Le réglage change quatre salles :
- Ages 0:54 : arbuste à côté du levier du pont (Amérique) ; Ages 2:2f : meubles du haut ;
- Ages 4:ad : un chevalier (Amérique) ou personne ; Seasons 4:42 : deux vers (Amérique) ou un seul.
Avec les deux réglages, les corrections de la version européenne sont là : l'Octogone apparaît (Ages 5:2d et
5:36), et un bloc de la caverne du héros (4:c4) se pousse vers le bas pour sortir du coin du portail.

Usage : python fr/test_salles_europe.py [rom]      (code de retour 1 s'il y a des anomalies)
ZOC_IMAGES=<dossier> : y enregistre aussi les écrans.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
OPT_US_ROOMS = 0x3ff8
DARKNUT, MOLDORM, OCTOGON = 0x21, 0x4f, 0x7d


def play(game, us):
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game)
    m, tick, A = r.pb.memory, r.pb.tick, r.addr
    m[A('wGlobalFlags') + 1] |= 4                           # GLOBALFLAG_INTRO_DONE
    for t in (0x2e, 0x4a):                                  # les palmes, le costume de sirène
        m[A('wObtainedTreasureFlags') + t // 8] |= 1 << t % 8
    default, bad = m[0, OPT_US_ROOMS], []
    m[0, OPT_US_ROOMS] = us

    def enter(group, room, pos, name):
        for g, s, p in ((0, 0x8a if game == 'ages' else 0xa7, 0x45), (group, room, pos)):
            m[A('wLinkHealth')] = m[A('wLinkMaxHealth')] = 0x40
            for k, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', s), ('wWarpDestPos', p), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
                m[A(k)] = v
            tick(150, False)
        if (m[A('wActiveGroup')], m[A('wActiveRoom')]) != (group, room):
            bad.append('%s : Link est en %x:%02x' % (name, m[A('wActiveGroup')], m[A('wActiveRoom')]))
        if os.environ.get('ZOC_IMAGES'):
            tick(1, True)
            r.pb.screen.image.save(os.path.join(os.environ['ZOC_IMAGES'], '%s_%d.png' % (name, us)))

    def tiles(*pos):
        return bytes(m[A('wRoomLayout') + p] for p in pos).hex()

    def enemies(kind):
        return sum(1 for h in range(0xd0, 0xe0) if m[h * 256 + 0x80] and m[h * 256 + 0x81] == kind)

    def check(name, got, want):
        if got != want:
            bad.append('%s : %s au lieu de %s' % (name, got, want))

    check('réglage de départ', default, 0)
    if game == 'ages':
        enter(0, 0x54, 0x66, 'levier')
        check('arbuste du levier', tiles(0x67), 'ce' if us else '3a')
        enter(2, 0x2f, 0x55, 'maison')
        check('meubles', tiles(6, 7, 8, 0x16, 0x17, 0x18), '131313121212' if us else '5858586b6b6b')
        enter(4, 0xad, 0x97, 'chevalier')
        check('chevaliers', enemies(DARKNUT), us)
        for room, pos in ((0x2d, 0x87), (0x36, 0xa7)):
            enter(5, room, pos, 'octogone-%02x' % room)
            check('Octogone en 5:%02x' % room, enemies(OCTOGON) > 0, True)
        enter(4, 0xc4, 0x24, 'bloc')
        r.pb.button_press('down')
        tick(90, False)
        r.pb.button_release('down')
        tick(60, False)
        check('bloc de la caverne du héros', tiles(0x34, 0x44), 'a01d')
    else:
        enter(4, 0x42, 0x97, 'vers')
        check('vers', enemies(MOLDORM), 3 * (1 + us))             # une tête et deux anneaux chacun
    print('%s %-8s %-9s %s' % ('RATÉ' if bad else 'OK  ', game, 'Amérique' if us else 'Europe', ' ; '.join(bad)))
    return bool(bad)


if __name__ == '__main__':
    if len(sys.argv) > 3:
        code = play(sys.argv[2], int(sys.argv[3]))
        sys.stdout.flush()
        os._exit(code)
    jobs = [subprocess.Popen([sys.executable, '-W', 'ignore', __file__, rom, g, u], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for g in ('ages', 'seasons') for u in '01']
    codes = []
    for p in jobs:
        out, err = p.communicate()
        print(out.decode('utf-8', 'replace').strip() or err.decode('utf-8', 'replace')[-900:])
        codes.append(p.returncode)
    print('Tout est bon.' if not any(codes) else 'Il y a des ratés.')
    sys.exit(any(codes))
