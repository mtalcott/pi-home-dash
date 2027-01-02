"""Pixel art: a rainy night outside a corner noodle bar."""
import math
import random

from art.pixel import Grid, pad

TITLE = "Pixel rainy street"
STILL = 5
FRAMES = 60

WALKER = [pad(rows) for rows in ([
    "       #       ",
    "    #######    ",
    "  ###########  ",
    " ############# ",
    "#  #   #   #  #",
    "       #       ",
    "    ## #       ",
    "   #### #       ",
    "   #### #       ",
    "    ###########",
    "   #.....##    ",
    "   #......#    ",
    "   #......#    ",
    "   #......#    ",
    "   ########    ",
    "    #.##.#     ",
    "    ##  ##     ",
    "   ##    ###   "], [
    "       #       ",
    "    #######    ",
    "  ###########  ",
    " ############# ",
    "#  #   #   #  #",
    "       #       ",
    "    ## #       ",
    "   #### #       ",
    "   #### #       ",
    "    ###########",
    "   #.....##    ",
    "   #......#    ",
    "   #......#    ",
    "   #......#    ",
    "   ########    ",
    "     #.#       ",
    "     #.#       ",
    "     ####      "])]
CAT = pad(["#  #    ", "####   #", "#.##   #", "####### ", " ###### ", " # # ## "])


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(2)
    street = int(h * 0.80)
    # Skyline behind
    x = 0
    while x < w:
        wide, top = rng.randrange(12, 26), rng.randrange(int(h * 0.12), int(h * 0.40))
        base.box(x, top, x + wide, street, 0, 255)
        for wy in range(top + 4, street, 7):
            for wx in range(x + 3, x + wide - 2, 5):
                if rng.random() < 0.28:
                    base.box(wx, wy, wx + 1, wy + 2)
        x += wide

    # Noodle bar
    x0, x1, top = int(w * 0.12), int(w * 0.62), int(h * 0.36)
    base.box(x0, top, x1, street, 0, 255)
    base.box(x0 - 3, top - 4, x1 + 3, top, 255)
    base.box(x0 + 8, top - 27, x0 + 58, top - 8, 0, 255)  # roof sign
    for x in (x0 + 16, x0 + 50):
        base.line([(x, top - 8), (x, top - 4)])
    counter = street - 17
    base.box(x0 + 5, top + 17, x1 - 24, counter, 255)  # bright opening
    base.box(x0 + 3, counter, x1 - 22, counter + 3, 255)
    base.box(x0 + 5, counter + 5, x1 - 24, street, 0, 255)
    for x in range(x0 + 11, x1 - 24, 9):
        base.line([(x, counter + 5), (x, street)])
    for x in range(x0 + 1, x1 - 20, 10):  # awning
        base.poly([(x + 2, top + 6), (x + 11, top + 6), (x + 9, top + 17), (x - 1, top + 17)], 255 if (x - x0) // 10 % 2 else 0, 255)
    base.box(x1 - 18, street - 38, x1 - 5, street, 0, 255)  # door
    base.box(x1 - 15, street - 34, x1 - 8, street - 18, 255)
    base.dot(x1 - 8, street - 13)
    # Cook, shelves, and customers seen against the light
    kx = x0 + 28
    base.box(x0 + 9, top + 24, x0 + 21, top + 24, 0)
    for x in range(x0 + 10, x0 + 21, 4):
        base.box(x, top + 20, x + 1, top + 23, 0)
    base.box(kx - 5, top + 20, kx + 5, top + 24, 0)
    base.disc(kx, top + 28, 4, 0)
    base.box(kx - 7, top + 33, kx + 7, counter - 1, 0)
    base.box(kx - 3, top + 35, kx + 3, counter - 1, 255)
    for x in (x0 + 47, x0 + 63):
        base.disc(x, counter - 9, 4, 0)
        base.box(x - 5, counter - 4, x + 5, counter + 11, 0, 255)
        base.box(x - 4, counter + 12, x + 4, counter + 13, 255)
        base.line([(x, counter + 13), (x, street)])
    pot = (kx + 13, counter - 8)
    base.box(pot[0], pot[1], pot[0] + 9, counter - 1, 0)

    # Street lamp and a vending machine
    lx = int(w * 0.72)
    base.box(lx, h * 0.30, lx + 1, street, 255)
    base.line([(lx, h * 0.30), (lx + 11, h * 0.30)])
    base.poly([(lx + 7, h * 0.30 + 1), (lx + 15, h * 0.30 + 1), (lx + 18, h * 0.30 + 6), (lx + 4, h * 0.30 + 6)], 255)
    vx = int(w * 0.87)
    base.box(vx, street - 40, vx + 21, street, 0, 255)
    base.box(vx + 3, street - 37, vx + 18, street - 15, 255)
    for y in range(street - 35, street - 17, 6):
        for x in range(vx + 5, vx + 17, 4):
            base.box(x, y, x + 1, y + 3, 0)
    base.box(vx + 5, street - 10, vx + 16, street - 6, 0, 255)
    base.sprite(vx - 13, street - 6, CAT)

    drops = [(rng.uniform(0, w * 1.15), rng.random(), rng.choice((3, 4, 5))) for _ in range(120)]
    splashes = [(rng.uniform(0, w), rng.uniform(street + 3, h), rng.randrange(10)) for _ in range(34)]
    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        # Neon bowl with steam, which flickers now and then
        if f not in (22, 24, 25):
            sx, sy = x0 + 20, top - 17
            g.draw.pieslice((sx - 7, sy - 7, sx + 7, sy + 7), 0, 180, fill=255)
            for k in (-3, 0, 3):
                for j in range(5):
                    g.dot(sx + k + (1 if (j + f // 4) % 4 < 2 else 0), sy - 3 - j)
            for k in range(3):  # noodle squiggles in place of words
                for j in range(7):
                    g.box(x0 + 33 + k * 8 + (j + k) % 2 * 2, sy - 6 + j * 2, x0 + 35 + k * 8 + (j + k) % 2 * 2, sy - 5 + j * 2)
        for k in range(8):  # steam from the pot
            q = (k / 8 + 3 * t) % 1
            g.disc(pot[0] + 4 + 3 * math.sin(q * 7 + k), pot[1] - q * 15, 1 + q, 0 if k % 2 else 255)
        stir = 2 if f % 8 < 4 else 0
        g.line([(kx + 7, top + 37), (pot[0] + 3 + stir, pot[1] - 4), (pot[0] + 3 + stir, pot[1])], 0, 2)
        # Lamp light
        for y in range(int(h * 0.30) + 8, street):
            half = 6 + (y - h * 0.30) * 0.34
            for x in range(int(lx + 11 - half), int(lx + 11 + half)):
                if (x + 2 * y) % 5 == 0 and y % 2 == 0:
                    g.dot(x, y)
        px = ((0.62 + t) % 1) * (w + 30) - 15
        step = f // 3 % 2
        g.box(px + 3, street - 12, px + 10, street - 4, 0)
        g.sprite(px, street - 18, WALKER[step])

        # Wet street: a rippled mirror of everything above it
        above = g.image.copy()
        g.box(0, street, w, h, 0)
        for y in range(street + 2, h):
            source = street - (y - street) * 2
            wave = round(1.6 * math.sin(y * 0.9 + t * math.tau * 4))
            if (y + f // 5) % 3 == 0 or source < 0:
                continue
            row = above.crop((0, source, w, source + 1))
            g.image.paste(row, (wave, y))
        g.line([(0, street), (w, street)])
        for x, y, phase in splashes:
            age = (f + phase) % 10
            if age < 4:
                g.line([(x - age, y), (x + age, y)])
                g.dot(x, y - 3 + age)
        for x, phase, laps in drops:
            q = (phase + laps * t) % 1
            y = q * (h + 10) - 5
            g.line([(x - q * 18, y), (x - q * 18 - 1, y + 4)])
        yield g.frame(), 130
