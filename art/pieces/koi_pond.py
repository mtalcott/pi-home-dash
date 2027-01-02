"""Three koi circle a lily pond, seen from above. Black on white."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, polar, smooth

TITLE = "Koi pond"
STILL = 30
FRAMES = 60


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy = width / 2, height / 2
    w = max(2, round(7 * s))
    base, d = canvas(width, height, 255)
    pads = [(0.08, 0.15, 150), (0.20, 0.07, 95), (0.91, 0.84, 165), (0.80, 0.95, 105), (0.93, 0.12, 110), (0.06, 0.88, 120), (0.5, 0.5, 105)]

    def spine(a, back, rx, ry, phase):
        """A point `back` units behind the nose, along the swimming path."""
        q = a - back / ((rx + ry) / 2)
        wag = 26 * (back / 440) ** 1.5 * math.sin(phase - back * 0.012)
        return (cx + (rx + wag) * math.cos(q) * s, cy + (ry + wag) * math.sin(q) * s)

    def koi(d, a, rx, ry, phase, spots, size):
        widths = [(0, 14), (30, 44), (80, 66), (150, 70), (230, 54), (310, 30), (370, 15)]
        mid, left, right = [], [], []
        for back, half in widths:
            x, y = spine(a, back * size, rx, ry, phase)
            x2, y2 = spine(a, back * size + 6, rx, ry, phase)
            n = math.hypot(x - x2, y - y2) or 1
            nx, ny = -(y - y2) / n, (x - x2) / n
            half *= size * s
            mid.append((x, y, nx, ny))
            left.append((x + nx * half, y + ny * half))
            right.append((x - nx * half, y - ny * half))
        for index, long in ((2, 105), (4, 55)):  # fins
            x, y, nx, ny = mid[index]
            bx, by = mid[index + 1][0] - x, mid[index + 1][1] - y
            for side in (-1, 1):
                root = 50 if index == 2 else 40
                p = [(x + nx * side * root * size * s, y + ny * side * root * size * s),
                     (x + nx * side * (root + long) * size * s + bx * 0.9, y + ny * side * (root + long) * size * s + by * 0.9),
                     (x + nx * side * root * size * s + bx * 1.1, y + ny * side * root * size * s + by * 1.1)]
                d.polygon(p, fill=255)
                d.line(p + p[:1], fill=0, width=w, joint="curve")
        x, y, nx, ny = mid[-1]
        tx, ty = spine(a, 480 * size, rx, ry, phase)
        tail = [(x, y), (tx + nx * 62 * size * s, ty + ny * 62 * size * s), ((x + tx * 2) / 3, (y + ty * 2) / 3), (tx - nx * 62 * size * s, ty - ny * 62 * size * s)]
        d.polygon(tail, fill=0)
        body = smooth(left + right[::-1], steps=6)
        d.polygon(body, fill=255)
        for index, side, r in spots:
            x, y, nx, ny = mid[index]
            r *= size * s
            disc(d, x + nx * side * 16 * size * s, y + ny * side * 16 * size * s, r, fill=0)
        d.line(body + body[:2], fill=0, width=w, joint="curve")
        x, y, nx, ny = mid[1]
        for side in (-1, 1):
            disc(d, x + nx * side * 27 * size * s, y + ny * side * 27 * size * s, 8 * size * s, fill=0)

    for f in range(FRAMES):
        t = f / FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        for x, y, start in ((0.30, 0.30, 0.0), (0.72, 0.66, 0.5), (0.70, 0.20, 0.25)):  # ripples
            age = (t * 2 + start) % 1
            for k in range(3):
                r = (age * 260 - k * 42) * s
                if r > 8 * s:
                    d.ellipse((x * width - r, y * height - r, x * width + r, y * height + r), outline=0, width=max(1, round(5 * (1 - age) * s + 1)))
        turn = t * math.tau
        koi(d, turn, 590, 400, turn * 6, ((2, 0.4, 44), (4, -0.4, 34)), 1.15)
        koi(d, turn + 2.2, 640, 430, turn * 6 + 2, ((1, 0, 30), (3, 0.6, 48), (5, 0, 20)), 1.0)
        koi(d, turn + 4.3, 560, 380, turn * 6 + 4, ((2, -0.8, 30), (3, 0.9, 30), (4, 0, 24)), 0.85)
        for k, (x, y, r) in enumerate(pads):
            x, y, r = x * width, y * height + 5 * s * math.sin(turn + k), r * s
            notch = 40 + k * 67
            d.pieslice((x - r, y - r, x + r, y + r), notch + 16, notch + 344, fill=0)
            for a in range(notch + 40, notch + 340, 40):
                d.line((polar(x, y, r * 0.15, a), polar(x, y, r * 0.88, a)), fill=255, width=max(1, round(4 * s)))
            if k in (0, 2, 6):  # flowers
                for ring, (count, long) in enumerate(((8, 0.62), (6, 0.40))):
                    for n in range(count):
                        a = n * 360 / count + ring * 20
                        petal = [(x, y), polar(x, y, r * long * 0.65, a - 17), polar(x, y, r * long, a), polar(x, y, r * long * 0.65, a + 17)]
                        d.polygon(petal, fill=255)
                        d.line(petal + petal[:1], fill=0, width=max(1, round(4 * s)))
                disc(d, x, y, r * 0.11, fill=0)
        yield image, 180
