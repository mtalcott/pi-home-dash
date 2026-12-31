"""Pixel art helpers: draw on a small grid, then blow it up with hard edges."""

from PIL import Image, ImageDraw

BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


class Grid:
    """A black and white grid, about 208 x 156 big pixels on the full screen."""

    def __init__(self, width, height, color=0):
        self.full = (width, height)
        self.size = max(1, round(min(width / 1872, height / 1404) * 9))
        self.w, self.h = -(-width // self.size), -(-height // self.size)
        self.image = Image.new("L", (self.w, self.h), color)
        self.draw = ImageDraw.Draw(self.image)

    def copy(self):
        other = object.__new__(Grid)
        other.full, other.size, other.w, other.h = self.full, self.size, self.w, self.h
        other.image = self.image.copy()
        other.draw = ImageDraw.Draw(other.image)
        return other

    def dot(self, x, y, color=255):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.image.putpixel((x, y), color)

    def box(self, x0, y0, x1, y1, fill=255, outline=None):
        x0, x1 = sorted((int(x0), int(x1)))
        y0, y1 = sorted((int(y0), int(y1)))
        self.draw.rectangle((x0, y0, x1, y1), fill=fill, outline=outline)

    def poly(self, points, fill=255, outline=None):
        self.draw.polygon([(int(x), int(y)) for x, y in points], fill=fill, outline=outline)

    def disc(self, x, y, r, fill=255, outline=None):
        self.draw.ellipse((int(x - r), int(y - r), int(x + r), int(y + r)), fill=fill, outline=outline)

    def line(self, points, fill=255, width=1):
        self.draw.line([(int(x), int(y)) for x, y in points], fill=fill, width=width)

    def shade(self, x0, y0, x1, y1, level):
        """Dither a box. level is 0 to 1, or a function of (x, y) that returns it."""
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(self.w, int(x1) + 1)):
                value = level(x, y) if callable(level) else level
                self.image.putpixel((x, y), 255 if value * 16 > BAYER[y % 4][x % 4] + 0.5 else 0)

    def sprite(self, x, y, rows, flip=False, swap=False):
        """Stamp text art: # white, . black, + checkered, space see-through."""
        x, y = int(x), int(y)
        for j, row in enumerate(rows):
            for i, char in enumerate(row):
                if char == " ":
                    continue
                px = x + (len(row) - 1 - i if flip else i)
                on = char == "#" or (char == "+" and (px + y + j) % 2 == 0)
                self.dot(px, y + j, 255 if on != swap else 0)

    def frame(self):
        big = self.image.resize((self.w * self.size, self.h * self.size), Image.Resampling.NEAREST)
        return big.crop((0, 0, *self.full)).convert("1", dither=Image.Dither.NONE)


def pad(rows):
    """Make every row of a sprite the same length, so flipping works."""
    width = max(map(len, rows))
    return [row.ljust(width) for row in rows]
