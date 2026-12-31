"""Shows queued art on the display while the regular dashboard is paused."""

import io
import logging
import time

from PIL import Image

from art.store import ArtStore

POLL_SECONDS = 1.0
# A2 animation builds up ghosting, so long animations are cleaned this often.
CLEAN_EVERY_SECONDS = 300


class ArtPlayer:
    def __init__(self, settings, display):
        self.display = display
        self.store = ArtStore(settings)
        self.logger = logging.getLogger(__name__)

    def wait(self, seconds):
        """Sleep, but return early when art is waiting to be shown."""
        deadline = time.monotonic() + seconds
        while (left := deadline - time.monotonic()) > 0:
            if self.store.current():
                return
            time.sleep(min(POLL_SECONDS, left))

    def play_pending(self):
        """Show art until none is queued. Returns True if the display was used.

        A bad piece is dropped rather than raised, so it cannot stop the dashboard.
        """
        used = False
        while request := self.store.current():
            used = True
            try:
                self._play(request)
            except Exception as e:
                self.logger.exception("Could not show art, returning to the dashboard")
                self.store.clear(request["id"])
                self._status(request, "failed", error=str(e))
        if used:
            self.logger.info("Art finished, resuming the dashboard")
        return used

    def _status(self, request, state, **extra):
        try:
            self.store.set_status(id=request["id"], title=request.get("title"), state=state, **extra)
        except OSError as e:
            self.logger.warning(f"Could not save art status: {e}")

    def _active(self, request):
        current = self.store.current()
        return bool(current) and current["id"] == request["id"]

    def _sleep(self, request, seconds):
        """Sleep while the request stays active. Returns False once it is not."""
        deadline = time.monotonic() + seconds
        while (left := deadline - time.monotonic()) > 0:
            time.sleep(min(POLL_SECONDS, left))
            if not self._active(request):
                return False
        return True

    @staticmethod
    def _decode(png):
        with Image.open(io.BytesIO(png)) as image:
            return image.convert("L")

    def _show_clean(self, png):
        if not self.display.update(self._decode(png), force_full_refresh=True):
            raise RuntimeError("The display rejected the image")

    def _play(self, request):
        folder = self.store.root / request["id"]
        # Kept compressed: decoded, a long animation would take hundreds of MB.
        frames = [((folder / name).read_bytes(), ms / 1000) for name, ms in request["frames"]]

        self.logger.info(f"Showing art: {request.get('title')} ({len(frames)} frames)")
        self._show_clean(frames[0][0])
        self._status(request, "showing", frames=len(frames))

        if len(frames) > 1:
            if not self._animate(request, frames):
                return
            self._show_clean(frames[0][0])

        while self._sleep(request, 60):
            pass
        self._status(request, "finished")

    def _animate(self, request, frames):
        """Loop the frames. Returns False if the request ended meanwhile."""
        limit = request.get("animate_for")
        started = cleaned = time.monotonic()
        drawn = 0
        drawing = 0.0
        if not self._sleep(request, frames[0][1]):
            return False
        while limit is None or time.monotonic() - started < limit:
            for png, hold in frames[1:] + frames[:1]:
                t0 = time.monotonic()
                if not self.display.update_fast(self._decode(png)):
                    raise RuntimeError("The display rejected an animation frame")
                spent = time.monotonic() - t0
                drawn += 1
                drawing += spent
                if not self._active(request):
                    return False
                if not self._sleep(request, hold - spent):
                    return False
            self._status(request, "animating", frames=len(frames),
                         draw_seconds_per_frame=round(drawing / drawn, 3))
            if time.monotonic() - cleaned >= CLEAN_EVERY_SECONDS:
                self._show_clean(frames[0][0])
                cleaned = time.monotonic()
        self._status(request, "resting", frames=len(frames),
                     draw_seconds_per_frame=round(drawing / drawn, 3))
        return True
