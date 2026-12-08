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
