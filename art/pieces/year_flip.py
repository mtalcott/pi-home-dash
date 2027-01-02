"""New Year's: an old station flip board turns over to the new year."""
from PIL import Image, ImageDraw

from art.draw import canvas, disc
from art.newyear import coming_year, text

TITLE = "Year flip"


def render(width, height):
    s = min(width / 1872, height / 1404)
    new, old = str(coming_year()), str(coming_year() - 1)
    cw, ch = round(370 * s), round(640 * s)
    gap = round(34 * s)
    x0 = round((width - 4 * cw - 3 * gap) / 2)
    y0 = round(height * 0.24)
    seam = max(2, round(8 * s))

    def card(char):
        image, d = canvas(cw, ch)
        d.rounded_rectangle((0, 0, cw - 1, ch - 1), 36 * s, fill=255)
        text(d, cw / 2, ch / 2, char, 600 * s, fill=0, edge_width=9 * s)
        return image

    cards = {c: card(c) for c in "0123456789"}

    def flap(old_char, new_char, t):
        """The top half of the old card folds down to show the new one."""
        a, b, half = cards[old_char], cards[new_char], ch // 2
        out = Image.new("L", (cw, ch), 255)
        out.paste(b.crop((0, 0, cw, half)), (0, 0))
        out.paste(a.crop((0, half, cw, ch)), (0, half))
        if t < 0.5:
            tall = max(1, round(half * (1 - 2 * t)))
            out.paste(a.crop((0, 0, cw, half)).resize((cw, tall)), (0, half - tall))
        else:
            tall = max(1, round((ch - half) * (2 * t - 1)))
            out.paste(b.crop((0, half, cw, ch)).resize((cw, tall)), (0, half))
        return out

    def board(chars, message, flips=None, blink=False):
        image, d = canvas(width, height)
        m = 60 * s
        d.rounded_rectangle((m, m, width - m, height - m), 50 * s, outline=255, width=round(10 * s))
        for x in (m + 45 * s, width - m - 45 * s):
            for y in (m + 45 * s, height - m - 45 * s):
                disc(d, x, y, 14 * s, fill=255)
        text(d, width / 2, height * 0.155, "NOW ARRIVING", 90 * s, edge_width=2 * s)
        for k in range(4):
            x = x0 + k * (cw + gap)
            face = flap(*flips[k]) if flips and flips[k] else cards[chars[k]]
            image.paste(face, (x, y0))
            d.rectangle((x, y0 + ch // 2 - seam // 2, x + cw, y0 + ch // 2 + seam // 2), fill=0)
            for side in (x - 2 * s, x + cw - 16 * s):
                d.rectangle((side, y0 + ch / 2 - 34 * s, side + 18 * s, y0 + ch / 2 + 34 * s), fill=0, outline=255, width=max(1, round(3 * s)))
        text(d, width / 2, height * 0.82, message, 120 * s, edge_width=3 * s)
        for k in range(2):
            lit = blink if k else not blink
            disc(d, width * (0.12 if k else 0.88), height * 0.82, 26 * s, fill=255 if lit else 0, outline=255, width=max(1, round(5 * s)))
        return image

    yield board(new, "HAPPY NEW YEAR"), 1500
    for k in range(5):
        yield board(new, "HAPPY NEW YEAR", blink=k % 2 == 0), 700

    def change(start, end, message):
        # Changing digits run through the numbers in between, as real boards do.
        paths = []
        for a, b in zip(start, end):
            path = [a]
            while path[-1] != b or (a != b and len(path) < 2):
                path.append(str((int(path[-1]) + 1) % 10))
            paths.append(path)
        for step in range(max(len(p) for p in paths) - 1):
            for t in (0.2, 0.42, 0.62, 0.84):
                flips = [(p[step], p[step + 1], t) if step + 1 < len(p) else None for p in paths]
                yield board([p[min(step, len(p) - 1)] for p in paths], message, flips), 120

    yield from change(new, old, "PLEASE STAND BY")
    for k in range(4):
        yield board(old, "ALL ABOARD", blink=k % 2 == 0), 700
    yield from change(old, new, "ALL ABOARD")
