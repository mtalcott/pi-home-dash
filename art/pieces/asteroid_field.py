"""The view from a cockpit flying through an asteroid field."""

import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar

TITLE = "Asteroid field"
STILL = 36
FRAMES = 60


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy = width / 2, height * 0.42
    rng = random.Random(18)
    points = [(rng.uniform(-1, 1), rng.uniform(-1, 1), rng.random()) for _ in range(170)]
    rocks = []
    for k in range(16):
        a = k * 137.5
        away = rng.uniform(0.30, 0.95)
        x, y = polar(0, 0, away, a)
        outline = [polar(0, 0, rng.uniform(0.74, 1.08), n * 30) for n in range(12)]
        holes = [(*polar(0, 0, rng.uniform(0.15, 0.55), rng.uniform(0, 360)), rng.uniform(0.10, 0.22)) for _ in range(4)]
        rocks.append((x, y, k / 16, rng.uniform(0.07, 0.15), rng.choice((-1, 1)), outline, holes))

    def frame(f):
        t = f / FRAMES
        image, d = canvas(width, height)
        for x, y, phase in points:  # stars stream outward
            z = 1.05 - (phase + t) % 1
            if z > 0.98:
                continue
            tail = z + 0.035
            a = (cx + x * width * 0.16 / z, cy + y * height * 0.16 / z)
            b = (cx + x * width * 0.16 / tail, cy + y * height * 0.16 / tail)
            d.line((a, b), fill=255, width=max(1, round((1 + 4 * (1 - z)) * s)))
        order = sorted(rocks, key=lambda rock: (rock[2] + t) % 1)
        for x, y, phase, size, spin, outline, holes in order:  # far to near
            z = 1.04 - (phase + t) % 1
            px, py = cx + x * width * 0.13 / z, cy + y * height * 0.17 / z
            r = size * width * 0.16 / z
            if r < 2 or z > 0.97:
                continue
            turn = spin * 360 * t
            body = place(outline, px, py, r, turn)
            d.polygon(body, fill=70)
            d.polygon(place(outline, px - r * 0.12, py - r * 0.13, r * 0.82, turn), fill=185)
            for hx, hy, hr in holes:
                qx, qy = place([(hx, hy)], px, py, r, turn)[0]
                disc(d, qx, qy, hr * r, fill=60)
            d.line(body + body[:2], fill=255, width=max(1, round(min(8, r * 0.03) * s + 1)), joint="curve")

        # Head-up display
        w = max(2, round(5 * s))
        gx, gy = cx + 60 * s * math.sin(t * math.tau), cy + 34 * s * math.sin(t * math.tau * 2)
        disc(d, gx, gy, 78 * s, outline=255, width=w)
        for a in range(0, 360, 90):
            d.line((polar(gx, gy, 52 * s, a), polar(gx, gy, 116 * s, a)), fill=255, width=w)
        disc(d, gx, gy, 6 * s, fill=255)

        # Window frame and dashboard
        for side in (-1, 1):
            for pts, fill in (([(-1000, -900), (-820, -900), (-560, 520), (-1000, 520)], 0),
                              ([(-820, -900), (-790, -900), (-530, 520), (-560, 520)], 255)):
                d.polygon(place(pts, cx, cy, s, flip=side > 0), fill=fill)
        if cx > 1000 * s:
            d.rectangle((0, 0, cx - 999 * s, height), fill=0)
            d.rectangle((cx + 999 * s, 0, width, height), fill=0)
        top = height * 0.76
        d.polygon([(0, height), (0, top + 80 * s), (cx - 560 * s, top), (cx + 560 * s, top), (width, top + 80 * s), (width, height)], fill=0)
        d.line([(0, top + 80 * s), (cx - 560 * s, top), (cx + 560 * s, top), (width, top + 80 * s)], fill=255, width=round(12 * s))
        # Radar
        rx, ry, rr = cx, top + 175 * s, 132 * s
        for k in (1, 0.66, 0.33):
            disc(d, rx, ry, rr * k, outline=255, width=w)
        sweep = t * 720
        d.pieslice((rx - rr, ry - rr, rx + rr, ry + rr), sweep - 28, sweep, fill=255)
        for a, k in ((40, 0.8), (150, 0.5), (265, 0.72)):
            disc(d, *polar(rx, ry, rr * k, a), 9 * s, fill=255)
        # Bar gauges and switches
        for side in (-1, 1):
            for k in range(6):
                x = cx + side * (260 + k * 46) * s
                level = 0.55 + 0.4 * math.sin(math.tau * (t * (1 + k % 3) + k / 6))
                d.rectangle((x - 15 * s, top + 60 * s, x + 15 * s, top + 210 * s), outline=255, width=max(1, round(3 * s)))
                d.rectangle((x - 15 * s, top + (210 - 150 * level) * s, x + 15 * s, top + 210 * s), fill=255)
            for k in range(6):
                x = cx + side * (260 + k * 46) * s
                lit = (f // 5 + k * (2 if side > 0 else 3)) % 4
                disc(d, x, top + 252 * s, 13 * s, fill=255 if lit else 0, outline=255, width=max(1, round(3 * s)))
        return image

    for f in range(FRAMES):
        yield frame(f), 170
