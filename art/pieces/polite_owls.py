"""Owls on a branch take turns blinking. One turns its head all the way around."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, smooth, stars

TITLE = "Polite owls"
STILL = 25
OWLS = 7
FRAMES = 28


def owl(d, x, y, s, eyes, nod, away):
    w = max(1, round(6 * s))
    body = smooth([(-92, 0), (-108, -120), (-80, -225), (80, -225), (108, -120), (92, 0), (0, 26)])
    d.polygon(place(body, x, y, s), fill=0, outline=255, width=w)
    for row in range(5):  # carved chest feathers
        for col in range(-2 + row % 2, 3):
            px, py = x + (col * 32 - 16 * (row % 2)) * s, y - (150 - row * 32) * s
            d.arc((px - 13 * s, py - 13 * s, px + 13 * s, py + 13 * s), 10, 170, fill=255, width=w)
    for side in (-1, 1):
        d.line(place([(88, -190), (70, -110), (78, -25)], x, y, s, flip=side < 0), fill=255, width=w, joint="curve")
        for k in (18, 36, 54):
            disc(d, x + side * k * s, y + 20 * s, 9 * s, fill=255)
    hy = y + nod * s
    head = [(-112, -345), (-80, -302), (0, -318), (80, -302), (112, -345), (110, -235), (72, -180), (-72, -180), (-110, -235)]
    d.polygon(place(head, x, hy, s), fill=0, outline=255, width=w)
    if away:
        for row in range(4):
            for col in range(-2, 3):
                px, py = x + (col * 34 + 17 * (row % 2) - 8) * s, hy - (290 - row * 28) * s
                d.line((px, py, px, py + 15 * s), fill=255, width=w)
        return
    for side in (-1, 1):
        ex, ey = x + side * 48 * s, hy - 250 * s
        if eyes:
            disc(d, ex, ey, 42 * s, fill=255)
            disc(d, ex, ey, 21 * s, fill=0)
            disc(d, ex - 7 * s, ey - 7 * s, 7 * s, fill=255)
        else:
            disc(d, ex, ey, 42 * s, fill=0, outline=255, width=w)
            d.arc((ex - 26 * s, ey - 22 * s, ex + 26 * s, ey + 18 * s), 15, 165, fill=255, width=round(8 * s))
    d.polygon(place([(-15, -228), (15, -228), (0, -192)], x, hy, s), fill=255)


def render(width, height):
    s = min(width / 1872, height / 1404)
    base, d = canvas(width, height)
    stars(d, width, height * 0.62, 70, random.Random(11), s)
    mx, my = width * 0.79, height * 0.23
    disc(d, mx, my, 165 * s, fill=255)
    disc(d, mx - 70 * s, my - 35 * s, 150 * s, fill=0)
    branch_y = height * 0.80

    def sag(x):
        return branch_y + 34 * s * math.sin(x / width * math.pi)

    top = [(x, sag(x)) for x in range(-20, width + 21, 20)]
    bottom = [(x, sag(x) + (62 - 24 * x / width) * s) for x in range(width + 20, -21, -20)]
    d.polygon(top + bottom, fill=0, outline=255, width=round(7 * s))
    for k in range(26):
        x = (k + 0.5) * width / 26
        y = sag(x) + (18 + 12 * (k % 3)) * s
        d.line((x - 40 * s, y, x + 30 * s, y + 3 * s), fill=255, width=round(4 * s))
    for k, x in enumerate((0.08, 0.36, 0.64, 0.93)):
        bx, by = x * width, sag(x * width) + 45 * s
        tip = (bx + (-1) ** k * 60 * s, by + 120 * s)
        d.line((bx, by, *tip), fill=255, width=round(8 * s))
        for a in (30, 90, 150):
            lx, ly = polar(*tip, 48 * s, a)
            d.ellipse((lx - 20 * s, ly - 34 * s, lx + 20 * s, ly + 34 * s), outline=255, width=round(5 * s))
    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        for i in range(OWLS):
            x = (i + 0.5) * (width - 60 * s) / OWLS + 30 * s
            size = s * (1.0 + 0.13 * math.sin(i * 2.4 + 1))
            turn = (f - 2 - i * 2) in (0, 1)
            away = i == 4 and 18 <= f <= 23
            eyes = not turn and not (i != 4 and f in (24, 25))
            owl(d, x, sag(x) - 8 * s, size, eyes, 16 if turn else 0, away)
        yield image, 260
