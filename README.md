# Dead Circuit II: Aftershock

**[Play in your browser](https://samoshi.github.io/font-crazy/)**

A first-person shooter inside a colour OpenType font. Four sectors, fourteen hostiles, living enemies that block their cell until you kill them. Type **WW** to enter the first room, then **WWFF** to take down the sentry ahead. Walk into a living sentry and it refuses the step: the frame turns red and **BLOCKED BY SENTRY** appears. Backspace rewinds a turn.

![Start in Brine](proof/vivaldi-start.png)

| Keys | Action |
| --- | --- |
| W / S | Move forward / back |
| A / D | Turn left / right |
| Q / E | Strafe left / right |
| F | Shoot the adjacent cell ahead |
| K / O | Take the violet key underfoot / open the gate ahead |
| R | Restart |

Clear all four sectors: 14 hostiles, 36 hits, 3,600 points. Gold restores ammo and mint restores health. Sentries lock on at one cell and attack if you stay, and a blocked turn still counts as a turn next to that sentry. Find the key in southwest Brine, then face the southeast gates. Gates cross both ways. In Cinder one patroller moves between two cells each turn until you shoot it. At the 512-letter limit, press Ctrl+A then R to start a fresh replay.

![Blocked by sentry in Brine](proof/vivaldi-block.png)

## How it works

The text is the save file. Each edit makes the font replay your commands through OpenType glyph substitutions (`rlig`). A turn expands into 34 working glyphs that track position, inventory, enemies, health, score and the ending. One left-to-right lookup resolves each turn and reads the previous turn to decide blocking and damage. The generator raycasts the rooms ahead of time. The shaper picks a view, drops the old turns and stacks colour glyphs for sprites, radar, weapon and digits. The page uses one text input. Its only JavaScript places the caret at the end once. With scripts disabled, press End before playing.

## Measurements

| Metric | Result |
| --- | ---: |
| Sectors / walkable cells / viewpoints | 4 / 227 / 908 |
| Sentries / hits needed / pickups / gates | 14 / 36 / 12 / 6 |
| Screen / viewport | 224 × 128 / 224 × 104 |
| Glyphs / colour base glyphs / GSUB lookups | 14,096 / 3,131 / 1,697 |
| TTF / WOFF2 bytes | 4,562,552 / 491,440 |
| Median shaping at 80 / 256 / 512 letters, rotations | 6.71 / 18.89 / 40.17 ms |
| Median shaping at 256 letters, winning route | 21.73 ms |

Windows measurements from 28 December 2026. Timings cover full native reshaping with HarfBuzz 15.0.0, excluding browser painting. The 234-letter [winning run](proof/vivaldi-win.png) kills all fourteen hostiles and ends with 20 HP, two rounds and 3,600 points. The 512-letter sample includes repeated turns in Ember after taking the key and a kill.

The [predictions](PREDICTIONS.md) for v2 were committed before the build. Size came in well under the forecast: 4.56 MB TTF against 8.5 to 11.5 MB, so the planned two-cell patroller stayed in. Shaping and table size missed their targets: 18.89 ms at 256 letters against a 6.5 to 9.5 ms forecast, with 1,697 lookups and 244,326 GSUB bytes against forecasts under 700 and under 74,534. A variant that flipped the pose rules to anchor on the previous state gave wrong states in HarfBuzz and was reverted. I shipped at about 21 ms per key instead of chasing the v1 shaping figure.

On 28 December 2026 the live GitHub Pages URL loaded Aftershock.woff2 in Vivaldi at a 1440 by 870 viewport. The replay `rdwwww` tried to walk into a living sentry: the step was refused and HP fell to 90. `ff` from that cell killed the sentry, leaving 80 HP, 2 rounds and 200 points in the [live screenshot](proof/pages-live.png). A following `w` entered the cleared cell. The page had no console errors, no failed requests and no bad responses. Rebuilding from the staged scripts matched both checked-in font files byte for byte.

| Engine | Last matching replay | First observed mismatch |
| --- | ---: | ---: |
| Vivaldi 8.3, Chromium 156 | 65,536 | None tested beyond |
| Chromium 161 | 65,536 | None tested beyond |
| Firefox 162 | 32,760 | [32,761](proof/firefox-32761.png) |
| DirectWrite on Windows | 963 | 964 |

DirectWrite also differed on a 235-letter replay that wins and then presses R. Stress tests removed the page cap and compared pasted replays with equivalent short ones. Browser checks compared screenshots. DirectWrite checks compared visible glyph IDs. These are sample results, not guaranteed limits.

## Rebuild

Use Python 3.12 in a virtual environment. From the repository root run

```sh
python -m pip install -r requirements.txt
python generate.py
```

Open [index.html](index.html) with the fonts beside it. The game also runs offline from the checked-in [TTF](Aftershock.ttf) or [WOFF2](Aftershock.woff2).

## Credits

Better Stack's [There's an AI Hiding in This Font](https://www.youtube.com/watch?v=S16NiG5y6sw) sparked this project. [Slop Sans](https://github.com/context-dot-dev/slopsans) demonstrates contextual glyph substitution while typing. [Fontemon](https://www.coderelay.io/fontemon.html) pioneered using OpenType ligatures to play a game. Aftershock has its own level, rules and artwork.

[MIT licence](LICENSE)
