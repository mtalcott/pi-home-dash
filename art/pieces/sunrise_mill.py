"""An Art Deco sunrise behind a windmill, with a moth hidden in the sky. Best with --gray."""
import math

from art.draw import canvas, disc, place, polar, smooth

TITLE = "Sunrise mill"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    image, d = canvas(width, height, 235)
    cx, cy = width * 0.5, height * 0.56
    rays = 36
    reach = math.hypot(width, height)
    bands = [reach * k for k in (1, .80, .66, .55, .45, .36, .28, .21, .15)]
    for b, r in enumerate(bands):
        for n in range(rays):
            a = n * 360 / rays
            light = 250 - b * 6
            dark = 40 + b * 17
            d.polygon([(cx, cy)] + [polar(cx, cy, r, a + 10 * j / 5) for j in range(6)], fill=light if (n + b) % 2 else dark)
        disc(d, cx, cy, r, outline=255 if b % 2 else 20, width=round(7 * s))
    disc(d, cx, cy, 170 * s, fill=255)
    # Moth: a few cells of the pattern swapped, so it only shows on a second look
    mx, my = polar(cx, cy, 700 * s, -140)
    for side in (-1, 1):
        for shape, tone in (([(4, 6), (50, 14), (74, 58), (36, 86), (8, 40)], 175),
                            ([(4, -10), (60, -74), (132, -88), (120, -22), (44, 16)], 120)):
            d.polygon(place(smooth(shape), mx, my, s, 8, flip=side < 0), fill=tone, outline=60, width=max(1, round(3 * s)))
        for y, r, tone in ((-52, 15, 60), (-52, 7, 200)):
            disc(d, *place([(side * 84, y)], mx, my, s, 8)[0], r * s, fill=tone)
    d.line(place([(0, -40), (0, 52)], mx, my, s, 8), fill=50, width=round(17 * s))
    # Stepped hill
    for k in range(7):
        half = (1080 - k * 128) * s
        top = height * 0.985 - k * 46 * s
        d.rectangle((cx - half, top, cx + half, height), fill=112 - k * 16, outline=235, width=round(4 * s))
    ground = height * 0.985 - 6 * 46 * s
    tower = [(-92, 0), (-58, -300), (58, -300), (92, 0)]
    d.polygon(place(tower, cx, ground, s), fill=8, outline=235, width=round(5 * s))
    hub = (cx, ground - 318 * s)
    d.pieslice((cx - 66 * s, hub[1] - 52 * s, cx + 66 * s, hub[1] + 84 * s), 180, 360, fill=8, outline=235, width=round(5 * s))
    d.rounded_rectangle((cx - 26 * s, ground - 92 * s, cx + 26 * s, ground), 25 * s, corners=(True, True, False, False), fill=235)
    for y in (-150, -222):
        disc(d, cx, ground + y * s, 14 * s, fill=235)
    for a in (18, 108, 198, 288):
        d.line(place([(0, 0), (0, -470)], *hub, s, a), fill=235, width=round(28 * s))
        d.line(place([(0, 0), (0, -470)], *hub, s, a), fill=8, width=round(16 * s))
        d.polygon(place([(10, -90), (112, -90), (112, -465), (10, -465)], *hub, s, a), fill=235, outline=8, width=round(7 * s))
        for k in range(1, 6):
            y = -90 - k * 62
            d.line(place([(10, y), (112, y)], *hub, s, a), fill=8, width=round(7 * s))
        d.line(place([(61, -90), (61, -465)], *hub, s, a), fill=8, width=round(5 * s))
    disc(d, *hub, 27 * s, fill=235, outline=8, width=round(8 * s))
    yield image, 1000
