"""Tests for how dashboard updates are sent to the panel. No hardware is needed."""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent))

from PIL import Image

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

    def test_regular_update_sends_only_what_changed_by_default(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("FULL_SCREEN_UPDATES", None)
            self.assertEqual(self.calls(), [mock.call.clear(), mock.call.draw_full("GLD16"), mock.call.draw_partial("GLR16")])

    def test_setting_redraws_the_whole_screen_without_a_clear(self):
        self.assertEqual(self.calls(FULL_SCREEN_UPDATES="true"),
                         [mock.call.clear(), mock.call.draw_full("GLD16"), mock.call.draw_full("GLR16")])


if __name__ == "__main__":
    unittest.main()
