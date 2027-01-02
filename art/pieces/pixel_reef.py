"""Pixel art: a busy coral reef with fish, a crab, and a treasure chest."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel reef"
STILL = 64
FRAMES = 96

STRIPED = pad([
    "      ###       ",
    "#   ##.###.##   ",
    "## ###.###.####  ",
    "######.###.##.## ",
    "######.###.######",
    "## ###.###.##### ",
    "#   ##.###.###  ",
    "      ###       "])
SMALL = pad([
    "#  ###  ",
    "## ##.# ",
    " #######",
    "## #### ",
    "#  ##   "])
PUFFER = pad([
    "    # # #    ",
    "   #######   ",
    " # #+#+#+## #",
    "# +#+#+#+###  ",
    "##+#+#+##..## ",
    "###+#+###..###",
    "##+#+#+####..#",
    "# #+#+#+####  ",
    " # ######### #",
    "   #######   ",
    "    # # #    "])
CRAB = (pad([
    "##         ##",
    "# #       # #",
    " ##  # #  ## ",
    "  # ##### #  ",
    "   #.###.#   ",
    "  #########  ",
    " # ####### # ",
    "#  # # # #  #"]), pad([
    " ##       ## ",
    "# #       # #",
    " ##  # #  ## ",
    "  # ##### #  ",
    "   #.###.#   ",
    "  #########  ",
    "  ######### ",
    " # # # # # # "]))
STAR = pad(["   #   ", "   #   ", "#######", " ##### ", "  ###  ", " ## ## ", " #   # "])


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(12)
    floor = h - 24
    # Light falling from the surface
    base.shade(0, 0, w, 16, lambda x, y: 0.75 - y / 17)
    dune = [floor + 4 * math.sin(x / 19) + 2 * math.sin(x / 7) for x in range(w)]
    for x in range(w):
        base.box(x, dune[x], x, h, 255)
    for _ in range(130):
        x = rng.randrange(w)
        base.dot(x, rng.uniform(dune[x] + 2, h), 0)

    def coral(x, y, long, angle, depth):
        x1, y1 = x + long * math.cos(angle), y + long * math.sin(angle)
        base.line([(x, y), (x1, y1)], 255, 3 if depth > 2 else 2)
        if depth:
            for turn in (-0.5, 0.45):
                coral(x1, y1, long * 0.74, angle + turn, depth - 1)
        else:
            base.disc(x1, y1, 1)

    coral(w * 0.16, floor + 4, 14, -1.6, 4)
    coral(w * 0.87, floor + 5, 11, -1.5, 4)
    # Brain coral and a sponge
    bx, by = w * 0.33, floor + 5
    base.disc(bx, by, 14, 0, 255)
    for r in (10, 6, 2):
        base.draw.arc((bx - r, by - r, bx + r, by + r), 180, 360, fill=255)
    for k, tall in enumerate((15, 23, 11)):
        x = int(w * 0.72) + k * 7
        base.box(x, floor + 4 - tall, x + 5, floor + 5, 0, 255)
        base.box(x + 2, floor + 4 - tall, x + 3, floor + 6 - tall, 0)
    base.sprite(w * 0.44, floor + 14, STAR, swap=True)

    weeds = [(w * f, tall, k) for k, (f, tall) in enumerate(((0.04, 50), (0.075, 36), (0.25, 30), (0.63, 42), (0.67, 28), (0.95, 58), (0.985, 40)))]
    bubbles = [(rng.uniform(0, w), rng.random(), rng.choice((0, 1, 1, 2))) for _ in range(16)]
    # (sprite, height, laps, start, heads left)
    school = [(STRIPED, 0.22, 1, 0.42, False), (STRIPED, 0.36, 1, 0.60, False), (PUFFER, 0.48, 1, 0.55, True)]
    school += [(SMALL, 0.60 + dy, 2, 0.30 + dx, False) for dx, dy in ((0, 0), (0.06, 0.05), (0.07, -0.05), (0.13, 0.01), (0.15, 0.08))]

    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        for x, tall, k in weeds:
            for j in range(tall):
                sway = 3.4 * (j / tall) * math.sin(t * math.tau * 4 - j / 8 + k)
                y = floor + 6 - j
                g.box(x + sway, y, x + sway + 1, y)
                if j % 6 == 3 and j < tall - 4:
                    side = 1 if j % 12 == 3 else -1
                    g.box(x + sway + side * 2, y - 1, x + sway + side * 3, y)
        for x, phase, r in bubbles:
            up = (phase + 2 * t) % 1
            g.disc(x + 2 * math.sin(up * 15), floor - up * floor, r, 0 if r else 255, 255)
        for k, (rows, lane, laps, start, left) in enumerate(school):
            long = len(rows[0])
            u = (start + laps * t) % 1
            x = -long + u * (w + 2 * long)
            if left:
                x = w - x - long
            g.sprite(x, lane * h + 3 * math.sin(t * math.tau * 3 + k), rows, flip=left)
        # The chest opens to let out one big bubble
        cx, cy = int(w * 0.54), int(floor - 3)
        opening = 0.30 < (t * 2) % 1 < 0.62
        lid = 5 if opening else 0
        g.box(cx, cy, cx + 19, cy + 11, 0, 255)
        g.box(cx, cy - 6 - lid, cx + 19, cy - lid, 0, 255)
        g.box(cx + 8, cy - 2, cx + 11, cy + 3, 255)
        for x in (cx + 4, cx + 15):
            g.line([(x, cy - 6 - lid), (x, cy - lid)])
            g.line([(x, cy), (x, cy + 11)])
        if opening:
            g.shade(cx + 1, cy - 4, cx + 18, cy - 1, 0.6)
        rise = ((t * 2) % 1 - 0.34) / 0.6
        if 0 < rise < 1:
            g.disc(cx + 10 + 3 * math.sin(rise * 12), cy - 8 - rise * cy, 4, 0, 255)
            g.dot(cx + 8 + 3 * math.sin(rise * 12), cy - 10 - rise * cy)
        walk = 16 * math.sin(t * math.tau)
        g.sprite(w * 0.78 + walk, floor + 9, CRAB[f // 2 % 2], swap=True)
        yield g.frame(), 150
