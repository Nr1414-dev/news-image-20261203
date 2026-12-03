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

## Status: TEMPLATE — DUMMY DATA

This commit is the **layout template** built on the morning of 3 December
2026, before the day's news exists. Every story in this image is clearly
marked DUMMY placeholder text. The real stories are locked on 4 December
2026 at 08:00 WIB and this image is rebuilt with them before submission.
Do not mistake this template for the final entry.

## Layout

- `entry.png` — the rendered front page (1024x1024 PNG, under 990 KiB).
- `main.py` — Python 3.13 standard-library-only entry point: validates
  `entry.png` (exists, non-empty, PNG signature + IHDR CRC, within the
  1 MiB / 1024x1024 gate) and copies it to `/output/entry.png`
  (`MAKEFUN_OUTPUT_DIR` outside the grader), then verifies the written
  file byte-for-byte and sets it world-readable (0o644). No network, no
  clock, no randomness, no third-party library; two runs are byte-identical.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
