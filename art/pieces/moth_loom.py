"""A moth strings a crescent moon out of straight threads."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, smooth, stars

TITLE = "Moth loom"
THREADS = 132


def moth(d, x, y, s, flap):
    w = max(1, round(4 * s))
    for side in (-1, 1):
        reach = 0.45 + 0.55 * flap
        upper = [(0, -18), (55 * reach, -80), (125 * reach, -92), (118 * reach, -25), (40 * reach, 12)]
        lower = [(0, 0), (62 * reach, 12), (80 * reach, 58), (38 * reach, 78), (8, 34)]
        for shape in (lower, upper):
            d.polygon(place(smooth(shape), x, y, s, flip=side < 0), fill=255, outline=0, width=w)
        disc(d, x + side * 78 * reach * s, y - 58 * s, 13 * s, fill=0)
        d.line(place([(4, -40), (22, -78), (44, -88)], x, y, s, flip=side < 0), fill=255, width=w)
    d.ellipse((x - 13 * s, y - 45 * s, x + 13 * s, y + 52 * s), fill=255, outline=0, width=w)


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy, big = width / 2, height / 2, 610 * s
    small, shift = big * 0.70, big * 0.27
    ix, iy = cx + shift * math.cos(math.radians(-25)), cy + shift * math.sin(math.radians(-25))
    chords = []
    for i in range(THREADS):  # threads touch the inner circle, so together they leave it dark
        a = math.radians(i * 360 / THREADS)
        nx, ny = math.cos(a), math.sin(a)
        px, py = ix + small * nx - cx, iy + small * ny - cy
        along = -px * ny + py * nx
        half = math.sqrt(big * big - (px * px + py * py) + along * along)
        chords.append(tuple((cx + px - ny * k, cy + py + nx * k) for k in (-along - half, -along + half)))
    order = [(i * 5) % THREADS for i in range(THREADS)] if THREADS % 5 else list(range(THREADS))
    base, d = canvas(width, height)
    stars(d, width, height, 90, random.Random(5), s)
    disc(d, cx, cy, big + 14 * s, fill=0)
    for i in range(THREADS):
        for x, y in chords[i]:
            disc(d, x, y, 5 * s, fill=255)

    def frame(count, f, spot=None):
        image = base.copy()
        d = ImageDraw.Draw(image)
        for i in order[:count]:
            d.line(chords[i], fill=255, width=max(1, round(2 * s)))
        x, y = spot or (cx + 0.32 * big, cy - 0.12 * big)
        if spot is None:
            y += 10 * s * math.sin(f * 1.5)
        elif count:
            d.line((chords[order[count - 1]][0], (x, y)), fill=255, width=max(1, round(2 * s)))
        moth(d, x, y, s * 1.35, abs(math.cos(f * 1.3)))
        return image

    f = 0
    for _ in range(6):
        yield frame(THREADS, f), 250
        f += 1
    for count in (100, 60, 25, 0):
        yield frame(count, f), 250
        f += 1
    for count in range(4, THREADS + 1, 4):
        x, y = chords[order[count - 1]][1]
        yield frame(count, f, (cx + (x - cx) * 0.9, cy + (y - cy) * 0.9)), 200
        f += 1
