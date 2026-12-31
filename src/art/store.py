"""Hand-off between the dash_art command and the running dashboard.

The command writes ready-to-show frames plus a manifest, then points now.json at
them. The dashboard process, which owns the display, polls now.json. Neither side
needs the other to be running.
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
        art_id = uuid.uuid4().hex[:12]
        folder = self.root / art_id
        folder.mkdir(parents=True)
        names = []
        try:
            for i, (image, ms) in enumerate(frames):
                name = f"{i:04d}.png"
                image.save(folder / name)
                names.append([name, ms])
        except BaseException:
            shutil.rmtree(folder, ignore_errors=True)
            raise
        self._write_json(self.now_path, {
            "id": art_id,
            "title": title,
            "frames": names,
            "until": None if show_for is None else time.time() + show_for,
            "animate_for": animate_for,
        })
        for old in self.root.iterdir():
            if old.is_dir() and old.name != art_id:
                shutil.rmtree(old, ignore_errors=True)
        return len(names)

    def current(self):
        """The active request, or None. Expired requests count as none."""
        request = self._read_json(self.now_path)
        if not request or not request.get("id") or not request.get("frames"):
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
