"""A toy brick house builds itself, piece by piece. Black on white."""
from art.bricks import Table, assemble, in_order, slab
from art.draw import canvas

TITLE = "Brick house"


def model():
    bricks = slab(0, 0, 0, 14, 12, "light", 6)
    # Walls, with gaps left for a door and windows
    for z in range(1, 6):
        color = "white"
        for y, solid in ((2, True), (9, False)):
            x = 2
            while x < 12:
                long = 2
                gap = not solid and ((x in (4,) and z <= 4) or (x in (8,) and 2 <= z <= 3))
                if not gap:
                    bricks.append((x, y, z, long, 1, color))
                x += long
        for x, solid in ((2, True), (11, False)):
            for y in range(3, 9, 2):
                if solid or not (y == 5 and 2 <= z <= 3):
                    bricks.append((x, y, z, 1, 2, color))
    for x in (8, 9):  # panes
        bricks.append((x, 9, 2, 1, 1, "black"))
        bricks.append((x, 9, 3, 1, 1, "black"))
    bricks += [(11, 5, 2, 1, 2, "black"), (11, 5, 3, 1, 2, "black")]
    bricks += [(4, 9, z, 2, 1, "gray") for z in range(1, 5)]
    # Stepped roof
    for k in range(4):
        bricks += slab(1, 1 + k, 6 + k, 12, 10 - 2 * k, "dark", 4)
    bricks += [(9, 4, z, 2, 2, "gray") for z in (10, 11)]
    # Garden: a tree, a hedge, and a path
    bricks += [(12, 10, 1, 1, 1, "gray"), (12, 10, 2, 1, 1, "gray")]
    bricks += [(0, 10, 1, 3, 1, "gray"), (7, 11, 1, 3, 1, "gray")]
    return in_order(bricks)


def render(width, height):
    s = min(width / 1872, height / 1404)
    table = Table(width * 0.47, height * 0.36, 62 * s)
    bricks = model()

    def picture(shown, lifts):
        image, d = canvas(width, height, 255)
        for x in range(-30, 40):  # the building mat
            for y in range(-30, 40):
                px, py = table.at(x + 0.5, y + 0.5, 0)
                if -9 < px < width + 9 and -9 < py < height + 9:
                    r = 9 * s
                    d.ellipse((px - r, py - r * 0.6, px + r, py + r * 0.6), outline=0, width=max(1, round(2 * s)))
        table.model(d, shown, lifts)
        return image

    yield picture(bricks, {}), 3000
    for step in range(1, 12):  # taken apart from the top
        yield picture(bricks[:round(len(bricks) * (1 - step / 11))], {}), 160
    for shown, lifts in assemble(bricks, 78):
        yield picture(shown, lifts), 160
