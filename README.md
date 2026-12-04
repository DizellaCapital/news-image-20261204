# THE WORLD IN ONE DAY — Friday 4 December 2026 (v3)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page that sums up the world's news of
**Friday 4 December 2026** in a single image — an entry for the
[make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204).

## The front page (v3)

- **32 sourced stories, 6 continents, 9 regions.**
- **Lead row of three:** Kyiv mourns its dead (a day of mourning as
  the Oasis mall hit kills 4; 13 dead in Kyiv in 2 days); Tehran
  claims a tanker hit a sea mine leaving Hormuz (5 tankers hit mines
  in 3 days); Kim returns home from Beijing by armoured train.
- **Numbers strip:** 25 Kyiv mourns · 500 Gaza troops · 112bn EUR
  weather bill · $52K Bitcoin 2-year low · 86K US jobs due ·
  24h Italy strike.
- **Nine story boxes, each with its own drawn scene:** 500 troops
  for Gaza in 60 days; at least 38 dead in Papua; the EU weather
  bill of 112bn EUR; India passes 3 landmark bills; quake 5.5
  shakes Turkey; Nepal toll jumps to 5,366; the US jobs report is
  due today (86K expected, jobless 4.1%); Italy stops for 24 hours;
  Bitcoin sinks to a 2-year low ($52K, down 11%).
- **Map:** where it happened — Kyiv, Gaza, Hormuz, Ankara, Delhi,
  Kathmandu, Beijing, Papua, Rome, Washington.
- **More on 4 December:** a numbered list of 20 more stories —
  Kim Keon Hee gets 5 years (total 9); Huang grilled by the US
  Senate; the EU accuses Meta; Riyadh debris injures 4; UAE quits
  the Sudan Quad; Gukesh draws game 7; ADB $350m; Nikkei 61,767;
  24 killed across Ukraine on Wednesday; Zelenskyy seeks air
  defences; and more.

Every fact on the page was verified from live news sources on
4 December 2026 (Reuters, AP, WMO, UN, Korea JoongAng Daily,
Morningstar, Nature, and others).

## How it works

`main.py` is a single Python program using only the standard library.
It draws the whole front page — masthead, numbers strip, three lead
boxes, nine story boxes with mini-scenes, the world map band, the
numbered list and footer — with a built-in 5x7 pixel font, and
encodes the result as a PNG with `zlib` + `struct`. No network, no
third-party packages. The output is deterministic: two runs produce
byte-identical files.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024x1024)
```

## License

MIT — see [LICENSE](LICENSE).
