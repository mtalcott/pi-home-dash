"""Pixel art: a small wanderer with a lantern and a fox walk through a scrolling world."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel quest"
STILL = 28
FRAMES = 96

WALKER = [pad(rows) for rows in ([
    "     ####     ",
    "    #....#    ",
    "   #......#   ",
    "  ###########  ",
    "    #....#    ",
    "    #.#..##   ",
    "    #....#    ",
    "   ########   ",
    "  #++++++++#  ",
    " #++++++++++## ",
    " #++++++++++#.#",
    " #++++++++++## ",
    "  #++++++++#  ",
    "  #++++++++#  ",
    "  ##########  ",
    "    #.##.#    ",
    "   #.#  #.#   ",
    "  ###    ###  "], [
    "     ####     ",
    "    #....#    ",
    "   #......#   ",
    "  ###########  ",
    "    #....#    ",
    "    #.#..##   ",
    "    #....#    ",
    "   ########   ",
    "  #++++++++#  ",
    " #++++++++++## ",
    " #++++++++++#.#",
    " #++++++++++## ",
    "  #++++++++#  ",
    "  #++++++++#  ",
    "  ##########  ",
    "     #..#     ",
    "     #..#     ",
    "     #####    "])]
FOX = [pad(rows) for rows in ([
    "                #  # ",
    " ##            ##### ",
    "####          ###.###",
    "#++###############+++",
    " ++############## + ",
    "    ###########     ",
    "    # #     # #     ",
    "   #   #   #   #    "], [
    " ##             #  # ",
    "####           ##### ",
    "#++#          ###.###",
    " ++###############+++",
    "   ############## + ",
    "    ###########     ",
    "     ##     ##      ",
    "     ##     ##      "])]


def render(width, height):
    probe = Grid(width, height)
    w, h = probe.w, probe.h
    rng = random.Random(23)
    ground = int(h * 0.82)
    stars = [(rng.randrange(w), rng.randrange(int(h * 0.5))) for _ in range(60)]

    # Things on the path, by position along a world two screens long
    world = 2 * w
    trees = [(k * world / 11 + rng.uniform(-6, 6), rng.uniform(0.8, 1.25)) for k in range(11)]
    near = [(k * world / 26 + rng.uniform(-3, 3), rng.randrange(4)) for k in range(26)]
    ruin, sign, shroom = world * 0.36, world * 0.62, world * 0.87

    for i in range(FRAMES):
        f = (i + 20) % FRAMES
        t = f / FRAMES
        g = probe.copy()
        for k, (x, y) in enumerate(stars):
            if (k + f // 6) % 9:
                g.dot(x, y)
        mx, my = int(w * 0.76), int(h * 0.20)
        g.disc(mx, my, 13)
        g.disc(mx + 6, my - 3, 12, 0)
        # Mountains, one lap of a screen-wide pattern
        for x in range(w):
            u = (x / w + t) % 1
            y = h * 0.58 - 21 * abs(math.sin(u * math.pi * 3)) - 8 * abs(math.sin(u * math.pi * 8 + 1 * math.sin(u * math.tau)))
            g.box(x, y, x, h, 0)
            g.dot(x, y)
            if (x + int(t * w)) % 4 == 0:
                g.line([(x, y + 3), (x, y + 9)])
        # Forest in the middle distance
        for x in range(w):
            u = (x / w + 2 * t) % 1
            pos = int(u * w)
            y = h * 0.70 + abs((pos % 14) - 7) - 9 - (pos // 14 * 5 % 7)
            g.box(x, y, x, h, 0)
            if pos % 2 == 0:
                g.dot(x, y)
            g.dot(x, y + 1)

        shift = t * world

        def place(pos):
            """Screen x of something in the world, allowing for the wrap."""
            x = (pos - shift) % world
            return x if x < world - 70 else x - world

        def tree(x, k):
            g.box(x - 2, ground - 16 * k, x + 2, ground, 0, 255)
            for n in range(4):
                y, half = ground - (12 + n * 11) * k, (17 - n * 3.6) * k
                g.poly([(x - half, y), (x, y - 20 * k), (x + half, y)], 0, 255)
                g.line([(x - half * 0.4, y - 4), (x + half * 0.5, y - 4)])

        for pos, k in trees:
            tree(place(pos), k)
        x = place(ruin)  # broken stone arch
        for side in (-15, 15):
            g.box(x + side - 4, ground - 34 - (side > 0) * 6, x + side + 4, ground, 0, 255)
            for y in range(ground - 30, ground, 7):
                g.line([(x + side - 4, y), (x + side + 4, y)])
        g.draw.arc((x - 19, ground - 56, x + 19, ground - 18), 180, 290, fill=255, width=5)
        x = place(sign)
        g.box(x - 1, ground - 20, x + 1, ground, 255)
        g.poly([(x - 11, ground - 24), (x + 9, ground - 24), (x + 14, ground - 19), (x + 9, ground - 14), (x - 11, ground - 14)], 0, 255)
        g.line([(x - 7, ground - 19), (x + 7, ground - 19)])
        for dx, tall in ((-11, 13), (0, 23), (10, 10)):  # giant mushrooms
            x = place(shroom) + dx
            g.box(x - 1, ground - tall, x + 1, ground, 255)
            g.draw.pieslice((x - tall * 0.45, ground - tall * 1.35, x + tall * 0.45, ground - tall * 0.55), 180, 360, fill=255)
            g.box(x - 2, ground - tall * 1.15, x - 1, ground - tall * 1.1, 0)

        g.box(0, ground, w, h, 0)
        g.line([(0, ground), (w, ground)])
        for pos in range(0, world, 4):  # soil, fixed to the world so it scrolls evenly
            depth = (pos * 7) % 23
            x = (pos - shift) % world
            if x < w:
                g.line([(x, ground + 3 + depth), (x + 1 + pos % 3, ground + 3 + depth)])

        # The travelers stay put while the world moves
        wx, step = int(w * 0.40), f // 3 % 2
        bounce = -step
        glow = 21 + (f % 4 == 0)
        lx, ly = wx + 19, ground - 12 + bounce
        for y in range(ly - glow, min(ground, ly + glow)):
            for x in range(lx - glow, lx + glow):
                d2 = (x - lx) ** 2 + (y - ly) ** 2
                if d2 < glow * glow and (x + y) % 2 == 0 and (d2 < glow * glow * 0.4 or (x // 2 + y // 2) % 2 == 0):
                    g.dot(x, y)
        g.box(wx - 2, ground - 20, wx + 15, ground - 1, 0)  # a dark gap keeps the wanderer clear of the glow
        g.box(wx - 33, ground - 10, wx - 9, ground - 1, 0)
        g.sprite(wx, ground - 18 + bounce, WALKER[step])
        g.line([(wx + 13, ly - 4), (lx, ly - 4)])
        g.box(lx - 2, ly - 3, lx + 2, ly + 3, 255)
        g.box(lx - 1, ly - 1, lx + 1, ly + 2, 0)
        g.dot(lx, ly + (f % 2))
        g.sprite(wx - 31, ground - 8, FOX[1 - step])
        for pos, kind in near:  # grass in front
            x = place(pos)
            for k in range(kind + 2):
                g.line([(x + k * 2, h - 1), (x + k * 2 + (k % 3 - 1), h - 5 - (k * 5 + kind) % 6)])
        yield g.frame(), 140
