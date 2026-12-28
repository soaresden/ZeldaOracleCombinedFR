"""Patch BPS de la carte flash 2 Mo MBC3 pour la page web.

Source = ROM Ages Europe + ROM Seasons Europe mises bout à bout, cible =
out/zoc-mbc3-<langue>.gbc (sortie de oracles-disasm/tools/misc/build_mbc3.sh).
Écrit docs/patches/mbc3-<langue>.bps et complète docs/patches/manifest.json.

Usage : python fr/make_mbc3_patches.py [en]
"""
import json
import os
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


def main(langs):
    roms = {g: open(os.path.join(ROOT, n), 'rb').read() for g, n in EU.items()}
    source = roms['ages'] + roms['seasons']
    os.makedirs(os.path.join(DOCS, 'patches'), exist_ok=True)
    manifest_path = os.path.join(DOCS, 'patches', 'manifest.json')
    manifest = json.load(open(manifest_path, encoding='utf-8')) if os.path.exists(manifest_path) else {}
    manifest['source'] = {g: {'size': len(r), 'crc32': crc(r), 'file': EU[g]} for g, r in roms.items()}
    manifest.setdefault('mbc3', {})
    for lang in langs:
        target = open(os.path.join(ROOT, 'out', 'zoc-mbc3-%s.gbc' % lang), 'rb').read()
        patch = bps.encode(source, target)
        assert bps.decode(source, patch) == target
        with open(os.path.join(DOCS, 'patches', 'mbc3-%s.bps' % lang), 'wb') as f:
            f.write(patch)
        manifest['mbc3'][lang] = {'file': 'patches/mbc3-%s.bps' % lang, 'size': len(patch),
                                   'targetCrc32': crc(target)}
        print('%s (MBC3 2 MiB) : %d Ko' % (lang, len(patch) // 1024))
    with open(manifest_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main(sys.argv[1:] or ['en'])
