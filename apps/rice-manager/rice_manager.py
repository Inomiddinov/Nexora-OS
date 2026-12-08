import time
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFileDialog, QLabel, QComboBox
from settings import STATE, edit, read, write


def build(w):
    data = read()
    preview = QLabel()
    preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    w.box.addWidget(preview)
    walls = QComboBox()
    walls.addItems(["Estuary", "Daybreak"])
    walls.setCurrentText(data["wallpaper"])

    def show(name):
        pix = QPixmap("/usr/share/backgrounds/nexora/" + name + ".png")
        if not pix.isNull():
            preview.setPixmap(pix.scaledToWidth(390, Qt.TransformationMode.SmoothTransformation))

    walls.currentTextChanged.connect(show)
    show(walls.currentText())
    w.box.addWidget(walls)
    theme = QComboBox()
    theme.addItems(["dark", "light"])
    theme.setCurrentText(data["theme"])
    effects = QComboBox()
    effects.addItems(["balanced", "reduced"])
    effects.setCurrentText(data["effects"])
    row = w.row()
    row.addWidget(theme)
    row.addWidget(effects)
    opacity = QComboBox()
    for level in (90, 95, 100):
        opacity.addItem(f"Inactive windows · {level}% opacity", level)
    opacity.setCurrentIndex(opacity.findData(data["opacity"]))
    w.box.addWidget(opacity)

    def apply(new):
        write(STATE / "backups" / f"{time.time_ns()}.json", read())
        with edit() as current:
            current.update(new)
        w.theme()
        w.run(["nexora-action", "apply"])

    w.button(
        "Apply appearance",
        lambda: apply(
            dict(
                theme=theme.currentText(),
                wallpaper=walls.currentText(),
                effects=effects.currentText(),
                opacity=opacity.currentData(),
            )
        ),
    )

    def transfer(save):
        dialog = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
        filename, _ = dialog(w, "NEXORA theme", str(Path.home()), "NEXORA JSON (*.json)")
        if filename:
            if save:
                write(Path(filename), read())
            else:
                apply(read(Path(filename)))

    row = w.row()
    w.button("Import", lambda: transfer(False), row)
    w.button("Export", lambda: transfer(True), row)
    w.button("Restore previous settings", lambda: w.launch("nexora", "recovery"), row)
