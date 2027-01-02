"""Three rabbits hop past a carrot patch. Black on white."""
import math
import random

from PIL import ImageDraw

from art.critters import Pen
from art.draw import canvas, disc

TITLE = "Bunny hop"
STILL = 70
FRAMES = 72
HOPS = 9


def bunny(p, air, fur, shut):
    """Faces right. air is 0 on the ground and 1 at the top of a hop."""
    lean = -8 * air
    p = p.joint(0, 0, lean)
    line = 0
    p.shape(255, ("oval", -122, -72, 27, 27))
    p.shape(fur, ("limb", [(-58, -34), (-84 - 40 * air, -14 + 10 * air), (-30 - 90 * air, -8 + 26 * air)], 20, 13))  # back foot
    p.shape(fur, ("limb", [(58, -50), (74 + 34 * air, -10 + 6 * air)], 15, 12))
    p.shape(fur, ("oval", 0, -72, 104, 66, -8), ("oval", -48, -66, 64, 62))
    head = p.joint(108, -138, -4 * air)
    for dx, extra in ((-26, 14), (0, 0)):
        tilt = -14 - 34 * air - extra
        ear = head.joint(dx - 2, -40, tilt)
        ear.shape(fur, ("oval", 0, -56, 19, 62))
        ear.spot(255 if fur < 128 else 170, ("oval", 2, -54, 8, 42))
    head.shape(fur, ("oval", 0, 0, 62, 52, 10))
    if shut:
        head.line([(14, -10), (24, -4), (34, -10)], 3.5, line)
    else:
        head.spot(255, ("oval", 24, -10, 15, 16))
        head.spot(0, ("oval", 26, -10, 10, 12))
        head.spot(255, ("oval", 29, -14, 3.5, 3.5))
    head.spot(0 if fur > 60 else 255, ("oval", 60, 4, 9, 7))
    p.line([(-20, -100), (14, -74), (-6, -34)], 3.5, line if fur > 60 else 255)


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(9)
    ground = height * 0.72
    base, d = canvas(width, height, 255)
    for x, r in ((0.14, 520), (0.50, 640), (0.88, 560)):  # hills
        d.ellipse((x * width - r * s, height * 0.47, x * width + r * s, height * 0.47 + 2 * r * s), fill=255, outline=0, width=round(6 * s))
    d.rectangle((0, height * 0.60, width, height), fill=255)
    disc(d, width * 0.80, height * 0.17, 96 * s, fill=0)
    for x, y, k in ((0.20, 0.16, 1.2), (0.52, 0.11, 0.9)):  # clouds
        Pen(d, x * width, y * height, k * s, width=6).shape(255, ("oval", -80, 10, 70, 38), ("oval", 0, -14, 80, 60), ("oval", 84, 10, 74, 40))
    for x in range(-1, 14):  # fence
        px = x * 150 * s
        d.polygon([(px, ground), (px, ground - 180 * s), (px + 32 * s, ground - 215 * s), (px + 64 * s, ground - 180 * s), (px + 64 * s, ground)], fill=255, outline=0, width=round(6 * s))
        for y in (140, 66):
            d.rectangle((px + 62 * s, ground - y * s, px + 152 * s, ground - (y - 24) * s), fill=255, outline=0, width=round(6 * s))
    d.line((0, ground, width, ground), fill=0, width=round(6 * s))
    for k in range(8):  # carrots in the ground
        p = Pen(d, (0.07 + k * 0.124) * width, height * 0.955, 1.25 * s, width=5)
        for lean in (-26, 0, 26):
            p.line([(0, -10), (lean * 0.5, -44), (lean, -74)], 6, 0)
        p.shape(190, ("oval", 0, 6, 30, 20))
        p.spot(255, ("poly", [(-60, 12), (60, 12), (60, 60), (-60, 60)]))
        p.line([(-54, 12), (54, 12)], 4, 0)
    track = width + 520 * s
    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        for n, (fur, size, start, late) in enumerate(((255, 1.5, 0.78, 0), (150, 1.25, 0.48, 0.35), (45, 1.0, 0.22, 0.7))):
            beat = (f / FRAMES * HOPS + late) % 1
            go = max(0.0, (beat - 0.25) / 0.75)  # a short rest, then a jump
            air = math.sin(go * math.pi)
            x = (start + (math.floor(f / FRAMES * HOPS + late) + go - late) / HOPS) % 1 * track - 260 * s
            foot = height * 0.87
            half = (150 - 60 * air) * size * s
            d.ellipse((x - half, foot - 4 * s, x + half, foot + 12 * s), fill=0)
            p = Pen(d, x, foot - 150 * air * size * s, size * s, width=6 / size)
            bunny(p, air, fur, beat < 0.1 and n == 0)
        yield image, 110
