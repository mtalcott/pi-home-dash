"""New Year's: a film-style countdown from ten, one number a second."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar
from art.newyear import coming_year, text

TITLE = "Countdown"


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy = width / 2, height / 2

    # The greeting comes first, because it is the picture that stays up.
    rng = random.Random(5)
    paper = [(rng.uniform(0, width), rng.uniform(0, height), rng.uniform(12, 30), rng.uniform(0, 180), rng.randrange(3))
             for _ in range(150)]
    for f in range(12):
        image, d = canvas(width, height)
        for x, y, size, turn, kind in paper:
            y = (y + f * height / 12) % height
            if kind == 0:
                disc(d, x, y, size * 0.5 * s, fill=255)
            elif kind == 1:
                d.polygon(place([(-size, -6), (size, -6), (size, 6), (-size, 6)], x, y, s, turn + f * 30), fill=255)
            else:
                d.polygon(place([(-size * .7, size * .5), (size * .7, size * .5), (0, -size * .7)], x, y, s, turn + f * 30), outline=255, width=max(1, round(4 * s)))
        d.rounded_rectangle((cx - 800 * s, cy - 390 * s, cx + 800 * s, cy + 380 * s), 60 * s, fill=0, outline=255, width=round(12 * s))
        text(d, cx, cy - 210 * s, "HAPPY NEW YEAR", 170 * s, edge_width=3 * s)
        text(d, cx, cy + 105 * s, str(coming_year()), 480 * s, edge_width=8 * s)
        yield image, 400

    for number in range(10, 0, -1):
        for part in range(4):
            image, d = canvas(width, height, 255)
            r = 590 * s
            d.pieslice((cx - 1400 * s, cy - 1400 * s, cx + 1400 * s, cy + 1400 * s), -90, -90 + 90 * part + 1, fill=205)
            d.line((0, cy, width, cy), fill=0, width=round(6 * s))
            d.line((cx, 0, cx, height), fill=0, width=round(6 * s))
            d.line((cx, cy, *polar(cx, cy, 1300 * s, -90 + 90 * part)), fill=0, width=round(16 * s))
            disc(d, cx, cy, r, outline=0, width=round(14 * s))
            disc(d, cx, cy, r - 60 * s, fill=255, outline=0, width=round(14 * s))
            text(d, cx, cy - 10 * s, str(number), 800 * s, fill=0, edge_width=12 * s)
            yield image, 250
