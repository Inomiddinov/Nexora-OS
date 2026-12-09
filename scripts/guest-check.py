"""Run in the graphical test user's terminal. Emits read-only guest QA evidence."""

import argparse
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import time


def query(*args):
    result = sp.run(args, text=True, capture_output=True, timeout=15)
    return result.returncode, (result.stdout or result.stderr).strip()


def inspect(kind):
    root = Path("/")
    live = (root / "run/archiso/bootmnt").is_mount()
    checks = {
        "expected_boot_medium": live == (kind == "live"),
        "UEFI": (root / "sys/firmware/efi").is_dir(),
        "identity": "ID=nexora" in (root / "etc/os-release").read_text(),
    }
    evidence = {}
    for name in ("NetworkManager", "sddm", "bluetooth", "nftables"):
        code, value = query("systemctl", "is-active", name)
        evidence[name] = value
        if name == "nftables":
            # Arch ships this as a oneshot without RemainAfterExit.
            _, state = query("systemctl", "show", name, "-p", "Result", "-p", "ExecMainStatus", "-p", "ExecMainStartTimestampMonotonic")
            fields = dict(line.split("=", 1) for line in state.splitlines() if "=" in line)
            evidence["nftables_unit_result"] = fields
            checks[name] = (fields.get("Result") == "success" and fields.get("ExecMainStatus") == "0"
                            and int(fields.get("ExecMainStartTimestampMonotonic") or 0) > 0)
        elif name != "bluetooth":
            checks[name] = code == 0
    code, value = query("hyprctl", "-j", "monitors")
    checks["compositor_has_output"] = code == 0 and bool(json.loads(value))
    code, value = query("hyprctl", "configerrors")
    checks["compositor_configuration"] = code == 0 and not value
    evidence["configerrors"] = value
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    signature = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    checks["nexora_session_started"] = bool(
        runtime and signature and (Path(runtime) / f"nexora-ready-{signature}").is_file()
    )
    for path in ("/usr/bin/nexora", "/usr/bin/nexora-action", "/usr/bin/nexora-session"):
        checks[path] = Path(path).is_file()
    checks["installer_entrypoint"] = (root / "usr/bin/nexora-install").exists() == live
    checks["live_authorization"] = (root / "usr/share/polkit-1/rules.d/49-nexora-live.rules").exists() == live
    if not live:
        checks["installed_account"] = query("id", "-u")[1] != "0" and query("id", "-un")[1] != "live"
        checks["no_live_account"] = query("getent", "passwd", "live")[0] != 0
        checks["local_package"] = query("pacman", "-Q", "nexora-desktop")[0] == 0
        checks["installed_fstab"] = bool((root / "etc/fstab").read_text().strip())
    checks["local_pacman_database"] = query("pacman", "-Q", "linux", "hyprland", "grub")[0] == 0
    for label, cmd in {
        "root_filesystem": ["findmnt", "-nro", "FSTYPE,OPTIONS", "/"],
        "memory": ["free", "-b"],
        "kernel": ["uname", "-r"],
        "virtualization": ["systemd-detect-virt"],
    }.items():
        evidence[label] = query(*cmd)[1]
    return {"timestamp": int(time.time()), "mode": kind, "checks": checks, "observations": evidence}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("live", "installed"))
    result = inspect(parser.parse_args().mode)
    print(json.dumps(result, indent=2))
    sys.exit(0 if all(result["checks"].values()) else 1)
