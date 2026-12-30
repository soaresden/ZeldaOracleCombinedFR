"""Prépare les 5 langues pour la ROM unique (8 Mo).

L'anglais va à la place habituelle du désassemblage (text/<jeu>/text.yaml, precompressed/...) ;
les autres langues vont dans oracles-disasm/lang/<langue>/ :
    text/<jeu>.yaml                 les textes
    gfx/<common|ages|seasons>/      les images qui changent d'une langue à l'autre
    crossworldSecretNames.s, crossworldCompletionData.s   les listes des menus
La liste des images est la même pour toutes (data/<jeu>/gfxHeaders.s : m_GfxHeaderLang).

Usage : python fr/make_langs.py            (depuis la racine du dépôt)
        python fr/make_langs.py --une=de   une seule langue, à la place habituelle (version 2 Mo)
"""
import glob
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISASM = os.path.join(ROOT, 'oracles-disasm')
GFX = os.path.join(DISASM, 'precompressed', 'gfx_compressible')
OUT = os.path.join(DISASM, 'lang')
OTHERS = ['fr', 'de', 'it', 'es']       # dans l'ordre des ROMs Europe, après l'anglais
SCRIPTS = ['make_fr_text', 'import_fr_gfx', 'patch_newgame_menu', 'make_progress_title', 'make_secret_names', 'make_completion']
NAMES = ['crossworldSecretNames.s', 'crossworldCompletionData.s']


def run(script, code):
    subprocess.run([sys.executable, os.path.join(ROOT, 'fr', script + '.py'), '--lang=' + code], cwd=ROOT,
                   check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING='utf-8'))


def generate(code):
    for script in SCRIPTS:
        run(script, code)


def pictures():
    return {os.path.relpath(p, GFX).replace(os.sep, '/'): open(p, 'rb').read()
            for p in glob.glob(os.path.join(GFX, '**', '*.cmp'), recursive=True)}


def main():
    one = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--une=')), None)
    # La page « Options » : le titre de la version 2 Mo est dans sa langue
    run('make_settings', one or 'en')
    if one:
        return generate(one)
    shutil.rmtree(OUT, ignore_errors=True)
    found = {}
    for code in OTHERS + ['en']:        # l'anglais en dernier : il reste en place
        generate(code)
        found[code] = pictures()
        if code == 'en':
            continue
        folder = os.path.join(OUT, code)
        os.makedirs(os.path.join(folder, 'text'))
        for game in ('ages', 'seasons'):
            shutil.copyfile(os.path.join(DISASM, 'text', game, 'text.yaml'), os.path.join(folder, 'text', game + '.yaml'))
        for name in NAMES:
            shutil.copyfile(os.path.join(DISASM, 'code', name), os.path.join(folder, name))
    changing = [n for n in found['en'] if len({found[c][n] for c in found}) > 1]
    for code in OTHERS:
        for name in changing:
            path = os.path.join(OUT, code, 'gfx', name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'wb').write(found[code][name])
    # Les images de langue doivent toutes passer par m_GfxHeaderLang, et aucune autre
    for game in ('ages', 'seasons'):
        text = open(os.path.join(DISASM, 'data', game, 'gfxHeaders.s')).read()
        used = set(re.findall(r'm_GfxHeaderLang (\w+)', text))
        want = {os.path.basename(n)[:-4] for n in changing if n.split('/')[0] in ('common', game)}
        want = {n for n in want if re.search(r'm_GfxHeader\w* %s\b' % n, text)}
        if used != want:
            sys.exit('%s/gfxHeaders.s : images de langue à revoir : %s' % (game, sorted(used ^ want)))
    print('%d langues, %d images par langue' % (len(OTHERS) + 1, len(changing)))


main()
