"""A lighthouse whose beam is Rule 30, over a sea of Game of Life gliders."""
import random

from art.draw import canvas, disc, place, polar, stars

TITLE = "Rule 30 lighthouse"


def render(width, height):
    s = min(width / 1872, height / 1404)
    image, d = canvas(width, height)
    lx, ly = width * 0.80, height * 0.30
    sea = height * 0.79
    stars(d, width, sea, 110, random.Random(4), s)
    rows, row = 88, {0}
    step, spread = width * 1.06 / rows, 62
    middle = 188
    for r in range(rows):
        if r:
            for n in range(2 * r + 1):
                a0 = middle - spread / 2 + spread * n / (2 * r + 1)
                a1 = a0 + spread / (2 * r + 1)
                near, far = r * step, (r + 1) * step
                cell = [polar(lx, ly, near, a0), polar(lx, ly, far, a0), polar(lx, ly, far, a1), polar(lx, ly, near, a1)]
                d.polygon(cell, fill=255 if n - r in row else 0)
        row = {c for c in range(-r - 1, r + 2) if (c - 1 in row) != (c in row or c + 1 in row)}
    # Sea
    d.rectangle((0, sea, width, height), fill=0)
    d.line((0, sea, width, sea), fill=255, width=round(6 * s))
    cell = 15 * s
    glider = ((1, 0), (2, 1), (0, 2), (1, 2), (2, 2))
    for j in range(4):
        for i in range(24):
            ox, oy = (i * 6 + (j % 2) * 3) * cell - 40 * s, sea + (28 + j * 74) * s
            for gx, gy in glider:
                x, y = ox + gx * cell, oy + gy * cell
                d.rectangle((x, y, x + cell - 3 * s, y + cell - 3 * s), fill=255)
    # Rock and tower
    rock = [(-330, 0), (-250, -70), (-170, -60), (-110, -130), (120, -140), (190, -70), (270, -84), (380, 0)]
    d.polygon(place([(x, y + 26) for x, y in rock], lx, sea, s), fill=0, outline=255, width=round(7 * s))
    for k in range(9):
        x = lx + (-220 + k * 58) * s
        d.line((x, sea - (20 + 18 * (k % 3)) * s, x + 40 * s, sea + 8 * s), fill=255, width=round(5 * s))
    top, foot = ly + 62 * s, sea - 108 * s
    d.polygon([(lx - 60 * s, top), (lx + 60 * s, top), (lx + 104 * s, foot), (lx - 104 * s, foot)], fill=255)
    for k in range(1, 6, 2):
        y0, y1 = top + (foot - top) * k / 7, top + (foot - top) * (k + 1) / 7
        w0, w1 = (60 + 44 * k / 7) * s, (60 + 44 * (k + 1) / 7) * s
        d.polygon([(lx - w0, y0), (lx + w0, y0), (lx + w1, y1), (lx - w1, y1)], fill=0)
        d.line((lx + w0, y0, lx + w1, y1), fill=255, width=round(6 * s))
        d.line((lx - w0, y0, lx - w1, y1), fill=255, width=round(6 * s))
    d.rectangle((lx - 86 * s, top - 20 * s, lx + 86 * s, top + 4 * s), fill=255)
    d.rectangle((lx - 48 * s, ly - 52 * s, lx + 48 * s, top - 20 * s), fill=0, outline=255, width=round(7 * s))
    disc(d, lx, ly, 27 * s, fill=255)
    d.polygon([(lx - 66 * s, ly - 50 * s), (lx, ly - 128 * s), (lx + 66 * s, ly - 50 * s)], fill=255)
    disc(d, lx, ly - 136 * s, 13 * s, fill=255)
    yield image, 1000
