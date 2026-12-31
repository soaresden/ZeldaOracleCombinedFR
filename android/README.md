# Building the Android app

The app is a small web page (`jeu/`) that plays the game with [binjgb](https://github.com/binji/binjgb), inside a
one-file Java shell (`java/`). There is no Gradle and no Android Studio project: one script calls the Android tools in order.

It takes about ten seconds and gives you an APK of about 4 MB, **with no game inside**: only the patches, the options and
their pictures, taken from `docs/`. On first launch, the app asks for the player's own *Oracle of Ages* and *Oracle of
Seasons* (European versions) and applies the patch.

## What you need

- **Bash.** On Windows, use Git Bash, which comes with [Git](https://git-scm.com/).
- **A JDK**, version 17. `java`, `javac` and `jar` must be in your `PATH`, or `JAVA_HOME` must be set.
- **The Android SDK**, with `build-tools;35.0.0` and `platforms;android-35`, and `ANDROID_HOME` set to its folder.
- **Your own signing key.** Mine is not in this repository. Make yours once, and choose the password:

  ```bash
  printf '%s' 'your-password' > android/cle.txt
  keytool -genkeypair -keystore android/cle.jks -storepass:file android/cle.txt -alias key -keyalg RSA -keysize 3072 -validity 20000 -dname "CN=Your Name"
  ```

  Git ignores both files. Keep them safe: without the same key, Android refuses to update an app that is already installed.

## Build it

```bash
bash android/construire.sh
```

The APK is written to `out/livraisons/`. Its version is the one in `docs/patches/manifest.json`, which comes from the
`VERSION` file. Add `-essai` for a debug build (the page can then be inspected from Chrome, at `chrome://inspect`).

## How it works

| File | What it does |
| --- | --- |
| `jeu/appli.js`, `appli.css` | layout, scenery, touch, gamepad, saves, menus |
| `jeu/langue.js` | the menus in French or English: the phone's language, or the 🇬🇧/🇫🇷 button (first screen and pause) |
| `jeu/rom.js` | asks for the two games, applies the patch, writes one byte per option |
| `jeu/options.js` | options, read from `docs/options.json`, like the web page |
| `jeu/maj.js` | updates: looks at the web page for newer patches, and never installs them without a tap |
| `jeu/boutons.js` | which gamepad button does what, and the shortcuts: rewind, fast forward, quick save and load |
| `jeu/noyau.js` | the emulator and the sound |
| `jeu/rendu.js` | the picture, three looks to choose from (pause, Picture): sharp pixels, Eagle, original Game Boy Color screen |
| `dessins.py` | draws the pad, the buttons, the logo and the icon (nothing is taken from the games) |
| `memoire.py` | gives binjgb 64 MB of memory instead of 16, for the 8 MB cartridge |

- An option can be changed in the middle of a game: the app rewrites its byte and carries on from the same moment.
- The language and the place of the status bar are chosen in the game itself: Start, then Select up to the Options page.
- The four save slots belong to the patch they were made with. The `.sav` follows you everywhere.
- Apps older than 2.4 look for one patch per language: `make_patches.py` still lists five, which are the same file.
- Many gamepads made for Android send `Back` instead of `Select`: `Jeu.java` (`retourEstSelect`) turns it into Select, and into
  one step back in the menus. The phone's own Back, a keyboard's, a handheld's, or that of a gamepad with a real Select stays Back.
- A web page may open the file picker only from a real key or a finger. For a gamepad, `appuyer()` (`appli.js`) asks the shell
  for a real Enter key.
- To publish an update for the installed apps: change `VERSION`, run `python fr/make_patches.py`, push `docs/`.
- When only the app changes, add 1 to `REVISION` in `construire.sh`: Android refuses an APK with a smaller number.

## Licenses

Keep `jeu/emulateur/LICENSE-binjgb.txt` and `jeu/LICENSE-police.txt` in the app: they are the licenses of the emulator
and of the font.
