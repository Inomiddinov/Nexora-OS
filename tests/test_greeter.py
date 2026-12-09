"""Exercise the shipped QML against the file role exposed by SDDM."""

import os
from pathlib import Path
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtCore import QAbstractListModel, QMetaObject, QObject, Qt, QUrl, pyqtSignal, pyqtSlot
    from PyQt6.QtQml import QQmlComponent, QQmlEngine
    from PyQt6.QtWidgets import QApplication
except ImportError:
    QApplication = None


@unittest.skipUnless(QApplication is not None, "Qt QML runtime unavailable")
class Greeter(unittest.TestCase):
    def test_signed_in_session(self):
        class Sessions(QAbstractListModel):
            def roleNames(self):
                return {Qt.ItemDataRole.UserRole + 2: b"file"}

            def rowCount(self, parent):
                return 0 if parent.isValid() else len(self.files)

            def data(self, index, role):
                if role == Qt.ItemDataRole.UserRole + 2:
                    return self.files[index.row()]

        class Login(QObject):
            loginFailed = pyqtSignal()

            @pyqtSlot(str, str, int)
            def login(self, user, password, index):
                self.selected.append(index)

        app = QApplication.instance() or QApplication([])
        qml = Path(__file__).resolve().parents[1] / "branding/sddm/Main.qml"
        for include_nexora in (True, False):
            with self.subTest(include_nexora=include_nexora):
                sessions = Sessions()
                sessions.files = ["/usr/share/wayland-sessions/hyprland.desktop"]
                if include_nexora:
                    sessions.files.append("/usr/share/wayland-sessions/nexora.desktop")
                sddm = Login()
                sddm.selected = []
                engine = QQmlEngine()
                engine.rootContext().setContextProperty("sddm", sddm)
                engine.rootContext().setContextProperty("sessionModel", sessions)
                component = QQmlComponent(engine, QUrl.fromLocalFile(str(qml)))
                self.assertTrue(component.isReady(), component.errorString())
                page = component.create()
                self.assertIsNotNone(page, component.errorString())
                app.processEvents()
                QMetaObject.invokeMethod(page, "login")
                self.assertEqual(sddm.selected, [1] if include_nexora else [])
                del page, component, engine
