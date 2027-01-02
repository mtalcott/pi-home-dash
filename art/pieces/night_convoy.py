"""Original spacecraft drift past a ringed planet, one group at a time."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, smooth, stars

TITLE = "Night convoy"
STILL = 30


def liner(d, x, y, s, t):
    """A long whale-shaped passenger ship with rows of lit windows."""
    hull = smooth([(-620, -10), (-500, -95), (-200, -140), (180, -125), (430, -70), (560, -20),
                   (500, 45), (250, 95), (-150, 120), (-480, 70)])
    for tail in ([(520, -20), (700, -150), (650, -10)], [(520, 0), (690, 120), (640, -5)]):
        d.polygon(place(tail, x, y, s), fill=0, outline=255, width=max(1, round(5 * s)))
    d.polygon(place(hull, x, y, s), fill=0, outline=255, width=max(1, round(6 * s)))
    for k in range(5):
        yy = 45 + k * 13
        ends = 440 - k * 55
        d.line(place([(-ends, yy), (ends - 90, yy)], x, y, s), fill=255, width=max(1, round(3 * s)))
    for row, (yy, first, last) in enumerate(((-75, -330, 330), (-35, -450, 420), (5, -500, 440))):
        for i, xx in enumerate(range(first, last, 44)):
            lit = (i * 7 + row * 5) % 6 != t // 5 % 6
            px, py = place([(xx, yy)], x, y, s)[0]
            r = 11 * s
            if lit:
                d.rounded_rectangle((px - r, py - r, px + r, py + r), r / 2, fill=255)
    fin = [(-120, -132), (-20, -250), (90, -240), (70, -132)]
    d.polygon(place(fin, x, y, s), fill=0, outline=255, width=max(1, round(5 * s)))


def kettle(d, x, y, s, t):
    """A round tug that puffs steam rings from its spout."""
    w = max(1, round(7 * s))
    for k in range(4):
        age = (t + k * 3) % 12
        px, py = place([(-230 - age * 26, -60 - age * 5)], x, y, s)[0]
        disc(d, px, py, (12 + age * 4) * s, outline=255, width=max(1, round((6 - age * 0.4) * s)))
    d.polygon(place([(-90, 40), (-215, -75), (-185, -95), (-80, -40)], x, y, s), fill=0, outline=255, width=w)
    hx, hy = place([(150, 0)], x, y, s)[0]
    d.ellipse((hx - 80 * s, hy - 75 * s, hx + 80 * s, hy + 75 * s), outline=255, width=round(16 * s))
    disc(d, x, y, 140 * s, fill=0, outline=255, width=w)
    d.line(place([(-120, 55), (120, 55)], x, y, s), fill=255, width=w)
    d.chord((x - 85 * s, y - 175 * s, x + 85 * s, y - 80 * s), 180, 360, fill=255)
    disc(d, x, y - 185 * s, 14 * s, fill=255)
    for px in (-60, 20):
        disc(d, x + px * s + 20 * s, y - 25 * s, 27 * s, fill=255)
        disc(d, x + px * s + 28 * s, y - 25 * s, 11 * s, fill=0)


def seed(d, x, y, s, t):
    """A little scout shaped like a maple seed, with one spinning wing."""
    squash = math.cos(t * 1.9)
    wing = smooth([(0, 0), (-60, -75 * squash), (-170, -95 * squash), (-190, -45 * squash), (-90, -8 * squash)])
    d.polygon(place(wing, x, y, s), fill=0, outline=255, width=max(1, round(5 * s)))
    d.line(place([(0, 0), (-165, -72 * squash)], x, y, s), fill=255, width=max(1, round(3 * s)))
    disc(d, x, y, 30 * s, fill=255)
    disc(d, x + 9 * s, y, 11 * s, fill=0)


def lanterns(d, x, y, s, t):
    """A freighter made of glowing round cargo pods on a swaying cable."""
    centers = [(x + (i * 215 - 430) * s, y + math.sin(t * 0.55 - i * 0.9) * 34 * s) for i in range(5)]
    d.line(centers, fill=255, width=max(1, round(9 * s)))
    for i, (px, py) in enumerate(centers):
        r = (92 if i < 4 else 70) * s
        disc(d, px, py, r, fill=0, outline=255, width=max(1, round(6 * s)))
        if i == 4:
            d.chord((px - r * .7, py - r * .7, px + r * .7, py + r * .7), -70, 70, fill=255)
            continue
        for k in (0.75, 0.35):
            d.ellipse((px - r * k, py - r, px + r * k, py + r), outline=255, width=max(1, round(4 * s)))
        disc(d, px, py, r * (0.24 if (t + i) % 4 else 0.16), fill=255)
        d.rectangle((px - 26 * s, py - r - 14 * s, px + 26 * s, py - r + 6 * s), fill=255)
        d.rectangle((px - 26 * s, py + r - 6 * s, px + 26 * s, py + r + 14 * s), fill=255)


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(7)
    base, d = canvas(width, height)
    stars(d, width, height, 260, rng, s)
    # Ringed planet, shaded by thin lines
    px, py, r = width * 0.80, height * 0.84, 250 * s
    ring = [polar(0, 0, 1, a) for a in range(0, 361, 4)]
    for k in (1.75, 1.62, 1.5):
        d.line(place([(a * r * k, b * r * k * 0.24) for a, b in ring], px, py, 1, -14), fill=255, width=round(5 * s))
    disc(d, px, py, r, fill=0, outline=255, width=round(5 * s))
    for k in range(-12, 13):
        yy = k / 13
        half = math.sqrt(1 - yy * yy)
        start = -half + (half * 2) * (0.35 + 0.22 * math.sin(k * 1.3))
        d.line(place([(start * r, yy * r), (half * r, yy * r)], px, py, 1, -14), fill=255, width=round((3 + (k % 3)) * s))
    front = [polar(0, 0, 1, a) for a in range(0, 181, 4)]
    for k in (1.75, 1.62, 1.5):
        d.line(place([(a * r * k, b * r * k * 0.24) for a, b in front], px, py, 1, -14), fill=0, width=round(15 * s))
        d.line(place([(a * r * k, b * r * k * 0.24) for a, b in front], px, py, 1, -14), fill=255, width=round(5 * s))

    acts = ((liner, 34, -1), (kettle, 26, 1), (lanterns, 30, -1))
    t = 0
    frames = []
    for draw_ship, count, heading in acts:
        reach = {liner: 760, kettle: 260, lanterns: 620}[draw_ship] * s
        for i in range(count):
            u = i / (count - 1)
            x = -reach + (width + 2 * reach) * u
            if draw_ship is kettle:  # its scouts trail far behind, so nothing leads
                x = -260 * s + (width + 1190 * s) * u
            if heading < 0:
                x = width - x
            image = base.copy()
            d = ImageDraw.Draw(image)
            y = height * 0.36 + math.sin(t * 0.35) * 12 * s
            draw_ship(d, x, y, s, t)
            if draw_ship is kettle:
                for k, (dx, dy) in enumerate(((-560, -190), (-700, 20), (-540, 210))):
                    seed(d, x + dx * s, y + (dy + 26 * math.sin(t * 0.8 + k * 2)) * s, s, t + k)
            frames.append(image)
            t += 1
    # Begin with the liner in mid-screen, which is also the resting picture.
    middle = 17
    for image in frames[middle:] + frames[:middle]:
        yield image, 180
