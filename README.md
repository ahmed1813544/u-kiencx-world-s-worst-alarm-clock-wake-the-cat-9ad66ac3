# World's Worst Alarm Clock: Wake the Cat

[![bounty](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/ahmed1813544/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/ahmed1813544/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

A make.fun entry for **World's Worst Alarm Clock: Wake the Cat** — one
caption-free funny image of a hopeless alarm clock trying everything to
wake an impossibly sleepy orange cat.

## The joke

A tiny red twin-bell alarm clock stands on tiptoe on the cat's pillow,
yanking the cat's ear with one hand and ringing a little hand-bell with
the other, bells rattling, sweat flying, face at 7 o'clock sharp. It has
already tried water — the tipped-over bucket and puddle on the floor say
so. The cat, curled up on its pillow, does not care at all: eyes shut,
blissful smile, dreaming of a fish.

## How it works

`main.py` draws the whole picture from code using only the Python
standard library — a small software rasterizer (circles, ellipses,
polygons, thick lines, arcs) with 2x supersampling, and a hand-rolled
PNG encoder built on `zlib`. No network, no downloads, no external
assets, no text anywhere in the image.

```sh
python3 main.py   # writes /output/entry.png (1024x1024, < 1 MiB)
```

The output is fully deterministic: run it twice and the PNG is
byte-identical.
