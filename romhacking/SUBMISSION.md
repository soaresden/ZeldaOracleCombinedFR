# Soumission romhacking.net — fiche champ par champ

Formulaire : https://www.romhacking.net/hacks/addentrypage/ (Submissions → Submit Files).
Les textes à coller sont en anglais (le site est anglophone). Fichiers prêts :

- zip : `out/release/ZeldaOraclesCombined-v2.2.1.zip` (5 patchs BPS, `readme.txt`,
  `join_roms.bat`, `join_roms.sh`), refait par `python fr/make_release.py 2.2.1 --no-shots`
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
| Version | `2.2.1` |
| Release Date | la date d'envoi |
| Download Link | `https://github.com/soaresden/ZeldaOracleCombinedFR/releases/download/v2.2.1/ZeldaOraclesCombined-v2.2.1.zip` |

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

Rester court : seulement les nouveautés de la dernière version (3 ou 4 puces), et un lien
vers l'historique de la page web. Le détail va sur la page et dans la release GitHub.

```
Oracle of Ages and Oracle of Seasons in a single Game Boy Color ROM, in English, French, German, Italian or Spanish (Nintendo's official European translations).

When starting a new game you pick AGES or SEASONS: the other game becomes the linked game (real ending included), and its intro plays the first time you go there. You travel between the two games through a door in Vasu's shop, in Farore's library or in both, with a single shared inventory.

Existing saves keep working when you update.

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

Many bugs of the original crossworld hack are also fixed: crash at the end of the intro, items and rings lost when changing games, blocked story scenes...

The BPS patches apply to BOTH European ROMs joined end to end (Ages first): see readme.txt (join_roms.bat / join_roms.sh included). A ROM made from the patches has the default options; use the web page to change them.

**Fixed in 2.2.1:** with "Swim without mashing", tapping the direction no longer slows Link down.

**What's new in 2.2:**

- 13 new options: boss cave, three rings at once, 100% in a single playthrough, less grinding, tight letters...
- A "Hero" button for a new game once both games are finished
- A few bug fixes in both games

Second game finished before 2.2? Beat Ganon again to get the "Hero" button.

Full version history, with dates: https://soaresden.github.io/ZeldaOracleCombinedFR/#versions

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
GitHub `v2.2.1` du dépôt avec le zip en pièce jointe :
`https://github.com/soaresden/ZeldaOracleCombinedFR/releases/download/v2.2.1/ZeldaOraclesCombined-v2.2.1.zip`
