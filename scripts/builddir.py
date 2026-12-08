"""Create and clean only this checkout's build tree."""

import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def manage(root, action):
    path = root / "build"
    stamp = path / ".nexora-build-root"
    if path.is_symlink() or path.resolve() != root / "build":
        raise ValueError("Build path redirects outside the checkout")
    if not path.exists():
        if action == "clean":
            return
        path.mkdir()
        stamp.write_text(str(root))
    if stamp.is_symlink() or not stamp.is_file() or stamp.read_text() != str(root):
        raise ValueError("Existing build directory lacks this checkout's ownership marker")
    if action == "clean":
        if os.name == "posix":
            import re

            mounts = Path("/proc/self/mountinfo").read_text().splitlines()
            for entry in mounts:
                location = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), entry.split()[4]))
                if location == path or path in location.parents:
                    raise ValueError(f"Unmount {location} before cleaning")
        shutil.rmtree(path)


if __name__ == "__main__":
    if sys.argv[1:] not in (["init"], ["clean"]):
        raise SystemExit("Use init or clean")
    manage(ROOT, sys.argv[1])
