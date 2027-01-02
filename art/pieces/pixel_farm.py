"""Pixel art: a windmill, a sleepy tractor, and hens on a sunny farm. Black on white."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel farm"
STILL = 55
FRAMES = 60

HEN = (pad([
    "       ## ",
    "#      #.##",
    "##    ### ",
    "######### ",
    " +++####  ",
    "  #####   ",
    "   # #    "]), pad([
    "          ",
    "#         ",
    "##        ",
    "########  ",
    " +++####  ",
    "  ##### ##",
    "   # # #.##"]))
CHICK = pad([" ## ", "#.##", "### ", " #  "])
COW = pad([
    "  #   #              ",
    "  #####              ",
    " ##.#.##########     ",
    " ######...######.## #",
    " #++++##..#####..# # ",
    "  ####.####..###..#  ",
    "     ####....#####   ",
    "      ###########    ",
    "      ## ## ## ##    ",
    "      ##    ## ##    ",
    "      ##    ## ##    "])


def render(width, height):
    base = Grid(width, height, 255)
    w, h = base.w, base.h
    rng = random.Random(6)
    field = int(h * 0.60)
    base.disc(w * 0.88, h * 0.15, 11, 0)
    for x in range(w):  # rolling hills
        y = field - 9 - 8 * math.sin(x / 36 + 2) - 3 * math.sin(x / 15)
        base.box(x, y, x, h, 255)
        base.dot(x, y, 0)
        if x % 7 == 0:
            base.line([(x, y + 4), (x + 2, y + 4)], 0)
    base.box(0, field + 6, w, h, 255)
    base.line([(0, field + 6), (w, field + 6)], 0)
    # Crop rows that meet at the horizon
    middle = w * 0.62
    for k in range(-13, 14):
        for y in range(field + 8, int(h * 0.80)):
            q = (y - field - 4) / (h * 0.80 - field)
            x = middle + k * (3 + 11 * q)
            if (y + k) % 4 < 2:
                base.box(x, y, x + (q > 0.4), y, 0)
    base.box(0, field + 6, w * 0.30, h * 0.80, 255)
    base.line([(0, field + 6), (w * 0.30, field + 6)], 0)

    # Barn
    bx, foot = int(w * 0.17), int(h * 0.76)
    base.poly([(bx - 26, foot), (bx - 26, foot - 28), (bx - 18, foot - 44), (bx, foot - 53), (bx + 18, foot - 44), (bx + 26, foot - 28), (bx + 26, foot)], 0)
    base.line([(bx - 29, foot - 26), (bx - 20, foot - 46), (bx, foot - 56), (bx + 20, foot - 46), (bx + 29, foot - 26)], 0, 2)
    for x in range(bx - 22, bx + 24, 5):
        base.line([(x, foot - 26), (x, foot)], 255)
    base.box(bx - 11, foot - 22, bx + 11, foot, 0, 255)
    base.line([(bx - 11, foot - 22), (bx + 11, foot)], 255)
    base.line([(bx + 11, foot - 22), (bx - 11, foot)], 255)
    base.line([(bx, foot - 22), (bx, foot)], 255)
    base.box(bx - 5, foot - 42, bx + 5, foot - 33, 255)
    base.line([(bx, foot - 42), (bx, foot - 33)], 0)

    # Fence and yard
    fence = int(h * 0.82)
    for x in range(-2, w, 15):
        base.box(x, fence - 9, x + 2, fence + 3, 255, 0)
    for y in (fence - 6, fence - 1):
        base.line([(0, y), (w, y)], 0)
    for _ in range(46):
        x, y = rng.randrange(w), rng.randrange(fence + 6, h)
        base.line([(x, y), (x + 1, y - 2)], 0)
        base.line([(x + 2, y), (x + 3, y - 2)], 0)
    base.sprite(w * 0.68, fence + 4, COW, flip=True, swap=True)

    hub = (int(w * 0.44), int(h * 0.30))
    for side in (-1, 1):  # wind pump tower
        base.line([(hub[0] + side, hub[1]), (hub[0] + side * 9, field + 9)], 0)
    for k in range(6):
        y0, y1 = hub[1] + 8 + k * 9, hub[1] + 17 + k * 9
        a, b = 1 + 8 * (y0 - hub[1]) / (field + 9 - hub[1]), 1 + 8 * (y1 - hub[1]) / (field + 9 - hub[1])
        base.line([(hub[0] - a, y0), (hub[0] + b, y1)], 0)
        base.line([(hub[0] + a, y0), (hub[0] - b, y1)], 0)

    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        for start, y, k in ((0.10, 0.10, 1.0), (0.62, 0.20, 0.7)):
            x = ((start + t) % 1) * (w + 70) - 40
            for dx, dy, r in ((0, 0, 5), (8, -4, 7), (17, -1, 6), (25, 1, 4)):
                g.disc(x + dx * k, y * h + dy * k, r * k, 255, 0)
            g.box(x - 2 * k, y * h - k, x + 26 * k, y * h + 4 * k, 255)
            g.line([(x - 4 * k, y * h + 5 * k), (x + 28 * k, y * h + 5 * k)], 0)
        # Wind pump: ten blades, so a tenth of a turn looks the same
        g.poly([(hub[0] + 4, hub[1]), (hub[0] + 20, hub[1] - 6), (hub[0] + 20, hub[1] + 6)], 0)
        for k in range(10):
            a = k * math.tau / 10 + t * math.tau * 12 / 10
            tip = [(hub[0] + r * math.cos(a + d), hub[1] + r * math.sin(a + d)) for r, d in ((4, 0), (17, -0.17), (17, 0.17))]
            g.poly(tip, 0)
        g.disc(hub[0], hub[1], 2, 255, 0)
        # Tractor puffs along the top of the field
        x = w * 0.96 - ((t + 0.45) % 1) * w * 0.9
        if x > w * 0.32:
            y = field + 13
            g.disc(x + 13, y - 1, 7, 0)
            g.disc(x + 13, y - 1, 3, 255)
            g.disc(x - 6, y + 3, 4, 0)
            g.disc(x - 6, y + 3, 1, 255)
            g.box(x - 11, y - 9, x + 9, y - 1, 0)
            g.box(x + 4, y - 21, x + 17, y - 8, 0)
            g.box(x + 6, y - 19, x + 14, y - 11, 255)
            g.disc(x + 10, y - 14, 2, 0)
            g.box(x - 8, y - 16, x - 7, y - 9, 0)
            for k in range(4):
                q = (k / 4 + 6 * t) % 1
                g.disc(x - 7 + q * 12, y - 19 - q * 13, 1 + 2.5 * q, 255, 0)
        # Hens peck at their own pace
        for k, (px, py) in enumerate(((0.08, 0.885), (0.27, 0.93), (0.47, 0.885))):
            peck = (f + k * 7) % 20 in (4, 5, 8, 9)
            g.sprite(px * w, py * h, HEN[peck], flip=k == 1, swap=True)
        for k in range(3):
            hop = 1 if (f // 2 + k) % 3 == 0 else 0
            g.sprite(w * 0.36 + k * 7 + 4 * math.sin(t * math.tau), h * 0.95 - hop, CHICK, swap=True)
        yield g.frame(), 160
