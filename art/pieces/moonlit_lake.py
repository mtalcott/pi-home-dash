"""A grayscale still: a canoe crosses a lake under a full moon."""
import random

from PIL import ImageDraw

from art.draw import disc, place, stars
from art.landscape import cloud, glitter, height_at, mist, peak, pine, reflect, ridge, sky

TITLE = "Moonlit lake"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    w, h = width, height
    rng = random.Random(33)
    shore = round(h * 0.62)
    mx, my = w * 0.64, h * 0.20
    image = sky(w, h, 18, 74, (mx, my, 760 * s, 176))
    d = ImageDraw.Draw(image)
    stars(d, w, h * 0.5, 150, rng, s * 1.2, 220)
    disc(d, mx, my, 128 * s, fill=252)
    for x, y, r in ((-40, -34, 30), (26, -54, 18), (38, 22, 36), (-30, 44, 22), (-74, 14, 14)):
        disc(d, mx + x * s, my + y * s, r * s, fill=214)
    for x, y, half, thick, tone in ((0.70, 0.27, 420, 30, 120), (0.42, 0.15, 340, 26, 92)):
        cloud(image, x * w, y * h, half * s, thick * s, tone, rng)
    d = ImageDraw.Draw(image)
    for top, left, right, light, dark in (((0.86, 0.36), (0.55, 0.63), (1.2, 0.63), 108, 66), ((0.10, 0.33), (-0.2, 0.63), (0.42, 0.63), 104, 62), ((0.38, 0.27), (0.08, 0.63), (0.74, 0.63), 136, 70)):
        peak(d, *((p[0] * w, p[1] * h) for p in (top, left, right)), light, dark, rng, 40 * s, 7)
    mist(image, h * 0.50, h * 0.62, 138, 0.8)
    d = ImageDraw.Draw(image)
    line = ridge([(0, h * 0.575), (w * 0.25, h * 0.60), (w * 0.55, h * 0.612), (w * 0.8, h * 0.60), (w, h * 0.57)], 8 * s, rng)
    d.polygon([(0, shore)] + line + [(w, shore)], fill=26)
    x = 0
    while x < w:
        pine(d, x, height_at(line, x) + 8 * s, rng.uniform(45, 105) * s * (1.25 - 0.6 * (0.3 < x / w < 0.75)), 26, rng)
        x += rng.uniform(14, 34) * s
    reflect(image, shore, 0.80, 4 * s)
    d = ImageDraw.Draw(image)
    for _ in range(60):  # ripples
        y = shore + (h - shore) * rng.random() ** 1.4
        x, half = rng.uniform(0, w), rng.uniform(40, 170) * s
        d.line((x - half, y, x + half, y), fill=rng.choice((30, 92)), width=max(1, round(3 * s)))
    glitter(d, mx, shore + 5 * s, h * 0.98, 150, 246, rng, s, 34, 90)
    # Canoe and paddler, with their reflection
    x, y, k = w * 0.40, h * 0.80, 1.25 * s
    d.polygon(place([(-200, 4), (-120, 32), (120, 32), (200, 4), (120, 14), (-120, 14)], x, y + 8 * k, k), fill=16)
    d.line((x - 230 * k, y + 44 * k, x + 210 * k, y + 44 * k), fill=150, width=max(1, round(4 * k)))
    d.polygon(place([(-200, -46), (-172, -6), (-120, 14), (120, 14), (172, -6), (200, -46), (150, -20), (0, -12), (-150, -20)], x, y, k), fill=8)
    d.line(place([(-176, -30), (-120, -14), (0, -8), (120, -14), (176, -30)], x, y, k), fill=150, width=max(1, round(4 * k)))
    d.polygon(place([(-34, -8), (-28, -74), (-12, -92), (12, -90), (24, -70), (26, -8)], x, y, k), fill=8)
    disc(d, x + 2 * k, y - 112 * k, 19 * k, fill=8)
    d.polygon(place([(-30, -122), (34, -120), (22, -128), (14, -142), (-12, -142), (-18, -128)], x, y, k), fill=8)
    d.line(place([(-8, -96), (64, 26)], x, y, k), fill=8, width=max(2, round(8 * k)))
    d.polygon(place([(54, 14), (68, 8), (88, 48), (74, 56)], x, y, k), fill=8)
    d.line(place([(10, -78), (38, -40), (14, -56)], x, y, k), fill=8, width=max(2, round(13 * k)))
    d.line(place([(24, -90), (30, -40)], x, y, k), fill=150, width=max(1, round(4 * k)))
    # Dark trees and reeds up close
    for px, foot, tall in ((0.02, 1.02, 1080), (0.11, 1.03, 760), (0.97, 1.02, 900)):
        pine(d, px * w, foot * h, tall * s, 6, rng)
    for _ in range(46):
        x = rng.choice((rng.uniform(0.16, 0.30), rng.uniform(0.80, 0.94))) * w
        tall, lean = rng.uniform(70, 210) * s, rng.uniform(-26, 26) * s
        d.line((x, h, x + lean * 0.4, h - tall * 0.6, x + lean, h - tall), fill=6, width=max(2, round(5 * s)))
        if rng.random() < 0.3:
            d.ellipse((x + lean - 7 * s, h - tall - 30 * s, x + lean + 7 * s, h - tall + 14 * s), fill=6)
    yield image, 1000
