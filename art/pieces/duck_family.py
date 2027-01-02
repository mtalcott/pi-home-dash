"""A duck and her ducklings paddle across a pond. White on black."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen
from art.draw import canvas, disc, stars

TITLE = "Duck family"
STILL = 6
FRAMES = 48


def duck(p, body, wing, beak, flap=0.0, baby=False):
    """Faces right, floating with the waterline at y = 0."""
    if baby:
        p.shape(body, ("oval", 0, -22, 66, 44), ("poly", [(-50, -34), (-88, -62), (-40, -56)]), ("oval", 46, -88, 40, 38))
        p.shape(beak, ("limb", [(84, -86), (102, -82)], 10, 6))
        p.spot(0, ("oval", 56, -96, 7, 8))
        p.shape(wing, ("oval", -10, -28 - 4 * flap, 32, 19, -10 - 14 * flap))
        return
    p.shape(body, ("oval", 0, -40, 150, 76), ("poly", [(-120, -70), (-196, -128), (-90, -104)]), ("limb", [(98, -70), (120, -130), (122, -178)], 44, 38), ("oval", 128, -196, 56, 50))
    p.shape(beak, ("limb", [(180, -192), (222, -182)], 17, 10))
    p.line([(176, -186), (222, -180)], 3, 0)
    p.spot(0, ("oval", 144, -208, 9, 11))
    p.spot(255, ("oval", 147, -212, 3, 3))
    p.shape(wing, ("oval", -26, -58, 86, 42, -10), ("poly", [(-90, -66), (-132, -78), (-84, -34)]))
    for x in (-60, -28, 4):
        p.line([(x, -54), (x + 14, -38), (x + 34, -44)], 3.5, 0)


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(14)
    bank = height * 0.42
    base, d = canvas(width, height)
    stars(d, width, bank, 110, rng, s)
    disc(d, width * 0.84, height * 0.15, 104 * s, fill=255)
    for x, r in ((0.10, 330), (0.34, 260), (0.62, 300), (0.92, 280)):  # bushes on the far bank
        for k in range(5):
            a = math.pi * (1 + (k + 0.5) / 5)
            disc(d, x * width + r * 0.75 * math.cos(a) * s, bank + r * 0.42 * math.sin(a) * s, r * 0.30 * s, fill=0, outline=255, width=round(5 * s))
        d.ellipse((x * width - r * 0.85 * s, bank - r * 0.42 * s, x * width + r * 0.85 * s, bank + r * 0.3 * s), fill=0)
    d.rectangle((0, bank, width, height), fill=0)
    d.line((0, bank, width, bank), fill=255, width=round(7 * s))
    waves = [(rng.uniform(0, 1), rng.uniform(bank + 40 * s, height), rng.uniform(40, 120)) for _ in range(46)]

    reeds = []
    for x in (0.03, 0.055, 0.085, 0.115, 0.93, 0.955, 0.98):
        reeds.append((x * width, rng.uniform(430, 680) * s, rng.uniform(-40, 40) * s))

    for f in range(FRAMES):
        t = f / FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        for n, (x, y, half) in enumerate(waves):  # the water slides back as they swim
            depth = (y - bank) / (height - bank)
            speed = 1 if depth < 0.6 else 2
            px = ((x - t * speed) % 1) * (width + 300 * s) - 150 * s
            half *= (0.5 + depth) * s
            d.arc((px - half, y - 12 * s, px + half, y + 12 * s), 20, 160, fill=255, width=max(2, round(5 * s)))

        def float_on(x, y, k, draw, phase, wide):
            bob = 9 * math.sin((t * 3 + phase) * math.tau) * s
            tilt = 2.5 * math.sin((t * 3 + phase + 0.2) * math.tau)
            draw(Pen(d, x, y + bob, k * s, tilt, edge=0, width=6 / k))
            d.rectangle((x - wide * 1.25 * s, y + 6 * s, x + wide * 1.25 * s, y + 90 * k * s), fill=0)
            for m in range(3):  # ripples
                half = wide * (1.05 + 0.16 * m - 0.12 * m * m) * s
                yy = y + (8 + 24 * m) * s
                d.line((x - half, yy, x + half, yy), fill=255, width=max(2, round((8 - 2 * m) * s)))

        float_on(width * 0.71, height * 0.74, 1.65, lambda p: duck(p, 255, 215, 150), 0, 250)
        for n in range(4):
            x, y = width * (0.475 - 0.115 * n), height * (0.755 + 0.035 * (n % 2))
            dive = max(0.0, math.sin((t - 0.30) / 0.40 * math.pi)) if n == 2 and 0.30 < t < 0.70 else 0
            if dive > 0.25:  # tail up, looking for lunch
                kick = 8 * math.sin(t * math.tau * 12)
                tail = Pen(d, x, y + 6 * s, 1.35 * s, edge=0, width=5)
                for side in (-1, 1):
                    tail.shape(150, ("limb", [(side * 18, -40), (side * 34 + kick * side, -84)], 7, 12))
                tail.shape(255, ("oval", 0, -16, 42, 58), ("poly", [(-20, -62), (0, -102), (20, -62)]))
                d.rectangle((x - 90 * s, y + 6 * s, x + 90 * s, y + 80 * s), fill=0)
                for m in range(3):
                    half = (84 + 30 * m) * s
                    d.arc((x - half, y - (2 + 7 * m) * s, x + half, y + (20 + 12 * m) * s), 10, 170, fill=255, width=max(2, round(6 * s)))
            else:
                float_on(x, y, 1.35, lambda p: duck(p, 255, 200, 150, math.sin((t * 6 + n / 4) * math.tau), True), 0.2 * n + 0.3, 92)
        for x, tall, lean in reeds:
            d.line((x, height, x + lean * 0.4, height - tall * 0.6, x + lean, height - tall), fill=255, width=round(8 * s))
            d.rounded_rectangle((x + lean - 17 * s, height - tall - 50 * s, x + lean + 17 * s, height - tall + 70 * s), 17 * s, fill=255)
        yield image, 120
