"""Patch BPS de la page web : source = ROM Ages Europe + ROM Seasons Europe mises
bout à bout, cible = out/zoc.gbc (les 5 langues). Écrit docs/patches/zoc.bps,
docs/patches/manifest.json et copie fr/options.json dans docs/.

Les applis Android d'avant la 2.4 cherchent un patch par langue : docs/patches/<langue>.bps
est donc le même fichier, cinq fois (git ne le garde qu'une fois).

Usage : python fr/make_patches.py
"""
import json
import os
import shutil
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bps  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EU = {
    'ages': 'Legend of Zelda, The - Oracle of Ages (Europe) (En,Fr,De,Es,It).gbc',
    'seasons': 'Legend of Zelda, The - Oracle of Seasons (Europe) (En,Fr,De,Es,It).gbc',
}
DOCS = os.path.join(ROOT, 'docs')


def crc(data):
    return '%08x' % (zlib.crc32(data) & 0xffffffff)


def main():
    roms = {g: open(os.path.join(ROOT, n), 'rb').read() for g, n in EU.items()}
    source = roms['ages'] + roms['seasons']
    os.makedirs(os.path.join(DOCS, 'patches'), exist_ok=True)
    manifest_path = os.path.join(DOCS, 'patches', 'manifest.json')
    manifest = json.load(open(manifest_path, encoding='utf-8')) if os.path.exists(manifest_path) else {}
    # la version (fichier VERSION, à changer à chaque publication) : l'appli Android y voit les mises à jour
    version = open(os.path.join(DOCS, '..', 'VERSION'), encoding='utf-8').read().strip()
    manifest = dict({'version': version}, **{k: v for k, v in manifest.items() if k != 'version'})
    manifest['source'] = {g: {'size': len(r), 'crc32': crc(r), 'file': EU[g]} for g, r in roms.items()}
    target = open(os.path.join(ROOT, 'out', 'zoc.gbc'), 'rb').read()
    patch = bps.encode(source, target)
    assert bps.decode(source, patch) == target
    manifest['patches'] = {}
    for name in ('zoc', 'en', 'fr', 'de', 'it', 'es'):
        with open(os.path.join(DOCS, 'patches', '%s.bps' % name), 'wb') as f:
            f.write(patch)
        entry = {'file': 'patches/%s.bps' % name, 'size': len(patch), 'targetCrc32': crc(target)}
        if name == 'zoc':
            manifest['game'] = entry
        else:
            manifest['patches'][name] = entry
    order = ('version', 'source', 'game', 'patches', 'mbc3')
    manifest = {k: manifest[k] for k in order if k in manifest}
    print('zoc.bps : %d Ko' % (len(patch) // 1024))
    with open(manifest_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write('\n')
    shutil.copyfile(os.path.join(ROOT, 'fr', 'options.json'), os.path.join(DOCS, 'options.json'))


main()
