"""A grayscale still: a lighthouse above sea stacks at dusk."""
import random

from PIL import ImageDraw

from art.draw import disc
from art.landscape import birds, cloud, glitter, jagged, ridge, sky

TITLE = "Dusk coast"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    w, h = width, height
    rng = random.Random(5)
    sea = round(h * 0.56)
    sx = w * 0.36
    image = sky(w, h, 60, 150, (sx, h * 0.50, 1250 * s, 255))
    for x, y, half, thick, tone in ((0.2, 0.09, 560, 50, 128), (0.72, 0.15, 620, 56, 110), (0.30, 0.25, 480, 40, 176), (0.62, 0.33, 420, 30, 232), (0.12, 0.40, 300, 24, 250)):
        cloud(image, x * w, y * h, half * s, thick * s, tone, rng)
    d = ImageDraw.Draw(image)
    disc(d, sx, h * 0.50, 92 * s, fill=255)
    d.polygon([(0, sea)] + ridge([(0, h * 0.50), (w * 0.10, h * 0.525), (w * 0.24, h * 0.56)], 10 * s, rng), fill=150)
    for y in range(sea, h):  # the sea gets darker toward the viewer
        d.line((0, y, w, y), fill=round(168 - 104 * ((y - sea) / (h - sea)) ** 0.7))
    for n in range(26):  # swell
        t = (n + 1) / 26
        y = sea + (h - sea) * t ** 1.6
        for _ in range(9):
            x, half = rng.uniform(0, w), rng.uniform(30, 150) * (0.4 + t) * s
            d.line((x - half, y, x + half, y), fill=rng.choice((52, 76, 150)), width=max(1, round((1.5 + 4 * t) * s)))
    glitter(d, sx, sea + 4 * s, h * 0.97, 170, 252, rng, s, 40, 130)

    def rock(x, foot, half, tall, light, dark):
        """A sea stack, bright on the side that faces the sun."""
        top = foot - tall
        a, b = x - half * 0.55, x + half * 0.5
        left = jagged((x - half, foot), (a, top + tall * 0.06), 26 * s, rng, 5)
        right = jagged((b, top), (x + half, foot), 26 * s, rng, 5)
        d.polygon(left + jagged((a, top + tall * 0.06), (b, top), 10 * s, rng, 4) + right, fill=dark)
        d.polygon(left + jagged((a + half * 0.30, top + tall * 0.05), (x - half * 0.45, foot), 24 * s, rng, 5), fill=light)
        for k in range(8):  # foam at the waterline
            cx = x + rng.uniform(-1.15, 1.15) * half
            r = rng.uniform(0.12, 0.3) * half
            d.ellipse((cx - r, foot - 7 * s, cx + r, foot + 8 * s), fill=rng.choice((225, 250)))

    rock(w * 0.53, h * 0.615, 46 * s, 190 * s, 150, 84)
    rock(w * 0.165, h * 0.70, 92 * s, 400 * s, 96, 40)
    rock(w * 0.255, h * 0.735, 48 * s, 170 * s, 100, 44)
    # Headland
    top = ridge([(w * 0.60, h * 0.80), (w * 0.635, h * 0.60), (w * 0.67, h * 0.475), (w * 0.78, h * 0.44), (w * 0.90, h * 0.41), (w * 1.01, h * 0.38)], 20 * s, rng)
    d.polygon(top + [(w * 1.01, h), (w * 0.52, h), (w * 0.56, h * 0.90)], fill=30)
    for k in range(12):  # light catches the cliff
        x, y = w * rng.uniform(0.67, 0.76), h * rng.uniform(0.56, 0.90)
        tip = (x - rng.uniform(10, 40) * s, y + rng.uniform(70, 170) * s)
        d.polygon(jagged((x, y), tip, 12 * s, rng, 3) + [(x + rng.uniform(4, 22) * s, y + 60 * s)], fill=rng.choice((62, 88)))
    for k in range(26):
        x = w * rng.uniform(0.49, 0.62)
        y = h * (0.80 + 0.2 * (0.62 - x / w) / 0.11) + rng.uniform(-10, 26) * s
        r = rng.uniform(16, 60) * s
        d.ellipse((x - r, y - r * 0.24, x + r, y + r * 0.24), fill=rng.choice((205, 235, 252)))
    # Lighthouse
    x, foot, k = w * 0.80, h * 0.445, s
    d.polygon([(x - 48 * k, foot + 20 * k), (x - 30 * k, foot - 330 * k), (x + 30 * k, foot - 330 * k), (x + 48 * k, foot + 20 * k)], fill=226)
    d.polygon([(x + 8 * k, foot + 20 * k), (x + 6 * k, foot - 330 * k), (x + 30 * k, foot - 330 * k), (x + 48 * k, foot + 20 * k)], fill=134)
    for t in (0.18, 0.52):
        a, b = foot + 20 * k - 350 * k * t, foot + 20 * k - 350 * k * (t + 0.17)
        ha, hb = (48 - 18 * t) * k, (48 - 18 * (t + 0.17)) * k
        d.polygon([(x - ha, a), (x - hb, b), (x + hb, b), (x + ha, a)], fill=36)
    d.rectangle((x - 42 * k, foot - 342 * k, x + 42 * k, foot - 328 * k), fill=14)
    d.rectangle((x - 22 * k, foot - 396 * k, x + 22 * k, foot - 342 * k), fill=255, outline=14, width=max(1, round(5 * k)))
    d.polygon([(x - 32 * k, foot - 394 * k), (x, foot - 442 * k), (x + 32 * k, foot - 394 * k)], fill=14)
    hx = x + 150 * k  # keeper's house
    d.rectangle((hx - 70 * k, foot - 78 * k, hx + 70 * k, foot + 14 * k), fill=170)
    d.polygon([(hx - 86 * k, foot - 72 * k), (hx - 52 * k, foot - 130 * k), (hx + 52 * k, foot - 130 * k), (hx + 86 * k, foot - 72 * k)], fill=20)
    for dx in (-40, 16):
        d.rectangle((hx + dx * k, foot - 54 * k, hx + (dx + 26) * k, foot - 22 * k), fill=255, outline=20, width=max(1, round(4 * k)))
    birds(d, ((820, 420, 1.0), (900, 380, 0.8), (960, 450, 0.7)), 36, s)
    yield image, 1000
