"""Tests for dash art. Run with: python -m unittest discover -s src/test -p 'test_dash_art.py'"""

import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image

import dash_art
from art import player as player_module
from art import prepare
from art.player import ArtPlayer
from art.store import ArtStore
from config.settings import Settings


class FakeDisplay:
    def __init__(self, on_fast=None):
        self.calls = []
        self.on_fast = on_fast

    def update(self, image, force_full_refresh=False):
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
        self.settings = SimpleNamespace(temp_dir=self.dir, display_width=200, display_height=100,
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
                count = 0
                for image, ms in piece.render(321, 247):
                    count += 1
                    self.assertEqual(image.size, (321, 247))
                    self.assertIn(image.mode, ("1", "L"))
                    self.assertGreater(ms, 0)
                self.assertTrue(1 <= count <= prepare.MAX_FRAMES)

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
