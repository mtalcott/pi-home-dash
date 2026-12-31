"""Shows queued art on the display while the regular dashboard is paused."""

import io
import logging
import random
import time
from datetime import datetime, timezone

from PIL import Image

from art import prepare
from art.store import ArtStore

POLL_SECONDS = 1.0
# A2 animation builds up ghosting, so long animations are cleaned this often.
CLEAN_EVERY_SECONDS = 300
CLEAN_LIVE_EVERY_FRAMES = 120
SHORTEST_TURN = 20  # seconds before a cut-in when it is not worth starting another item


class BrokenItem(Exception):
    """An item whose frames cannot be read. The player skips it."""


class ArtPlayer:
    def __init__(self, settings, display):
        self.settings = settings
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
        try:
            with Image.open(io.BytesIO(png)) as image:
                return image.convert("L")
        except (OSError, SyntaxError, ValueError) as e:
            raise BrokenItem(f"unreadable frame: {e}") from e

    def _show_clean(self, png):
        image = self._decode(png)
        if not self.display.update_scene(image):
            raise RuntimeError("The display rejected the image")

    def _play(self, request):
        """Show the items in turn until the request ends."""
        if request.get("live"):
            self._play_live(request, request["live"])
            self._status(request, "finished")
            return
        order = list(range(len(request["items"])))
        while True:
            if request.get("shuffle"):
                last = order[-1]
                random.shuffle(order)
                if len(order) > 1 and order[0] == last:
                    order.append(order.pop(0))
            played = False
            for number in order:
                try:
                    self._cut_in(request)
                    if not self._play_item(request, number):
                        self._status(request, "finished")
                        return
                    played = True
                except BrokenItem as e:
                    if not self._active(request):  # its files go away when new art replaces it
                        return
                    self.logger.warning(f"Skipping {request['items'][number]}: {e}")
            if not played:
                raise RuntimeError("None of the art could be loaded")

    @staticmethod
    def _window(request):
        """Seconds until the cut-in piece should start and end, or None without one."""
        if not request.get("cut_in"):
            return None
        return prepare.load_piece(request["cut_in"]).window(datetime.now(timezone.utc))

    def _cut_in(self, request):
        """Show the cut-in piece if it is time, or will be too soon to start another item."""
        window = self._window(request)
        if window and window[0] <= SHORTEST_TURN:
            self._play_live(request, request["cut_in"], time.monotonic() + window[1])

    def _play_live(self, request, name, ends=None):
        """Draw a live piece from the clock until ends, or until the request does."""
        piece = prepare.load_piece(name)
        left, top, right, bottom = self.settings.visible_box
        self.logger.info(f"Showing live art: {name}")
        scene = None
        drawn = 0
        while self._active(request) and (ends is None or time.monotonic() < ends):
            started = time.monotonic()
            image, hold, now_showing = piece.live(right - left, bottom - top, datetime.now(timezone.utc))
            (screen, _), = prepare.compose([(image, 1000)], self.settings)
            # Clean up ghosting between scenes, or in a quiet stretch, but never during a fast countdown.
            if now_showing != scene or (drawn >= CLEAN_LIVE_EVERY_FRAMES and hold >= 30):
                if not self.display.update_scene(screen):
                    raise RuntimeError("The display rejected the image")
                scene, drawn = now_showing, 0
                self._status(request, "live", item=str(scene))
            else:
                if not self.display.update_fast(screen):
                    raise RuntimeError("The display rejected a live frame")
                drawn += 1
            rest = hold - (time.monotonic() - started)
            if ends is not None:
                rest = min(rest, ends - time.monotonic())
            if not self._sleep(request, rest):
                return

    def _play_item(self, request, number):
        """Show one item. Returns True when its turn is over, False if the request ended."""
        title, each = request["items"][number], request.get("each")
        try:
            # Kept compressed, one item at a time: decoded, a long animation would take hundreds of MB.
            frames = self.store.load_item(request, number)
        except (OSError, ValueError) as e:
            raise BrokenItem(str(e)) from e
        if not frames:
            raise BrokenItem("it has no frames")

        about = {"frames": len(frames)}
        if request.get("playlist"):
            about.update(item=title, position=f"{number + 1}/{len(request['items'])}")
        self.logger.info(f"Showing art: {title} ({len(frames)} frames)")
        turn_ends = time.monotonic() + each if each else None
        if turn_ends and (window := self._window(request)):
            turn_ends = min(turn_ends, time.monotonic() + window[0])
        self._show_clean(frames[0][0])
        self._status(request, "showing", **about)

        if len(frames) > 1:
            if not self._animate(request, frames, turn_ends, about):
                return False
            if turn_ends is None or time.monotonic() < turn_ends:
                self._show_clean(frames[0][0])

        if turn_ends is not None:
            return self._sleep(request, turn_ends - time.monotonic()) and self._active(request)
        while self._sleep(request, 60):
            pass
        return False

    def _animate(self, request, frames, turn_ends, about):
        """Loop the frames. Returns False if the request ended meanwhile."""
        limit = request.get("animate_for")
        started = cleaned = time.monotonic()
        drawn = 0
        drawing = 0.0
        speed = {}
        if not self._sleep(request, frames[0][1]):
            return False
        while limit is None or time.monotonic() - started < limit:
            if time.monotonic() - cleaned >= CLEAN_EVERY_SECONDS:
                self._show_clean(frames[0][0])
                cleaned = time.monotonic()
            for png, hold in frames[1:] + frames[:1]:
                if turn_ends is not None and time.monotonic() >= turn_ends:
                    return True
                image = self._decode(png)
                t0 = time.monotonic()
                if not self.display.update_fast(image):
                    raise RuntimeError("The display rejected an animation frame")
                spent = time.monotonic() - t0
                drawn += 1
                drawing += spent
                if not self._active(request):
                    return False
                if not self._sleep(request, hold - spent):
                    return False
            speed = {"draw_seconds_per_frame": round(drawing / drawn, 3)}
            self._status(request, "animating", **about, **speed)
        self._status(request, "resting", **about, **speed)
        return True
