# Soumission romhacking.net — fiche champ par champ

Formulaire : https://www.romhacking.net/hacks/addentrypage/ (Submissions → Submit Files).
Les textes à coller sont en anglais (le site est anglophone). Fichiers prêts :

- zip : `out/release/ZeldaOraclesCombined-v2.2.zip` (5 patchs BPS, `readme.txt`,
  `join_roms.bat`, `join_roms.sh`), refait par `python fr/make_release.py 2.2 --no-shots`
- captures 160×144 : `docs/screenshots/`, en ligne sur GitHub Pages (URLs ci-dessous,
  à coller directement : la Scratchpad n'est pas nécessaire)

## General Information

| Champ | À mettre |
| --- | --- |
| Title | `Zelda Oracles Combined and Quality Hacks (Ages + Seasons)` (titre choisi par Denis sur le site) |
| Category | `Improvement` |
| Platform | `Game Boy` (la GBC est rangée sous Game Boy sur le site) |
| Game | `Legend of Zelda, The: Oracle of Ages` (une seule fiche jeu possible ; Seasons est cité dans la description) |
| Author | `soaresden` |
| Version | `2.2` |
| Release Date | la date d'envoi |
| Download Link | `https://github.com/soaresden/ZeldaOracleCombinedFR/releases/download/v2.2/ZeldaOraclesCombined-v2.2.zip` |

## Media

Le site n'accepte que la taille réelle (160×144 pour la Game Boy) : ne pas utiliser
les aperçus de la page (`previews/`, agrandis en 320×288). Les captures de
`docs/screenshots/` sont en ligne :
`https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/<fichier>`

| Champ | Fichier |
| --- | --- |
| YouTube Share URL | (vide) |
| Title Image | `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/1-title.png` (titre combiné, différent de l'original) |
| Image1 | `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/2-new-game-ages-or-seasons.png` |
| Image2 | `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/8-100-percent-tracker.png` |
| Image3 | `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/4-vasu-doors-to-each-game.png` |
| Image4 | `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/3-status-bar-at-the-bottom.png` |

Autres captures disponibles : `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/9-heart-pieces-on-the-map.png`, `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/5-secrets-tracker.png`, `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/6-reward-markers-on-the-map.png`, `https://soaresden.github.io/ZeldaOracleCombinedFR/screenshots/7-advance-shop.png`.

## Description

```
Oracle of Ages and Oracle of Seasons in a single Game Boy Color ROM, in English, French, German, Italian or Spanish (Nintendo's official European translations).

When starting a new game you pick AGES or SEASONS: the other game becomes the linked game (real ending included), and its intro plays the first time you go there. You travel between the two games through a door in Vasu's shop, in Farore's library or in both, with a single shared inventory.

Several freezes and dead ends of versions 1.5 to 2.0 have been fixed since: see the version history below. Existing saves keep working.

Based on the "crossworld" hack of the oracles-disasm disassembly (Stewmath and contributors), which only existed in English. The game code is the American one, with the texts and images of the European ROMs put back: each ROM holds one language, with no language menu at startup.

Easiest way: the web page https://soaresden.github.io/ZeldaOracleCombinedFR/ builds the ROM in your browser from your two European ROMs, with the language and the options you tick (nothing is uploaded).

The page can also keep the games separate: from one European ROM (Ages and/or Seasons), it makes the original game in the chosen language with only the options that make sense without merging (status bar at the bottom, Advance shop, heart pieces on the map, 100% tracker).

Options (default in brackets):

**Door between the two games:**

- Where the door to the other game is: Vasu's shop, Farore's in the Maku Tree, or both [Vasu's shop]
- Map shortcut to Vasu [on]
- When it opens: from the start, or after the first adventure like the original games [from the start]
- Warning before entering the linked game too early [on]
- Icons in front of the doors (hourglass = Ages, sun = Seasons) [on]

**Secrets between the two games:**

- Automatic secrets between the games: no more copying secrets [on]
- List of secrets in the Start menu [on]
- Rewards to collect marked on the map [off]

**Going for 100%:**

- Nothing is lost for good (100% in a single playthrough): opens the places and gives the rings that the order of the two games closed for good [on]
- 100% counter in the Start menu: what is missing, with its map square [on]
- Heart pieces still to collect on the map [off]
- Soft soil (Gasha Seeds) on the map [off]

**Comfort:**

- Less grinding: rings appraised in a row, missing rings first, better odds for heart pieces, lower totals for the reward rings, easier Goron dance [off]
- Advance shop (GBA bonus) without the GBA's brightened colors [on]
- Shorter repeated scenes: harp, flute, time travel, changing the season [off]
- Gale Seed in a dungeon: back to the entrance [on]
- Swim without mashing: holding the direction is enough with the Mermaid Suit [on]
- No low-heart beep [off]

**More to play:**

- Boss cave: once an adventure is finished, the 8 bosses in a row, and a ring at the end [on]
- Three rings at once, without stacking [off]
- Attack while transformed by a ring: rock, arrow, fire, sword beam... [on]
- Bombchus dropped by enemies [off]
- Seed tree in Goron Mountain [off]

**Display and lettering:**

- Tight letters: dialogues take fewer lines [off]
- Current game icon in the status bar [on]
- Status bar at the bottom of the screen, like Link's Awakening [off]
- Combined Ages + Seasons title screen [on]

Also fixed from the original crossworld hack: crash at the end of the intro, used key items coming back after two changes of game, rings partly lost when changing games, seed trees in Ages drawn with status bar digits, kid's name/character and game ID not carried over, rupees and counters half copied, shop prices in Ages hidden by status bar icons, items from the other game blocking the story (past portal below the Maku Tree, companion flute, Ambi's guards), Pyramid Jewel replaced by an Ages item in a Seasons linked game.

The BPS patches apply to BOTH European ROMs joined end to end (Ages first): see readme.txt (join_roms.bat / join_roms.sh included). A ROM made from the patches has the default options; use the web page to change them.

Version history:

2.2 - 13 new options, and a few fixes.

- More to play: boss cave (the 8 bosses in a row once an adventure is finished), three rings at once, the creature's attack while transformed by a ring, Bombchus dropped by enemies, seed tree in Goron Mountain.
- Comfort: less grinding (d0k3's list), Gale Seed in a dungeon, swim without mashing, shorter repeated scenes, no low-heart beep.
- 100%: possible in a single playthrough, based on d0k3's research; soft soil on the map.
- Display: tight letters, dialogues take fewer lines.
- Both games finished: a "Hero" button for a new game, like the Hero's Secret. (Second game finished before 2.2? Beat Ganon again: the original games don't record that ending.)
- New game and file screens show the order of the two games; the Game Link button, useless here, is gone.
- Fixed in Ages: the animal could stay silent in the Fairies' Woods, and Symmetry's bridge was never built. In Seasons: the icon of the harp and of the Magnetic Gloves turned black after a text. German: the shop's Gasha Seed text ran into another one.
- Existing saves keep working.

2.1 - Door to the other game: two settings instead of one, an idea of pixelarchivist. Where: Vasu's shop, Farore's in the Maku Tree, or both. When: from the start, or after the first adventure. Existing saves keep working.

2.0.1 - Ages: after the Tokays' theft on Crescent Island, choosing the slingshot brought from Seasons froze the inventory if it was set on a stolen seed (ember or mystery). Fixed, also for a save already in this state. Safety net: if the cartridge's memory gets switched off by accident, the game switches it back on instead of crashing. Existing saves keep working.

2.0 - Four choices for the door to the other game: original, Vasu's shop, Farore's in the Maku Tree, or both. Lost items: the ending of Seasons and the golden cave's boomerang game could erase or double stored items; fixed, and erased items come back when the save is loaded. Dead ends fixed: companion called too early in Ages with the flute from Seasons (Impa and Maku Tree scenes), Tingle without Ricky, Moosh and the ghosts when coming with another companion, Rafton's raft before the Tune of Echoes (no way back from Crescent Island), possible freeze at Jabu-Jabu's water level, freeze when using a Gale Seed before visiting any seed tree of that game, no companion at all in a Seasons linked game started very early. Bomb bag: the upgrades of the two games stop at 99, and the fairy no longer reduces it. A shield lost in one game can be bought again in the other. Existing saves keep working.

1.9 - New title screen, floor tiles for the doors and status bar icons drawn by pixelarchivist. New option: the door to the other game can be in the Maku Tree, at Farore's, reached by making progress in each game, instead of Vasu's shop. Seasons dungeon 2: Facade froze the game (also characters in the Seasons ending): fixed. A long note could hang in the file menus: fixed. Beyond 20 hearts the status bar overwrote the color palettes: fixed, it shows 16 hearts at most. Status bar at the bottom: graphics no longer break when equipping an item (999sian). The game no longer hangs after using EverDrive GB X7 save states (Metalaria). Secret entry screen: B closes it when there is nothing left to erase. Existing saves keep working.

1.8 - With automatic secrets on (the default), Farore froze the game whenever she was given a return secret, in both games: fixed. The seed satchel upgrades of the two games added up past level 3, and talking to Tingle then locked the game: the level is now capped at 3, and saves already past it are repaired when loaded. With more than 16 hearts, the low-health beep rang at full health: fixed. Existing saves keep working.

1.7 - Seasons linked game: in the cave below Sunken City, Vire put down a Scent Seedling (an Ages item) instead of the Pyramid Jewel, or nothing if you already had the seedling from Ages, and the game was stuck. Fixed, and stuck saves find the jewel back on the ledge. Default options: map markers and heart pieces on the map off (no spoilers), Advance shop on. The web page shows a dated version history.

1.6 - Playing Seasons first then Ages: items carried over from Seasons broke the Ages story, as Ages uses some of them as story markers. The portal back from the past after saving the Maku Tree stayed closed (it opened "until you get the seed satchel"); the companion called with his flute from the other game couldn't be ridden; after Ambi's guard took the mystery seeds at the palace, the soldier at the mystery seed tree still took Link to the palace, leaving menu and items disabled. All fixed, in both games for the companion. In Ages shops, status bar icons hid the prices (the strange flute showed 000 rupees): fixed. The title screen now credits the original crossworld mod (Daniel Jianoran). Existing saves keep working.

1.5 - When changing games, the kid's name and character and the game ID (what the original games' link secret carried) now come along; they are only copied when set in the game left, so a game where the kid isn't named yet doesn't erase his name. Rupees, play time and the death, enemy and rupee counters were only half copied (199 rupees became 99): fixed. Existing saves keep working.

1.4 - In Ages, the seed trees showed status bar digits instead of the tree: bug of the original crossworld hack (it loaded 16 status bar tiles too many, over the trees' graphics), fixed. Existing saves keep working.

1.3 - New options: heart pieces still to collect blink on the map; 100% tracker in the Start menu (heart pieces, heart containers, essences, rings, trading sequence, secrets, with the list of what is missing and its map square, and where to go next in the trading sequence). When changing games, all obtained rings, the whole ring box and the rings waiting to be appraised now come along (only part of them did). The game icon in the status bar and the icons above Vasu's doors could be replaced by shop graphics: fixed.

1.2 - In Ages, picking up a dungeon map didn't record it and changed the first inventory item (the shovel turned into a feather in dungeon 1): bug of the original crossworld hack, fixed. The automatic test now also checks maps, compasses and keys in all 8 dungeons of both games.

1.1 - A level item (feather, boomerang...) whose level was 0 showed up in the menu as another item (the feather as a slingshot): it is now shown at level 1 and its level is repaired. New automatic test of every item of both games (obtaining, level 0, round trip between the games).

1.0 - First release.

Sources: https://github.com/soaresden/ZeldaOracleCombinedFR
Credits: Stewmath and contributors (oracles-disasm), Daniel Jianoran (crossworld hack), pixelarchivist (title screen, door tiles, status bar icons, door settings idea), 999sian (status bar at the bottom), Metalaria (EverDrive GB X7 compatibility), Nintendo (translations), d0k3 (100% and less grinding lists), ShadowOne333 (tight letters idea), kabili207 (zoragen-wpf, secret exchanges reference), "Force GBA Enhanced Mode" patch (Advance shop idea).
```

## Scan Your ROM / ROM / ISO Information

Le scan du site ne prend qu'une ROM : on peut scanner la ROM Ages, puis remplacer
le texte par celui-ci (les deux ROMs et le fichier collé) :

```
Patches apply to both ROMs joined end to end (Ages first):

Legend of Zelda, The - Oracle of Ages (Europe) (En,Fr,De,Es,It).gbc
File Size: 2,097,152 bytes
CRC32: 5933E3FA
MD5: 825DE040EA4DFF66661693F8712B1BDB
SHA-1: 9F2DFF3C46406839F839A8D535353DFC1E3E8670

Legend of Zelda, The - Oracle of Seasons (Europe) (En,Fr,De,Es,It).gbc
File Size: 2,097,152 bytes
CRC32: DBAC1357
MD5: 4CA44CBDD4E05C9B3C22DA96D3DE6338
SHA-1: 360B9408E569BA826212EAC1EBEA1B09573CB48C

Joined file (Ages + Seasons):
File Size: 4,194,304 bytes
CRC32: E7CCFA2F
SHA-1: B353C8B7EE2A597B4DAC207B02DCABC6BFB8C7C6
```

## Lien de téléchargement

Le formulaire demande un lien, pas un fichier. Le plus propre : une release
GitHub `v2.2` du dépôt avec le zip en pièce jointe :
`https://github.com/soaresden/ZeldaOracleCombinedFR/releases/download/v2.2/ZeldaOraclesCombined-v2.2.zip`
