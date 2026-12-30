"""Écran de saisie chez Farore : « Retour », B sur un champ vide, code faux et code juste doivent
fermer l'écran (ou montrer l'erreur) et rendre la main, dans les deux jeux,
partie liée ou non, codes automatiques ou non.
Usage : python fr/test_farore_menu.py [rom] [filtre]"""
import faulthandler, itertools, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
only = sys.argv[2] if len(sys.argv) > 2 else ''
ONE = os.environ.get('ZOC_FARORE')
CASES = ['%s %s auto%d %s' % c for c in itertools.product(('ages', 'seasons'), ('liee', 'finie', 'liee+finie'), (0, 1), ('retour', 'toucheB', 'faux', 'juste', 'recu')) if c[3] != 'recu' or c[2]]
# tous les genres de codes ($0x, $1x, $2x, $3x), tapés à la main
CASES += ['%s %s auto0 code%02x' % (g, l, t * 16 + i) for g in ('ages', 'seasons') for l in ('liee', 'finie') for t in range(4) for i in (0, 3, 9)]

def one(name):
    game, link, auto, act = name.split()
    sys.argv = ['x', rom]
    sys.path.insert(0, os.path.join(ROOT, 'fr'))
    import test_items as T
    r = T.Runner(game); m = r.pb.memory; A = r.addr; tick = r.pb.tick
    m[0, 0x3ff5] = int(auto[-1])
    def setflag(n):
        a = A('wGlobalFlags') + (n >> 3); m[a] = m[a] | 1 << (n & 7)
    flag = lambda n: bool(m[A('wGlobalFlags') + (n >> 3)] >> (n & 7) & 1)
    m[A('wIsLinkedGame')] = int('liee' in link)
    if 'finie' in link:
        setflag(0x14 if game == 'ages' else 0x28)
    if game == 'ages':
        setflag(0x0a)
    began, done = (0x50, 0x5a) if game == 'ages' else (0x64, 0x6e)
    setflag(began + 1)
    g, rm = (5, 0xcf) if game == 'ages' else (4, 0xe8)
    for n, v in (('wWarpDestGroup', 0x80 | g), ('wWarpDestRoom', rm), ('wWarpDestPos', 0x65), ('wWarpTransition', 1), ('wWarpTransition2', 3)):
        m[A(n)] = v
    tick(250, False)
    m[0xd00b], m[0xd00d] = 0x3c, 0x58
    r.pb.button_press('up'); tick(6, False); r.pb.button_release('up'); tick(4, False)
    log = []
    def press(b, n=10):
        r.pb.button(b, 4); tick(n, False)
    def shot(t):
        tick(1, True); r.pb.screen.image.convert('RGB').save(os.path.join(ROOT, 'out', 'shots_farore', name.replace(' ', '_') + '_' + t + '.png'))
    menu = lambda: m[A('wOpenedMenuType')]
    if act == 'recu':
        a = (0xa550 + 0xc6ca - 0xc5b0 if game == 'ages' else 0xa000 + 0xc6d0 - 0xc5b0) + ((done + 1) >> 3)
        m[0, a] = m[0, a] | 1 << ((done + 1) & 7)
    texts = []
    r.pb.hook_register(0, A('showText'), lambda _: texts.append('%02x%02x' % (r.pb.register_file.B, r.pb.register_file.C)), None)
    press('a')
    if act == 'recu' and auto == 'auto1':
        n = 0
        for _ in range(400):
            if menu() == 6: break
            if m[A('wTextIsActive')]: press('a'); n = 0
            else: tick(8, False); n = 0 if m[A('wDisabledObjects')] or m[A('wMenuDisabled')] else n + 8
            if n >= 64: break
        shot('3'); print(name, 'ok' if n >= 64 else 'ANOMALIE', 'menu', menu(), 'done', flag(done + 1), 'coffre', flag(0x2c), 'désactivé %02x %02x' % (m[A('wDisabledObjects')], m[A('wMenuDisabled')]), 'textes', texts); return 0 if n >= 64 else 1
    opened = False
    for _ in range(400):
        if menu() == 6:
            opened = True; break
        if m[A('wTextIsActive')]: press('a')
        else: tick(8, False)
    tick(90, False); shot('1')
    if not opened:
        print(name, 'écran jamais ouvert, texte %02x' % m[A('wTextIsActive')]); return 1
    fs = A('wFileSelect.mode')
    st = lambda: 'menu%x mode2=%x cursor=%02x/%02x type=%02x res=%02x' % (menu(), m[fs + 1], m[fs + 9], m[fs + 10], m[A('wSecretInputType')], m[A('wTextInputResult')])
    log.append(st())
    def to_lower(opt):
        for _ in range(6):
            if m[fs + 9] >= 0x50: break
            press('down')
        for _ in range(5):
            if m[fs + 10] == opt: break
            press('right')
    if act == 'juste' or act[:4] == 'code':
        # le code que l'autre jeu donnerait : fabriqué par la vraie fonction du jeu
        m[A('wShortSecretIndex')] = int(act[4:], 16) if act[:4] == 'code' else 0x31 if game == 'ages' else 0x11
        r_ = r.pb.register_file
        CALL = {}
        def inject(_):
            if CALL: return
            CALL['s'] = (r_.SP, r_.PC, r_.A, r_.F, r_.B, r_.C, r_.D, r_.E, r_.HL)
            r_.SP -= 2; m[r_.SP] = T.SENTINEL & 255; m[r_.SP + 1] = T.SENTINEL >> 8
            r_.B, r_.C = 0, 3; r_.PC = A('secretFunctionCaller')
        def back(_):
            r_.SP, r_.PC, r_.A, r_.F, r_.B, r_.C, r_.D, r_.E, r_.HL = CALL['s']; CALL['ok'] = 1
        r.pb.hook_register(0, A('_mainLoop_nextThread'), inject, None); r.pb.hook_register(0, T.SENTINEL, back, None)
        for _ in range(60):
            tick(1, False)
            if 'ok' in CALL: break
        r.pb.hook_deregister(0, A('_mainLoop_nextThread')); r.pb.hook_deregister(0, T.SENTINEL)
        txt = bytes(m[7, 0xd460 + i] for i in range(5))   # w7SecretText1
        log.append('code ' + txt.hex())
        for i in range(5): m[4, A('w4SecretBuffer') + i] = txt[i]
        press('down')
    if act == 'toucheB':
        # Une lettre : B recule d'une case, B l'efface, B ferme (champ vide).
        press('a', 30); n = 0
        while menu() == 6 and n < 6:
            press('b', 60); n += 1
        stayed = n == 3
        tick(60, False); closed = menu() != 6
        log.append('fermé après %d B' % n)
    elif act == 'retour':
        to_lower(2); log.append(st()); press('a'); 
    else:
        if act == 'faux':
            for _ in range(5): press('a')
        to_lower(3); log.append(st()); press('a')
    tick(120, False); log.append(st()); shot('2')
    if act == 'faux':
        press('b', 40); press('b', 40); to_lower(2); press('a'); tick(120, False); log.append(st())
    # rendre la main
    free = 0
    for _ in range(500):
        if menu() == 6: free = -1; break
        if m[A('wTextIsActive')]: 
            if m[A('wSelectedTextOption')] == 0 and _ > 60: press('down')
            press('a'); free = 0
        else:
            tick(8, False); free = 0 if m[A('wDisabledObjects')] or m[A('wMenuDisabled')] else free + 8
        if free >= 64: break
    log.append(st()); shot('3')
    ok = free >= 64
    if act == 'toucheB': ok = ok and stayed and closed
    if act == 'juste' and link != 'finie': ok = ok and (flag(done + 1) or flag(0x2c))
    print(name, 'ok' if ok else 'ANOMALIE', 'free=%d done=%d coffre=%d' % (free, flag(done + 1), flag(0x2c)), texts, ' | '.join(log), flush=True)
    return 0 if ok else 1

if ONE:
    faulthandler.dump_traceback_later(100, exit=True)
    k = one(ONE); sys.stdout.flush(); os._exit(k)

def launch(n):
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), rom], env=dict(os.environ, ZOC_FARORE=n, PYTHONIOENCODING='utf-8'), capture_output=True, encoding='utf-8', errors='replace', timeout=110)
        return n, p.returncode, p.stdout.strip() or p.stderr.strip()[-600:]
    except subprocess.TimeoutExpired:
        return n, 1, 'émulateur figé'
bad = 0
with ThreadPoolExecutor(8) as pool:
    for n, c, o in pool.map(launch, [c for c in CASES if only in c]):
        bad += bool(c); print(o if o.startswith(n) else n + ' ANOMALIE : ' + o, flush=True)
print(bad, 'anomalie(s)'); sys.exit(bool(bad))
