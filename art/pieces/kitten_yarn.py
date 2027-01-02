"""A kitten bats at a dangling ball of yarn. White on black."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen, cat
from art.draw import canvas, disc, stars

TITLE = "Kitten and yarn"
STILL = 12
FRAMES = 32


def render(width, height):
    s = min(width / 1872, height / 1404)
    base, d = canvas(width, height)
    # A window with the moon
    x0, y0, x1, y1 = width * 0.06, height * 0.09, width * 0.34, height * 0.55
    stars(d, x1, y1, 60, random.Random(4), s)
    d.rectangle((0, 0, x0, height), fill=0)
    d.rectangle((0, 0, width, y0), fill=0)
    disc(d, x0 + 330 * s, y0 + 190 * s, 92 * s, fill=255)
    disc(d, x0 + 292 * s, y0 + 168 * s, 82 * s, fill=0)
    d.rectangle((x0, y0, x1, y1), outline=255, width=round(12 * s))
    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=255, width=round(8 * s))
    d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=255, width=round(8 * s))
    d.rectangle((x0 - 26 * s, y1, x1 + 26 * s, y1 + 22 * s), fill=255)
    floor = height * 0.90
    d.ellipse((width * 0.16, floor - 90 * s, width * 0.90, floor + 100 * s), fill=0, outline=255, width=round(8 * s))
    d.ellipse((width * 0.19, floor - 66 * s, width * 0.87, floor + 76 * s), outline=255, width=round(4 * s))

    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        turn = f / FRAMES * math.tau
        swing = math.sin(turn * 2)  # -1 is closest to the kitten
        a = math.radians(3 + 13 * swing)
        top, long = (width * 0.70, -40 * s), height * 0.60
        bx, by = top[0] + long * math.sin(a), top[1] + long * math.cos(a)
        d.line((*top, bx, by), fill=255, width=round(6 * s))
        yarn = Pen(d, bx, by, 1.15 * s, math.degrees(-a), edge=255, width=6)
        yarn.shape(0, ("oval", 0, 0, 82, 82))
        for k in (-48, -24, 0, 24, 48):
            yarn.line([(-math.sqrt(max(0, 76 ** 2 - k * k)), k), (0, k + 16), (math.sqrt(max(0, 76 ** 2 - k * k)), k)], 3.4)
        yarn.line([(-34, -68), (-12, 0), (-30, 70)], 3.4)
        yarn.line([(30, -70), (14, 0), (34, 66)], 3.4)

        p = Pen(d, width * 0.46, floor + 4 * s, 1.6 * s, edge=0, width=6)
        flick = 18 * math.sin(turn * 2 + 1)
        p.shape(255, ("limb", [(-70, -30), (-150, -20), (-196, -70), (-180 + flick, -136)], 17, 13))
        p.spot(90, *[("oval", x, y, 6, 17, r) for x, y, r in ((-120, -22, 0), (-168, -40, 50))])
        p.shape(255, ("oval", 0, -106, 80, 108), ("oval", -58, -44, 50, 46), ("oval", 58, -44, 50, 46))
        p.spot(90, *[("limb", [(-70, y), (-44, y + 5)], 7, 3) for y in (-140, -112)])
        p.shape(255, ("limb", [(-28, -120), (-30, -18)], 21, 20), ("oval", -34, -13, 29, 16))
        reach = max(0.0, -swing)  # the paw goes up when the yarn comes close
        paw = (62 + 110 * reach, -20 - 215 * reach)
        p.shape(255, ("limb", [(34, -146), (62 + 34 * reach, -90 - 70 * reach), paw], 21, 20), ("oval", *paw, 25, 22))
        for dx in (-8, 8):
            p.line([(paw[0] + dx, paw[1] - 14), (paw[0] + dx, paw[1] - 4)], 2.4, 0)
        cat(p.joint(0, -262, 7 + 5 * swing), shut=f in (20, 21))
        yield image, 110
