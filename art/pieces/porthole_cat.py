"""A ship's cat watches a wormhole through a round window."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, smooth

TITLE = "Porthole cat"
FRAMES = 16


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy, radius = width / 2, height * 0.45, 520 * s
    base, d = canvas(width, height)
    rng = random.Random(3)
    # Riveted wall panels
    for x in range(0, width, max(1, round(312 * s))):
        d.line((x, 0, x, height), fill=255, width=max(1, round(3 * s)))
        for y in range(round(40 * s), height, max(1, round(88 * s))):
            disc(d, x + 22 * s, y, 5 * s, fill=255)
    disc(d, cx, cy, radius + 95 * s, fill=255)
    disc(d, cx, cy, radius + 78 * s, fill=0)
    for a in range(0, 360, 20):
        x, y = polar(cx, cy, radius + 48 * s, a)
        disc(d, x, y, 13 * s, fill=255)
    disc(d, cx, cy, radius + 18 * s, fill=255)
    sill = cy + radius * 0.80
    sectors, shrink, twist = 12, 0.80, 15
    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        disc(d, cx, cy, radius, fill=0)
        t = f / FRAMES * 2  # two rings per loop returns the checks to their start
        for k in range(-2, 24):
            outer = radius * shrink ** (k - t)
            inner = outer * shrink
            if inner > radius:
                continue
            for n in range(0, sectors, 2):
                a0 = (n + k % 2) * 360 / sectors
                span = 360 / sectors
                turn_out, turn_in = (k - t) * twist, (k + 1 - t) * twist
                pts = [polar(cx, cy, min(outer, radius), a0 + turn_out + span * j / 6) for j in range(7)]
                pts += [polar(cx, cy, inner, a0 + turn_in + span * j / 6) for j in range(6, -1, -1)]
                d.polygon(pts, fill=255)
        disc(d, cx, cy, 26 * s, fill=255)
        # Sill and cat
        half = math.sqrt(max(0, (radius + 18 * s) ** 2 - (sill - cy) ** 2))
        d.rectangle((cx - half - 60 * s, sill, cx + half + 60 * s, sill + 46 * s), fill=255)
        d.rectangle((cx - half - 60 * s, sill + 46 * s, cx + half + 60 * s, sill + 56 * s), fill=0)
        x, y = cx + 20 * s, sill + 3 * s
        body = smooth([(-130, 0), (-140, -110), (-95, -235), (-70, -300), (70, -300), (95, -235), (145, -110), (135, 0)])
        ear = 10 if f in (6, 7) else 0
        head = [(-128, -385), (-122, -505 + ear), (-50, -442), (50, -442), (122, -505), (128, -385),
                (108, -315), (45, -270), (-45, -270), (-108, -315)]
        sway = math.sin(2 * math.pi * f / FRAMES)
        tail = smooth([(60, -30), (110, -24), (215, -14), (290, -50 - 20 * sway), (300 + 20 * sway, -140), (250 + 60 * sway, -200)], steps=30, closed=False)
        for grow, color in ((14, 255), (0, 0)):  # white rim keeps the cat clear of the pattern
            w = grow * 2
            pts = place(tail, x, y, s)
            for point in pts:
                disc(d, *point, (22 + grow) * s, fill=color)
            for shape in (body, head):
                pts = place(shape, x, y, s)
                d.polygon(pts, fill=color)
                if grow:
                    d.line(pts + pts[:2], fill=color, width=round(w * s), joint="curve")
        d.rectangle((cx - 200 * s, sill, cx + 400 * s, sill + 46 * s), fill=255)
        yield image, 200
