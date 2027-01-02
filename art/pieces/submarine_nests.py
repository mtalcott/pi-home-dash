"""Zoom forever into a porthole, where there is always another submarine."""
import math

from art.draw import canvas, disc, place, smooth

TITLE = "Submarine nests"
FRAMES = 40
RATIO = 0.15  # size of each submarine compared with the one around it


def submarine(d, x, y, s, ink, water):
    hull = smooth([(-640, 0), (-560, -170), (-300, -255), (100, -262), (420, -200), (650, -60),
                   (650, 60), (420, 200), (100, 262), (-300, 255), (-560, 170)])
    d.polygon(place([(600, -40), (800, -190), (850, -150), (770, 0), (850, 150), (800, 190), (600, 40)], x, y, s), fill=ink)
    d.polygon(place([(-190, -240), (-150, -420), (150, -420), (210, -240)], x, y, s), fill=ink)
    d.line(place([(40, -410), (40, -560), (-70, -560)], x, y, s), fill=ink, width=max(1, round(38 * s)), joint="curve")
    d.polygon(place(hull, x, y, s), fill=ink)
    for px in (-400, 330):
        disc(d, x + px * s, y - 20 * s, 72 * s, fill=water)
        disc(d, x + px * s, y - 20 * s, 48 * s, fill=ink)
    d.line(place([(-560, 120), (560, 120)], x, y, s), fill=water, width=max(1, round(9 * s)))
    for k in range(-520, 540, 80):
        disc(d, x + k * s, y + 158 * s, 9 * s, fill=water)
    disc(d, x, y, 200 * s, fill=water)
    disc(d, x, y, 165 * s, fill=ink)  # the next submarine swims in this color


def render(width, height):
    size = min(width / 1872, height / 1404)
    x, y = width / 2, height * 0.54
    for f in range(FRAMES):
        t = 2 * f / FRAMES  # two levels, so black and white swap back
        image, d = canvas(width, height, 255)
        for level in range(-1, 8):
            s = size * RATIO ** (level - t)
            if s * 850 < 1:
                break
            ink, water = (0, 255) if level % 2 == 0 else (255, 0)
            if s * 165 > math.hypot(width, height) * 0.6:  # already inside this porthole
                d.rectangle((0, 0, width, height), fill=ink)
                continue
            submarine(d, x, y, s, ink, water)
            for k, (bx, by, r) in enumerate(((760, -330, 34), (830, -470, 24), (740, -590, 17))):
                disc(d, x + bx * s, y + by * s, r * s, outline=ink, width=max(1, round(8 * s)))
        yield image, 200
