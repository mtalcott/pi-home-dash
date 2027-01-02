"""Saved playlists: named lists of art pieces and image files.

Each playlist is a folder in art/playlists with a playlist.json and its own copy
of every image file, so moving an original does not break it.
"""

import json
import re
import shutil
import uuid
from pathlib import Path

from PIL import Image

from art import prepare


class PlaylistStore:
    def __init__(self, settings):
        self.root = Path(settings.project_root) / "art" / "playlists"

    def _folder(self, name):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
            raise ValueError(f"{name!r} is not a playlist name. Use letters, numbers, - and _")
        return self.root / name

    def names(self):
        return sorted(p.parent.name for p in self.root.glob("[A-Za-z0-9]*/playlist.json"))

    def save(self, name, items, fit="contain", gray=False, **options):
        """Save a playlist, replacing one with the same name. Returns True if it replaced one.

        options are stills, dots, and each (seconds), which play uses unless told otherwise.
        """
        folder = self._folder(name)
        self.root.mkdir(parents=True, exist_ok=True)
        # Built beside the real one, so a bad item leaves any old playlist alone.
        draft = self.root / f".{name}.{uuid.uuid4().hex}"
        draft.mkdir()
        try:
            entries = []
            for number, item in enumerate(items):
                path = Path(item)
                if path.is_file():
                    with Image.open(path) as image:
                        image.verify()
                    copy = f"{number:03d}{path.suffix.lower()}"
                    shutil.copyfile(path, draft / copy)
                    entries.append({"file": copy, "title": path.stem})
                elif item in prepare.list_pieces():
                    entries.append({"piece": item})
                else:
                    raise ValueError(f"{item!r} is not an image file or an art piece")
            (draft / "playlist.json").write_text(
                json.dumps({"fit": fit, "gray": gray, **options, "items": entries}, indent=2), encoding="utf-8")
            replaced = folder.exists()
            if replaced:
                shutil.rmtree(folder)
            draft.rename(folder)
            return replaced
        except BaseException:
            shutil.rmtree(draft, ignore_errors=True)
            raise

    def load(self, name):
        try:
            return json.loads((self._folder(name) / "playlist.json").read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise ValueError(f"No playlist called {name!r}. Saved: {', '.join(self.names()) or 'none'}") from None

    def titles(self, name):
        return [entry.get("piece") or entry["title"] for entry in self.load(name)["items"]]

    def remove(self, name):
        self.load(name)  # raises if there is no such playlist
        shutil.rmtree(self._folder(name))

    def open_items(self, name, settings, dots=False):
        """Yield (title, full-screen frames) for each item, one at a time."""
        saved = self.load(name)
        dots = dots or saved.get("dots", False)
        for entry in saved["items"]:
            label = entry.get("piece") or entry["title"]
            try:
                if "piece" in entry:
                    title, frames = prepare.open_piece(entry["piece"], settings, fit=saved["fit"], dots=dots,
                                                      still=saved.get("stills", False))
                else:
                    title = entry["title"]
                    frames = prepare.compose(prepare.load_file(self._folder(name) / entry["file"]), settings,
                                             fit=saved["fit"], gray="stills" if saved["gray"] and not dots else False)
            except Exception as e:
                raise ValueError(f"Playlist item {label!r}: {e}") from e
            yield title, _named_errors(label, frames)


def _named_errors(label, frames):
    try:
        yield from frames
    except Exception as e:
        raise ValueError(f"Playlist item {label!r}: {e}") from e
