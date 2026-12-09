from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "desktop"), str(ROOT / "apps")]
import actions
from settings import DEFAULTS


class DisplayTests(unittest.TestCase):
    def test_tablet_panel_exposes_keyboard_and_current_rotation_action(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, patch.object(actions, "ROOT", Path(folder)), patch.object(
            actions, "ASSETS", ROOT / "desktop"
        ), patch.object(actions.sp, "run"), patch.object(actions, "call"):
            for locked, label in ((False, "Lock rotation"), (True, "Unlock rotation")):
                actions.panel({**DEFAULTS, "tablet": True, "rotation_lock": locked})
                cfg = json.loads((Path(folder) / "panel.json").read_text())
                self.assertGreaterEqual(cfg["height"], 48)
                self.assertIn("custom/keyboard", cfg["modules-right"])
                self.assertEqual(cfg["custom/keyboard"]["on-click"], "nexora-action keyboard")
                self.assertEqual(cfg["custom/rotation"]["format"], actions.tr(label))
            actions.panel(DEFAULTS)
            self.assertEqual(json.loads((Path(folder) / "panel.json").read_text()), json.loads(
                (ROOT / "desktop/waybar.json").read_text()
            ))

    def test_no_accelerometer_keeps_switches_and_manual_rotation_available(self):
        sys.path.insert(0, str(ROOT / "tablet-mode"))
        import sensors
        from subprocess import CompletedProcess

        for result in (CompletedProcess([], 0, "b false"), CompletedProcess([], 1, "")):
            with patch.object(sensors, "switches") as switches, patch.object(
                sensors.sp, "run", return_value=result
            ), patch.object(sensors.sp, "Popen") as monitor:
                sensors.main()
                switches.assert_called_once()
                monitor.assert_not_called()
    def test_rotated_internal_panel_and_touch_get_same_transform(self):
        monitors = [{"name": "HDMI-A-1"}, {"name": "eDP-1"}]
        with (
            patch.object(actions, "call", side_effect=[json.dumps(monitors), '{"touch":[{}]}']),
            patch.object(actions, "evaluate") as evaluate,
        ):
            actions.display({**DEFAULTS, "rotation": 3, "scale": "1.25"})
        script = evaluate.call_args.args[0]
        self.assertEqual(script.count('output="eDP-1", transform=3'), 3)
        self.assertIn("scale=1.25", script)
        self.assertNotIn("HDMI", script)

    def test_multiple_touch_devices_require_manual_mapping(self):
        with (
            patch.object(actions, "call", side_effect=['[{"name":"eDP-1"}]', '{"touch":[{},{}]}']),
            patch.object(actions, "evaluate") as evaluate,
        ):
            with self.assertRaisesRegex(ValueError, "Multiple touch"):
                actions.display(DEFAULTS)
            evaluate.assert_not_called()

    def test_monitor_identity_is_checked_before_lua_evaluation(self):
        with (
            patch.object(actions, "call", return_value='[{"name":"not-a-display!"}]'),
            patch.object(actions, "evaluate") as evaluate,
        ):
            with self.assertRaises(ValueError):
                actions.display(DEFAULTS)
            evaluate.assert_not_called()
