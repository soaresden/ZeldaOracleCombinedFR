"""Captures d'aperçu de la page web : pour chaque option, l'écran du jeu avec
l'option activée et désactivée (docs/previews/<option>_<on|off>[_<langue>].png).
Les écrans avec du texte sont faits dans chaque langue.

Joue les ROMs out/zoc-<langue>.gbc dans PyBoy (pip install pyboy), en forçant
l'octet de l'option à 1 ou 0. Il faut le son émulé, sinon le jeu boucle sur un
registre audio après le logo Capcom.

Les aperçus sans texte de no_beep, hold_swim, short_scenes, soft_soil,
three_rings, ring_attacks, goron_tree et bombchus ont été pris dans des parties
avancées : ils ne sont pas refaits ici.

Usage : python fr/make_previews.py [en fr de it es]
"""
import json
import os
import re
import sys

from PIL import Image
from pyboy import PyBoy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs', 'previews')
OPTIONS = {o['id']: int(o['offset'], 16) for o in
           json.load(open(os.path.join(ROOT, 'fr', 'options.json'), encoding='utf-8'))['options']}
SYMS = {}
for line in open(os.path.join(ROOT, 'oracles-disasm', 'ages.sym')):
    m = re.match(r'([0-9a-f]{2}):([0-9a-f]{4}) (\S+)', line)
    if m:
        SYMS[m.group(3)] = int(m.group(2), 16)

# Séquences de boutons (voir les tests de la session) : wN = attendre N images,
# pX = appuyer sur X, hX:N = maintenir X pendant N images, mADDR=V / oADDR=V = poke.
BOOT = 'w1300,pstart,w150'
NEW_AGES = BOOT + ',pstart,w150,pa,w60,pa,w60,pa,w20,pa,w20,pstart,w30,pa,w90,pa,w60,pa,w200' + ',pa,w50' * 30
# Bibliothèque de Farore (5:cf), devant la porte vers l'autre jeu
TO_FARORE = 'mcc47=85,mcc48=cf,mcc49=01,mcc4a=85,mcc4b=03,w250,md00d=58,w5'
TO_VASU = ('oc6d1=04,oc758=10,mcbca=00,mcc02=00,w30,pselect,w120,mcbb6=58,w10,pa,w90,pa,w40,pa,w300')
MAP_ON_VASU = 'oc6d1=04,oc758=10,mcbca=00,mcc02=00,w30,pselect,w120,mcbb6=58,w10,pa,w200'
# Ages fini (FINISHEDGAME) et code de Troy commencé dans la sauvegarde Seasons
# (SRAM banque 0) : un marqueur sur la case de Troy (0:1d)
# Raccourci Vasu détourné vers Lynna dans le passé (case $58), devant la porte
# de la boutique Advance, puis on monte dans la porte
TO_GBA_SHOP = ('oc6d1=04,oc758=10,mcbca=00,mcc02=00,w30,pselect,w120,mcbb6=58,w10,pa,w90,pa,w40,pa,'
               'w3,mcc47=81,mcc48=58,mcc4a=45,w300,hup:40,w150')
# Entrée de la grotte du héros (0:48), fermée dans la première aventure
TO_HEROS_CAVE = 'mcc47=80,mcc48=48,mcc49=01,mcc4a=45,mcc4b=03,w250'
# Épée et bouclier équipés (icônes A/B de la barre)
EQUIP = 'mc684=01,mc685=05,mc6af=01,mc6b2=01,oc69a=22,mcbe9=ff,w30'
# Ages fini, 3 échanges à des étapes différentes (fini, Farore, récompense),
# menu Start page 3 avec le curseur sur le sablier
TO_TRACKER = ('oc6d1=04,oc6d2=10,m4000=00,oa676=70,oa677=40,m4000=01,oc6dd=c0,'
              'mcbca=00,mcc02=00,w10,pstart,w60,pselect,w60,pselect,w60,pright,w10')
# Carte avec les quarts de cœur pas encore pris (cœurs clignotants)
MAP_HEARTS = 'oc6d1=04,mcbca=00,mcc02=00,w30,pselect,w150'
# Une partie un peu avancée (quarts, réceptacle, essence, bagues, objet d'échange),
# menu Start page 3, A sur les quarts de cœur
TO_COMPLETION = ('oc6d1=04,oc70d=20,oc78b=20,oc913=20,oc6bf=01,oc616=0b,mc6c0=02,oc6a2=02,'
                 'mcbca=00,mcc02=00,w10,pstart,w60,pselect,w60,pselect,w60,pright,w10,pdown,w20,pa,w150')
# Entrée d'un donjon (4:24), et salle du portail des boss (4:04)
TO_DUNGEON = 'mcc47=84,mcc48=24,mcc49=01,mcc4a=75,mcc4b=03,w250'
TO_PORTAL = 'hup:24'
TO_BOSS_CAVE = 'mcc47=84,mcc48=04,mcc49=01,mcc4a=63,mcc4b=03,w250'
MAP_REWARD ='oc6d1=04,oc6d2=10,m4000=00,oa676=40,m4000=01,mcbca=00,mcc02=00,w30,pselect,w90'


class Game:
    def __init__(self, rom_path, opts):
        rom = bytearray(open(rom_path, 'rb').read())
        for opt, on in opts.items():
            rom[OPTIONS[opt]] = int(on)
        tmp = os.path.join(ROOT, 'out', 'preview_tmp_%d.gbc' % os.getpid())
        open(tmp, 'wb').write(rom)
        self.pb = PyBoy(tmp, window='null', cgb=True, sound_emulated=True, sound_volume=0)
        self.pb.set_emulation_speed(0)
        self.last = None

    def run(self, steps):
        pb = self.pb
        for step in steps.split(','):
            if not step:
                continue
            if step[0] == 'w':
                pb.tick(int(step[1:]), False)
            elif step[0] == 'p':
                pb.button(step[1:], 4)
                pb.tick(12, False)
            elif step[0] == 'h':
                b, n = step[1:].split(':')
                pb.button_press(b)
                pb.tick(int(n), False)
                pb.button_release(b)
                pb.tick(2, False)
            elif step[0] in 'mo':
                a, v = step[1:].split('=')
                a, v = int(a, 16), int(v, 16)
                pb.memory[a] = v if step[0] == 'm' else pb.memory[a] | v
        return self

    def shot(self, name):
        self.pb.tick(1, True)
        im = (self.last or self.pb.screen.image.convert('RGB')).resize((320, 288), Image.NEAREST)
        im.save(os.path.join(OUT, name + '.png'), optimize=True)
        print(name)
        return self

    def wait_blink(self):
        # Cœurs de la carte : attendre la moitié du clignotement où ils sont affichés
        for _ in range(40):
            self.pb.tick(1, False)
            if self.pb.memory[SYMS['wFrameCounter']] & 0x10:
                break
        self.pb.tick(2, False)
        return self

    def wait_title_press_start(self):
        # « PRESS START » clignote : attendre qu'il soit affiché
        for _ in range(64):
            self.pb.tick(1, False)
            if not self.pb.memory[0xcbb3] & 0x20:
                break
        return self

    def open_secret_menu(self):
        """Ouvre l'écran de saisie d'un code (comme un personnage qui en demande un)."""
        return self.call('openSecretInputMenu', a=0x85)

    def last_page(self):
        """Fait défiler le texte affiché et garde l'image de sa dernière page."""
        self.run('w200')
        while self.pb.memory[SYMS['wTextIsActive']]:
            self.pb.tick(1, True)
            self.last = self.pb.screen.image.convert('RGB')
            self.run('pa,w200')
        return self

    def text(self, index):
        """Affiche un texte (TX_xxxx) dans la salle en cours."""
        return self.call('showText', bc=index)

    def call(self, function, a=None, bc=None):
        """Appelle une fonction de la banque 0 entre deux images."""
        pb, state = self.pb, {'armed': True}
        sentinel = 0x3fe8

        def inject(_):
            if not state['armed']:
                return
            state['armed'] = False
            r = pb.register_file
            state['saved'] = (r.SP, r.PC, r.A, r.F, r.B, r.C)
            r.SP -= 2
            pb.memory[r.SP] = sentinel & 0xff
            pb.memory[r.SP + 1] = sentinel >> 8
            if a is not None:
                r.A = a
            if bc is not None:
                r.B, r.C = bc >> 8, bc & 0xff
            r.PC = SYMS[function]

        def back(_):
            r = pb.register_file
            r.SP, r.PC, r.A, r.F, r.B, r.C = state['saved']

        pb.hook_register(0, SYMS['_mainLoop_nextThread'], inject, None)
        pb.hook_register(0, sentinel, back, None)
        pb.tick(5, False)
        pb.hook_deregister(0, SYMS['_mainLoop_nextThread'])
        pb.hook_deregister(0, sentinel)
        return self

    def stop(self):
        self.pb.stop(save=False)


# Aventure finie
FINISHED = 'm%04x=01,oc6d2=10' % SYMS['wFileIsCompleted']


def rom(lang):
    return os.path.join(ROOT, 'out', 'zoc-%s.gbc' % lang)


def main(langs):
    os.makedirs(OUT, exist_ok=True)
    base = 'fr' if 'fr' in langs else langs[0]

    # Écrans sans texte : une seule langue
    for on in (True, False):
        suffix = 'on' if on else 'off'
        g = Game(rom(base), {'title_combined': on}).run(BOOT).wait_title_press_start()
        g.shot('title_combined_' + suffix).stop()
        g = Game(rom(base), {'hud_game_icon': on}).run(NEW_AGES).shot('hud_game_icon_' + suffix)
        g.stop()
        g = Game(rom(base), {'gba_shop': on}).run(NEW_AGES + ',' + TO_GBA_SHOP).shot('gba_shop_' + suffix)
        g.stop()
        g = Game(rom(base), {'hud_bottom': on}).run(NEW_AGES + ',' + EQUIP).shot('hud_bottom_' + suffix)
        g.stop()
        g = Game(rom(base), {'reward_markers': on}).run(NEW_AGES + ',' + MAP_REWARD).shot('reward_markers_' + suffix)
        g.stop()
        g = Game(rom(base), {'map_hearts': on}).run(NEW_AGES + ',' + MAP_HEARTS).wait_blink()
        g.shot('map_hearts_' + suffix).stop()
        g = Game(rom(base), {'full_completion': on}).run(NEW_AGES + ',' + TO_HEROS_CAVE)
        g.shot('full_completion_' + suffix).stop()
    g = Game(rom(base), {'boss_cave': False}).run(NEW_AGES + ',' + FINISHED + ',' + TO_BOSS_CAVE)
    g.run('hup:10,w60').shot('boss_cave_off').stop()
    # Porte vers l'autre jeu : par endroit, ouverte, fermée au début (doors_later), sans icônes
    for n, place in ((0, TO_VASU), (1, TO_FARORE)):
        Game(rom(base), {'doors_place': n}).run(NEW_AGES + ',' + place).shot('doors_place_%d' % n).stop()
        Game(rom(base), {'doors_place': n, 'doors_later': 1}).run(NEW_AGES + ',' + place).shot('doors_later_1_%d' % n).stop()
        Game(rom(base), {'doors_place': n, 'door_icons': False}).run(NEW_AGES + ',' + place).shot('door_icons_off_%d' % n).stop()
    # les deux : les deux salles, coupées en diagonale
    for name in ('doors_place', 'doors_later_1', 'door_icons_off'):
        ims = [Image.open(os.path.join(OUT, '%s_%d.png' % (name, n))).convert('RGB') for n in (0, 1)]
        w, h = ims[0].size
        mask = Image.new('1', (w, h))
        mask.putdata([x * h + y * w > w * h for y in range(h) for x in range(w)])
        ims[0].paste(ims[1], (0, 0), mask)
        ims[0].save(os.path.join(OUT, '%s_2.png' % name), optimize=True)

    # Écrans avec du texte : dans chaque langue
    for lang in langs:
        for on in (True, False):
            suffix = ('on' if on else 'off') + '_' + lang
            g = Game(rom(lang), {'vasu_shortcut': on}).run(NEW_AGES + ',' + MAP_ON_VASU)
            g.shot('vasu_shortcut_' + suffix).stop()
            # Vasu explique les anneaux ; Vasu donne l'anneau des rubis (dernière page ; TX_FR_GALE_DUNGEON avec l'option)
            g = Game(rom(lang), {'tight_text': on}).run(NEW_AGES + ',' + TO_VASU).text(0x303a).run('w400')
            g.shot('tight_text_' + suffix).stop()
            g = Game(rom(lang), {'less_grind': on}).run(NEW_AGES + ',' + TO_VASU).text(0x3037).run('w200,pa,w200')
            g.shot('less_grind_' + suffix).stop()
            # Premières Graines Vent (dernière page ; TX_FR_GALE_DUNGEON avec l'option)
            g = Game(rom(lang), {'gale_dungeon': on}).run(NEW_AGES + ',' + TO_DUNGEON).text(0x0093 if on else 0x002c).last_page()
            g.shot('gale_dungeon_' + suffix).stop()
        # Grotte des boss : la question du portail
        g = Game(rom(lang), {'boss_cave': True}).run(NEW_AGES + ',' + FINISHED + ',' + TO_BOSS_CAVE)
        g.run(TO_PORTAL + ',w200,pa,w200').shot('boss_cave_on_' + lang).stop()
        # Avertissement : dernière page de la question (une page de plus en DE/IT/ES)
        extra = ',pa,w300' if lang in ('de', 'it', 'es') else ''
        g = Game(rom(lang), {'linked_warning': True}).run(
            NEW_AGES + ',' + TO_VASU + ',hright:22,hdown:60,w250,pa,w250,pa,w300' + extra)
        g.shot('linked_warning_on_' + lang).stop()
        # Suivi des codes (curseur sur Troy : récompense à récupérer) ; sans
        # l'option, A sur le sablier ne fait rien
        g = Game(rom(lang), {'secrets_tracker': True}).run(
            NEW_AGES + ',' + TO_TRACKER + ',pa,w90,pdown,w20,pdown,w40')
        g.shot('secrets_tracker_on_' + lang).stop()
        g = Game(rom(lang), {'secrets_tracker': False}).run(NEW_AGES + ',' + TO_TRACKER + ',pa,w60')
        g.shot('secrets_tracker_off_' + lang).stop()
        # Suivi 100 % (résumé) ; sans l'option, A sur les quarts ne fait rien
        for on in (True, False):
            g = Game(rom(lang), {'completion': on}).run(NEW_AGES + ',' + TO_COMPLETION)
            g.shot('completion_%s_%s' % ('on' if on else 'off', lang)).stop()
        # Écran de saisie d'un code (ce qu'on évite avec les codes automatiques)
        g = Game(rom(lang), {}).run(NEW_AGES).open_secret_menu().run('w120')
        g.shot('auto_secrets_off_' + lang).stop()
    # Sans avertissement : on arrive directement dans l'intro de la partie liée
    g = Game(rom(base), {'linked_warning': False}).run(
        NEW_AGES + ',' + TO_VASU + ',hright:22,hdown:60,w600,pa,w60,pa,w60')
    g.shot('linked_warning_off').stop()
    os.remove(os.path.join(ROOT, 'out', 'preview_tmp_%d.gbc' % os.getpid()))


if __name__ == '__main__':
    main(sys.argv[1:] or ['en', 'fr', 'de', 'it', 'es'])
