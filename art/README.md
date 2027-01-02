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

## Playlists

A playlist loops through a saved list of pieces and image files, some animated and some still.

```bash
python src/dash_art.py playlist save evening star_fleet late_shadow ~/photo.jpg --gray
python src/dash_art.py playlist play evening                # 10 minutes each, until stopped
python src/dash_art.py playlist play evening --each 20m --animate-for 2m --for 6h --shuffle
python src/dash_art.py playlist list
python src/dash_art.py playlist remove evening
```

- Each item starts with one full refresh (a clear, then one draw), animates for `--animate-for`, then rests until `--each` is up.
- `save` copies image files, so you can move the originals. Saving the same name again replaces the list. `--gray` uses 16 grays for still image files, and `--fit cover` fills the area.
- `play` prepares every item before it starts, so a long list takes a while on the Pi. A bad item stops it with an error, and whatever was showing stays.
- `--stills` shows one good frame of each animated piece instead of the animation. Small updates leave streaks and traces on some screens, and a still gets a full clear and one clean draw.
- `save` can also keep `--dots` and `--each`, so `play` needs only the name: `playlist save quiet star_fleet koi_pond --stills --dots --each 2m`.
- `--dots` draws grays as fine black and white dots, for when the screen shows some grays wrong.
- `--cut-in pixel_midnight` pauses the playlist for the countdown, from 5 minutes before each midnight around the world until 2 minutes after. Any live piece can do this if it has `window(now)`, which returns the seconds until it should start and end.
- Playlists are saved in `art/playlists` on that device. They are not in git.

## Fit art to the frame

The picture frame hides the edges of the screen. Measure this once:

1. Run `python src/dash_art.py calibrate`.
2. Read the smallest number you can see on each side.
3. Run `python src/dash_art.py area LEFT TOP RIGHT BOTTOM` with those numbers. This saves them in `.env`.
4. Run `python src/dash_art.py stop`.

## Add a piece

A piece is a Python file in `art/pieces` that uses only Pillow, the standard library, and the helpers in `src/art` (`draw.py`, `pixel.py`, `bricks.py`, `landscape.py`, and `critters.py`):

```python
TITLE = "Sleepy moon"

def render(width, height):
    """Yield (image, milliseconds) for each frame, drawn to fill width x height."""
```

- Draw to the size you are given. It is the visible area, not the full screen.
- Yield one frame for a still image, and up to 240 for an animation. Make the last frame lead back into the first.
- The first frame is what stays on screen after the animation rests, so make it the best one.
- Keep movement in one compact area. Each frame sends only the strips that changed, but they run the full width between the changes, so things moving side by side at opposite edges cost more than things moving close together. Every frame also takes about 0.2 seconds to draw, so big steps and fewer frames keep a loop at the right speed.
- Use mode `L` for shading, which is dithered for you, or mode `1` for exact control.
- Add `STILL = 12` to an animated piece to choose the frame that a `--stills` playlist shows. Without it, that is the first frame, number 0.
- Add `GRAY = True` to a still piece to show it in 16 grays.
- After a run, `status` shows `draw_seconds_per_frame`, which is the fastest the display could go.

### Live pieces

A piece can also follow the clock. Add this next to `render`:

```python
def live(width, height, now):
    """Return (image, seconds until the next one, scene name). now is the time in UTC."""
```

`show` then draws it as it goes, for the whole `--for` time, with that same full refresh whenever the scene name changes. Previews and playlists use `render`. For New Year's Eve:

```bash
python src/dash_art.py show pixel_midnight --for 12h
```

## Pieces

| Name | What it shows | Look |
|---|---|---|
| `star_fleet` | Screensaver: six kinds of odd little ships fly by | Black on white, animated |
| `wormhole` | A paper boat rides a twisting checkered tunnel | Half black, half white, animated |
| `moon_lighthouse` | A lighthouse beam sweeps past a ringed planet | White on black with dithered shading, animated |
| `teapot_robot` | A one-wheeled teapot robot grows a flower | Black on white, animated |
| `cloud_harbor` | Balloon ships dock above the clouds | Grayscale still |
| `night_convoy` | Original spacecraft drift past a ringed planet | White on black, animated |
| `porthole_cat` | A ship's cat watches a wormhole through a round window | White on black, animated |
| `submarine_nests` | Zoom forever into a porthole with another submarine inside | Swaps black and white, animated |
| `moth_loom` | A moth strings a crescent moon out of straight threads | White on black, animated |
| `polite_owls` | Owls on a branch take turns blinking | White on black, animated |
| `moon_cookie` | A gnome eats the moon like a cookie | White on black, animated |
| `rule_lighthouse` | A lighthouse beam made of a cellular automaton | White on black, still |
| `hidden_sail` | Op art rings that hide a sailboat | Black on white, still |
| `late_shadow` | A teapot whose rabbit shadow is running late | Grayscale still |
| `sunrise_mill` | An Art Deco sunrise behind a windmill | Grayscale still |
| `space_traffic` | Screensaver: spacecraft cruise past a planet | White on black, animated |
| `orbital_station` | A wheel-shaped station turns while a shuttle comes in to dock | White on black, animated |
| `moon_landing` | A lander touches down on the moon, waits, and lifts off again | White on black, animated |
| `asteroid_field` | The view from a cockpit flying through asteroids | White on black, animated |
| `rocket_launch` | A silver rocket launches from a desert pad | Black on white, animated |
| `future_city` | A city of the future at dusk, under a ringed planet | Grayscale still |
| `pixel_midnight` | Live countdown to the next midnight somewhere in the world, with the local greeting | Black on white, follows the clock |
| `midnight_fireworks` | Fireworks over a harbor city, with the new year in lights | White on black, animated |
| `countdown` | A film-style countdown from ten | White on black, animated |
| `new_year_toast` | Two glasses clink while the bubbles rise | Black on white, animated |
| `year_flip` | An old station flip board turns over to the new year | White on black, animated |
| `first_sunrise` | The year's first sunrise over a mountain lake | Grayscale still |
| `koi_pond` | Three koi circle a lily pond | Black on white, animated |
| `jellyfish` | Jellyfish pulse upward through dark water | White on black, animated |
| `campfire` | A campfire flickers beside a tent in a pine forest | White on black, animated |
| `steam_train` | A steam train crosses a stone viaduct | Black on white, animated |
| `clockwork` | Meshing gears drive a clock | White on black, animated |
| `dinosaur_valley` | Long-necked dinosaurs wade through a misty valley | Grayscale still |
| `pixel_reef` | A busy coral reef with a treasure chest | White on black, animated |
| `pixel_whale` | A whale surfaces beside a little sailboat | White on black, animated |
| `pixel_deep` | A tiny submarine lights up the deep sea | White on black, animated |
| `pixel_island` | A desert island and a message in a bottle | Black on white, animated |
| `pixel_dragon` | A dragon circles a castle at night | White on black, animated |
| `pixel_quest` | A wanderer with a lantern and a fox walk through a forest | White on black, animated |
| `pixel_cabin` | Snow falls on a warm cabin | White on black, animated |
| `pixel_rainy_street` | A rainy night outside a noodle bar | White on black, animated |
| `pixel_farm` | A windmill, a sleepy tractor, and hens | Black on white, animated |
| `brick_house` | A house builds itself, piece by piece | Black on white, animated |
| `brick_rocket` | A rocket builds itself and blasts off | White on black, animated |
| `brick_dinosaur` | A friendly dinosaur stomps and nods | Black on white, animated |
| `brick_island` | A lighthouse island with a sailboat | Grayscale still |
| `misty_forest` | Pine ridges fade into the morning mist | Grayscale still |
| `snowy_pass` | A lit cabin below snowy peaks | Grayscale still |
| `dusk_coast` | A lighthouse above sea stacks at dusk | Grayscale still |
| `desert_canyon` | A river bends through a desert canyon | Grayscale still |
| `moonlit_lake` | A canoe crosses a lake under a full moon | Grayscale still |
| `hidden_falls` | A tall waterfall drops into a forest pool | Grayscale still |
| `puppy_ball` | A puppy watches a bouncing ball and wags its tail | Black on white, animated |
| `kitten_yarn` | A kitten bats at a dangling ball of yarn | White on black, animated |
| `bunny_hop` | Three rabbits hop past a carrot patch | Black on white, animated |
| `duck_family` | A duck and her ducklings paddle across a pond | White on black, animated |
| `elephant_shower` | An elephant gives its baby a shower | Black on white, animated |
| `penguin_slide` | Penguins waddle on the ice while one slides by | White on black, animated |
| `animal_friends` | Twelve animal faces, like a picture book cover | Grayscale still |

More ideas to build are in [ideas.md](ideas.md).
