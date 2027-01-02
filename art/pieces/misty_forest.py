"""A grayscale still: pine ridges fade into the morning mist."""
import random

from PIL import ImageDraw

from art.draw import disc
from art.landscape import birds, height_at, mist, pine, ridge, sky

TITLE = "Misty forest"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(8)
    image = sky(width, height, 176, 238, (width * 0.68, height * 0.20, 900 * s, 255))
    d = ImageDraw.Draw(image)
    disc(d, width * 0.68, height * 0.20, 84 * s, fill=255)
    birds(d, ((560, 300, 1.2), (650, 250, 0.9), (700, 330, 0.8), (480, 230, 0.7)), 70, s)
    layers = (  # height of each ridge from left to right, tree size, tone
        ((0.36, 0.27, 0.33, 0.40, 0.34), 34, 196),
        ((0.40, 0.45, 0.42, 0.36, 0.43), 62, 160),
        ((0.47, 0.53, 0.58, 0.52, 0.47), 110, 118),
        ((0.66, 0.60, 0.68, 0.71, 0.63), 190, 74),
        ((0.76, 0.84, 0.90, 0.85, 0.77), 340, 34),
    )
    for n, (levels, tall, tone) in enumerate(layers):
        d = ImageDraw.Draw(image)
        line = ridge([(width * k / 4, height * y) for k, y in enumerate(levels)], (46 - 5 * n) * s, rng)
        d.polygon([(0, height)] + line + [(width, height)], fill=tone)
        x = -20 * s
        while x < width + 20 * s:
            pine(d, x, height_at(line, x) + tall * 0.12 * s, tall * s * rng.uniform(0.65, 1.2), tone, rng)
            x += tall * s * rng.uniform(0.20, 0.42)
        if n < 4:
            low = max(levels) * height
            mist(image, low - 10 * s, low + (0.17 if n < 3 else 0.23) * height, 236 - 12 * n, 0.9)
    d = ImageDraw.Draw(image)
    for x, tall in ((0.05, 900), (0.93, 1040)):
        pine(d, x * width, height * 1.03, tall * s, 12, rng)
    yield image, 1000
