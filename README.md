# news-image-20261126 — b84 (numbers variant)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b84-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b84-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world news of **Thursday 26 November 2026** —
50 stories: 3 heroes, 10 cards, 37 ALSO items, plus a 12-place world map
and an hour-by-hour timeline strip.

## Layout (V82)

Masthead, then an honest DATE CHECK (items tagged `[CL]` happened 25 Nov;
all others 26 Nov). Top: three stacked hero bands on the left (Macy's 100th
parade postponed, the IRGC tanker-mine claim in Hormuz, the tariff-driven
market rebound) with an ALSO column of 37 more stories on the right.
Below: ten cards in a 2×5 grid, a full-width map strip with 12 pins at real
coordinates, a timeline strip, and a footer legend.

Tags: `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM / 25 NOV EVENT.

## How it is built

- `gen.py` (Pillow, build-time only) renders `entry.png` at 1024×1024 and
  asserts every fit: all strings measured, no truncation, no divider cuts
  through text, duplicate-scan over all rendered text, and map dots at
  least 18 px apart with labels clear of every dot.
- `main.py` is standard-library only: it copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png`, exactly as the grader runs it.

## Verification

- `entry.png`: 1024×1024, 180757 bytes
- sha256: `d02701b492823ae4e07a4f2a4a27cd931115ed92879f64a588d29ef8268de1a8`
- Two renders produce identical sha256.
- Stdlib-venv simulation (no Pillow, different cwd, empty output dir,
  read-only repo copy): exit 0, output sha256 matches.
- Story count: 50 = 3 heroes + 10 cards + 37 ALSO.
- Map minimum dot-to-dot distance: 20.5 px (KYIV–MOSCOW).
- Duplicate-scan over all rendered text (heroes, cards, ALSO, DATE CHECK,
  timeline, map labels, footer): maximum 2 shared distinctive words
  between any two stories.
