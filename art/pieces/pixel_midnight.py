"""New Year's pixel art that follows the clock: where in the world is it about to be midnight?

Shows the next place to reach the new year, a countdown, and its greeting in a
local language. At midnight there are fireworks, then it moves on to the next
place. As a preview or in a playlist, it tours every place instead.

On the real panel, updating a small area fades black in the rows above and below
it. So the picture is black on white, every step gets a clean screen, and only
the last 10 seconds tick in place, in columns that hold nothing else.
"""

import functools
import math
import random
from collections import namedtuple
from datetime import datetime, timedelta, timezone

from PIL import Image, ImageDraw

from art.greetings import greeting
from art.newyear import coming_year, text
from art.pixel import Grid

TITLE = "Midnight around the world"
CELEBRATE = 300  # seconds of fireworks in each place
REDRAW = 2.6  # seconds a clean redraw takes, so each one starts early and lands on time
BLANK, DRAW = 0.45, 0.2  # seconds early that a tick wipes the old number, and draws the new one
FIREWORK = 30  # seconds that each fireworks picture stays up

Place = namedtuple("Place", "offset city country language code reading scene")
# How to say each greeting, for an English speaker. Places without one show their reading.
SAY = {
    "is": "GLETH-ih-lekht neet owr",
    "pt": "feh-LEEZ AH-noo NOH-voo",
    "kl": "oo-kee-oht-tah-mee pihl-loo-ah-reet",
    "es": "feh-LEES AHN-yoh NWEH-voh",
    "haw": "how-OH-lee mah-kah-HEE-kee hoh",
    "sm": "ee-ah mah-noo-EE-ah leh tow-SAHNG-ah FOH-oo",
}
# Offsets are for January 1, so they include summer time in the south.
PLACES = [
    Place(14, "Kiritimati", "Kiribati", "English", "en", "", "beach"),
    Place(13, "Auckland", "New Zealand", "Māori", "mi", "", "harbor"),
    Place(12, "Suva", "Fiji", "Fijian", "fj", "", "beach"),
    Place(11, "Sydney", "Australia", "English", "en", "", "harbor"),
    Place(10, "Port Moresby", "Papua New Guinea", "Tok Pisin", "tpi", "", "beach"),
    Place(9, "Tokyo", "Japan", "Japanese", "ja", "Akemashite omedetō", "pagoda"),
    Place(8, "Beijing", "China", "Mandarin Chinese", "zh", "Xīnnián kuàilè", "wall"),
    Place(7, "Bangkok", "Thailand", "Thai", "th", "Sawatdi pi mai", "spires"),
    Place(6, "Dhaka", "Bangladesh", "Bengali", "bn", "Shubho noboborsho", "river"),
    Place(5.5, "New Delhi", "India", "Hindi", "hi", "Naya saal mubarak ho", "domes"),
    Place(5, "Karachi", "Pakistan", "Urdu", "ur", "Naya saal mubarak", "domes"),
    Place(4, "Dubai", "United Arab Emirates", "Arabic", "ar", "Sana jadida sa'ida", "desert"),
    Place(3, "Nairobi", "Kenya", "Swahili", "sw", "", "savanna"),
    Place(2, "Athens", "Greece", "Greek", "el", "Eftychisméno to Néo Étos", "columns"),
    Place(1, "Paris", "France", "French", "fr", "", "rooftops"),
    Place(0, "Reykjavik", "Iceland", "Icelandic", "is", "", "snow"),
    Place(-1, "Praia", "Cape Verde", "Portuguese", "pt", "", "beach"),
    Place(-2, "Nuuk", "Greenland", "Greenlandic", "kl", "", "snow"),
    Place(-3, "Rio de Janeiro", "Brazil", "Portuguese", "pt", "", "harbor"),
    Place(-4, "San Juan", "Puerto Rico", "Spanish", "es", "", "rooftops"),
    Place(-5, "New York", "United States", "English", "en", "", "newyork"),
    Place(-6, "Mexico City", "Mexico", "Spanish", "es", "", "city"),
    Place(-7, "Denver", "United States", "English", "en", "", "snow"),
    Place(-8, "Los Angeles", "United States", "English", "en", "", "city"),
    Place(-9, "Anchorage", "United States", "English", "en", "", "snow"),
    Place(-10, "Honolulu", "Hawaii, United States", "Hawaiian", "haw", "", "beach"),
    Place(-11, "Pago Pago", "American Samoa", "Samoan", "sm", "", "beach"),
]


def moment(now):
    """Return (place, seconds to its midnight, the new year). Negative means it just happened."""
    for year in (now.year, now.year + 1):
        for place in PLACES:
            midnight = datetime(year, 1, 1, tzinfo=timezone.utc) - timedelta(hours=place.offset)
            left = (midnight - now).total_seconds()
            if left > -CELEBRATE:
                return place, left, year


def window(now, before=300, after=119):
    """Return (seconds until the next countdown should cut in, seconds until it should end).

    It ends just before the next fireworks picture is due, which would only flash by.
    """
    lefts = [(datetime(year, 1, 1, tzinfo=timezone.utc) - timedelta(hours=place.offset) - now).total_seconds()
             for year in (now.year, now.year + 1) for place in PLACES]
    left = min(left for left in lefts if left > -after)
    return left - before, left + after


def countdown(left):
    """Return (words, seconds until they change, whether they tick in place)."""
    if left <= 10 + REDRAW:
        number = max(1, math.ceil(left - BLANK))
        if number >= 10:
            return "10", left - 9 - BLANK, True
        if left > number + DRAW:
            return "", left - number - DRAW, True
        return str(number), left - (number - 1 + BLANK if number > 1 else 0), True
    left -= REDRAW
    if left <= 60:
        tens = max(20, math.ceil(left / 10) * 10)
        return f"{tens // 60}:{tens % 60:02d}", left - (tens - 10), False
    minutes = math.ceil(left / 60)
    hold = left - (minutes - 1) * 60
    if minutes <= 60:
        return f"{minutes}\nMIN", hold, False
    if minutes <= 48 * 60:
        return f"{minutes // 60} H\n{minutes % 60} MIN", hold, False
    return f"{minutes // 1440}\nDAYS", hold, False


def _scene(g, kind, base, rng):
    """Draw a place between the two text panels. base is the ground line."""
    w, c = g.w, g.w // 2

    def windows(x0, y0, x1, y1, chance=0.5):
        for y in range(int(y0), int(y1), 5):
            for x in range(int(x0), int(x1), 4):
                if rng.random() < chance:
                    g.box(x, y, x + 1, y + 1)

    def skyline(low, high, x0=0, x1=None):
        x = x0
        while x < (x1 or w):
            wide, tall = rng.randrange(9, 19), rng.randrange(low, high)
            g.box(x, base - tall, x + wide, base, 0, 255)
            windows(x + 3, base - tall + 4, x + wide - 2, base - 3)
            x += wide

    def palm(x, tall, lean):
        for j in range(tall):
            g.box(x + lean * (j / tall) ** 2, base - j, x + 1 + lean * (j / tall) ** 2, base - j)
        tx, ty = x + lean, base - tall
        for a in (-165, -130, -90, -50, -15):
            r = math.radians(a)
            g.line([(tx, ty), (tx + 9 * math.cos(r), ty + 7 * math.sin(r)), (tx + 15 * math.cos(r), ty + 7 * math.sin(r) + 6)], width=2)

    def water():
        for y in range(base + 3, g.h, 4):
            for x in range((y * 7) % 13, w, 13):
                g.line([(x, y), (x + 5, y)])

    def pine(x, tall):
        for n in range(3):
            y = base - n * tall * 0.27
            g.poly([(x - tall * (0.32 - n * 0.07), y), (x, y - tall * 0.45), (x + tall * (0.32 - n * 0.07), y)], 0, 255)

    if kind == "city":
        skyline(14, 46)
    elif kind == "newyork":
        skyline(12, 32, int(w * 0.24), int(w * 0.66))
        x = int(w * 0.43)  # Empire State Building
        for half, low, high in ((11, 0, 14), (8, 14, 42), (5, 42, 49), (2, 49, 54)):
            g.box(x - half, base - high, x + half, base - low, 0, 255)
        for column in range(x - 6, x + 7, 3):
            g.line([(column, base - 39), (column, base - 3)])
        g.line([(x, base - 54), (x, base - 66)])
        x = int(w * 0.57)  # Chrysler Building
        g.box(x - 7, base - 34, x + 7, base, 0, 255)
        windows(x - 4, base - 30, x + 5, base - 3, 0.8)
        for half, y in ((7, 34), (5, 39), (3, 44)):
            g.draw.pieslice((x - half, base - y - half, x + half, base - y + half), 180, 360, fill=255)
        g.line([(x, base - 46), (x, base - 58)])
        x = int(w * 0.11)  # Statue of Liberty
        g.box(x - 13, base - 4, x + 13, base)
        g.poly([(x - 8, base - 4), (x - 6, base - 18), (x + 6, base - 18), (x + 8, base - 4)], 0, 255)
        g.poly([(x - 5, base - 18), (x - 3, base - 37), (x + 3, base - 37), (x + 6, base - 18)])
        g.disc(x, base - 41, 2)
        for dx, dy in ((-5, -45), (-2, -47), (2, -47), (5, -45)):  # crown
            g.line([(x, base - 42), (x + dx, base + dy)])
        g.line([(x - 3, base - 36), (x - 8, base - 50)], width=2)  # the raised arm and torch
        g.box(x - 10, base - 52, x - 6, base - 51)
        g.poly([(x - 10, base - 53), (x - 8, base - 58), (x - 6, base - 53)])
        g.box(x + 3, base - 33, x + 7, base - 27)  # tablet
        deck, towers = base - 11, (int(w * 0.75), int(w * 0.93))  # Brooklyn Bridge
        g.box(w * 0.67, deck, w, deck + 1)
        span = towers[1] - towers[0]
        for column in range(int(w * 0.67), w):
            near = min((column - t) % span for t in towers) if towers[0] <= column <= towers[1] else min(abs(column - t) for t in towers)
            sag = 1 - abs(near / span - 0.5) * 2 if towers[0] <= column <= towers[1] else min(1, near / span * 1.6)
            y = base - 37 + 24 * math.sin(sag * math.pi / 2)
            g.dot(column, y)
            if column % 4 == 0:
                g.line([(column, y), (column, deck)])
        for t in towers:
            g.box(t - 5, base - 40, t + 5, base + 2, 0, 255)
            g.box(t - 6, base - 42, t + 6, base - 39)
            for dx in (-3, 1):
                g.box(t + dx, base - 31, t + dx + 2, base - 14)
        water()
    elif kind == "harbor":
        for x in range(w):
            g.line([(x, base - 12 - 10 * abs(math.sin(x / 33)) - 14 * math.exp(-((x - w * 0.8) / 13) ** 2)), (x, base)], 0)
            g.dot(x, base - 12 - 10 * abs(math.sin(x / 33)) - 14 * math.exp(-((x - w * 0.8) / 13) ** 2))
        skyline(8, 28, 0, int(w * 0.36))
        for x, k in ((0.50, 1.0), (0.64, 0.7), (0.90, 0.85)):  # sailboats
            x = x * w
            g.poly([(x, base - 24 * k), (x, base - 5), (x - 11 * k, base - 5)])
            g.poly([(x + 2, base - 19 * k), (x + 2, base - 5), (x + 9 * k, base - 5)], 0, 255)
            g.poly([(x - 13 * k, base - 3), (x + 12 * k, base - 3), (x + 8 * k, base + 2), (x - 9 * k, base + 2)], 255)
        water()
    elif kind == "beach":
        g.poly([(w * 0.62, base), (w * 0.76, base - 17), (w * 0.83, base - 13), (w * 0.91, base - 21), (w * 1.02, base)], 0, 255)
        for x, tall, lean in ((0.10, 34, 9), (0.17, 25, -8), (0.40, 38, 11), (0.55, 24, 7)):
            palm(int(x * w), tall, lean)
        hx = int(w * 0.28)  # beach hut
        g.poly([(hx - 14, base - 12), (hx, base - 24), (hx + 14, base - 12)])
        g.box(hx - 10, base - 12, hx + 10, base, 0, 255)
        g.box(hx - 3, base - 8, hx + 3, base)
        water()
    elif kind == "pagoda":
        g.poly([(w * 0.55, base), (w * 0.77, base - 40), (w * 0.82, base - 40), (w * 1.04, base)], 0, 255)
        g.poly([(w * 0.71, base - 29), (w * 0.77, base - 40), (w * 0.82, base - 40), (w * 0.88, base - 29), (w * 0.83, base - 32), (w * 0.79, base - 27), (w * 0.75, base - 32)])
        px = int(w * 0.27)
        for n in range(4):
            y, half = base - n * 11, 19 - n * 3
            g.box(px - half + 5, y - 7, px + half - 5, y, 0, 255)
            windows(px - half + 8, y - 5, px + half - 7, y - 2, 0.9)
            g.poly([(px - half - 4, y - 7), (px - half + 3, y - 11), (px + half - 3, y - 11), (px + half + 4, y - 7)])
        g.line([(px, base - 44), (px, base - 53)], width=2)
        for x in (0.08, 0.44, 0.50):
            x = int(x * w)
            g.line([(x, base), (x + 2, base - 10), (x - 1, base - 16)], width=2)
            for dx, dy in ((-6, -17), (1, -21), (7, -16)):
                g.disc(x + dx, base + dy, 4, 0, 255)
    elif kind == "wall":  # a long wall with watchtowers over the hills
        def ridge(x):
            return base - 17 - 9 * math.sin(x / 19) - 5 * math.sin(x / 8 + 1)

        g.poly([(0, base), (w * 0.2, base - 40), (w * 0.42, base - 22), (w * 0.68, base - 46), (w, base - 14), (w, base)], 0, 255)
        g.poly([(0, base)] + [(x, ridge(x)) for x in range(w)] + [(w, base)], 0)
        for x in range(w):
            y = ridge(x)
            g.line([(x, y - (3 if x % 6 < 3 else 0)), (x, y + 5)])
        for x in (0.12, 0.40, 0.66, 0.92):
            x = int(x * w)
            y = ridge(x)
            g.box(x - 8, y - 13, x + 8, y + 7, 0, 255)
            for dx in (-8, -2, 4):
                g.box(x + dx, y - 16, x + dx + 3, y - 13)
            for dx in (-5, 3):
                g.box(x + dx, y - 8, x + dx + 2, y - 4)
        for _ in range(26):  # bushes on the slope
            x = rng.randrange(w)
            low = int(ridge(x)) + 12
            if low < base - 2:
                y = rng.randrange(low, base - 1)
                g.line([(x, y), (x + 3, y)])
    elif kind == "spires":
        for x, tall, half in ((0.18, 32, 13), (0.34, 46, 17), (0.50, 34, 13), (0.72, 38, 15), (0.88, 27, 11)):
            x = int(x * w)
            for n in range(4):
                k = 1 - n * 0.23
                g.box(x - half * k, base - n * 4 - 4, x + half * k, base - n * 4, 0, 255)
            g.poly([(x - half * 0.42, base - 16), (x - 2, base - tall * 0.7), (x, base - tall - 6), (x + 2, base - tall * 0.7), (x + half * 0.42, base - 16)])
        water()
    elif kind == "river":
        for x in range(0, w, 7):  # reeds and trees on the far bank
            g.disc(x, base - 7 - (x * 5) % 6, 5, 0, 255)
        g.box(0, base - 4, w, base, 0)
        for x, k in ((0.22, 1.0), (0.52, 1.25), (0.82, 0.9)):  # boats with curved hulls
            x = x * w
            g.poly([(x - 25 * k, base - 5 * k), (x - 14 * k, base + 1), (x + 14 * k, base + 1), (x + 25 * k, base - 7 * k), (x + 15 * k, base + 7 * k), (x - 15 * k, base + 7 * k)])
            g.draw.chord((x - 12 * k, base - 9 * k, x + 8 * k, base + 9 * k), 180, 360, fill=0, outline=255)
            g.line([(x + 11 * k, base), (x + 11 * k, base - 32 * k)])
            g.poly([(x + 12 * k, base - 31 * k), (x + 12 * k, base - 8 * k), (x + 25 * k, base - 12 * k)], 0, 255)
        water()
    elif kind == "domes":
        for side in (-1, 1):
            for x, tall in ((66, 38), (43, 30)):
                x = c + side * x
                g.box(x - 3, base - tall, x + 3, base, 0, 255)
                for y in range(base - tall + 6, base, 9):
                    g.line([(x - 5, y), (x + 5, y)])
                g.disc(x, base - tall - 3, 4)
                g.line([(x, base - tall - 6), (x, base - tall - 11)])
        g.box(c - 32, base - 19, c + 32, base, 0, 255)
        g.disc(c, base - 30, 13)
        g.poly([(c - 6, base - 40), (c, base - 50), (c + 6, base - 40)])
        g.box(c - 10, base - 22, c + 10, base - 19)
        for x in (-20, 20):
            g.disc(c + x, base - 23, 6, 0, 255)
            g.box(c + x - 7, base - 18, c + x + 7, base - 17, 0)
        for x, half in ((0, 7), (-22, 5), (22, 5)):
            g.draw.pieslice((c + x - half, base - 15, c + x + half, base - 15 + 2 * half), 180, 360, fill=255)
            g.box(c + x - half, base - 15 + half, c + x + half, base)
    elif kind == "desert":
        skyline(10, 34, int(w * 0.30), int(w * 0.74))
        g.poly([(c + 1, base), (c + 4, base - 38), (c + 8, base - 56), (c + 12, base - 38), (c + 15, base)], 0, 255)
        for y in range(base - 36, base, 4):
            g.line([(c + 6, y), (c + 10, y)])
        for x0, tall in ((-10, 13), (w * 0.66, 17)):
            g.poly([(x0, base), (x0 + 38, base - tall), (x0 + 80, base)], 0, 255)
            g.poly([(x0 + 38, base - tall), (x0 + 80, base), (x0 + 46, base)])
    elif kind == "savanna":
        for x, k in ((0.16, 1.2), (0.83, 1.0), (0.60, 0.6)):  # flat-topped trees
            x = int(x * w)
            g.line([(x, base), (x + 2 * k, base - 14 * k), (x - 9 * k, base - 25 * k)], width=2)
            g.line([(x + 2 * k, base - 14 * k), (x + 11 * k, base - 25 * k)], width=2)
            g.draw.ellipse((x - 25 * k, base - 33 * k, x + 25 * k, base - 23 * k), fill=255)
        for x, k, way in ((0.36, 1.0, 1), (0.47, 0.75, 1)):  # giraffes
            x = int(x * w)
            for leg in (-7, -4, 4, 7):
                g.line([(x + leg * k, base - 14 * k), (x + leg * k, base)], width=1)
            g.box(x - 8 * k, base - 20 * k, x + 8 * k, base - 13 * k)
            g.line([(x + 7 * k * way, base - 18 * k), (x + 14 * k * way, base - 39 * k)], width=3)
            g.box(x + 13 * k * way, base - 42 * k, x + 20 * k * way, base - 39 * k)
            g.dot(x + 14 * k * way, base - 44 * k)
            for dx, dy in ((-5, -18), (0, -16), (4, -18), (-2, -19)):
                g.dot(x + dx * k, base + dy * k, 0)
    elif kind == "columns":
        g.poly([(0, base), (w * 0.12, base - 9), (w * 0.88, base - 9), (w, base)], 0, 255)
        foot = base - 9
        g.box(c - 46, foot - 3, c + 46, foot)
        for k in range(8):
            x = c - 42 + k * 12
            g.box(x - 2, foot - 27, x + 2, foot - 3)
            g.line([(x, foot - 25), (x, foot - 5)], 0)
        g.box(c - 47, foot - 32, c + 47, foot - 28)
        g.poly([(c - 48, foot - 34), (c, foot - 47), (c + 48, foot - 34)], 0, 255)
        for x in (0.09, 0.15, 0.86, 0.93):
            g.draw.ellipse((x * w - 3, base - 30, x * w + 3, base - 4), fill=0, outline=255)
    elif kind == "rooftops":
        x = -4
        while x < w:  # tall houses with steep roofs and dormers
            wide, tall = rng.randrange(20, 29), rng.randrange(17, 27)
            g.box(x, base - tall, x + wide, base, 0, 255)
            windows(x + 4, base - tall + 4, x + wide - 3, base - 3, 0.75)
            g.poly([(x, base - tall), (x + 4, base - tall - 11), (x + wide - 4, base - tall - 11), (x + wide, base - tall)])
            g.box(x + wide // 2 - 2, base - tall - 8, x + wide // 2 + 2, base - tall - 3, 0)
            g.box(x + wide - 9, base - tall - 17, x + wide - 6, base - tall - 11, 0, 255)
            x += wide
    elif kind == "snow":
        for x0, half, tall in ((0.20, 48, 33), (0.80, 56, 41), (0.50, 50, 27)):
            x0 = x0 * w
            g.poly([(x0 - half, base), (x0, base - tall), (x0 + half, base)], 0, 255)
            g.poly([(x0 - half * 0.32, base - tall * 0.68), (x0, base - tall), (x0 + half * 0.32, base - tall * 0.68), (x0 + half * 0.12, base - tall * 0.76), (x0, base - tall * 0.6), (x0 - half * 0.14, base - tall * 0.76)])
        g.box(0, base, w, g.h)
        for x, tall in ((0.07, 22), (0.34, 17), (0.67, 19), (0.94, 25)):
            pine(int(x * w), tall)
        for k in range(4):
            x = c - 30 + k * 16
            g.box(x, base - 8, x + 11, base, 0, 255)
            g.poly([(x - 2, base - 8), (x + 5, base - 14), (x + 13, base - 8)])
            g.box(x + 4, base - 5, x + 7, base - 2)
    g.line([(0, base), (w, base)])


def _fireworks(g, top, base, tick):
    """Draw one moment of fireworks, with every burst open. Each tick is a new picture."""
    for k in range(6):
        rng = random.Random(k * 101 + tick)
        x, y = g.w * (k + 0.5) / 6 + rng.uniform(-9, 9), top + rng.uniform(13, 27)
        r = (11, 17, 14, 9)[(tick + k) % 4]
        for n in range(12):
            c, z = math.cos(n * math.tau / 12), math.sin(n * math.tau / 12)
            g.line([(x + r * 0.45 * c, y + r * 0.45 * z), (x + r * c, y + r * z)], width=2 if k % 2 else 1)
            if r > 10:
                g.box(x + r * 1.25 * c, y + r * 1.25 * z, x + r * 1.25 * c + 1, y + r * 1.25 * z + 1)


def _fitted(d, x, y, words, size, room):
    lines = words.split("\n")
    text(d, x, y, words, min(size, room / max(map(len, lines)) / 0.56), edge_width=size * 0.02)


def _picture(width, height, place, left, year, tick, here=None):
    s = min(width / 1872, height / 1404)
    image, edge = _beside_clock(width, height, place, left > 0, tick, here)
    image = image.copy()
    words, _, ticking = countdown(left) if left > 0 else (str(year), 0, False)
    if words:
        _fitted(ImageDraw.Draw(image), edge / 2, height * 0.5, words, (480 if ticking else 250) * s, edge * 0.86)
    return image.point(lambda v: 0 if v > 127 else 255).convert("1")


@functools.lru_cache(maxsize=1)
def _beside_clock(width, height, place, before, tick, here):
    """Draw everything but the clock, in white on black. Kept, so that ticks are quick."""
    s = min(width / 1872, height / 1404)
    image = Image.new("L", (width, height), 0)
    d = ImageDraw.Draw(image)
    edge = round(width * 0.31)  # the clock has the left side to itself
    room = width - edge
    middle = edge + room / 2

    grid = Grid(room, height)
    base, rows = int(grid.h * 0.33), int(grid.h * 0.37)
    rng = random.Random(place.city)
    for _ in range(40):
        grid.dot(rng.randrange(grid.w), rng.randrange(base))
    if not before:
        _fireworks(grid, 0, base, tick)
    _scene(grid, place.scene, base, rng)
    high = round(height * 0.235)
    image.paste(grid.frame().convert("L").crop((0, 0, room, rows * grid.size)), (edge, high))
    d.line((edge, high + rows * grid.size, width, high + rows * grid.size), fill=255, width=max(1, round(6 * s)))

    fitted = functools.partial(_fitted, d)
    sign = f"UTC{place.offset:+g}".replace(".5", ":30")
    clock = f"   {here} here" if here else ""
    fitted(middle, height * 0.045, f"{'NEXT MIDNIGHT' if before else 'MIDNIGHT NOW'}   {sign}{clock}", 50 * s, room * 0.94)
    fitted(middle, height * 0.110, place.city, 110 * s, room * 0.94)
    fitted(middle, height * 0.185, place.country, 74 * s, room * 0.94)

    words = greeting(place.code)
    say = SAY.get(place.code) or place.reading
    zoom = min(room * 0.92 / words.width, height * 0.125 / words.height)
    if zoom >= 1:
        zoom = int(zoom * 2) / 2  # keeps the pixels close to even
    words = words.resize((max(1, round(words.width * zoom)), max(1, round(words.height * zoom))),
                         Image.Resampling.NEAREST if zoom >= 1 else Image.Resampling.BOX)
    image.paste(words, (round(middle - words.width / 2), round(height * 0.715 - words.height / 2)))
    if say:
        fitted(middle, height * 0.825, say, 64 * s, room * 0.94)
    fitted(middle, height * 0.915, f"Happy New Year in {place.language}", 64 * s, room * 0.94)
    return image, edge


def live(width, height, now):
    """Return (image, seconds until the next one, scene name) for this moment."""
    place, left, year = moment(now)
    here = (now + timedelta(seconds=left)).astimezone().strftime("%I:%M %p").lstrip("0")
    if left > 0:
        words, hold, ticking = countdown(left)
        step = "last 10 seconds" if ticking else words.replace("\n", " ")
        return _picture(width, height, place, left, year, 0, here), hold, f"{place.city} countdown, {step}"
    step = int(-left / FIREWORK)
    return (_picture(width, height, place, left, year, step, here), (step + 1) * FIREWORK + left,
            f"{place.city} new year, picture {step + 1}")


def render(width, height):
    """A tour of every place, for previews and playlists."""
    year = coming_year()
    for place in PLACES:
        for tick in (4, 5, 6):
            yield _picture(width, height, place, -1, year, tick), 700
        yield _picture(width, height, place, 3, year, 0), 1200
