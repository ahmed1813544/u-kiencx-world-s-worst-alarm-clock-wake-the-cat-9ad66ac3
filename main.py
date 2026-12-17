#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

Draws one funny, caption-free picture with only the Python standard
library: a tiny red alarm clock straining on tiptoe to wake an
impossibly sleepy orange cat, which refuses to budge. No text anywhere.

Writes /output/entry.png (1024x1024, under 1 MiB).
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
SS = 2  # supersampling factor for smooth edges


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, ss):
        self.w, self.h, self.ss = w, h, ss
        self.buf = bytearray(w * ss * h * ss * 3)

    def _put(self, x, y, r, g, b):
        if 0 <= x < self.w * self.ss and 0 <= y < self.h * self.ss:
            i = (y * self.w * self.ss + x) * 3
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b

    def circle(self, cx, cy, r, color):
        cx, cy, r = cx * self.ss, cy * self.ss, r * self.ss
        x0, x1 = int(cx - r), int(cx + r)
        y0, y1 = int(cy - r), int(cy + r)
        rr = r * r
        for y in range(y0, y1 + 1):
            dy = y - cy
            dx = math.sqrt(max(0.0, rr - dy * dy))
            for x in range(int(cx - dx), int(cx + dx) + 1):
                self._put(x, y, *color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * self.ss, cy * self.ss, rx * self.ss, ry * self.ss
        x0, x1 = int(cx - rx), int(cx + rx)
        y0, y1 = int(cy - ry), int(cy + ry)
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            for x in range(int(cx - dx), int(cx + dx) + 1):
                self._put(x, y, *color)

    def poly(self, pts, color):
        pts = [(x * self.ss, y * self.ss) for x, y in pts]
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x0, y0p = pts[i]
                x1, y1p = pts[(i + 1) % n]
                if (y0p <= y < y1p) or (y1p <= y < y0p):
                    t = (y - y0p) / (y1p - y0p)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self._put(x, y, *color)

    def line(self, x0, y0, x1, y1, width, color):
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length < 0.001:
            self.circle(x0, y0, width / 2, color)
            return
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0, y0, width / 2, color)
        self.circle(x1, y1, width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * r / 6))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2, color)

    def ring(self, cx, cy, r, width, color):
        self.arc(cx, cy, r, 0, 2 * math.pi, width, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        self.poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
                   (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)],
                  color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x1 - r, y1 - r), (x0 + r, y1 - r)):
            self.circle(cx, cy, r, color)

    def downsample(self):
        out = bytearray(W * H * 3)
        sw = W * SS
        for y in range(H):
            for x in range(W):
                r = g = b = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * sw + x * SS) * 3
                    for dx in range(SS):
                        i = base + dx * 3
                        r += self.buf[i]
                        g += self.buf[i + 1]
                        b += self.buf[i + 2]
                o = (y * W + x) * 3
                n = SS * SS
                out[o] = r // n
                out[o + 1] = g // n
                out[o + 2] = b // n
        return bytes(out)


# ---------------------------------------------------------------- png
def write_png(path, rgb, w, h):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- palette
CREAM = (255, 233, 196)
PEACH = (255, 214, 160)
FLOOR = (222, 164, 92)
FLOOR_LINE = (198, 138, 66)
SKY = (178, 222, 245)
SUN = (255, 214, 64)
WHITE = (255, 255, 255)
FRAME = (250, 246, 238)
ORANGE = (245, 154, 60)
ORANGE_D = (217, 122, 31)
CREAM_CAT = (255, 226, 178)
PINK = (240, 130, 150)
PINK_NOSE = (224, 96, 120)
DARK = (60, 42, 32)
PILLOW = (143, 179, 224)
PILLOW_D = (110, 148, 198)
BLANKET = (96, 150, 205)
RUG = (214, 120, 110)
RED = (226, 59, 59)
RED_D = (178, 32, 32)
GOLD = (255, 196, 66)
GOLD_D = (214, 150, 30)
BLACK = (40, 32, 28)
BLUE = (70, 140, 210)
WATER = (126, 200, 227)
GREY = (120, 110, 105)
STEEL = (160, 165, 175)


# ---------------------------------------------------------------- scene
def draw(c):
    # --- wall gradient (bands) ---
    bands = 48
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(CREAM[k] + (PEACH[k] - CREAM[k]) * t)
                    for k in range(3))
        c.poly([(0, i * H / bands), (W, i * H / bands),
                (W, (i + 1) * H / bands + 1), (0, (i + 1) * H / bands + 1)],
               col)
    # --- floor ---
    c.poly([(0, 830), (W, 830), (W, H), (0, H)], FLOOR)
    for y in (872, 920, 968):
        c.line(0, y, W, y, 3, FLOOR_LINE)

    # --- window, top left, morning sun ---
    c.rrect(56, 56, 296, 276, 18, FRAME)
    c.rrect(72, 72, 280, 260, 10, SKY)
    c.circle(150, 140, 42, SUN)
    for a in range(0, 360, 45):
        r0 = math.radians(a)
        c.line(150 + 52 * math.cos(r0), 140 + 52 * math.sin(r0),
               150 + 68 * math.cos(r0), 140 + 68 * math.sin(r0), 7, SUN)
    c.line(176, 72, 176, 260, 8, FRAME)
    c.line(72, 166, 280, 166, 8, FRAME)
    # sunbeams on the wall
    c.poly([(300, 120), (330, 120), (430, 300), (400, 300)], (255, 240, 190))
    c.poly([(300, 170), (322, 170), (400, 330), (378, 330)], (255, 240, 190))

    # --- rug ---
    c.ellipse(560, 905, 430, 72, RUG)
    c.ellipse(560, 905, 350, 52, (232, 148, 138))

    # --- tipped bucket + puddle (the clock already tried water) ---
    c.ellipse(150, 936, 95, 20, WATER)
    c.ellipse(150, 936, 60, 12, (168, 220, 240))
    # bucket lying on its side
    c.poly([(96, 906), (150, 872), (196, 908), (150, 946)], (150, 150, 158))
    c.poly([(96, 906), (150, 872), (168, 886), (116, 922)], (176, 176, 184))
    c.ellipse(150, 872, 30, 10, (110, 110, 118))
    c.ellipse(150, 872, 18, 6, (70, 70, 78))
    # a few drops escaping the bucket
    for cx, cy, r in ((210, 922, 6), (228, 930, 4), (196, 940, 5)):
        c.circle(cx, cy, r, WATER)

    # --- bed / pillow the cat sleeps on ---
    c.ellipse(600, 800, 360, 96, PILLOW_D)
    c.ellipse(600, 782, 360, 92, PILLOW)
    c.ellipse(600, 758, 330, 62, (178, 205, 236))
    # blanket fold across the bottom
    c.poly([(250, 838), (950, 838), (950, 872), (250, 872)], BLANKET)
    c.line(250, 838, 950, 838, 4, (76, 124, 180))

    # --- dream bubble: the cat dreams of a fish ---
    c.circle(700, 470, 26, WHITE)
    c.circle(752, 420, 34, WHITE)
    c.circle(830, 350, 74, WHITE)
    c.ring(830, 350, 74, 6, (200, 200, 200))
    # fish inside the bubble
    c.ellipse(830, 350, 42, 20, (96, 178, 220))
    c.poly([(868, 350), (898, 330), (898, 370)], (70, 150, 195))
    c.circle(806, 344, 5, BLACK)
    c.arc(852, 350, 12, -1.2, 1.2, 4, (70, 150, 195))

    # --- cat: big orange tabby curled in a ball, fast asleep ---
    # tail wrapped snugly around the body, resting on the pillow
    c.arc(640, 720, 175, 0.05, 2.5, 40, ORANGE)
    c.arc(640, 720, 175, 0.5, 1.0, 40, ORANGE_D)
    c.arc(640, 720, 175, 1.5, 1.9, 40, ORANGE_D)
    c.arc(640, 720, 175, 2.15, 2.45, 40, ORANGE_D)
    c.circle(640 + 175 * math.cos(2.5), 720 + 175 * math.sin(2.5), 20, ORANGE)
    # body
    c.ellipse(640, 730, 235, 128, ORANGE)
    c.ellipse(640, 760, 200, 92, CREAM_CAT)
    # back stripes
    for x, w in ((520, 16), (600, 18), (680, 16), (760, 14)):
        c.arc(x, 660, 120, 1.15, 1.9, w, ORANGE_D)
    # head, resting on paws, facing left toward the clock
    c.circle(430, 690, 98, ORANGE)
    # ears (left one yanked sideways by the clock)
    c.poly([(352, 622), (316, 548), (392, 596)], ORANGE)
    c.poly([(360, 606), (338, 566), (380, 592)], PINK)
    c.poly([(486, 600), (520, 528), (540, 606)], ORANGE)
    c.poly([(496, 592), (514, 552), (526, 596)], PINK)
    # head stripes
    c.arc(430, 690, 88, 3.6, 4.4, 10, ORANGE_D)
    c.arc(430, 690, 88, 4.7, 5.4, 10, ORANGE_D)
    # closed eyes: blissful curved lids
    c.arc(392, 682, 24, 0.15, math.pi - 0.15, 7, DARK)
    c.arc(472, 682, 24, 0.15, math.pi - 0.15, 7, DARK)
    # nose + sleepy smile
    c.poly([(424, 716), (448, 716), (436, 732)], PINK_NOSE)
    c.arc(436, 730, 16, 0.25, math.pi - 0.25, 6, DARK)
    # whiskers
    for y0, y1 in ((700, 688), (716, 714), (730, 738)):
        c.line(352, y0, 300, y1, 4, (255, 250, 240))
        c.line(520, y0, 572, y1, 4, (255, 250, 240))
    # paws tucked under the chin
    c.ellipse(392, 782, 42, 20, CREAM_CAT)
    c.ellipse(478, 782, 42, 20, CREAM_CAT)
    c.line(392, 766, 392, 796, 4, ORANGE_D)
    c.line(478, 766, 478, 796, 4, ORANGE_D)

    # --- the alarm clock: tiny, furious, on tiptoe ---
    # straining legs
    c.line(300, 700, 288, 748, 10, BLACK)
    c.line(330, 700, 344, 748, 10, BLACK)
    c.ellipse(286, 750, 16, 7, BLACK)
    c.ellipse(346, 750, 16, 7, BLACK)
    # bells on top, ringing hard (domes: body covers their lower halves)
    c.circle(286, 612, 34, GOLD)
    c.circle(344, 612, 34, GOLD)
    c.circle(286, 612, 34, GOLD)
    c.circle(344, 612, 34, GOLD)
    # hammer between the bells
    c.line(315, 596, 315, 560, 8, STEEL)
    c.circle(315, 556, 10, STEEL)
    # motion arcs around the bells
    c.arc(252, 600, 52, 2.6, 3.9, 6, GOLD_D)
    c.arc(378, 600, 52, 5.5, 0.4 + 2 * math.pi, 6, GOLD_D)
    c.arc(315, 600, 78, 3.5, 4.5, 6, GOLD_D)
    # body
    c.circle(315, 668, 66, RED)
    c.circle(315, 668, 52, WHITE)
    c.ring(315, 668, 52, 5, RED_D)
    # clock face: 7 o'clock, wake-up time
    for a in range(12):
        r0 = math.radians(a * 30)
        c.line(315 + 40 * math.cos(r0), 668 + 40 * math.sin(r0),
               315 + 46 * math.cos(r0), 668 + 46 * math.sin(r0), 5, BLACK)
    c.line(315, 668, 315 - 22, 668 - 26, 7, BLACK)   # hour hand ~7
    c.line(315, 668, 315 + 30, 668 - 4, 6, BLACK)    # minute hand ~12
    c.circle(315, 668, 7, RED_D)
    # panicked face squeezed onto the clock face: wide eyes above the hands
    c.circle(292, 636, 11, WHITE)
    c.circle(338, 636, 11, WHITE)
    c.circle(294, 638, 5, BLACK)
    c.circle(336, 638, 5, BLACK)
    # open shouting mouth
    c.ellipse(315, 700, 12, 8, (90, 20, 20))
    # sweat drops
    c.circle(262, 636, 6, BLUE)
    c.circle(368, 630, 5, BLUE)
    # arm yanking the cat's ear
    c.line(360, 640, 344, 592, 11, RED)
    c.line(344, 592, 326, 556, 11, RED)
    c.circle(324, 552, 9, RED)
    # other arm waving a tiny hand-bell at the cat
    c.line(272, 648, 232, 612, 11, RED)
    c.circle(228, 608, 9, RED)
    c.poly([(214, 600), (246, 600), (230, 566)], GOLD)
    c.circle(230, 560, 7, GOLD_D)
    c.arc(196, 590, 34, 2.4, 3.8, 5, GOLD_D)
    c.arc(262, 586, 30, 5.6, 0.7 + 2 * math.pi, 5, GOLD_D)
    # shaking speed lines behind the clock
    c.line(232, 660, 206, 660, 5, (190, 170, 150))
    c.line(236, 690, 212, 694, 5, (190, 170, 150))
    c.line(398, 660, 420, 656, 5, (190, 170, 150))


def main():
    c = Canvas(W, H, SS)
    draw(c)
    rgb = c.downsample()
    out = "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except OSError:
        out = "entry.png"
    size = write_png(out, rgb, W, H)
    print(out, size, "bytes", W, "x", H)


if __name__ == "__main__":
    main()
