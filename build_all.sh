#!/bin/bash
# Compile la ROM (les 5 langues des ROMs Europe dans une seule cartouche), puis
# fabrique le patch BPS de la page web et de l'appli Android (docs/).
#   ./build_all.sh                  NO_PREVIEWS=1 : sans refaire les images des mods
# Le désassemblage reste en anglais ; les autres langues sont dans oracles-disasm/lang/.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-$(command -v python)}"
export PYTHONIOENCODING=utf-8

[ -n "$NO_LANGS" ] || "$PYTHON" fr/make_langs.py
OUT_NAME=zoc.gbc bash build.sh > out/build.log 2>&1 || { tail -20 out/build.log; exit 1; }

# Copies pour les tests et les images (fr/test_*.py, fr/make_previews.py) : la même ROM, avec sa langue
# donnée d'office (octet $3fd8), et les adresses de cette compilation
"$PYTHON" - <<'PYEOF'
import os
import shutil
rom = bytearray(open('out/zoc.gbc', 'rb').read())
for i, lang in enumerate(['en', 'fr', 'de', 'it', 'es']):
    rom[0x3fd8] = i + 1
    open('out/zoc-%s.gbc' % lang, 'wb').write(rom)
    os.makedirs('out/syms/' + lang, exist_ok=True)
    for game in ('ages', 'seasons'):
        shutil.copyfile('oracles-disasm/%s.sym' % game, 'out/syms/%s/%s.sym' % (lang, game))
PYEOF

"$PYTHON" fr/make_patches.py
[ -n "$NO_PREVIEWS" ] || "$PYTHON" fr/make_previews.py
