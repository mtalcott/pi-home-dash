"""A puppy watches a bouncing ball and wags its tail. Black on white."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen, dog
from art.draw import canvas, disc

TITLE = "Puppy and ball"
STILL = 8
FRAMES = 32


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(3)
    ground = height * 0.86
    base, d = canvas(width, height, 255)
    disc(d, width * 0.90, height * 0.14, 90 * s, fill=0)
    for a in range(12):
        r = math.radians(a * 30)
        x, y = width * 0.90, height * 0.14
        d.line((x + 116 * s * math.cos(r), y + 116 * s * math.sin(r), x + 158 * s * math.cos(r), y + 158 * s * math.sin(r)), fill=0, width=round(9 * s))
    d.line((0, ground, width, ground), fill=0, width=round(8 * s))
    x, k = width * 0.17, s  # doghouse
    d.rectangle((x - 190 * k, ground - 330 * k, x + 190 * k, ground), fill=255, outline=0, width=round(9 * k))
    for n in range(1, 6):
        d.line((x - 190 * k, ground - n * 55 * k, x + 190 * k, ground - n * 55 * k), fill=0, width=round(4 * k))
    d.pieslice((x - 100 * k, ground - 260 * k, x + 100 * k, ground - 60 * k), 180, 360, fill=0)
    d.rectangle((x - 100 * k, ground - 161 * k, x + 100 * k, ground), fill=0)
    d.polygon([(x - 250 * k, ground - 312 * k), (x, ground - 530 * k), (x + 250 * k, ground - 312 * k)], fill=0)
    bone = Pen(d, x, ground - 385 * k, k * 0.9)
    bone.spot(255, ("limb", [(-52, 0), (52, 0)], 12), *[("oval", a * 58, b * 13, 17, 17) for a in (-1, 1) for b in (-1, 1)])
    for _ in range(26):
        gx, gy = rng.uniform(0, width), rng.uniform(ground + 30 * s, height - 10 * s)
        for lean in (-14, 0, 14):
            d.line((gx, gy, gx + lean * s, gy - 28 * s), fill=0, width=round(5 * s))

    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        t = f / FRAMES * 2 % 1  # two bounces per loop
        up = 4 * t * (1 - t)
        by = ground - (74 + 560 * up) * s
        squash = 0.90 if up < 0.12 else 1
        bx = width * 0.79
        shadow = (120 - 60 * up) * s
        d.ellipse((bx - shadow, ground + 12 * s, bx + shadow, ground + 26 * s), fill=0)
        ball = Pen(d, bx, by + 74 * (1 - squash) * s, s)
        ball.shape(255, ("oval", 0, 0, 74 / squash, 74 * squash))
        spin = f / FRAMES * 360
        ball.joint(0, 0, spin).spot(0, ("oval", -34, 0, 22, 56 * squash), ("oval", 34, 0, 22, 56 * squash))

        p = Pen(d, width * 0.50, ground - 6 * s, 1.55 * s, width=6)
        wag = 26 * math.sin(f / FRAMES * math.tau * 4)
        p.shape(255, ("limb", [(-60, -46), (-130, -70), (-172 + wag * 0.3, -130 + wag * 0.5), (-176 + wag, -180)], 17, 9))
        p.shape(255, ("oval", 0, -112, 88, 116), ("oval", -72, -48, 52, 50), ("oval", 72, -48, 52, 50))
        p.spot(70, ("oval", -48, -150, 30, 40, 20))
        p.shape(255, ("limb", [(-32, -130), (-34, -20)], 24, 22), ("oval", -38, -14, 32, 17))
        p.shape(255, ("limb", [(32, -130), (34, -20)], 24, 22), ("oval", 38, -14, 32, 17))
        p.spot(255, ("oval", 0, -150, 52, 50))
        p.shape(0, ("limb", [(-54, -206), (0, -188), (54, -206)], 9))
        p.shape(255, ("oval", 0, -176, 15, 15))
        dog(p.joint(4, -290, 9 - 20 * up, 1.0), shut=f in (13, 14))
        yield image, 110
