"""Assemble files at their FHS destinations. Live-only components have a separate pass."""

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
APPS = {
    "welcome": ("Welcome", "Xush kelibsiz", "Добро пожаловать"),
    "control-center": ("Control Center", "Boshqaruv markazi", "Центр управления"),
    "store": ("Store", "Ilovalar do‘koni", "Магазин"),
    "rice-manager": ("Rice Manager", "Ko‘rinish sozlamalari", "Оформление"),
    "system-monitor": ("System Monitor", "Tizim monitori", "Системный монитор"),
    "recovery": ("Recovery", "Tiklash", "Восстановление"),
    "update-manager": ("Update Manager", "Yangilanishlar", "Обновления"),
}


def stage(kind, dest):
    dest.mkdir(parents=True, exist_ok=True)

    def path(name):
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        return target

    def put(src, name, mode=0o644):
        target = path(name)
        shutil.copyfile(ROOT / src, target)
        target.chmod(mode)

    def write(name, data, mode=0o644):
        target = path(name)
        target.write_text(data.rstrip() + "\n", encoding="utf8", newline="\n")
        target.chmod(mode)

    def desktop(name, labels, command):
        en, uz, ru = labels
        write(
            "usr/share/applications/" + name + ".desktop",
            f"""[Desktop Entry]
Type=Application
Name=NEXORA {en}
Name[uz]=NEXORA {uz}
Name[ru]=NEXORA {ru}
Exec={command}
Icon=nexora
Terminal=false
Categories=System;
""",
        )

    def script(name, module):
        write(
            "usr/bin/" + name,
            f"""#!/usr/bin/python -I
import sys
sys.path.insert(0, "/usr/lib/nexora")
from {module} import main
main()
""",
            0o755,
        )

    if kind == "common":
        put("LICENSE", "usr/share/licenses/nexora-desktop/LICENSE")
        put("configs/os-release", "usr/share/nexora/os-release")
        put("configs/nftables.conf", "usr/share/nexora/nftables.conf")
        put("configs/zram.conf", "usr/lib/systemd/zram-generator.conf.d/70-nexora.conf")
        put("configs/org.nexora.admin.policy", "usr/share/polkit-1/actions/org.nexora.admin.policy")
        put("packages/desktop.list", "usr/share/nexora/desktop.list")
        put("desktop/nexora.desktop", "usr/share/wayland-sessions/nexora.desktop")
        put("desktop/nexora-session", "usr/bin/nexora-session", 0o755)
        put("desktop/nexora-reset-desktop", "usr/bin/nexora-reset-desktop", 0o755)
        put("apps/admin", "usr/lib/nexora/admin", 0o755)
        for source in (
            "apps/ui.py",
            "apps/settings.py",
            "apps/i18n.py",
            "apps/shortcuts.py",
            "desktop/actions.py",
            "tablet-mode/sensors.py",
        ):
            put(source, "usr/lib/nexora/" + Path(source).name)
        for f in (
            "hyprland.lua",
            "hyprlock.conf",
            "hypridle.conf",
            "waybar.json",
            "waybar.css",
            "launcher.css",
        ):
            put("desktop/" + f, "usr/share/nexora/" + f)
        for key, labels in APPS.items():
            module = key.replace("-", "_") + ".py"
            put(f"apps/{key}/{module}", "usr/lib/nexora/" + module)
            desktop("nexora-" + key, labels, "nexora " + key)
        script("nexora", "ui")
        script("nexora-action", "actions")
        put("branding/logos/nexora.svg", "usr/share/icons/hicolor/scalable/apps/nexora.svg")
        put("branding/sounds/login.wav", "usr/share/sounds/nexora/login.wav")
        for wall in ("Estuary", "Daybreak"):
            put(f"branding/wallpapers/{wall}.png", f"usr/share/backgrounds/nexora/{wall}.png")
        for f in ("nexora.script", "nexora.plymouth", "mark.png"):
            put("branding/plymouth/" + f, "usr/share/plymouth/themes/nexora/" + f)
        put("branding/grub/theme.txt", "usr/share/grub/themes/nexora/theme.txt")
        for f in ("metadata.desktop", "Main.qml", "Keyboard.qml"):
            put("branding/sddm/" + f, "usr/share/sddm/themes/nexora/" + f)
        write(
            "etc/sddm.conf.d/50-nexora.conf",
            "[Theme]\nCurrent=nexora\n[General]\nInputMethod=qtvirtualkeyboard",
        )
        for doc in ("DESKTOP.md", "HARDWARE.md", "QA.md", "BUILD.md", "INSTALL.en.md", "INSTALL.uz.md"):
            put("docs/" + doc, "usr/share/doc/nexora/" + doc)
        put("scripts/guest-check.py", "usr/share/doc/nexora/guest-check.py")
    elif kind == "live":
        put("installer/planner.py", "usr/lib/nexora/planner.py")
        put("installer/gui.py", "usr/lib/nexora/gui.py")
        put("installer/install-helper", "usr/lib/nexora/install-helper", 0o755)
        put("installer/finalize.sh", "usr/share/nexora-media/finalize.sh")
        put("archiso/live-setup.sh", "usr/share/nexora-media/live-setup.sh")
        put("installer/org.nexora.install.policy", "usr/share/polkit-1/actions/org.nexora.install.policy")
        put("installer/49-nexora-live.rules", "usr/share/polkit-1/rules.d/49-nexora-live.rules")
        script("nexora-install", "gui")
        desktop(
            "nexora-install",
            ("Install NEXORA OS", "NEXORA OS o‘rnatish", "Установить NEXORA OS"),
            "nexora-install",
        )
        write("etc/hostname", "nexora-live")
        write("etc/locale.conf", "LANG=C.UTF-8")
        path("etc/localtime").symlink_to("/usr/share/zoneinfo/UTC")
        write(
            "etc/sddm.conf.d/90-nexora-live.conf",
            "[Autologin]\nUser=live\nSession=nexora.desktop\nRelogin=false",
        )
        write(
            "etc/mkinitcpio.conf.d/archiso.conf",
            "HOOKS=(base udev microcode modconf kms plymouth memdisk archiso archiso_loop_mnt block filesystems keyboard)\nCOMPRESSION=zstd",
        )
        write("etc/plymouth/plymouthd.conf", "[Daemon]\nTheme=nexora")
        put("archiso/pacman-init.service", "etc/systemd/system/pacman-init.service")
        put("archiso/nexora-live.service", "etc/systemd/system/nexora-live.service")
        for unit in (
            "pacman-init.service",
            "nexora-live.service",
            "NetworkManager.service",
            "bluetooth.service",
            "nftables.service",
        ):
            base = "/etc" if unit in ("pacman-init.service", "nexora-live.service") else "/usr/lib"
            path("etc/systemd/system/multi-user.target.wants/" + unit).symlink_to(
                base + "/systemd/system/" + unit
            )
        path("etc/systemd/system/display-manager.service").symlink_to("/usr/lib/systemd/system/sddm.service")
        path("etc/systemd/system/default.target").symlink_to("/usr/lib/systemd/system/graphical.target")
        path("etc/systemd/system/getty.target.wants/getty@tty2.service").symlink_to(
            "/usr/lib/systemd/system/getty@.service"
        )
        for tty in ("tty1", "tty2"):
            write(
                f"etc/systemd/system/getty@{tty}.service.d/live.conf",
                "[Unit]\nRequires=nexora-live.service\nAfter=nexora-live.service\n[Service]\nExecStart=\nExecStart=-/sbin/agetty --autologin live --noclear %I linux",
            )
        write(
            "etc/systemd/system/sddm.service.d/live.conf",
            "[Unit]\nRequires=nexora-live.service\nAfter=nexora-live.service",
        )
    else:
        raise ValueError("Expected common or live")


if __name__ == "__main__":
    stage(sys.argv[1], Path(sys.argv[2]))
