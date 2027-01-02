"""A silver rocket launches from a desert pad. Black on white."""

import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, smooth

TITLE = "Rocket launch"
STILL = 5
FRAMES = 70


def render(width, height):
    s = min(width / 1872, height / 1404)
    ground, rx = height * 0.86, width * 0.50
    w = max(2, round(8 * s))
    rng = random.Random(2)
    base, d = canvas(width, height, 255)
    # Sun, with bars across its lower half
    ux, uy, ur = width * 0.80, height * 0.27, 150 * s
    disc(d, ux, uy, ur, fill=0)
    for k in range(5):
        y = uy + (18 + k * 27) * s
        d.rectangle((ux - ur, y, ux + ur, y + (5 + k * 3) * s), fill=255)
    # Mesas
    for x, wide, tall in ((0.10, 330, 190), (0.27, 190, 110), (0.76, 260, 130), (0.95, 380, 230)):
        x, wide, tall = x * width, wide * s, tall * s
        d.polygon([(x - wide * 0.62, ground), (x - wide * 0.42, ground - tall), (x + wide * 0.40, ground - tall),
                   (x + wide * 0.62, ground)], fill=255, outline=0, width=w)
        for k in range(7):
            q = x + (k / 6 - 0.5) * wide * 0.72
            d.line((q, ground - tall * rng.uniform(0.70, 0.95), q + rng.uniform(-6, 6) * s, ground - tall * rng.uniform(0.15, 0.45)),
                   fill=0, width=max(1, w // 2))
    d.rectangle((0, ground, width, height), fill=0)
    for _ in range(60):
        x, y = rng.uniform(0, width), rng.uniform(ground + 30 * s, height)
        d.line((x, y, x + rng.uniform(20, 90) * s, y), fill=255, width=max(1, w // 3))
    # Launch tower
    left, right, top = rx - 330 * s, rx - 230 * s, ground - 850 * s
    d.line((left, ground, left, top), fill=0, width=w)
    d.line((right, ground, right, top), fill=0, width=w)
    for k in range(10):
        y0, y1 = ground - k * 85 * s, ground - (k + 1) * 85 * s
        d.line((left, y1, right, y1), fill=0, width=w)
        d.line((left, y0, right, y1) if k % 2 else (right, y0, left, y1), fill=0, width=max(1, w // 2))
    d.line(((left + right) / 2, top, (left + right) / 2, top - 90 * s), fill=0, width=w)

    def rocket(d, y, f, burning):
        def shape(points, fill):
            points = place(points, rx, y, s)
            d.polygon(points, fill=fill)
            d.line(points + points[:2], fill=0, width=w, joint="curve")

        if burning:
            length = min(230 + 70 * (f % 3), (ground - y) / s)  # the ground stops the flame
        if burning and length > 90:
            shape([(-46, -20), (-66, 70), (0, length), (66, 70), (46, -20)], 255)
            shape([(-22, -10), (0, length * 0.55), (22, -10)], 0)
        for side in (-1, 1):
            shape([(side * 70, -250), (side * 190, -70), (side * 190, 30), (side * 60, -60)], 0)
        shape(smooth([(-55, -20), (-100, -260), (-96, -520), (-52, -690), (0, -790), (52, -690), (96, -520), (100, -260), (55, -20)]), 255)
        shape(smooth([(-54, -685), (0, -790), (54, -685), (0, -668)], steps=6), 0)
        d.line(place([(-101, -250), (101, -250)], rx, y, s), fill=0, width=w * 2)
        d.line(place([(-101, -285), (101, -285)], rx, y, s), fill=0, width=w)
        for wy in (-560, -440):
            disc(d, rx, y + wy * s, 38 * s, fill=0)
            disc(d, rx, y + wy * s, 24 * s, fill=255)
        shape([(-14, -230), (14, -230), (14, 20), (-14, 20)], 0)

    def cloud(d, x, y, r):
        disc(d, x, y, r, fill=255, outline=0, width=w)

    order = list(range(FRAMES))
    order = order[30:] + order[:30]  # the resting picture is just after liftoff
    for f in order:
        image = base.copy()
        d = ImageDraw.Draw(image)
        climb = max(0.0, (f - 22) / 34)
        y = ground - 30 * s - climb ** 2.2 * height * 1.35
        burning = 14 <= f < 62
        if f < 20:  # arms that swing away
            reach = max(0.0, 1 - max(0, f - 12) / 7)
            for ay in (250, 470, 650):
                d.line((right, ground - ay * s, right + 135 * reach * s, ground - ay * s), fill=0, width=w * 2)
        if y > -500 * s and f < 62:
            rocket(d, y, f, burning)
        # Smoke rolls out from the pad, then drifts apart
        age = f - 14
        if age >= 0:
            fade = max(0.0, 1 - max(0, f - 48) / 20)
            for k in range(30):
                side = -1 if k % 2 else 1
                born = (k // 2) * 0.8
                if age < born or fade <= 0:
                    continue
                go = min(1.0, (age - born) / 16)
                x = rx + side * (40 + (k // 2) * 46 * go) * s
                up = (24 + 58 * go * abs(math.sin(k * 2.1))) * s
                cloud(d, x, ground - up * 0.7 + 14 * s, (34 + 62 * go * (0.7 + 0.3 * math.sin(k * 1.7))) * fade * s)
        if f >= 62:  # the next rocket rises from below the pad
            rocket(d, ground - 30 * s + (FRAMES - 1 - f) / 8 * 830 * s, f, False)
            d.rectangle((rx - 215 * s, ground, rx + 215 * s, height), fill=0)
        d.rectangle((rx - 215 * s, ground - 14 * s, rx + 215 * s, ground + 12 * s), fill=0)
        yield image.point(lambda v: 255 if v > 127 else 0).convert("1"), 170
