"""A one-wheeled teapot robot waters a moon flower. Black on white."""

import math

from PIL import Image, ImageDraw

TITLE = "Teapot robot"
FRAMES = 72
FRAME_MS = 180


def ease(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def render(width, height):
    unit = min(width / 1872, height / 1404)
    ox, oy = width / 2, height * 0.80
    pen = max(3, round(11 * unit))

    for i in range(FRAMES):
        # Start on the full bloom, which is the frame that stays on screen.
        t = ((i + 50) % FRAMES) / FRAMES
        image = Image.new("1", (width, height), 1)
        draw = ImageDraw.Draw(image)

        def p(x, y):
            return ox + x * unit, oy + y * unit

        def oval(x, y, rx, ry=None, fill=1, line=pen):
            ry = rx if ry is None else ry
            draw.ellipse((*p(x - rx, y - ry), *p(x + rx, y + ry)), fill=fill, outline=0, width=line)

        def line(points, w=pen, fill=0):
            draw.line([p(*q) for q in points], fill=fill, width=w, joint="curve")

        line([(-820, 0), (820, 0)])
        for x, w in ((-700, 90), (-120, 60), (120, 110), (690, 70)):
            line([(x - w, 46), (x + w, 46)], w=max(2, pen // 2))
        # The home planet, low in the sky.
        oval(-560, -800, 120)
        draw.chord((*p(-680, -920), *p(-440, -680)), 300, 120, fill=0)

        grow = ease(0.18, 0.52, t) * (1 - ease(0.90, 1.0, t))
        bloom = ease(0.50, 0.64, t) * (1 - ease(0.84, 0.93, t))
        tilt = ease(0.08, 0.17, t) * (1 - ease(0.50, 0.60, t))
        happy = bloom > 0.5

        # Flower
        fx, stem = 470, 90 + 430 * grow
        sway = 16 * math.sin(t * math.tau * 3) * grow
        curve = [(fx + sway * (k / 12) ** 2, -stem * k / 12) for k in range(13)]
        line(curve, w=round(pen * 1.4))
        for k, side in ((4, -1), (7, 1)):
            if grow > 0.25:
                size = 95 * grow
                bx, by = curve[k]
                draw.polygon([p(bx, by), p(bx + side * size * 0.6, by - size * 0.6),
                              p(bx + side * size * 1.2, by - size * 0.35), p(bx + side * size * 0.6, by - 4)], fill=0)
        hx, hy = curve[-1]
        for k in range(9):
            a = k * math.tau / 9 + t * math.tau / 9
            r = 118 * bloom
            if bloom > 0.05:
                oval(hx + r * math.cos(a), hy + r * math.sin(a), 54 * bloom + 4)
        oval(hx, hy, 34 + 38 * bloom, fill=0)
        if bloom > 0.6:
            for a in range(0, 360, 60):
                x, y = hx + 36 * math.cos(math.radians(a)), hy + 36 * math.sin(math.radians(a))
                oval(x, y, 7, fill=1, line=1)
        draw.polygon([p(fx - 130, 0), p(fx - 60, -40), p(fx + 60, -40), p(fx + 130, 0)], fill=0)

        # Robot: tilt turns the whole pot around its wheel so the spout dips.
        bob = 7 * math.sin(t * math.tau * 6) + (26 * abs(math.sin(t * math.tau * 9)) if happy else 0)
        angle = 0.30 * tilt
        wx, wy = -260, -92

        def b(x, y):
            y -= bob
            return (wx + x * math.cos(angle) - y * math.sin(angle), wy + x * math.sin(angle) + y * math.cos(angle))

        def body(points, fill=1):
            pts = [p(*b(*q)) for q in points]
            draw.polygon(pts, fill=fill)
            draw.line(pts + pts[:2], fill=0, width=pen, joint="curve")

        def dot(x, y, rx, ry=None, fill=1):
            ry = rx if ry is None else ry
            body([(x + rx * math.cos(a * math.pi / 24), y + ry * math.sin(a * math.pi / 24)) for a in range(48)], fill)

        line([b(-60, -120), (wx, wy), b(60, -120)], w=round(pen * 1.6))
        oval(wx, wy, 88, fill=0)
        oval(wx, wy, 34)
        spin = t * math.tau * 2
        line([(wx - 34 * math.cos(spin), wy - 34 * math.sin(spin)), (wx + 34 * math.cos(spin), wy + 34 * math.sin(spin))])
        dot(-262, -290, 92, 104)
        dot(-262, -290, 52, 64)
        body([(170, -250), (290, -300), (350, -430), (412, -416), (372, -250), (200, -150)])
        dot(0, -290, 240, 190)
        dot(0, -482, 130, 30, fill=0)
        dot(0, -532, 28)
        dot(30, -310, 150, 88, fill=0)
        for ex in (-25, 85):
            if happy:
                arc = [b(ex + 34 * math.cos(a), -300 - 36 * math.sin(a)) for a in (0, 0.6, 1.2, 1.57, 1.94, 2.54, 3.14)]
                line(arc, w=round(pen * 1.4), fill=1)
            elif i % 24 in (0, 1):
                line([b(ex - 30, -310), b(ex + 30, -310)], fill=1)
            else:
                dot(ex, -310, 32, fill=1)
        body([(-90, -170), (-90, -205), (90, -205), (90, -170)])
        for k in range(4):
            dot(-60 + 40 * k, -187, 7, fill=0)

        # Water falls from the spout while the pot is tipped.
        if tilt > 0.9:
            sx, sy = b(384, -428)
            for k in range(9):
                u = (k / 9 + i / 6) % 1
                x, y = sx + (fx - sx) * u, sy + (-50 - sy) * u * u
                r = 11 + 5 * (k % 2)
                draw.polygon([p(x - r, y), p(x, y - r * 2.4), p(x + r, y)], fill=0)
                draw.ellipse((*p(x - r, y - r), *p(x + r, y + r)), fill=0)
        if bloom > 0.8:
            for k in range(3):
                u = (t * 9 + k / 3) % 1
                x, y, s = hx - 210 + 210 * k, hy - 170 - 90 * u, 24
                line([(x - s, y), (x + s, y)])
                line([(x, y - s), (x, y + s)])
        yield image, FRAME_MS
