"""Op art rings that hide a sailboat. Step back to see it."""
import math

from PIL import Image, ImageChops

from art.draw import canvas, disc, place, smooth

TITLE = "Hidden sail"


def render(width, height):
    s = min(width / 1872, height / 1404)
    gap = 15 * s
    cx, cy = width * 0.5, height * 1.18

    def rings(shift):
        image, d = canvas(width, height, 255)
        for k in range(int(math.hypot(width, height * 1.3) / gap), 0, -1):
            wobble = 10 * s * math.sin(k * 0.21)
            disc(d, cx + wobble, cy, (k + shift) * gap, fill=0 if k % 2 else 255)
        return image

    mask, m = canvas(width, height)
    x, y = width * 0.5, height * 0.76
    m.polygon(place(smooth([(-400, 0), (0, 14), (430, -20), (310, 150), (0, 175), (-280, 150)]), x, y, s), fill=255)
    m.polygon(place([(-20, -50), (-20, -800), (-90, -640), (-230, -330), (-370, -50)], x, y, s), fill=255)
    m.polygon(place([(30, -50), (30, -860), (130, -640), (290, -330), (400, -70)], x, y, s), fill=255)
    m.line(place([(5, 20), (5, -900)], x, y, s), fill=255, width=round(16 * s))
    yield Image.composite(rings(1), rings(0), mask), 1000
