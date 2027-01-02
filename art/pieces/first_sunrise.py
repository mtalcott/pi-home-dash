"""New Year's: a grayscale still of the year's first sunrise over a mountain lake."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from art.draw import canvas, disc, place

TITLE = "First sunrise"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(1)
    shore = round(height * 0.66)
    sx, sy = width * 0.60, height * 0.43
    glow = Image.radial_gradient("L").resize((round(2600 * s), round(2000 * s)))
    image, d = canvas(width, height, 88)
    light = glow.point(lambda v: 255 - v)
    image.paste(250, (round(sx - light.width / 2), round(sy - light.height / 2)), light)
    d = ImageDraw.Draw(image)
    for k in range(8):  # thin bands of cloud
        y = height * (0.07 + 0.042 * k) + rng.uniform(-8, 8) * s
        x, half = rng.uniform(0.1, 0.9) * width, rng.uniform(180, 520) * s
        d.ellipse((x - half, y - 9 * s, x + half, y + 9 * s), fill=228 if k % 2 else 120)
    disc(d, sx, sy, 120 * s, fill=255)

    def range_of_hills(level, rough, tone, seed):
        r = random.Random(seed)
        points = [(0.0, level), (float(width), level)]
        spread = rough
        for _ in range(8):  # midpoint displacement
            new = []
            for a, b in zip(points, points[1:]):
                new += [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + r.uniform(-spread, spread) - spread * 0.18)]
            points = new + [points[-1]]
            spread *= 0.52
        d.polygon([(0, shore)] + points + [(width, shore)], fill=tone)

    range_of_hills(height * 0.50, 230 * s, 165, 4)
    range_of_hills(height * 0.57, 150 * s, 118, 11)
    range_of_hills(height * 0.63, 70 * s, 72, 6)

    # The lake mirrors everything above it, a little darker
    mirror = image.crop((0, shore - (height - shore), width, shore)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    mirror = mirror.filter(ImageFilter.GaussianBlur(3 * s)).point(lambda v: round(v * 0.84))
    image.paste(mirror, (0, shore))
    d = ImageDraw.Draw(image)
    for _ in range(130):  # sun glitter
        t = rng.random()
        y = shore + 6 * s + t * (height - shore) * 0.86
        x = sx + rng.gauss(0, 45 + 120 * t) * s
        half = (12 + 52 * t) * s
        d.line((x - half, y, x + half, y), fill=252, width=max(1, round((2 + 5 * t) * s)))

    def pine(x, foot, tall, tone):
        d.rectangle((x - tall * 0.02, foot - tall * 0.12, x + tall * 0.02, foot), fill=tone)
        for k in range(9):
            y = foot - tall * (0.08 + 0.092 * k)
            half = tall * 0.20 * (1 - k / 9.5)
            d.polygon([(x - half, y), (x, y - tall * 0.20), (x + half, y)], fill=tone)

    d.polygon([(0, height), (0, height * 0.79), (width * 0.18, height * 0.84), (width * 0.40, height * 0.93), (width * 0.62, height)], fill=14)
    for x, foot, tall in ((0.02, 0.84, 640), (0.09, 0.87, 820), (0.165, 0.88, 560), (0.225, 0.90, 400), (0.96, 1.02, 760), (1.0, 1.0, 560)):
        pine(x * width, foot * height, tall * s, 14)
    # Two people on the shore, watching
    for x, tall in ((0.335, 100), (0.365, 86)):
        x, foot, k = x * width, height * 0.922, tall / 100 * s
        d.polygon(place([(-15, 0), (-21, -66), (-12, -80), (12, -80), (21, -66), (15, 0)], x, foot, k), fill=14)
        disc(d, x, foot - 96 * k, 14 * k, fill=14)
    d.line((width * 0.335 + 12 * s, height * 0.922 - 46 * s, width * 0.365 - 10 * s, height * 0.922 - 42 * s), fill=14, width=max(2, round(9 * s)))
    yield image, 1000
