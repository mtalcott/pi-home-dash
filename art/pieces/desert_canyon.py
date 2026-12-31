"""A grayscale still: a river bends through a desert canyon."""
import random

from PIL import ImageDraw

from art.draw import disc, smooth
from art.landscape import birds, cloud, jagged, mist, sky

TITLE = "Desert canyon"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    w, h = width, height
    rng = random.Random(12)
    image = sky(w, h, 122, 236, (w * 0.24, h * 0.20, 800 * s, 255))
    for x, y, half, thick, tone in ((0.66, 0.10, 560, 44, 214), (0.86, 0.19, 380, 34, 230)):
        cloud(image, x * w, y * h, half * s, thick * s, tone, rng)
    d = ImageDraw.Draw(image)
    disc(d, w * 0.24, h * 0.20, 86 * s, fill=255)
    birds(d, ((1010, 330, 1.1), (1110, 290, 0.8)), 60, s)

    def mesa(x0, x1, top, foot, light, dark, turn=0.7):
        """A flat-topped rock with layers. The right part is in shade."""
        x0, x1, top, foot = x0 * w, x1 * w, top * h, foot * h
        wide, tall = x1 - x0, foot - top
        corner = x0 + wide * turn
        cliff = top + tall * 0.55
        slope = wide * 0.16
        left = [(x0 - slope, foot)] + jagged((x0, cliff), (x0 + 4 * s, top), 9 * s, rng, 4)
        right = jagged((x1, top), (x1, cliff), 9 * s, rng, 4) + [(x1 + slope, foot)]
        cut = jagged((corner, top), (corner + 4 * s, cliff), 9 * s, rng, 4) + [(corner + slope * 0.5, foot)]
        d.polygon(left + cut, fill=light)
        d.polygon(cut[::-1] + right, fill=dark)
        for t in (0.10, 0.22, 0.40, 0.55):  # layers of rock
            y = top + tall * t
            d.line(jagged((x0 + 2 * s, y), (corner, y), 4 * s, rng, 5), fill=light - 34, width=max(1, round(tall * 0.022)))
            d.line(jagged((corner, y), (x1 - 2 * s, y), 4 * s, rng, 5), fill=max(0, dark - 26), width=max(1, round(tall * 0.022)))
        for _ in range(int(wide / (26 * s))):  # cracks
            x = rng.uniform(x0 + 8 * s, x1 - 8 * s)
            y = top + tall * rng.uniform(0.0, 0.25)
            d.line((x, y, x + rng.uniform(-4, 4) * s, y + tall * rng.uniform(0.12, 0.28)), fill=(light if x < corner else dark) - 30, width=max(1, round(3 * s)))

    d.rectangle((0, h * 0.47, w, h), fill=206)
    mesa(0.02, 0.17, 0.37, 0.48, 206, 170)
    mesa(0.40, 0.52, 0.35, 0.48, 204, 168)
    mesa(0.555, 0.585, 0.33, 0.48, 200, 164)
    mist(image, h * 0.42, h * 0.49, 232, 0.6)
    d = ImageDraw.Draw(image)
    mesa(0.66, 0.90, 0.27, 0.53, 186, 116)
    mesa(0.23, 0.30, 0.31, 0.52, 184, 118)
    # Plain with bands of light and shade
    for y0, y1, tone in ((0.52, 0.56, 190), (0.55, 0.61, 172)):
        d.polygon(jagged((0, y0 * h), (w, y0 * h), 10 * s, rng) + [(w, y1 * h + 40 * s), (0, y1 * h + 40 * s)], fill=tone)
    # The river, wide in front and thin far away
    shape = [(0.50, 0.585), (0.60, 0.60), (0.64, 0.625), (0.55, 0.655), (0.37, 0.70), (0.33, 0.77), (0.47, 0.85), (0.53, 0.93), (0.44, 1.04),
             (0.83, 1.04), (0.80, 0.90), (0.66, 0.81), (0.50, 0.755), (0.53, 0.715), (0.67, 0.665), (0.71, 0.62), (0.63, 0.59), (0.50, 0.58)]
    river = smooth([(x * w, y * h) for x, y in shape])
    d.polygon([(0, h * 0.60), (w, h * 0.60), (w, h), (0, h)], fill=150)
    d.polygon([(x + 16 * s, y - 30 * s * (y / h - 0.5) * 2) for x, y in river], fill=84)
    d.polygon(river, fill=226)
    for _ in range(60):
        x, y = rng.uniform(0.34, 0.80) * w, rng.uniform(0.62, 0.99) * h
        half = 90 * (y / h - 0.5) * s
        if all(0 <= px < w and image.getpixel((int(px), int(y))) >= 200 for px in (x - half, x, x + half)):
            d.line((x - half, y, x + half, y), fill=rng.choice((255, 206)), width=max(1, round(5 * s)))
    # Near cliffs frame the view
    for side, edge in ((-1, ((-0.01, 0.50), (0.10, 0.53), (0.17, 0.60), (0.20, 0.73), (0.29, 0.84), (0.34, 1.01))),
                       (1, ((1.01, 0.44), (0.93, 0.47), (0.88, 0.58), (0.86, 0.72), (0.89, 0.86), (0.88, 1.01)))):
        line = []
        for a, b in zip(edge, edge[1:]):
            line += jagged((a[0] * w, a[1] * h), (b[0] * w, b[1] * h), 18 * s, rng, 5)
        wall = w if side > 0 else 0
        d.polygon(line + [(wall, h)], fill=52)
        for k in range(1, 9):  # ledges
            y = h * (0.52 + 0.058 * k)
            near = [x for x, py in line if abs(py - y) < 14 * s]
            if near:
                x = min(near) if side > 0 else max(near)
                d.line(jagged((x - side * -8 * s, y), (wall, y + 14 * s), 7 * s, rng, 5), fill=rng.choice((26, 84, 96)), width=max(2, round(rng.uniform(6, 15) * s)))

    def cactus(x, foot, tall):
        r = tall * 0.075
        d.rounded_rectangle((x - r, foot - tall, x + r, foot), r, fill=10)
        for way, low, high in ((-1, 0.42, 0.72), (1, 0.55, 0.86)):
            ax = x + way * tall * 0.24
            d.rounded_rectangle((min(x, ax) - r * 0.7, foot - tall * low - r * 1.4, max(x, ax) + r * 0.7, foot - tall * low), r * 0.7, fill=10)
            d.rounded_rectangle((ax - r * 0.75, foot - tall * high, ax + r * 0.75, foot - tall * low), r * 0.75, fill=10)

    cactus(w * 0.105, h * 0.56, 300 * s)
    cactus(w * 0.945, h * 0.485, 190 * s)
    cactus(w * 0.165, h * 0.63, 130 * s)
    yield image, 1000
