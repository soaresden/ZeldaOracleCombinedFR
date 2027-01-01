Zelda Oracles Combined (Ages + Seasons) - 5 languages
=====================================================
by soaresden
https://github.com/soaresden/ZeldaOracleCombinedFR

Oracle of Ages and Oracle of Seasons in a single Game Boy Color ROM, in
English, French, German, Italian or Spanish (Nintendo's official European
translations). You choose AGES or SEASONS when starting a new game; the other
game becomes the linked game, and you travel between the two through Vasu's
shop, with a single shared inventory.

Based on the "crossworld" hack of the oracles-disasm disassembly (Stewmath and
contributors). The game code is the American one (the disassembly), with the
texts and images of the European ROMs put back.

The ROM holds all 5 languages. The game asks for yours, and for the place of the
status bar (top or bottom), at the first start. To change later: Start menu,
then Select up to the Options page (or hold Select during the startup logos).


EASIEST WAY: THE WEB PAGE
-------------------------
https://soaresden.github.io/ZeldaOracleCombinedFR/
Drop your two European ROMs and tick the options: the page builds the ROM in
your browser (nothing is uploaded). It also makes a 2 MB version for MBC3 flash
carts, in one language.


PATCHING BY HAND (BPS)
----------------------
The patch applies to BOTH European ROMs joined end to end (Ages first):

  Legend of Zelda, The - Oracle of Ages (Europe) (En,Fr,De,Es,It).gbc
    2,097,152 bytes  CRC32 5933E3FA
    SHA-1 9F2DFF3C46406839F839A8D535353DFC1E3E8670
  Legend of Zelda, The - Oracle of Seasons (Europe) (En,Fr,De,Es,It).gbc
    2,097,152 bytes  CRC32 DBAC1357
    SHA-1 360B9408E569BA826212EAC1EBEA1B09573CB48C

1. Put both ROMs next to join_roms.bat (Windows) or join_roms.sh (Linux/Mac)
   and run it. It creates "Oracles (Ages+Seasons).gbc":
     4,194,304 bytes  CRC32 E7CCFA2F
     SHA-1 B353C8B7EE2A597B4DAC207B02DCABC6BFB8C7C6
   (by hand: copy /b Ages.gbc + Seasons.gbc joined.gbc, or cat Ages.gbc
   Seasons.gbc > joined.gbc)
2. Apply "Zelda Oracles Combined.bps" to that file (Floating IPS, beat, or any
   BPS patcher). The result is an 8 MB .gbc ROM.

A ROM made from the BPS file has the default options (see below). To change
them, use the web page.


ALWAYS INCLUDED
---------------
- New game: AGES or SEASONS; the second game is a linked game (real ending).
- The second game's intro plays normally; the linked game starts with the
  wooden sword, as in the original games.
- Shared inventory: Link keeps everything when changing games.
- Both games finished: a "Hero" button for a new game, like the Hero's Secret
  (one more heart, Victory Ring).
- Fixes to the original crossworld hack: crash at the end of the intro, used
  key items coming back after two changes of game.


OPTIONS (web page checkboxes, default in brackets)
--------------------------------------------------
Door between the two games:
- Where the door to the other game is [Vasu's shop]: Vasu's shop, Farore's in
  the Maku Tree (reached by making progress in each game), or both
- Map shortcut to Vasu: A on Vasu's square warps to his shop [on]
- When it opens [from the start]: from the start, or after the first
  adventure (in the linked game, it is always open). The original games:
  Vasu's shop, after the first adventure
- Warning before entering the linked game too early [on]
- Icons in front of the doors: hourglass = Ages, sun = Seasons [on]
Secrets between the two games:
- Automatic secrets between the games: no more copying secrets [on]
- Rewards to collect marked on the map [off]
Going for 100%:
- Nothing is lost for good (100% in a single playthrough): opens the places
  and gives the rings that the order of the two games closed for good [on]
- Progress screen in the Start menu (Select, after the 3rd page): heart
  pieces, containers, essences, rings, trading sequence, secrets; A on a row
  lists what is missing with its map square [on]
- Heart pieces still to collect blinking on the overworld map [off]
- Soft soil where a Gasha Seed can still be planted, on the map [off]
- Gasha Seeds from afar: A on the Gasha Seeds in the inventory opens the list
  of your soft soils; plant and harvest from there, with the enemies left to
  beat and a message when a nut is ripe [off]
Comfort:
- Less grinding: rings appraised in a row, missing rings first, better odds
  for heart pieces, lower totals for the reward rings, easier Goron dance
  [off]
- Rings appraised on the spot: when you get a ring, the game offers to
  appraise it at once, for Vasu's price [on]
- Advance shop (GBA bonus) without the GBA's brightened colors [on]
- Shorter repeated scenes: harp, flute, time travel, changing the season [off]
- Gale Seed in a dungeon: back to the entrance [on]
- Swim without mashing: with the Mermaid Suit, holding the direction is
  enough [on]
- No low-heart beep [off]
More to play:
- Boss cave: once an adventure is finished, a portal opens at the entrance of
  its very first dungeon (Maku Path, Hero's Cave): the 8 bosses in a row, and
  a ring at the end. Use a Gale Seed to give up [on]
- Three rings at once: no stacking, only the best damage bonus counts, and
  the drawbacks remain [off]
- Attack while transformed: Octorok = rock, Moblin = arrow, Like Like =
  swallow, Subrosian = fire, old-school Link = sword beam [on]
- Bombchus dropped by enemies, once you have had some [off]
- Seed tree in Goron Mountain (Pegasus Seeds, Gale Seed destination) [off]
Display and lettering:
- European or American rooms: Nintendo had changed four rooms for Europe (a
  bush next to a lever, the furniture of a house, one enemy in two dungeons)
  [European]
- Tight letters: dialogues take fewer lines [off]
- Current game icon in the status bar [on]
- Letters and numbers around the map [on]
- Combined Ages + Seasons title screen [on]


VERSION HISTORY
---------------
2.5 - New setting: European or American rooms, for the four rooms Nintendo had
      changed for Europe. Fixed, as in the European games: the boss Octogon
      (Ages, dungeon 6) always appears; in the Hero's Cave of Ages, a block can
      be pushed to leave the corner of the portal; chest and key icons are
      right on the map of four dungeon rooms. A 2.4.3 ROM is still fine.
2.4.3 - Fixed: in Ages, no more bush next to the lever of the bridge (as in the
      European game), the burnt bush of the Yoll Graveyard no longer grows back,
      and one house has the furniture of the European game. Small details: a
      2.4.2 ROM is still fine. Thanks to Colibri78!
2.4.2 - Fixed: in Ages, the background no longer turns into scrambled tiles
      for a moment when Link travels through time (portals and harp tunes).
      Display only: a 2.4.1 ROM is still fine. Android app: it could stay on a
      black screen when starting. Thanks to Colibri78!
2.4.1 - Fixed: in Seasons, the portal of the boss cave could no longer be
      found once the 3 chests of the Hero's Cave were open. It is now on the
      left as you come in. The Maku Seed no longer flashes on the 3rd page of
      the Start menu on the way to the Progress screen. Android app: swipe
      from the left or right edge to go back. Thanks to Colibri78!
2.4 - All 5 languages in one ROM: you choose yours, and the place of the
      status bar, in the game. The 100% counter and the list of secrets are now
      one Progress screen (Start menu: Select, after the 3rd page). File
      select: Link holds the Rod or the Harp, depending on the first game.
      Tight letters: the text of the Start menu too.
      Fixed: the Great Fairy could freeze the game when Link had more than 16
      hearts and very little health left.
      Fixed in Seasons: shop prices, stripes in the seed window, the Fool's
      Ore drawn as the Cape, white line on the pirate ship. In Ages: icons of
      the Rod and of the Magnetic Gloves. Text of the rings appraised in a
      dungeon. Reported by Colibri78, thank you!
2.3 - 3 new options: Gasha Seeds from afar, rings appraised on the spot,
      letters and numbers around the map. The web page keeps your two games
      in your browser, and fits the screen without scrolling. Nothing was
      fixed in the game: a 2.2.2 ROM is still fine.
2.2.2 - Tight letters: the game could freeze during a text, mostly with the
      status bar at the bottom. In-game saves keep working (start from them,
      not from an emulator save state).
2.2.1 - Swim without mashing: tapping the direction no longer slows Link
      down (holding it still works).
2.2 - 13 new options.
      More to play: boss cave, three rings at once, attack while transformed,
      Bombchus dropped by enemies, seed tree in Goron Mountain.
      Comfort: less grinding (d0k3's list), Gale Seed in a dungeon, swim
      without mashing, shorter repeated scenes, no low-heart beep.
      100%: possible in a single playthrough (places and rings that the order
      of the two games closed for good), based on d0k3's research; soft soil
      on the map.
      Display: tight letters.
      Always there: "Hero" button once both games are finished; new game and
      file screens show the order of the two games; the Game Link button,
      useless here, is gone.
      Fixed in Ages: the animal could stay silent in the Fairies' Woods, and
      Symmetry's bridge was never built. In Seasons: the icon of the harp and
      of the Magnetic Gloves turned black after a text. German: the shop's
      Gasha Seed text ran into another one.
2.1 - Door to the other game: two settings instead of one, an idea of
      pixelarchivist. Where: Vasu's shop, Farore's or both. When: from the
      start, or after the first adventure. Existing saves keep working.
2.0.1 - Ages: after the Tokays' theft on Crescent Island, choosing the
      slingshot brought from Seasons froze the inventory if it was set on
      a stolen seed: fixed, also for a save already in this state. If the
      cartridge's memory gets switched off by accident, the game switches it
      back on instead of crashing. Existing saves keep working.
2.0 - Four choices for the door to the other game: original, Vasu, Farore,
      or both. Lost items: the ending of Seasons and the golden cave's
      boomerang game could erase or double stored items; fixed, and erased
      items come back when the save is loaded. Dead ends fixed: companion
      called too early in Ages with the flute from Seasons, Tingle without
      Ricky, Moosh and the ghosts, Rafton's raft before the Tune of Echoes,
      possible freeze at Jabu-Jabu's water level, freeze when using a Gale
      Seed before visiting a seed tree of that game, no companion in a
      Seasons linked game started very early. Bomb bag: the upgrades of the two
      games stop at 99. A shield lost in one game can be bought again in the
      other.
1.9 - Title screen, floor tiles for the doors and status bar icons drawn by
      pixelarchivist. New option: door to the other game in the Maku Tree.
      Seasons dungeon 2: the miniboss Facade froze (also characters in the
      Seasons ending): fixed. Long note hanging in the file menus: fixed.
      Beyond 20 hearts the status bar overwrote the color palettes: fixed,
      it shows 16 hearts at most. Status bar at the bottom: graphics no
      longer break when equipping an item (999sian). EverDrive GB X7: no
      more hang after using save states (Metalaria). Secret entry screen: B
      closes it when there is nothing left to erase.
1.8 - With automatic secrets on (the default), Farore froze the game
      whenever she was given a return secret, in both games: fixed. The seed
      satchel upgrades of the two games added up past level 3, and talking
      to Tingle then locked the game: capped at 3, saves already past it are
      repaired when loaded. With more than 16 hearts, the low-health beep
      rang at full health: fixed.
1.7 - Seasons linked game: in the cave below Sunken City, Vire put down a
      Scent Seedling (an Ages item) instead of the Pyramid Jewel, or nothing
      if you already had the seedling, and the game was stuck. Fixed; stuck
      saves find the jewel back on the ledge. Default options: map markers
      and heart pieces on the map off (no spoilers), Advance shop on.
1.6 - Seasons first then Ages: items from Seasons broke the Ages story.
      The portal back from the past after saving the Maku Tree stayed
      closed; the companion called with his flute from the other game
      couldn't be ridden; the mystery seed tree soldier took Link to the
      palace again after Ambi got the seeds (menu disabled). Fixed. Ages
      shop prices hidden by status bar icons: fixed. Title screen credits
      the original crossworld mod (Daniel Jianoran).
1.5 - When changing games, the kid's name and character and the game ID
      (what the original games' link secret carried) now come along; they
      are only copied when set in the game left. Rupees, play time and the
      death, enemy and rupee counters were only half copied (199 rupees
      became 99): fixed.
1.4 - In Ages, the seed trees showed status bar digits instead of the tree:
      bug of the original crossworld hack (it loaded 16 status bar tiles too
      many, over the trees' graphics), fixed.
1.3 - New options: heart pieces still to collect blink on the map; 100%
      tracker in the Start menu (heart pieces, heart containers, essences,
      rings, trading sequence, secrets, with the list of what is missing and
      its map square, and where to go next in the trading sequence).
      When changing games, all obtained rings, the whole ring box and the
      rings waiting to be appraised now come along (only part of them did).
      The game icon in the status bar and the icons above Vasu's doors could
      be replaced by shop graphics: fixed.
1.2 - In Ages, picking up a dungeon map didn't record it and changed the
      first inventory item (the shovel turned into a feather in dungeon 1):
      bug of the original crossworld hack, fixed. The automatic test now also
      checks maps, compasses and keys in all 8 dungeons of both games.
1.1 - A level item (feather, boomerang...) whose level was 0 showed up in the
      menu as another item (the feather as a slingshot): it is now shown at
      level 1 and its level is repaired. New automatic test of every item of
      both games (obtaining, level 0, round trip between the games).
1.0 - First release.
Existing saves keep working with every version.


KNOWN ISSUES
------------
The crossworld hack itself is a proof of concept: a few graphical glitches are
known (see crossworld_todo.md in the disassembly).


CREDITS
-------
- oracles-disasm and its crossworld hack: Stewmath and contributors
  https://github.com/Stewmath/oracles-disasm
- Translations: Nintendo (European ROMs)
- Secret exchanges reference: zoragen-wpf by kabili207
  https://github.com/kabili207/zoragen-wpf
- Advance shop option: idea from the "Force GBA Enhanced Mode" patch
  https://www.romhacking.net/hacks/3580/
- Title screen, door tiles, icons, Maku Tree door idea: pixelarchivist
- Status bar at the bottom fix, MBC3 build: 999sian
- EverDrive GB X7 save states: Metalaria
- 100% and less grinding lists: d0k3
- Tight letters: idea from Oracles Redux by ShadowOne333
- Combined version in 5 languages, options and fixes: soaresden


-------------------------------------------------------------------------------
FRANCAIS
-------------------------------------------------------------------------------
Oracle of Ages et Oracle of Seasons dans une seule ROM Game Boy Color, en
anglais, francais, allemand, italien ou espagnol (traductions officielles
europeennes). Le plus simple : la page web ci-dessus (options a cocher).

A la main : coller les deux ROMs europeennes (Ages puis Seasons) avec
join_roms.bat / join_roms.sh, puis appliquer "Zelda Oracles Combined.bps".
Le jeu est construit sur la version americaine (desassemblage oracles-disasm)
avec les textes et images europeens. Les 5 langues sont dans la ROM : le jeu
demande la sienne, et la place de la barre, au premier demarrage (ensuite : menu
Start, puis Select jusqu'a la page Options).

Versions : 2.5 = reglage Salles d'Europe ou d'Amerique ; comme dans les jeux europeens, le boss
Octogone (Ages, donjon 6) apparait a coup sur, un bloc de la Grotte du Heros (Ages) se pousse pour
sortir du coin du portail, icones de coffre et de cle justes sur le plan de quatre salles ;
2.4.3 = Ages : plus d'arbuste a cote du levier du pont, et celui du cimetiere ne
repousse plus une fois brule ;
2.4.2 = Ages : le decor ne se brouille plus pendant les voyages dans le temps ;
2.4.1 = Seasons : portail de la grotte des boss retrouve, a gauche en entrant
dans la Grotte du Heros ; 2.4 = les 5 langues dans une seule ROM, choisies dans le jeu avec la
place de la barre ; ecran Progression (compteur 100 % et liste des codes) avec
Select, apres la 3e page ; lettres resserrees aussi dans le menu Start ; Grande
Fee : plus de blocage avec plus de 16 coeurs ; prix des boutiques de Seasons, fenetre des graines,
Minerai Fou, ligne blanche du bateau des pirates, icones de la Baguette et des
Gants Magnetiques, texte des anneaux evalues dans un donjon ;
2.3 = 3 nouvelles options : graines Gasha à distance, anneaux
évalués sur place, lettres et numéros autour de la carte ; la page web garde
les deux jeux dans le navigateur ;
2.2.2 = lettres resserrées : le jeu pouvait se figer pendant un
texte, surtout avec la barre en bas (sauvegardes du jeu conservées : repartir
d'elles, pas d'une sauvegarde instantanée) ;
2.2.1 = nage sans marteler : tapoter la direction ne freine plus
Link ;
2.2 = 13 nouvelles options : grotte des boss, trois anneaux a la
fois, attaque quand on est transforme, Missiles laisses par les ennemis, arbre
a graines au mont Goron, moins de repetition, graine Vent dans un donjon, nage
sans marteler, scenes plus courtes, bip des coeurs coupe, 100 % en une seule
partie, terre meuble sur la carte, lettres resserrees ; bouton Heros une fois
les deux jeux finis ; corrections : animal muet et pont de Symetrie dans Ages,
icones noires dans Seasons, un texte allemand ;
2.1 = porte vers l'autre jeu : ou (Vasu, Farore, les deux) et quand
(des le debut, ou apres la premiere aventure) ;
2.0.1 = inventaire fige apres le vol des Tokays (lance-pierres regle sur une
graine volee), memoire de la cartouche rallumee si elle se coupe ;
2.0 = porte vers l'autre jeu au choix (original, Vasu, Farore, les
deux), objets effaces par la fin de Seasons ou le jeu du boomerang (rendus au
chargement), blocages : compagnon appele trop tot dans Ages, Tingle sans Ricky,
Moosh et les fantomes, radeau de Rafton, niveau d'eau de Jabu-Jabu, graine
Vent sans arbre a graines visite ; sac de
bombes plafonne a 99, bouclier perdu rachetable dans l'autre jeu ;
1.9 = ecran titre, dalles et icones de pixelarchivist, porte vers
l'autre jeu dans l'Arbre Mojo (option), Facade fige (donjon 2 de Seasons),
longue note dans les menus, couleurs au-dela de 20 coeurs, barre en bas,
EverDrive GB X7, B ferme l'ecran des codes ;
1.8 = gel du jeu chez Farore a chaque secret de retour
automatique, sacoche a graines plafonnee au niveau 3 (Tingle figeait le jeu,
sauvegardes reparees), bip de vie faible au-dela de 16 coeurs ;
1.7 = Seasons en partie liee : Vire pose bien le Joyau
Pyramide (et non une Pousse d'Odeur), sauvegardes bloquees reparees ;
options par defaut sans revelations sur la carte, boutique Advance ;
1.6 = Seasons puis Ages : portail du passe sous l'Arbre Mojo,
compagnon de la flute de l'autre jeu montable, garde de l'arbre aux graines
mystere, prix des boutiques d'Ages, credits sur l'ecran titre ; 1.5 = nom et caractere du gamin, ID et compteurs complets entre
les jeux (199 rubis devenaient 99) ; 1.4 = arbres a graines d'Ages corriges (chiffres de la barre a la
place de l'arbre) ; 1.3 = coeurs a prendre sur la carte, suivi 100 % dans le menu
Start, toutes les bagues passent d'un jeu a l'autre, icones de la barre et
des portes de Vasu corrigees ; 1.2 = la carte de donjon d'Ages ne modifie plus le 1er objet de
l'inventaire (pelle devenue plume) ; 1.1 = un objet a niveaux de niveau 0
s'affiche correctement ; 1.0 = premiere version.
