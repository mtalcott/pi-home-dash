# Dash art

Black and white pictures and animations that take over the dashboard for a while. The regular dashboard pauses, then comes back by itself with a full refresh.

## Commands

Run these on the Pi, in the project folder, with the project's Python (`venv/bin/python`).

```bash
python src/dash_art.py show moon.gif                       # 1 hour, animated for the first 5 minutes
python src/dash_art.py show moon.gif --for 3h --animate-for 10m
python src/dash_art.py show photo.jpg --fit cover --gray   # still images can use 16 grays
python src/dash_art.py stop                                # bring the dashboard back now
python src/dash_art.py status
python src/dash_art.py list                                # named pieces in art/pieces
python src/dash_art.py preview moon.gif out.gif            # check it without using the display
```

`show` takes an image file, a GIF, or the name of a piece. The `pi-home-dash` service must be running, because it owns the display. It checks for new art every second between updates.

## Fit art to the frame

The picture frame hides the edges of the screen. Measure this once:

1. Run `python src/dash_art.py calibrate`.
2. Read the smallest number you can see on each side.
3. Run `python src/dash_art.py area LEFT TOP RIGHT BOTTOM` with those numbers. This saves them in `.env`.
4. Run `python src/dash_art.py stop`.

## Add a piece

A piece is a Python file in `art/pieces` that uses only Pillow and the standard library:

```python
TITLE = "Sleepy moon"

def render(width, height):
    """Yield (image, milliseconds) for each frame, drawn to fill width x height."""
```

- Draw to the size you are given. It is the visible area, not the full screen.
- Yield one frame for a still image, and up to 240 for an animation. Make the last frame lead back into the first.
- The first frame is what stays on screen after the animation rests, so make it the best one.
- Keep movement in one compact area. Each frame sends the smallest rectangle that holds every change, so two small things moving in opposite corners cost as much as the whole screen.
- Use mode `L` for shading, which is dithered for you, or mode `1` for exact control.
- After a run, `status` shows `draw_seconds_per_frame`, which is the fastest the display could go.

## Pieces

| Name | What it shows | Look |
|---|---|---|
| `star_fleet` | Screensaver: six kinds of odd little ships fly by | White on black, animated |
| `wormhole` | A paper boat rides a twisting checkered tunnel | Half black, half white, animated |
| `moon_lighthouse` | A lighthouse beam sweeps past a ringed planet | White on black with dithered shading, animated |
| `teapot_robot` | A one-wheeled teapot robot grows a flower | Black on white, animated |
| `cloud_harbor` | Balloon ships dock above the clouds | Still, use `--gray` |
