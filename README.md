🇬🇧 [English version](README.en.md)

# Zelda Oracle of Ages + Seasons « Combined » — en 5 langues

Le hack **crossworld** de [oracles-disasm](https://github.com/Stewmath/oracles-disasm)
(branche `poc/crossworld1`) réunit Oracle of Ages et Oracle of Seasons dans une
seule ROM de 8 Mo : objets des deux jeux utilisables partout, passage d'un jeu
à l'autre par la boutique de Vasu. Il n'existait qu'en anglais (US).

Ce dépôt le traduit en **anglais, français, allemand, italien et espagnol** en
reprenant la traduction officielle de Nintendo dans les ROMs européennes, et
ajoute des améliorations de confort qu'on choisit à la génération.

> **Base américaine.** Le jeu reste construit sur la **version américaine** : le
> code est celui du désassemblage oracles-disasm (fait à partir des ROMs US),
> dans lequel on remet les textes et les images des ROMs européennes. La ROM
> générée contient **les 5 langues** : on choisit la sienne au premier démarrage.

## 👉 Fabriquer sa ROM : [la page web](https://soaresden.github.io/ZeldaOracleCombinedFR/)

On y dépose ses deux ROMs **Europe** (Oracle of Ages et Oracle of Seasons,
En,Fr,De,Es,It ; en `.gbc` ou directement en `.zip`), on coche les options, et la
page fabrique la ROM dans le navigateur (rien n'est envoyé). Aucune ROM n'est
distribuée ici.

**La langue et la place de la barre d'état se choisissent dans le jeu** :

- au premier démarrage, le jeu les demande ;
- ensuite : menu Start, puis Select jusqu'à la page Options ;
- ou garder Select appuyé pendant les logos du démarrage.

La version **Cartouche flash 2 Mo (MBC3)** contient les deux jeux dans la
langue de ton choix parmi les cinq, avec toutes les options, même les lettres
resserrées. Il n'y a pas la place pour les cinq langues : c'est la seule où la
langue se choisit sur la page.

## Sur Android : [l'appli](https://github.com/soaresden/ZeldaOracleCombinedFR/releases/latest/download/ZeldaOracles-android.apk)

![L'appli : l'écran titre, les options, le jeu en paysage](android/captures.png)

- Elle demande tes deux ROMs **Europe** une seule fois, puis fabrique le jeu toute seule (aucun jeu dedans).
- Toutes les options se changent à tout moment, sans perdre sa partie ; la langue et la barre, dans le jeu.
- Écran tactile ou manette (boutons au choix, retour en arrière, avance rapide), 4 sauvegardes instantanées, import et export du `.sav`.
- Les nouvelles versions du jeu s'installent depuis la pause.

Pour la fabriquer soi-même : [android/README.md](android/README.md) (en anglais).

## Ce qui est toujours inclus

- **Nouvelle partie : AGES ou SEASONS.** On choisit le jeu par lequel on
  commence : l'écran montre l'ordre (Ages puis Seasons, ou l'inverse), et chaque
  fichier de sauvegarde aussi. Le second jeu est une **partie liée** (comme avec le code de l'autre
  jeu) : on garde la vraie fin (Twinrova, Ganon).
- **Bouton « Héros »** : une fois les deux jeux finis, un troisième bouton
  apparaît à la création d'une partie, comme le « code du Héros » des jeux
  d'origine : on commence avec un cœur de plus et l'Anneau de la Victoire
  à faire évaluer. (Deuxième jeu fini avant la v2.2 ? Il suffit de rebattre
  Ganon : les jeux d'origine n'enregistrent pas cette fin.)
- **Intro du second jeu** : la première fois qu'on passe dans l'autre jeu, son
  intro se joue normalement (le hack d'origine la sautait pour Seasons). Comme
  dans les jeux d'origine, la partie liée commence avec l'épée en bois (pas de
  bouclier : Impa le donne dans Ages, il s'achète dans Seasons).
- **Inventaire commun** (principe du hack crossworld) : à chaque changement de
  jeu, Link garde tout ce qu'il a (objets, cœurs, rubis, graines, bagues,
  niveaux, objets clés). Ce qu'on obtient dans un jeu se retrouve dans l'autre.
- **Corrections du hack d'origine** : laisser l'intro aller jusqu'au bout
  faisait planter le jeu (écran « Game Boy Color only ») ; les objets clés
  utilisés (potion bue, noix Tuni, minerais, Livre des Sceaux, gants de Ricky…)
  revenaient après deux changements de jeu ; un objet à niveaux (plume,
  boomerang…) dont le niveau valait 0 s'affichait comme un autre objet (la plume
  en lance-pierres) : il est montré niveau 1 et son niveau est réparé ; dans
  Ages, ramasser une carte de donjon ne l'enregistrait pas et modifiait le
  1er objet de l'inventaire (la pelle devenait une plume) ; en changeant de jeu,
  seule une partie des bagues obtenues et de la boîte à bagues passait, et les
  bagues pas encore estimées étaient perdues ; l'icône du jeu dans la barre et
  celles des portes de Vasu pouvaient être remplacées par les graphismes d'une
  boutique ; dans Ages, les arbres à graines montraient des chiffres de la barre
  d'état à la place de l'arbre ; en changeant de jeu, le nom et le caractère du
  gamin et l'identifiant de la partie (ce que portait le code de liaison des jeux
  d'origine) n'étaient pas repris, et les rubis, le temps de jeu et les compteurs
  n'étaient copiés qu'à moitié (199 rubis devenaient 99).

On change de jeu par la boutique de Vasu : la porte de gauche mène à Ages, celle
de droite à Seasons (dans un des deux jeux, l'une des deux ramène en ville).

## Ton expérience de jeu (les mods à cocher sur la page)

| Option | Effet |
| --- | --- |
| **La porte entre les deux jeux** | |
| Porte vers l'autre jeu | Deux réglages. **Où** : chez Vasu (par défaut), chez Farore (dans l'Arbre Mojo, on l'atteint en avançant dans chaque aventure) ou les deux. **Quand** : dès le début (par défaut), ou après la première aventure ; dans la partie liée, elle est toujours ouverte. Comme les jeux d'origine : chez Vasu + après la première aventure. |
| Raccourci carte vers Vasu | Sur la carte (Select), A sur la case de Vasu propose d'aller dans sa boutique, devant la porte. Proposé seulement s'il y a une porte chez Vasu. |
| Avertissement partie liée | La 1re fois qu'on part dans l'autre jeu sans avoir fini l'aventure, le jeu demande confirmation. Proposé seulement si la porte s'ouvre dès le début. |
| Icônes des portes | Sablier (vers Ages) et soleil (vers Seasons) gravés sur la dalle devant les portes. |
| **Les codes entre les deux jeux** | |
| Codes transmis tout seuls | Plus besoin de recopier les codes : quand un personnage demande le code donné dans l'autre aventure, il est transmis tout seul (Farore aussi). |
| Récompenses des codes sur la carte | Un cercle clignote sur la carte :<br>• première aventure finie : là où un personnage a un objet à donner<br>• partie liée : chez Farore, quand un code de retour est prêt |
| **Finir à 100 %** | |
| Rien n'est perdu pour toujours | Dans les jeux d'origine, finir un jeu avant l'autre fermait des lieux et faisait perdre 4 anneaux. Ici, une seule partie suffit pour tout trouver :<br>• Grotte du Héros : ouverte dès la première aventure (dans Seasons, la seconde grotte remplace la première une fois ses 3 coffres ouverts)<br>• Mers des Tempêtes d'Ages : les deux s'ouvrent, la seconde après le départ des pirates<br>• 4 anneaux perdus : donnés en plus par Mamamu, Plen, le maître plongeur et la fée du temple<br>• Anneau de la Victoire : donné par Vasu une fois Ganon vaincu<br>D'après les recherches de d0k3. |
| Écran Progression | Un écran de plus dans le menu Start : Select, après la 3e page. Ce que tu as déjà, et le pourcentage total :<br>• quarts et réceptacles de cœur<br>• essences<br>• anneaux<br>• quête d'échange, et où aller ensuite<br>• codes entre les jeux<br>A sur une ligne montre ce qui manque, avec la case de la carte (◄ ► pour les pages). Sur les codes : où en est chacun des 10 (pas encore reçu, récompense à récupérer, Farore à voir, terminé) ; dans la première aventure, cette liste s'ouvre une fois celle-ci finie. |
| Quarts de cœur sur la carte | Un cœur clignote sur la carte du monde partout où un quart de cœur attend encore (grottes : sur la case de l'entrée) ; il disparaît une fois pris. |
| Terre meuble sur la carte | Une pousse clignote sur la carte là où on peut encore planter une Graine Gasha (cases déjà visitées seulement). |
| **Confort de jeu** | |
| Moins de répétition | • Vasu : évalue tous les anneaux à la suite (B maintenu pour arrêter)<br>• Anneau au hasard : d'abord un qu'on n'a pas<br>• Quarts de cœur : plus fréquents chez Maple (x4 ; elle le ramasse aussi plus tard) et dans les noix Gasha (x2)<br>• Anneau des rubis : 5 000 rubis au lieu de 10 000<br>• Anneaux des pancartes et de l'évaluation : 50 au lieu de 100<br>• Danse des Gorons : 2 fautes permises, et le prix est l'anneau qui manque<br>Liste de d0k3. |
| Boutique Advance | Ouvre la boutique réservée à la Game Boy Advance (Lynna dans le passé, Horon dans Seasons), sans éclaircir les couleurs comme le vrai mode GBA. Idée reprise du patch [Force GBA Enhanced Mode](https://www.romhacking.net/hacks/3580/). |
| Scènes répétées plus courtes | • Harpe et flûte : presque 3 fois plus vite<br>• Voyage dans le temps : 5 secondes au lieu de 11<br>• Changement de saison : 2 fois plus rapide |
| Graine Vent dans un donjon | Ramène à l'entrée du donjon, sans rien perdre de ce qu'on y a fait. Le jeu le dit quand on obtient ses premières Graines Vent. |
| Nager sans marteler les touches | Costume de sirène (Ages) : garder la direction appuyée suffit. |
| Pas de bip quand il reste peu de cœurs | Coupe le son répété des derniers cœurs. |
| **Du jeu en plus** | |
| Grotte des boss | Une aventure finie : un portail s'ouvre à l'entrée de son tout premier donjon (Ages : Sentier Bojo, Seasons : Grotte du Héros).<br>• les 8 boss à la suite, dans leurs vraies salles<br>• entre deux : 3 cœurs, des bombes et des graines<br>• à la fin : un anneau à faire évaluer<br>• pour abandonner : une Graine Vent |
| Trois anneaux à la fois | Au lieu d'un seul. Pas de cumul : pour les dégâts, seul le meilleur bonus compte, et les défauts restent. |
| Attaquer quand on est transformé | A ou B lance l'attaque de la créature :<br>• Octorok : une pierre<br>• Moblin : une flèche<br>• Like Like : une bouche qui avale<br>• Subrosien : du feu (dès qu'on a des Graines Braise)<br>• Link d'autrefois : un rayon d'épée |
| Des Missiles laissés par les ennemis | Une fois qu'on en a eu, les ennemis laissent parfois des Missiles (Bombchus) à la place de bombes. |
| Arbre à graines au mont Goron | Dans Seasons : des Graines Pégase, et une arrivée de plus pour les Graines Vent. |
| **Affichage et écriture** | |
| Salles d'Europe ou d'Amérique | Nintendo avait retouché quatre salles pour l'Europe. Europe (par défaut) ou Amérique :<br>• l'arbuste à côté du levier du pont (Ages)<br>• les meubles d'une maison (Ages)<br>• un ennemi dans deux donjons, un par jeu |
| Lettres resserrées | Les lettres se suivent sans grand vide entre elles : les dialogues tiennent sur moins de lignes, le texte du menu Start aussi. Le dessin des lettres ne change pas. Idée des versions Redux de ShadowOne333. |
| Icône du jeu dans la barre | Sablier dans Ages, soleil dans Seasons, à côté des rubis. |
| Barre d'état en bas | Se choisit **dans le jeu**, avec la langue. Comme dans Link's Awakening (en haut par défaut) : la barre est en bas partout où elle s'affiche (jeu, menu Start, évaluation des bagues, ondulations des voyages dans le temps) et le reste remonte. |
| Écran titre combiné | Logo, bandeaux AGES et SEASONS en diagonale sur fond orange / bleu. Sinon, titre d'Ages. |

Les options sont des octets de la ROM (table à `$3FF0`, signature
`ZOCFROPT` à `$3FE0`, voir `fr/options.json`) : la page les écrit selon les
cases cochées, le jeu les lit. Une seule ROM, un seul patch, 5 langues.

La langue et la place de la barre, choisies dans le jeu, sont gardées dans la mémoire de
la cartouche (banque 2, `$BFF0`), à part des sauvegardes.

## Jeux séparés

En haut de la page, le choix **Jeux séparés** ne fusionne pas les jeux : Oracle
of Ages et/ou Oracle of Seasons restent deux jeux séparés, dans la langue
choisie, avec les options qui ont du sens sans la fusion (barre d'état en bas,
boutique Advance, quarts de cœur sur la carte, suivi 100 % sans les secrets ;
table d'options `ZOCHUDOP` en `$3FE0`). Une seule ROM
européenne suffit (un patch par jeu et par langue, `docs/patches/hud/`).

Comme le combined, ces jeux sont construits sur le code américain
(désassemblage oracles-disasm de 2020, branche `hack/hud-bottom` du fork,
dossier `oracles-hud`) avec les textes et images européens ; la barre vient du
combined. Compilation : `./build_hud_all.sh`.

## Comment c'est fait

| Quoi | Comment |
| --- | --- |
| Les 5 langues dans une ROM | `fr/make_langs.py` : l'anglais à la place habituelle du désassemblage, les quatre autres dans `oracles-disasm/lang/<langue>/` ; il appelle les scripts ci-dessous pour chacune. Page de réglages : `fr/make_settings.py` (drapeaux, `fr/reglages.txt`) et `code/crossworldSettings.s`. |
| Textes (≈ 4 100) | `fr/make_fr_text.py --lang=xx` extrait la langue choisie des ROMs EU (ordre réel : EN FR DE IT ES, voir `fr/lang.py`). Les ~60 textes ajoutés par le hack sont des copies de textes de l'autre jeu. Textes propres au projet : `fr/extra_text.yaml`, en 5 langues. |
| Images avec du texte | `fr/import_fr_gfx.py --lang=xx` : menus, sélection de fichier, sauvegarde, Game Over, secrets, cartes-titres des donjons, « À suivre… » (en-têtes à 5 langues des ROMs EU). `fr/make_progress_title.py` : le titre de l'écran Progression, avec les lettres de ces images. |
| Liste des secrets | `fr/make_secret_names.py --lang=xx` : noms de la liste de Farore (traduits dans les ROMs EU) et textes du suivi des codes. |
| Menu AGES / SEASONS | `fr/patch_newgame_menu.py` : lettres du menu posées sur les boutons, pour les 5 langues. |
| Police | `fr/import_fr_font.py` : police européenne (glyphes accentués en plus). |
| Titre, icônes | `fr/import_title.py` (`fr/title_combined.png`, voir `fr/title_src/`), `fr/make_hud_icons.py`. |
| Code | Branche [`fr/crossworld1`](https://github.com/soaresden/oracles-disasm/tree/fr/crossworld1) du fork : 3e base de texte (la VF ne tient pas dans l'adressage US), options, menus, icônes, avertissement, codes automatiques, marqueurs, suivi des codes (liste de Farore déplacée hors de la banque 2), corrections. |
| Tests | `fr/test_tout.py` les lance tous, 4 à la fois (`python fr/test_tout.py out fr,de`). `fr/test_items.py` (PyBoy) : dans les deux jeux, chaque objet donné comme le jeu le fait, avec un niveau 0, objets de donjon (carte, boussole, clés) dans les 8 donjons, puis après un aller-retour entre les jeux ; vérifie l'inventaire et l'affichage du menu. `fr/fuzz_menus.py` : appuis au hasard dans les menus (carte, Select, raccourci Vasu, suivi, bagues) en surveillant qu'aucun objet n'apparaisse ou ne disparaisse. `fr/test_completion.py` : écran Progression et cœurs sur la carte. `fr/test_settings.py` : langue et barre choisies dans le jeu, gardées après extinction. `fr/test_secrets_max.py` : secrets de retour de Farore et Tingle avec un équipement déjà au maximum, bip de vie faible au-delà de 16 cœurs. `fr/test_nage.py` : la nage avec le costume de sirène, en tapotant et en gardant la direction appuyée, option coupée puis active. `fr/test_fins.py` : fin des deux aventures, ce qu'elle écrit dans la sauvegarde. `fr/test_gasha.py` : graines Gasha à distance (liste, carte, plantation, récolte). `fr/test_anneaux.py` : les 64 anneaux évalués sur place. `fr/test_fee.py` : la Grande Fée remplit tous les cœurs, jusqu'à 25. `fr/test_texte_menu.py` : les lettres resserrées du menu Start, image par image. `fr/test_page.html` : la page web tient dans l'écran, sans défilement, sur 17 tailles. `build.sh` s'arrête si la banque 0 (commune aux deux jeux) diffère entre Ages et Seasons. |
| Images de la page | `fr/make_previews.py` (captures) et `fr/make_gifs.py` (images animées), jouées dans PyBoy. |
| Publication | `fr/make_release.py` : captures 160×144 et zip (patch, lisez-moi, scripts pour coller les ROMs). |
| Patchs | `fr/bps.py`, `fr/make_patches.py` : un patch BPS, de « ROM Ages EU + ROM Seasons EU » vers la ROM finale (`docs/patches/`). |

## Compiler soi-même (Windows)

Prérequis : [MSYS2](https://www.msys2.org/) dans `C:\msys64` (avec `cmake`,
`make`, `mingw-w64-x86_64-gcc`), Python 3 avec `pip install pyyaml pillow`, et
à la racine les deux ROMs Europe + `Legend of Zelda, The - Oracle of Ages (USA).gbc`
(pour la police). Depuis Git Bash :

```bash
./setup.sh
```

```bash
./build.sh
```

La ROM sort dans `out/combined.gbc` (ou `OUT_NAME=...`). Pour regénérer les 5
langues, compiler, et refaire le patch et les images de la page :

```bash
./build_all.sh
```

`NO_LANGS=1` garde les langues déjà générées, `NO_PREVIEWS=1` ne refait pas les images.

## Crédits

- [oracles-disasm](https://github.com/Stewmath/oracles-disasm) (Stewmath et contributeurs) et son hack crossworld (branche `poc/crossworld1`, Daniel Jianoran), crédité sur l'écran titre.
- **pixelarchivist** : écran titre combiné, dalles des portes, icônes de la barre, idée de la porte dans l'Arbre Mojo.
- **d0k3** : recherches et liste pour rendre le 100 % possible en une seule partie, et pour réduire la répétition.
- **ShadowOne333** (Oracles Redux) : idée des lettres resserrées.
- **999sian** : barre d'état en bas (code exécuté après la file DMA), version MBC3 2 Mo.
- **Metalaria** : compatibilité avec les sauvegardes instantanées de l'EverDrive GB X7.
- Traductions officielles de Nintendo, reprises des ROMs européennes.
- [zoragen-wpf](https://github.com/kabili207/zoragen-wpf) (kabili207) : liste des échanges de codes entre les jeux.
- Patch [Force GBA Enhanced Mode](https://www.romhacking.net/hacks/3580/) : idée de l'option Boutique Advance.

## État

- Testé dans un émulateur : intro complète, titre, nouvelle partie dans les
  deux ordres, passage entre les jeux, raccourci, icônes, avertissement,
  codes automatiques, marqueurs de récompense, suivi des codes, barre en bas,
  choix de la langue.
- Écran Progression et cœurs sur la carte : testés dans les deux jeux par
  `fr/test_completion.py` (comptes, listes de ce qui manque, pages, cœurs
  affichés sur la carte), et joués sur console.
- Le hack crossworld lui-même reste une preuve de concept (voir
  `oracles-disasm/crossworld_todo.md`) : quelques bugs graphiques connus.
- Barre d'état en bas : testée en extérieur, en intérieur, avec les boîtes de
  texte, pendant les défilements d'écran, dans le menu Start, l'évaluation des
  bagues et un effet d'ondulation, dans les deux jeux.
