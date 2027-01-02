"""A gnome on a hill eats the moon. The bites become stars, and the moon grows back."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar, smooth, stars

TITLE = "Moon cookie"
STILL = 10


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(21)
    base, d = canvas(width, height)
    stars(d, width, height * 0.6, 80, rng, s)
    # Carved hill
    def hill(x):
        return height * 0.80 + ((x - width * 0.42) / width) ** 2 * height * 0.62
    d.polygon([(x, hill(x)) for x in range(0, width + 9, 8)] + [(width, height), (0, height)], fill=0)
    d.line([(x, hill(x)) for x in range(0, width + 9, 8)], fill=255, width=round(8 * s))
    for _ in range(520):
        x = rng.uniform(0, width)
        y = rng.uniform(hill(x) + 22 * s, height + 20)
        lean = rng.uniform(-9, 9) * s
        d.line((x, y, x + lean, y - rng.uniform(18, 46) * s), fill=255, width=round(5 * s))
    gx, gy = width * 0.36, hill(width * 0.36)
    mx, my, mr = width * 0.63, height * 0.40, 330 * s
    chips = [polar(0, 0, rng.uniform(0.15, 0.82) * mr, a) for a in range(0, 360, 27)]
    bites = [polar(mx, my, mr * k, a) for a, k in ((172, .98), (196, .95), (152, .93), (180, .70), (208, .68), (158, .62), (186, .42))]
    steps = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7]

    def draw(eaten, chew, f, regrow=None):
        image = base.copy()
        d = ImageDraw.Draw(image)
        disc(d, mx, my, mr, fill=255)
        for i, (x, y) in enumerate(chips):
            disc(d, mx + x, my + y, (17 + 9 * (i % 3)) * s, fill=0)
        for i in range(0, 360, 12):
            x, y = polar(mx, my, mr * 0.93, i)
            disc(d, x, y, 5 * s, fill=0)
        size = 1 if regrow is None else 1 - regrow
        for x, y in bites[:eaten]:
            for a in range(0, 360, 60):
                bx, by = polar(x, y, 50 * s * size, a)
                disc(d, bx, by, 62 * s * size, fill=0)
        if chew and eaten:
            for k in range(6):
                a = -150 + k * 24
                x, y = polar(bites[eaten - 1][0] - 40 * s, bites[eaten - 1][1] - 40 * s, (90 + 34 * (k % 3)) * s, a)
                star = [polar(x, y, (24 if j % 2 == 0 else 9) * s, j * 45 + f * 15) for j in range(8)]
                d.polygon(star, fill=255)
        # Gnome, facing the moon
        w = round(7 * s)
        for foot in (-55, 45):
            fx = gx + foot * s
            d.ellipse((fx - 52 * s, gy - 42 * s, fx + 72 * s, gy + 14 * s), fill=0, outline=255, width=w)
        coat = smooth([(-120, -20), (-125, -160), (-75, -290), (75, -290), (125, -160), (120, -20)])
        d.polygon(place(coat, gx, gy, s), fill=0, outline=255, width=w)
        for k in range(3):
            disc(d, gx - 66 * s, gy - (70 + k * 60) * s, 10 * s, fill=255)
        reach = 0 if chew else 1
        arm = [(60, -205), (185, -250 - 18 * reach), (285 + 10 * reach, -330 - 22 * reach)]
        d.line(place(arm, gx, gy, s), fill=255, width=round(66 * s), joint="curve")
        d.line(place(arm, gx, gy, s), fill=0, width=round(50 * s), joint="curve")
        hand = place([arm[-1]], gx, gy, s)[0]
        disc(d, *hand, 38 * s, fill=255)
        jaw = 14 if chew else 0
        sway = 10 * math.sin(f * 0.9)
        disc(d, gx, gy - 360 * s, 95 * s, fill=0, outline=255, width=w)
        beard = smooth([(-92, -365), (-80, -250), (-10 + sway, -110 + jaw), (85, -240 + jaw), (98, -355), (20, -318 + jaw)])
        d.polygon(place(beard, gx, gy, s), fill=255)
        for k in range(-2, 3):
            d.line(place([(k * 30, -290), (k * 17 + sway * 0.7, -180 + jaw)], gx, gy, s), fill=0, width=round(5 * s))
        disc(d, gx + 52 * s, gy - 352 * s, 34 * s, fill=255, outline=0, width=w)
        disc(d, gx + 20 * s, gy - 392 * s, 10 * s, fill=255)
        disc(d, gx + 74 * s, gy - 394 * s, 10 * s, fill=255)
        hat = smooth([(-125, -405), (-60, -520), (-90, -690), (-175, -735), (-25, -730), (60, -560), (128, -410), (0, -432)])
        d.polygon(place(hat, gx, gy, s), fill=0, outline=255, width=w)
        for k in range(4):
            y = -455 - k * 48
            d.line(place([(-88 + k * 14, y), (88 - k * 18, y - 6)], gx, gy, s), fill=255, width=round(6 * s))
        return image

    # Start two bites in, which makes the best still picture.
    order = [(e, i % 2 == 0 and e > 0, None) for i, e in enumerate(steps)]
    order += [(7, False, k / 7) for k in range(1, 8)]
    order = order[5:] + order[:5]
    for f, (eaten, chew, regrow) in enumerate(order):
        yield draw(eaten, chew, f, regrow), 320
