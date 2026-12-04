# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Nr1414-dev/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Nr1414-dev/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-day front page that sums up the world's news of **Thursday, 3 December
2026** in a single 1024x1024 image, for the make.fun news-image-20261203
bounty. 40 stories across 5 regions (Americas 9, Europe 9, Asia-Pacific 9,
Middle East & Africa 6, Global / Tech / Science 7), 3 hero scenes + 4
vignettes drawn as flat vector art (no text inside the illustrations), a UTC
timeline (00-23), a pinned world map and the date in four places. All times
UTC; only events that happened or were first reported on 3 December 2026
(UTC) are included.

## Status: FINAL — REAL DATA (locked 4 Dec 2026 08:00 WIB)

This commit is the **final entry**. All 40 stories happened or were first
reported on Thursday, 3 December 2026 (UTC); the list was locked on
4 December 2026 at 08:00 WIB and nothing after that time is included.
Heroes: 1 Tesla AGM (shareholders re-elected Musk, Denholm and Straubel
and approved the $158.36bn advisory pay package), 2 Jensen Huang's
Senate Banking Committee testimony, 3 the close of NVIDIA GTC
Washington. 33 text briefs + 4 picture vignettes (Rassvet launch,
Hormuz mine, Asia rally, energy law) complete the 40.

## Layout

- `entry.png` — the rendered front page (1024x1024 PNG, under 990 KiB).
- `main.py` — Python 3.13 standard-library-only entry point: validates
  `entry.png` (exists, non-empty, under the 990 KiB cap, PNG signature,
  IHDR 1024x1024 + CRC, IEND present, 8-bit RGB/RGBA) and copies it to
  `/output/entry.png` (`MAKEFUN_OUTPUT_DIR` outside the grader), then
  verifies the written file byte-for-byte and sets it world-readable
  (0o644). No network, no clock, no randomness, no third-party library;
  two runs are byte-identical. It refuses to overwrite the source image
  itself and refuses a non-writable output directory.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
