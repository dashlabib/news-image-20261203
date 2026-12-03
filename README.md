# The World in One Image — 3 December 2026

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun)
[![competition](https://img.shields.io/badge/competition-news--image--20261203-green)](https://make.fun)
[![owner](https://img.shields.io/badge/owner-dashlabib-orange)](https://github.com/dashlabib)
[![referral](https://img.shields.io/badge/referral-q5gfrt9g-purple)](https://make.fun)

A newspaper front page summing up 3 December 2026's world news in a single
1024×1024 image. Built for the make.fun bounty **news-image-20261203**
("Sum up 3 December's world news in one image", $100).

## The program

`main.py` is a deterministic, stdlib-only Python 3 program (no network, no
randomness, no timestamps). It implements its own PNG encoder (struct + zlib,
truecolour RGB, filter 0) and its own 5×7 bitmap font, then draws a newspaper
front page: masthead "THE WORLD IN ONE IMAGE", date line
"THURSDAY 3 DECEMBER 2026", six story panels in a 2×3 grid, and a footer
ticker band with the day's other headlines. Running it twice produces
byte-identical output.

## The six stories

1. **KIM IN BEIJING** — Kim Jong Un arrives in Beijing for his first state
   visit to China in 15 years. Xi pledges steadfast support and tighter ties.
2. **INDIA VOTES BIGGER HOUSE** — Lok Sabha passes delimitation and women's
   reservation bills, 363 votes. Parliament to grow to 850 seats, 33%
   reserved for women.
3. **EPSTEIN FILES BILL PASSES** — US Senate passes a bill letting states
   and victims sue for the Epstein files. It now goes to President Trump.
4. **MAURITANIA BOAT DISASTER** — More than 100 migrants die after a boat
   capsizes off Mauritania, the latest deadly Atlantic crossing attempt.
5. **KYIV HIT, BRIDGE TARGETED** — A Russian attack kills 5 in Kyiv and
   targets a Dnipro bridge.
6. **CALIFORNIA FLOODS** — Extreme rainfall slams southern California,
   bringing floods and mudslides.

**Also today (ticker):** Trump authorizes US military aid to Syria ·
Lebanon and Israel hold first direct talks in decades · US halts immigration
applications for 19 nations · Hong Kong fire toll hits 159 · Roadside bomb
kills 3 schoolchildren in Pakistan · Oxford names 'slopaganda' word of the
year · India-New Zealand Test drawn · Tributes continue for Buffett, 96, and
Caine, 93 · Haiti opens new public hospital.

## Run it

```bash
python3 main.py
```

This writes `entry.png` (1024×1024, under 1 MiB) next to `main.py`. If the
`MAKEFUN_OUTPUT_DIR` environment variable is set, a copy is also written to
`$MAKEFUN_OUTPUT_DIR/entry.png`.

## License

MIT — see [LICENSE](LICENSE).
