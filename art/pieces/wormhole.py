"""A paper-boat explorer riding down a twisting checkered wormhole."""

import math

from PIL import Image, ImageDraw

TITLE = "Wormhole"
STILL = 12
FRAMES = 48
FRAME_MS = 160
RINGS = 15
SECTORS = 16


def render(width, height):
    reach = math.hypot(width, height) * 0.62
    unit = min(width / 1872, height / 1404)

    for f in range(FRAMES):
        loop = f / FRAMES
        # Two rings go by per loop, so the checker colors line up again at the end.
        travel = loop * 4 % 2
        image = Image.new("1", (width, height), 0)
        draw = ImageDraw.Draw(image)

        def point(depth, sector):
            radius = reach * 0.74 ** depth
            sway = 1 - 0.74 ** depth
            cx = width / 2 + sway * width * 0.13 * math.cos(loop * math.tau)
            cy = height * 0.45 + sway * height * 0.09 * math.sin(loop * math.tau)
            a = sector * math.tau / SECTORS + depth * 0.16
            return cx + radius * math.cos(a), cy + radius * math.sin(a)

        for ring in range(-1, RINGS):
            near, far = ring - travel + 1, ring - travel + 2
            for sector in range(SECTORS):
                if (ring + sector) % 2:
                    draw.polygon([point(near, sector), point(near, sector + 0.5), point(near, sector + 1),
                                  point(far, sector + 1), point(far, sector + 0.5), point(far, sector)], fill=1)
        x, y = point(RINGS, 0)
        r = 26 * unit
        draw.ellipse((x - r, y - r, x + r, y + r), fill=1)

        bx = width / 2 - width * 0.07 * math.cos(loop * math.tau)
        by = height * 0.76 + 26 * unit * math.sin(loop * math.tau * 2)
        lean = 0.16 * math.sin(loop * math.tau)

        def boat(points):
            out = []
            for px, py in points:
                out.append((bx + (px * math.cos(lean) - py * math.sin(lean)) * unit * 1.5,
                            by + (px * math.sin(lean) + py * math.cos(lean)) * unit * 1.5))
            return out

        hull = [(-150, -10), (-62, 22), (0, -92), (62, 22), (150, -10), (92, 74), (-92, 74)]
        edge = boat(hull)
        draw.line(edge + edge[:2], fill=0, width=round(44 * unit), joint="curve")
        draw.polygon(boat(hull), fill=1)
        pen = max(2, round(6 * unit))
        for crease in ([(-62, 22), (0, 40), (62, 22)], [(0, -92), (0, 40)], [(-92, 74), (0, 40), (92, 74)]):
            draw.line(boat(crease), fill=0, width=pen)
        yield image, FRAME_MS
