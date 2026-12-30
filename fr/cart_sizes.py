"""Place prise par le jeu, pour la cartouche dessinée sur la page web (docs/patches/cart.json).

Compte les banques de 16 Ko : une banque identique dans les deux jeux ne compte qu'une fois,
comme dans la version 2 Mo (oracles-disasm/tools/build/packCart2MiB.py).
  game  : les deux jeux, hors textes
  text  : les textes. 8 Mo : des 5 langues, avec leurs images et leurs menus ; 2 Mo : de la langue choisie
  tight : les « Lettres resserrées » : textes recoupés

Usage : python fr/cart_sizes.py    après build_all.sh et les 5 versions 2 Mo (avec leurs .map)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISASM = os.path.join(ROOT, 'oracles-disasm')
BANK = 0x4000
TEXT, TIGHT = range(0x43, 0x5f), range(0x5f, 0x70)      # anglais (8 Mo), ou la langue de la ROM (2 Mo)
MENUS, OTHERS, PICTURES = range(0x71, 0x76), 0x80, range(0xe0, 0x100)   # voir oracles-disasm/tools/build/langData.py
LANGS = ('en', 'fr', 'de', 'it', 'es')


def banks(path):
    data = open(path, 'rb').read()
    return [data[i:i + BANK] for i in range(0, len(data), BANK)]


def count(rom, wanted):
    """Nombre de banques différentes et non vides, dans les deux jeux."""
    return len({b for i, b in enumerate(rom) if (i & 0xff) in wanted and b.strip(b'\0') and b.strip(b'\xff')})


def languages():
    """Banques des autres langues : leurs textes, puis les mêmes resserrés, chacun dans des banques à lui."""
    text, tight, bank = set(MENUS) | set(PICTURES) | set(TEXT), set(TIGHT), OTHERS
    folder = next(d for d in ('build_ages_v', 'build_ages_e') if os.path.isdir(os.path.join(DISASM, d, 'lang')))
    for lang in LANGS[1:]:
        for name, banks_ in ((lang, text), (lang + '_tight', tight)):
            size = os.path.getsize(os.path.join(DISASM, folder, 'lang', name + '.bin'))
            banks_ |= set(range(bank, bank + -(-size // BANK)))
            bank += -(-size // BANK)
    return text, tight


def main():
    out = {'bank': BANK, 'game': {}, 'mbc3': {}}
    rom = banks(os.path.join(ROOT, 'out', 'zoc.gbc'))
    text, tight = languages()
    s = out['game'] = {'game': count(rom, set(range(0x100)) - text - tight), 'text': count(rom, text),
                       'tight': count(rom, tight)}
    print('8 Mo : jeux %d + 5 langues %d = %.2f Mo, lettres resserrées +%.2f Mo' % (
        s['game'], s['text'], (s['game'] + s['text']) / 64, s['tight'] / 64))
    for lang in LANGS:
        small = os.path.join(ROOT, 'out', 'zoc-mbc3-%s.gbc' % lang)
        if os.path.getsize(small) != 2 * 1024 * 1024:
            raise ValueError('%s: expected a 2 MiB ROM' % small)
        # Both layouts share text banks. Fragments in game banks take no extra banks.
        with open(small + '.map', encoding='ascii') as f:
            text = {dest for _, src, dest in map(str.split, f) if int(src, 16) in TEXT}
        out['mbc3'][lang] = {'game': 128 - len(text), 'text': len(text), 'tight': 0}
    with open(os.path.join(ROOT, 'docs', 'patches', 'cart.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=2)
        f.write('\n')


if __name__ == '__main__':
    main()
