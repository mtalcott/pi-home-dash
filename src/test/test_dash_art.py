"""Tests for dash art. Run with: python -m unittest discover -s src/test -p 'test_dash_art.py'"""

import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageChops

import dash_art
from art import player as player_module
from art import prepare
from art.player import ArtPlayer
from art.playlist import PlaylistStore
from art.store import ArtStore
from config.settings import Settings
from display import it8951_driver as driver_module


class FakeDisplay:
    def __init__(self, on_fast=None):
        self.calls = []
        self.on_fast = on_fast

    def update_scene(self, image):
        self.calls.append("full")
        return True

    def update_fast(self, image):
        self.calls.append("fast")
        if self.on_fast:
            self.on_fast(self)
        return True


class DashArtTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.settings = SimpleNamespace(temp_dir=self.dir, project_root=self.dir / "project", display_width=200, display_height=100,
                                        visible_box=(20, 10, 170, 95))
        self.store = ArtStore(self.settings)
        patcher = mock.patch.object(player_module, "POLL_SECONDS", 0.01)
        patcher.start()
        self.addCleanup(patcher.stop)

    def frames(self, count, ms=20):
        return [(Image.new("1", (200, 100), i % 2), ms) for i in range(count)]

    def test_art_stays_inside_the_visible_area(self):
        art = [(Image.new("L", (300, 300), 0), 100)]
        for fit in ("contain", "cover"):
            (screen, _), = prepare.compose(art, self.settings, fit=fit, background=255)
            self.assertEqual(screen.size, (200, 100))
            box = screen.convert("L").point(lambda v: 255 - v).getbbox()
            self.assertGreaterEqual(box[0], 20)
            self.assertGreaterEqual(box[1], 10)
            self.assertLessEqual(box[2], 170)
            self.assertLessEqual(box[3], 95)
            if fit == "cover":
                self.assertEqual(box, (20, 10, 170, 95))

    def test_dither_keeps_black_and_white_and_average_tone(self):
        for tone in (0, 128, 255):
            out = prepare._ordered_dither(Image.new("L", (64, 64), tone)).convert("L")
            mean = sum(out.tobytes()) / (64 * 64)
            self.assertAlmostEqual(mean, tone, delta=4)

    def test_new_scene_is_one_clear_and_one_draw(self):
        panel = mock.Mock()
        modes = SimpleNamespace(DisplayModes=SimpleNamespace(GLD16="GLD16"))
        with mock.patch.object(driver_module, "IT8951_AVAILABLE", True), mock.patch.object(driver_module, "constants", modes, create=True), \
                mock.patch.object(driver_module.IT8951Driver, "_init_display"):
            driver = driver_module.IT8951Driver(mock.MagicMock(display_width=200, display_height=100))
            driver.mock_mode, driver.hardware_initialized, driver.display = False, True, panel
            self.assertTrue(driver.update_scene(Image.new("L", (200, 100), 90)))
        drawing = [c for c in panel.method_calls if c[0] in ("clear", "draw_full", "draw_partial")]
        self.assertEqual(drawing, [mock.call.clear(), mock.call.draw_full("GLD16")])

    def test_end_of_an_animation_is_cleaned_only_once(self):
        self.store.submit("flicker", self.frames(3), 0.5, 0.1)
        display = FakeDisplay()
        with mock.patch.object(player_module, "CLEAN_EVERY_SECONDS", 0.1):
            ArtPlayer(self.settings, display).play_pending()
        self.assertEqual(display.calls.count("full"), 2)  # the start and the end

    def test_gray_animation_is_refused(self):
        art = [(Image.new("L", (10, 10)), 100)] * 2
        with self.assertRaises(ValueError):
            list(prepare.compose(art, self.settings, gray=True))

    def test_too_many_frames_leaves_nothing_queued(self):
        art = ((Image.new("L", (10, 10)), 100) for _ in range(prepare.MAX_FRAMES + 1))
        with self.assertRaises(ValueError):
            self.store.submit("x", prepare.compose(art, self.settings), None, None)
        self.assertIsNone(self.store.current())
        self.assertEqual([p for p in self.store.root.iterdir()], [])

    def test_animation_rests_then_expires(self):
        self.store.submit("x", self.frames(3), 0.6, 0.1)
        display = FakeDisplay()
        self.assertTrue(ArtPlayer(self.settings, display).play_pending())
        self.assertEqual((display.calls[0], display.calls[-1]), ("full", "full"))
        self.assertEqual(display.calls.count("full"), 2)
        self.assertGreaterEqual(display.calls.count("fast"), 3)
        self.assertEqual(self.store.status()["state"], "finished")

    def test_stop_ends_an_animation(self):
        self.store.submit("x", self.frames(3), None, None)
        display = FakeDisplay(on_fast=lambda d: d.calls.count("fast") == 4 and self.store.clear())
        ArtPlayer(self.settings, display).play_pending()
        self.assertEqual(display.calls.count("fast"), 4)

    def test_new_art_replaces_current(self):
        self.store.submit("old", self.frames(2), None, None)
        display = FakeDisplay(on_fast=lambda d: self.store.submit("new", self.frames(1), 0.1, None))
        ArtPlayer(self.settings, display).play_pending()
        self.assertEqual(display.calls, ["full", "fast", "full"])
        self.assertEqual(self.store.status()["title"], "new")

    def test_broken_art_returns_to_dashboard(self):
        self.store.submit("x", self.frames(1), None, None)
        for png in self.store.root.glob("*/*.png"):
            png.unlink()
        with self.assertLogs("art.player", "ERROR"):
            ArtPlayer(self.settings, FakeDisplay()).play_pending()
        self.assertIsNone(self.store.current())
        self.assertEqual(self.store.status()["state"], "failed")

    def queue_playlist(self, counts, each=0.1, show_for=None, **options):
        items = [(f"item{i}", self.frames(count)) for i, count in enumerate(counts)]
        self.store.submit_items("mix", items, show_for, 0.05, each=each, playlist="mix", **options)

    def play_recording_items(self, display):
        """Play, and return the item titles in the order they were shown."""
        shown = []
        player = ArtPlayer(self.settings, display)
        original = player._play_item

        def record(request, number):
            shown.append(request["items"][number])
            return original(request, number)

        with mock.patch.object(player, "_play_item", record):
            player.play_pending()
        return shown

    def test_playlist_loops_until_time_runs_out(self):
        self.queue_playlist([1, 3], show_for=0.55)
        display = FakeDisplay()
        shown = self.play_recording_items(display)
        self.assertGreaterEqual(len(shown), 4)
        self.assertEqual(shown[:4], ["item0", "item1", "item0", "item1"])
        self.assertIn("fast", display.calls)
        self.assertGreaterEqual(display.calls.count("full"), len(shown))
        status = self.store.status()
        self.assertEqual((status["title"], status["state"]), ("mix", "finished"))

    def test_playlist_turn_ends_during_an_animation(self):
        items = [("long", self.frames(200)), ("still", self.frames(1))]
        self.store.submit_items("mix", items, 0.3, None, each=0.1, playlist="mix")
        self.assertEqual(self.play_recording_items(FakeDisplay())[:2], ["long", "still"])

    def test_stop_during_a_playlist(self):
        self.queue_playlist([3, 1], each=30)
        display = FakeDisplay(on_fast=lambda d: self.store.clear())
        started = time.monotonic()
        self.assertEqual(self.play_recording_items(display), ["item0"])
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(display.calls, ["full", "fast"])

    def test_playlist_skips_a_broken_item(self):
        self.queue_playlist([1, 1, 1], show_for=0.5)
        folder = self.store.root / self.store.current()["id"]
        (folder / "000-0000.png").write_bytes(b"not a png")
        (folder / "001-0000.png").unlink()
        display = FakeDisplay()
        with self.assertLogs("art.player", "WARNING") as logs:
            shown = self.play_recording_items(display)
        self.assertGreaterEqual(shown.count("item2"), 2)
        self.assertEqual(display.calls.count("full"), shown.count("item2"))
        self.assertTrue(any("Skipping item0" in line for line in logs.output))
        self.assertTrue(any("Skipping item1" in line for line in logs.output))
        self.assertEqual(self.store.status()["state"], "finished")

    def test_playlist_with_nothing_readable_returns_to_dashboard(self):
        self.queue_playlist([1, 2])
        for png in self.store.root.glob("*/*.png"):
            png.unlink()
        display = FakeDisplay()
        with self.assertLogs("art.player", "ERROR"):
            ArtPlayer(self.settings, display).play_pending()
        self.assertEqual(display.calls, [])
        self.assertIsNone(self.store.current())

    def test_shuffle_plays_every_item_each_pass(self):
        self.queue_playlist([1, 1, 1], each=0.03, show_for=0.6, shuffle=True)
        shown = self.play_recording_items(FakeDisplay())
        self.assertGreaterEqual(len(shown), 6)
        self.assertEqual(sorted(shown[:3]), sorted(shown[3:6]))
        self.assertTrue(all(a != b for a, b in zip(shown, shown[1:])))

    def test_playlist_commands(self):
        photo = self.dir / "photo.png"
        Image.linear_gradient("L").save(photo)
        lists = PlaylistStore(self.settings)
        with mock.patch.object(dash_art, "load_settings", return_value=self.settings):
            dash_art.main(["playlist", "save", "mix", str(photo), "late_shadow", "--gray"])
            photo.unlink()  # the playlist has its own copy
            dash_art.main(["playlist", "play", "mix", "--each", "30s", "--for", "2h"])
            request = self.store.current()
            self.assertEqual((request["playlist"], request["each"], request["items"]),
                             ("mix", 30, ["photo", "The late shadow"]))
            for number in range(2):
                (png, _), = self.store.load_item(request, number)
                self.assertGreater(len(set(ArtPlayer._decode(png).tobytes())), 2)  # kept its grays

            with self.assertRaisesRegex(ValueError, "nope"):
                dash_art.main(["playlist", "save", "mix", "late_shadow", "nope"])
            self.assertEqual(lists.titles("mix"), ["photo", "late_shadow"])  # the old one is intact

            next((lists.root / "mix").glob("000.*")).write_bytes(b"broken")
            with self.assertRaisesRegex(ValueError, "photo"):
                dash_art.main(["playlist", "play", "mix"])
            self.assertEqual(self.store.current()["id"], request["id"])  # nothing new was queued

            dash_art.main(["playlist", "remove", "mix"])
            self.assertEqual(lists.names(), [])
            for command in ("remove", "play"):
                with self.assertRaisesRegex(ValueError, "No playlist"):
                    dash_art.main(["playlist", command, "mix"])
            with self.assertRaises(ValueError):
                dash_art.main(["playlist", "remove", "../mix"])

    def test_stills_playlist_shows_the_chosen_frame_as_dots(self):
        _, frames = prepare.open_piece("puppy_ball", self.settings, still=True)
        (still, _), = frames
        left, top, right, bottom = self.settings.visible_box
        drawn = list(prepare.load_piece("puppy_ball").render(right - left, bottom - top))
        chosen, = prepare.compose([drawn[prepare.load_piece("puppy_ball").STILL]], self.settings)
        self.assertEqual(still.tobytes(), chosen[0].tobytes())

        with mock.patch.object(dash_art, "load_settings", return_value=self.settings):
            dash_art.main(["playlist", "save", "calm", "puppy_ball", "late_shadow", "--stills", "--dots", "--each", "1m"])
            dash_art.main(["playlist", "play", "calm"])
            request = self.store.current()
            self.assertEqual(request["each"], 60)
            for number in range(2):
                (png, _), = self.store.load_item(request, number)  # one frame each
                self.assertLessEqual(len(set(ArtPlayer._decode(png).tobytes())), 2)
            dash_art.main(["playlist", "play", "calm", "--each", "2m"])
            self.assertEqual(self.store.current()["each"], 120)

            dash_art.main(["playlist", "save", "plain", "late_shadow"])
            dash_art.main(["playlist", "play", "plain"])
            self.assertEqual(self.store.current()["each"], 600)

    def test_midnight_window_is_five_minutes_before_to_two_after(self):
        window = prepare.load_piece("pixel_midnight").window
        at = lambda h, m, day=31, month=12, year=2026: window(datetime(year, month, day, h, m, tzinfo=timezone.utc))
        self.assertEqual(at(23, 50), (300, 719))  # Reykjavik is next, at 00:00 UTC
        self.assertEqual(at(23, 57), (-120, 299))
        self.assertEqual(at(0, 1, 1, 1, 2027), (-360, 59))  # still celebrating
        self.assertEqual(at(0, 3, 1, 1, 2027), (52 * 60, 59 * 60 - 1))  # Praia, at 01:00 UTC
        self.assertGreater(at(12, 0, 1, 1, 2027)[0], 300 * 86400)  # over until next year

    def test_live_piece_cuts_in_and_the_playlist_resumes_with_the_next_item(self):
        started = time.monotonic()
        piece = SimpleNamespace(
            window=lambda now: (0.3 - (time.monotonic() - started), 0.6 - (time.monotonic() - started)) if time.monotonic() - started < 0.6 else (99, 100),
            live=lambda w, h, now: (Image.new("1", (w, h), 1), 0.05, "live"))
        self.store.submit_items("mix", [(n, self.frames(1)) for n in "abc"], 1.0, None, each=0.2, playlist="mix", cut_in="clock")
        display, shown = FakeDisplay(), []
        player = ArtPlayer(self.settings, display)
        keep = player._status
        player._status = lambda request, state, **more: (shown.append(more.get("item")), keep(request, state, **more))
        with mock.patch.object(player_module.prepare, "load_piece", return_value=piece), mock.patch.object(player_module, "SHORTEST_TURN", 0.02):
            player.play_pending()
        self.assertEqual(shown[:4], ["a", "b", "live", "c"])
        self.assertIn("fast", display.calls)

    def test_live_piece_is_drawn_from_the_clock(self):
        moments = []

        def live(width, height, now):
            moments.append((width, height, now.tzinfo is not None))
            scene = "before" if len(moments) < 4 else "after"
            return Image.new("1", (width, height), len(moments) % 2), 0.02, scene

        piece = SimpleNamespace(TITLE="Clock", live=live)
        with mock.patch.object(prepare, "load_piece", return_value=piece):
            self.store.submit_live("Clock", "clock", 0.4)
            display = FakeDisplay()
            ArtPlayer(self.settings, display).play_pending()
        self.assertEqual(moments[0], (150, 85, True))
        self.assertEqual(display.calls[:5], ["full", "fast", "fast", "full", "fast"])  # a new scene starts clean
        self.assertEqual(self.store.status()["state"], "finished")

    def test_countdown_gets_a_clean_screen_except_while_it_ticks(self):
        live = prepare.load_piece("pixel_midnight").live
        midnight = datetime(2027, 1, 1, 1, tzinfo=timezone.utc)  # Praia
        at = lambda left: live(374, 280, midnight - timedelta(seconds=left))
        names = [at(left)[2].split(", ")[1] for left in (290, 190, 63, 62, 22, 12, 9.3, 1, 0, -29, -31)]
        self.assertEqual(names, ["5 MIN", "4 MIN", "2 MIN", "1:00", "0:20"] + ["last 10 seconds"] * 3
                         + ["picture 1", "picture 1", "picture 2"])
        self.assertAlmostEqual(at(-31)[1], 29, places=3)

    def test_last_seconds_wipe_the_old_number_before_the_next(self):
        countdown, left, shown = prepare.load_piece("pixel_midnight").countdown, 73.0, []
        while left > 1e-6:
            words, hold, ticking = countdown(left)
            self.assertGreater(hold, 0)
            shown.append((words, round(left, 2)))
            left = round(left - hold, 6)
        self.assertEqual(shown[:7], [("2\nMIN", 73), ("1:00", 62.6), ("0:50", 52.6), ("0:40", 42.6), ("0:30", 32.6), ("0:20", 22.6), ("10", 12.6)])
        self.assertEqual(shown[7:], [item for n in range(9, 0, -1) for item in (("", n + 0.45), (str(n), n + 0.2))])

    def test_ticking_clock_shares_its_columns_with_nothing(self):
        live = prepare.load_piece("pixel_midnight").live
        midnight = datetime(2027, 1, 1, 1, tzinfo=timezone.utc)
        ticks = [live(374, 280, midnight - timedelta(seconds=left))[0] for left in (12, 9.3, 9, 8, 7, 6, 5, 4, 3, 2, 1)]
        changed = [ImageChops.difference(a.convert("L"), b.convert("L")).getbbox() for a, b in zip(ticks, ticks[1:])]
        left, top, right, bottom = (f(box[k] for box in changed) for k, f in enumerate((min, min, max, max)))
        for image in ticks:
            for box in ((left, 0, right, top), (left, bottom, right, 280)):
                self.assertEqual(image.convert("L").crop(box).getextrema(), (255, 255))

    def test_midnight_countdown_follows_the_clock(self):
        piece = prepare.load_piece("pixel_midnight")

        def at(*when):
            return piece.moment(datetime(*when, tzinfo=timezone.utc))

        place, left, year = at(2026, 12, 31, 14, 30)
        self.assertEqual((place.city, left, year), ("Tokyo", 1800, 2027))
        self.assertEqual(at(2026, 12, 31, 15, 2)[:2], (place, -120))  # celebrating
        self.assertEqual(at(2026, 12, 31, 15, 10)[0].city, "Beijing")
        self.assertEqual(at(2026, 12, 31, 18, 10)[0].city, "New Delhi")  # half-hour zone
        self.assertEqual((at(2027, 1, 1, 10, 59)[0].city, at(2027, 1, 1, 12, 0)[2]), ("Pago Pago", 2028))
        self.assertEqual([p.offset for p in piece.PLACES], sorted((p.offset for p in piece.PLACES), reverse=True))
        for seconds, words, hold in ((62.6, "1:00", 10), (63.1, "2\nMIN", 0.5), (3602.6, "60\nMIN", 60), (7232.6, "2 H\n1 MIN", 30)):
            shown, wait, _ = piece.countdown(seconds)
            self.assertEqual(shown, words)
            self.assertAlmostEqual(wait, hold, places=3)

    def test_wait_returns_early_for_art(self):
        self.store.submit("x", self.frames(1), None, None)
        started = time.monotonic()
        ArtPlayer(self.settings, FakeDisplay()).wait(5)
        self.assertLess(time.monotonic() - started, 1)

    def test_nothing_queued_leaves_display_alone(self):
        display = FakeDisplay()
        self.assertFalse(ArtPlayer(self.settings, display).play_pending())
        self.assertEqual(display.calls, [])

    def test_every_piece_renders_at_the_size_it_is_given(self):
        for name in prepare.list_pieces():
            with self.subTest(piece=name):
                piece = prepare.load_piece(name)
                self.assertTrue(piece.TITLE)
                list(prepare.open_piece(name, self.settings))  # raises if GRAY is set on an animation
                count = 0
                for image, ms in piece.render(321, 247):
                    count += 1
                    self.assertEqual(image.size, (321, 247))
                    self.assertIn(image.mode, ("1", "L"))
                    self.assertGreater(ms, 0)
                self.assertTrue(1 <= count <= prepare.MAX_FRAMES)
                self.assertTrue(0 <= getattr(piece, "STILL", 0) < count)

    def test_area_command_updates_env_file(self):
        settings = Settings()
        settings.project_root = self.dir
        settings.display_width, settings.display_height = 200, 100
        env = self.dir / ".env"
        env.write_text("DAKBOARD_URL=x\n# VISIBLE_INSET_LEFT=0\nVISIBLE_INSET_TOP=3\n")
        with mock.patch.object(dash_art, "load_settings", return_value=settings):
            dash_art.main(["area", "1", "2", "3", "4"])
            with self.assertRaises(ValueError):
                dash_art.main(["area", "150", "2", "60", "4"])
        self.assertEqual(env.read_text().splitlines(), [
            "DAKBOARD_URL=x", "VISIBLE_INSET_LEFT=1", "VISIBLE_INSET_TOP=2",
            "VISIBLE_INSET_RIGHT=3", "VISIBLE_INSET_BOTTOM=4"])


if __name__ == "__main__":
    unittest.main()
