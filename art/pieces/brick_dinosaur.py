"""A friendly toy brick dinosaur stomps, nods, and swings its tail. Black on white."""
from art.bricks import Table, bounce, in_order
from art.draw import canvas

TITLE = "Brick dinosaur"
FRAMES = 40


def parts():
    """The dinosaur faces down and to the left, so y is its length."""
    body, head, tail, left, right = [], [], [], [], []
    for x, leg in ((2, right), (5, left)):
        leg += [(x, 7, 0, 2, 3, "dark"), (x, 7, 1, 2, 2, "gray"), (x, 7, 2, 2, 2, "gray")]
    body += [(2, 5, 3, 5, 5, "gray"), (2, 5, 4, 5, 3, "gray"), (2, 8, 4, 5, 3, "light"), (2, 5, 5, 5, 3, "gray"),
             (2, 8, 5, 5, 3, "light"), (2, 6, 6, 5, 5, "gray"), (3, 7, 7, 3, 4, "gray"), (3, 8, 8, 3, 3, "gray")]
    body += [(4, 5, 6, 1, 1, "white"), (4, 6, 7, 1, 1, "white"), (4, 7, 8, 1, 1, "white")]  # back plates
    body += [(1, 10, 5, 1, 2, "dark"), (7, 10, 5, 1, 2, "dark")]  # small arms
    tail += [(3, 3, 3, 3, 2, "gray"), (3, 1, 3, 3, 2, "gray"), (3, 3, 4, 3, 2, "gray"), (4, -2, 3, 1, 3, "gray"), (4, 2, 4, 1, 1, "white"), (4, 3, 5, 1, 1, "white")]
    head += [(2, 8, 9, 5, 4, "gray"), (2, 12, 9, 5, 3, "light"), (2, 8, 10, 5, 4, "gray"), (2, 12, 10, 5, 3, "gray"),
             (2, 8, 11, 5, 3, "gray"), (2, 11, 11, 1, 1, "black"), (6, 11, 11, 1, 1, "black"), (3, 11, 11, 3, 1, "gray"),
             (4, 8, 12, 1, 1, "white")]
    head += [(x, 15, 9, 1, 1, "white") for x in (2, 4, 6)]  # teeth
    return [("tail", tail), ("right", right), ("left", left), ("body", body), ("head", head)]


def render(width, height):
    s = min(width / 1872, height / 1404)
    table = Table(width * 0.60, height * 0.50, 72 * s)
    groups = parts()
    group_of = {b: name for name, bricks in groups for b in bricks}
    ordered = in_order(list(group_of))
    covered = {(b[0] + i, b[1] + j, b[2]) for b in ordered for i in range(b[3]) for j in range(b[4])}
    # Small brick plants around the feet
    plants = in_order([(x, y, z, 1, 1, tone) for x, y, tall in ((11, 2, 3), (-4, 11, 2), (-5, 4, 4)) for z, tone in
                       [(k, "dark") for k in range(tall)]] + [(x + dx, y + dy, tall - 1, 1, 1, "light") for x, y, tall in ((11, 2, 3), (-5, 4, 4)) for dx, dy in ((1, 0), (0, 1))])
    behind = [b for b in plants if b[0] + b[1] < 6]
    front = [b for b in plants if b[0] + b[1] >= 6]

    for f in range(FRAMES):
        t = f / FRAMES
        image, d = canvas(width, height, 255)
        for x in range(-30, 40):
            for y in range(-30, 40):
                px, py = table.at(x + 0.5, y + 0.5, 0)
                if -9 < px < width + 9 and -9 < py < height + 9:
                    r = 9 * s
                    d.ellipse((px - r, py - r * 0.6, px + r, py + r * 0.6), outline=0, width=max(1, round(2 * s)))
        table.model(d, behind)
        half = (t * 2) % 1
        step = bounce(half * 1.6) if half < 0.625 else 0
        lift = {"left": 1.3 * step if t < 0.5 else 0, "right": 1.3 * step if t >= 0.5 else 0}
        lift["body"] = 0.35 * step
        lift["head"] = 0.35 * step + 0.7 * bounce((t * 4) % 1)
        lift["tail"] = 0.35 * step + 0.9 * bounce((t * 2 + 0.3) % 1)
        for brick in ordered:
            table.brick(d, brick, lift[group_of[brick]], covered)
        table.model(d, front)
        yield image, 170
