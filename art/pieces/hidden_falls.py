"""A grayscale still: a tall waterfall drops into a forest pool."""
import random

from PIL import Image, ImageDraw, ImageFilter

from art.draw import disc
from art.landscape import birds, height_at, jagged, mist, peak, pine, ridge, sky

TITLE = "Hidden falls"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    w, h = width, height
    rng = random.Random(17)
    image = sky(w, h, 170, 246)
    d = ImageDraw.Draw(image)
    peak(d, (w * 0.56, h * 0.06), (w * 0.22, h * 0.42), (w * 0.94, h * 0.42), 236, 176, rng, 34 * s, 7)
    mist(image, h * 0.18, h * 0.36, 240, 0.9)
    d = ImageDraw.Draw(image)
    birds(d, ((560, 170, 1.0), (640, 130, 0.8), (690, 190, 0.7)), 90, s)
    x0, x1, lip, pool = w * 0.455, w * 0.575, h * 0.33, h * 0.76

    # Back wall of the canyon
    wall = ridge([(0, h * 0.20), (w * 0.2, h * 0.27), (w * 0.40, h * 0.315), (x0, lip), (x1, lip), (w * 0.66, h * 0.30), (w * 0.82, h * 0.25), (w, h * 0.17)], 9 * s, rng)
    d.polygon(wall + [(w, pool), (0, pool)], fill=112)
    x = 0
    while x < w:
        if not x0 - 26 * s < x < x1 + 26 * s:
            pine(d, x, height_at(wall, x) + 10 * s, rng.uniform(70, 160) * s, 92, rng)
        x += rng.uniform(20, 46) * s
    for _ in range(150):  # broken rock faces
        x, y = rng.uniform(0, w), rng.uniform(0.36, 0.74) * h
        wide, tall = rng.uniform(14, 60) * s, rng.uniform(50, 170) * s
        lit = rng.random() < 0.45
        d.polygon(jagged((x, y), (x + wide * 0.3, y + tall), 8 * s, rng, 3) + jagged((x + wide, y + tall * 0.7), (x + wide * 0.6, y + 8 * s), 8 * s, rng, 3), fill=rng.choice((136, 150)) if lit else rng.choice((74, 88)))

    # Nearer cliffs step down toward the pool
    for tone, spots, tall in ((66, ((0, 0.34), (0.16, 0.42), (0.28, 0.52), (0.345, 0.66), (0.37, 0.78)), 210), (66, ((1.0, 0.31), (0.86, 0.40), (0.745, 0.50), (0.685, 0.65), (0.66, 0.78)), 210)):
        line = ridge([(a * w, b * h) for a, b in spots], 20 * s, rng)
        edge = 0 if spots[0][0] == 0 else w
        d.polygon(line + [(edge, h * 0.80)], fill=tone)
        for _ in range(46):
            px, py = rng.choice(line)
            px += (rng.uniform(-260, -10) if edge == 0 else rng.uniform(10, 260)) * s
            py += rng.uniform(60, 330) * s
            if py < h * 0.75:
                d.polygon(jagged((px, py), (px + 10 * s, py + rng.uniform(40, 110) * s), 7 * s, rng, 3) + [(px + rng.uniform(18, 46) * s, py + 30 * s)], fill=rng.choice((40, 92, 100)))
        for px, py in line[::9]:
            pine(d, px, py + 12 * s, tall * rng.uniform(0.6, 1.2) * s, 40, rng)

    # The falls
    d.polygon(jagged((x0, lip), (x0 - 16 * s, pool), 7 * s, rng) + jagged((x1 + 22 * s, pool), (x1, lip), 7 * s, rng), fill=240)
    for _ in range(120):
        x = rng.uniform(x0 + 4 * s, x1 - 2 * s)
        y = lip + (pool - lip) * rng.uniform(0, 0.8)
        d.line((x, y, x + (x - (x0 + x1) / 2) * 0.10, min(pool, y + rng.uniform(60, 260) * s)), fill=rng.choice((255, 255, 206, 186, 168)), width=max(1, round(rng.uniform(2, 7) * s)))
    for x, y, half in ((0.485, 0.47, 34), (0.55, 0.56, 28)):  # rocks that split the water
        d.polygon(jagged((x * w - half * s, y * h + 34 * s), (x * w, y * h), 8 * s, rng, 3) + jagged((x * w, y * h), (x * w + half * s, y * h + 40 * s), 8 * s, rng, 3), fill=70)

    # Pool
    d.rectangle((0, pool, w, h), fill=104)
    depth = Image.linear_gradient("L").resize((w, h - round(pool)))
    image.paste(52, (0, round(pool)), depth)
    d = ImageDraw.Draw(image)
    for _ in range(170):
        t = rng.random()
        y = pool + 8 * s + t * (h - pool)
        x = (x0 + x1) / 2 + rng.gauss(0, 130 + 330 * t) * s
        half = rng.uniform(20, 90) * (0.6 + t) * s
        d.line((x - half, y, x + half, y), fill=rng.choice((236, 190, 150, 78)), width=max(1, round((2 + 5 * t) * s)))
    spray = Image.new("L", (w, h), 0)
    sd = ImageDraw.Draw(spray)
    for _ in range(40):
        x, y, r = (x0 + x1) / 2 + rng.uniform(-170, 170) * s, pool - rng.uniform(-14, 90) * s, rng.uniform(26, 80) * s
        sd.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=190)
    image.paste(250, (0, 0), spray.filter(ImageFilter.GaussianBlur(26 * s)))
    d = ImageDraw.Draw(image)

    # Boulders, a deer, and trees in front
    for x, y, r in ((0.30, 0.86, 74), (0.375, 0.90, 48), (0.73, 0.88, 92), (0.655, 0.94, 50)):
        x, y, r = x * w, y * h, r * s
        d.polygon(jagged((x - r, y + r * 0.4), (x - r * 0.2, y - r * 0.7), 9 * s, rng, 4) + jagged((x - r * 0.2, y - r * 0.7), (x + r, y + r * 0.4), 9 * s, rng, 4), fill=34)
        d.polygon(jagged((x - r * 0.8, y + r * 0.1), (x - r * 0.2, y - r * 0.66), 6 * s, rng, 3) + [(x + r * 0.2, y - r * 0.36), (x - r * 0.2, y - r * 0.2)], fill=128)
        d.line((x - r * 1.2, y + r * 0.44, x + r * 1.2, y + r * 0.44), fill=200, width=max(1, round(5 * s)))
    bank = ridge([(0, h * 0.835), (w * 0.14, h * 0.875), (w * 0.30, h * 0.955), (w * 0.44, h * 1.01)], 9 * s, rng)
    d.polygon(bank + [(0, h)], fill=10)
    bank = ridge([(w * 0.70, h * 1.01), (w * 0.84, h * 0.92), (w, h * 0.85)], 9 * s, rng)
    d.polygon(bank + [(w, h)], fill=10)
    for px, foot, tall in ((0.02, 0.90, 900), (0.115, 0.93, 640), (0.99, 0.93, 980), (0.90, 0.96, 600)):
        pine(d, px * w, foot * h, tall * s, 10, rng)
    x, y, k = w * 0.235, h * 0.925, 1.05 * s  # the deer looks at the falls
    for dx in (-44, -32, 26, 38):
        d.line((x + dx * k, y - 60 * k, x + (dx + 2) * k, y + 14 * k), fill=10, width=max(2, round(8 * k)))
    d.ellipse((x - 58 * k, y - 98 * k, x + 54 * k, y - 46 * k), fill=10)
    d.polygon([(x + 22 * k, y - 90 * k), (x + 56 * k, y - 160 * k), (x + 76 * k, y - 152 * k), (x + 54 * k, y - 60 * k)], fill=10)
    d.polygon([(x + 52 * k, y - 172 * k), (x + 78 * k, y - 172 * k), (x + 108 * k, y - 150 * k), (x + 100 * k, y - 140 * k), (x + 62 * k, y - 142 * k)], fill=10)
    for way in (-1, 1):
        d.line([(x + 62 * k, y - 168 * k), (x + (62 + way * 20) * k, y - 200 * k), (x + (62 + way * 18) * k, y - 236 * k)], fill=10, width=max(2, round(6 * k)))
        d.line([(x + (62 + way * 20) * k, y - 200 * k), (x + (62 + way * 38) * k, y - 222 * k)], fill=10, width=max(2, round(5 * k)))
    d.polygon([(x - 56 * k, y - 84 * k), (x - 72 * k, y - 66 * k), (x - 50 * k, y - 66 * k)], fill=10)
    yield image, 1000
