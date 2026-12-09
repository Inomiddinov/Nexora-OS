from pathlib import Path
from PyQt6.QtWidgets import QComboBox
from i18n import tr
from settings import read
from shortcuts import change


def build(w):
    w.label("Connections and sound")
    row = w.row()
    for label, app in [
        ("Wi-Fi", "nm-connection-editor"),
        ("Bluetooth", "blueman-manager"),
        ("Audio", "pavucontrol"),
    ]:
        w.button(label, lambda a=app: w.launch(a), row)
    row = w.row()
    for label, arg in [("Dimmer", "5%-"), ("Brighter", "5%+")]:
        w.button(label, lambda a=arg: w.run(["brightnessctl", "set", a]), row)
    for label, arg in [("Previous", "previous"), ("Play / pause", "play-pause"), ("Next", "next")]:
        w.button(label, lambda a=arg: w.run(["playerctl", a]), row)
    w.label("Touch and display")
    row = w.row()
    for name, op in [("Laptop", "laptop"), ("Tablet", "tablet"), ("Automatic", "auto")]:
        w.button(name, lambda a=op: w.run(["nexora-action", a]), row)
    row = w.row()
    for name, op in [("Rotate", "rotate"), ("Rotation lock", "rotation-lock"), ("Keyboard", "keyboard")]:
        w.button(name, lambda a=op: w.run(["nexora-action", a]), row)
    w.button("Toggle touchscreen edge swipe", lambda: w.run(["nexora-action", "edge-swipe"]))
    scale = QComboBox()
    for value in ("auto", "1", "1.25", "1.5", "2"):
        scale.addItem(tr(value), value)
    scale.setCurrentIndex(scale.findData(read()["scale"]))
    row = w.row()
    row.addWidget(scale)
    w.button("Apply display scale", lambda: w.run(["nexora-action", "scale", scale.currentData()]), row)
    w.label("Power profile")
    row = w.row()
    for name in ("power-saver", "balanced", "performance"):
        w.button(
            name.capitalize(),
            lambda a=name: w.run(["powerprofilesctl", "set", a], lambda _: w.run(["nexora-action", "effects"])),
            row,
        )
    w.button(
        "Edit advanced compositor settings",
        lambda: w.launch("mousepad", str(Path.home() / ".config/hypr/hyprland.lua")),
    )
    w.button("Keyboard shortcuts", lambda: change(w))
    w.button("Appearance", lambda: w.launch("nexora", "rice-manager"))
    w.button("Battery and hardware", lambda: w.launch("nexora", "system-monitor"))
    row = w.row()
    for name, op in [("Screenshot", "screenshot"), ("Record / stop", "record"), ("Clipboard", "clipboard")]:
        w.button(name, lambda a=op: w.launch("nexora-action", a), row)
