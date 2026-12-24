"""Pure partition planning. All UI choices are checked again in the helper."""

import hashlib
import json
import re

MIB = 1 << 20
ESP = "c12a7328-f81f-11d2-ba4b-00a0c93ec93b"
WINDOWS = {
    "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7",
    "de94bba4-06d1-4d40-a16a-bfd50179d6ac",
    "e3c9e316-0b5c-4db8-817d-f92df00215ae",
}
LOCALES = {"English": "en_US", "O‘zbekcha": "uz_UZ", "Русский": "ru_RU"}
KEYMAPS = ("us", "uk", "ru", "de", "fr")
MIN_ROOT = 24 * 1024


def fingerprint(disk):
    identity = {key: value for key, value in disk.items() if key != "detected"}
    return hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()


def confirmed_layout(disks, request):
    disk = next((d for d in disks if fingerprint(d) == request["device"]), None)
    if disk is None or request["confirmation"] != "INSTALL " + disk["path"]:
        raise ValueError("Disk identity, layout or confirmation changed")
    layout = plan(
        disk, request["mode"], request["fs"], request["start"], request["extent"], request["encrypted"]
    )
    return disk, layout


def free_ranges(disk):
    sector = disk["sector"]
    start = (max(1, disk["first"]) * sector + MIB - 1) // MIB
    end = min((disk["last"] + 1) * sector, disk["bytes"] - MIB) // MIB
    spans = []
    for part in sorted(disk["parts"], key=lambda p: p["start"]):
        limit = part["start"] * sector // MIB
        if limit > start:
            spans.append((start, limit))
        start = max(start, ((part["start"] + part["size"]) * sector + MIB - 1) // MIB)
    if end > start:
        spans.append((start, end))
    return spans


def plan(disk, mode, filesystem, start, extent, encrypted):
    if disk["blocked"]:
        raise ValueError(disk["blocked"])
    if filesystem not in ("btrfs", "ext4") or mode not in ("free", "erase"):
        raise ValueError("Unknown installation layout")
    if disk["sector"] not in (512, 4096) or type(encrypted) is not bool:
        raise ValueError("Unsupported geometry or encryption option")
    if mode == "erase":
        start, stop = 1, (disk["bytes"] - MIB) // MIB
    else:
        if disk["table"] != "gpt":
            raise ValueError("Free-space installation requires a readable GPT")
        if type(start) is not int or type(extent) is not int or extent <= 0:
            raise ValueError("Invalid extent")
        stop = start + extent
        if not any(lo <= start < stop <= hi for lo, hi in free_ranges(disk)):
            raise ValueError("The extent overlaps an existing partition or GPT metadata")
    if stop - start < 1024 + MIN_ROOT:
        raise ValueError("Choose at least 25 GiB of space")

    def size(value):
        return {"value": value, "unit": "MiB", "sector_size": {"value": disk["sector"], "unit": "B"}}

    def part(label, lo, length, fs, mount, flags):
        return {
            "obj_id": label,
            "status": "create",
            "type": "primary",
            "dev_path": None,
            "start": size(lo),
            "size": size(length),
            "fs_type": fs,
            "flags": flags,
            "mountpoint": mount,
            "mount_options": [],
            "btrfs": [],
        }

    esp = part("c6876c27-9523-44f5-908f-5cae09c3c3d1", start, 1024, "fat32", "/boot", ["boot", "esp"])
    root = part("f4dcfb1c-8469-43cc-8be5-f132d9bfdd48", start + 1024, stop - start - 1024, filesystem, "/", [])
    if filesystem == "btrfs":
        root["mount_options"] = ["compress=zstd:1"]
        root["mountpoint"] = None
        root["btrfs"] = [{"name": "@", "mountpoint": "/"}, {"name": "@home", "mountpoint": "/home"}]
    layout = {
        "config_type": "manual_partitioning",
        "device_modifications": [{"device": disk["path"], "wipe": mode == "erase", "partitions": [esp, root]}],
    }
    if encrypted:
        layout["disk_encryption"] = {"encryption_type": "luks", "partitions": [root["obj_id"]]}
    return layout


def summary(disk, layout, translate=str):
    mod = layout["device_modifications"][0]
    lines = [
        f"{disk['model']}  ·  {disk['bytes'] / (1 << 30):.1f} GiB  ·  {disk['path']}",
        translate("Serial {serial}").format(serial=disk["serial"] or translate("unavailable")),
        translate("Replace partition table with GPT. All existing data will be lost.")
        if mod["wipe"]
        else translate("Add two partitions in unallocated space. Keep existing partitions."),
    ]
    for p in disk["parts"]:
        kind = p["type"].lower()
        info = "EFI System" if kind == ESP else ("Windows-compatible" if kind in WINDOWS else kind)
        verb = "Erase" if mod["wipe"] else "Keep"
        lines.append(f"{translate(verb)} {p['node']}  ·  {p['size'] * disk['sector'] / MIB:.0f} MiB  ·  {translate(info)}")
    for finding in disk.get("detected", []):
        prefix, _, node = finding.rpartition(" on ")
        lines.append(translate(prefix + " on {node}").format(node=node) if node else finding)
    for p in mod["partitions"]:
        lines.append(
            translate("Create and format {fs} at {start} MiB, size {size} MiB").format(
                fs=p["fs_type"], start=p["start"]["value"], size=p["size"]["value"]
            )
        )
    if "disk_encryption" in layout:
        lines.append(translate("Encrypt the new root partition with LUKS. The EFI partition is unencrypted."))
    lines.append(translate("Install GRUB on the new EFI partition and register a UEFI boot entry."))
    return "\n".join(lines)


def validate_passphrase(passphrase):
    if not isinstance(passphrase, str) or not 12 <= len(passphrase) <= 256:
        raise ValueError("Use a disk passphrase of 12–256 characters")
    if any(char in passphrase for char in "\x00\r\n"):
        raise ValueError("Disk passphrases cannot contain line breaks or NUL characters")
    # JSON can carry unpaired surrogates that Archinstall cannot encode as UTF-8.
    if re.search(r"[\ud800-\udfff]", passphrase):
        raise ValueError("The disk passphrase contains invalid Unicode characters")


def validate_account(username, password, locale, keymap):
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", username) or username in {
        "root",
        "live",
        "nobody",
        "daemon",
        "sddm",
    }:
        raise ValueError("Enter a new lowercase account name")
    if not 8 <= len(password) <= 256 or any(c in password for c in "\x00\r\n"):
        raise ValueError("Use a password of 8–256 characters")
    if locale not in LOCALES.values() or keymap not in KEYMAPS:
        raise ValueError("Unsupported locale or keymap")
