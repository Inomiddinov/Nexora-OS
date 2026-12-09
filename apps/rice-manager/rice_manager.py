import time
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QFileDialog, QLabel, QComboBox
from i18n import tr
from settings import STATE, edit, read, write


def build(w):
    data = read()
    preview = QLabel()
    preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
    w.box.addWidget(preview)
    walls = QComboBox()
    for name in ("Estuary", "Daybreak"):
        walls.addItem(tr(name), name)
    walls.setCurrentIndex(walls.findData(data["wallpaper"]))

    def show(name):
        pix = QPixmap("/usr/share/backgrounds/nexora/" + name + ".png")
        if not pix.isNull():
            preview.setPixmap(pix.scaledToWidth(390, Qt.TransformationMode.SmoothTransformation))

    walls.currentIndexChanged.connect(lambda _: show(walls.currentData()))
    show(walls.currentData())
    w.box.addWidget(walls)
    theme = QComboBox()
    for value in ("dark", "light"):
        theme.addItem(tr(value), value)
    theme.setCurrentIndex(theme.findData(data["theme"]))
    effects = QComboBox()
    for value in ("balanced", "reduced"):
        effects.addItem(tr(value), value)
    effects.setCurrentIndex(effects.findData(data["effects"]))
    row = w.row()
    row.addWidget(theme)
    row.addWidget(effects)
    opacity = QComboBox()
    for level in (90, 95, 100):
        opacity.addItem(tr("Inactive windows · {level}% opacity").format(level=level), level)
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
                theme=theme.currentData(),
                wallpaper=walls.currentData(),
                effects=effects.currentData(),
                opacity=opacity.currentData(),
            )
        ),
    )

    def transfer(save):
        dialog = QFileDialog.getSaveFileName if save else QFileDialog.getOpenFileName
        filename, _ = dialog(w, tr("NEXORA theme"), str(Path.home()), tr("NEXORA JSON (*.json)"))
        if filename:
            if save:
                write(Path(filename), read())
            else:
                apply(read(Path(filename)))

    row = w.row()
    w.button("Import", lambda: transfer(False), row)
    w.button("Export", lambda: transfer(True), row)
    w.button("Restore previous settings", lambda: w.launch("nexora", "recovery"), row)
