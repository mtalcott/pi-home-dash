"""Pixel art: a dragon circles a castle at night and breathes fire."""
import math
import random

from art.pixel import Grid

TITLE = "Pixel dragon"
STILL = 18
FRAMES = 72


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(17)
    for _ in range(80):
        base.dot(rng.randrange(w), rng.randrange(int(h * 0.7)))
    mx, my = int(w * 0.27), int(h * 0.27)
    base.disc(mx, my, 24)
    for x, y, r in ((-9, -7, 4), (7, 5, 5), (8, -11, 2), (-7, 11, 3)):
        base.shade(mx + x - r, my + y - r, mx + x + r, my + y + r, 0.72)
    # Hills, then the castle on its rock
    for x in range(w):
        y = h * 0.84 - 9 * math.sin(x / 31 + 1) - 4 * math.sin(x / 11)
        base.box(x, y, x, h, 0)
        base.dot(x, y)
    cx, foot = int(w * 0.72), int(h * 0.80)
    base.poly([(cx - 58, h), (cx - 46, foot + 9), (cx - 40, foot), (cx + 42, foot), (cx + 52, foot + 14), (cx + 60, h)], 0, 255)
    for _ in range(46):
        x, y = cx + rng.randrange(-46, 46), rng.randrange(foot + 6, h + 1)
        base.line([(x, y), (x + rng.randrange(2, 7), y)])

    def tower(x, wide, tall, roof):
        top = foot - tall
        base.box(x - wide, top, x + wide, foot, 0, 255)
        base.box(x - wide - 2, top - 5, x + wide + 2, top, 0, 255)
        if roof:
            base.poly([(x - wide - 3, top - 5), (x, top - 5 - wide * 3), (x + wide + 3, top - 5)], 255)
            base.line([(x, top - 5 - wide * 3), (x, top - 14 - wide * 3)])
        else:
            for k in range(-wide - 2, wide + 3, 4):
                base.box(x + k, top - 8, x + k + 1, top - 5)
        for y in range(top + 5, foot - 3, 9):
            base.line([(x - wide + 2, y), (x - wide + 4, y)])
            base.line([(x + wide - 5, y + 4), (x + wide - 3, y + 4)])

    tower(cx, 15, 46, False)
    tower(cx - 30, 8, 36, True)
    tower(cx + 30, 8, 42, True)
    tower(cx, 7, 74, True)
    base.box(cx - 40, foot - 17, cx + 40, foot, 0, 255)
    for k in range(cx - 40, cx + 40, 6):
        base.box(k, foot - 20, k + 2, foot - 17)
    base.draw.pieslice((cx - 7, foot - 15, cx + 7, foot + 1), 180, 360, fill=255)
    base.box(cx - 7, foot - 7, cx + 7, foot, 255)
    for x in (cx - 4, cx, cx + 4):
        base.line([(x, foot - 13), (x, foot)], 0)
    windows = [(cx - 30, foot - 26), (cx + 30, foot - 31), (cx, foot - 60), (cx - 7, foot - 33), (cx + 7, foot - 33)]
    peaks = [(cx - 30, foot - 36 - 38), (cx + 30, foot - 42 - 38), (cx, foot - 74 - 35)]

    for i in range(FRAMES):
        f = (i + 8) % FRAMES
        t = f / FRAMES
        g = base.copy()
        for k, (x, y) in enumerate(windows):
            if (f // 5 + k * 3) % 7:
                g.box(x - 1, y, x + 1, y + 4)
        for k, (x, y) in enumerate(peaks):  # flags
            for j in range(9):
                g.box(x + 1 + j, y + 1 * math.sin(j / 2 - t * math.tau * 9 + k), x + 1 + j, y + 3 + 1 * math.sin(j / 2 - t * math.tau * 9 + k))

        # The dragon flies a flat loop. Its body follows the head.
        def path(q):
            a = q * math.tau
            return w * 0.38 + w * 0.31 * math.cos(a), h * 0.36 + h * 0.17 * math.sin(a)

        flying = [path(t - j * 0.0085) for j in range(40)]
        left = flying[0][0] < flying[3][0]
        way = -1 if left else 1
        beat = math.sin(t * math.tau * 9)

        def wing(x, y, k, fill):
            tip = y - 31 * beat * k
            pts = [(x, y), (x + way * 6, y - 15 * beat * k), (x - way * 8, tip), (x - way * 16, y - 12 * beat * k + 4),
                   (x - way * 23, y - 20 * beat * k + 4), (x - way * 25, y + 3)]
            g.poly(pts, fill, 255)
            g.line([(x, y), (x - way * 8, tip)])
            g.line([(x, y), (x - way * 23, y - 20 * beat * k + 4)])

        sx, sy = flying[11]
        wing(sx + way * 3, sy - 3, 0.8, 0)
        for j in range(39, -1, -1):
            x, y = flying[j]
            r = 1 + 6 * math.exp(-((j - 12) / 8.5) ** 2) if j > 4 else 2.6
            g.disc(x, y, r + 1, 255)
        for j in range(36, -1, -1):
            x, y = flying[j]
            r = 6 * math.exp(-((j - 12) / 8.5) ** 2) if j > 4 else 1.6
            if r > 0.7:
                g.disc(x, y, r, 0)
        for j in range(5, 38, 3):  # spines
            x, y = flying[j]
            r = 1 + 6 * math.exp(-((j - 12) / 8.5) ** 2)
            g.poly([(x - 1, y - r), (x, y - r - 3), (x + 1, y - r)], 255)
        x, y = flying[-1]
        g.poly([(x, y - 3), (x - way * 7, y), (x, y + 3)], 255)
        wing(sx, sy - 1, 1.0, 0)
        # Head
        hx, hy = flying[0]
        fire = 0.02 < t < 0.24 or 0.52 < t < 0.68
        jaw = 3 if fire else 1
        g.poly([(hx - way * 4, hy - 5), (hx + way * 3, hy - 5), (hx + way * 13, hy - 1), (hx + way * 13, hy + 1), (hx, hy + 2), (hx - way * 5, hy + 3)], 0, 255)
        g.poly([(hx - way * 3, hy + 2), (hx + way * 11, hy + 2 + jaw), (hx, hy + 4 + jaw)], 0, 255)
        g.line([(hx - way * 3, hy - 5), (hx - way * 10, hy - 11)])
        g.line([(hx, hy - 5), (hx - way * 5, hy - 11)])
        g.box(hx + way * 3 - 1, hy - 3, hx + way * 3, hy - 2)
        if fire:
            for k in range(60):
                q = ((k * 7 + f * 9) % 60) / 60
                spread = (k * 13 % 21 - 10) / 10
                px = hx + way * (15 + q * 46)
                py = hy + 2 + q * 13 + spread * (2 + q * 12) + 2 * math.sin(q * 9 + f)
                if q < 0.85:
                    g.disc(px, py, 2.4 * (1 - q) + 0.5)
        yield g.frame(), 150
