"""Pixel art: a tiny submarine lights up the deep sea, and an anglerfish notices."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel deep sea"
STILL = 33
FRAMES = 80

SUB = pad([
    "              ####          ",
    "              #             ",
    "              #             ",
    "           ########         ",
    "           #......#         ",
    "#    ###################    ",
    "#   #...................##  ",
    "## #..###...###...###.....# ",
    " ###.#####.#####.#####....##",
    " ###.#####.#####.#####....##",
    "## #..###...###...###.....# ",
    "#   #...................##  ",
    "#    ###################    "])
SQUID = pad([
    "    ##      ",
    "   ####     ",
    "  ######    ",
    " ########   ",
    "   ####     ",
    "   ####     ",
    "  ######    ",
    "  #.##.#    ",
    "  ######    "])


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(9)
    # Rocky sides and floor
    floor = []
    for x in range(w):
        u = abs(x / w - 0.5) * 2
        floor.append(h - 13 - 38 * max(0, u - 0.55) ** 1.4 - 3 * math.sin(x / 9) - 2 * math.sin(x / 4))
    # Lit plants and vents that only show inside the headlight
    hidden = [(rng.uniform(0, w), rng.uniform(0.10, 0.84) * h, rng.randrange(3)) for _ in range(120)]
    glow = [(rng.uniform(0, w), rng.uniform(0, h * 0.8), rng.random()) for _ in range(44)]

    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        # The submarine patrols left to right, then comes back
        u = 0.5 - 0.5 * math.cos((t + 0.2) * math.tau)
        left = math.sin((t + 0.2) * math.tau) < 0
        sx = int(w * 0.06 + u * w * 0.46)
        sy = int(h * 0.24 + 5 * math.sin(t * math.tau * 2))
        nose = (sx - 1 if left else sx + len(SUB[0]), sy + 9)
        way = -1 if left else 1

        def lit(x, y):
            along = (x - nose[0]) * way
            return 0 < along < 108 and abs(y - nose[1] - along * 0.22) < 3 + along * 0.33

        for y in range(h):
            for x in range(max(0, nose[0] - 108), min(w, nose[0] + 108)):
                if lit(x, y):
                    along = abs(x - nose[0])
                    if (x + y * 2) % 4 == 0 and along < 90 or (along < 36 and (x + y) % 2 == 0):
                        g.dot(x, y)
        for x, y, kind in hidden:
            if lit(x, y):
                g.box(x, y, x + kind, y + (kind == 2))
        for x, y, phase in glow:  # glowing plankton
            if (phase + t * 3) % 1 < 0.6:
                g.dot((x + 5 * math.sin(t * math.tau + y)) % w, y)

        g.sprite(sx, sy, SUB, flip=left)
        prop = sx + (len(SUB[0]) if left else -2)
        tall = (5, 3, 1, 3)[f % 4]
        g.box(prop, sy + 8 - tall, prop + 1, sy + 9 + tall)
        for k in range(5):
            q = (k / 5 + t * 8) % 1
            g.disc(prop - way * q * 20, sy + 6 - q * 12, 1 if k % 2 else 0, 0 if k % 2 else 255, 255)

        # Anglerfish with a bobbing lure
        ax, ay = int(w * 0.74), int(h * 0.60 + 3 * math.sin(t * math.tau * 2 + 2))
        gape = 4 if (t * 4) % 1 < 0.5 else 0
        g.poly([(ax + 24, ay - 3), (ax + 42, ay - 15), (ax + 38, ay), (ax + 43, ay + 14), (ax + 24, ay + 5)], 0, 255)
        g.draw.ellipse((ax - 28, ay - 22, ax + 30, ay + 24), fill=0, outline=255)
        g.shade(ax + 2, ay - 14, ax + 21, ay - 5, 0.22)
        g.poly([(ax - 34, ay + 1), (ax - 2, ay + 4), (ax - 32, ay + 12 + gape)], 255)
        g.poly([(ax - 33, ay + 3), (ax - 6, ay + 5), (ax - 31, ay + 10 + gape)], 0)
        for k in range(5):  # teeth
            x = ax - 31 + k * 5
            g.poly([(x, ay + 2), (x + 3, ay + 2), (x + 1, ay + 7)], 255)
            g.poly([(x + 1, ay + 11 + gape - k), (x + 4, ay + 10 + gape - k), (x + 2, ay + 7 + gape - k)], 255)
        g.disc(ax - 11, ay - 9, 5)
        g.disc(ax - 12 + (0 if left else -1), ay - 9, 2, 0)
        g.poly([(ax + 5, ay + 8), (ax + 17, ay + 12), (ax + 14, ay + 2)], 0, 255)
        g.poly([(ax + 2, ay - 22), (ax + 10, ay - 31), (ax + 19, ay - 18)], 0, 255)
        lx, ly = ax - 36, ay - 24 + 2 * math.sin(t * math.tau * 4)
        g.line([(ax - 6, ay - 21), (ax - 14, ay - 34), (ax - 28, ay - 35), (lx, ly)])
        g.disc(lx, ly + 2, 3)
        if f % 10 < 6:
            for a in range(0, 360, 45):
                g.dot(lx + 7 * math.cos(math.radians(a)), ly + 2 + 7 * math.sin(math.radians(a)))

        # A squid drifts by in the distance
        qy = h * 0.86 - ((t + 0.15) % 1) * h * 1.05
        g.sprite(w * 0.88, qy, SQUID)
        for k in range(5):
            for j in range(9):
                g.dot(w * 0.88 + 2 + k * 1.6 + 1.6 * math.sin(j / 2 + t * math.tau * 6 + k) * j / 9, qy + 9 + j)
        for x in range(w):
            g.box(x, floor[x], x, h, 0)
            g.dot(x, floor[x])
            if x % 3 == 0:
                g.dot(x, floor[x] + 3 + (x * 7) % 5)
        for x, tall in ((0.30, 13), (0.335, 19), (0.37, 10)):  # smoking vents
            x = int(x * w)
            g.poly([(x - 4, h - 9), (x - 2, h - 11 - tall), (x + 2, h - 11 - tall), (x + 4, h - 9)], 0, 255)
            for k in range(7):
                q = (k / 7 + t * 5) % 1
                g.disc(x + 3 * math.sin(q * 6 + x), h - 14 - tall - q * 26, 1 + q * 2, 0, 255 if k % 2 else 0)
        yield g.frame(), 160
