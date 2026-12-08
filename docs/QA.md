# Qualification record and test procedure

## Host validation

On 2026-12-08 all **24 tests passed** on Windows with Python 3.14 and Qt 6.12.1. The common source and live-only staging checks passed, with systemd links checked as declarations. The 101 direct package names and their signature metadata matched the pinned Arch databases. Bash syntax, Lua compilation and the main SDDM QML compilation passed.

The Windows source checks cover Python and Bash syntax, manifest parsing, theme settings, desktop entries, staged live-only files and declared systemd links. The GUI suite uses Qt offscreen with a simulated disk and never launches the privileged helper. Package metadata is checked against the two hash-pinned Arch databases. These checks do not boot Linux or exercise libalpm transactions.

## Passed in a virtual machine

No results recorded.

## Passed on physical hardware

No results recorded.

## Implemented but untested in Linux

For each run record the commit, candidate ISO SHA-256, host CPU, available RAM, VM options and date. Use a new qcow2 for each destructive scenario. Keep outputs outside the VM. Run `python /usr/share/doc/nexora/guest-check.py live` in the live desktop terminal. After installation use the printed installed-disk command with the ISO detached and run `python /usr/share/doc/nexora/guest-check.py installed`. Save both JSON outputs. A passing probe covers only the items explicitly listed in its checks.

| Scenario | Required observation |
|---|---|
| UEFI, try and install entries | Live account reaches Hyprland. Open the installer from both the boot menu and Welcome. |
| Offline Btrfs and ext4 | NIC disconnected. Review the disposable disk, install, remove ISO, boot, log in and open seven native apps. Verify root type, mount units, Pacman and absence of the live account. |
| Online install and updates | NIC connected. Install from the same offline payload, check networking, verify a full signed Arch upgrade and per-user Flatpak operations. |
| Encrypted root | Confirm LUKS passphrase at startup, inspect root mapper, verify initramfs and both subsequent reboots. |
| Preserve partitions | Use a disposable GPT fixture with Windows-type data, recovery and EFI partitions. Hash each fixture partition before and after install in free space. Compare partition UUIDs, extents, hashes and boot entries. Repeat with a licensed disposable Windows VM to test its actual boot. |
| Aborted review | Exit on each pre-commit page. Compare the virtual disk content with a pre-run copy using qemu-img compare after powering off. |
| Interrupted install | Disconnect a virtual test disk or stop the VM mid-install. Check failure feedback, then inspect from a new live session. Keep the original fixture. |
| Recovery | Save settings, import a damaged JSON file, restore settings, create Btrfs snapshot, reset an invalid Lua file from TTY. Verify prior settings can be recovered. |
| Desktop and low memory | Exercise panel, launcher, workspaces, notifications, tray, clipboard, recorder, locker and suspend. Measure with free -b after five idle minutes at 4 GiB and 2 GiB guest RAM. Record the actual value. |
| Tablet controls | Toggle modes without keyboard, open and dismiss OSK, rotate, lock orientation and return to Laptop. Verify settings remain reachable in maximized windows. |
| Hardware-only | On a test device check 4-corner touch/pen alignment in all four rotations, hinges, boot while folded, external monitors, Wi-Fi/BT reconnection, SOF audio, webcam, function keys, lid and suspend/resume over repeated cycles. |

## Known limitations

UEFI x86_64 is the only installation target. Secure Boot signing, legacy BIOS, partition shrinking, existing ESP reuse, AUR integration and additional multi-finger touchscreen gestures are outside the current implementation. The free-space layout creates its own ESP. Windows detection probes and behavior with multiple ESPs require qualification. Application localization is partial. RAM, battery and login latency have no measured Linux results.

## Failed tests and blockers

No VM or physical tests were executed. This Windows host has no installed Arch environment, WSL or QEMU. Native NTFS symlink creation required a privilege unavailable to the source checks; Linux CI stages real symlinks. Qt's Windows wheel omits the virtual-keyboard QML plugin; the main login form can now load independently, and the Arch image declares qt6-virtualkeyboard. Verify the keyboard in the target greeter.
