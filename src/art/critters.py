"""Cartoon animals built from ovals and thick curves."""

import math

from art.draw import place, smooth


class Pen:
    """Draws in an animal's own units, then moves, turns, scales, or mirrors it onto the picture."""

    def __init__(self, d, x, y, scale=1.0, turn=0.0, flip=False, edge=0, width=8):
        self.d, self.x, self.y, self.scale, self.turn, self.flip = d, x, y, scale, turn, flip
        self.edge, self.width = edge, width

    def map(self, points):
        return place(points, self.x, self.y, self.scale, self.turn, self.flip)

    def joint(self, x, y, turn=0.0, scale=1.0):
        """A pen whose center is at (x, y) on this one, for a head or an arm that turns."""
        (px, py), = self.map([(x, y)])
        return Pen(self.d, px, py, self.scale * scale, self.turn + (-turn if self.flip else turn), self.flip, self.edge, self.width / scale)

    def _part(self, part, tone, grow):
        kind = part[0]
        if kind == "oval":
            _, x, y, rx, ry, *turn = part
            ring = place([((rx + grow) * math.cos(a * math.tau / 40), (ry + grow) * math.sin(a * math.tau / 40)) for a in range(40)], x, y, 1, turn[0] if turn else 0)
            self.d.polygon(self.map(ring), fill=tone)
        elif kind == "limb":  # a thick curve; the radius may change from start to end
            _, points, start, *end = part
            end = end[0] if end else start
            line = smooth(points, 10, closed=False)
            last = None
            for k, (x, y) in enumerate(line):
                r = (start + (end - start) * k / max(1, len(line) - 1) + grow) * self.scale
                (px, py), = self.map([(x, y)])
                self.d.ellipse((px - r, py - r, px + r, py + r), fill=tone)
                if last:
                    self.d.line((*last, px, py), fill=tone, width=max(1, round(2 * r)))
                last = (px, py)
        else:  # a polygon
            points = self.map(part[1])
            self.d.polygon(points, fill=tone)
            if grow:
                self.d.line(points + points[:2], fill=tone, width=max(1, round(2 * grow * self.scale)), joint="curve")

    def shape(self, fill, *parts):
        """Join the parts into one shape with a line around the outside."""
        for part in parts:
            self._part(part, self.edge, self.width)
        for part in parts:
            self._part(part, fill, 0)

    def spot(self, fill, *parts):
        """The same without a line."""
        for part in parts:
            self._part(part, fill, 0)

    def line(self, points, radius=4, tone=None):
        self._part(("limb", points, radius), self.edge if tone is None else tone, 0)

    def eyes(self, dx, y, r=11, shut=False, dark=0, light=255):
        for side in (-1, 1):
            if shut:
                self.line([(side * dx - r, y), (side * dx, y + r * 0.6), (side * dx + r, y)], 3.5, dark)
            else:
                self.spot(dark, ("oval", side * dx, y, r, r * 1.15))
                self.spot(light, ("oval", side * dx + r * 0.3, y - r * 0.4, r * 0.34, r * 0.34))

    def smile(self, y, half=22, deep=16, dark=0):
        for side in (-1, 1):
            self.line([(0, y), (side * half * 0.5, y + deep), (side * half, y + deep * 0.3)], 3.5, dark)


# Faces are about 200 units wide, centered on the middle of the head.

def dog(p, fur=255, ear=70, shut=False, tongue=True):
    for side in (-1, 1):
        p.shape(ear, ("limb", [(side * 76, -66), (side * 112, -20), (side * 104, 46)], 26, 32))
    p.shape(fur, ("oval", 0, 0, 98, 90))
    p.spot(ear, ("oval", 40, -20, 32, 38, 12))
    if tongue:
        p.shape(150, ("limb", [(4, 58), (6, 82)], 14, 15))
    p.shape(255, ("oval", -22, 34, 32, 26), ("oval", 22, 34, 32, 26))
    p.spot(255, ("oval", 0, 34, 24, 22))
    p.spot(0, ("oval", 0, 16, 20, 14))
    p.line([(0, 22), (0, 42)], 3.5, 0)
    p.eyes(40, -20, 12, shut)


def cat(p, fur=255, stripe=90, shut=False):
    for side in (-1, 1):
        p.shape(fur, ("poly", [(side * 92, -30), (side * 88, -122), (side * 22, -78)]))
        p.spot(stripe, ("poly", [(side * 80, -52), (side * 79, -100), (side * 42, -76)]))
    p.shape(fur, ("oval", 0, 0, 102, 84))
    p.spot(stripe, *[("limb", [(x, -72), (x * 0.9, -48)], 6, 3) for x in (-24, 0, 24)],
           *[("limb", [(side * 90, y), (side * 66, y + 3)], 6, 3) for side in (-1, 1) for y in (-14, 10)])
    p.eyes(40, -8, 14, shut)
    p.spot(0, ("poly", [(-11, 18), (11, 18), (0, 30)]))
    p.smile(30, 24, 16)
    for side in (-1, 1):
        for y, tip in ((26, 14), (36, 36), (46, 58)):
            p.line([(side * 50, y), (side * 122, tip)], 2.4, 0 if p.edge == 0 else 130)


def rabbit(p, fur=255, inner=170, shut=False, tilt=0):
    for side in (-1, 1):
        p.shape(fur, ("oval", side * 36 + tilt, -138, 25, 74, side * 8))
        p.spot(inner, ("oval", side * 36 + tilt, -132, 11, 52, side * 8))
    p.shape(fur, ("oval", 0, 0, 86, 80))
    p.eyes(36, -10, 12, shut)
    p.spot(0, ("oval", 0, 14, 11, 8))
    p.shape(255, ("poly", [(-11, 36), (11, 36), (10, 56), (-10, 56)]))
    p.line([(0, 38), (0, 54)], 2, 0)
    p.smile(20, 26, 16)


def bear(p, fur=120, inner=200, shut=False):
    for side in (-1, 1):
        p.shape(fur, ("oval", side * 74, -70, 34, 34))
        p.spot(inner, ("oval", side * 74, -70, 17, 17))
    p.shape(fur, ("oval", 0, 0, 102, 92))
    p.spot(inner, ("oval", 0, 34, 46, 36))
    p.eyes(38, -16, 11, shut)
    p.spot(0, ("oval", 0, 18, 19, 13))
    p.smile(28, 22, 16)


def panda(p):
    for side in (-1, 1):
        p.shape(20, ("oval", side * 78, -70, 32, 32))
    p.shape(255, ("oval", 0, 0, 104, 90))
    for side in (-1, 1):
        p.spot(20, ("oval", side * 42, -8, 27, 34, side * 28))
        p.spot(255, ("oval", side * 38, -10, 13, 14))
        p.spot(0, ("oval", side * 37, -9, 8, 9))
    p.spot(0, ("oval", 0, 26, 16, 11))
    p.smile(34, 20, 14)


def lion(p, fur=205, mane=84):
    p.shape(mane, *[("oval", 98 * math.cos(a * math.tau / 14), 92 * math.sin(a * math.tau / 14), 34, 34) for a in range(14)], ("oval", 0, 0, 100, 96))
    for side in (-1, 1):
        p.shape(fur, ("oval", side * 62, -62, 20, 20))
    p.shape(fur, ("oval", 0, 0, 84, 80))
    p.spot(245, ("oval", -17, 34, 25, 20), ("oval", 17, 34, 25, 20))
    p.eyes(32, -14, 11)
    p.spot(0, ("poly", [(-16, 12), (16, 12), (0, 28)]))
    p.smile(28, 24, 14)


def elephant(p, skin=165, inner=205):
    for side in (-1, 1):
        p.shape(skin, ("oval", side * 104, -8, 58, 78, side * -8))
        p.spot(inner, ("oval", side * 108, -4, 36, 54, side * -8))
    p.shape(skin, ("oval", 0, -12, 78, 82))
    for side in (-1, 1):
        p.shape(255, ("limb", [(side * 40, 44), (side * 54, 78)], 10, 6))
    p.shape(skin, ("limb", [(0, 10), (0, 66), (16, 104), (44, 100)], 27, 15))
    p.spot(skin, ("oval", 0, -2, 40, 34))
    for y in (36, 54, 72):
        p.line([(-16, y), (0, y + 5), (16, y)], 2.5, 90)
    p.eyes(38, -24, 11)


def pig(p, skin=222):
    for side in (-1, 1):
        p.shape(skin, ("poly", [(side * 88, -36), (side * 92, -104), (side * 34, -80)]))
        p.spot(160, ("poly", [(side * 80, -56), (side * 80, -88), (side * 52, -76)]))
    p.shape(skin, ("oval", 0, 0, 100, 88))
    p.eyes(44, -20, 11)
    p.shape(180, ("oval", 0, 22, 38, 28))
    p.spot(40, ("oval", -13, 22, 7, 11), ("oval", 13, 22, 7, 11))
    p.smile(56, 22, 12)


def cow(p):
    for side in (-1, 1):
        p.shape(200, ("limb", [(side * 50, -78), (side * 72, -104), (side * 66, -128)], 13, 6))
        p.shape(40, ("oval", side * 112, -36, 38, 20, side * 18))
    p.shape(255, ("oval", 0, -6, 84, 90))
    p.spot(40, ("oval", 40, -34, 34, 42, 16))
    p.shape(205, ("oval", 0, 48, 66, 40))
    p.spot(40, ("oval", -24, 42, 8, 11), ("oval", 24, 42, 8, 11))
    p.line([(-26, 64), (0, 74), (26, 64)], 3.5, 0)
    p.spot(255, ("oval", 38, -20, 17, 18))
    p.eyes(38, -20, 11)


def fox(p, fur=125):
    for side in (-1, 1):
        p.shape(fur, ("poly", [(side * 96, -30), (side * 94, -128), (side * 24, -74)]))
        p.spot(30, ("poly", [(side * 86, -84), (side * 90, -118), (side * 62, -98)]))
    p.shape(fur, ("poly", [(-104, -30), (-60, -78), (60, -78), (104, -30), (64, 34), (0, 86), (-64, 34)]))
    for side in (-1, 1):
        p.spot(250, ("poly", [(side * 100, -26), (side * 30, 0), (0, 58), (0, 82), (side * 62, 34)]))
    p.eyes(40, -22, 11)
    p.spot(0, ("oval", 0, 74, 17, 13))


def monkey(p, fur=80, skin=215):
    for side in (-1, 1):
        p.shape(fur, ("oval", side * 102, -2, 34, 36))
        p.spot(skin, ("oval", side * 102, -2, 19, 21))
    p.shape(fur, ("oval", 0, -8, 96, 92))
    p.spot(skin, ("oval", -34, -20, 40, 44), ("oval", 34, -20, 40, 44), ("oval", 0, 34, 66, 42))
    p.eyes(30, -18, 12)
    p.spot(60, ("oval", -8, 16, 4, 5), ("oval", 8, 16, 4, 5))
    p.line([(-34, 38), (0, 56), (34, 38)], 4, 0)


def frog(p, skin=175):
    p.shape(skin, ("oval", -52, -62, 36, 36), ("oval", 52, -62, 36, 36), ("oval", 0, 6, 112, 76))
    for side in (-1, 1):
        p.spot(255, ("oval", side * 52, -64, 23, 23))
        p.spot(0, ("oval", side * 50, -62, 12, 14))
        p.spot(255, ("oval", side * 50 + 4, -67, 4, 4))
        p.spot(215, ("oval", side * 78, 20, 17, 11))
    p.line([(-70, 16), (-34, 42), (0, 48), (34, 42), (70, 16)], 4, 0)
    p.spot(60, ("oval", -9, -6, 4, 4), ("oval", 9, -6, 4, 4))
