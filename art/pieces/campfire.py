"""A campfire flickers beside a tent in a pine forest."""
import math
import random

from PIL import ImageDraw

from art.draw import canvas, disc, place, smooth, stars

TITLE = "Campfire"
STILL = 5
FRAMES = 32


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(14)
    ground = height * 0.78
    fx, fy = width * 0.62, ground + 110 * s
    base, d = canvas(width, height)
    stars(d, width, height * 0.6, 210, rng, s)
    mx, my = width * 0.20, height * 0.17
    disc(d, mx, my, 95 * s, fill=255)
    for x, y, r in ((-30, -20, 18), (25, 30, 24), (35, -35, 12)):
        disc(d, mx + x * s, my + y * s, r * s, fill=170)

    def pine(x, foot, tall, tone, edge):
        d.rectangle((x - tall * 0.022, foot - tall * 0.12, x + tall * 0.022, foot), fill=edge)
        for k in range(7):
            y = foot - tall * (0.09 + 0.115 * k)
            half = tall * 0.21 * (1 - k / 7.6)
            pts = [(x - half, y), (x, y - tall * 0.23), (x + half, y)]
            d.polygon(pts, fill=tone)
            d.line(pts + pts[:1], fill=edge, width=max(1, round(4 * s)))

    for k in range(17):
        pine((k + rng.uniform(0.2, 0.8)) * width / 17, ground + 6 * s, rng.uniform(300, 520) * s, 0, 105)
    for x, tall in ((0.02, 900), (0.12, 720), (0.90, 860), (0.99, 1000)):
        pine(x * width, ground + 50 * s, tall * s, 0, 255)
    # Ground lit in a pool around the fire
    for y in range(round(ground), height):
        d.line((0, y, width, y), fill=22)
    for k in range(24):
        r = 1 - k / 24
        d.ellipse((fx - 820 * r * s, fy - 215 * r * s, fx + 820 * r * s, fy + 215 * r * s), fill=round(24 + 150 * (k / 24) ** 1.2))
    d.line((0, ground, width, ground), fill=130, width=max(1, round(4 * s)))
    # Tent, with its bright side toward the fire
    tx, ty = width * 0.29, ground + 70 * s
    d.polygon(place([(-250, 0), (-40, -330), (60, 20)], tx, ty, s), fill=85)
    d.polygon(place([(60, 20), (-40, -330), (150, -300), (300, -20)], tx, ty, s), fill=235)
    d.polygon(place([(-150, 8), (-42, -270), (0, 14)], tx, ty, s), fill=0)
    d.line(place([(-250, 0), (-40, -330), (150, -300), (300, -20)], tx, ty, s), fill=255, width=round(6 * s), joint="curve")
    d.line(place([(-40, -330), (60, 20)], tx, ty, s), fill=0, width=round(6 * s))
    # Someone sitting on a log
    px, py = fx + 400 * s, fy - 20 * s
    d.rounded_rectangle((px - 130 * s, py - 45 * s, px + 190 * s, py + 25 * s), 32 * s, fill=60, outline=235, width=round(5 * s))
    d.polygon(place(smooth([(-15, -40), (-25, -150), (15, -205), (75, -180), (90, -40)]), px, py, s), fill=30)
    d.line(place(smooth([(-15, -40), (-25, -150), (15, -205)], closed=False), px, py, s), fill=255, width=round(8 * s))
    d.line(place([(50, -52), (-65, -78), (-88, 24), (-125, 26)], px, py, s), fill=30, width=round(42 * s), joint="curve")
    d.line(place([(45, -72), (-62, -100), (-108, 10)], px, py, s), fill=255, width=round(7 * s), joint="curve")
    disc(d, px + 18 * s, py - 250 * s, 50 * s, fill=30)
    d.arc((px - 32 * s, py - 300 * s, px + 68 * s, py - 200 * s), 95, 265, fill=255, width=round(8 * s))
    d.line(place([(5, -145), (-100, -118), (-215, -165)], px, py, s), fill=255, width=round(8 * s), joint="curve")
    disc(d, *place([(-225, -169)], px, py, s)[0], 15 * s, fill=255)

    sparks = [(rng.uniform(-70, 70), rng.random(), rng.uniform(20, 70), rng.choice((1, 2))) for _ in range(26)]
    for f in range(FRAMES):
        t = f / FRAMES * math.tau
        image = base.copy()
        d = ImageDraw.Draw(image)

        def fire(wide, tall, tone, shift):
            pts = [(-wide, 0)]
            for k in range(1, 8):
                u = k / 8 * 2 - 1
                peak = tall * (1 - abs(u) ** 1.5) * (0.80 + 0.20 * math.sin(t * (2 + k % 3) + k * 1.7 + shift))
                lick = wide * 0.13 * math.sin(t * 2 + k + shift)
                pts.append((u * wide * 0.92 + lick, -peak * (1.0 if k % 2 == 0 else 0.62)))
            pts += [(wide, 0), (wide * 0.6, 34), (-wide * 0.6, 34)]
            d.polygon(place(smooth(pts, steps=6), fx, fy, s), fill=tone)

        fire(150, 400, 255, 0)
        fire(98, 265, 120, 1.4)
        fire(55, 150, 255, 2.6)
        for lean in (-1, 1):
            log = [(-150, 22 * lean + 18), (150, -22 * lean + 18)]
            d.line(place(log, fx, fy + 18 * s, s), fill=255, width=round(44 * s))
            d.line(place(log, fx, fy + 18 * s, s), fill=20, width=round(32 * s))
        for x, phase, wander, laps in sparks:
            up = (phase + laps * f / FRAMES) % 1
            r = 7 * (1 - up) * s
            disc(d, fx + (x + wander * math.sin(up * 7)) * s, fy - (190 + up * 620) * s, r, fill=255)
        for k in range(13):  # ring of stones
            a = math.radians(k * 180 / 12)
            x, y = fx + 215 * math.cos(a) * s, fy + (28 + 52 * math.sin(a)) * s
            d.ellipse((x - 34 * s, y - 22 * s, x + 34 * s, y + 22 * s), fill=70, outline=235, width=max(1, round(5 * s)))
        yield image, 150
