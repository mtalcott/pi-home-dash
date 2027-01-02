"""Pixel art: a desert island with a palm, a crab, and a message in a bottle. Black on white."""
import math

from art.pixel import Grid, pad

TITLE = "Pixel island"
FRAMES = 64

GULLS = (pad(["#         #", " ###   ### ", "    ###    ", "     #     "]),
         pad(["    ###    ", " #########", "#    #    #"]))
BOTTLE = pad(["             ", "  #########   ", " #....##...####", " #..####..#####", " #....##...####", "  #########   "])
CRAB = (pad(["#  #   #  #", " # ##### # ", "  #.###.#  ", " ######### ", "#  #   #  #"]),
        pad([" # #   # # ", " # ##### # ", "  #.###.#  ", " ######### ", " # #   # # "]))
TURTLE = pad([
    "      ######        ",
    "    ##.##.###   ### ",
    "   ##.####.###  #.##",
    "  ###.####.########",
    " ################## ",
    "#  ###      ###     ",
    "   ##        ##     "])


def render(width, height):
    base = Grid(width, height, 255)
    w, h = base.w, base.h
    sea = int(h * 0.60)
    # Sun with pixel rays
    sx, sy = int(w * 0.17), int(h * 0.20)
    base.disc(sx, sy, 13, 0)
    # Clouds are drawn per frame, because they drift
    base.shade(0, sea, w, sea + 5, 0.25)
    for x in range(w):  # far islands
        tall = max(0, 9 - abs(x - w * 0.86) / 3.2) + max(0, 5 - abs(x - w * 0.95) / 2.4)
        if tall:
            base.box(x, sea - tall, x, sea, 0)

    ix, iy = int(w * 0.52), int(h * 0.80)

    def cloud(g, x, y, k):
        for dx, dy, r in ((0, 0, 6), (8, -4, 8), (18, -2, 7), (26, 1, 5)):
            g.disc(x + dx * k, y + dy * k, r * k, 255, 0)
        g.box(x - 3 * k, y - 1 * k, x + 28 * k, y + 4 * k, 255)
        g.line([(x - 5 * k, y + 5 * k), (x + 30 * k, y + 5 * k)], 0)

    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        for k in range(12):
            a = k * math.tau / 12 + (f // 8 % 2) * math.pi / 12
            g.line([(sx + 17 * math.cos(a), sy + 17 * math.sin(a)), (sx + 23 * math.cos(a), sy + 23 * math.sin(a))], 0, 2)
        for start, y, k in ((0.45, 0.13, 1.0), (0.95, 0.27, 0.7)):
            cloud(g, ((start + t) % 1) * (w + 70) - 40, y * h, k)
        for k, (x, y) in enumerate(((0.66, 0.36), (0.74, 0.31), (0.80, 0.38))):
            g.sprite(x * w + 5 * math.sin(t * math.tau + k), y * h, GULLS[(f // 4 + k) % 2], swap=True)
        # Sea
        for row in range(9):
            y = sea + 6 + row * 7
            for x in range(-12, w, 24):
                px = x + (row % 2) * 12 + round(6 * math.sin(t * math.tau + row))
                g.line([(px, y), (px + 3, y - 1), (px + 6, y - 1), (px + 9, y)], 0)
        # Island, with a foam edge that breathes
        foam = 3 + 2 * math.sin(t * math.tau * 2)
        g.draw.ellipse((ix - 66 - foam, iy - 13 - foam / 2, ix + 66 + foam, iy + 21 + foam / 2), fill=255, outline=0)
        g.draw.ellipse((ix - 62, iy - 13, ix + 62, iy + 17), fill=255, outline=0)
        g.draw.chord((ix - 46, iy - 24, ix + 40, iy + 16), 180, 360, fill=255, outline=0)
        for k in range(44):
            g.dot(ix - 54 + (k * 37) % 108, iy - 3 + (k * 13) % 15, 0)
        # Palm: a curved trunk with rings, and fronds that sway
        sway = 2.2 * math.sin(t * math.tau * 2)
        trunk = [(ix - 14 + 26 * (j / 50) ** 1.7 + sway * (j / 50) ** 2, iy - 16 - j) for j in range(56)]
        for j, (x, y) in enumerate(trunk):
            half = 3 if j < 12 else 2
            g.box(x - half, y, x + half, y, 255 if j % 6 == 0 else 0)
        px, py = trunk[-1]
        for k, a in enumerate((-172, -140, -100, -62, -28, 2, 172)):
            r = math.radians(a)
            for j in range(34):
                q = j / 33
                x = px + 36 * q * math.cos(r)
                y = py + 30 * q * math.sin(r) + 25 * q * q + sway * q
                long = 5 * math.sin(math.pi * min(1, q * 1.05)) + 1
                g.line([(x, y - 1), (x - (1 if math.cos(r) > 0 else -1) * 2, y + long)], 0)
        for dx, dy in ((-4, 3), (1, 5), (5, 2)):
            g.disc(px + dx, py + dy, 2, 255, 0)
        # Residents
        walk = 13 * math.sin(t * math.tau)
        g.sprite(ix + 24 + walk, iy + 2, CRAB[f // 2 % 2], swap=True)
        bob = round(1.5 * math.sin(t * math.tau * 3))
        g.sprite(w * 0.09, h * 0.84 + bob, BOTTLE, swap=True)
        g.line([(w * 0.07, h * 0.84 + 6), (w * 0.17, h * 0.84 + 6)], 0)
        tx = ((0.88 + t) % 1) * (w + 50) - 25
        g.sprite(tx, h * 0.95 + bob - 4, TURTLE, swap=True)
        yield g.frame(), 170
