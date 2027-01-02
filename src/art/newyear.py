"""Shared by the New Year's pieces."""

import unicodedata
from datetime import date

from PIL import ImageFont


def coming_year(today=None):
    """Next year during the last half of the year, and this year after that."""
    today = today or date.today()
    return today.year + (today.month > 6)


def text(draw, x, y, words, size, fill=255, edge=None, edge_width=0):
    size = max(8, round(size))
    font = ImageFont.load_default(size)
    if not words.isascii():  # Pillow's own font has no accented letters
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", size)
        except OSError:
            words = unicodedata.normalize("NFKD", words).encode("ascii", "ignore").decode()
    draw.text((x, y), words, fill=fill, font=font, anchor="mm", align="center",
              stroke_width=max(0, round(edge_width)), stroke_fill=fill if edge is None else edge)
