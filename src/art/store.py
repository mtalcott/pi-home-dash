"""Hand-off between the dash_art command and the running dashboard.

The command writes ready-to-show frames, then points now.json at them. The
dashboard process, which owns the display, polls now.json. Neither side needs the
other to be running.

One request holds one or more items. now.json is read on every frame, so it stays
small: the frame list of item 0 is in <id>/000.json, item 1 in <id>/001.json, etc.
"""

import json
import os
import shutil
import time
import uuid
from pathlib import Path


class ArtStore:
    def __init__(self, settings):
        self.root = Path(settings.temp_dir) / "art"
        self.now_path = self.root / "now.json"
        self.status_path = self.root / "status.json"

    def _write_json(self, path, data):
        self.root.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{uuid.uuid4().hex}.tmp")
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    @staticmethod
    def _read_json(path):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return None
        return data if isinstance(data, dict) else None

    def submit(self, title, frames, show_for, animate_for):
        """Queue frames of (image, milliseconds), replacing any current art.

        show_for and animate_for are seconds, or None for no limit. Returns the
        number of frames.
        """
        return self.submit_items(title, [(title, frames)], show_for, animate_for)[0]

    def submit_items(self, title, items, show_for, animate_for, each=None, playlist=None, shuffle=False, cut_in=None):
        """Queue items of (title, frames), replacing any current art.

        With each, the items take turns for that many seconds. cut_in names a live
        piece that takes over at the times its window() gives. Nothing is queued
        if an item fails. Returns the number of frames in each item.
        """
        art_id = uuid.uuid4().hex[:12]
        folder = self.root / art_id
        folder.mkdir(parents=True)
        titles, counts = [], []
        try:
            for number, (item_title, frames) in enumerate(items):
                names = []
                for i, (image, ms) in enumerate(frames):
                    name = f"{number:03d}-{i:04d}.png"
                    image.save(folder / name)
                    names.append([name, ms])
                (folder / f"{number:03d}.json").write_text(json.dumps(names), encoding="utf-8")
                titles.append(item_title)
                counts.append(len(names))
            if not titles:
                raise ValueError("There is nothing to show")
        except BaseException:
            shutil.rmtree(folder, ignore_errors=True)
            raise
        self._write_json(self.now_path, {
            "id": art_id,
            "title": title,
            "items": titles,
            "playlist": playlist,
            "each": each,
            "shuffle": shuffle,
            "cut_in": cut_in,
            "until": None if show_for is None else time.time() + show_for,
            "animate_for": animate_for,
        })
        for old in self.root.iterdir():
            if old.is_dir() and old.name != art_id:
                shutil.rmtree(old, ignore_errors=True)
        return counts

    def submit_live(self, title, piece, show_for):
        """Queue a piece that the dashboard draws itself, from the current time."""
        self._write_json(self.now_path, {
            "id": uuid.uuid4().hex[:12],
            "title": title,
            "items": [title],
            "live": piece,
            "until": None if show_for is None else time.time() + show_for,
        })

    def load_item(self, request, number):
        """Read one item as a list of (compressed image, seconds)."""
        folder = self.root / request["id"]
        names = json.loads((folder / f"{number:03d}.json").read_text(encoding="utf-8"))
        return [((folder / name).read_bytes(), ms / 1000) for name, ms in names]

    def current(self):
        """The active request, or None. Expired requests count as none."""
        request = self._read_json(self.now_path)
        if not request or not request.get("id") or not request.get("items"):
            return None
        until = request.get("until")
        if until is not None and time.time() >= until:
            return None
        return request

    def clear(self, art_id=None):
        """Stop the current art. With art_id, only if that piece is still current."""
        if art_id is not None:
            request = self._read_json(self.now_path)
            if request and request.get("id") != art_id:
                return
        self.now_path.unlink(missing_ok=True)

    def set_status(self, **status):
        self._write_json(self.status_path, {**status, "at": time.time()})

    def status(self):
        return self._read_json(self.status_path)
