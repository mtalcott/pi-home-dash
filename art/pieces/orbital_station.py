"""A wheel-shaped station turns above a planet while a shuttle comes in to dock."""

import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, stars

TITLE = "Orbital station"
STILL = 67
FRAMES = 72
TILT = 0.42


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy, big = width * 0.54, height * 0.40, 480 * s
    base, d = canvas(width, height)
    stars(d, width, height, 200, random.Random(9), s)
    # Planet below, dithered from a bright edge into night
    px, py, r = width * 0.30, height * 2.15, height * 1.42
    for k in range(60):
        disc(d, px + k * 5 * s, py + k * 12 * s, r - k * 5 * s, fill=round(235 * (1 - k / 60) ** 1.6))

    def wheel(a, k, lift=0.0):
        x, y = polar(0, 0, big * k, a)
        return cx + x, cy + y * TILT + lift * s

    def loop(k, lift):
        return [wheel(a, k, lift) for a in range(0, 361, 4)]

    for f in range(FRAMES):
        image = base.copy()
        d = ImageDraw.Draw(image)
        turn = f * 60 / FRAMES  # six spokes, so a sixth of a turn loops
        thin = max(1, round(4 * s))
        # Rim: far side first, then the hub, then the near side
        for start, end in ((180, 360), (0, 180)):
            if start == 0:
                for k in range(6):
                    a = turn + k * 60
                    x0, y0 = cx, cy
                    x1, y1 = wheel(a, 0.86)
                    d.line((x0, y0, x1, y1), fill=255, width=round(34 * s))
                    d.line((x0, y0, x1, y1), fill=0, width=round(24 * s))
                    d.line((x0, y0, x1, y1), fill=255, width=thin)
                d.rectangle((cx - 74 * s, cy - 150 * s, cx + 74 * s, cy + 130 * s), fill=0, outline=255, width=thin)
                d.ellipse((cx - 74 * s, cy + 98 * s, cx + 74 * s, cy + 162 * s), fill=0, outline=255, width=thin)
                d.rectangle((cx - 70 * s, cy + 90 * s, cx + 70 * s, cy + 128 * s), fill=0)
                d.ellipse((cx - 74 * s, cy - 182 * s, cx + 74 * s, cy - 118 * s), fill=255)
                d.ellipse((cx - 42 * s, cy - 166 * s, cx + 42 * s, cy - 134 * s), fill=0)
                for y in (-70, -20, 30):
                    for x in (-44, 0, 44):
                        d.rectangle((cx + (x - 11) * s, cy + (y - 9) * s, cx + (x + 11) * s, cy + (y + 9) * s), fill=255)
            arc = range(start, end + 1, 4)
            top = [wheel(a, 1.0, -34) for a in arc]
            low = [wheel(a, 1.0, 34) for a in arc]
            inner = [wheel(a, 0.84, -34) for a in arc]
            inner_low = [wheel(a, 0.84, 34) for a in arc]
            if start == 180:
                d.polygon(inner + inner_low[::-1], fill=0, outline=255)
            else:
                d.polygon(top + low[::-1], fill=0)
                d.line(low, fill=255, width=thin * 2)
            d.polygon(top + inner[::-1], fill=255)
            d.line([wheel(a, 0.92, -34) for a in arc], fill=0, width=thin)
            for k in range(36):  # lit windows
                a = (turn + k * 10) % 360
                visible = a < 180 if start == 0 else a >= 180
                if visible and k % 6 != 5:
                    x, y = wheel(a, 1.0 if start == 0 else 0.84, 4)
                    half = (3 + 9 * abs(math.sin(math.radians(a)))) * s
                    d.rectangle((x - half, y - 11 * s, x + half, y + 11 * s), fill=255)
            for a in (start, end):
                d.line((wheel(a, 1.0, -34), wheel(a, 1.0, 34)), fill=255, width=thin)
        d.line((cx, cy - 150 * s, cx, cy - 300 * s), fill=255, width=thin)
        disc(d, cx, cy - 304 * s, (12 if f % 12 < 6 else 6) * s, fill=255)

        # The shuttle climbs toward the open dock on top, shrinking as it goes.
        t = ((f + 40) % FRAMES) / FRAMES
        glide = t * t * (3 - 2 * t)
        sx = -260 * s + (cx - 60 * s + 260 * s) * glide
        sy = height * 0.86 + (cy - 210 * s - height * 0.86) * glide
        size = (1.7 - 1.45 * glide) * s
        lean = -27 * (1 - glide * 0.8)
        for points, fill in (([(-96, -20), (-128, -80), (-152, -80), (-140, -20)], 255),
                             ([(140, 10), (112, -14), (72, -28), (-140, -28), (-146, 20), (110, 24)], 0),
                             ([(40, 24), (-60, 10), (-146, 10), (-160, 30)], 255),
                             ([(108, -14), (76, -26), (68, -14)], 255)):
            points = place(points, sx, sy, size, lean)
            d.polygon(points, fill=fill)
            d.line(points + points[:2], fill=255, width=max(1, round(5 * size)), joint="curve")
        if t < 0.8:
            burn = 60 + 25 * (f % 3)
            d.polygon(place([(-146, -18), (-146 - burn, -4), (-146, 10)], sx, sy, size, lean), fill=255)
        yield image, 180
