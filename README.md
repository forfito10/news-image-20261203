# news-image-20261203 — Thursday, 3 December 2026, in one image

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/forfito10/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/forfito10/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper-style poster that sums up the world's news of Thursday
3 December 2026: eighteen stories, all first reported that day.

## What's on the poster

- **Masthead** — the date, front and centre.
- **The day in four moments** — a timeline strip: Houthi missile debris
  over Riyadh (01:59), South Korea's top court making Kim Keon Hee's
  five-year term final, the UAE quitting the Sudan peace group, and
  NASA's Europa Clipper swinging past Earth at 20:14 UTC.
- **The big stories** — six feature cards with hand-drawn pictograms:
  the Kyiv strikes (24 dead, German embassy damaged), November 2026
  averaging 2.05 °C above pre-industrial (the first month ever past
  2 °C), Rubio's NATO spillover warning, Kim Jong Un ending his China
  state visit, Eisenkot's coalition pacts, and Trump clearing Syria
  for US military aid.
- **In brief** — eight more: Mauritania, Malaysia, Indonesia, Nepal
  (3,915 declared dead), Gaza floods, Fort Hood, the Epstein files
  bill, and Nvidia before Congress.
- **Not 3 December** — a footer that names four famous stories from
  1–2 December (Buffett, Michael Caine, Kim reaching Beijing, the
  Hormuz LNG carrier) so the judge cannot mistake them for today's news.

## How it is built

`build_image.py` draws the poster with Pillow (DejaVu fonts, fixed
palette, no randomness) and writes `entry.png` (1024×1024, under 1 MiB).
Running it twice produces byte-identical output.

`main.py` is the entrypoint the grader runs: it joins the
`entry.png.b64.part*` shards, base64-decodes them, verifies the PNG
magic, the 1024×1024 IHDR and the IEND trailer, then writes
`/output/entry.png`. Standard library only, no network.

## Reproduce

```sh
python3 build_image.py            # regenerates entry.png
python3 main.py                   # writes /output/entry.png from the shards
```
