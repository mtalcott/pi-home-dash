"""Pixel art: a whale surfaces beside a little sailboat under the moon."""
import math
import random

from art.pixel import Grid

TITLE = "Pixel whale"
FRAMES = 64


def render(width, height):
    base = Grid(width, height)
    w, h = base.w, base.h
    rng = random.Random(4)
    sea = int(h * 0.60)
    for _ in range(70):
        base.dot(rng.randrange(w), rng.randrange(sea - 12))
    for x, y in ((0.12, 0.16), (0.42, 0.10), (0.60, 0.30)):  # bright stars
        x, y = int(x * w), int(y * h)
        base.line([(x - 2, y), (x + 2, y)])
        base.line([(x, y - 2), (x, y + 2)])
    mx, my = int(w * 0.79), int(h * 0.22)
    base.disc(mx, my, 17)
    for x, y, r in ((-6, -5, 3), (5, 3, 4), (4, -9, 2), (-7, 7, 2)):
        base.disc(mx + x, my + y, r, 0)
        base.shade(mx + x - r + 1, my + y - r + 1, mx + x + r - 1, my + y + r - 1, 0.5)

    for f in range(FRAMES):
        t = f / FRAMES
        g = base.copy()
        # Moonlight on the water
        for k in range(16):
            y = sea + 5 + k * 4
            half = 3 + k * 0.8 + 3 * math.sin(k * 2.2 + t * math.tau * 2)
            g.line([(mx - half, y), (mx + half, y)])

        # Sailboat riding the swell
        bx, by = int(w * 0.80), sea - 2 + round(2 * math.sin(t * math.tau * 2 + 1))
        g.poly([(bx - 1, by - 32), (bx - 1, by - 5), (bx - 17, by - 5)], 255)
        g.poly([(bx + 2, by - 27), (bx + 2, by - 5), (bx + 13, by - 5)], 0, 255)
        g.line([(bx, by - 35), (bx, by)], 255)
        g.poly([(bx - 19, by - 2), (bx + 18, by - 2), (bx + 12, by + 6), (bx - 14, by + 6)], 0, 255)
        g.line([(bx - 15, by + 1), (bx + 14, by + 1)])

        # Whale: rises, spouts, and sinks again
        lift = 0.5 - 0.5 * math.cos((t + 0.5) * math.tau)
        x, y = int(w * 0.37), sea + 34 - round(26 * lift)
        back = []
        for a in range(180, 361, 6):
            r = math.radians(a)
            back.append((x + 52 * math.cos(r), y + 27 * math.sin(r) * (1 if a > 250 else 0.92)))
        body = back + [(x + 50, y + 13), (x + 34, y + 24), (x, y + 27), (x - 34, y + 17)]
        g.poly(body, 255)
        # Tail curls up behind
        tx, ty = x - 52, y + 2
        g.poly([(tx + 7, ty + 10), (tx - 10, ty - 10), (tx - 13, ty - 22), (tx - 6, ty - 22), (tx + 10, ty - 6)], 255)
        g.poly([(tx - 10, ty - 20), (tx - 25, ty - 31), (tx - 22, ty - 19), (tx - 12, ty - 16)], 255)
        g.poly([(tx - 9, ty - 20), (tx + 4, ty - 32), (tx + 4, ty - 20), (tx - 6, ty - 16)], 255)
        # Pale, grooved belly and a friendly face
        for k in range(5):
            g.line([(x - 6 + k * 3, y + 9 + k * 3), (x + 49 - k * 4, y + 6 + k * 4)], 0)
        g.box(x + 34, y - 4, x + 36, y - 1, 0)
        g.dot(x + 35, y - 3, 255)
        g.line([(x + 38, y + 4), (x + 44, y + 3), (x + 50, y)], 0)
        g.poly([(x + 6, y + 10), (x + 16, y + 10), (x + 3, y + 25), (x - 4, y + 23)], 255, 0)
        for k in range(7):
            g.dot(x - 24 + k * 6, y - 15 - (k % 3) * 2, 0)

        if lift > 0.72:
            top = y - 27
            age = f * 3
            for k in range(46):
                q = ((k * 7 + age) % 46) / 46
                side = -1 if k % 2 else 1
                sx = x + 12 + side * q * (6 + k % 11)
                sy = top - 34 * math.sin(q * math.pi) * (0.75 + 0.25 * ((k * 5) % 7) / 6)
                g.box(sx, sy, sx + (k % 3 == 0), sy + 1)
            g.box(x + 11, top - 24, x + 13, top)

        # Waves in front, each row nearer and bigger
        for row in range(6):
            y0 = sea + 2 + row * row * 1.6 + row * 6
            size = 1.5 + row * 0.5
            speed = (1, -1)[row % 2] * (1 + row // 2)
            long = w / (9 - row)
            line = [(x, round(y0 + size * math.sin((x / long + speed * t) * math.tau))) for x in range(w)]
            if row >= 2:
                for x, y1 in line:  # water hides what is below the wave
                    g.box(x, y1, x, h, 0)
            for x, y1 in line:
                g.dot(x, y1)
                if (x // 3 + row) % 5 == 0:
                    g.dot(x, y1 + 2)
        yield g.frame(), 170
