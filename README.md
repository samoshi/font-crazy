# Dead Circuit II: Aftershock

**[Play in your browser](https://samoshi.github.io/font-crazy/)**

A first-person shooter inside a colour OpenType font. Type **WW** to enter the first room, then **WWFF** to take down the sentry ahead. Backspace rewinds a turn.

![Two sentries in Brine](proof/vivaldi-room.png)

| Keys | Action |
| --- | --- |
| W / S | Move forward / back |
| A / D | Turn left / right |
| Q / E | Strafe left / right |
| F | Shoot the adjacent cell ahead |
| K / O | Take the violet key underfoot / open the gate ahead |
| R | Restart |

Clear both sectors. Gold restores ammo and mint restores health. Sentries lock on at one cell and attack if you stay. Find the key in southwest Brine, then face the southeast gate to enter [Ember](proof/vivaldi-ember.png). At the 512-letter limit, press Ctrl+A then R to start a fresh replay.

## How it works

The text is the save file. Each edit makes the font replay your commands through OpenType glyph substitutions (`rlig`). A turn expands into 28 working glyphs that track position, inventory, enemies, health, score and the ending. The generator raycasts the rooms ahead of time. The shaper picks a view, drops the old turns and stacks colour glyphs for sprites, radar, weapon and digits. The page uses one text input. Its only JavaScript places the caret at the end once. With scripts disabled, press End before playing.

## Measurements

| Metric | Result |
| --- | ---: |
| Walkable cells / viewpoints / sentries | 120 / 480 / 10 |
| Screen / viewport | 224 × 128 / 224 × 104 |
| Glyphs / GSUB lookups | 8,232 / 1,003 |
| TTF / WOFF2 bytes | 7,026,900 / 479,268 |
| Median shaping at 80 / 162 / 512 letters | 3.44 / 7.06 / 20.99 ms |

Windows measurements from 28 December 2026. Timings cover full native reshaping with HarfBuzz 15.0.0, excluding browser painting. The 162-letter [winning run](proof/vivaldi-win.png) ended with 40 HP and two rounds. The 512-letter sample includes repeated turns after crossing the gate.

On 28 December 2026 the live GitHub Pages URL loaded Aftershock.woff2 in Vivaldi and ran **WWWWFF** to 90 HP, 2 rounds and 200 points, shown in the [live screenshot](proof/pages-live.png). The page had no console errors, no failed requests and no bad responses. Rebuilding from the staged scripts matched both checked-in font files byte for byte.

| Engine | Last matching replay | First observed mismatch |
| --- | ---: | ---: |
| Vivaldi 8.3, Chromium 156 | 65,536 | None tested beyond |
| Chromium 161 | 65,536 | None tested beyond |
| Firefox 162 | 32,760 | [32,761](proof/firefox-32761.png) |
| DirectWrite on Windows | 1,170 | 1,171 |

Stress tests removed the page cap and compared pasted replays with equivalent short ones. Browser checks compared screenshots. DirectWrite checks compared visible glyph IDs. These are sample results, not guaranteed limits. The final artwork adjustment moved the end banners below the radar. The shaping rules stayed identical.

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
