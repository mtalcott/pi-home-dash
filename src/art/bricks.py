"""Toy building bricks, drawn from above at an angle.

A model is a list of (x, y, z, length, depth, color). x runs down to the right, y
down to the left, and z is the layer. Colors are named in PAINT.
"""

import math

# color: (top, left side, right side, line)
PAINT = {
    "white": (255, 225, 170, 0),
    "light": (215, 165, 110, 0),
    "gray": (150, 105, 65, 0),
    "dark": (85, 50, 25, 235),
    "black": (45, 22, 8, 235),
}


def in_order(model):
    """Sort bricks so that each can be painted over the ones behind it."""
    result = []
    for layer in sorted({b[2] for b in model}):
        left = [b for b in model if b[2] == layer]
        while left:
            for brick in left:  # nothing that is still waiting may be behind this one
                x, y, _, length, depth, _ = brick
                if not any(o is not brick and o[0] < x + length and o[1] < y + depth
                           and (o[0] + o[3] <= x or o[1] + o[4] <= y) for o in left):
                    break
            left.remove(brick)
            result.append(brick)
    return result


def slab(x0, y0, z, length, depth, color, size=4):
    """Fill a rectangle with bricks up to `size` long, staggered from layer to layer."""
    bricks = []
    for y in range(y0, y0 + depth, 2):
        deep = min(2, y0 + depth - y)
        x = x0
        first = size // 2 if (z + (y - y0) // 2) % 2 else size
        while x < x0 + length:
            long = min(first, x0 + length - x)
            bricks.append((x, y, z, long, deep, color))
            x, first = x + long, size
    return bricks


class Table:
    """Places bricks on the picture."""

    def __init__(self, cx, cy, unit):
        self.cx, self.cy, self.unit = cx, cy, unit
        self.rise = unit * 0.95  # height of a brick

    def at(self, x, y, z):
        return (self.cx + (x - y) * self.unit * 0.866, self.cy + (x + y) * self.unit * 0.5 - z * self.rise)

    def brick(self, d, brick, lift=0.0, covered=()):
        """Draw one brick. covered holds the (x, y, z) cells that have something on top."""
        x, y, z, length, depth, color = brick
        top, left, right, line = PAINT[color]
        z0, z1 = z + lift, z + lift + 1
        a, b, c, e = self.at(x, y, z1), self.at(x + length, y, z1), self.at(x + length, y + depth, z1), self.at(x, y + depth, z1)
        b0, c0, e0 = self.at(x + length, y, z0), self.at(x + length, y + depth, z0), self.at(x, y + depth, z0)
        w = max(1, round(self.unit * 0.06))
        for face, tone in (((a, b, c, e), top), ((e, c, c0, e0), left), ((c, b, b0, c0), right)):
            d.polygon(face, fill=tone)
            d.line(list(face) + [face[0]], fill=line, width=w)
        rx, ry, tall = self.unit * 0.33, self.unit * 0.19, self.unit * 0.2
        for i in range(length):
            for j in range(depth):
                if (x + i, y + j, z + 1) in covered:
                    continue
                px, py = self.at(x + i + 0.5, y + j + 0.5, z1)
                d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=left, outline=line, width=w)
                d.rectangle((px - rx, py - tall, px + rx, py), fill=left)
                d.line((px - rx, py - tall, px - rx, py), fill=line, width=w)
                d.line((px + rx, py - tall, px + rx, py), fill=line, width=w)
                d.ellipse((px - rx, py - tall - ry, px + rx, py - tall + ry), fill=top, outline=line, width=w)

    def model(self, d, bricks, lifts=None):
        """Draw bricks that are already in order. lifts maps a brick to its height above its place."""
        lifts = lifts or {}
        covered = {(b[0] + i, b[1] + j, b[2]) for b in bricks if not lifts.get(b) for i in range(b[3]) for j in range(b[4])}
        for brick in bricks:
            self.brick(d, brick, lifts.get(brick, 0.0), covered)


def assemble(ordered, frames, fall=9.0, drop=5):
    """Yield (bricks in place or falling, lifts) as a model builds itself from the ground up."""
    span = max(1, frames - drop)
    for f in range(frames + 1):
        shown, lifts = [], {}
        for k, brick in enumerate(ordered):
            age = f - k * span / len(ordered)
            if age < 0:
                break
            shown.append(brick)
            if age < drop:
                lifts[brick] = fall * (1 - age / drop) ** 2
        yield shown, lifts


def bounce(t):
    """A small hop: 0 at both ends, 1 in the middle."""
    return math.sin(max(0.0, min(1.0, t)) * math.pi)
