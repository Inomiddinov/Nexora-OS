import importlib
import json
import subprocess as sp
import sys
from PyQt6.QtCore import QProcess, Qt
from PyQt6.QtWidgets import (
    QApplication,
    QCalendarWidget,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from settings import read
from i18n import tr

TITLES = {
    "welcome": "Welcome",
    "control-center": "Control Center",
    "store": "Store",
    "rice-manager": "Rice Manager",
    "system-monitor": "System Monitor",
    "recovery": "Recovery",
    "update-manager": "Update Manager",
    "power": "Power",
    "calendar": "Calendar",
    "overview": "Windows",
}


class Window(QMainWindow):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.setWindowTitle("NEXORA " + tr(TITLES[key]))
        self.resize(730, 620)
        self.jobs = set()
        area = QScrollArea()
        area.setWidgetResizable(True)
        self.setCentralWidget(area)
        body = QWidget()
        area.setWidget(body)
        self.box = QVBoxLayout(body)
        self.box.setContentsMargins(26, 22, 26, 22)
        self.box.setSpacing(12)
        heading = QLabel(tr(TITLES[key]))
        heading.setObjectName("heading")
        self.box.addWidget(heading)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumBlockCount(500)
        self.log.setMaximumHeight(150)
        self.log.hide()
        self.theme()
        if key == "calendar":
            self.box.addWidget(QCalendarWidget())
        elif key == "power":
            for label, args in [
                ("Lock", ["nexora-action", "lock"]),
                ("Suspend", ["systemctl", "suspend"]),
                ("Restart", ["systemctl", "reboot"]),
                ("Shut down", ["systemctl", "poweroff"]),
            ]:
                self.button(
                    label, lambda a=args, title=label: self.confirm(tr("{action} now?").format(action=tr(title)), lambda: self.run(a))
                )
        elif key == "overview":
            windows = QListWidget()
            self.box.addWidget(windows)

            def loaded(output):
                for w in json.loads(output):
                    item = QListWidgetItem(f"{w['workspace']['name']}   {w['title']}")
                    item.setData(Qt.ItemDataRole.UserRole, w["address"])
                    windows.addItem(item)

            def focus(item):
                import re

                addr = item.data(Qt.ItemDataRole.UserRole)
                if re.fullmatch("0x[0-9a-fA-F]+", addr):
                    self.run(
                        ["hyprctl", "dispatch", f'hl.dsp.focus({{window="address:{addr}"}})'],
                        lambda _: self.close(),
                    )

            windows.itemActivated.connect(focus)
            windows.itemClicked.connect(focus)
            self.run(["hyprctl", "-j", "clients"], loaded)
        else:
            importlib.import_module(key.replace("-", "_")).build(self)
        self.box.addWidget(self.log)
        self.box.addStretch()

    def theme(self):
        try:
            prefs = read()
            light = prefs["theme"] == "light"
            size = 40 if prefs["tablet"] else 28
        except (ValueError, OSError):
            light = False
            size = 28
        bg, ink, surface, edge = (
            ("#e8efe8", "#172d31", "#f7faf2", "#88a99d")
            if light
            else ("#102329", "#e3f0e9", "#20383b", "#49706a")
        )
        self.setStyleSheet(
            f"QWidget {{background:{bg};color:{ink};font-family:'Noto Sans';font-size:14px}}"
            f"QPushButton,QLineEdit,QComboBox,QListWidget,QPlainTextEdit {{background:{surface};border:1px solid {edge};border-radius:6px;padding:7px}}"
            f"QPushButton {{min-height:{size}px;text-align:left}} QPushButton:pressed {{background:#467e71}} "
            "QLabel#heading {font-size:29px;font-weight:600} QCheckBox {min-height:36px}"
        )

    def label(self, text):
        label = QLabel(tr(text))
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        self.box.addWidget(label)
        return label

    def button(self, title, callback, row=None):
        button = QPushButton(tr(title))
        button.clicked.connect(lambda: self.attempt(callback))
        (row or self.box).addWidget(button)
        return button

    def attempt(self, callback):
        try:
            callback()
        except (OSError, ValueError, sp.SubprocessError) as exc:
            self.message(str(exc))

    def row(self):
        row = QHBoxLayout()
        self.box.addLayout(row)
        return row

    def message(self, text):
        self.log.show()
        self.log.appendPlainText(tr(text))

    def launch(self, *args):
        success, _pid = QProcess.startDetached(args[0], list(args[1:]))
        if not success:
            self.message(tr("Could not start {program}").format(program=args[0]))

    def confirm(self, title, callback):
        dialog = QMessageBox(QMessageBox.Icon.Question, self.windowTitle(), tr(title),
                             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, self)
        for role, label in ((QMessageBox.StandardButton.Yes, "Yes"), (QMessageBox.StandardButton.No, "No")):
            dialog.button(role).setText(tr(label))
        dialog.setDefaultButton(QMessageBox.StandardButton.No)
        if dialog.exec() == QMessageBox.StandardButton.Yes:
            callback()

    def run(self, args, callback=None, accepted=(0,), on_error=None):
        job = QProcess(self)
        self.jobs.add(job)
        buffer = []
        job.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)

        def drain():
            chunk = bytes(job.readAllStandardOutput()).decode(errors="replace")
            if callback:
                buffer.append(chunk)
            elif chunk.strip():
                self.message(chunk.rstrip())

        def finish(code, _):
            drain()
            self.jobs.discard(job)
            result = "".join(buffer)
            if code not in accepted:
                self.message(result.strip() or tr("{program} exited with status {code}").format(program=args[0], code=code))
                if on_error:
                    on_error()
            elif callback:
                self.attempt(lambda: callback(result))
            else:
                self.message("Completed")
            job.deleteLater()

        job.readyReadStandardOutput.connect(drain)
        job.finished.connect(finish)

        def failed(error):
            if error == QProcess.ProcessError.FailedToStart:
                self.jobs.discard(job)
                self.message(job.errorString())
                if on_error:
                    on_error()
                job.deleteLater()

        job.errorOccurred.connect(failed)
        job.start(args[0], list(args[1:]))

    def closeEvent(self, event):
        if self.jobs:
            self.message("Wait for the running operation to finish.")
            event.ignore()
        else:
            super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    key = sys.argv[1] if len(sys.argv) == 2 else "welcome"
    if key not in TITLES:
        sys.exit("Unknown NEXORA application")
    window = Window(key)
    window.show()
    sys.exit(app.exec())
