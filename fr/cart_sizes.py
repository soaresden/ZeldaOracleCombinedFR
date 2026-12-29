"""Place prise par le jeu, pour la cartouche dessinée sur la page web (docs/patches/cart.json).

Compte les banques de 16 Ko : une banque identique dans les deux jeux ne compte qu'une fois,
comme dans la version 2 Mo (oracles-disasm/tools/build/packCart2MiB.py).
  game  : les deux jeux, sans leurs textes (mesuré sur la version 2 Mo, en anglais)
  text  : les textes de la langue (banques $43 à $5e)
  tight : les « Lettres resserrées » : police et textes recoupés (à partir de la banque $5f)

Usage : python fr/cart_sizes.py [rom 2 Mo]    après build_all.sh et la version 2 Mo (avec son .map)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = 0x4000
TEXT, TIGHT = range(0x43, 0x5f), range(0x5f, 0x70)


def banks(path):
    data = open(path, 'rb').read()
    return [data[i:i + BANK] for i in range(0, len(data), BANK)]


def count(rom, wanted):
    """Nombre de banques différentes et non vides, dans les deux jeux."""
    return len({b for i, b in enumerate(rom) if (i & 0xff) in wanted and b.strip(b'\0') and b.strip(b'\xff')})


def main(small):
    out = {'bank': BANK, 'sizes': {}}
    whole = sum(1 for b in banks(small) if b.strip(b'\0') and b.strip(b'\xff'))
    # Sur MBC3, les deux mises en page partagent les mêmes banques de texte.
    with open(small + '.map', encoding='ascii') as f:
        text = {dest for _, src, dest in map(str.split, f) if int(src, 16) in TEXT}
    out['mbc3'] = {'en': {'game': whole - len(text), 'text': len(text), 'tight': 0}}
    game = whole - count(banks(os.path.join(ROOT, 'out', 'zoc-en.gbc')), TEXT)
    for lang in ('en', 'fr', 'de', 'it', 'es'):
        rom = banks(os.path.join(ROOT, 'out', 'zoc-%s.gbc' % lang))
        s = out['sizes'][lang] = {'game': game, 'text': count(rom, TEXT), 'tight': count(rom, TIGHT)}
        print('%s : jeux %d + textes %d = %.2f Mo, lettres resserrées +%.2f Mo' % (
            lang, s['game'], s['text'], (s['game'] + s['text']) / 64, s['tight'] / 64))
    with open(os.path.join(ROOT, 'docs', 'patches', 'cart.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'zoc-mbc3-en.gbc'))
