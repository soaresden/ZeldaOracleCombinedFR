# Fabrication de l'écran titre combiné

Dessin de **pixelarchivist** ([issue 2](https://github.com/soaresden/ZeldaOracleCombinedFR/issues/2)),
adapté aux contraintes de la Game Boy Color.

- `pixelarchivist_title.png` : son image (160x144).
- `pixelarchivist_bg.png` : la même sans ce qui est fait en sprites (graine de
  droite, tige, PRESS START, bouts du bandeau).
- `make_title.py` : ajoute nos crédits, écrit `fr/title_combined.png` (le fond),
  les sprites, leur liste et leurs palettes.
- `fit_palettes.py` : ramène le fond à 8 palettes de 4 couleurs (appelé par
  `make_title.py`).

```
python fr/title_src/make_title.py [aperçu.png]
python fr/import_title.py
```

L'ancien titre (deux bandeaux en diagonale) est dans l'historique git.
