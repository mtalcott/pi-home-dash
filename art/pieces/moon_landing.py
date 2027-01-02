"""A lander touches down on the moon, waits, and lifts off again."""

import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, stars

TITLE = "Moon landing"
STILL = 64
FRAMES = 80


def ease(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(33)
    ground = height * 0.80
    base, d = canvas(width, height)
    stars(d, width, ground, 190, rng, s)
    # Home, half lit
    ex, ey, er = width * 0.20, height * 0.22, 135 * s
    disc(d, ex, ey, er, fill=255)
    for points in ([(-60, -80), (10, -95), (40, -50), (-5, -20), (20, 25), (-20, 70), (-50, 20), (-80, -20)],
                   [(60, -40), (100, -30), (105, 30), (70, 50), (50, 5)]):
        d.polygon(place(points, ex, ey, s), fill=90)
    disc(d, ex + 80 * s, ey + 30 * s, er * 1.02, fill=0)
    # Far mountains, then the plain
    ridge = [(0, ground)]
    x = 0
    while x < width:
        ridge.append((x, ground - rng.uniform(50, 230) * s))
        x += rng.uniform(70, 170) * s
    ridge += [(width, ground - 90 * s), (width, ground)]
    d.polygon(ridge, fill=70)
    for a, b in zip(ridge[1:-2], ridge[2:-1]):
        if b[1] > a[1]:
            d.polygon([a, b, (b[0], ground), (a[0] + (b[0] - a[0]) * 0.25, ground)], fill=170)
    d.rectangle((0, ground, width, height), fill=225)
    for _ in range(34):
        depth = rng.random() ** 1.5
        y = ground + 20 * s + depth * (height - ground)
        x, r = rng.uniform(0, width), (14 + 90 * depth) * s
        d.ellipse((x - r, y - r * 0.26, x + r, y + r * 0.26), fill=95)
        d.ellipse((x - r * 0.9, y - r * 0.10, x + r * 0.96, y + r * 0.26), fill=250)

    lx, rest = width * 0.60, ground + 64 * s

    def lander(d, y, thrust, f):
        w = max(2, round(6 * s))

        def shape(points, fill):
            points = place(points, lx, y, s)
            d.polygon(points, fill=fill)
            d.line(points + points[:2], fill=0 if fill else 255, width=w, joint="curve")

        if thrust > 0:
            length = (150 + 60 * (f % 3)) * thrust
            d.polygon(place([(-34, -92), (0, -92 + length), (34, -92)], lx, y, s), fill=255)
        for side in (-1, 1):
            leg = [(side * 110, -190), (side * 205, -8)]
            for points in (leg, [(side * 100, -110), (side * 178, -58)]):
                d.line(place(points, lx, y, s), fill=0, width=w * 4)
                d.line(place(points, lx, y, s), fill=255, width=w * 2)
            d.ellipse((*place([(side * 205 - 38, -14)], lx, y, s)[0], *place([(side * 205 + 38, 8)], lx, y, s)[0]),
                      fill=255, outline=0, width=w)
        shape([(-30, -120), (30, -120), (48, -84), (-48, -84)], 0)
        shape([(-140, -215), (140, -215), (150, -120), (-150, -120)], 255)
        for x in (-75, 0, 75):
            d.line(place([(x, -213), (x, -122)], lx, y, s), fill=0, width=w)
        shape([(-95, -215), (-125, -280), (-100, -375), (-45, -410), (45, -410), (100, -375), (125, -280), (95, -215)], 0)
        shape([(-86, -352), (-24, -362), (-34, -306), (-74, -300)], 255)
        shape([(86, -352), (24, -362), (34, -306), (74, -300)], 255)
        shape([(-26, -288), (26, -288), (26, -218), (-26, -218)], 255)
        d.line(place([(60, -404), (60, -462)], lx, y, s), fill=255, width=w)
        d.pieslice((lx + 20 * s, y - 506 * s, lx + 100 * s, y - 426 * s), 0, 180, fill=255)

    for i in range(FRAMES):
        f = (i + 40) % FRAMES  # start landed, with the flag out
        t = f / FRAMES
        high = (1 - ease(0.0, 0.40, t)) + ease(0.72, 1.0, t) ** 1.4
        y = rest - high * (height * 1.05)
        thrust = 1.0 if t < 0.40 or t > 0.70 else 0.0
        image = base.copy()
        d = ImageDraw.Draw(image)
        near = max(0.0, 1 - high * 3.2)
        # Shadow grows as the lander nears the ground
        half = (90 + 170 * near) * s
        if high < 0.7:
            d.ellipse((lx - half, rest - 16 * s, lx + half * 1.35, rest + 24 * s), fill=30)
        if thrust and near > 0:
            puff = random.Random(f)
            for _ in range(int(46 * near)):
                side = puff.choice((-1, 1))
                reach = puff.uniform(90, 620) * near
                r = puff.uniform(9, 34) * s
                disc(d, lx + side * reach * s, rest - puff.uniform(0, 60 + reach * 0.16) * s, r, fill=puff.choice((255, 255, 150)))
        lander(d, y, thrust, f)
        flag = ease(0.46, 0.52, t) * (1 - ease(0.64, 0.69, t))
        if flag > 0.02:
            x, foot = lx + 400 * s, rest + 26 * s
            top = foot - 230 * flag * s
            d.line((x, foot, x, top), fill=0, width=max(2, round(16 * s)))
            d.line((x, foot, x, top), fill=255, width=max(1, round(7 * s)))
            d.rectangle((x, top, x + 140 * s, top + 84 * s * flag), fill=255, outline=0, width=max(1, round(5 * s)))
            disc(d, x + 70 * s, top + 42 * s * flag, 22 * s * flag, fill=0)
        yield image, 180
