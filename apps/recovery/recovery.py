import time
import shutil
from pathlib import Path
from PyQt6.QtWidgets import QFileDialog
from i18n import tr
from settings import ROOT, STATE, read, write


def build(w):
    def backup():
        dest = STATE / "backups" / f"{time.time_ns()}.json"
        write(dest, read())
        w.message(str(dest))

    def restore():
        file, _ = QFileDialog.getOpenFileName(
            w, tr("Restore desktop settings"), str(STATE / "backups"), tr("Settings (*.json)")
        )
        if file:
            data = read(Path(file))

            def save():
                try:
                    backup()
                except ValueError:
                    damaged = STATE / "backups" / f"damaged-{time.time_ns()}.json"
                    damaged.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT / "settings.json", damaged)
                write(ROOT / "settings.json", data)
                w.run(["nexora-action", "apply"])

            w.confirm("Restore these desktop settings?", save)

    w.button("Back up desktop settings", backup)
    w.button("Restore settings from backup", restore)
    w.button(
        "Restore packaged Hyprland configuration",
        lambda: w.confirm(
            "Keep a dated copy of your current Hyprland configuration and restore the default?",
            lambda: w.run(["nexora-reset-desktop"]),
        ),
    )
    w.button(
        "Create read-only Btrfs root snapshot", lambda: w.run(["pkexec", "/usr/lib/nexora/admin", "snapshot"])
    )
    w.button("Inspect failed system services", lambda: w.run(["systemctl", "--failed", "--no-pager"]))
    w.button(
        "Inspect session errors",
        lambda: w.run(["journalctl", "--user", "-p", "err", "-b", "-n", "80", "--no-pager"]),
    )
    w.button("Recovery instructions", lambda: w.launch("mousepad", "/usr/share/doc/nexora/DESKTOP.md"))
