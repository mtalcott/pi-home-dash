"""New Year's: fireworks over a harbor city, with the new year in lights."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, polar, stars
from art.newyear import coming_year, text

TITLE = "Midnight fireworks"
STILL = 4
FRAMES = 60


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(27)
    shore = height * 0.79
    base, d = canvas(width, height)
    stars(d, width, shore * 0.8, 70, rng, s)
    front, fd = canvas(width, height)
    solid, sd = canvas(width, height)  # buildings hide what is behind them
    x = -20 * s
    while x < width:
        wide = rng.uniform(70, 150) * s
        top = shore - rng.uniform(70, 300) * s
        fd.rectangle((x, top, x + wide, shore), fill=0, outline=255, width=max(1, round(4 * s)))
        sd.rectangle((x, top, x + wide, shore), fill=255)
        if rng.random() < 0.3:
            sd.line((x + wide / 2, top, x + wide / 2, top - 70 * s), fill=255, width=max(1, round(4 * s)))
            fd.line((x + wide / 2, top, x + wide / 2, top - 70 * s), fill=255, width=max(1, round(4 * s)))
        y = top + 20 * s
        while y < shore - 18 * s:
            q = x + 16 * s
            while q < x + wide - 18 * s:
                if rng.random() < 0.5:
                    fd.rectangle((q, y, q + 9 * s, y + 12 * s), fill=255)
                q += 24 * s
            y += 28 * s
        x += wide
    fd.line((0, shore, width, shore), fill=255, width=max(1, round(6 * s)))

    # (start frame, x, y, size, arms, style)
    shells = [(3, .20, .24, 300, 22, 0), (12, .78, .20, 330, 26, 1), (22, .50, .16, 250, 18, 2),
              (30, .13, .40, 210, 16, 1), (36, .88, .42, 230, 18, 0), (44, .34, .20, 280, 24, 2), (52, .66, .27, 300, 20, 0)]

    for i in range(FRAMES):
        f = (i + 40) % FRAMES
        image = base.copy()
        d = ImageDraw.Draw(image)
        for start, px, py, size, arms, style in shells:
            age = (f - start) % FRAMES
            cx, cy = px * width, py * height
            if age < 5:  # rising
                y = shore - (shore - cy) * (age + 1) / 6
                d.line((cx, y, cx, y + 90 * s), fill=255, width=max(2, round(6 * s)))
            elif age < 23:
                t = (age - 5) / 17
                reach = size * s * (1 - (1 - t) ** 3)
                drop = 110 * s * t * t
                tail = reach * (0.45 + 0.5 * t)
                for ring in range(1 if style == 0 else 2):
                    k = 1 - 0.42 * ring
                    for n in range(arms):
                        a = (n + ring / 2) * 360 / arms
                        x1, y1 = polar(cx, cy, reach * k, a)
                        x0, y0 = polar(cx, cy, tail * k, a)
                        if style == 2 or t > 0.75:  # sparks
                            r = (9 * (1 - t) + 2) * s
                            disc(d, x1, y1 + drop, r, fill=255)
                            disc(d, (x0 + x1) / 2, (y0 + y1) / 2 + drop * 0.7, r * 0.7, fill=255)
                        else:
                            d.line((x0, y0 + drop * 0.6, x1, y1 + drop), fill=255, width=max(1, round((9 - 7 * t) * s)))
                            disc(d, x1, y1 + drop, 7 * s, fill=255)
                if age == 5:
                    disc(d, cx, cy, 45 * s, fill=255)
        text(d, width / 2, height * 0.43, str(coming_year()), 330 * s, 255, 0, 16 * s)
        # Skyline, then its reflection broken into ripples
        image.paste(front, (0, 0), solid)
        d.line((0, shore, width, shore), fill=255, width=max(1, round(6 * s)))
        above = image.crop((0, 0, width, round(shore)))
        d.rectangle((0, shore + 3 * s, width, height), fill=0)
        flipped = above.transpose(1).resize((width, max(1, round(above.height * 0.55))))
        step = max(4, round(13 * s))
        for y in range(round(shore + 8 * s), height, step):
            row = y - round(shore)
            shift = round(10 * s * math.sin(row * 0.09 + f * math.tau / 15))
            strip = flipped.crop((0, row, width, row + max(2, step // 2)))
            image.paste(strip, (shift, y))
        yield image.point(lambda v: 255 if v > 127 else 0).convert("1"), 160
