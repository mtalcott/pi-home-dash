"""A toy brick rocket builds itself and blasts off. White on black."""
import math
import random

from PIL import ImageDraw

from art.bricks import Table, assemble, in_order, slab
from art.draw import canvas, disc, stars

TITLE = "Brick rocket"


def rocket():
    bricks = []
    for x, y in ((1, 3), (6, 3), (3, 1), (3, 6)):  # fins
        long, deep = (2, 2)
        bricks += [(x, y, 1, long, deep, "dark"), (x, y, 2, long, deep, "dark")]
    for z in range(1, 11):
        color = "gray" if z in (4, 9) else "white"
        bricks += [(3, 3, z, 3, 1, color), (3, 4, z, 1, 2, color), (4, 4, z, 2, 2, color)] if z % 2 else \
                  [(3, 3, z, 1, 3, color), (4, 3, z, 2, 1, color), (4, 4, z, 2, 2, color)]
    # A window on each side that shows
    bricks = [b for b in bricks if not (b[2] in (6, 7) and b[0] + b[3] == 6 and b[1] + b[4] == 6)]
    bricks += [(4, 4, z, 2, 2, "black") for z in (6, 7)]
    bricks += [(3, 3, 11, 3, 3, "dark"), (4, 4, 12, 1, 1, "dark"), (4, 4, 13, 1, 1, "white")]
    return in_order(bricks)


def pad():
    return in_order(slab(-2, -2, 0, 13, 13, "gray", 4) + [(9, 0, z, 1, 1, "light") for z in range(1, 10)]
                    + [(7, 0, 9, 2, 1, "light")])


def render(width, height):
    s = min(width / 1872, height / 1404)
    table = Table(width * 0.5, height * 0.456, 62 * s)
    ship, ground = rocket(), pad()
    base, d = canvas(width, height)
    stars(d, width, height, 150, random.Random(41), s)
    disc(d, width * 0.16, height * 0.20, 110 * s, fill=235)
    for x, y, r in ((-35, -20, 26), (30, 35, 32), (40, -40, 16)):
        disc(d, width * 0.16 + x * s, height * 0.20 + y * s, r * s, fill=150)

    def picture(shown, lifts, up=0.0, smoke=0, f=0):
        image = base.copy()
        d = ImageDraw.Draw(image)
        table.model(d, ground)
        if up or smoke:
            x, y = table.at(4.5, 4.5, 1 + up)
            long = (150 + 60 * (f % 3)) * s
            d.polygon([(x - 62 * s, y - 20 * s), (x, y + long), (x + 62 * s, y - 20 * s)], fill=255)
            d.polygon([(x - 26 * s, y - 20 * s), (x, y + long * 0.5), (x + 26 * s, y - 20 * s)], fill=120)
        if smoke:
            rng = random.Random(5)
            fade = max(0.0, 1 - max(0, smoke - 14) / 12)
            for _ in range(46):  # smoke made of loose round pieces
                a, reach = rng.uniform(0, math.tau), rng.uniform(0.3, 1)
                x, y = table.at(4.5, 4.5, 1)
                go = min(1, smoke / 9) * reach
                r = rng.uniform(26, 58) * (0.5 + 0.5 * go) * fade * s
                px, py = x + math.cos(a) * go * 620 * s, y + math.sin(a) * go * 230 * s - go * 60 * s
                if r > 3:
                    d.ellipse((px - r, py - r * 0.62, px + r, py + r * 0.62), fill=rng.choice((255, 225, 170)), outline=0, width=max(1, round(4 * s)))
        lifted = {b: up + lifts.get(b, 0) for b in shown} if up or lifts else {}
        if up:  # moves as one, so studs under other bricks stay hidden
            covered = {(b[0] + i, b[1] + j, b[2]) for b in shown for i in range(b[3]) for j in range(b[4])}
            for b in shown:
                table.brick(d, b, up, covered)
        else:
            table.model(d, shown, lifted)
        return image

    yield picture(ship, {}), 2500
    for f in range(1, 5):
        yield picture(ship, {}, 0, f, f), 150
    for f in range(1, 23):
        yield picture(ship, {}, 0.05 * f ** 2.05, f + 4, f), 150
    for shown, lifts in assemble(ship, 56, fall=8):
        yield picture(shown, lifts), 150
