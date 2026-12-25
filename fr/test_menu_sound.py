"""Son des menus de fichiers : pas de note qui traîne quand on crée, copie ou
efface une partie (GitHub, issue #3). Pendant ces opérations la ROM passe sur
l'autre jeu, et l'interruption du son y lisait n'importe quoi.
Le compteur d'attente d'un canal d'effet ne doit jamais partir dans les tours,
et le son doit être rétabli ensuite.

Usage : python fr/test_menu_sound.py [rom]      (code de retour 1 s'il y a des anomalies)
"""
import faulthandler, io, os, sys
from pyboy import PyBoy
faulthandler.dump_traceback_later(60, exit=True)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rom = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-fr.gbc')
STEPS = (('titre', 'start'), ('choix des parties', 'start'), ('partie vide', 'a'), ('nouvelle partie', 'a'),
         ('lettre', 'a'), ('vers OK', 'start'), ('nom validé', 'a'))
AFTER = (('vitesse du texte', 'a'),)
problems = 0
pb = PyBoy(rom, window='null', cgb=True, sound_emulated=True, sound_volume=0, ram_file=io.BytesIO(b'\0' * 0x20000))
pb.set_emulation_speed(0)
m = pb.memory
pb.tick(900, False)
for name, button in STEPS + AFTER:
    pb.button(button, 4)
    worst = 0
    for _ in range(300):
        pb.tick(1, False)
        # wChannelWaitCounters + 2, 3, 5 : canaux des effets sonores
        worst = max([worst] + [m[0xc075 + c] for c in (2, 3, 5) if m[0xc06d + c]])
    ok = worst < 0x40 and m[0xffff] & 4
    problems += not ok
    print('%-20s %s  attente la plus longue %02x, minuterie du son %s' % (
        name, 'ok' if ok else 'ANOMALIE', worst, 'active' if m[0xffff] & 4 else 'COUPÉE'), flush=True)
print('\n%d anomalie(s)' % problems)
sys.stdout.flush()
os._exit(1 if problems else 0)
