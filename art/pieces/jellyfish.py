"""Jellyfish pulse upward through dark water."""
import math
import random

from art.draw import canvas, disc

TITLE = "Jellyfish"
FRAMES = 48


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(6)
    specks = [(rng.uniform(0, width), rng.uniform(0, height), rng.choice((2, 3, 4))) for _ in range(90)]
    # (x, y, size, phase): far ones first
    group = [(0.16, 0.24, 0.42, 0.3), (0.84, 0.20, 0.50, 0.7), (0.90, 0.68, 0.36, 0.1), (0.10, 0.66, 0.55, 0.55), (0.70, 0.46, 0.80, 0.85), (0.40, 0.36, 1.35, 0.0)]

    def jelly(d, x, y, k, t):
        beat = math.sin(t * math.tau)
        squeeze = 1 - 0.13 * beat
        rx, ry = 230 * k * squeeze, 210 * k * (1 + 0.10 * beat)
        w = max(1, round(6 * k))
        y -= 26 * k * math.sin(t * math.tau - 0.9)
        # Thin tentacles, then ruffled arms, then the bell in front
        for n in range(11):
            u = (n - 5) / 5
            pts = []
            for j in range(26):
                q = j / 25
                sway = 34 * q * math.sin(t * math.tau - q * 5 + n * 0.5)
                pts.append((x + (u * rx * 0.88 * (1 - 0.25 * q)) + sway * k, y + q * (560 + 110 * math.cos(n * 2.3)) * k))
            d.line(pts, fill=255, width=max(1, round(4 * k)), joint="curve")
        for n in range(4):
            u = (n - 1.5) / 1.5
            for j in range(30):
                q = j / 29
                sway = 30 * q * math.sin(t * math.tau - q * 4 + n)
                r = (24 * (1 - q) + 5) * (0.75 + 0.25 * math.sin(j * 2.1)) * k
                disc(d, x + u * rx * 0.38 + sway * k, y + q * 400 * k, r, fill=255 if j % 3 else 0)
        dome = [(x + rx * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in range(180, 361, 5)]
        hem = []
        for j in range(33):
            u = 1 - 2 * j / 32
            hem.append((x + rx * u, y + (24 * abs(math.sin(j * math.pi / 4)) + 14 * (1 - u * u)) * k))
        d.polygon(dome + hem, fill=0)
        d.line(dome + hem + dome[:1], fill=255, width=w * 2, joint="curve")
        for u in (-0.72, -0.40, 0, 0.40, 0.72):  # ribs
            pts = [(x + rx * u * math.sin(q * math.pi / 2 / 10), y - ry * math.cos(q * math.pi / 2 / 10)) for q in range(11)]
            d.line(pts, fill=255, width=w, joint="curve")
        for u, v in ((-0.33, 0.52), (0.33, 0.52), (-0.14, 0.72), (0.14, 0.72)):
            disc(d, x + u * rx, y - v * ry, 25 * k, fill=255)
            disc(d, x + u * rx, y - v * ry, 11 * k, fill=0)

    for f in range(FRAMES):
        t = f / FRAMES
        image, d = canvas(width, height)
        for x, y, r in specks:  # plankton sinks as the jellyfish climb
            disc(d, x + 12 * s * math.sin(t * math.tau + y), (y + t * height) % height, r * s, fill=255)
        for x, y, size, phase in group:
            jelly(d, x * width, y * height, size * s, t * 2 + phase)
        yield image, 170
