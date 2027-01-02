#!/usr/bin/env python3
"""Show art on the dashboard display. See art/README.md."""

import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from art import prepare
from art.playlist import PlaylistStore
from art.store import ArtStore
from config.settings import Settings

# Every turn starts with a full refresh, which flashes the whole screen.
MIN_TURN_SECONDS = 10
SIDES = ("LEFT", "TOP", "RIGHT", "BOTTOM")


def duration(text):
    """Parse 90, 45s, 5m, 2h, 1d, or forever into seconds (None for forever)."""
    if text == "forever":
        return None
    match = re.fullmatch(r"(\d+(?:\.\d+)?)([smhd]?)", text)
    if not match:
        raise argparse.ArgumentTypeError(f"{text!r} is not a time such as 45s, 5m, 2h, or forever")
    return float(match[1]) * {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}[match[2]]


def turn_length(text):
    seconds = duration(text)
    if seconds is None or seconds < MIN_TURN_SECONDS:
        raise argparse.ArgumentTypeError(f"must be a time of at least {MIN_TURN_SECONDS}s")
    return seconds


def inset(text):
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("must be 0 or more")
    return value


def load_settings():
    settings = Settings()
    env_file = settings.project_root / ".env"
    if env_file.exists():
        settings.load_from_file(env_file)
    return settings


def load_art(args, settings):
    """Return (title, full-screen frames) for a file or a named piece."""
    path = Path(args.art)
    if path.is_file():
        return path.stem, prepare.compose(prepare.load_file(path), settings, fit=args.fit, gray=args.gray)
    return prepare.open_piece(args.art, settings, fit=args.fit, gray=args.gray)


def announced(items, total):
    """Pass items through, saying which one is being prepared."""
    for number, (title, frames) in enumerate(items, 1):
        print(f"Preparing {number}/{total}: {title}", flush=True)
        yield title, frames


def run_playlist(args, settings, store):
    playlists = PlaylistStore(settings)
    if args.action == "save":
        replaced = playlists.save(args.name, args.items, fit=args.fit, gray=args.gray,
                                  stills=args.stills, dots=args.dots, each=args.each)
        print(f"{'Replaced' if replaced else 'Saved'} {args.name}: {', '.join(playlists.titles(args.name))}")
    elif args.action == "list":
        print("\n".join(f"{name}: {', '.join(playlists.titles(name))}" for name in playlists.names())
              or "No playlists yet")
    elif args.action == "remove":
        playlists.remove(args.name)
        print(f"Removed {args.name}")
    elif args.action == "play":
        if args.cut_in and not hasattr(prepare.load_piece(args.cut_in), "window"):
            raise ValueError(f"{args.cut_in} has no window(), so it cannot cut in")
        each = args.each or playlists.load(args.name).get("each") or duration("10m")
        items = announced(playlists.open_items(args.name, settings, dots=args.dots), len(playlists.titles(args.name)))
        count = len(store.submit_items(args.name, items, args.show_for, args.animate_for, each=each,
                                       playlist=args.name, shuffle=args.shuffle, cut_in=args.cut_in))
        print(f"Queued {args.name} ({count} item{'s' if count > 1 else ''}). "
              "The dashboard picks it up when its current update ends.")


def save_area(settings, values):
    env_file = settings.project_root / ".env"
    lines = env_file.read_text(encoding="utf-8").splitlines() if env_file.exists() else []
    for side, value in zip(SIDES, values):
        key = f"VISIBLE_INSET_{side}"
        lines = [line for line in lines if not re.match(rf"\s*#?\s*{key}\s*=", line)]
        lines.append(f"{key}={value}")
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    def art_command(name, help_text):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("art", help="an image or GIF file, or the name of a piece in art/pieces")
        sub.add_argument("--fit", choices=("contain", "cover"), default="contain",
                         help="contain shows everything, cover fills the area and crops")
        sub.add_argument("--gray", action="store_true", help="use 16 grays (still images only)")
        return sub

    show = art_command("show", "pause the dashboard and show art")
    show.add_argument("--for", dest="show_for", type=duration, default=duration("1h"),
                      help="how long to show it, such as 30m or forever (default: 1h)")
    show.add_argument("--animate-for", type=duration, default=duration("5m"),
                      help="how long to animate before resting on a still frame (default: 5m)")
    preview = art_command("preview", "save what the visible area will show, without using the display")
    preview.add_argument("output", type=Path, help="a .gif or .png file")

    playlist = commands.add_parser("playlist", help="save lists of art and play them in a loop")
    actions = playlist.add_subparsers(dest="action", required=True)
    save = actions.add_parser("save", help="save a playlist, replacing one with the same name")
    save.add_argument("name")
    save.add_argument("items", nargs="+", metavar="item", help="a piece name or an image file, which is copied")
    save.add_argument("--fit", choices=("contain", "cover"), default="contain",
                      help="contain shows everything, cover fills the area and crops")
    save.add_argument("--gray", action="store_true", help="use 16 grays for the still image files")
    save.add_argument("--stills", action="store_true", help="show one still frame of each animated piece")
    save.add_argument("--dots", action="store_true", help="always draw grays as fine black and white dots")
    save.add_argument("--each", type=turn_length, help="how long each item stays up, unless play says otherwise")
    actions.add_parser("list", help="list the saved playlists")
    actions.add_parser("remove", help="delete a saved playlist").add_argument("name")
    play = actions.add_parser("play", help="loop through a playlist")
    play.add_argument("name")
    play.add_argument("--each", type=turn_length,
                      help="how long each item stays up (default: as saved, or 10m)")
    play.add_argument("--animate-for", type=duration, default=duration("5m"),
                      help="how long an item animates before resting on a still frame (default: 5m)")
    play.add_argument("--for", dest="show_for", type=duration, default=None,
                      help="how long to keep playing, such as 3h or forever (default: forever)")
    play.add_argument("--shuffle", action="store_true", help="mix the order on every pass")
    play.add_argument("--cut-in", metavar="PIECE", help="a live piece that takes over when it is time, such as pixel_midnight")
    play.add_argument("--dots", action="store_true", help="draw grays as fine black and white dots")

    commands.add_parser("stop", help="stop the art and bring the dashboard back")
    commands.add_parser("status", help="say what is showing")
    commands.add_parser("list", help="list the pieces in art/pieces")
    commands.add_parser("calibrate", help="show rulers to measure the visible area")
    area = commands.add_parser("area", help="save how many pixels the frame hides on each side")
    for side in SIDES:
        area.add_argument(side.lower(), type=inset)

    args = parser.parse_args(argv)
    settings = load_settings()
    store = ArtStore(settings)

    if args.command == "show" and not Path(args.art).is_file() and hasattr(prepare.load_piece(args.art), "live"):
        title = prepare.load_piece(args.art).TITLE
        store.submit_live(title, args.art, args.show_for)
        print(f"Queued {title}, which follows the clock. The dashboard picks it up when its current update ends.")
    elif args.command == "show":
        title, frames = load_art(args, settings)
        count = store.submit(title, frames, args.show_for, args.animate_for)
        print(f"Queued {title} ({count} frame{'s' if count > 1 else ''}). The dashboard picks it up when its current update ends.")
    elif args.command == "playlist":
        run_playlist(args, settings, store)
    elif args.command == "preview":
        _, frames = load_art(args, settings)
        crops = [(image.crop(settings.visible_box), ms) for image, ms in frames]
        first = crops[0][0]
        if len(crops) > 1 and args.output.suffix.lower() == ".gif":
            first.save(args.output, save_all=True, append_images=[c for c, _ in crops[1:]],
                       duration=[ms for _, ms in crops], loop=0)
        else:
            first.save(args.output)
        print(f"Saved {args.output}")
    elif args.command == "calibrate":
        store.submit("Calibration", [(prepare.calibration_image(settings), 1000)], duration("1h"), None)
        print("Queued the rulers. Then run: dash_art.py area LEFT TOP RIGHT BOTTOM")
    elif args.command == "area":
        values = [getattr(args, side.lower()) for side in SIDES]
        for side, value in zip(SIDES, values):
            setattr(settings, f"visible_inset_{side.lower()}", value)
        left, top, right, bottom = settings.visible_box  # raises if nothing is left
        save_area(settings, values)
        print(f"Saved. The visible area is {right - left}x{bottom - top}.")
    elif args.command == "stop":
        store.clear()
        print("Stopped. The dashboard comes back within a few seconds.")
    elif args.command == "list":
        print("\n".join(prepare.list_pieces()) or "No pieces yet")
    elif args.command == "status":
        request, status = store.current(), store.status()
        if not request:
            print("No art is queued. The dashboard is in charge.")
        else:
            left = "until stopped" if request["until"] is None else \
                f"for another {max(0, request['until'] - time.time()) / 60:.0f} min"
            kind = "Playlist" if request.get("playlist") else "Art"
            print(f"{kind}: {request['title']}, {left}")
            if status and status.get("id") == request["id"] and status.get("item"):
                position = f" ({status['position']})" if status.get("position") else ""
                print(f"Now showing: {status['item']}{position}")
        if status:
            print("Last report from the dashboard: " + ", ".join(
                f"{k}={v}" for k, v in status.items() if k not in ("id", "at")))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(f"Error: {e}")
