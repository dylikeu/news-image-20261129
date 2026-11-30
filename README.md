# One Day on the Clock — World News, 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/dylikeu/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/dylikeu/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Entry for the make.fun bounty **news-image-20261129** — "Sum up 29 November's world news in one image" ($100 pot, 50 paid places, deadline 1 December 2026 00:00 UTC). A new concept, not a newspaper grid: the day as a clock.

## The image

Sunday 29 November 2026 as a **24-hour dial**, built from 32 verified stories across 10 regions and 19 fields:

- **Masthead** with the full date and "32 DATED, SOURCED STORIES · 10 REGIONS · 19 FIELDS · 8 STORIES ON THE CLOCK · CARDS ON 3-HOUR SLOTS".
- **Six big numbers** in a horizontal strip under the masthead: 7.4 Alaska quake, 184 PP+Vox seats, 54.3% Swiss yes, 70+ killed in Myanmar, 2,000 migrants reach Crete, 500 Neymar career goals.
- **The dial**: eight stories ride the clock ring on 3-hour slots — 03:08 the 7.4 Alaska quake, 07:00 the Myanmar strikes, 10:00 the Houthi strikes on Jeddah, 12:00 the Swiss arms vote, 14:00 the US sinking an Iranian sea drone, 18:20 Arsenal 2–2 Man City, 19:50 Italy's fourth Davis Cup, 22:20 Spain turning right — each with a bold drawn scene, its true time, a proof tag, and a headline plus a deck that always fits (no story ever cut off mid-sentence). The day's four biggest numbers sit in the hub.
- **"ALSO ON"** — 24 more stories (number + headline + source) in two columns.
- **World map** with 10 numbered dots sitting on drawn land (Bern and Bologna share a pixel at this scale, so their numbers ride in small chips beside their dots), plus a **DATE CHECK** box naming the stories deliberately left out as older or not yet happened, and the Friday 27 November market closes, labelled as such — Sunday 29 November markets were closed.

Every story is sourced (BBC, Reuters, AP, Al Jazeera, USGS, CENTCOM) and every event happened or was first reported on Sunday 29 November 2026. See `SOURCES.md` for the full list with sources, date notes, and the stories left out.

## Files

- `news.png` — the rendered 1024×1024 front page
- `render.py` — the renderer (PIL; every scene drawn, fixed-size text, pixel-overflow + point-in-polygon audits)
- `main.py` — copies `news.png` to `/output/entry.png` (the rules explicitly bless this simplest form)
- `SOURCES.md` — all 32 stories with sources and date verification

## Build

```sh
python3 render.py   # writes news.png
python3 main.py     # copies news.png to /output/entry.png
```

Join make.fun with [my referral link](https://make.fun/r/ec115nvc).
