"""A grayscale still: a lit cabin below snowy peaks."""
import random

from PIL import ImageDraw

from art.draw import disc, smooth
from art.landscape import cloud, mist, peak, pine, sky

TITLE = "Snowy pass"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    w, h = width, height
    rng = random.Random(21)
    image = sky(w, h, 78, 176)
    for x, y, half, thick, tone in ((0.24, 0.10, 520, 60, 150), (0.80, 0.17, 460, 50, 160)):
        cloud(image, x * w, y * h, half * s, thick * s, tone, rng)
    d = ImageDraw.Draw(image)
    for top, left, right, light, dark in (  # far peaks first
        ((0.14, 0.30), (-0.20, 0.66), (0.44, 0.66), 214, 142), ((0.86, 0.27), (0.56, 0.66), (1.22, 0.66), 214, 142),
        ((0.50, 0.12), (0.12, 0.70), (0.90, 0.70), 250, 112),
    ):
        peak(d, *((p[0] * w, p[1] * h) for p in (top, left, right)), light, dark, rng, 46 * s, 9)
    mist(image, 0.50 * h, 0.70 * h, 226, 0.95)
    d = ImageDraw.Draw(image)

    def bank(points, tone):
        d.polygon(smooth([(x * w, y * h) for x, y in points], closed=False) + [(w, h), (0, h)], fill=tone)

    bank(((0, 0.62), (0.2, 0.66), (0.45, 0.70), (0.7, 0.67), (1, 0.61)), 205)
    for _ in range(70):  # woods across the valley
        x = rng.choice((rng.uniform(-0.02, 0.30), rng.uniform(0.68, 1.02)))
        pine(d, x * w, (0.655 + 0.05 * rng.random() + 0.03 * (0.3 < x < 0.68)) * h, rng.uniform(60, 125) * s, 84, rng, 190)
    bank(((0, 0.74), (0.25, 0.71), (0.5, 0.76), (0.75, 0.78), (1, 0.72)), 238)
    # A path winds from the front up to the door
    d.polygon(smooth([(x * w, y * h) for x, y in ((0.612, 0.795), (0.60, 0.83), (0.52, 0.87), (0.50, 0.93), (0.56, 1.02), (0.70, 1.02), (0.58, 0.93), (0.585, 0.88), (0.64, 0.84), (0.632, 0.795))]), fill=196)
    # Cabin
    x, y, k = 0.62 * w, 0.80 * h, 1.25 * s
    d.polygon([(x + 60 * k, y - 150 * k), (x + 60 * k, y - 205 * k), (x + 86 * k, y - 205 * k), (x + 86 * k, y - 130 * k)], fill=50)
    d.rectangle((x - 110 * k, y - 92 * k, x + 118 * k, y), fill=44)
    for n in range(1, 5):
        d.line((x - 110 * k, y - n * 18 * k, x + 118 * k, y - n * 18 * k), fill=88, width=max(1, round(3 * k)))
    d.polygon([(x - 140 * k, y - 84 * k), (x - 92 * k, y - 172 * k), (x + 100 * k, y - 172 * k), (x + 148 * k, y - 84 * k)], fill=255)
    d.line((x - 140 * k, y - 84 * k, x + 148 * k, y - 84 * k), fill=120, width=max(1, round(6 * k)))
    d.rectangle((x - 14 * k, y - 64 * k, x + 24 * k, y), fill=20)
    for dx in (-82, 56):
        d.rectangle((x + dx * k, y - 62 * k, x + (dx + 40) * k, y - 28 * k), fill=255, outline=16, width=max(1, round(4 * k)))
        d.line((x + (dx + 20) * k, y - 62 * k, x + (dx + 20) * k, y - 28 * k), fill=16, width=max(1, round(3 * k)))
    for n in range(9):  # smoke
        cloud(image, x + (76 + n * n * 1.6) * k, y - (222 + n * 25) * k, (16 + 5 * n) * k, (22 + 4 * n) * k, 212, rng)
    d = ImageDraw.Draw(image)
    for px, foot, tall in ((0.33, 0.84, 330), (0.40, 0.82, 230), (0.80, 0.85, 300), (0.27, 0.90, 500), (0.90, 0.90, 520), (0.07, 0.97, 860), (0.17, 0.99, 640), (0.99, 1.0, 900)):
        pine(d, px * w, foot * h, tall * s, 26, rng, 128)
    for _ in range(90):  # a few flakes
        disc(d, rng.uniform(0, w), rng.uniform(0, h * 0.7), rng.choice((2, 3, 4)) * s, fill=255)
    yield image, 1000
