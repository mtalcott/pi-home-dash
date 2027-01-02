"""Turns images, GIFs, and art pieces into full-screen frames for the display."""

import importlib.util
import itertools
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps, ImageSequence

PIECES_DIR = Path(__file__).resolve().parents[2] / "art" / "pieces"
MAX_FRAMES = 240
DEFAULT_FRAME_MS = 200

# 8x8 ordered dither. Unlike error diffusion, still areas stay still between frames.
_BAYER = [[0]]
while len(_BAYER) < 8:
    _BAYER = [[4 * v for v in row] + [4 * v + 2 for v in row] for row in _BAYER] + \
             [[4 * v + 3 for v in row] + [4 * v + 1 for v in row] for row in _BAYER]


def list_pieces():
    return sorted(p.stem for p in PIECES_DIR.glob("*.py") if not p.stem.startswith("_"))


def load_piece(name):
    if name not in list_pieces():
        raise ValueError(f"No art piece called {name!r}. Available: {', '.join(list_pieces()) or 'none'}")
    spec = importlib.util.spec_from_file_location(f"art_piece_{name}", PIECES_DIR / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def open_piece(name, settings, fit="contain", gray=False, dots=False, still=False):
    """Return (title, full-screen frames) for a named piece.

    GRAY = True in a piece turns grays on. dots draws them as black and white dots anyway.
    still keeps one frame of an animation: number STILL in the piece, or the first.
    """
    piece = load_piece(name)
    left, top, right, bottom = settings.visible_box
    frames = piece.render(right - left, bottom - top)
    if still:
        frames = itertools.islice(frames, getattr(piece, "STILL", 0), None)
        frames = itertools.islice(frames, 1)
    return piece.TITLE, compose(frames, settings, fit=fit, gray=not dots and (gray or getattr(piece, "GRAY", False)))


def load_file(path):
    """Yield an image or animation as (grayscale image, milliseconds)."""
    with Image.open(path) as source:
        for frame in ImageSequence.Iterator(source):
            ms = frame.info.get("duration") or DEFAULT_FRAME_MS
            rgba = frame.convert("RGBA")
            flat = Image.new("RGBA", rgba.size, "white")
            flat.alpha_composite(rgba)
            yield flat.convert("L"), ms


def _ordered_dither(image):
    tile = Image.new("L", (8, 8))
    tile.putdata([255 - int((v + 0.5) * 4) for row in _BAYER for v in row])
    pattern = Image.new("L", image.size)
    for x in range(0, image.width, 8):
        pattern.paste(tile, (x, 0))
    strip = pattern.crop((0, 0, image.width, 8))
    for y in range(8, image.height, 8):
        pattern.paste(strip, (0, y))
    # White where image + threshold passes 255. Pure black and white never change.
    return ImageChops.add(image, pattern).point(lambda v: 255 if v >= 255 else 0).convert("1")


def to_tones(image, gray, animated):
    if gray:
        return image
    if image.mode == "1":
        return image
    return _ordered_dither(image) if animated else image.convert("1")


def compose(frames, settings, fit="contain", gray=False, background=None):
    """Fit frames inside the visible area and yield full-screen frames.

    Works one frame at a time, because a full set would not fit in a Pi's memory.
    gray is True, False, or "stills" to use grays only when there is one frame.
    """
    frames = iter(frames)
    start = list(itertools.islice(frames, 2))
    if not start:
        raise ValueError("There is nothing to show")
    animated = len(start) > 1
    if gray == "stills":
        gray = not animated
    if animated and gray:
        raise ValueError("Animations must be black and white, because the fast screen mode has no grays")
    left, top, right, bottom = settings.visible_box
    size = (right - left, bottom - top)
    if background is None:
        # Match the art's own corner, so any border blends in.
        background = 255 if start[0][0].convert("L").getpixel((0, 0)) >= 128 else 0

    for count, (image, ms) in enumerate(itertools.chain(start, frames), 1):
        if count > MAX_FRAMES:
            raise ValueError(f"The animation has more than {MAX_FRAMES} frames")
        if image.size != size:
            image = image.convert("L")
            resample = Image.Resampling.LANCZOS
            if fit == "cover":
                image = ImageOps.fit(image, size, resample)
            else:
                image = ImageOps.pad(image, size, resample, color=background)
        toned = to_tones(image, gray, animated)
        screen = Image.new("L" if gray else "1", (settings.display_width, settings.display_height), background)
        screen.paste(toned, (left, top))
        yield screen, max(20, int(ms))


def calibration_image(settings):
    """Rulers that count pixels inward from each edge of the full screen."""
    w, h = settings.display_width, settings.display_height
    image = Image.new("1", (w, h), 1)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(22)
    big = ImageFont.load_default(44)
    reach = min(w, h) // 4
    # Lines run parallel to each edge. Labels step along the edge so none overlap.
    for n in range(0, reach + 1, 10):
        step = (n // 10) % 8
        major = n % 50 == 0
        half = 300 if major else 240
        width = 3 if major else 1
        cx, cy = w // 2, h // 2
        dx = (step - 3.5) * 58
        for x, anchor_x in ((n, n), (w - 1 - n, w - 1 - n)):
            draw.line((x, cy - half, x, cy + half), fill=0, width=width)
        for y in (n, h - 1 - n):
            draw.line((cx - half, y, cx + half, y), fill=0, width=width)
        for x, y in ((n, cy + dx), (w - 1 - n, cy + dx), (cx + dx, n), (cx + dx, h - 1 - n)):
            text = str(n)
            box = draw.textbbox((x, y), text, font=font, anchor="mm")
            draw.rectangle((box[0] - 3, box[1] - 2, box[2] + 3, box[3] + 2), fill=1)
            draw.text((x, y), text, fill=0, font=font, anchor="mm")
    draw.multiline_text((w // 2, h // 2), "Read the smallest number\nyou can see on each side",
                        fill=0, font=big, anchor="mm", align="center")
    return image
