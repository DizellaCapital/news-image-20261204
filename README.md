# THE WORLD TODAY — Friday 4 December 2026 (v2)

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/DizellaCapital/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-page newspaper front page that sums up the world's news of
**Friday 4 December 2026** in a single image — an entry for the
[make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204).

## The front page (v2)

- **Lead:** Kyiv mall hit — 4 killed. A Russian strike hits a shopping
  centre in Kyiv's Obolon district, the third straight day of daytime
  attacks on the capital. 4 killed, 12 wounded, 20 in hospital.
- **Numbers strip:** 4 killed in Kyiv · 500 Gaza troops · 38 dead in
  Papua · 5.5 Turkey quake · $2.8bn UN famine aid · Nikkei 61,767.
- **Ten stories, each with its own drawn scene:** 500 troops for Gaza
  in 60 days; a tanker burns after hitting a sea mine in Hormuz
  (5 tankers hit mines in 3 days); at least 38 dead in Papua;
  strongest El Niño on record; India passes 3 landmark bills;
  quake 5.5 shakes Turkey; UN seeks $2.8bn to fight famine;
  Nepal toll jumps to 5,366; Kim arrives in Beijing; the US jobs
  report is due today (86K expected, jobless 4.1%).
- **Map:** where it happened — Kyiv, Gaza, Hormuz, Ankara, Delhi,
  Kathmandu, Beijing, Papua, Washington, Nairobi.
- **Also:** UAE quits the Sudan Quad · EU accuses Meta · Riyadh debris
  injures 4 · Gukesh draws game 7 · ADB $350m.

Every fact on the page was verified from live news sources on
4 December 2026 (Reuters, AP, WMO, UN, Newsquawk, and others).

## How it works

`main.py` is a single Python program using only the standard library.
It draws the whole front page — masthead, numbers strip, illustrated
lead scene, headlines, ten story boxes with mini-scenes, the world map
band and footer — with a built-in 5x7 pixel font, and encodes the
result as a PNG with `zlib` + `struct`. No network, no third-party
packages. The output is deterministic: two runs produce byte-identical
files.

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
# writes /output/entry.png (1024x1024)
```

## License

MIT — see [LICENSE](LICENSE).
