"""Validated data shared by desktop controls, theme import and tablet services."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import tempfile
from i18n import tr

ROOT = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "nexora"
STATE = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state")) / "nexora"
DEFAULTS = {
    "theme": "dark",
    "wallpaper": "Estuary",
    "effects": "balanced",
    "mode": "auto",
    "tablet": False,
    "rotation": 0,
    "rotation_lock": False,
    "scale": "auto",
    "gesture": True,
    "opacity": 100,
}
CHOICES = {
    "theme": ("dark", "light"),
    "wallpaper": ("Estuary", "Daybreak"),
    "effects": ("balanced", "reduced"),
    "mode": ("auto", "laptop", "tablet"),
    "rotation": (0, 1, 2, 3),
    "scale": ("auto", "1", "1.25", "1.5", "2"),
    "opacity": (90, 95, 100),
}


def validate(data):
    if not isinstance(data, dict) or data.keys() - DEFAULTS.keys():
        raise ValueError("Unrecognized desktop settings")
    result = {**DEFAULTS, **data}
    for key, value in result.items():
        if type(value) is not type(DEFAULTS[key]) or (key in CHOICES and value not in CHOICES[key]):
            raise ValueError(tr("Invalid setting: {key}").format(key=key))
    return result


def read(path=None):
    p = path or ROOT / "settings.json"
    if not p.exists() and path is None:
        return DEFAULTS.copy()
    if p.stat().st_size > 8192:
        raise ValueError("Settings file is too large")
    return validate(json.loads(p.read_text(encoding="utf8")))


def write(path, data):
    data = validate(data)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
        json.dump(data, f, indent=2)
        temp = f.name
    os.replace(temp, path)


@contextmanager
def edit():
    import fcntl

    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / "settings.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read()
        yield data
        write(ROOT / "settings.json", data)
