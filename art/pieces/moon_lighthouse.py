"""A lighthouse on a small moon sweeps its beam past a ringed planet."""

import math
import random

from PIL import Image, ImageDraw

TITLE = "Moon lighthouse"
STILL = 30
FRAMES = 60
FRAME_MS = 180


def render(width, height):
    unit = min(width / 1872, height / 1404)
    rng = random.Random(21)
    ground = height * 0.80
    lamp = (width * 0.30, ground - 600 * unit)

    # Shaded once at full size, then reused, so only the beam and lights change.
    still = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(still)
    stars = [(rng.randrange(width), rng.randrange(int(height * 0.75)), rng.choice((1, 2, 2, 3))) for _ in range(150)]
    for x, y, r in stars:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=255)

    px, py, pr = width * 0.73, height * 0.32, 215 * unit

    def ring(start, end):
        for k, tone in ((2.05, 235), (1.86, 110), (1.68, 200)):
            pts = []
            for a in range(start, end + 1, 3):
                rx, ry = pr * k * math.cos(math.radians(a)), pr * k * 0.24 * math.sin(math.radians(a))
                pts.append((px + rx * 0.96 + ry * 0.28, py - rx * 0.28 + ry * 0.96))
            draw.line(pts, fill=tone, width=max(2, round(24 * unit)), joint="curve")

    ring(180, 360)
    for step in range(40):
        k = step / 40
        r = pr * (1 - k)
        x, y = px - pr * 0.42 * k, py - pr * 0.42 * k
        draw.ellipse((x - r, y - r, x + r, y + r), fill=int(20 + 225 * k ** 0.8))
    ring(0, 180)

    front = Image.new("L", (width, height), 0)
    mask = Image.new("1", (width, height), 0)
    fd, md = ImageDraw.Draw(front), ImageDraw.Draw(mask)

    def put(kind, shape, tone):
        getattr(fd, kind)(shape, fill=tone)
        getattr(md, kind)(shape, fill=1)

    big = width * 1.1
    put("ellipse", (width / 2 - big, ground, width / 2 + big, ground + 2 * big), 205)
    for _ in range(26):
        x, y = rng.randrange(width), rng.uniform(ground + 90 * unit, height)
        r = rng.uniform(14, 75) * unit
        fd.ellipse((x - r, y - r * 0.3, x + r, y + r * 0.3), fill=95)
        fd.ellipse((x - r * 0.85, y - r * 0.12, x + r * 0.95, y + r * 0.3), fill=235)

    lx, ly = lamp
    base = ground + 34 * unit
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        top, low = ly + 44 * unit + (base - ly - 44 * unit) * a, ly + 44 * unit + (base - ly - 44 * unit) * b
        wa, wb = (56 + 42 * a) * unit, (56 + 42 * b) * unit
        put("polygon", [(lx - wa, top), (lx + wa, top), (lx + wb, low), (lx - wb, low)], 0 if i % 2 else 255)
        fd.line([(lx - wa, top), (lx - wb, low)], fill=255, width=max(2, round(5 * unit)))
        fd.line([(lx + wa, top), (lx + wb, low)], fill=255, width=max(2, round(5 * unit)))
    put("rectangle", (lx - 78 * unit, ly + 34 * unit, lx + 78 * unit, ly + 50 * unit), 255)
    put("polygon", [(lx - 62 * unit, ly - 40 * unit), (lx, ly - 104 * unit), (lx + 62 * unit, ly - 40 * unit)], 255)
    put("rectangle", (lx + 110 * unit, base - 92 * unit, lx + 300 * unit, base + 16 * unit), 255)
    put("polygon", [(lx + 90 * unit, base - 92 * unit), (lx + 205 * unit, base - 168 * unit),
                    (lx + 320 * unit, base - 92 * unit)], 120)
    fd.rectangle((lx + 150 * unit, base - 62 * unit, lx + 190 * unit, base - 24 * unit), fill=0)
    fd.rectangle((lx + 225 * unit, base - 62 * unit, lx + 262 * unit, base + 16 * unit), fill=0)

    for f in range(FRAMES):
        angle = f * math.tau / FRAMES + 0.35
        # Seen from the side, the beam shortens and widens as it turns toward us.
        side, toward = math.cos(angle), math.sin(angle)
        image = still.copy()
        draw = ImageDraw.Draw(image)
        length = side * width * 1.1
        spread = (70 + 40 * max(0, toward)) * unit
        rise = -0.20 * abs(length)
        draw.polygon([(lx, ly - 14 * unit), (lx + length, ly + rise - spread),
                      (lx + length, ly + rise + spread), (lx, ly + 14 * unit)], fill=255)
        # A round end makes the beam read as a cone when it points toward or away from us.
        cap = spread * abs(toward)
        draw.ellipse((lx + length - cap, ly + rise - spread, lx + length + cap, ly + rise + spread), fill=255)
        image.paste(front, (0, 0), mask)
        draw = ImageDraw.Draw(image)
        glow = (30 + 40 * max(0, toward) ** 3) * unit
        draw.ellipse((lx - glow, ly - glow, lx + glow, ly + glow), fill=255)
        for x in (-54, 54):
            draw.line([(lx + x * unit, ly - 40 * unit), (lx + x * unit, ly + 36 * unit)], fill=255, width=max(2, round(6 * unit)))
        yield image, FRAME_MS
