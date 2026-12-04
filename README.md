# THE WORLD TODAY — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page that sums up the world's news of
**Friday 4 December 2026** in a single image — an entry for the
[make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204).

## The front page

- **Lead:** Kyiv mall hit — 4 killed. A Russian strike hits a shopping
  centre in Kyiv's Obolon district, the third straight day of daytime
  attacks on the capital. 4 killed at the mall, 12 wounded, 20 in
  hospital; 24 killed across Ukraine on Wednesday.
- **Six more stories:** 500 troops for Gaza in 60 days (Gen. Jeffers,
  ISF to Rafah); at least 38 dead in Papua; strongest El Niño on record;
  India passes 3 landmark bills; quake 5.5 shakes Turkey; UN seeks
  $2.8bn to fight famine in the Horn of Africa.
- **Also:** Nepal toll 5,366; 24 killed across Ukraine; Gukesh draws
  game 7; EU accuses Meta; Riyadh debris injures 4; Nikkei 61,767 +0.22%.

Every fact on the page was verified from live news sources on
4 December 2026 (AP, Reuters, Al Jazeera, UN, WMO, Amnesty).

## How it works

`main.py` is a single Python program using only the standard library.
It draws the whole front page — masthead, illustrated lead scene,
headlines, story boxes, ALSO strip and footer — with a built-in 5x7
bitmap font, and encodes the result as a PNG with `zlib` + `struct`.
No network, no third-party packages. The output is deterministic:
two runs produce byte-identical files.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024x1024, ~22 KB)
```

## License

MIT — see [LICENSE](LICENSE).
