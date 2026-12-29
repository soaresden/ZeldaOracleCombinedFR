"""Petites lettres et petits nombres autour de la carte et dans la liste des terres meubles
(code/crossworldGashaMenu.s) :
oracles-disasm/gfx/common/gfx_fr_gasha_font.bin, 1 bit par point, 8 octets par tuile.

  $00-$0f  lettres A à P (colonnes de la carte)
  $10-$38  nombres 0 à 40 (lignes de la carte, ennemis battus), deux chiffres par tuile
  $39      tiret (terre meuble pas encore découverte)
  $3a      vide

Usage : python fr/make_gasha_font.py
"""
import os

LETTERS = '''
.###. ####. .###. ####. ##### ##### .###. #...# .###. ..### #...# #.... #...# #...# .###. ####.
#...# #...# #...# #...# #.... #.... #...# #...# ..#.. ...#. #..#. #.... ##.## ##..# #...# #...#
#...# #...# #.... #...# #.... #.... #.... #...# ..#.. ...#. #.#.. #.... #.#.# #.#.# #...# #...#
##### ####. #.... #...# ####. ####. #.### ##### ..#.. ...#. ##... #.... #.#.# #..## #...# ####.
#...# #...# #.... #...# #.... #.... #...# #...# ..#.. ...#. #.#.. #.... #...# #...# #...# #....
#...# #...# #...# #...# #.... #.... #...# #...# ..#.. #..#. #..#. #.... #...# #...# #...# #....
#...# ####. .###. ####. ##### #.... .###. #...# .###. .##.. #...# ##### #...# #...# .###. #....
'''
DIGITS = '''
### .#. ### ### #.# ### ### ### ### ###
#.# ##. ..# ..# #.# #.. #.. ..# #.# #.#
#.# .#. ..# ..# #.# #.. #.. ..# #.# #.#
#.# .#. ### ### ### ### ### .#. ### ###
#.# .#. #.. ..# ..# ..# #.# .#. #.# ..#
#.# .#. #.. ..# ..# ..# #.# .#. #.# ..#
### ### ### ### ..# ### ### .#. ### ###
'''


def glyphs(text):
    rows = [line.split() for line in text.strip().splitlines()]
    return list(zip(*rows))


def tile(rows):
    return bytes(int(r.ljust(8, '.').replace('#', '1').replace('.', '0'), 2) for r in rows) + b'\0'


letters, digits = glyphs(LETTERS), glyphs(DIGITS)
pair = lambda a, b: tile([x + '.' + y for x, y in zip(digits[a], digits[b])])
out = b''.join(tile(['.' + r for r in g]) for g in letters)
out += b''.join(tile(digits[n]) if n < 10 else pair(n // 10, n % 10) for n in range(41))
out += tile(['.....', '.....', '.....', '.###.', '.....', '.....', '.....']) + bytes(8)
assert len(letters) == 16 and len(digits) == 10 and len(out) == 0x3b * 8
path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'oracles-disasm', 'gfx', 'common', 'gfx_fr_gasha_font.bin')
open(path, 'wb').write(out)
