# Aftershock v2 | 2026-12-28 19:35 CET (+01:00)

Written before the v2 map, generator or font changes. Baseline is Aftershock v1
at public 2018d96 (local 26db206): 2 sectors, 120 walkable cells, 480 poses,
10 sentries, 10 pickups, 28 working slots, 8,232 glyphs, 7,026,900 TTF bytes,
479,268 WOFF2 bytes, 74,534 GSUB bytes and 1,003 lookups. Its README records
11.365 ms median shaping at 256 letters and 21.439 ms at 512. Engine limits were
65,536 in Vivaldi and Chromium, 32,760 of 32,761 in Firefox and 1,170 of 1,171
in DirectWrite.

## Gameplay

- Four 15 by 12 sectors, 14 sentries split 3/4/4/3, 12 pickups (seven ammo and
  five health), one key, six two-way gates and 34 working slots per command.
- Expect 215 to 240 walkable cells once sentry cells are cleared, about 54 to
  60 per sector. Expect 860 to 960 poses and the same number of view glyphs
  before any deduplication.
- Living sentries refuse entry. Expect every sector to need at least one sentry
  kill before its forward gate is reachable, and the key and boss to be locked
  behind sentry chokepoints. Predict the reachability check finds no bypass
  with all sentries alive.
- A move into a living sentry is expected to stay in place, still trigger the
  adjacency warning or damage, and show a clear BLOCKED BY SENTRY banner.

## Size

- Predict 8.5 to 11.5 MB TTF and 0.8 to 1.0 MB WOFF2, under the 12 MB and 1 MB
  ceilings. Predict 11,000 to 15,000 glyphs, far below the 65,536 cap.
- The half-unit box scale (512 units per em), greedy rectangle merging, one
  shared empty glyph and one merged projection pass should carry the extra
  views. Predict no fatal GSUB offset overflow.
- Predict the static build will leave less than 0.6 MB under 12 MB after
  keeping Firefox and DirectWrite margins, so the moving enemy is likely cut.
  If the TTF lands below 11.2 MB and shaping still passes, try one simple
  2-cell patroller; predict it adds 0.2 to 0.5 MB.

## Shaping

- Predict 6.5 to 9.5 ms median at 256 letters on the full combat state, below
  the current 11.365 ms, and 13 to 19 ms at 512 letters.
- Merge 21 projection lookups into one, the 12 pickup lookups plus Refill into
  one, and 14 sentry lookups into one. Predict lookup count falls below 700 and
  GSUB bytes fall below v1's 74,534 even with six more slots per command.

## Engine ceilings

- Predict Vivaldi and Playwright Chromium still match at 65,536 letters.
- Predict Firefox 162 still splits at 32,761.
- Predict DirectWrite drops near 962 to 964 letters, because 32,768 slots divided
  by 34 slots per command is 963.8. The normal page cap stays 512.

Record outcomes and cuts in README.md. Leave these forecasts intact.
