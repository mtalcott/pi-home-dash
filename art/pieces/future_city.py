"""A grayscale still: a city of the future at dusk, under a ringed planet."""

import math
import random

from PIL import Image, ImageDraw, ImageFilter

from art.draw import canvas, disc, place, polar, stars

TITLE = "Future city"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(8)
    sky = Image.new("L", (1, height))
    sky.putdata([int(18 + 190 * min(1, y / (height * 0.80)) ** 2.0) for y in range(height)])
    image = sky.resize((width, height))
    d = ImageDraw.Draw(image)
    stars(d, width, height * 0.45, 130, rng, s, 235)

    # Planet with rings, lit from the left
    px, py, r = width * 0.71, height * 0.27, 235 * s

    def ring(a0, a1):
        for k, tone in ((2.0, 205), (1.8, 130), (1.62, 235)):
            pts = place([(math.cos(math.radians(a)) * r * k, math.sin(math.radians(a)) * r * k * 0.2)
                         for a in range(a0, a1 + 1, 2)], px, py, 1, -16)
            d.line(pts, fill=tone, width=max(2, round(20 * s)), joint="curve")

    ring(180, 360)
    for k in range(70):
        q = k / 70
        disc(d, px - r * 0.38 * q, py - r * 0.28 * q, r * (1 - q), fill=int(48 + 200 * q ** 0.75))
    ring(0, 180)
    disc(d, width * 0.40, height * 0.13, 34 * s, fill=240)

    ground = height * 0.90

    def tower(x, wide, tall, kind, tone, glow, lit):
        """One building. Kinds: slab, taper, dome, spire, disc."""
        x0, x1, top = x - wide / 2, x + wide / 2, ground - tall
        side = min(255, tone + 28)
        if kind == "taper":
            d.polygon([(x0, ground), (x - wide * 0.24, top), (x + wide * 0.24, top), (x1, ground)], fill=tone)
            d.polygon([(x0, ground), (x - wide * 0.24, top), (x - wide * 0.12, top), (x - wide * 0.25, ground)], fill=side)
            d.line((x, top, x, top - tall * 0.16), fill=tone, width=max(2, round(7 * s)))
        elif kind == "spire":
            d.polygon([(x0, ground), (x0 + wide * 0.18, top + tall * 0.3), (x, top), (x1 - wide * 0.18, top + tall * 0.3), (x1, ground)], fill=tone)
            d.polygon([(x0, ground), (x0 + wide * 0.18, top + tall * 0.3), (x, top), (x - wide * 0.14, ground)], fill=side)
        else:
            d.rectangle((x0, top, x1, ground), fill=tone)
            d.rectangle((x0, top, x0 + wide * 0.2, ground), fill=side)
            if kind == "dome":
                d.pieslice((x0, top - wide / 2, x1, top + wide / 2), 180, 360, fill=tone)
                d.line((x, top - wide / 2, x, top - wide * 0.9), fill=tone, width=max(2, round(6 * s)))
            elif kind == "disc":
                d.ellipse((x - wide * 1.05, top - wide * 0.24, x + wide * 1.05, top + wide * 0.24), fill=tone)
                d.pieslice((x - wide * 0.5, top - wide * 0.55, x + wide * 0.5, top + wide * 0.3), 180, 360, fill=side)
                for k in range(-4, 5):
                    disc(d, x + k * wide * 0.21, top, 5 * s, fill=glow)
        if not lit:
            return
        step = 21 * s
        inset = 0.30 if kind in ("taper", "spire") else 0.12
        y = top + tall * (0.36 if kind in ("taper", "spire") else 0.07) + wide * (0.2 if kind == "disc" else 0)
        while y < ground - 12 * s:
            q = x0 + wide * inset
            while q < x1 - wide * inset - 6 * s:
                if rng.random() < lit:
                    d.rectangle((q, y, q + 8 * s, y + 10 * s), fill=glow)
                q += step
            y += step * 1.25

    kinds = ("slab", "taper", "dome", "spire", "disc", "slab")
    for layer, (tone, count, low, high, wide, lit) in enumerate((
            (150, 26, 180, 470, 85, 0), (100, 17, 260, 690, 115, 0.25), (48, 11, 230, 620, 165, 0.5))):
        for k in range(count):
            x = (k + 0.5 + rng.uniform(-0.3, 0.3)) * width / count
            # Taller toward the left of center, to leave the planet in view
            crowd = math.exp(-((x / width - 0.34) / 0.26) ** 2)
            tall = (low + (high - low) * (0.25 * rng.random() + 0.75 * crowd)) * s
            tower(x, wide * rng.uniform(0.75, 1.2) * s, tall, kinds[(k * 5 + layer) % 6], tone, 245, lit)
        haze = Image.new("L", (1, height))
        haze.putdata([int(max(0, min(105, (y - height * 0.45) / (height * 0.45) * 105))) if layer < 2 else 0 for y in range(height)])
        image.paste(205, (0, 0), haze.resize((width, height)))
        d = ImageDraw.Draw(image)

    # A raised rail line with a train, and flying traffic
    rail = height * 0.80
    d.rectangle((0, rail, width, rail + 15 * s), fill=16)
    for k in range(9):
        x = (k + 0.4) * width / 9
        d.polygon([(x - 26 * s, rail + 14 * s), (x + 26 * s, rail + 14 * s), (x + 11 * s, height), (x - 11 * s, height)], fill=16)
    tx = width * 0.46
    d.polygon([(tx - 430 * s, rail - 2), (tx - 430 * s, rail - 62 * s), (tx + 330 * s, rail - 62 * s), (tx + 420 * s, rail - 26 * s), (tx + 430 * s, rail - 2)], fill=232)
    d.polygon([(tx + 318 * s, rail - 54 * s), (tx + 392 * s, rail - 28 * s), (tx + 318 * s, rail - 28 * s)], fill=20)
    for k in range(13):
        d.rectangle((tx + (-412 + k * 55) * s, rail - 50 * s, tx + (-374 + k * 55) * s, rail - 28 * s), fill=20)
    for x, y, size, flip in ((0.10, 0.27, 0.8, False), (0.17, 0.33, 0.55, False), (0.56, 0.52, 0.9, True), (0.88, 0.56, 1.25, True), (0.80, 0.50, 0.6, True)):
        x, y, z = x * width, y * height, size * s
        d.polygon(place([(-70, 6), (-46, -12), (-6, -30), (28, -28), (76, 2), (60, 14), (-60, 16)], x, y, z, flip=flip), fill=22)
        d.polygon(place([(2, -24), (26, -22), (50, -4), (4, -4)], x, y, z, flip=flip), fill=240)
        d.polygon(place([(-70, 0), (-170, 5), (-70, 10)], x, y, z, flip=flip), fill=250)
    # Street level
    d.rectangle((0, height * 0.965, width, height), fill=10)
    yield image, 1000
