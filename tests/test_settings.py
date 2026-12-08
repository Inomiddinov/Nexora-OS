from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "apps")]
import settings
from builddir import manage


class SettingsTests(unittest.TestCase):
    def test_roundtrip_and_legacy_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "profile.json"
            file.write_text('{"theme":"light"}')
            value = settings.read(file)
            self.assertEqual(value["wallpaper"], "Estuary")
            settings.write(file, value)
            self.assertEqual(settings.read(file), value)

    def test_import_rejects_extra_fields_and_wrong_types(self):
        for bad in (
            [],
            {"exec": "run"},
            {"wallpaper": "../../file"},
            {"rotation": True},
            {"theme": None},
            {"tablet": 1},
        ):
            with self.assertRaises(ValueError):
                settings.validate(bad)

    def test_failed_write_preserves_active_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "settings.json"
            settings.write(p, {"theme": "light"})
            with self.assertRaises(ValueError):
                settings.write(p, {"rotation": 12})
            self.assertEqual(settings.read(p)["theme"], "light")

    def test_oversized_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_bytes(b" " * 8193)
            with self.assertRaises(ValueError):
                settings.read(p)


class CleanupTests(unittest.TestCase):
    def test_only_owned_build_tree_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            manage(root, "init")
            (root / "keep").touch()
            manage(root, "clean")
            self.assertTrue((root / "keep").exists())
            self.assertFalse((root / "build").exists())

    def test_unmarked_and_foreign_markers_survive(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            build = root / "build"
            build.mkdir()
            with self.assertRaises(ValueError):
                manage(root, "clean")
            (build / ".nexora-build-root").write_text("foreign")
            with self.assertRaises(ValueError):
                manage(root, "clean")
            self.assertTrue(build.exists())
