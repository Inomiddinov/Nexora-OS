# NEXORA OS engineering status

The **0.1.0-dev Alpha** ISO was built from commit `1b8f8bef7e0cbcded25d9188a969de010cff1059`. Its SHA-256 is `efca35a06b89b7bfa2a8625906e1c056aeb14969b9851a8e4d3627edceb8b370`. All seven entries in the release checksum manifest matched the files exported from the disposable Arch builder.

| Phase | Evidence and outstanding work |
|---|---|
| 1. Architecture | Git repository, MIT licensing, version file and hash-pinned December 1 Arch package databases. |
| 2. Archiso foundation | Archiso built the x86_64 image in the disposable Arch builder. The default UEFI GRUB entry booted under OVMF. |
| 3. Live desktop | The restricted live account reached Welcome and Waybar in Hyprland. SDDM was active and the compositor reported an output with no configuration errors. |
| 4. Installer | The Qt frontend to Archinstall 4.5 completed an offline full-disk Btrfs install with a separate ESP. Ext4, LUKS, free-space installation and Windows preservation still need VM tests. |
| 5. Visual identity | Plymouth and the themed SDDM sign-in form rendered in the VM. Lock-screen and appearance presets remain to be exercised. |
| 6. Convertible support | Reported switch binding, IIO rotation, synchronized touch transforms, touchscreen edge-swipe toggle, enlarged launcher and panel, Squeekboard, explicit Laptop return. Mapping logic tested with simulated outputs. The Lenovo 83KR has no hardware results. |
| 7. Applications | All seven NEXORA main windows opened in the installed Wayland session. Store transactions, updates and snapshot recovery still need end-to-end tests. |
| 8. Security, energy and recovery | The installed kernel loaded the NEXORA nftables table with default-drop input and forward policies. ZRAM swap was present. Power profiles, settings rollback and snapshot recovery need runtime qualification. |
| 9. QA | The Alpha passed 15 live checks, 19 installed checks and 15 additional runtime checks. QEMU recorded an independent disk boot, SDDM login, NEXORA session startup and mapped Waybar panel. Physical testing remains outstanding. |
| 10. Release | The [release directory](releases/0.1.0-dev/) contains the ISO, SHA256SUMS, source identity, build log and manifests for the 684 live and 642 offline packages. |

## Evidence available

- Post-Alpha source `6086ba6` passed validation and 32 host tests. The Qt tests rendered the seven applications with Uzbek and Russian labels and verified that changing the installer language preserves the disk plan. Tablet panel tests covered keyboard access, the rotation-lock label, and return to the laptop layout. These changes are in the development checkout. [Test record](docs/QA.md#development-checks-after-the-alpha)

- Verified all 101 declared package names and their package-signature metadata against the hash-pinned core and extra databases. The image source selects Linux 7.3.6.arch1-2, Archiso 92-1, Archinstall 4.5-1 and Hyprland 0.57.2-2. Pacman verified package integrity in the Arch builder and completed the offline installation transaction in the test guest.
- Passed 24 source/UI tests, including 1,000 deterministic partition-boundary cases, 512-byte and 4 KiB sector geometry, stale disk selection, confirmation, cancellation, package integrity, guarded cleanup, native windows and touch transform generation.
- Validated Bash syntax, executable staging lists, desktop entries, XML and JSON. Compiled the Lua configuration and generated runtime commands, and the main SDDM QML component. On Windows, systemd symlink declarations were checked separately from file staging.
- The Windows workspace includes a portable QEMU lab, a disposable Arch build guest and an OVMF acceptance guest. Startup instructions are in [BUILD.md](docs/BUILD.md).

## Remaining limitations

Custom UEFI Secure Boot signing, legacy BIOS, partition shrinking and reuse of an existing ESP are unavailable. Window overview is a selectable list. Root snapshots require separate handling of the EFI partition and home data. UI translation is partial. Folded-at-boot detection, external touchscreen selection, charge thresholds, NVIDIA-specific drivers, USB creation tools and physical suspend/resume need further qualification. No measured idle RAM, battery life or boot time is available.

The offline Btrfs path passed on the disposable UEFI guest. Ext4, LUKS, dual boot, online upgrades and physical-device support remain open. [VM qualification and evidence](docs/QA.md) · [Hardware notes](docs/HARDWARE.md)
