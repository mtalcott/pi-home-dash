"""Penguins waddle on the ice while one slides by on its belly. White on black."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen
from art.draw import canvas, disc, stars

TITLE = "Penguin slide"
STILL = 22
FRAMES = 48


def penguin(p, rock, wave=0.0, baby=False, look=0):
    """Stands on y = 0. rock is how far it leans, from -1 to 1."""
    for side in (-1, 1):
        lift = max(0.0, side * rock) * 16
        p.shape(190, ("oval", side * 38, -10 - lift, 34, 14))
    p = p.joint(0, 0, 6 * rock)
    coat = 150 if baby else 0
    for side in (-1, 1):
        up = wave if side > 0 else 0
        p.shape(coat, ("limb", [(side * 78, -214), (side * (112 + 20 * up), -150 - 60 * up), (side * (112 + 36 * up), -96 - 160 * up)], 22, 11))
    p.shape(coat, ("oval", 0, -140, 94, 134), ("oval", 0, -274, 74, 70))
    p.spot(255, ("oval", 0, -116, 68, 104), ("oval", -26 + look, -276, 32, 38), ("oval", 26 + look, -276, 32, 38), ("oval", look, -258, 44, 28))
    p.spot(0, ("oval", -24 + look, -284, 9, 11), ("oval", 24 + look, -284, 9, 11))
    p.shape(170, ("poly", [(-17 + look, -262), (17 + look, -262), (look * 1.3, -238)]))
    if not baby:
        p.spot(255, ("limb", [(-60, -218), (0, -200), (60, -218)], 7))


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(27)
    ice = height * 0.70
    base, d = canvas(width, height)
    stars(d, width, height * 0.55, 150, rng, s)
    disc(d, width * 0.15, height * 0.16, 100 * s, fill=255)
    for points in ([(0.48, 0.60), (0.58, 0.38), (0.63, 0.44), (0.72, 0.26), (0.80, 0.36), (0.86, 0.33), (1.0, 0.60)], [(-0.02, 0.60), (0.06, 0.45), (0.14, 0.50), (0.22, 0.41), (0.34, 0.60)]):
        line = [(x * width, y * height) for x, y in points]
        d.polygon(line, fill=0)
        d.line(line, fill=255, width=round(7 * s), joint="curve")
        for a, b in zip(line[1:-1], line[2:]):  # facets
            d.line((a[0], a[1], (a[0] + b[0]) / 2 - 30 * s, (a[1] + height * 0.60) / 2 + 20 * s), fill=255, width=round(4 * s))
    d.rectangle((0, height * 0.60, width, height), fill=0)
    d.line((0, height * 0.60, width, height * 0.60), fill=255, width=round(6 * s))
    for _ in range(26):
        x, y, half = rng.uniform(0, width), rng.uniform(height * 0.615, ice - 14 * s), rng.uniform(20, 80) * s
        d.line((x - half, y, x + half, y), fill=255, width=round(4 * s))
    d.polygon([(0, ice), (width, ice - 24 * s), (width, height), (0, height)], fill=255)
    for _ in range(34):
        x, y, half = rng.uniform(0, width), rng.uniform(ice + 40 * s, height - 10 * s), rng.uniform(20, 90) * s
        d.line((x - half, y, x + half, y + 8 * s), fill=0, width=round(4 * s))

    crowd = ((0.20, 0.80, 1.28, 0.0, False), (0.41, 0.77, 1.12, 0.5, False), (0.545, 0.80, 0.66, 0.25, True), (0.72, 0.79, 1.34, 0.5, False), (0.885, 0.815, 0.70, 0.0, True))
    for f in range(FRAMES):
        t = f / FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        slide = -0.25 + 1.5 * t
        for n, (x, y, k, phase, baby) in enumerate(crowd):
            rock = math.sin((t * 4 + phase) * math.tau)
            wave = max(0.0, math.sin((t * 1.0) * math.tau)) * (0.8 + 0.2 * math.sin(t * math.tau * 8)) if n == 3 else 0
            p = Pen(d, x * width, y * height, k * s, edge=0, width=6 / k)
            # A white line outside the black one keeps the coat clear of the night sky
            halo = Pen(d, x * width, y * height, k * s, 6 * rock, edge=255, width=13 / k)
            halo.shape(0, ("oval", 0, -140, 94, 134), ("oval", 0, -274, 74, 70), *[("limb", [(side * 78, -214), (side * (112 + 20 * (wave if side > 0 else 0)), -150 - 60 * (wave if side > 0 else 0)), (side * (112 + 36 * (wave if side > 0 else 0)), -96 - 160 * (wave if side > 0 else 0))], 22, 11) for side in (-1, 1)])
            penguin(p, rock, wave, baby, max(-14, min(14, (slide - x) * 40)))
        # The one that slides by in front
        p = Pen(d, slide * width, height * 0.945 + 5 * math.sin(t * math.tau * 6) * s, 1.12 * s, edge=0, width=6)
        for k in range(4):
            p.line([(-190 - 40 * k, -20 - 34 * k), (-290 - 60 * k - 26 * (f % 2), -20 - 34 * k)], 4, 0)
        p.shape(190, ("oval", -152, -66, 34, 13, 20), ("oval", -150, -36, 34, 13, -8))
        p.shape(0, ("oval", 0, -68, 146, 66), ("oval", 150, -108, 64, 60))
        p.spot(255, ("oval", 10, -34, 118, 28), ("oval", 168, -102, 38, 38))
        p.shape(170, ("poly", [(206, -112), (206, -88), (240, -98)]))
        p.spot(0, ("oval", 178, -114, 9, 11))
        p.shape(0, ("limb", [(10, -96), (-50, -130), (-104, -150 + 10 * math.sin(t * math.tau * 6))], 20, 10))
        yield image, 110
