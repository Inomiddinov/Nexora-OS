# Qualification record and test procedure

## Host validation

On 2026-12-08 all **24 tests passed** on Windows with Python 3.14 and Qt 6.12.1. The common source and live-only staging checks passed, with systemd links checked as declarations. The 101 direct package names and their signature metadata matched the pinned Arch databases. Bash syntax, Lua compilation and the main SDDM QML compilation passed.

The Windows source checks cover Python and Bash syntax, manifest parsing, theme settings, desktop entries, staged live-only files and declared systemd links. The GUI suite uses Qt offscreen with a simulated disk and never launches the privileged helper. Package metadata is checked against the two hash-pinned Arch databases. These checks do not boot Linux or exercise libalpm transactions.

## Passed in a virtual machine

On 2026-12-09, the **0.1.0-dev Alpha** passed the offline full-disk Btrfs installation and independent graphical login test. The source commit is `1b8f8bef7e0cbcded25d9188a969de010cff1059`. The 3,322,703,872-byte ISO has SHA-256 `efca35a06b89b7bfa2a8625906e1c056aeb14969b9851a8e4d3627edceb8b370`. All seven entries in the exported release manifest passed verification. [Build log](../releases/0.1.0-dev/build.log) · [Live manifest](../releases/0.1.0-dev/live-packages.txt) · [Offline manifest](../releases/0.1.0-dev/offline-packages.txt) · [Release verification](../build/lab/evidence/alpha-1b8f8be/release-verification.json)

The Windows host used an Intel Core Ultra 5 225U and reported 7.50 GiB of usable physical memory. The acceptance VM used QEMU with WHPX, Q35, OVMF, 2 vCPUs, 3 GiB RAM, virtio graphics and a fresh 48 GiB virtio disk with serial `NXQA01`. Both boots used `-nic none`.

| Check | Observed result |
|---|---|
| Live boot | Welcome opened with Waybar. The live session reported an overlay root and passed all 15 shipped checks. [Desktop](../build/lab/evidence/alpha-1b8f8be/verified-live-desktop.png) · [Report](../build/lab/evidence/alpha-1b8f8be/live-guest-check.json) |
| Offline installer | The graphical wizard created a 1 GiB FAT ESP and a Btrfs root on the reviewed disk, installed the packages from media, generated the initramfs and installed GRUB. [Devices](../build/lab/evidence/alpha-1b8f8be/final-offline-devices.json) · [Review](../build/lab/evidence/alpha-1b8f8be/verified-offline-review.png) · [Completion](../build/lab/evidence/alpha-1b8f8be/installer-result.png) |
| Independent boot | After live shutdown, a separate QEMU process attached only the disk and firmware files. OVMF started the disk's NEXORA GRUB entry. [Boot devices](../build/lab/evidence/alpha-1b8f8be/installed-boot-devices.json) · [Firmware log](../build/lab/evidence/alpha-1b8f8be/installed-uefi.log) |
| Authenticated NEXORA session | SDDM accepted the installer-created account `nexoraqa`. Welcome opened, Waybar had a mapped layer, the current Hyprland instance had its NEXORA startup marker, and the compositor reported no configuration errors. Root was `/dev/vda2[/@]`. The live account and installer were absent. All 19 shipped installed checks passed. [Greeter](../build/lab/evidence/alpha-1b8f8be/alpha-greeter.png) · [Desktop](../build/lab/evidence/alpha-1b8f8be/alpha-after-login.png) · [Report](../build/lab/evidence/alpha-1b8f8be/installed-guest-check.json) |
| Applications | Welcome, Control Center, Store, Rice Manager, System Monitor, Recovery and Update Manager each opened a mapped window. The probe matched each title and PID with the compositor. [Runtime report](../build/lab/evidence/alpha-1b8f8be/installed-desktop.json) |
| Services and firewall | SDDM, NetworkManager and systemd-timesyncd were running. The nftables oneshot exited successfully. A privileged read of the kernel ruleset showed input and forward policies of drop, with loopback, connection tracking, ICMP and DHCP rules. Bluetooth was inactive in this VM. [Loaded rules](../build/lab/evidence/alpha-1b8f8be/installed-nftables.txt) · [Signed-in terminal](../build/lab/evidence/alpha-1b8f8be/alpha-login-proof.png) |

A small virtual USB volume collected JSON after the installer finished and, separately, after disk-only login. QEMU recorded the boot devices before it was attached. The volume was unmounted and detached before shutdown. The powered-off qcow2 passed its consistency check. The stored disk and variable-store hashes describe that shutdown state. [Disk check](../build/lab/evidence/alpha-1b8f8be/target-qcow2-check.json) · [Disk checksums](../build/lab/evidence/alpha-1b8f8be/installed-disk-SHA256SUMS)

The dated [acceptance summary](../build/lab/evidence/alpha-1b8f8be/acceptance.json) and [evidence checksums](../build/lab/evidence/alpha-1b8f8be/SHA256SUMS) identify this run.

## Development checks after the Alpha

Source commit `6086ba6` passed `python scripts/validate.py` and all 32 tests in `python -m unittest discover -s tests -v` on Windows. The Qt tests opened all seven applications under Uzbek and Russian locales. They checked translated buttons and labels, canonical appearance values, and the installer's layout and confirmation across language changes. The catalog test checked the interpolation fields of every translation. Tablet tests exercised the panel controls and sensor-absent behavior with simulated inputs. [Validation output](../build/lab/next/evidence/validate.log) · [Unit and Qt test output](../build/lab/next/evidence/unit.log)

## Passed on physical hardware

No results recorded.

## Qualification scenarios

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

UEFI x86_64 is the only installation target. Secure Boot signing, legacy BIOS, partition shrinking, existing ESP reuse, AUR integration and additional multi-finger touchscreen gestures are outside the current implementation. The free-space layout creates its own ESP. Windows detection probes and behavior with multiple ESPs require qualification. Application localization is partial. The guest reports include memory snapshots. Controlled idle-RAM, battery-life and login-latency measurements remain outstanding.

## Defects found during VM qualification

- The live display briefly showed a cursor on a black background after Plymouth. A later capture on the same boot showed Welcome and Waybar. SDDM was active and Hyprland reported a 1280 × 800 output with an empty configuration-error list.
- Disk discovery failed when the installer passed an ambiguous group of short options to `lsblk`. The installer now requests its output fields with long options.
- GRUB installation failed when Archinstall's target service could not see the filesystems mounted by the installer. The dedicated target mount now propagates to the service while the temporary offline mirror remains private.
- Password authentication succeeded on the first installed system, but SDDM opened the upstream Hyprland session. SDDM 0.21 supplies an absolute path through its `file` role. The greeter now matches the final path component to `nexora.desktop`. The guest probe checks the startup marker for the active compositor instance.
