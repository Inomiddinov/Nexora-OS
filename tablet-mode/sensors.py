"""Consume the sensor proxy at user privilege; bind reported tablet switches."""

import json
import re
import sys
import subprocess as sp


def switches():
    devices = json.loads(sp.check_output(["hyprctl", "-j", "devices"], text=True))
    for switch in devices.get("switches", []):
        name = switch.get("name", "")
        if "tablet" not in name.lower() or not re.fullmatch(r"[a-zA-Z0-9 _.-]+", name):
            continue
        for state in ("on", "off"):
            binding = f'hl.bind("switch:{state}:{name}",hl.dsp.exec_cmd("nexora-action switch-{state}"),{{locked=true}})'
            sp.run(["hyprctl", "eval", binding], check=True)


def main():
    switches()
    values = {"normal": "0", "bottom-up": "2", "left-up": "1", "right-up": "3"}
    with sp.Popen(["stdbuf", "-oL", "monitor-sensor", "--accel"], text=True, stdout=sp.PIPE) as proc:
        for line in proc.stdout:
            match = re.search(
                r"(?:orientation changed: |orientation: )(normal|bottom-up|left-up|right-up)", line
            )
            if match:
                sp.run(["nexora-action", "orient", values[match[1]]])


if __name__ == "__main__":
    if sys.argv[1:] == ["switches"]:
        switches()
    else:
        main()
