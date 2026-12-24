import json
import sys
from zoneinfo import available_timezones
from PyQt6.QtCore import QProcess
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QWizard,
    QWizardPage,
)
from planner import (
    KEYMAPS, LOCALES, fingerprint, free_ranges, plan, summary, validate_account, validate_passphrase,
)
from i18n import tr

HELPER = "/usr/lib/nexora/install-helper"


class Installer(QWizard):
    def page_form(self, name):
        page = QWizardPage()
        page.setTitle(name)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        scroll.setWidget(body)
        QVBoxLayout(page).addWidget(scroll)
        layout = QFormLayout(body)
        layout.setVerticalSpacing(12)
        self.addPage(page)
        return layout

    def choices(self, values):
        box = QComboBox()
        box.addItems(values)
        return box

    def secret(self):
        edit = QLineEdit()
        edit.setEchoMode(QLineEdit.EchoMode.Password)
        return edit

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Install NEXORA OS")
        self.resize(790, 620)
        self.setOption(QWizard.WizardOption.NoBackButtonOnLastPage)
        self.setStyleSheet("QPushButton,QLineEdit,QComboBox,QSpinBox { min-height: 34px; padding: 2px 8px; }")
        self.disks = []
        self.running = False
        self.finished_ok = False
        form = self.page_form("Install NEXORA OS")
        intro = QLabel(
            "Try the desktop for as long as you like. Installation uses the packages on this medium. You will review the complete disk plan before writing anything."
        )
        intro.setWordWrap(True)
        form.addRow(intro)
        self.lang = self.choices(LOCALES)
        self.zone = self.choices(sorted(available_timezones()))
        self.zone.setCurrentText("UTC")
        self.keys = self.choices(KEYMAPS)
        form.addRow("Installed language", self.lang)
        form.addRow("Time zone", self.zone)
        form.addRow("Keyboard", self.keys)
        wifi = QPushButton("Wi-Fi and network connections")
        wifi.clicked.connect(lambda: QProcess.startDetached("nm-connection-editor", []))
        form.addRow(wifi)

        form = self.page_form("Choose a disk and layout")
        self.disk = QComboBox()
        self.mode = self.choices(["Use unallocated GPT space", "Erase entire disk"])
        self.fs = self.choices(["btrfs", "ext4"])
        self.gap = QComboBox()
        self.start, self.extent = QSpinBox(), QSpinBox()
        for box in (self.start, self.extent):
            box.setRange(0, 2**31 - 1)
            box.setSuffix(" MiB")
        self.enc = QCheckBox("Encrypt the new root partition with LUKS")
        self.passphrase = self.secret()
        self.again = self.secret()
        for key, widget in [
            ("Target disk", self.disk),
            ("Installation type", self.mode),
            ("Free region", self.gap),
            ("Start", self.start),
            ("Size", self.extent),
            ("Filesystem", self.fs),
            ("", self.enc),
            ("Disk passphrase", self.passphrase),
            ("Repeat passphrase", self.again),
        ]:
            form.addRow(key, widget)
        self.inventory_message = QLabel()
        self.inventory_message.setWordWrap(True)
        form.addRow(self.inventory_message)
        self.disk.currentIndexChanged.connect(self.regions)
        self.mode.currentIndexChanged.connect(self.regions)
        self.gap.currentIndexChanged.connect(self.select_gap)
        self.enc.toggled.connect(self.passphrase.setEnabled)
        self.enc.toggled.connect(self.again.setEnabled)
        self.passphrase.setEnabled(False)
        self.again.setEnabled(False)

        form = self.page_form("Create your account")
        self.user = QLineEdit()
        self.password, self.repeat = self.secret(), self.secret()
        form.addRow("Username", self.user)
        form.addRow("Password", self.password)
        form.addRow("Repeat password", self.repeat)
        form = self.page_form("Review all disk operations")
        self.review = QPlainTextEdit()
        self.review.setReadOnly(True)
        self.confirm = QLineEdit()
        form.addRow(self.review)
        form.addRow("Type the confirmation shown above", self.confirm)
        self.page(3).setCommitPage(True)
        self.setButtonText(QWizard.WizardButton.CommitButton, "Install NEXORA OS")
        form = self.page_form("Installation progress")
        self.progress = QPlainTextEdit()
        self.progress.setReadOnly(True)
        self.progress.setMaximumBlockCount(600)
        form.addRow(self.progress)
        self.reboot = QPushButton("Restart computer")
        self.reboot.clicked.connect(lambda: QProcess.startDetached("systemctl", ["reboot"]))
        self.reboot.setEnabled(False)
        form.addRow(self.reboot)
        self.currentIdChanged.connect(self.page_changed)
        self.lang.currentTextChanged.connect(self.translate_labels)
        self.translate_labels()

    def translate(self, text):
        return tr(text, LOCALES[self.lang.currentText()])

    def translate_labels(self):
        locale = LOCALES[self.lang.currentText()]
        self.setWindowTitle(self.translate("Install NEXORA OS"))
        for i, title in enumerate(("Use unallocated GPT space", "Erase entire disk")):
            self.mode.setItemText(i, self.translate(title))
        for index in self.pageIds():
            page = self.page(index)
            source = page.property("originalTitle") or page.title()
            page.setProperty("originalTitle", source)
            page.setTitle(tr(source, locale))
            for label in (*page.findChildren(QLabel), *page.findChildren(QCheckBox), *page.findChildren(QPushButton)):
                if label is self.inventory_message:
                    continue
                source = label.property("originalLabel") or label.text()
                label.setProperty("originalLabel", source)
                label.setText(tr(source, locale))
        for key, name in (
            ("NextButton", "Next"),
            ("BackButton", "Back"),
            ("CancelButton", "Cancel"),
            ("CommitButton", "Install NEXORA OS"),
            ("FinishButton", "Finish"),
        ):
            self.setButtonText(getattr(QWizard.WizardButton, key), tr(name, locale))

    def page_changed(self, index):
        if index == 1:
            self.disk.clear()
            self.inventory_message.setText(self.translate("Reading disks…"))
            self.reader = QProcess(self)
            self.reader.finished.connect(self.read_inventory)
            self.reader.errorOccurred.connect(
                lambda _: self.inventory_message.setText(self.translate("Could not start disk inspection"))
            )
            self.reader.start("pkexec", [HELPER, "list"])
        elif index == 3:
            disk = self.disk.currentData()
            self.review.setPlainText(
                summary(disk, self.layout_plan(), self.translate)
                + "\n\n" + self.translate("Account: {name}").format(name=self.user.text())
                + "\n" + self.translate("Time zone: {zone}").format(zone=self.zone.currentText())
                + "\n\n" + self.translate("Type {confirmation}").format(confirmation="INSTALL " + disk["path"])
            )
            self.confirm.clear()
        elif index == 4:
            self.begin_install()

    def read_inventory(self, status, _):
        if status:
            self.inventory_message.setText(bytes(self.reader.readAllStandardError()).decode(errors="replace"))
            return
        self.disks = json.loads(bytes(self.reader.readAllStandardOutput()))
        for d in self.disks:
            self.disk.addItem(f"{d['model']}  ·  {d['bytes'] / 2**30:.1f} GiB  ·  {d['path']}", d)
        self.regions()

    def regions(self):
        d = self.disk.currentData()
        self.gap.clear()
        free = self.mode.currentIndex() == 0
        for control in (self.gap, self.start, self.extent):
            control.setEnabled(free)
        if d:
            for lo, hi in free_ranges(d):
                self.gap.addItem(f"{lo}–{hi} MiB", [lo, hi])
        self.inventory_message.setText(
            self.translate(d["blocked"] or "Existing partitions will be listed at review.")
            if d
            else self.translate("No eligible disk found.")
        )

    def select_gap(self):
        gap = self.gap.currentData()
        self.start.setValue(gap[0] if gap else 0)
        self.extent.setValue(gap[1] - gap[0] if gap else 0)

    def layout_plan(self):
        if not self.disk.currentData():
            raise ValueError("Select a disk")
        return plan(
            self.disk.currentData(),
            ["free", "erase"][self.mode.currentIndex()],
            self.fs.currentText(),
            self.start.value(),
            self.extent.value(),
            self.enc.isChecked(),
        )

    def validateCurrentPage(self):
        try:
            if self.currentId() == 1:
                self.layout_plan()
                if self.enc.isChecked():
                    passphrase = self.passphrase.text()
                    validate_passphrase(passphrase)
                    if passphrase != self.again.text():
                        raise ValueError("Disk passphrases differ")
            if self.currentId() == 2:
                validate_account(
                    self.user.text(),
                    self.password.text(),
                    LOCALES[self.lang.currentText()],
                    self.keys.currentText(),
                )
                if self.password.text() != self.repeat.text():
                    raise ValueError("Passwords differ")
            if self.currentId() == 3 and self.confirm.text() != "INSTALL " + self.disk.currentData()["path"]:
                raise ValueError("Enter the exact confirmation displayed above")
            return not self.running
        except ValueError as error:
            QMessageBox.warning(self, self.translate("Review your choices"), self.translate(str(error)))
            return False

    def begin_install(self):
        self.running = True
        self.button(QWizard.WizardButton.CancelButton).setEnabled(False)
        self.button(QWizard.WizardButton.FinishButton).setEnabled(False)
        request = dict(
            device=fingerprint(self.disk.currentData()),
            mode=["free", "erase"][self.mode.currentIndex()],
            fs=self.fs.currentText(),
            start=self.start.value(),
            extent=self.extent.value(),
            encrypted=self.enc.isChecked(),
            username=self.user.text(),
            password=self.password.text(),
            confirmation=self.confirm.text(),
            timezone=self.zone.currentText(),
            keymap=self.keys.currentText(),
            locale=LOCALES[self.lang.currentText()],
        )
        if request["encrypted"]:
            request["passphrase"] = self.passphrase.text()
        self.job = QProcess(self)
        self.job.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.job.readyReadStandardOutput.connect(
            lambda: self.progress.appendPlainText(
                bytes(self.job.readAllStandardOutput()).decode(errors="replace").rstrip()
            )
        )
        self.job.finished.connect(lambda code, _: self.done_install(code == 0))
        self.job.errorOccurred.connect(lambda _: self.done_install(False))
        self.job.start("pkexec", [HELPER, "install"])
        self.job.write(json.dumps(request).encode())
        self.job.closeWriteChannel()
        for edit in [self.password, self.repeat, self.passphrase, self.again]:
            edit.clear()

    def done_install(self, success):
        self.running = False
        self.finished_ok = success
        self.progress.appendPlainText(
            self.translate("Complete. Remove the installation medium on restart.")
            if success
            else self.translate("Installation failed. Review the log above. The target may be partially installed. Restart the live environment before retrying.")
        )
        self.button(QWizard.WizardButton.FinishButton).setEnabled(True)
        self.reboot.setEnabled(success)

    def reject(self):
        if not self.running:
            super().reject()

    def closeEvent(self, event):
        if self.running:
            event.ignore()
        else:
            super().closeEvent(event)


def main():
    application = QApplication(sys.argv)
    window = Installer()
    window.show()
    sys.exit(application.exec())
