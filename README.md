# NEXORA OS

NEXORA OS is an x86_64 Arch-based distribution under development for laptops and convertibles. The UEFI live environment combines Hyprland, a touch-oriented Qt control center, and a graphical frontend to Archinstall. Installed systems use signed Arch packages, GRUB, PipeWire, NetworkManager and a password-protected local account.

Read [project status](PROJECT_STATUS.md) for the current release evidence. [Build and VM instructions](docs/BUILD.md), [English installation guide](docs/INSTALL.en.md), [O‘zbekcha o‘rnatish qo‘llanmasi](docs/INSTALL.uz.md) and [desktop and recovery guide](docs/DESKTOP.md) cover development and use.

## Alpha image

On 2026-12-09 the graphical installer completed an offline Btrfs installation in QEMU. With the ISO detached, the installed disk booted under UEFI, accepted a password at SDDM and opened the NEXORA desktop. All seven NEXORA application windows opened in that session.

The local x86_64 UEFI Alpha is version **0.1.0-dev**. Its SHA-256 is `efca35a06b89b7bfa2a8625906e1c056aeb14969b9851a8e4d3627edceb8b370`. The image includes its offline package repository. [ISO](releases/0.1.0-dev/nexora-os-x86_64.iso) · [Checksums](releases/0.1.0-dev/SHA256SUMS) · [VM test results](docs/QA.md)

The MIT license covers original NEXORA code and artwork. Arch Linux, Hyprland, Archinstall, fonts, firmware and all other upstream packages retain their respective licenses and trademarks. NEXORA is an independent derivative.
