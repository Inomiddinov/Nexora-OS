# NEXORA OS engineering status

Development version **0.1.0-dev**, checked on 2026-12-08. The source implementation and Windows-side checks are available. **No ISO has been generated.** UEFI live boot, graphical offline installation and independent installed-system login are outstanding release gates.

| Phase | Evidence and outstanding work |
|---|---|
| 1. Architecture | Git repository, MIT licensing, version file and hash-pinned December 1 Arch package databases. |
| 2. Archiso foundation | UEFI GRUB profile and live initramfs configuration. Try, install, software rendering and recovery entries. Source checks passed. Image assembly awaits Archiso. |
| 3. Live desktop | Restricted live account, SDDM, Hyprland, Waybar, dock, notifications, launcher, media and clipboard controls. Wayland login and service startup need a guest. |
| 4. Installer | Native Qt frontend to pinned Archinstall 4.5. Btrfs/ext4, optional LUKS, full-disk or manual free-space extents, offline repositories, read-only Windows probes, separate ESP, target-only customization and confirmation. Planner and GUI checks passed. All writes, preservation, encryption and boot paths await VM tests. |
| 5. Visual identity | Original SVG mark, two rendered wallpapers, session chime, Plymouth animation, GRUB theme, SDDM sign-in, lock screen and appearance presets. Main greeter QML compiles. Boot visuals need VM inspection. |
| 6. Convertible support | Reported switch binding, IIO rotation, synchronized touch transforms, touchscreen edge-swipe toggle, enlarged launcher and panel, Squeekboard, explicit Laptop return. Mapping logic tested with simulated outputs. The Lenovo 83KR has no hardware results. |
| 7. Applications | Seven native Qt entry points packaged together. Every main window opened in offscreen tests. Linux package transactions, desktop services, snapshots and user login remain unverified. |
| 8. Security, energy and recovery | Full-system Pacman transactions, isolated local signer, scoped polkit helpers, nftables, ZRAM, power profiles, reduced effects, settings rollback and Btrfs snapshots. Signature metadata and invalid-input paths checked. Runtime power and security behavior need Linux tests. |
| 9. QA | 24 host tests passed. Disposable QEMU/OVMF launcher, guest evidence collector, CI definitions and scenario matrix are present. No VM or physical passes. |
| 10. Release | Build/verification commands, source transfer, QA procedure, English and Uzbek installation guides, hardware notes and release notes. ISO, ISO checksum, final package manifests and actual image build log are pending. |

## Evidence available

- Verified all 101 declared package names and their package-signature metadata against the hash-pinned core and extra databases. The image source selects Linux 7.3.6.arch1-2, Archiso 92-1, Archinstall 4.5-1 and Hyprland 0.57.2-2. The archive signature and dependency transaction still require a real Pacman build.
- Passed 24 source/UI tests, including 1,000 deterministic partition-boundary cases, 512-byte and 4 KiB sector geometry, stale disk selection, confirmation, cancellation, package integrity, guarded cleanup, native windows and touch transform generation.
- Validated Bash syntax, executable staging lists, desktop entries, XML and JSON. Compiled the Lua configuration and generated runtime commands, and the main SDDM QML component. On Windows, systemd symlink declarations were checked separately from file staging.
- The ISO build entry point stopped at its Arch environment check on this Windows host. WSL and QEMU are absent. The requested disposable build guest setup is in [BUILD.md](docs/BUILD.md).

## Remaining limitations

Custom UEFI Secure Boot signing, legacy BIOS, partition shrinking and reuse of an existing ESP are unavailable. Window overview is a selectable list. Root snapshots require separate handling of the EFI partition and home data. UI translation is partial. Folded-at-boot detection, external touchscreen selection, charge thresholds, NVIDIA-specific drivers, USB creation tools and physical suspend/resume need further qualification. No measured idle RAM, battery life or boot time is available.

The first usable release requires the VM tests and independent login documented in [QA.md](docs/QA.md). Physical certification remains separate. See [hardware notes](docs/HARDWARE.md).
