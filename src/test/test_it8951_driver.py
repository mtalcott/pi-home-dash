"""Tests for how dashboard updates are sent to the panel. No hardware is needed."""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent))

from PIL import Image, ImageDraw

from config.settings import Settings
from display import it8951_driver as driver_module


class DashboardUpdateTest(unittest.TestCase):
    def calls(self, **env):
        """The panel calls made by one full update and then one regular update."""
        modes = mock.MagicMock()
        modes.DisplayModes.GLR16, modes.DisplayModes.GLD16 = "GLR16", "GLD16"
        panel = mock.MagicMock()
        with mock.patch.dict(os.environ, env), \
                mock.patch.object(driver_module, "IT8951_AVAILABLE", True), \
                mock.patch.object(driver_module, "constants", modes, create=True), \
                mock.patch.object(driver_module.IT8951Driver, "_init_display"):
            settings = Settings()
            settings.display_type = "it8951"
            settings.display_width, settings.display_height = 200, 100
            driver = driver_module.IT8951Driver(settings)
            driver.hardware_initialized, driver.display = True, panel
            for force in (True, False):
                self.assertTrue(driver.update(Image.new("L", (200, 100), 255), force_full_refresh=force))
        return [c for c in panel.mock_calls if c[0] in ("clear", "draw_full", "draw_partial")]

    def test_regular_update_redraws_the_whole_screen_without_a_clear_by_default(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("FULL_SCREEN_UPDATES", None)
            self.assertEqual(self.calls(), [mock.call.clear(), mock.call.draw_full("GLD16"), mock.call.draw_full("GLR16")])

    def test_setting_can_send_only_what_changed(self):
        self.assertEqual(self.calls(FULL_SCREEN_UPDATES="false"),
                         [mock.call.clear(), mock.call.draw_full("GLD16"), mock.call.draw_partial("GLR16")])

    def test_animation_frames_send_only_changed_strips(self):
        size, memory, sent, shown = (400, 300), Image.new("L", (400, 300), 255), [], []
        panel, modes = mock.MagicMock(prev_frame=memory.copy(), frame_buf=memory.copy()), mock.MagicMock()
        panel._get_frame_buf = lambda: panel.frame_buf.copy()

        def load(data, xy, dims, pixel_format):
            sent.append(dims[0] * dims[1])
            memory.paste(Image.frombytes("L", dims, data), xy)

        panel.epd.load_img_area = load
        panel.epd.display_area = lambda xy, dims, mode: shown.append((*xy, xy[0] + dims[0], xy[1] + dims[1]))
        with mock.patch.object(driver_module, "IT8951_AVAILABLE", True), mock.patch.object(driver_module, "STRIP_COST", 500), \
                mock.patch.object(driver_module, "constants", modes, create=True), \
                mock.patch.object(driver_module.IT8951Driver, "_init_display"):
            driver = driver_module.IT8951Driver(mock.MagicMock(display_type="it8951", display_width=size[0], display_height=size[1]))
            driver.hardware_initialized, driver.display = True, panel
            for step in range(4):
                image = Image.new("L", size, 255)
                draw = ImageDraw.Draw(image)
                draw.rectangle((5 + step * 9, 3, 30 + step * 9, 20), fill=0)
                draw.rectangle((350 - step * 9, 280, 390 - step * 9, 299), fill=0)
                self.assertTrue(driver.update_fast(image))
                self.assertEqual(memory.tobytes(), image.tobytes())
            self.assertTrue(driver.update_fast(image))  # nothing changed
        self.assertEqual((len(sent), len(shown)), (8, 4))  # two strips for each frame, and one refresh
        self.assertEqual(shown[0], (0, 0, 392, 300))
        self.assertLess(sum(sent), 4 * 400 * 300 / 10)


if __name__ == "__main__":
    unittest.main()
