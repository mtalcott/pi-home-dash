"""A grayscale still: a toy brick lighthouse island with a sailboat."""
import math

from art.bricks import Table, in_order, slab
from art.draw import canvas, disc

TITLE = "Brick island"
GRAY = True


def island():
    bricks = slab(0, 0, 0, 14, 12, "light", 6) + slab(1, 1, 1, 9, 8, "white", 4)
    # Lighthouse
    for z in range(2, 12):
        color = "white" if (z // 2) % 2 else "dark"
        grow = 0 if z > 5 else 1
        bricks += [(3 - grow, 3 - grow, z, 3 + grow, 1, color), (3 - grow, 4 - grow, z, 1, 2 + grow, color), (4 - grow, 4 - grow, z, 2 + grow, 2 + grow, color)]
    bricks += [(2, 2, 12, 5, 5, "gray"), (3, 3, 13, 3, 3, "white"), (3, 3, 14, 3, 3, "white"), (2, 2, 15, 5, 5, "dark"), (3, 3, 16, 3, 3, "dark"), (4, 4, 17, 1, 1, "gray")]
    # Cottage
    for z in (2, 3, 4):
        bricks += [(7, 5, z, 3, 1, "white"), (7, 6, z, 1, 2, "white"), (7, 8, z, 1, 1, "white"), (9, 8, z, 1, 1, "white"), (9, 6, z, 1, 2, "black" if z == 3 else "white"), (8, 8, z, 1, 1, "gray" if z < 4 else "white")]
    bricks += [(7, 5, 5, 3, 4, "dark"), (7, 6, 6, 3, 2, "dark")]
    # Palm and pier
    bricks += [(11, 2, z, 1, 1, "gray") for z in range(1, 6)] + [(10, 2, 6, 3, 1, "dark"), (11, 1, 6, 1, 1, "dark"), (11, 3, 6, 1, 1, "dark"), (11, 2, 7, 1, 1, "dark")]
    bricks += [(3, 12, 0, 2, 4, "gray"), (3, 16, 0, 2, 2, "gray")]
    return in_order(bricks)


def boat():
    bricks = [(0, 1, 0, 7, 2, "dark"), (7, 1, 0, 1, 2, "dark"), (-1, 1, 1, 9, 1, "black"), (-1, 2, 1, 9, 1, "black"), (3, 1, 2, 1, 1, "gray")]
    for z in range(3, 10):
        bricks.append((3, 1, z, 1, 1, "gray"))
        long = max(0, 5 - (z - 3) * 2 // 3)
        if long:
            bricks.append((4, 1, z, long, 1, "white"))
    return in_order(bricks)


def render(width, height):
    s = min(width / 1872, height / 1404)
    image, d = canvas(width, height)
    for y in range(height):
        d.line((0, y, width, y), fill=round(232 - 60 * y / height))
    disc(d, width * 0.83, height * 0.17, 100 * s, fill=255)
    table = Table(width * 0.45, height * 0.52, 52 * s)
    # A sea of flat round pieces that rise and fall
    for total in range(-40, 70):
        for x in range(-30, 45):
            y = total - x
            wave = math.sin(x * 0.55 + y * 0.25) + math.sin(y * 0.6)
            px, py = table.at(x + 0.5, y + 0.5, 0.10 * wave - 0.6)
            if py < height * 0.38 or not (-60 < px < width + 60 and py < height + 60):
                continue
            rx, ry = 25 * s, 14 * s
            d.ellipse((px - rx, py - ry + 8 * s, px + rx, py + ry + 8 * s), fill=52)
            d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=round(118 + 34 * wave), outline=45, width=max(1, round(2 * s)))
    table.model(d, island())
    Table(width * 0.80, height * 0.74, 44 * s).model(d, boat())
    # Blocky clouds
    for x, y, k in ((0.13, 0.12, 1.0), (0.62, 0.08, 0.75)):
        sky = Table(x * width, y * height, 40 * k * s)
        sky.model(d, in_order(slab(0, 0, 0, 8, 3, "white", 4) + slab(2, 0, 1, 4, 2, "white", 4)))
    yield image, 1000
