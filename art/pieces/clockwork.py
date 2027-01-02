"""Meshing gears drive a clock."""
import math

from PIL import ImageDraw

from art.draw import canvas, disc, place, polar

TITLE = "Clockwork"
FRAMES = 40


def render(width, height):
    s = min(width / 1872, height / 1404)
    tooth = 26  # pitch radius per tooth is tooth / 2
    # Every gear hangs off the one before it: (parent, teeth, direction, spokes)
    plan = [(None, 36, 0, 6), (0, 16, -38, 4), (1, 24, 28, 5), (0, 20, 148, 5), (3, 12, 205, 3), (0, 14, 62, 4), (0, 18, 218, 5), (2, 10, -62, 3), (3, 26, 98, 6), (5, 22, 20, 5), (6, 12, 270, 3), (1, 12, -112, 3)]
    gears = []
    for parent, teeth, direction, spokes in plan:
        r = teeth * tooth / 2
        if parent is None:
            gears.append((width * 0.47, height * 0.50, r, teeth, 0.0, 1, spokes))
            continue
        px, py, pr, pt, pp, pd, _ = gears[parent]
        x, y = polar(px, py, (pr + r) * s, direction)
        # Turn it so that a gap faces the parent's tooth
        phase = direction + 180 + 180 / teeth + (direction - pp) * pt / teeth
        gears.append((x, y, r, teeth, phase, -pd, spokes))

    def outline(x, y, r, teeth, turn):
        points = []
        step = 360 / teeth
        for n in range(teeth):
            a = turn + n * step
            for da, dr in ((-0.29, -14), (-0.15, 13), (0.15, 13), (0.29, -14)):
                points.append(polar(x, y, (r + dr) * s, a + da * step))
        return points

    for f in range(FRAMES):
        image, d = canvas(width, height)
        for index in range(len(gears) - 1, -1, -1):
            x, y, r, teeth, phase, sense, spokes = gears[index]
            # Move two teeth per loop, which brings every gear back to the same picture
            turn = phase + sense * 2 * 360 / teeth * f / FRAMES
            solid = index % 3 == 1
            ink, paper = (255, 0) if not solid else (0, 255)
            shape = outline(x, y, r, teeth, turn)
            d.polygon(shape, fill=255 if not solid else 0)
            d.line(shape + shape[:2], fill=255, width=max(1, round(5 * s)))
            if index == 0:
                continue
            hole = (r - 36) * s
            disc(d, x, y, hole, fill=paper if not solid else 0, outline=255, width=max(1, round(5 * s)))
            if teeth >= 14:
                for k in range(8):  # rivets do not turn, so any tooth count loops
                    disc(d, *polar(x, y, hole * 0.80, k * 45), 7 * s, fill=255)
            disc(d, x, y, hole * 0.42, fill=255 if not solid else 0, outline=255, width=max(1, round(6 * s)))
            disc(d, x, y, 13 * s, fill=0 if not solid else 255)
        # Clock face on the main gear
        x, y, r = gears[0][:3]
        face = (r - 44) * s
        disc(d, x, y, face, fill=0)
        disc(d, x, y, face - 18 * s, fill=255)
        for k in range(60):
            long = 58 if k % 5 == 0 else 22
            d.line((polar(x, y, face - 40 * s, k * 6), polar(x, y, face - (40 + long) * s, k * 6)), fill=0, width=round((15 if k % 5 == 0 else 5) * s))
        for a, long, half in ((-60, 205, 17), (-30, 300, 12)):
            d.polygon(place([(-50, -half), (long - 40, -half * 0.8), (long, 0), (long - 40, half * 0.8), (-50, half)], x, y, s, a), fill=0)
        tick = (f * 60 // FRAMES) * 6 - 90
        d.line(place([(-80, 0), (320, 0)], x, y, s, tick), fill=0, width=round(7 * s))
        disc(d, *place([(-80, 0)], x, y, s, tick)[0], 17 * s, fill=0)
        disc(d, x, y, 26 * s, fill=0)
        disc(d, x, y, 9 * s, fill=255)
        yield image, 250
