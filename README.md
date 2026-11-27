# The World in One Day — 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/andikusumah78/news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/andikusumah78/news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126)

A pure-stdlib Python 3.13 program that draws a newspaper front page
summing up the world's news of **Thursday 26 November 2026** in one
1024x1024 image, and writes it to `/output/entry.png`.

## The day's stories

1. **Cairo** — a fuel-tanker explosion on the ring road kills 31.
2. **Trade** — the US proposes new tariffs on 14 economies, up to 20%.
3. **United States** — a storm postpones the 100th Macy's Thanksgiving
   parade to Saturday; 900,000 lose power.
4. **Saudi Arabia** — a Houthi projectile hits the Jazan refinery,
   killing one worker.
5. **Ukraine** — Russian missile and drone strikes hit Kyiv and Kharkiv.
6. **Strait of Hormuz** — sea mines hit two oil tankers near Oman.

Footer ticker: the Dow tops 50,000; the ECB names de Cos; UK migration
falls to its lowest since 1997; NATO flies AWACS over Poland;
Guinea-Bissau delays its vote; 13 die in an Indonesia mine flood.

## Run it

```bash
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program uses only the Python standard library, runs with no
network, and writes byte-identical output on every run.

## Entry

Built for the [make.fun](https://make.fun/bounty/news-image-20261126)
bounty "Sum up 26 November's world news in one image".
