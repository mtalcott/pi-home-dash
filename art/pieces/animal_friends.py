"""A grayscale still: twelve animal faces, like a picture book cover."""
from PIL import Image, ImageDraw

from art import critters
from art.critters import Pen
from art.draw import canvas

TITLE = "Animal friends"
GRAY = True
FACES = ("dog", "cat", "rabbit", "bear", "lion", "elephant", "pig", "cow", "fox", "panda", "monkey", "frog")


def render(width, height):
    image, d = canvas(width * 2, height * 2)  # drawn large, then made smaller for smooth edges
    wide, tall = width * 2 / 4, height * 2 / 3
    for n, name in enumerate(FACES):
        x, y = n % 4, n // 4
        tone = (236, 150, 96)[(x + y * 2) % 3]
        d.rectangle((x * wide, y * tall, (x + 1) * wide, (y + 1) * tall), fill=tone)
        k = min(wide, tall) / 340
        cx, cy = (x + 0.5) * wide, (y + 0.5) * tall + (44 if name == "rabbit" else 14 if name in ("cat", "fox", "cow") else 0) * k
        d.ellipse((cx - 142 * k, (y + 0.5) * tall - 142 * k, cx + 142 * k, (y + 0.5) * tall + 142 * k), fill=min(255, tone + 28))
        scale = {"rabbit": 0.92, "lion": 0.98, "elephant": 0.90}.get(name, 1.06)
        getattr(critters, name)(Pen(d, cx, cy, k * scale, width=6))
    yield image.resize((width, height), Image.Resampling.LANCZOS), 1000
