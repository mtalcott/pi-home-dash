"""Skies, mountains, mist, water, and trees for the grayscale landscapes."""

from PIL import Image, ImageDraw, ImageFilter


def sky(width, height, top, bottom, glow=None):
    """A sky that fades from top to bottom. glow is (x, y, radius, tone) for light around a sun or moon."""
    image = Image.new("L", (width, height), top)
    image.paste(bottom, (0, 0), Image.linear_gradient("L").resize((width, height)))
    if glow:
        x, y, r, tone = glow
        light = Image.radial_gradient("L").resize((round(2 * r), round(2 * r))).point(lambda v: max(0, 255 - round(v * 1.42)))
        image.paste(tone, (round(x - r), round(y - r)), light)
    return image


def jagged(a, b, rough, rng, depth=6):
    """A broken line from a to b, like the edge of a ridge."""
    points = [a, b]
    for _ in range(depth):
        new = []
        for p, q in zip(points, points[1:]):
            new += [p, ((p[0] + q[0]) / 2 + rng.uniform(-rough, rough) * 0.35, (p[1] + q[1]) / 2 + rng.uniform(-rough, rough))]
        points = new + [points[-1]]
        rough *= 0.5
    return points


def ridge(points, rough, rng, depth=5):
    """One broken line through several points."""
    result = [points[0]]
    for a, b in zip(points, points[1:]):
        result += jagged(a, b, rough, rng, depth)[1:]
    return result


def height_at(line, x):
    """How high a left-to-right line is at x."""
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / max(1e-6, x1 - x0)
    return line[0][1] if x < line[0][0] else line[-1][1]


def peak(d, top, left, right, light, dark, rng, rough, ribs=7):
    """A mountain lit from the left. Ribs of rock break up both sides."""
    foot = max(left[1], right[1])
    spine = jagged(top, (top[0] + (right[0] - left[0]) * 0.07, foot), rough * 0.8, rng)
    d.polygon(jagged(left, top, rough, rng) + spine + [(left[0], foot)], fill=light)
    d.polygon(spine[::-1] + jagged(top, right, rough, rng) + [(right[0], foot)], fill=dark)
    tall = foot - top[1]
    for k in range(ribs):
        t = (k + 0.6) / ribs
        x, y = spine[int(t * 0.8 * (len(spine) - 1))]
        for side, edge, tone in ((-1, left, dark), (1, right, light)):
            reach = abs(edge[0] - top[0]) * t * rng.uniform(0.45, 0.8)
            drop = tall * rng.uniform(0.14, 0.26)
            tip = (x + side * reach, min(foot, y + drop))
            thick = tall * rng.uniform(0.03, 0.07)
            d.polygon(jagged((x, y), tip, rough * 0.3, rng, 4) + jagged(tip, (x, min(foot, y + thick + drop * 0.35)), rough * 0.3, rng, 4), fill=tone)


def mist(image, top, bottom, tone, strength=1.0):
    """Fog that thickens from top down to bottom."""
    top, bottom = round(top), round(bottom)
    fade = Image.linear_gradient("L").resize((image.width, max(1, bottom - top))).point(lambda v: round(v * strength))
    image.paste(tone, (0, top), fade)


def cloud(image, x, y, half, thick, tone, rng):
    """A soft streak of cloud."""
    mask = Image.new("L", image.size, 0)
    d = ImageDraw.Draw(mask)
    for _ in range(9):
        cx, cy = x + rng.uniform(-0.7, 0.7) * half, y + rng.uniform(-0.6, 0.6) * thick
        w = half * rng.uniform(0.25, 0.6)
        d.ellipse((cx - w, cy - thick * 0.45, cx + w, cy + thick * 0.45), fill=210)
    image.paste(tone, (0, 0), mask.filter(ImageFilter.GaussianBlur(max(1, thick * 0.22))))


def reflect(image, shore, dim=0.84, blur=3):
    """Mirror what is above the shore line into the water below it."""
    width, height = image.size
    deep = height - shore
    mirror = image.crop((0, shore - deep, width, shore)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    image.paste(mirror.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: round(v * dim)), (0, shore))


def glitter(d, x, top, bottom, count, tone, rng, s, narrow=45, wide=120):
    """Light broken up on the water below a sun or moon."""
    for _ in range(count):
        t = rng.random()
        y = top + t * (bottom - top)
        cx = x + rng.gauss(0, narrow + wide * t) * s
        half = (10 + 46 * t) * s * rng.uniform(0.5, 1.2)
        d.line((cx - half, y, cx + half, y), fill=tone, width=max(1, round((2 + 5 * t) * s)))


def pine(d, x, foot, tall, tone, rng, snow=None):
    """A pine with uneven branches. snow is the tone of the snow on them."""
    d.rectangle((x - tall * 0.018, foot - tall * 0.12, x + tall * 0.018, foot), fill=tone)
    rows = 11 if tall > 120 else 6
    for k in range(rows):
        y = foot - tall * (0.07 + 0.80 * k / rows)
        reach = tall * 0.21 * (1 - k / (rows + 0.6))
        a, b = reach * rng.uniform(0.75, 1.15), reach * rng.uniform(0.75, 1.15)
        up = tall * 0.17
        d.polygon([(x - a, y + a * 0.18), (x - a * 0.35, y - up * 0.42), (x, y - up), (x + b * 0.35, y - up * 0.42), (x + b, y + b * 0.18), (x, y - up * 0.05)], fill=tone)
        if snow is not None:
            d.polygon([(x - a, y + a * 0.18), (x - a * 0.35, y - up * 0.42), (x, y - up), (x - a * 0.12, y - up * 0.30)], fill=snow)


def birds(d, spots, tone, s):
    for x, y, k in spots:
        for side in (-1, 1):
            d.line([(x, y), (x + side * 13 * k * s, y - 9 * k * s), (x + side * 27 * k * s, y - 4 * k * s)], fill=tone, width=max(1, round(4 * k * s)), joint="curve")
