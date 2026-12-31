"""Small drawing helpers shared by the pieces in art/pieces."""

import math

from PIL import Image, ImageDraw


def canvas(width, height, color=0):
    """A grayscale image and its drawing handle."""
    image = Image.new("L", (width, height), color)
    return image, ImageDraw.Draw(image)


def disc(draw, x, y, r, **style):
    draw.ellipse((x - r, y - r, x + r, y + r), **style)


def polar(x, y, r, degrees):
    a = math.radians(degrees)
    return x + r * math.cos(a), y + r * math.sin(a)


def place(points, x, y, scale=1.0, degrees=0.0, flip=False):
    """Scale, turn, and move a list of points."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    result = []
    for px, py in points:
        px, py = px * scale * (-1 if flip else 1), py * scale
        result.append((x + px * c - py * s, y + px * s + py * c))
    return result


def smooth(points, steps=12, closed=True):
    """A smooth curve through the points (Catmull-Rom)."""
    n = len(points)
    result = []
    for i in range(n if closed else n - 1):
        if closed:
            a, b, c, d = (points[(i + k) % n] for k in (-1, 0, 1, 2))
        else:
            a, b, c, d = (points[min(max(i + k, 0), n - 1)] for k in (-1, 0, 1, 2))
        for step in range(steps):
            t = step / steps
            result.append(tuple(
                0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                       + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    if not closed:
        result.append(points[-1])
    return result


def stars(draw, width, height, count, rng, scale=1.0, color=255):
    for _ in range(count):
        x, y = rng.uniform(0, width), rng.uniform(0, height)
        disc(draw, x, y, rng.choice((1, 1, 1.5, 2, 3)) * scale, fill=color)
