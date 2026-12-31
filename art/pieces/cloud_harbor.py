"""A grayscale still: balloon ships dock at a harbor above a sea of clouds."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

TITLE = "Cloud harbor"
GRAY = True


def render(width, height):
    unit = min(width / 1872, height / 1404)
    rng = random.Random(4)
    image = Image.new("L", (1, height))
    image.putdata([int(45 + 190 * min(1, y / (height * 0.72)) ** 1.3) for y in range(height)])
    image = image.resize((width, height))
    draw = ImageDraw.Draw(image)

    def oval(x, y, rx, ry, tone):
        draw.ellipse((x - rx, y - ry, x + rx, y + ry), fill=tone)

    for _ in range(110):
        y = int(height * 0.4 * rng.random() ** 1.6)
        oval(rng.randrange(width), y, 2, 2, 250)

    # Three moons in a row, each at a different phase.
    for x, y, r, cut in ((0.60, 0.15, 58, 0.5), (0.735, 0.20, 100, 0.35), (0.90, 0.13, 42, 0.8)):
        x, y, r = x * width, y * height, r * unit
        oval(x, y, r, r, 252)
        shade = image.getpixel((int(x), max(0, int(y - r - 4))))
        oval(x + r * cut, y - r * 0.12, r, r, shade)

    def clouds(level, tone, size, count):
        nonlocal image, draw
        layer = Image.new("L", (width, height), 0)
        d = ImageDraw.Draw(layer)
        d.rectangle((0, level + size * 0.4, width, height), fill=255)
        for k in range(count):
            x = (k + rng.random()) * width / count
            r = size * rng.uniform(0.5, 1.15)
            d.ellipse((x - r * 1.5, level - r * 0.55, x + r * 1.5, level + r * 1.4), fill=255)
        layer = layer.filter(ImageFilter.GaussianBlur(3 * unit))
        shading = Image.new("L", (1, height))
        shading.putdata([max(0, min(255, int(tone - 70 * max(0, y - level + size * 0.5) / (height * 0.3))))
                         for y in range(height)])
        image.paste(shading.resize((width, height)), (0, 0), layer)
        draw = ImageDraw.Draw(image)

    def ship(x, y, s, dark, light):
        """An airship under a striped, pumpkin-shaped balloon."""
        s *= unit
        for k in range(5):
            half = (190 - 38 * k) * s
            oval(x, y, half, 105 * s, dark + (light - dark) * k // 4 if k % 2 == 0 else dark + 20)
        for k in (-1, -0.4, 0.4, 1):
            draw.line([(x + 120 * k * s, y + 80 * s), (x + 80 * k * s, y + 180 * s)], fill=dark, width=max(1, round(4 * s)))
        draw.polygon([(x - 120 * s, y + 175 * s), (x + 135 * s, y + 175 * s), (x + 90 * s, y + 232 * s),
                      (x - 85 * s, y + 232 * s)], fill=dark)
        for k in range(5):
            oval(x + (-64 + 34 * k) * s, y + 200 * s, 8 * s, 8 * s, 250)
        draw.polygon([(x - 185 * s, y), (x - 265 * s, y - 70 * s), (x - 240 * s, y), (x - 265 * s, y + 70 * s)], fill=dark)

    ship(width * 0.47, height * 0.36, 0.42, 120, 215)
    clouds(height * 0.62, 232, 75 * unit, 26)
    ship(width * 0.74, height * 0.47, 0.85, 60, 210)
    clouds(height * 0.75, 246, 110 * unit, 20)

    # The harbor: mushroom-shaped decks around one tall mast.
    mx, dark = width * 0.23, 18
    draw.polygon([(mx - 34 * unit, height * 0.2), (mx + 34 * unit, height * 0.2),
                  (mx + 95 * unit, height), (mx - 95 * unit, height)], fill=dark)
    draw.line([(mx, height * 0.08), (mx, height * 0.2)], fill=dark, width=max(2, round(9 * unit)))
    oval(mx, height * 0.08, 15 * unit, 15 * unit, 255)
    for level, half in ((0.24, 150), (0.42, 250), (0.62, 350)):
        y, half = level * height, half * unit
        draw.pieslice((mx - half * 0.72, y - half * 0.62, mx + half * 0.72, y + half * 0.62), 180, 360, fill=dark + 34)
        draw.rounded_rectangle((mx - half, y, mx + half, y + 24 * unit), radius=11 * unit, fill=dark)
        draw.polygon([(mx - half * 0.8, y + 22 * unit), (mx + half * 0.8, y + 22 * unit), (mx, y + half * 0.5)], fill=dark)
        count = int(half / (30 * unit))
        for k in range(count):
            a = math.pi * (k + 0.5) / count
            oval(mx + half * 0.5 * math.cos(a), y - 26 * unit - half * 0.18 * math.sin(a), 8 * unit, 11 * unit, 250)
    y = 0.62 * height
    draw.rectangle((mx + 330 * unit, y + 6 * unit, mx + 560 * unit, y + 20 * unit), fill=dark)
    for k in range(4):
        x = mx + (370 + 56 * k) * unit
        draw.line([(x, y + 6 * unit), (x, y - 40 * unit)], fill=dark, width=max(2, round(6 * unit)))
        oval(x, y - 46 * unit, 10 * unit, 10 * unit, 255)

    clouds(height * 0.90, 255, 135 * unit, 16)
    yield image, 1000
