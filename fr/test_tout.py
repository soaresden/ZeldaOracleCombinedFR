"""Lance tous les tests fr/test_*.py (sauf ceux qui demandent un autre émulateur) sur les copies de test de la ROM, une par
langue (out/zoc-<langue>.gbc, voir build_all.sh), plusieurs à la fois.

Usage : python fr/test_tout.py [dossier des ROMs, défaut out] [langues, défaut en,fr,de,it,es] [filtre]
Les résultats complets : <dossier>/tests/<test>-<langue>.txt. Code de retour 1 s'il y a des anomalies.
"""
import glob
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
folder = os.path.abspath(args[0]) if args else os.path.join(ROOT, 'out')
langs = (args[1] if len(args) > 1 else 'en,fr,de,it,es').split(',')
only = args[2] if len(args) > 2 else ''
SKIP = {'test_tout', 'test_hud_bgb', 'test_settings', 'test_tight_text'}
names = [n for n in (os.path.basename(p)[:-3] for p in sorted(glob.glob(os.path.join(ROOT, 'fr', 'test_*.py')))) if n not in SKIP]
logs = os.path.join(folder, 'tests')
os.makedirs(logs, exist_ok=True)


def run(job):
    name, lang = job
    t = time.time()
    try:
        p = subprocess.run([sys.executable, os.path.join(ROOT, 'fr', name + '.py'), os.path.join(folder, 'zoc-%s.gbc' % lang)],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900, cwd=ROOT,
                           env=dict(os.environ, PYTHONIOENCODING='utf-8'))
        out, code = p.stdout.decode('utf-8', 'replace'), p.returncode
    except subprocess.TimeoutExpired as e:
        out, code = (e.stdout or b'').decode('utf-8', 'replace') + '\nTEMPS DÉPASSÉ', 99
    open(os.path.join(logs, '%s-%s.txt' % job), 'w', encoding='utf-8').write(out)
    bad = code != 0 or re.search(r'Traceback|(?<!0 )ANOMALIE', out)
    print('%-9s %-22s %s  %3d s' % ('ANOMALIE' if bad else 'ok', name, lang, time.time() - t), flush=True)
    return bool(bad)


with ThreadPoolExecutor(4) as pool:
    bad = sum(pool.map(run, [(n, l) for n in names if only in n for l in langs]))
print('%d anomalie(s)' % bad)
sys.exit(bad > 0)
