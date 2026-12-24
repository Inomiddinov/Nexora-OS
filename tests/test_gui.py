"""Headless Qt tests. No test invokes an actual installer or package operation."""

import json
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

    def test_encrypted_disk_page_rejects_invalid_passphrases_before_review(self):
        from gui import Installer
        from test_planner import disk

        with patch.object(Installer, "page_changed"), patch.object(QMessageBox, "warning") as warning:
            w = Installer()
            self.addCleanup(w.close)
            w.show()
            w.next()
            w.disk.addItem("Virtual disk", disk())
            w.mode.setCurrentIndex(1)
            w.enc.setChecked(True)
            length_error = "Use a disk passphrase of 12–256 characters"
            for value, message in (
                ("x" * 11, length_error),
                ("x" * 257, length_error),
                ("test-only\nsecret", "Disk passphrases cannot contain line breaks or NUL characters"),
            ):
                with self.subTest(length=len(value)):
                    warning.reset_mock()
                    w.passphrase.setText(value)
                    w.again.setText(value)
                    w.next()
                    self.assertEqual(w.currentId(), 1)
                    warning.assert_called_once()
                    self.assertEqual(warning.call_args.args[2], message)

            w.passphrase.setText("x" * 12)
            w.again.setText(w.passphrase.text())
            self.assertTrue(w.validateCurrentPage())
            w.passphrase.setText("x" * 256)
            w.again.setText("y" * 256)
            self.assertFalse(w.validateCurrentPage())
            self.assertEqual(warning.call_args.args[2], "Disk passphrases differ")
            w.again.setText(w.passphrase.text())
            self.assertTrue(w.validateCurrentPage())
            w.enc.setChecked(False)
            w.again.clear()
            self.assertTrue(w.validateCurrentPage())

    def test_install_request_only_sends_passphrase_when_encrypted(self):
        from gui import HELPER, Installer
        from test_planner import disk

        value = " " + "\U0001f511" * 10 + " "
        for encrypted in (True, False):
            with self.subTest(encrypted=encrypted), patch("gui.QProcess") as process:
                w = Installer()
                self.addCleanup(w.close)
                w.disk.addItem("Virtual disk", disk())
                w.enc.setChecked(True)
                w.passphrase.setText(value)
                w.again.setText(value)
                w.enc.setChecked(encrypted)
                w.begin_install()
                w.done_install(True)
                job = process.return_value
                job.start.assert_called_once_with("pkexec", [HELPER, "install"])
                job.write.assert_called_once()
                request = json.loads(job.write.call_args.args[0])
                self.assertIs(request["encrypted"], encrypted)
                if encrypted:
                    self.assertEqual(request["passphrase"], value)
                else:
                    self.assertNotIn("passphrase", request.keys())
                self.assertEqual(w.passphrase.text(), "")
                self.assertEqual(w.again.text(), "")

    def test_cancel_before_commit_does_not_submit(self):
        from gui import Installer

        with patch.object(Installer, "begin_install") as begin:
            w = Installer()
            w.show()
            w.reject()
            begin.assert_not_called()
            self.assertFalse(w.isVisible())

    def test_installer_language_switch_preserves_layout_and_confirmation(self):
        from gui import Installer
        from planner import LOCALES
        from test_planner import disk
        from i18n import tr

        with patch.object(Installer, "page_changed"):
            w = Installer()
            w.disk.addItem("fixture", disk())
            w.mode.setCurrentIndex(1)
            w.fs.setCurrentText("ext4")
            baseline = w.layout_plan()
            for language in ("Русский", "O‘zbekcha", "English"):
                w.lang.setCurrentText(language)
                locale = LOCALES[language]
                self.assertEqual(w.mode.currentText(), tr("Erase entire disk", locale))
                self.assertEqual(w.enc.text(), tr("Encrypt the new root partition with LUKS", locale))
                self.assertEqual(w.windowTitle(), tr("Install NEXORA OS", locale))
                self.assertEqual(w.layout_plan(), baseline)
                self.assertIn("INSTALL /dev/vda", tr("Type {confirmation}", locale).format(confirmation="INSTALL /dev/vda"))
            w.close()

    def test_localized_appearance_keeps_canonical_values(self):
        from PyQt6.QtWidgets import QComboBox
        from ui import Window
        from settings import DEFAULTS
        from i18n import tr

        for locale in ("uz_UZ", "ru_RU"):
            with patch.dict(os.environ, LC_ALL=locale), patch("rice_manager.read", return_value=DEFAULTS.copy()):
                w = Window("rice-manager")
                for value in ("Estuary", "dark", "balanced"):
                    box = next(b for b in w.findChildren(QComboBox) if b.findData(value) >= 0)
                    self.assertEqual(box.currentText(), tr(value))
                    self.assertEqual(box.currentData(), value)
                w.close()

    def test_all_seven_apps_render_translated_controls(self):
        from PyQt6.QtWidgets import QAbstractButton, QLabel
        from i18n import TEXT, tr
        from ui import TITLES, Window

        for locale in ("uz_UZ", "ru_RU"):
            with patch.dict(os.environ, LC_ALL=locale):
                for key in ("welcome", "control-center", "store", "rice-manager", "system-monitor",
                            "recovery", "update-manager"):
                    with self.subTest(locale=locale, window=key):
                        w = Window(key)
                        self.assertEqual(w.windowTitle(), "NEXORA " + tr(TITLES[key]))
                        for widget in (*w.findChildren(QAbstractButton), *w.findChildren(QLabel)):
                            text = widget.text()
                            if text in TEXT:
                                self.assertEqual(text, tr(text))
                        w.close()
