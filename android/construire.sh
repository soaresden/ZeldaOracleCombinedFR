#!/bin/bash
# Fabrique l'appli Android. Step-by-step guide in English: android/README.md
#   bash android/construire.sh [numéro] [-essai]
# L'appli ne contient aucun jeu, seulement les patchs de docs/patches : elle demande les deux ROM (Europe) à la
# première ouverture. (No game inside, only the patches: the app asks for the player's own two ROMs.)
# La version est celle du manifeste des patchs (docs/patches/manifest.json). numéro : celui qu'Android compare,
# toujours plus grand ; tiré de la version et de REVISION si on n'en donne pas (2.2.1, révision 1 -> 202011).   -essai : pour la mise au point
# Réglages (settings) : ANDROID_HOME  APP_ID  APP_NAME  KEYSTORE  KEYSTORE_PASS_FILE  OUT
# La clé doit rester la même : sans elle, Android refuse les mises à jour (elle n'est pas sur GitHub).
REVISION=1     # +1 quand l'appli change sans que le jeu change de version (app-only change: add 1)
set -e
arret() { echo "$1" >&2; echo "(guide: android/README.md)" >&2; exit 1; }
absolu() { case "$1" in ''|/*|[A-Za-z]:*) printf '%s' "$1";; *) printf '%s/%s' "$PWD" "$1";; esac; }
for v in KEYSTORE KEYSTORE_PASS_FILE OUT; do printf -v "$v" '%s' "$(absolu "${!v}")"; done
cd "$(dirname "$0")"
# (sous Windows, les outils Android veulent des chemins C:/… ; ailleurs, on ne touche à rien)
chemin() { if command -v cygpath >/dev/null; then cygpath -m "$1"; else printf '%s' "$1"; fi; }

ESSAI=; NUMERO=
for a in "$@"; do case "$a" in -essai) ESSAI=-essai;; *[!0-9]*) arret "Usage: bash android/construire.sh [version code] [-essai]";; *) NUMERO="$a";; esac; done
VERSION="$(sed -n 's/^ *"version": *"\([0-9.]*\)".*/\1/p' ../docs/patches/manifest.json)"
[ -n "$VERSION" ] || arret "Pas de version dans docs/patches/manifest.json / no version there"
NUMERO="${NUMERO:-$(printf '%s' "$VERSION" | awk -F. -v r="$REVISION" '{ print ($1 * 10000 + $2 * 100 + $3) * 10 + r }')}"

# Les outils
SDK="${ANDROID_HOME:-/d/Android/sdk}"; command -v cygpath >/dev/null && SDK="$(cygpath -u "$SDK")"
BT="$SDK/build-tools/35.0.0"; JAR="$SDK/platforms/android-35/android.jar"
[ -d "$BT" ] && [ -f "$JAR" ] || arret "SDK Android incomplet / Android SDK not found or incomplete in $SDK: build-tools;35.0.0 and platforms;android-35 are needed (set ANDROID_HOME)"
if [ -n "$JAVA_HOME" ]; then J="$JAVA_HOME"; command -v cygpath >/dev/null && J="$(cygpath -u "$J")"; PATH="$J/bin:$PATH"; fi
for o in java javac jar; do command -v $o >/dev/null || arret "Il manque $o / $o not found: install a JDK (17 or later)"; done

# La clé
KEYSTORE="${KEYSTORE:-$PWD/cle.jks}"; KEYSTORE_PASS_FILE="${KEYSTORE_PASS_FILE:-$PWD/cle.txt}"
[ -f "$KEYSTORE" ] && [ -f "$KEYSTORE_PASS_FILE" ] || arret "Pas de clé de signature / no signing key: $KEYSTORE + $KEYSTORE_PASS_FILE. Make your own, once."

T="$(mktemp -d)"; W="$(chemin "$T")"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/assets/jeu/patches" "$T/assets/jeu/previews" "$T/cls" "$T/dex"

# La page de l'appli, et ce qu'elle partage avec la page web : les patchs, les options et leurs images
cp -r jeu/. "$T/assets/jeu/"
cp ../docs/options.json "$T/assets/jeu/"
cp ../docs/patches/manifest.json ../docs/patches/{en,fr,de,it,es}.bps "$T/assets/jeu/patches/"
cp ../docs/previews/*.{png,gif} "$T/assets/jeu/previews/"
! find "$T/assets" -iname '*.gb*' -o -iname '*.sav' | grep . || arret "Un jeu dans l'appli ? / a ROM inside the app?"

# Le nom affiché
if [ -n "$APP_NAME" ]; then
  N="$(printf '%s' "$APP_NAME" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/"/\&quot;/g; s/[\\&|]/\\&/g')"
  sed "s|android:label=\"[^\"]*\"|android:label=\"$N\"|" AndroidManifest.xml > "$T/AndroidManifest.xml"
else cp AndroidManifest.xml "$T/"; fi

"$BT/aapt2" compile --dir res -o "$W/res.zip"
"$BT/aapt2" link ${ESSAI:+--debug-mode} ${APP_ID:+--rename-manifest-package "$APP_ID"} -o "$W/a.apk" -I "$(chemin "$JAR")" --manifest "$W/AndroidManifest.xml" \
  --min-sdk-version 26 --target-sdk-version 35 --version-code "$NUMERO" --version-name "$VERSION" "$W/res.zip"
javac -encoding UTF-8 -source 8 -target 8 -Xlint:-options -Xlint:-deprecation -nowarn -bootclasspath "$(chemin "$JAR")" -d "$W/cls" java/fr/soaresden/zeldaoracles/Jeu.java
jar cf "$W/cls.jar" -C "$W/cls" .
java -cp "$(chemin "$BT/lib/d8.jar")" com.android.tools.r8.D8 --release --min-api 26 --lib "$(chemin "$JAR")" --output "$W/dex" "$W/cls.jar"
# (par jar : sous Windows, aapt2 écrit des chemins avec des \ qu'Android ne sait pas lire)
jar uf0 "$W/a.apk" -C "$W" assets/jeu -C "$W/dex" classes.dex
OUT="${OUT:-$PWD/../out/livraisons/ZeldaOracles-android$ESSAI.apk}"
mkdir -p "$(dirname "$OUT")"
"$BT/zipalign" -f 4 "$W/a.apk" "$W/b.apk"
java -jar "$(chemin "$BT/lib/apksigner.jar")" sign --ks "$(chemin "$KEYSTORE")" --ks-pass "file:$(chemin "$KEYSTORE_PASS_FILE")" --v4-signing-enabled false --out "$(chemin "$OUT")" "$W/b.apk"
java -jar "$(chemin "$BT/lib/apksigner.jar")" verify --verbose "$(chemin "$OUT")" | head -4
ls -l "$OUT"
