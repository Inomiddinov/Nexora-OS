"""Validate source, package declarations and the filesystem staging contract."""

import argparse
import ast
from configparser import ConfigParser
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from unittest.mock import patch
from xml.etree import ElementTree

from offline import digest, entries
from stage import APPS, ROOT, stage


def validate(databases=None):
    files = [
        p
        for prefix in (
            "apps",
            "archiso",
            "branding",
            "configs",
            "desktop",
            "installer",
            "packages",
            "scripts",
            "tablet-mode",
            "tests",
        )
        for p in (ROOT / prefix).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    ]
    for p in files:
        if p.suffix == ".py" or p.name in {"install-helper", "admin"}:
            ast.parse(p.read_text(encoding="utf8"), filename=str(p))
        if p.suffix in {".svg", ".policy"}:
            ElementTree.parse(p)
        if p.suffix == ".json":
            json.loads(p.read_text(encoding="utf8"))
    bash = shutil.which("bash")
    if not bash and os.name == "nt":
        gitbash = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        bash = str(gitbash) if gitbash.is_file() else None
    if not bash:
        raise RuntimeError("Bash is required for shell syntax validation")
    shell = [
        p
        for p in files
        if p.suffix == ".sh" or p.name in {"PKGBUILD", "nexora-session", "nexora-reset-desktop"}
    ]
    for p in shell:
        subprocess.run([bash, "-n", p.relative_to(ROOT).as_posix()], cwd=ROOT, check=True)
    required = []
    for p in ("desktop.list", "live.list"):
        names = (ROOT / "packages" / p).read_text().split()
        if any(not re.fullmatch("[a-z0-9][a-z0-9+._-]*", n) for n in names):
            raise ValueError(f"Invalid package name in {p}")
        required.extend(names)
    if len(set(required)) != len(required):
        raise ValueError("Duplicate direct package declaration")
    if databases:
        expected = json.loads((ROOT / "configs/snapshot.json").read_text())["databases"]
        official = {}
        for repo, file in zip(("core", "extra"), databases):
            if digest(file) != expected[repo]:
                raise ValueError(f"Unexpected {repo} database hash")
            official.update((entry["%NAME%"], entry) for entry in entries(file))
        missing = set(required) - official.keys()
        if missing or any(not official[n].get("%PGPSIG%") for n in required if n in official):
            raise ValueError(f"Missing official signed package metadata: {missing}")
        print(f"{len(required)} direct packages present in hash-pinned core/extra with signature metadata")
    with tempfile.TemporaryDirectory() as temp:
        target = Path(temp) / "airootfs"
        stage("common", target)
        assert not (target / "usr/share/nexora-media").exists()
        assert not (target / "usr/lib/nexora/install-helper").exists()
        for key in APPS:
            conf = ConfigParser(interpolation=None)
            conf.read(target / f"usr/share/applications/nexora-{key}.desktop", encoding="utf8")
            assert conf["Desktop Entry"]["Exec"] == "nexora " + key
            assert (target / ("usr/lib/nexora/" + key.replace("-", "_") + ".py")).is_file()
        if os.name == "nt":
            # NTFS link creation may require elevation. Check the declared links independently.
            with patch.object(Path, "symlink_to", autospec=True) as links:
                stage("live", target)
                declared = {dst.relative_to(target).as_posix(): src for (dst, src), _ in links.call_args_list}
                assert (
                    declared["etc/systemd/system/display-manager.service"]
                    == "/usr/lib/systemd/system/sddm.service"
                )
                assert all(
                    q.startswith(("/etc/systemd/system/", "/usr/lib/systemd/system/"))
                    for name, q in declared.items() if name.startswith("etc/systemd/system/")
                )
                assert declared["etc/localtime"] == "/usr/share/zoneinfo/UTC"
            print("Live files staged; systemd symlink declarations checked without Windows link privileges")
        else:
            stage("live", target)
            assert (target / "etc/systemd/system/display-manager.service").is_symlink()
        for path in re.findall(r'\["(/[^"]+)"\]', (ROOT / "archiso/profiledef.sh").read_text()):
            assert (target / path[1:]).is_file(), path
        assert (target / "usr/share/nexora-media/finalize.sh").is_file()
    print(
        f"Source, {len(shell)} Bash files, {len(required)} package declarations and seven application entries validated"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--databases", nargs=2, type=Path, metavar=("CORE_DB", "EXTRA_DB"))
    validate(parser.parse_args().databases)
