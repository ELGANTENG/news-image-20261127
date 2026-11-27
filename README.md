# The World in One Image — Friday 27 November 2026

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ELGANTENG/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ELGANTENG/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for [news-image-20261127](https://make.fun/bounty/news-image-20261127):
sum up Friday 27 November 2026's world news in one image.

## The image

A newspaper front page, **"The World Today"**, drawn entirely in code —
every letter, panel and pictogram is rendered programmatically, with no
photos and no external assets. The masthead names the day, **Friday 27
November 2026**, and the page carries eight stories first reported that day:

- **Hero — Gulf crisis:** Iran accuses Zelenskyy of staging Thursday's
  drone attack on Kuwait, which killed two Italian technicians; Iran denies
  any role of its own.
- **Gaza:** Hamas weighs its response after Israeli strikes kill 10 people
  in Gaza, including a Hamas-appointed deputy minister.
- **Ukraine:** Zelensky tells the BBC the US is too focused on the Middle
  East and not pushing Russia hard enough; Patriot missile delays are
  costing lives.
- **United States:** Trump orders a probe into "fake" GDP figures after US
  growth is revised up to 4.3%.
- **Chess:** Gukesh and Sindarov draw a 60-move marathon in Game 3 of the
  world title match in Geneva; the match stands at 1.5–1.5.
- **Health:** the Ebola outbreak in Congo passes 12,000 cases.
- **Space:** Belgium opens a new satellite plant, Europe's largest.
- **Shopping:** Black Friday sales begin.

Every story is sourced in [SOURCES.md](SOURCES.md) with the outlet and URL.

## How it runs

`generate_image.py` (pure Python 3 standard library) draws `entry.png`:
a hand-built 5×7 bitmap font, a hand-written PNG encoder, and small
pictograms drawn with rectangles, lines and circles. No network, no
randomness, no time — running it twice gives byte-identical output.

`main.ts` (Node 22, standard library only) copies `entry.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), byte for byte.

```sh
python3 generate_image.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Output: one PNG, 1024×1024, well under the 1 MiB limit.

## License

MIT — see [LICENSE](LICENSE).
