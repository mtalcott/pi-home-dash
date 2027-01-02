"""A grayscale still: long-necked dinosaurs wade through a misty valley."""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

from art.draw import canvas, disc, place, smooth

TITLE = "Dinosaur valley"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    rng = random.Random(65)
    sky = Image.new("L", (1, height))
    sky.putdata([int(120 + 120 * min(1, y / (height * 0.6))) for y in range(height)])
    image = sky.resize((width, height))
    d = ImageDraw.Draw(image)
    disc(d, width * 0.27, height * 0.24, 105 * s, fill=253)

    def mist(level, strength, tone=236):
        layer = Image.new("L", (1, height))
        layer.putdata([int(strength * math.exp(-((y - level) / (height * 0.075)) ** 2)) for y in range(height)])
        image.paste(tone, (0, 0), layer.resize((width, height)))

    # Volcano with a drifting plume
    vx, vy = width * 0.73, height * 0.24
    plume, p = canvas(width, height)
    for k in range(34):
        r = (24 + k * 6.5) * s
        disc(p, vx - (k * k * 0.42 + k * 5) * s, vy - (k * 11 + 8 * math.sin(k * 1.9)) * s, r, fill=230)
    image.paste(88, (0, 0), plume.filter(ImageFilter.GaussianBlur(11 * s)))
    d.polygon([(vx - 640 * s, height * 0.62), (vx - 230 * s, height * 0.42), (vx - 62 * s, vy), (vx - 20 * s, vy + 16 * s), (vx + 62 * s, vy - 4 * s), (vx + 250 * s, height * 0.43), (vx + 720 * s, height * 0.62)], fill=150)
    d.polygon([(vx - 62 * s, vy), (vx - 20 * s, vy + 16 * s), (vx + 62 * s, vy - 4 * s), (vx + 78 * s, vy + 48 * s), (vx + 34 * s, vy + 112 * s), (vx + 8 * s, vy + 58 * s), (vx - 26 * s, vy + 150 * s), (vx - 52 * s, vy + 52 * s)], fill=245)
    mist(height * 0.60, 235)

    def longneck(x, foot, k, tone, flip):
        """A sauropod facing right."""
        k *= s
        for lx, shade in ((-105, -14), (95, -14), (-165, 0), (45, 0)):
            d.polygon(place([(lx - 36, -230), (lx + 40, -230), (lx + 30, -90), (lx + 34, 0), (lx - 32, 0), (lx - 26, -90)], x, foot, k, flip=flip), fill=max(0, tone + shade))
        body = smooth([(-640, -120), (-480, -190), (-300, -290), (-170, -360), (0, -385), (130, -350), (230, -410), (310, -540), (370, -690),
                       (420, -752), (500, -756), (560, -722), (556, -690), (470, -676), (430, -640), (385, -500), (300, -310), (190, -200), (30, -150), (-150, -160), (-330, -200), (-500, -140)])
        d.polygon(place(body, x, foot, k, flip=flip), fill=tone)
        disc(d, *place([(488, -728)], x, foot, k, flip=flip)[0], max(1, 8 * k), fill=min(255, tone + 150))

    def treeline(level, tone, size, count, seed):
        r = random.Random(seed)
        for n in range(count):
            x = (n + r.uniform(-0.3, 1.3)) * width / count
            k = size * r.uniform(0.7, 1.2) * s
            d.line((x, level, x, level - 190 * k), fill=tone, width=max(2, round(13 * k)))
            for a in range(-160, -10, 25):  # palm-like fronds
                tip = (x + 105 * k * math.cos(math.radians(a)), level - 190 * k + 90 * k * math.sin(math.radians(a)) + 48 * k)
                top = (x + 55 * k * math.cos(math.radians(a)), level - 190 * k + 90 * k * math.sin(math.radians(a)))
                d.line([(x, level - 190 * k), top, tip], fill=tone, width=max(1, round(11 * k)), joint="curve")
        d.rectangle((0, level - 2, width, height), fill=tone)

    treeline(height * 0.655, 128, 0.62, 19, 1)
    longneck(width * 0.17, height * 0.70, 0.36, 104, False)
    longneck(width * 0.36, height * 0.695, 0.28, 112, False)
    mist(height * 0.70, 215)
    # Water, with the big one wading
    d.rectangle((0, height * 0.735, width, height), fill=196)
    for _ in range(80):
        t = rng.random()
        y = height * (0.745 + 0.25 * t)
        x, half = rng.uniform(0, width), (30 + 130 * t) * s
        d.line((x - half, y, x + half, y), fill=rng.choice((226, 236, 172)), width=max(1, round((2 + 4 * t) * s)))
    foot = height * 0.875
    longneck(width * 0.52, foot, 1.02, 42, True)
    for k in range(4):
        half, y = (330 + k * 90) * s, foot - (16 - k * 14) * s
        d.arc((width * 0.52 - half, y - 26 * s, width * 0.52 + half, y + 26 * s), 5, 175, fill=240, width=max(1, round(5 * s)))
    # Flying reptiles
    for x, y, k in ((0.42, 0.13, 1.0), (0.50, 0.18, 0.66), (0.36, 0.21, 0.5)):
        d.polygon(place([(-150, -24), (-70, -44), (-10, -8), (24, -30), (86, -34), (34, -10), (70, -46), (165, -14), (60, 4), (4, 22), (-60, -6)], x * width, y * height, k * s), fill=36)
    # Ferns up close
    for x, lean, long in ((0.02, 1, 560), (0.10, 1, 430), (0.95, -1, 600), (0.86, -1, 420), (0.99, -1, 420), (-0.01, 1, 380)):
        px, py = x * width, height * 1.02
        for n in range(4):
            a = math.radians(-92 + lean * (n * 21 - 8))
            stem = []
            for j in range(16):
                q = j / 15
                stem.append((px + (math.cos(a) * long * q + lean * 120 * q * q) * s, py + (math.sin(a) * long * q + 170 * q * q) * s))
            d.line(stem, fill=14, width=max(2, round(9 * s)), joint="curve")
            for j in range(2, 16):
                (x0, y0), (x1, y1) = stem[j - 1], stem[j]
                b = math.atan2(y1 - y0, x1 - x0)
                leaf = 105 * (1 - j / 17) * s
                for side in (-1, 1):
                    c = b + side * 1.05
                    tip = (x1 + leaf * math.cos(c), y1 + leaf * math.sin(c))
                    d.polygon([(x0, y0), tip, (x1, y1)], fill=14)
    yield image, 1000
