"""Pixel art: snow falls on a warm cabin while someone's cat watches from the window."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel cabin"
FRAMES = 64

SNOWMAN = pad([
    "    #####    ",
    "    #####    ",
    "  #########  ",
    "    #####    ",
    "   ##.#.##   ",
    "   ###..##   ",
    "    #####    ",
    "#  #######  #",
    " #####.##### ",
    "  #########  ",
    " #####.##### ",
    " ########### ",
    " ########### ",
    "  #########  "])
CAT = (["#   #", "#####", "#.#.#", "#####", " ### "], ["#   #", "#####", "#####", "#####", " ### "])


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(31)
    snow = int(h * 0.76)
    for _ in range(40):
        base.dot(rng.randrange(w), rng.randrange(int(h * 0.45)))
    for x in range(w):  # far hills
        y = h * 0.60 - 13 * math.sin(x / 40 + 0.6) - 4 * math.sin(x / 13)
        base.box(x, y, x, h, 0)
        base.dot(x, y)
        if x % 5 == 0:
            base.dot(x, y + 4)

    def pine(x, foot, k):
        base.box(x - 1, foot - 6 * k, x + 1, foot, 255)
        for n in range(4):
            y, half = foot - (5 + n * 10) * k, (15 - n * 3.2) * k
            base.poly([(x - half, y), (x, y - 17 * k), (x + half, y)], 0, 255)
            base.poly([(x - half * 0.55, y - 8 * k), (x, y - 17 * k), (x + half * 0.55, y - 8 * k), (x + 2, y - 10 * k), (x - 2, y - 6 * k)], 255)

    for x, foot, k in ((0.05, 0.78, 1.3), (0.17, 0.75, 0.95), (0.25, 0.74, 0.7), (0.80, 0.75, 0.9), (0.90, 0.78, 1.45), (0.985, 0.76, 1.0)):
        pine(int(x * w), int(foot * h), k)
    for x in range(w):  # snowy ground
        base.box(x, snow + 2 * math.sin(x / 17), x, h, 255)
    for _ in range(60):
        base.dot(rng.randrange(w), rng.randrange(snow + 6, h), 0)

    cx, foot = int(w * 0.50), snow + 7
    base.box(cx - 37, foot - 36, cx + 37, foot, 0, 255)  # log walls
    for y in range(foot - 31, foot, 6):
        base.line([(cx - 37, y), (cx + 37, y)])
    base.box(cx + 17, foot - 71, cx + 27, foot - 45, 0, 255)  # chimney
    for y in range(foot - 67, foot - 45, 4):
        base.line([(cx + 17, y), (cx + 27, y)])
    base.box(cx + 15, foot - 74, cx + 29, foot - 71, 255)
    base.poly([(cx - 46, foot - 34), (cx - 5, foot - 69), (cx + 5, foot - 69), (cx + 46, foot - 34)], 255)
    base.poly([(cx - 37, foot - 35), (cx - 3, foot - 63), (cx + 3, foot - 63), (cx + 37, foot - 35)], 0, 255)
    base.disc(cx, foot - 46, 5, 255)
    base.line([(cx - 5, foot - 46), (cx + 5, foot - 46)], 0)
    base.line([(cx, foot - 51), (cx, foot - 41)], 0)
    base.box(cx - 7, foot - 25, cx + 7, foot, 0, 255)  # door with a wreath
    base.disc(cx, foot - 17, 3, 0, 255)
    base.dot(cx + 4, foot - 10)
    for x in (cx - 26, cx + 17):  # windows
        base.box(x - 1, foot - 28, x + 13, foot - 12, 0)
        base.box(x, foot - 27, x + 12, foot - 13, 255)
        base.box(x - 2, foot - 11, x + 14, foot - 10, 255)
    base.line([(cx - 20, foot - 27), (cx - 20, foot - 13)], 0)
    base.line([(cx - 26, foot - 20), (cx - 14, foot - 20)], 0)
    for y in range(foot + 3, h, 5):  # path to the door
        wide = 7 + (y - foot) * 0.5
        base.shade(cx - wide, y, cx + wide, y + 2, 0.6)
    base.box(w * 0.74, snow - 9, w * 0.74 + 14, snow + 6, 0)
    base.sprite(w * 0.74, snow - 8, SNOWMAN)
    for y in range(3):  # outline where the snowman meets the snow
        base.dot(w * 0.74, snow + 3 + y, 0)
        base.dot(w * 0.74 + 12, snow + 3 + y, 0)
    wood = int(w * 0.285)
    for row in range(3):
        for k in range(4 - row):
            base.disc(wood + row * 3 + k * 6, snow + 4 - row * 5, 3, 0, 255)

    flakes = [(rng.uniform(0, w), rng.random(), rng.choice((1, 1, 2)), rng.random() < 0.25) for _ in range(110)]
    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        for k in range(9):  # chimney smoke
            q = (k / 9 + 2 * t) % 1
            g.disc(cx + 22 + q * 25 + 3 * math.sin(q * 8), foot - 77 - q * 46, 2 + 5 * q, 0, 255)
        g.sprite(cx + 21, foot - 18, CAT[f % 32 in (3, 4)], swap=True)
        tail = 1 if f % 8 < 4 else 0
        g.line([(cx + 26, foot - 14), (cx + 28, foot - 15 - tail)], 0)
        if f % 6 < 3:  # firelight
            g.shade(cx - 25, foot - 26, cx - 21, foot - 21, 0.8)
        for x, phase, laps, big in flakes:
            q = (phase + laps * t) % 1
            px, py = (x + 5 * math.sin(q * 9 + x)) % w, q * h
            on_snow = py > snow + 2
            if not on_snow:
                g.box(px, py, px + big, py + big)
        yield g.frame(), 160
