import os
import string
import tempfile
from PyQt6.QtWidgets import QComboBox, QDialog, QDialogButtonBox, QFormLayout
from i18n import tr
from settings import ROOT

ACTIONS = ("browser", "files", "terminal", "settings", "keyboard", "screenshot")


def load(path):
    bindings = {}
    if path.is_file():
        for line in path.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[0] in ACTIONS and parts[1] in list(string.ascii_uppercase):
                bindings[parts[0]] = parts[1]
    return bindings


def change(w):
    path = ROOT / "shortcuts"
    bindings = load(path)
    dialog = QDialog(w)
    dialog.setWindowTitle(tr("Keyboard shortcuts"))
    form = QFormLayout(dialog)
    selectors = {}
    for name in ACTIONS:
        selector = QComboBox()
        selector.addItem(tr("Off"), "")
        for key in string.ascii_uppercase:
            selector.addItem("Super + Alt + " + key, key)
        selector.setCurrentIndex(max(0, selector.findData(bindings.get(name, ""))))
        form.addRow(tr(name.capitalize()), selector)
        selectors[name] = selector
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
    for role, label in ((QDialogButtonBox.StandardButton.Save, "Save"), (QDialogButtonBox.StandardButton.Cancel, "Cancel")):
        buttons.button(role).setText(tr(label))
    form.addRow(buttons)
    buttons.rejected.connect(dialog.reject)

    def save():
        selected = {name: field.currentData() for name, field in selectors.items() if field.currentData()}
        if len(selected) != len(set(selected.values())):
            raise ValueError("Choose a different key for each action")
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
            for action, key in selected.items():
                f.write(f"{action} {key}\n")
            temp = f.name
        os.replace(temp, path)
        dialog.accept()
        w.run(["hyprctl", "reload"])

    buttons.accepted.connect(lambda: w.attempt(save))
    dialog.exec()
