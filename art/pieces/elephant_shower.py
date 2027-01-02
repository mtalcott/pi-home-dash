"""An elephant gives its baby a shower. Black on white."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen
from art.draw import canvas, disc

TITLE = "Elephant shower"
STILL = 13
FRAMES = 40


def elephant(p, skin, trunk, ear, tail, shut=False, tusks=True):
    """Faces right with its feet at y = 0."""
    p.line([(-196, -250), (-232, -190), (-236 + tail, -140)], 8, 0)
    p.spot(0, ("oval", -236 + tail, -126, 13, 24))
    for x in (-86, 142):  # the legs on the far side
        p.shape(skin - 60, ("limb", [(x, -150), (x, -34)], 42, 40))
    p.shape(skin, ("oval", 0, -248, 206, 146), ("limb", [(-134, -170), (-138, -40)], 52, 46), ("limb", [(86, -170), (88, -40)], 52, 46), ("oval", 206, -330, 116, 112), ("limb", trunk, 48, 21))
    p.spot(255, *[("oval", x + dx, -14, 11, 13) for x in (-138, 88) for dx in (-26, 0, 26)])
    if tusks:
        p.shape(255, ("limb", [(256, -262), (306, -240), (338, -258)], 14, 7))
    side = p.joint(140, -350, ear)
    side.shape(skin, ("oval", -20, 24, 92, 122, 8))
    side.spot(min(255, skin + 40), ("oval", -20, 28, 62, 88, 8))
    if shut:
        p.line([(226, -356), (240, -346), (254, -356)], 5, 0)
    else:
        p.spot(0, ("oval", 240, -360, 12, 14))
        p.spot(255, ("oval", 244, -365, 4, 4))


def render(width, height):
    s = min(width / 1872, height / 1404)
    ground = height * 0.84
    base, d = canvas(width, height, 255)
    disc(d, width * 0.09, height * 0.13, 84 * s, fill=0)
    d.line((0, ground, width, ground), fill=0, width=round(8 * s))
    for x, y, r in ((0.80, 0.925, 330), (0.80, 0.925, 270)):  # puddle
        d.ellipse((x * width - r * s, y * height - r * 0.15 * s, x * width + r * s, y * height + r * 0.15 * s), outline=0, width=round(6 * s))
    rng = random.Random(6)
    for _ in range(18):
        gx, gy = rng.uniform(0, 0.58) * width, rng.uniform(ground + 40 * s, height - 14 * s)
        for lean in (-14, 0, 14):
            d.line((gx, gy, gx + lean * s, gy - 30 * s), fill=0, width=round(5 * s))

    big = 1.52
    x, foot = width * 0.27, ground + 24 * s
    trunk = [(286, -330), (372, -300), (424, -370), (430, -450), (478, -492)]
    drops = [(rng.random(), rng.uniform(0.75, 1.15), rng.uniform(-1, 1), rng.uniform(7, 16)) for _ in range(90)]
    for f in range(FRAMES):
        t = f / FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        sway = 5 * math.sin(t * math.tau * 2)
        points = [(a + sway * k * 0.35, b - sway * k * 0.25) for k, (a, b) in enumerate(trunk)]
        elephant(Pen(d, x, foot, big * s, width=6), 190, points, 5 * math.sin(t * math.tau * 2), 26 * math.sin(t * math.tau * 2), f in (30, 31))
        bx, bfoot = width * 0.785, ground + 70 * s
        hop = abs(math.sin(t * math.tau * 2)) * 16 * s
        curl = [(286, -330), (350, -290), (372, -210), (420 + sway, -190), (440 + sway, -232)]
        elephant(Pen(d, bx, bfoot - hop, 0.66 * s, width=9, flip=True), 215, curl, 12 * math.sin(t * math.tau * 4), 40 * math.sin(t * math.tau * 4), True, False)
        # The water flies in an arc from the trunk and lands on the baby
        tip = (x + (points[-1][0] + 14) * big * s, foot + (points[-1][1] - 10) * big * s)
        for start, push, spread, r in drops:
            go = (start + t * 2) % 1
            px = tip[0] + go * push * 290 * s + spread * go * 46 * s
            py = tip[1] - 330 * s * go * push + 1010 * s * go * go
            if py < bfoot - 235 * s or abs(px - bx) > 150 * s:
                if py < ground + 70 * s:
                    r *= s
                    d.ellipse((px - r, py - r * 1.25, px + r, py + r * 1.25), fill=255, outline=0, width=max(2, round(5 * s)))
        for k in range(7):  # splashes off its back
            a = math.pi * (1.30 + 0.60 * k / 6)
            reach = 175 + 60 * ((t * 4 + k * 0.37) % 1)
            px, py = bx + reach * math.cos(a) * s, bfoot - 190 * s + reach * 0.75 * math.sin(a) * s
            disc(d, px, py, 8 * s, fill=0)
        yield image, 110
