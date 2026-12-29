"""Compare normal and tight dialogue on MBC3 with the same language's full game.

Run python fr/test_tight_text.py [lang] after building out/zoc-<lang>.gbc and
out/zoc-mbc3-<lang>.gbc. ZOC_SYMS overrides out/syms/mbc3-<lang>.
"""
import argparse
import os
from pathlib import Path

import test_items as T

OUT = Path(T.ROOT) / 'out'

# Gale Seeds, trade icons, game-specific NPC, Vasu's jump to his long explanation,
# three-way menu, Farore's nested text with player name and a yes/no prompt.
TEXTS = (0x002C, 0x005C, 0x1001, 0x3000, 0x3003, 0x5502)


class Dialogues(T.Runner):
    def __init__(self, game, path, built_bank):
        self.syms = T.load_syms(game)
        # File objects keep PyBoy away from any .ram or .rtc beside the ROM.
        with path.open('rb') as rom:
            bank = rom.read(0x4000)
            # Relocate the two fixed-bank routines, not the WRAM symbols. Skip
            # the absolute JP to swapGame at the start of _mainLoop_nextThread.
            for name, skip, size in (('_mainLoop_nextThread', 7, 9), ('showText', 0, 30)):
                start = self.addr(name) + skip
                marker = built_bank[start:start + size]
                assert bank.count(marker) == 1, f'{path.name}: cannot locate {name}'
                self.syms[name] = (0, bank.index(marker) - skip)
            rom.seek(0)
            self.pb = T.PyBoy(rom, window='null', cgb=True, sound_emulated=True, sound_volume=0)
        self.pb.set_emulation_speed(0)

    def boot(self, game):
        self.run(T.NEW_GAME[game])
        m = self.pb.memory
        assert m[self.addr('wCurrentGame')] == int(game == 'seasons'), f'wrong game: {game}'
        for _ in range(150):
            if m[self.addr('wTextIsActive')]:
                self.run('pa,w20')
            elif m[self.addr('wDisabledObjects')]:
                self.run('w20')
            else:
                # In Seasons the menu remains locked in the starting caravan
                # area even though Link is free to walk and talk.
                x = m[0xd00d]
                self.run('pright,w8')
                if m[0xd00d] != x and not m[self.addr('wTextIsActive')]:
                    m[self.addr('wTextSpeed')] = 4
                    return
        raise AssertionError(f'{game}: intro did not finish')

    def pages(self, index, tight, label):
        pb, m = self.pb, self.pb.memory
        m[0, 0x3FEF] = tight  # emulated ROM override only, read at each textbox init
        # Runner.call supplies C but not B. Set the group after showText's ld l,0.
        def set_group(group):
            pb.register_file.B = group

        hook = self.addr('showText') + 2
        pb.hook_register(0, hook, set_group, index >> 8)
        try:
            self.call('showText', c=index & 255)
        finally:
            pb.hook_deregister(0, hook)
        assert m[self.addr('wTextIndexH_backup')] == (index >> 8) + 4, f'{label}: wrong group'

        pages = []
        # Allow for Vasu's longer translations, including his jump to TX_303a.
        for _ in range(1600):
            pb.tick(4, False)
            if not m[self.addr('wTextIsActive')]:
                assert pages, f'{label}: textbox never opened'
                return pages
            mode = m[self.addr('wTextDisplayMode')]
            state, flags = m[7, 0xD0C0:0xD0C2]
            col = m[7, 0xD0D0]
            # Standard next page, final page, prompt, or a mid-text \\stop.
            # The stop flag is set while composing the line, before revealing it.
            stop = (state in (2, 4, 10) and flags & 2 and
                    (col == 16 or (col < 16 and not m[7, 0xD400 + col])))
            if not ((mode == 0 and (state == 5 or (state == 15 and not flags & 8) or stop))
                    or (mode == 1 and state == 2)):
                continue
            pb.tick(2, False)  # let the queued map and cursor DMA reach VRAM
            assert m[7, 0xD0F3] == tight, f'{label}: wrong lettering mode'
            page = snapshot(m, mode, state)
            if mode == 1:
                page['options'] = bytes(m[7, 0xD0E0:0xD0E8])
                self.run('pright')
                page['cursor'] = snapshot(m, mode, state)['tiles']
                assert page['cursor'] != page['tiles'], f'{label}: cursor did not move'
            pages.append(page)
            pb.button('a', 2)
        raise AssertionError(f'{label}: stuck after {len(pages)} pages, mode={mode} state={state:02x}')


def snapshot(m, mode, state):
    # w7TextboxMap / w7TextboxAttributes wrap horizontally. Compare only the
    # 16x4 glyph area, not the saved background or the blinking arrow below it.
    x = m[7, 0xD0CC] + 2
    cells = [32 * row + ((x + col) & 31) for row in range(4) for col in range(16)]
    tiles = bytes(m[7, 0xD000 + i] for i in cells)
    attrs = bytes(m[7, 0xD100 + i] for i in cells)
    # w7TextGfxBuffer is reused per line; VRAM retains both lines. Ignore old
    # glyphs behind unmapped tiles, notably on a one-line final page.
    gfx = bytes(m[0, 0x9400:0x9800])
    offsets = ((tile - 0x40) * 16 for tile in tiles if 0x40 <= tile < 0x80)
    pixels = b''.join(gfx[i:i + 16] for i in offsets)
    return {'state': bytes((mode, state)), 'tiles': tiles, 'attributes': attrs,
            'pixels': pixels, 'w7TextGfxBuffer': bytes(m[7, 0xD200:0xD400])}


def compare(expected, actual, label):
    assert len(expected) == len(actual), f'{label}: expected {len(expected)} pages, got {len(actual)}'
    for n, (ref, got) in enumerate(zip(expected, actual), 1):
        for field, data in ref.items():
            if data != got[field]:
                offset = next(i for i, (a, b) in enumerate(zip(data, got[field])) if a != b)
                raise AssertionError(f'{label} page {n} {field}+{offset:#x}: '
                                     f'expected {data[offset]:02x}, got {got[field][offset]:02x}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lang', nargs='?', default='en', choices=('en', 'fr', 'de', 'it', 'es'))
    lang = parser.parse_args().lang
    mbc3 = OUT / f'zoc-mbc3-{lang}.gbc'
    reference = OUT / f'zoc-{lang}.gbc'
    T.ROM = str(mbc3)
    os.environ.setdefault('ZOC_SYMS', str(OUT / 'syms' / f'mbc3-{lang}'))

    with mbc3.open('rb') as rom:
        built_bank = rom.read(0x4000)
    for game in ('ages', 'seasons'):
        # Last dialogue in each game's text stream: a guard or Farore.
        texts = (*TEXTS, 0x5915 if game == 'ages' else 0x551C)
        expected = {}
        for path in (reference, mbc3):
            runner = Dialogues(game, path, built_bank)
            try:
                runner.boot(game)
                for tight in (0, 1):
                    total = 0
                    for index in texts:
                        label = f'{path.name} {game} tight={tight} TX_{index:04x}'
                        pages = runner.pages(index, tight, label)
                        if path == reference:
                            assert any(len(set(p['pixels'])) > 1 for p in pages), f'{label}: no glyphs'
                            if index in (0x3003, 0x5502):
                                assert 'options' in pages[-1], f'{label}: missing prompt'
                            expected[tight, index] = pages
                        else:
                            compare(expected[tight, index], pages, label)
                        total += len(pages)
                    print(f'{path.name} {game} tight={tight}: {len(texts)} dialogues, {total} pages', flush=True)
            finally:
                runner.pb.stop(save=False)
        normal, tight_pages = expected[0, 0x3000], expected[1, 0x3000]
        # Translated lines may reflow without saving a whole page.
        if lang == 'en':
            assert len(normal) > len(tight_pages), f'{game}: no Vasu reflow'
        else:
            assert len(normal) != len(tight_pages) or any(
                a['pixels'] != b['pixels'] for a, b in zip(normal, tight_pages)
            ), f'{lang} {game}: identical Vasu layouts'
    print('Matched all dialogue pages, palettes, and transitions.')


if __name__ == '__main__':
    main()
