"""New Year's: two glasses clink while the bubbles rise. Black on white."""
import math
import random

from art.draw import canvas, disc, place, polar
from art.newyear import coming_year, text

TITLE = "New Year's toast"
STILL = 3
FRAMES = 36


def render(width, height):
    s = min(width / 1872, height / 1404)
    cx, cy = width / 2, height * 0.50
    w = max(2, round(9 * s))
    rng = random.Random(3)
    bubbles = [(rng.uniform(-62, 62), rng.random(), rng.uniform(6, 13)) for _ in range(20)]

    def glass(d, x, y, tilt, flip, f):
        def put(points):
            return place(points, x, y, s, tilt, flip)

        # Origin is the rim, so the glasses meet there.
        bowl = [(-105, 0), (-112, 170), (-92, 340), (-48, 440), (0, 470), (48, 440), (92, 340), (112, 170), (105, 0)]
        d.polygon(put(bowl), fill=255)
        wine = [(-111, 130), (-110, 200), (-90, 335), (-46, 432), (0, 460), (46, 432), (90, 335), (110, 200), (111, 130)]
        d.polygon(put(wine), fill=0)
        for bx, phase, r in bubbles:
            up = (phase + f / FRAMES * 2) % 1
            px, py = put([(bx * (1 - 0.5 * (1 - up)) + 5 * math.sin(up * 20), 425 - up * 275)])[0]
            disc(d, px, py, r * (0.5 + 0.5 * up) * s, fill=255)
        d.line(put(bowl), fill=0, width=w, joint="curve")
        d.line(put([(-105, 0), (105, 0)]), fill=0, width=w)
        d.line(put([(0, 470), (0, 730)]), fill=0, width=w * 2)
        d.polygon(put([(-110, 750), (0, 722), (110, 750), (110, 762), (-110, 762)]), fill=0)

    for f in range(FRAMES):
        image, d = canvas(width, height, 255)
        # Apart, together at the first frame, then easing back
        gap = (1 - math.cos(f * math.tau / FRAMES)) / 2
        apart = 118 + 190 * gap
        tilt = 13 - 9 * gap
        text(d, cx, height * 0.10, "CHEERS TO", 105 * s, fill=0, edge_width=2 * s)
        text(d, width * 0.15, height * 0.58, str(coming_year())[:2], 330 * s, fill=0, edge_width=6 * s)
        text(d, width * 0.85, height * 0.58, str(coming_year())[2:], 330 * s, fill=0, edge_width=6 * s)
        glass(d, cx - apart * s, cy - 130 * s, tilt, False, f)
        glass(d, cx + apart * s, cy - 130 * s, -tilt, True, f + 9)
        since = f if f < 10 else None
        if since is not None:  # sparkle and drops from the clink
            for k in range(9):
                a = -170 + k * 20
                r0, r1 = (45 + since * 17) * s, (105 + since * 21) * s
                if since < 6:
                    d.line((polar(cx, cy - 185 * s, r0, a), polar(cx, cy - 185 * s, r1, a)), fill=0, width=w)
                x, y = polar(cx, cy - 170 * s, (70 + since * 32) * s, a + 10)
                disc(d, x, y + since * since * 3.2 * s, 12 * s, fill=0)
        yield image, 150
