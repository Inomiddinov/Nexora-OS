import datetime
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
from settings import ROOT, edit, read
from i18n import tr

ASSETS = Path("/usr/share/nexora")
WALLS = Path("/usr/share/backgrounds/nexora")


def call(*args):
    return sp.check_output(args, text=True).strip()


def evaluate(lua):
    reply = call("hyprctl", "eval", lua)
    if reply not in ("", "ok") and not reply.startswith("ok"):
        raise ValueError(reply)


def unit(name, args):
    sp.run(["systemctl", "--user", "stop", name + ".service"], stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    call("systemd-run", "--user", "--collect", "--unit=" + name, "--", *args)


def panel(data):
    ROOT.mkdir(parents=True, exist_ok=True)
    style = (ASSETS / "waybar.css").read_text()
    tablet = data["tablet"]
    if data["theme"] == "light":
        style += "\nwindow#waybar { background: #e5ece2; color: #1a3337; } #custom-launch, #workspaces button { color: #244844; }"
    if tablet:
        style += "\nbutton, #custom-control, #custom-launch, #custom-laptop, #custom-keyboard, #custom-rotation { min-height: 48px; padding: 0 10px; }"
    (ROOT / "panel.css").write_text(style)
    config = json.loads((ASSETS / "waybar.json").read_text())
    if tablet:
        config["layer"] = "overlay"
        config["height"] = 48
        config["modules-left"] = ["custom/launch", "custom/laptop"]
        config["modules-center"] = []
        config["modules-right"] = ["custom/keyboard", "custom/rotation", "custom/control"]
        for module, label, action in (
            ("laptop", "Laptop", "laptop"), ("keyboard", "Keyboard", "keyboard"),
            ("rotation", "Unlock rotation" if data["rotation_lock"] else "Lock rotation", "rotation-lock"),
        ):
            config["custom/" + module] = {"format": tr(label), "on-click": "nexora-action " + action}
    (ROOT / "panel.json").write_text(json.dumps(config))
    service = "nexora-panel.service"
    if sp.run(["systemctl", "--user", "is-active", "--quiet", service]).returncode == 0:
        call("systemctl", "--user", "kill", "--kill-whom=main", "-s", "SIGUSR2", service)
    else:
        call(
            "systemd-run",
            "--user",
            "--collect",
            "--unit=" + service,
            "--",
            "waybar",
            "-c",
            str(ROOT / "panel.json"),
            "-s",
            str(ROOT / "panel.css"),
        )


def display(data):
    monitors = json.loads(call("hyprctl", "-j", "monitors"))
    internal = [m for m in monitors if m["name"].startswith(("eDP-", "LVDS-", "DSI-"))]
    if not internal and len(monitors) == 1:
        internal = monitors
    if len(internal) != 1:
        raise ValueError("Select the internal display by disconnecting additional displays")
    name = internal[0]["name"]
    if not re.fullmatch("[A-Za-z0-9-]+", name):
        raise ValueError("Unsupported output name")
    devices = json.loads(call("hyprctl", "-j", "devices"))
    if len(devices.get("touch", [])) > 1:
        raise ValueError("Multiple touch devices require per-device mapping")
    output = json.dumps(name)
    transform = data["rotation"]
    opts = f"output={output}, transform={transform}"
    scale = json.dumps(data["scale"]) if data["scale"] == "auto" else data["scale"]
    mapping = f"hl.config({{input={{touchdevice={{{opts}}}, tablet={{{opts}}}}}}})"
    evaluate(f'hl.monitor({{{opts}, mode="preferred", position="auto", scale={scale}}}); {mapping}')


def apply():
    data = read()
    effects(data)
    panel(data)
    unit("nexora-wallpaper", ["swaybg", "-i", str(WALLS / (data["wallpaper"] + ".png")), "-m", "fill"])
    call("gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-" + data["theme"])
    call(
        "gsettings",
        "set",
        "org.gnome.desktop.interface",
        "icon-theme",
        "Papirus-" + ("Dark" if data["theme"] == "dark" else "Light"),
    )
    if data["rotation"] or data["scale"] != "auto":
        display(data)


def effects(data):
    profile = sp.run(["powerprofilesctl", "get"], capture_output=True, text=True)
    enabled = str(data["effects"] == "balanced" and profile.stdout.strip() != "power-saver").lower()
    gesture = str(data["gesture"]).lower()
    opacity = data["opacity"] / 100
    evaluate(
        f"hl.config({{animations={{enabled={enabled}}},gestures={{workspace_swipe_touch={gesture}}},"
        f"decoration={{inactive_opacity={opacity},blur={{enabled={enabled}}}}}}})"
    )


def perform(args):
    op = args[0]
    if op == "apply":
        apply()
    elif op == "effects":
        effects(read())
    elif op == "edge-swipe":
        with edit() as data:
            data["gesture"] = not data["gesture"]
            effects(data)
    elif op == "launcher":
        data = read()
        ROOT.mkdir(parents=True, exist_ok=True)
        style = (ASSETS / "launcher.css").read_text()
        if data["tablet"]:
            style += "\n#entry, #input { min-height: 48px; } #text, #input { font-size: 20px; }"
        path = ROOT / "launcher.css"
        path.write_text(style)
        os.execvp(
            "wofi",
            [
                "wofi",
                "--show",
                "drun",
                "--allow-images",
                "--style",
                str(path),
                "--width",
                "80%" if data["tablet"] else "50%",
            ],
        )
    elif op in ("laptop", "tablet", "auto", "switch-on", "switch-off"):
        with edit() as data:
            if op.startswith("switch-"):
                if data["mode"] != "auto":
                    return
                data["tablet"] = op == "switch-on"
            else:
                data["mode"] = op
                data["tablet"] = op == "tablet"
        panel(read())
        if data["tablet"]:
            evaluate(
                'if hl.get_active_window() then hl.dispatch(hl.dsp.window.fullscreen({mode="maximized",action="set"})) end'
            )
        else:
            evaluate(
                'if hl.get_active_window() then hl.dispatch(hl.dsp.window.fullscreen({mode="maximized",action="unset"})) end'
            )
    elif op in ("rotate", "orient", "scale"):
        with edit() as data:
            if op == "orient" and (data["rotation_lock"] or not data["tablet"]):
                return
            if op == "scale":
                if args[1] not in ("auto", "1", "1.25", "1.5", "2"):
                    raise ValueError("Unknown scale")
                data["scale"] = args[1]
            else:
                data["rotation"] = (data["rotation"] + 1) % 4 if op == "rotate" else int(args[1])
                if data["rotation"] not in range(4):
                    raise ValueError("Invalid transform")
            display(data)
    elif op == "rotation-lock":
        with edit() as data:
            data["rotation_lock"] = not data["rotation_lock"]
        if data["tablet"]:
            panel(data)
    elif op == "keyboard":
        bus = ["busctl", "--user"]
        ident = ["sm.puri.OSK0", "/sm/puri/OSK0", "sm.puri.OSK0"]
        visible = call(*bus, "get-property", *ident, "Visible")
        call(*bus, "call", *ident, "SetVisible", "b", "false" if visible.endswith("true") else "true")
    elif op == "lock":
        if Path("/usr/share/nexora-media").exists():
            raise ValueError("Locking becomes available after creating your installed account")
        call("loginctl", "lock-session")
    elif op == "screenshot":
        box = call("slurp")
        dest = Path.home() / "Pictures"
        dest.mkdir(exist_ok=True)
        target = dest / f"Nexora-{datetime.datetime.now():%Y%m%d-%H%M%S-%f}.png"
        call("grim", "-g", box, str(target))
        call("notify-send", "Screenshot saved", str(target))
    elif op == "record":
        name = "nexora-recording.service"
        if sp.run(["systemctl", "--user", "is-active", "--quiet", name]).returncode == 0:
            call("systemctl", "--user", "kill", "-s", "SIGINT", name)
        else:
            dest = Path.home() / "Videos"
            dest.mkdir(exist_ok=True)
            path = dest / f"Nexora-{datetime.datetime.now():%Y%m%d-%H%M%S-%f}.mkv"
            call("systemd-run", "--user", "--collect", "--unit=" + name, "wf-recorder", "-f", str(path))
            call("notify-send", "Recording started", str(path))
    elif op == "clipboard":
        history = sp.check_output(["cliphist", "list"])
        choice = sp.run(["wofi", "--dmenu", "--prompt", "Clipboard"], input=history, capture_output=True)
        if choice.returncode == 0 and choice.stdout:
            blob = sp.run(["cliphist", "decode"], input=choice.stdout, capture_output=True, check=True).stdout
            sp.run(["wl-copy"], input=blob, check=True)
    else:
        raise ValueError("Unknown desktop action")


def main():
    try:
        perform(sys.argv[1:])
    except (sp.SubprocessError, ValueError, OSError, IndexError) as exc:
        sp.run(["notify-send", "NEXORA", str(exc)])
        sys.exit(str(exc))
