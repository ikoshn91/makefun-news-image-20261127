# makefun-news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ikoshn91/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ikoshn91/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up the world's news of Friday 27 November 2026 — a "World Frontpage": 40 dated stories across 10 regions, 13 illustrated lead cards with vector scenes drawn in code, a UTC timeline strip, a world map with numbered pins, per-story trust tags (OFFICIAL / REPORTED / CLAIM / CONFIRMED) with a HOW SURE legend, a big-numbers strip, and a DATE CHECK box listing other-days' stories that were left out. Top stories: EU summit backs Ukraine loan but no final deal, China stocks surge, New Zealand hung parliament 65–65.

## Run it

```sh
python3 gen_image.py entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`gen_image.py` (Python + Pillow, run locally) draws `entry.png` (1024×1024, deterministic — two runs write identical bytes). `main.ts` (Node 22, standard library only, no network) copies `entry.png` to the output directory.

---

<sub>Entered on [make.fun](https://make.fun/?ref=5jsjgqpa&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
