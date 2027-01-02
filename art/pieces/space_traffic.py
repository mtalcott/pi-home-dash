"""A classic screensaver: spacecraft cruise past a planet."""

import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, stars

TITLE = "Space traffic"
STILL = 50
FRAMES = 150
FRAME_MS = 150


class Hull:
    """Draws in ship units with the nose toward +x."""

    def __init__(self, d, x, y, s, flip):
        self.d, self.at = d, (x, y, s, 0, flip)
        self.s = s

    def w(self, width):
        return max(1, round(width * self.s))

    def shape(self, points, fill=0, width=3):
        points = place(points, *self.at)
        self.d.polygon(points, fill=fill)
        if width:
            self.d.line(points + points[:2], fill=255, width=self.w(width), joint="curve")

    def box(self, x0, y0, x1, y1, fill=0, width=3):
        self.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, width)

    def line(self, points, fill=255, width=3):
        self.d.line(place(points, *self.at), fill=fill, width=self.w(width))

    def dot(self, x, y, r, fill=255):
        disc(self.d, *place([(x, y)], *self.at)[0], r * self.s, fill=fill)

    def thrust(self, x, y, half, length, f):
        length *= (0.75, 1.0, 0.85, 1.1)[f % 4]
        self.shape([(x, y - half), (x - length, y), (x, y + half)], fill=255, width=0)


def explorer(h, f):
    """A long deep-space ship: crew module, turning ring, truss, tanks, engines."""
    h.thrust(-330, -22, 13, 80, f)
    h.thrust(-330, 22, 13, 80, f + 2)
    h.shape([(-280, -34), (-330, -44), (-330, -4), (-280, -12)], 255)
    h.shape([(-280, 34), (-330, 44), (-330, 4), (-280, 12)], 255)
    h.box(-282, -40, -225, 40)
    h.line([(-225, -14), (110, -14)])
    h.line([(-225, 14), (110, 14)])
    for k in range(11):
        x = -225 + k * 30
        h.line([(x, -14), (x + 30, 14)] if k % 2 else [(x, 14), (x + 30, -14)], width=2)
    for x in (-205, -120):
        h.box(x, -62, x + 72, -18, 255)
        h.box(x, 18, x + 72, 62, 255)
        h.line([(x + 36, -62), (x + 36, -18)], 0)
        h.line([(x + 36, 18), (x + 36, 62)], 0)
    h.box(12, -112, 46, 112)
    for k in range(6):  # windows slide along the ring as it turns
        y = -108 + (k * 36 + f * 4) % 216
        h.box(20, y - 6, 38, y + 6, 255, 0)
    h.box(110, -32, 200, 32)
    h.shape([(200, -32), (250, -18), (272, 0), (250, 18), (200, 32)], 255)
    h.shape([(222, -17), (246, -10), (246, 0), (222, 0)], 0, 0)
    for x in (124, 146, 168):
        h.box(x, -10, x + 12, 4, 255, 0)
    h.line([(150, -32), (150, -66)])
    h.shape([(130, -84), (170, -84), (160, -66), (140, -66)], 255)


def fighter(h, f):
    """A slim patrol craft with swept wings."""
    h.thrust(-92, 0, 11, 62, f)
    h.shape([(-30, -10), (-104, -62), (-122, -62), (-86, -8)], 255)
    h.shape([(110, 2), (30, -14), (-80, -16), (-92, 0), (-80, 14), (20, 14)], 255)
    h.shape([(48, -12), (22, -27), (-14, -26), (-28, -15)])
    h.shape([(10, 8), (-70, 38), (-102, 38), (-62, 8)])
    h.line([(-80, 0), (30, 0)], 0, 2)


def freighter(h, f):
    """A blunt cargo hauler stacked with containers."""
    h.thrust(-262, 8, 24, 74, f)
    h.shape([(-200, -52), (-262, -40), (-262, 52), (-200, 58)], 255)
    h.box(-200, 34, 170, 58)
    for k in range(5):
        x = -192 + k * 70
        h.box(x, -46, x + 62, 30, 255 if k % 2 else 0)
        for j in range(1, 4):
            h.line([(x + j * 15.5, -38), (x + j * 15.5, 22)], 0 if k % 2 else 255, 2)
    h.shape([(168, 58), (168, -62), (214, -62), (250, -22), (262, 22), (240, 58)])
    h.shape([(212, -50), (238, -20), (206, -20), (206, -50)], 255, 0)
    h.line([(182, -62), (182, -92)], width=2)
    if f % 10 < 5:
        h.dot(182, -96, 6)


def rocket(h, f):
    """A 1950s style silver rocket."""
    h.thrust(-148, 0, 20, 120, f)
    h.shape([(-70, -28), (-150, -80), (-176, -78), (-128, -20)], 255)
    h.shape([(-70, 28), (-150, 80), (-176, 78), (-128, 20)], 255)
    h.shape([(180, 0), (120, -24), (40, -39), (-60, -37), (-140, -20), (-140, 20), (-60, 37), (40, 39), (120, 24)])
    h.shape([(180, 0), (120, -24), (104, -28), (104, 28), (120, 24)], 255)
    h.shape([(-60, 0), (-150, -7), (-184, 0), (-150, 7)], 255)
    for x in (62, 20, -22):
        h.dot(x, -4, 12)


def shuttle(h, f):
    """A winged orbiter coming home."""
    h.shape([(-96, -24), (-130, -84), (-152, -84), (-140, -22)], 255)
    h.shape([(140, 10), (112, -14), (72, -28), (-140, -28), (-146, 20), (110, 24)])
    h.shape([(40, 24), (-60, 12), (-146, 12), (-150, 28)], 255)
    h.shape([(108, -14), (76, -26), (70, -14)], 255, 0)
    h.line([(-120, -10), (50, -10)], width=2)
    h.thrust(-148, -14, 7, 26, f)
    h.thrust(-148, 4, 7, 26, f + 1)


# (ship, start frame, frames to cross, height on screen, scale, heads left)
TRAFFIC = [
    (shuttle, 98, 105, 0.12, 0.75, False),
    (rocket, 30, 80, 0.33, 0.85, True),
    (freighter, 72, 135, 0.20, 1.15, True),
    (explorer, 0, 140, 0.47, 1.75, False),
    (fighter, 88, 58, 0.62, 0.85, False),
    (fighter, 82, 58, 0.70, 1.10, False),
    (fighter, 88, 58, 0.79, 1.35, False),
]


def render(width, height):
    s = min(width / 1872, height / 1404)
    base, d = canvas(width, height)
    stars(d, width, height, 220, random.Random(12), s)
    # The planet's lit edge, shaded with thinning curves
    px, py, r = width * 0.5, height * 2.02, height * 1.18
    disc(d, px, py, r, fill=0, outline=255, width=max(2, round(9 * s)))
    for k in range(1, 13):
        gap = (14 + k * 9) * k * 0.5 * s
        disc(d, px, py + gap * 0.25, r - gap, outline=255, width=max(1, round((7 - k * 0.45) * s)))

    for i in range(FRAMES):
        f = (i + 70) % FRAMES  # the long ship is mid-screen in the resting picture
        image = base.copy()
        d = ImageDraw.Draw(image)
        for ship, start, crossing, lane, scale, left in TRAFFIC:
            t = ((f - start) % FRAMES) / crossing
            if t >= 1:
                continue
            size = scale * s
            reach = 420 * size
            x = -reach + t * (width + 2 * reach)
            ship(Hull(d, width - x if left else x, height * lane, size, left), f)
        yield image.point(lambda v: 255 if v > 127 else 0).convert("1"), FRAME_MS
