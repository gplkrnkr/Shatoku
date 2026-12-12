# Ṣaṭoku

A 6×6 Sudoku trainer for Android and the web, built to make you a faster solver.
The name comes from **ṣaṭ (षट्)**, Sanskrit for six.

<p>
  <img src="store/screenshots/shot1.png" width="200" alt="A fresh Medium puzzle">
  <img src="store/screenshots/shot2.png" width="200" alt="Assist mode drawing a band-logic move">
  <img src="store/screenshots/shot3.png" width="200" alt="An Extreme locked-number hint in dark mode">
</p>

**Play in your browser:** https://gplkrnkr.github.io/shatoku/

## What it does

- Unlimited puzzles, generated on the device, each with exactly one solution and solvable by logic alone
- Four levels. Extreme puzzles cannot be finished with singles: they need pairs or locked numbers
- Hints that name the technique and highlight the cells involved
- **Assist mode**: after 10 seconds without a move, the board draws the next step with lines, rings and crosses
- Notes, a timer, and a logbook with best and recent times per level
- Light and dark themes; fully offline; no ads, accounts or permissions

## Repo layout

| Path | What it is |
| --- | --- |
| `src/shatoku.html` | The game: markup, styles, puzzle generator, logic solver, hints and Assist mode, in one file |
| `src/fonts/` | Bundled fonts (Baloo 2, Mukta, Spline Sans Mono) so the dotted letters and Devanagari render offline |
| `scripts/build_web.py` | Builds the offline page into `docs/` |
| `docs/` | The built page (served by GitHub Pages) and the privacy policy |
| `android/` | The Android shell: one WebView activity, written in smali, built without Gradle |
| `store/` | Play Store icon, feature graphic, screenshots and listing text |

## Build

Web only:

```bash
python3 scripts/build_web.py      # writes docs/index.html
```

Android bundle and APK (needs Java 17+, Python 3 with Pillow, curl, unzip, zip):

```bash
export SHATOKU_KEYSTORE=/path/to/shatoku-upload.jks
export SHATOKU_KEY_PASS='your keystore password'
android/build.sh 2 1.1            # versionCode, versionName
```

The script downloads pinned versions of apktool and bundletool on first run, then writes
`android/dist/Shatoku.aab` (upload to Play) and `android/dist/Shatoku.apk` (install directly).
Bump the version code on every Play upload. The signing key is never stored in this repo.

## How the puzzles work

The generator fills a random valid grid, then removes clues one at a time, keeping a removal
only if the puzzle still has a unique solution and the logic solver can still finish it.
Easy, Medium and Hard use singles only. Extreme also allows locked numbers and naked pairs,
and is kept only when singles alone get stuck.

## Credits

Inspired by the daily 6×6 puzzles on LinkedIn. Not affiliated with LinkedIn.

Code under the MIT License. Fonts under the SIL Open Font License 1.1 (see `src/fonts/licenses/`).
