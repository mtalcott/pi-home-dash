"""A screensaver of six kinds of odd little spaceships crossing the stars.

Each frame takes the panel about half a second, so there are few frames with big
steps, and the ships share one band across the middle to keep the changed area small.
"""

import math
import random

from PIL import Image, ImageDraw, ImageOps

TITLE = "Star fleet"
STILL = 40
FRAMES = 42
FRAME_MS = 500
PACE = 5  # how far flapping, turning, and flames move on in one frame


class Pen:
    """Draws in ship units: the nose points to +x, and the ship is about 200 long."""

    def __init__(self, draw, x, y, scale, facing, tilt=0.0):
        self.draw, self.x, self.y = draw, x, y
        self.scale, self.facing = scale, facing
        self.cos, self.sin = math.cos(tilt), math.sin(tilt)

    def at(self, x, y):
        rx, ry = x * self.cos - y * self.sin, x * self.sin + y * self.cos
        return self.x + rx * self.scale * self.facing, self.y + ry * self.scale

    def width(self, w):
        return max(2, round(w * self.scale))

    def shape(self, points, fill=0, line=255, width=3):
        points = [self.at(*p) for p in points]
        self.draw.polygon(points, fill=fill)
        if width:
            self.draw.line(points + points[:2], fill=line, width=self.width(width), joint="curve")

    def line(self, points, fill=255, width=3):
        self.draw.line([self.at(*p) for p in points], fill=fill, width=self.width(width), joint="curve")

    def oval(self, x, y, rx, ry=None, fill=0, line=255, width=3):
        ry = rx if ry is None else ry
        ring = [(x + rx * math.cos(a * math.pi / 20), y + ry * math.sin(a * math.pi / 20)) for a in range(40)]
        self.shape(ring, fill, line, width)


def flame(pen, x, y, length, size, frame):
    length *= (0.7, 1.0, 0.8, 1.15)[frame % 4]
    pen.shape([(x, y - size), (x - length, y), (x, y + size)], fill=255, width=0)


def lantern_whale(pen, f):
    """A slow liner shaped like a whale, with a lamp on a stalk."""
    wag = 14 * math.sin(f * math.tau / 20)
    pen.shape([(-95, 0), (-150, -34 + wag), (-136, wag / 2), (-150, 30 + wag)], fill=255)
    pen.shape([(-105, 0), (-60, -34), (10, -50), (75, -42), (108, -12), (104, 16), (60, 36), (-20, 34), (-70, 18)])
    pen.line([(104, 14), (60, 10), (10, 18), (-40, 14)], width=2)
    for i in range(7):
        pen.oval(-52 + i * 18, -14 - 5 * math.sin(i / 2), 5, fill=255 if (i + f // 3) % 7 else 0, width=2)
    pen.oval(84, -16, 8, fill=255)
    pen.line([(60, -45), (90, -82), (122, -72)])
    pen.oval(126, -64, 11 if f % 8 < 4 else 8, fill=255)
    pen.shape([(0, 34), (-24, 66), (-34, 32)], fill=255)


def sail_courier(pen, f):
    """A tiny hull towed by a big ribbed solar sail."""
    puff = 6 * math.sin(f * math.tau / 16)
    edge = [(30, -90), (72 + puff, -52), (88 + puff, 0), (72 + puff, 52), (30, 90)]
    pen.shape(edge + [(48 + puff, 0)], fill=255)
    for y in (-52, 0, 52):
        pen.line([(48 + puff - abs(y) / 5, y * 0.8), (72 + puff + (16 if y == 0 else 0), y)], fill=0, width=3)
    for y in (-90, 0, 90):
        pen.line([(-60, 0), (30 if y else 48 + puff, y)], width=2)
    pen.shape([(-105, -8), (-80, -17), (-52, -8), (-46, 0), (-52, 8), (-80, 17), (-105, 8)])
    pen.oval(-72, 0, 6, fill=255)


def carousel(pen, f):
    """A cargo ship with pods riding around a turning wheel."""
    pen.line([(-95, 0), (95, 0)], width=9)
    pen.oval(0, 0, 66, width=5)
    for i in range(6):
        a = i * math.tau / 6 + f * math.tau / 60
        x, y = 66 * math.cos(a), 66 * math.sin(a)
        pen.line([(0, 0), (x, y)], width=2)
        pen.oval(x, y, 17, fill=255 if i % 2 else 0)
    pen.oval(0, 0, 20, fill=255)
    pen.shape([(84, -20), (112, -12), (124, 0), (112, 12), (84, 20)], fill=255)
    pen.shape([(-84, -24), (-108, -30), (-108, 30), (-84, 24)])
    flame(pen, -110, 0, 46, 18, f)


def ray_glider(pen, f):
    """A stingray scout that flaps."""
    flap = 34 * math.sin(f * math.tau / 12)
    pen.shape([(70, 0), (20, -14), (-26, -52 - flap), (-34, -10), (-58, 0), (-34, 10), (-26, 52 + flap), (20, 14)], fill=255)
    pen.oval(34, 0, 9, 5, fill=0, width=0)
    pen.line([(-58, 0), (-90, 8 * math.sin(f / 2)), (-125, -8 * math.sin(f / 2))], width=3)


def beetle_tug(pen, f):
    """A round tug hauling a tumbling rock on a cable."""
    turn = f * math.tau / 80
    rock = [38, 47, 35, 44, 50, 36, 45, 40, 48]
    pen.line([(-30, 0), (-130, 0)], width=2)
    pen.shape([(-165 + r * math.cos(turn + i * math.tau / 9), r * math.sin(turn + i * math.tau / 9))
               for i, r in enumerate(rock)])
    pen.oval(-165 + 18 * math.cos(turn), 18 * math.sin(turn), 9, width=2)
    pen.oval(-165 + 20 * math.cos(turn + 2.4), 20 * math.sin(turn + 2.4), 6, width=2)
    flame(pen, -34, -30, 34, 9, f)
    flame(pen, -34, 30, 34, 9, f + 2)
    pen.oval(0, 0, 46, 38, fill=255)
    pen.line([(-44, 0), (22, 0)], fill=0)
    pen.oval(-14, -17, 7, fill=0, width=0)
    pen.oval(-14, 17, 7, fill=0, width=0)
    pen.oval(36, 0, 17, 22)
    pen.line([(48, -12), (70, -30), (80, -24)])
    pen.line([(48, 12), (70, 30), (80, 24)])


def pipe_organ(pen, f):
    """A stately barge that carries a row of organ pipes."""
    pen.shape([(-120, 10), (120, 10), (92, 44), (-96, 44)], fill=255)
    for i in range(9):
        tall = 34 + 62 * math.sin((i + 1) * math.pi / 10)
        x = -92 + i * 21
        pen.shape([(x, 8), (x, -tall), (x + 14, -tall - 9), (x + 14, 8)])
        if (f // 4 + i * 2) % 9 < 2:
            pen.oval(x + 7, -tall - 26 - 3 * (f % 4), 6, fill=255, width=0)
    for i in range(8):
        pen.oval(-76 + i * 22, 26, 5, fill=0, width=0)
    flame(pen, -112, 27, 40, 12, f)


# (ship, start, time to cross, height on screen, scale, facing, bob), with times as parts of the loop.
# Back to front, so big ships pass over small ones.
TRAFFIC = [
    (sail_courier, 0.72, 0.70, 0.33, 0.60, 1, 4),
    (ray_glider, 0.40, 0.50, 0.38, 0.55, -1, 6),
    (ray_glider, 0.43, 0.50, 0.44, 0.70, -1, 6),
    (ray_glider, 0.46, 0.50, 0.36, 0.75, -1, 6),
    (beetle_tug, 0.10, 0.75, 0.62, 0.85, 1, 4),
    (carousel, 0.33, 0.80, 0.60, 0.95, -1, 4),
    (pipe_organ, 0.95, 0.80, 0.42, 1.10, 1, 4),
    (sail_courier, 0.22, 0.60, 0.44, 0.95, 1, 6),
    (lantern_whale, 0.56, 0.80, 0.52, 1.70, 1, 8),
]


def render(width, height):
    """Drawn white on black, then reversed: black on white shows the panel's stripes less."""
    unit = min(width / 1872, height / 1404) * 1.5
    rng = random.Random(7)
    sky = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(sky)
    for _ in range(150):
        x, y, r = rng.randrange(width), rng.randrange(height), rng.choice((1, 2, 2, 3, 4))
        draw.ellipse((x - r, y - r, x + r, y + r), fill=255)
    for _ in range(14):
        x, y, r = rng.randrange(width), rng.randrange(height), rng.choice((12, 16, 24))
        draw.polygon([(x + d * math.cos(a * math.pi / 4), y + d * math.sin(a * math.pi / 4))
                      for a in range(8) for d in [r / 5 if a % 2 else r]], fill=255)

    for i in range(FRAMES):
        image = sky.copy()
        draw = ImageDraw.Draw(image)
        for ship, start, crossing, lane, scale, facing, bob in TRAFFIC:
            t = ((i / FRAMES - start) % 1) / crossing
            if t >= 1:
                continue
            size = scale * unit
            margin = 230 * size
            x = -margin + t * (width + 2 * margin)
            if facing < 0:
                x = width - x
            wave = math.sin(t * math.tau * 2)
            y = lane * height + bob * unit * wave
            ship(Pen(draw, x, y, size, facing, 0.04 * wave), i * PACE)
        yield ImageOps.invert(image).convert("1", dither=Image.Dither.NONE), FRAME_MS
