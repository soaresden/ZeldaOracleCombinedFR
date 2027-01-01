🇫🇷 [Version française](README.md)

# Zelda Oracle of Ages + Seasons "Combined" — in 5 languages

The **crossworld** hack from [oracles-disasm](https://github.com/Stewmath/oracles-disasm)
(branch `poc/crossworld1`) merges Oracle of Ages and Oracle of Seasons into a
single 8 MB ROM: items from both games usable everywhere, travel between the
two games through Vasu's shop. It only existed in English (US).

This repository translates it into **English, French, German, Italian and
Spanish** using Nintendo's official translation from the European ROMs, and
adds quality-of-life improvements you pick when generating the ROM.

> **American base.** The game is still built on the **American version**: the
> code is the one of the oracles-disasm disassembly (made from the US ROMs),
> into which the texts and images of the European ROMs are put back. The
> generated ROM contains **all 5 languages**: you pick yours at the first start.

## 👉 Make your ROM: [the web page](https://soaresden.github.io/ZeldaOracleCombinedFR/)

Drop your two **European** ROMs (Oracle of Ages and Oracle of Seasons,
En,Fr,De,Es,It; as `.gbc` or straight from a `.zip`), tick the options, and the
page builds the ROM in your browser (nothing is uploaded). No ROM is distributed
here.

**The language and the place of the status bar are chosen in the game**:

- at the first start, the game asks for them;
- later: Start menu, then Select up to the Options page;
- or hold Select during the logos at startup.

The **2 MB flash cart (MBC3)** version fits both games in any one of the five
languages with all options, including Tight letters. There is no room for all
five: it is the only one whose language is chosen on the page.

## On Android: [the app](https://github.com/soaresden/ZeldaOracleCombinedFR/releases/latest/download/ZeldaOracles-android.apk)

![The app: title screen, options, the game in landscape](android/captures.png)

- It asks for your two **European** ROMs once, then makes the game by itself (no game inside).
- All the options can be changed at any time, without losing your game; the language and the status bar, in the game.
- Touch screen or gamepad (buttons of your choice, rewind, fast forward), 4 instant saves, `.sav` import and export.
- New versions of the game install from the pause menu.

To build it yourself: [android/README.md](android/README.md).

## Always included

- **New game: AGES or SEASONS.** You pick the game you start with: the screen
  shows the order (Ages then Seasons, or the other way round), and so does each
  save file. The second game is a **linked game** (as if you had entered the other game's secret):
  the real ending (Twinrova, Ganon) is kept.
- **"Hero" button**: once both games are finished, a third button shows up when
  creating a file, like the "Hero's Secret" of the original games: you start
  with one more heart and the Victory Ring to appraise. (Second game finished
  before v2.2? Just beat Ganon again: the original games don't record that
  ending.)
- **Second game's intro**: the first time you go to the other game, its intro
  plays normally (the original hack skipped it for Seasons). As in the original
  games, the linked game starts with the wooden sword (no shield: Impa gives it
  in Ages, it's bought in Seasons).
- **Shared inventory** (the crossworld hack's principle): at each change of
  game, Link keeps everything he has (items, hearts, rupees, seeds, rings,
  levels, key items). What you get in one game is there in the other.
- **Fixes for the original hack**: letting the intro play to the end crashed
  the game ("Game Boy Color only" screen); used key items (drunk potion, Tuni
  nut, ores, Book of Seals, Ricky's gloves…) came back after two changes of
  game; a level item (feather, boomerang…) whose level was 0 showed up as another
  item (the feather as a slingshot): it is shown at level 1 and its level is
  repaired; in Ages, picking up a dungeon map didn't record it and changed the
  first inventory item (the shovel turned into a feather); when changing games,
  only part of the obtained rings and of the ring box came along, and the rings
  not yet appraised were lost; the game icon in the status bar and the icons
  above Vasu's doors could be replaced by a shop's graphics; in Ages, the seed
  trees showed status bar digits instead of the tree; when changing games, the
  kid's name and character and the game ID (what the original games' link secret
  carried) didn't follow, and rupees, play time and counters were only half
  copied (199 rupees became 99).

You change games through Vasu's shop: the left door leads to Ages, the right
one to Seasons (in each game, one of them leads back to town).

## Your way to play (the mods to tick on the page)

| Option | Effect |
| --- | --- |
| **The door between the two games** | |
| Door to the other game | Two settings. **Where**: at Vasu's (default), at Farore's (in the Maku Tree, you reach it by making progress in each adventure) or both. **When**: from the start (default), or after the first adventure; in the linked game, it is always open. Like the original games: at Vasu's + after the first adventure. |
| Map shortcut to Vasu | On the map (Select), A on Vasu's square offers to warp to his shop, in front of the door. Only offered when there is a door at Vasu's. |
| Linked game warning | The first time you leave for the other game before finishing the current adventure, the game asks for confirmation. Only offered when the door opens from the start. |
| Door icons | Hourglass (to Ages) and sun (to Seasons) carved on the floor tile in front of the doors. |
| **The secrets between the two games** | |
| Secrets passed on automatically | No more copying secrets: when a character asks for the secret given in the other adventure, it is passed on automatically (Farore too). |
| Rewards of the secrets on the map | A circle blinks on the map:<br>• first adventure finished: where a character has an item to give<br>• linked game: at Farore's, when a return secret is ready |
| **Going for 100%** | |
| Nothing is lost for good | In the original games, finishing one game before the other closed some places and lost 4 rings. Here, a single playthrough is enough to find everything:<br>• Hero's Cave: open from the first adventure (in Seasons, the second cave replaces the first one once its 3 chests are open)<br>• Seas of Storms in Ages: both open, the second one once the pirates are gone<br>• 4 lost rings: given as a bonus by Mamamu, Plen, the master diver and the temple fairy<br>• Victory Ring: given by Vasu once Ganon is defeated<br>Based on d0k3's research. |
| Progress screen | One more screen in the Start menu: Select, after the 3rd page. What you already have, and the total percentage:<br>• heart pieces and containers<br>• essences<br>• rings<br>• trading sequence, and where to go next<br>• secrets between the games<br>A on a row shows what is missing, with its map square (◄ ► for the pages). On the secrets: where each of the 10 stands (not received yet, reward to collect, see Farore, complete); in the first adventure, this list opens once it is finished. |
| Heart pieces on the map | A heart blinks on the overworld map wherever a heart piece is still waiting (caves: on the entrance square); it disappears once taken. |
| Soft soil on the map | A sprout blinks on the map wherever a Gasha Seed can still be planted (visited squares only). |
| **Comfort** | |
| Less grinding | • Vasu: appraises all rings in a row (hold B to stop)<br>• Random ring: first one you don't have<br>• Heart pieces: more often from Maple (x4; she also picks it up later) and Gasha nuts (x2)<br>• Rupee ring: 5,000 rupees instead of 10,000<br>• Sign and appraisal rings: 50 instead of 100<br>• Goron dance: 2 mistakes allowed, and the prize is the ring you miss<br>d0k3's list. |
| Advance shop | Opens the shop reserved for the Game Boy Advance (Lynna in the past, Horon in Seasons), without brightening the colors like the real GBA mode. Idea taken from the [Force GBA Enhanced Mode](https://www.romhacking.net/hacks/3580/) patch. |
| Shorter repeated scenes | • Harp and flute: almost 3 times faster<br>• Time travel: 5 seconds instead of 11<br>• Changing the season: twice as fast |
| Gale Seed in a dungeon | Takes you back to the entrance, keeping everything you did there. The game says so when you get your first Gale Seeds. |
| Swim without mashing | Mermaid Suit (Ages): holding the direction is enough. |
| No low-heart beep | Turns off the repeated sound of the last hearts. |
| **More to play** | |
| Boss cave | Adventure finished: a portal opens at the entrance of its very first dungeon (Ages: Maku Path, Seasons: Hero's Cave).<br>• the 8 bosses in a row, in their real rooms<br>• in between: 3 hearts, bombs and seeds<br>• at the end: a ring to appraise<br>• to give up: a Gale Seed |
| Three rings at once | Instead of just one. No stacking: for damage, only the best bonus counts, and the drawbacks remain. |
| Attack while transformed | A or B uses the creature's attack:<br>• Octorok: a rock<br>• Moblin: an arrow<br>• Like Like: a mouth that swallows<br>• Subrosian: fire (once you have Ember Seeds)<br>• Old-school Link: a sword beam |
| Bombchus dropped by enemies | Once you have had some, enemies sometimes drop Bombchus instead of bombs. |
| Seed tree in Goron Mountain | In Seasons: Pegasus Seeds, and one more destination for Gale Seeds. |
| **Display and lettering** | |
| European or American rooms | Nintendo had changed four rooms for Europe. Europe (default) or America:<br>• the bush next to the lever of the bridge (Ages)<br>• the furniture in one house (Ages)<br>• one enemy in two dungeons, one per game |
| Tight letters | Letters follow each other without wide gaps: dialogues take fewer lines, and so does the text of the Start menu. The letters themselves are unchanged. An idea from ShadowOne333's Redux versions. |
| Game icon in the status bar | Hourglass in Ages, sun in Seasons, next to the rupees. |
| Status bar at the bottom | Chosen **in the game**, with the language. Like Link's Awakening (top by default): the bar is at the bottom wherever it shows (game, Start menu, ring appraisal, time travel ripples) and the rest moves up. |
| Combined title screen | Logo, AGES and SEASONS banners on a diagonal over an orange / blue background. Otherwise, the Ages title. |

Options are ROM bytes (table at `$3FF0`, signature `ZOCFROPT` at `$3FE0`, see
`fr/options.json`): the page writes them according to the checkboxes, the game
reads them. One ROM, one patch, 5 languages.

The language and the place of the bar, chosen in the game, are kept in the memory of the
cartridge (bank 2, `$BFF0`), apart from the saves.

## Separate games

At the top of the page, the **Separate games** choice doesn't merge the games:
Oracle of Ages and/or Oracle of Seasons stay two separate games, in the chosen
language, with the options that make sense without merging (status bar at the
bottom, Advance shop, heart pieces on the map, 100% tracker without the
secrets; options table `ZOCHUDOP` at `$3FE0`). One European ROM is
enough (one patch per game and language, `docs/patches/hud/`).

Like the combined version, these games are built on the American code (the 2020
oracles-disasm disassembly, `hack/hud-bottom` branch of the fork, `oracles-hud`
folder) with the European texts and images; the bar comes from the combined
version. Build: `./build_hud_all.sh`.

## How it's made

| What | How |
| --- | --- |
| The 5 languages in one ROM | `fr/make_langs.py`: English at the usual place of the disassembly, the four others in `oracles-disasm/lang/<language>/`; it runs the scripts below for each. Settings page: `fr/make_settings.py` (flags, `fr/reglages.txt`) and `code/crossworldSettings.s`. |
| Text (≈ 4,100) | `fr/make_fr_text.py --lang=xx` dumps the chosen language from the EU ROMs (actual order: EN FR DE IT ES, see `fr/lang.py`). The ~60 texts added by the hack are copies of texts from the other game. Project-specific texts: `fr/extra_text.yaml`, in 5 languages. |
| Images containing words | `fr/import_fr_gfx.py --lang=xx`: menus, file select, save, Game Over, secrets, dungeon title cards, "To be continued" (5-language headers of the EU ROMs). `fr/make_progress_title.py`: the title of the Progress screen, with the letters of these images. |
| Secret list | `fr/make_secret_names.py --lang=xx`: names in Farore's list (translated in the EU ROMs) and the secrets tracker texts. |
| AGES / SEASONS menu | `fr/patch_newgame_menu.py`: menu letters drawn on the buttons, for all 5 languages. |
| Font | `fr/import_fr_font.py`: European font (extra accented glyphs). |
| Title, icons | `fr/import_title.py` (`fr/title_combined.png`, see `fr/title_src/`), `fr/make_hud_icons.py`. |
| Code | Branch [`fr/crossworld1`](https://github.com/soaresden/oracles-disasm/tree/fr/crossworld1) of the fork: 3rd text base (the translations don't fit in the US text addressing), options, menus, icons, warning, automatic secrets, markers, secrets tracker (Farore's list moved out of bank 2), fixes. |
| Tests | `fr/test_tout.py` runs them all, 4 at a time (`python fr/test_tout.py out fr,de`). `fr/test_items.py` (PyBoy): in both games, every item given the way the game does, with a level of 0, dungeon items (map, compass, keys) in all 8 dungeons, then after a round trip between the games; checks the inventory and the menu display. `fr/fuzz_menus.py`: random presses in the menus (map, Select, Vasu shortcut, tracker, rings) watching that no item appears or disappears. `fr/test_completion.py`: Progress screen and map hearts. `fr/test_settings.py`: language and bar chosen in the game, kept after switching off. `fr/test_secrets_max.py`: Farore's return secrets and Tingle with items already maxed out, low health beep beyond 16 hearts. `fr/test_fins.py`: ending of both games, what it writes in the save. `fr/test_gasha.py`: Gasha Seeds from afar (list, map, planting, harvest). `fr/test_anneaux.py`: the 64 rings appraised on the spot. `fr/test_fee.py`: the Great Fairy refills all the hearts, up to 25. `fr/test_texte_menu.py`: the tight letters of the Start menu, frame by frame. `fr/test_page.html`: the web page fits the screen, with no scrolling, at 17 sizes. `build.sh` stops if bank 0 (shared by both games) differs between Ages and Seasons. |
| Page pictures | `fr/make_previews.py` (screenshots) and `fr/make_gifs.py` (animated pictures), played in PyBoy. |
| Release | `fr/make_release.py`: 160×144 screenshots and zip (patch, readme, ROM joining scripts). |
| Patches | `fr/bps.py`, `fr/make_patches.py`: one BPS patch, from "Ages EU ROM + Seasons EU ROM" to the final ROM (`docs/patches/`). |

## Building it yourself (Windows)

Requirements: [MSYS2](https://www.msys2.org/) in `C:\msys64` (with `cmake`,
`make`, `mingw-w64-x86_64-gcc`), Python 3 with `pip install pyyaml pillow`, and
at the root the two European ROMs + `Legend of Zelda, The - Oracle of Ages (USA).gbc`
(for the font). From Git Bash:

```bash
./setup.sh
```

```bash
./build.sh
```

The ROM goes to `out/combined.gbc` (or `OUT_NAME=...`). To generate the 5
languages again, build, and remake the patch and the pictures of the page:

```bash
./build_all.sh
```

`NO_LANGS=1` keeps the languages already generated, `NO_PREVIEWS=1` doesn't remake the pictures.

## Credits

- [oracles-disasm](https://github.com/Stewmath/oracles-disasm) (Stewmath and contributors) and its crossworld hack (branch `poc/crossworld1`, Daniel Jianoran), credited on the title screen.
- **pixelarchivist**: combined title screen, door floor tiles, status bar icons, idea of the door in the Maku Tree.
- **d0k3**: research and list to make 100% possible in a single playthrough, and to reduce grinding.
- **ShadowOne333** (Oracles Redux): idea of the tight letters.
- **999sian**: status bar at the bottom (code run after the DMA queue), 2 MiB MBC3 build.
- **Metalaria**: compatibility with EverDrive GB X7 save states.
- Nintendo's official translations, taken from the European ROMs.
- [zoragen-wpf](https://github.com/kabili207/zoragen-wpf) (kabili207): list of the secret exchanges between the games.
- [Force GBA Enhanced Mode](https://www.romhacking.net/hacks/3580/) patch: idea for the Advance shop option.

## Status

- Tested in an emulator: full intro, title, new game in both orders, travel
  between games, shortcut, icons, warning, automatic secrets, reward markers,
  secrets tracker, bottom status bar.
- 100% tracker and map hearts: tested in both games by `fr/test_completion.py`
  (counts, lists of what is missing, pages, hearts shown on the map), and played
  on a handheld.
- The crossworld hack itself is still a proof of concept (see
  `oracles-disasm/crossworld_todo.md`): a few known graphical bugs.
- Status bar at the bottom: tested outdoors, indoors, with text boxes, during
  screen scrolling, in the Start menu, the ring appraisal and a wave effect, in
  both games.
