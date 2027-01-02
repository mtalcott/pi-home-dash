"""A steam train crosses a stone viaduct. Black on white."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar

TITLE = "Steam train"
STILL = 80
FRAMES = 96


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(10)
    deck = height * 0.60
    w = max(2, round(7 * s))
    base, d = canvas(width, height, 255)
    # Mountains with hatching on the shaded side
    for x, tall, half in ((0.10, 330, 330), (0.86, 420, 420), (0.62, 270, 300), (0.36, 480, 470)):
        x, y, tall, half = x * width, deck + 60 * s, tall * s + 60 * s, half * s
        d.polygon([(x - half, y), (x, y - tall), (x + half, y)], fill=255)
        for k in range(1, 26):
            q = k / 26
            d.line((x + half * q, y - tall * (1 - q), x + half * q * 0.55, y - tall * (1 - q) * 0.55), fill=0, width=max(1, w // 3))
        d.line([(x - half, y), (x, y - tall), (x + half, y)], fill=0, width=w, joint="curve")
    for x, y in ((0.16, 0.12), (0.20, 0.15), (0.24, 0.11), (0.74, 0.09), (0.78, 0.12)):
        d.line([(x * width - 26 * s, y * height - 12 * s), (x * width, y * height), (x * width + 26 * s, y * height - 12 * s)], fill=0, width=w, joint="curve")
    # Viaduct: solid stone with arches cut out
    d.rectangle((0, deck, width, height), fill=0)
    arches, span = 6, width / 6
    for k in range(arches):
        x0, x1 = k * span + 34 * s, (k + 1) * span - 34 * s
        r = (x1 - x0) / 2
        top = deck + 70 * s
        d.pieslice((x0, top, x1, top + 2 * r), 180, 360, fill=255)
        d.rectangle((x0, top + r, x1, height), fill=255)
        for a in range(190, 360, 17):
            d.line((polar(x0 + r, top + r, r + 6 * s, a), polar(x0 + r, top + r, r + 34 * s, a)), fill=255, width=max(1, w // 2))
        for y in range(round(top + r), height, max(8, round(46 * s))):
            d.line((x1 + 6 * s, y, x1 + 62 * s, y), fill=255, width=max(1, w // 3))
    d.line((0, deck + 26 * s, width, deck + 26 * s), fill=255, width=w)
    river = height * 0.90
    for k in range(arches):
        x0, x1 = k * span + 36 * s, (k + 1) * span - 36 * s
        for _ in range(9):
            y = rng.uniform(river, height)
            x = rng.uniform(x0, x1 - 90 * s)
            d.line((x, y, x + rng.uniform(40, 90) * s, y), fill=0, width=max(1, w // 2))

    def wheel(d, x, y, r, turn, rod=False):
        disc(d, x, y, r, fill=255, outline=0, width=round(w * 1.4))
        for a in range(0, 180, 45):
            d.line((polar(x, y, r, a + turn), polar(x, y, r, a + turn + 180)), fill=0, width=max(1, w // 2))
        disc(d, x, y, r * 0.24, fill=0)

    length = 1500 * s
    travel = width + length + 900 * s
    # Whole turns per loop keep the wheels in step at the seam.
    for i in range(FRAMES):
        f = (i + 55) % FRAMES
        nose = -60 * s + travel * f / FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        stack = (nose - 95 * s, deck - 345 * s)
        for k in range(34, -1, -1):  # smoke, oldest puffs first
            x = stack[0] - (k * 46 + 8) * s
            y = stack[1] - (18 + 150 * (1 - math.exp(-k / 9)) + 16 * math.sin(k * 1.3 + f * 0.5)) * s
            r = (22 + 62 * (1 - math.exp(-k / 8))) * max(0.0, 1 - k / 35) ** 0.5 * s
            if r > 3:
                disc(d, x, y, r, fill=255, outline=0, width=max(1, round(w * 0.8)))
        turn = f * 45 * 3
        rail = deck

        def box(x0, y0, x1, y1, fill, r=0):
            d.rounded_rectangle((nose + x0 * s, rail + y0 * s, nose + x1 * s, rail + y1 * s), r * s, fill=fill, outline=0, width=w)

        for c in range(3):  # carriages
            x = -900 - c * 330
            box(x, -215, x + 312, -48, 0, 18)
            box(x - 6, -232, x + 318, -206, 255, 12)
            for k in range(5):
                box(x + 24 + k * 55, -180, x + 64 + k * 55, -112, 255, 6)
            d.line((nose + (x + 312) * s, rail - 62 * s, nose + (x + 332) * s, rail - 62 * s), fill=0, width=w * 2)
            for q in (60, 252):
                wheel(d, nose + (x + q) * s, rail - 34 * s, 34 * s, turn * 2)
        box(-560, -190, -415, -55, 0, 8)  # tender
        d.polygon([(nose - 550 * s, rail - 190 * s), (nose - 520 * s, rail - 222 * s), (nose - 450 * s, rail - 228 * s), (nose - 425 * s, rail - 190 * s)], fill=0)
        box(-405, -285, -270, -60, 0, 6)  # cab
        box(-425, -308, -255, -280, 0, 8)
        box(-378, -258, -300, -180, 255, 6)
        box(-275, -225, -40, -80, 0, 26)  # boiler
        for q in (-225, -165):
            d.line((nose + q * s, rail - 222 * s, nose + q * s, rail - 84 * s), fill=255, width=max(1, w // 2))
        d.pieslice((nose - 215 * s, rail - 268 * s, nose - 145 * s, rail - 190 * s), 180, 360, fill=0)
        d.polygon([(nose - 118 * s, rail - 220 * s), (nose - 130 * s, rail - 345 * s), (nose - 60 * s, rail - 345 * s), (nose - 72 * s, rail - 220 * s)], fill=0)
        d.rectangle((nose - 140 * s, rail - 350 * s, nose - 50 * s, rail - 328 * s), fill=0)
        box(-40, -190, -12, -115, 255, 6)
        d.polygon([(nose - 45 * s, rail - 72 * s), (nose + 45 * s, rail - 8 * s), (nose - 45 * s, rail - 8 * s)], fill=0)
        d.line((nose - 540 * s, rail - 58 * s, nose - 40 * s, rail - 58 * s), fill=0, width=w * 2)
        for q in (-515, -455):
            wheel(d, nose + q * s, rail - 34 * s, 34 * s, turn * 2)
        for q in (-350, -235):
            wheel(d, nose + q * s, rail - 58 * s, 58 * s, turn)
        wheel(d, nose - 105 * s, rail - 32 * s, 32 * s, turn * 2)
        px, py = polar(0, 0, 32 * s, turn)
        d.line((nose - 350 * s + px, rail - 58 * s + py, nose - 235 * s + px, rail - 58 * s + py), fill=0, width=round(w * 2.2))
        d.line((nose - 350 * s + px, rail - 58 * s + py, nose - 235 * s + px, rail - 58 * s + py), fill=255, width=max(1, w // 2))
        yield image, 150
