"""Headless Qt tests. No test invokes an actual installer or package operation."""

import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(ROOT / "apps"),
    str(ROOT / "installer"),
    *(str(p) for p in (ROOT / "apps").iterdir() if p.is_dir()),
]
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtWidgets import QApplication, QMessageBox
except ImportError:
    QApplication = None


@unittest.skipUnless(QApplication is not None, "Qt runtime unavailable")
class NativeWindows(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_all_seven_native_windows(self):
        from ui import Window
        from settings import DEFAULTS
        from unittest.mock import patch

        with patch("ui.read", return_value=DEFAULTS.copy()):
            for name in (
                "welcome",
                "control-center",
                "store",
                "rice-manager",
                "system-monitor",
                "recovery",
                "update-manager",
            ):
                with self.subTest(name=name):
                    w = Window(name)
                    w.show()
                    self.app.processEvents()
                    self.assertTrue(w.isVisible())
                    self.assertTrue(w.findChildren(QMessageBox) == [])
                    w.close()

    def test_installer_requires_exact_disk_confirmation(self):
        from gui import Installer
        from test_planner import disk

        with patch.object(Installer, "page_changed"), patch.object(QMessageBox, "warning"):
            w = Installer()
            w.show()
            w.next()
            self.assertFalse(w.validateCurrentPage())
            w.disk.addItem("Virtual disk", disk())
            w.mode.setCurrentIndex(1)
            w.next()
            w.user.setText("testuser")
            w.password.setText("test-only-secret")
            w.repeat.setText("test-only-secret")
            w.next()
            self.assertEqual(w.currentId(), 3)
            w.confirm.setText("INSTALL /dev/vdb")
            self.assertFalse(w.validateCurrentPage())
            w.confirm.setText("INSTALL /dev/vda")
            self.assertTrue(w.validateCurrentPage())
            w.close()

    def test_cancel_before_commit_does_not_submit(self):
        from gui import Installer

        with patch.object(Installer, "begin_install") as begin:
            w = Installer()
            w.show()
            w.reject()
            begin.assert_not_called()
            self.assertFalse(w.isVisible())
