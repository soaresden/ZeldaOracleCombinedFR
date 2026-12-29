"""Place prise par le jeu, pour la cartouche dessinée sur la page web (docs/patches/cart.json).

Compte les banques de 16 Ko : une banque identique dans les deux jeux ne compte qu'une fois,
comme dans la version 2 Mo (oracles-disasm/tools/build/packCart2MiB.py).
  game  : les deux jeux, hors banques de texte
  text  : les textes de la langue (banques $43 à $5e)
  tight : les « Lettres resserrées » : police et textes recoupés (à partir de la banque $5f)

Usage : python fr/cart_sizes.py    après build_all.sh et les 5 versions 2 Mo (avec leurs .map)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = 0x4000
TEXT, TIGHT = range(0x43, 0x5f), range(0x5f, 0x70)


def banks(path):
    data = open(path, 'rb').read()
    return [data[i:i + BANK] for i in range(0, len(data), BANK)]


def count(rom, wanted):
    """Nombre de banques différentes et non vides, dans les deux jeux."""
    return len({b for i, b in enumerate(rom) if (i & 0xff) in wanted and b.strip(b'\0') and b.strip(b'\xff')})


def main():
    out = {'bank': BANK, 'sizes': {}, 'mbc3': {}}
    for lang in ('en', 'fr', 'de', 'it', 'es'):
        small = os.path.join(ROOT, 'out', 'zoc-mbc3-%s.gbc' % lang)
        if os.path.getsize(small) != 2 * 1024 * 1024:
            raise ValueError('%s: expected a 2 MiB ROM' % small)
        # Both layouts share text banks. Fragments in game banks take no extra banks.
        with open(small + '.map', encoding='ascii') as f:
            text = {dest for _, src, dest in map(str.split, f) if int(src, 16) in TEXT}
        out['mbc3'][lang] = {'game': 128 - len(text), 'text': len(text), 'tight': 0}

        rom = banks(os.path.join(ROOT, 'out', 'zoc-%s.gbc' % lang))
        normal = count(rom, TEXT)
        # The 8 MiB meter uses the original English layout as its common baseline.
        if lang == 'en':
            game = 128 - normal
        s = out['sizes'][lang] = {'game': game, 'text': normal, 'tight': count(rom, TIGHT)}
        print('%s : jeux %d + textes %d = %.2f Mo, lettres resserrées +%.2f Mo' % (
            lang, s['game'], s['text'], (s['game'] + s['text']) / 64, s['tight'] / 64))
    with open(os.path.join(ROOT, 'docs', 'patches', 'cart.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main()
