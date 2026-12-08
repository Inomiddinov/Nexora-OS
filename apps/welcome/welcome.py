from pathlib import Path
import platform
from settings import STATE


def build(w):
    w.label(f"{platform.machine()}   ·   Linux {platform.release()}")
    if Path("/usr/bin/nexora-install").is_file():
        w.button("Install NEXORA OS", lambda: w.launch("nexora-install"))
    w.label(
        "Open applications with Super + Space. Touch Settings in the panel to change input mode, rotate the display or open the keyboard."
    )
    for label, page in [
        ("Choose your wallpaper and theme", "rice-manager"),
        ("Set up touch and networking", "control-center"),
        ("Browse software", "store"),
        ("Check for full system updates", "update-manager"),
        ("Inspect this computer", "system-monitor"),
    ]:
        w.button(label, lambda key=page: w.launch("nexora", key))

    def complete():
        STATE.mkdir(parents=True, exist_ok=True)
        (STATE / "introduced").touch()
        w.close()

    w.button("Finish setup", complete)
