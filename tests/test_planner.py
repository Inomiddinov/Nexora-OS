import copy
import json
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "installer"))
from planner import (
    MIB, ESP, confirmed_layout, fingerprint, free_ranges, plan, summary, validate_account, validate_passphrase,
)


def disk(sector=512):
    unit = MIB // sector
    return {
        "path": "/dev/vda",
        "model": "QA virtual disk",
        "bytes": 80 * 1024 * MIB,
        "sector": sector,
        "first": unit,
        "last": 80 * 1024 * unit - 34,
        "table": "gpt",
        "serial": "test-device",
        "blocked": "",
        "seq": "42",
        "parts": [
            {"node": "/dev/vda1", "type": ESP, "start": unit, "size": 300 * unit},
            {
                "node": "/dev/vda2",
                "type": "ebd0a0a2-b9e5-4433-87c0-68b6b72699c7",
                "start": 301 * unit,
                "size": 30000 * unit,
            },
        ],
    }


class PlanTests(unittest.TestCase):
    def test_free_space_preserves_partition_layout(self):
        for sector in (512, 4096):
            d = disk(sector)
            original = copy.deepcopy(d)
            lo, hi = free_ranges(d)[-1]
            for fs in ("btrfs", "ext4"):
                layout = plan(d, "free", fs, lo, hi - lo, True)
                mod = layout["device_modifications"][0]
                self.assertFalse(mod["wipe"])
                self.assertEqual([p["status"] for p in mod["partitions"]], ["create", "create"])
                self.assertEqual(mod["partitions"][0]["mountpoint"], "/boot")
                self.assertEqual(layout["disk_encryption"]["partitions"], [mod["partitions"][1]["obj_id"]])
                self.assertIn("Keep /dev/vda2", summary(d, layout))
                self.assertEqual(d, original)

    def test_overlapping_and_overflow_extents_rejected(self):
        d = disk()
        low, high = free_ranges(d)[-1]
        for start, length in [(1, 35000), (low - 1, 30000), (low, high - low + 1), (low, -1), (0, 0), (low, 1)]:
            with self.subTest(start=start, length=length), self.assertRaises(ValueError):
                plan(d, "free", "ext4", start, length, False)

    def test_space_with_fuzzed_boundaries(self):
        rng = random.Random(42)
        d = disk()
        lo, hi = free_ranges(d)[-1]
        for _ in range(1000):
            start, extent = rng.randrange(0, hi + 100), rng.randrange(25000, 52000)
            possible = lo <= start and start + extent <= hi and extent >= 25600
            if possible:
                plan(d, "free", "btrfs", start, extent, False)
            else:
                with self.assertRaises(ValueError):
                    plan(d, "free", "btrfs", start, extent, False)

    def test_explicit_erase_lists_every_partition(self):
        d = disk()
        layout = plan(d, "erase", "ext4", 0, 0, False)
        self.assertTrue(layout["device_modifications"][0]["wipe"])
        self.assertNotIn("disk_encryption", layout)
        for part in d["parts"]:
            self.assertIn("Erase " + part["node"], summary(d, layout))

    def test_blocked_device_rejected_in_both_modes(self):
        d = disk()
        d["blocked"] = "Mounted"
        for mode in ("erase", "free"):
            with self.assertRaisesRegex(ValueError, "Mounted"):
                plan(d, mode, "ext4", 30500, 32000, False)

    def test_target_replacement_changes_confirmation(self):
        d = disk()
        for key, value in (("seq", "43"), ("serial", "new"), ("parts", [])):
            self.assertNotEqual(fingerprint(d), fingerprint({**d, key: value}))

    def test_backend_rejects_changed_selection_before_commit(self):
        d = disk()
        request = dict(
            device=fingerprint(d),
            confirmation="INSTALL /dev/vda",
            mode="erase",
            fs="ext4",
            start=0,
            extent=0,
            encrypted=False,
        )
        confirmed_layout([d], request)
        with self.assertRaises(ValueError):
            confirmed_layout([{**d, "seq": "43"}], request)
        with self.assertRaises(ValueError):
            confirmed_layout([d], {**request, "confirmation": "INSTALL /dev/vdb"})

    def test_unsupported_inputs(self):
        d = disk()
        for mode, fs in [("resize", "ext4"), ("erase", "ntfs")]:
            with self.assertRaises(ValueError):
                plan(d, mode, fs, 0, 0, False)
        with self.assertRaises(ValueError):
            plan({**d, "table": "dos"}, "free", "ext4", 35000, 30000, False)

    def test_disk_passphrase_length_limits(self):
        for length in (12, 256):
            with self.subTest(length=length):
                validate_passphrase("я" * length)
        for length in (11, 257):
            with self.subTest(length=length), self.assertRaises(ValueError):
                validate_passphrase("я" * length)

    def test_disk_passphrase_rejects_unpaired_json_surrogates(self):
        validate_passphrase(json.loads(r'"\ud83d\udd11"') * 256)
        for escape in (r"\ud800", r"\udfff"):
            with self.subTest(escape=escape):
                value = json.loads('"test-only-123' + escape + '"')
                with self.assertRaises(ValueError) as error:
                    validate_passphrase(value)
                self.assertNotIn("test-only", str(error.exception))

    def test_disk_passphrase_rejects_control_characters_and_non_strings(self):
        for char in ("\x00", "\r", "\n"):
            with self.subTest(char=char), self.assertRaises(ValueError):
                validate_passphrase("test-only" + char + "secret")
        for value in (None, 123, ["x"] * 12):
            with self.subTest(kind=type(value)), self.assertRaises(ValueError):
                validate_passphrase(value)

    def test_account_validation(self):
        validate_account("guest_01", "unittest-secret", "uz_UZ", "us")
        for name in ("root", "live", "-x", "a/b", "nobody", ""):
            with self.assertRaises(ValueError):
                validate_account(name, "unittest-secret", "en_US", "us")
        for password in ("short", "test-pass\nword"):
            with self.assertRaises(ValueError):
                validate_account("guest", password, "ru_RU", "ru")
