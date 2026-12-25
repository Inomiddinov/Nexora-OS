# NEXORA OS

NEXORA OS is an x86_64 Arch-based distribution under development for laptops and convertibles. The UEFI live environment combines Hyprland, a touch-oriented Qt control center, and a graphical frontend to Archinstall. Installed systems use signed Arch packages, GRUB, PipeWire, NetworkManager and a password-protected local account.

Read [project status](PROJECT_STATUS.md) for the current release evidence. [Build and VM instructions](docs/BUILD.md), [English installation guide](docs/INSTALL.en.md), [O‘zbekcha o‘rnatish qo‘llanmasi](docs/INSTALL.uz.md) and [desktop and recovery guide](docs/DESKTOP.md) cover development and use.

## Help build NEXORA

**First contribution?** Pick a [good first issue](https://github.com/Inomiddinov/Nexora-OS/labels/good%20first%20issue), check the comments and share your plan. You can edit documentation directly on GitHub without installing the OS. [English and Uzbek contributor guide](CONTRIBUTING.md) · [All open tasks](https://github.com/Inomiddinov/Nexora-OS/issues)

| Interest | Start here | What to submit |
| --- | --- | --- |
| Languages | [Installation guide translations](https://github.com/Inomiddinov/Nexora-OS/issues?q=is%3Aissue+is%3Aopen+Translate+in%3Atitle) | A reviewed translation with commands and warnings preserved |
| Documentation | [First live boot](https://github.com/Inomiddinov/Nexora-OS/issues/9) or [English–Uzbek glossary](https://github.com/Inomiddinov/Nexora-OS/issues/11) | A previewed guide with tested links |
| Python and Qt | [Keyboard navigation](https://github.com/Inomiddinov/Nexora-OS/issues/14) or [touch mapping](https://github.com/Inomiddinov/Nexora-OS/issues/18) | A focused change and a reproducible test |
| Virtual machines | [Qualification scenarios](docs/QA.md) and [help wanted](https://github.com/Inomiddinov/Nexora-OS/labels/help%20wanted) | Redacted observations from a disposable VM, including failures |

**Alpha testing** — use a fresh virtual disk in QEMU. Physical laptops and partition preservation remain unverified. Keep host disks disconnected from the guest.

## Alpha image

On 2026-12-09 the graphical installer completed an offline Btrfs installation in QEMU. With the ISO detached, the installed disk booted under UEFI, accepted a password at SDDM and opened the NEXORA desktop. All seven NEXORA application windows opened in that session.

The local x86_64 UEFI Alpha is version **0.1.0-dev**. Its SHA-256 is `efca35a06b89b7bfa2a8625906e1c056aeb14969b9851a8e4d3627edceb8b370`. The image includes its offline package repository. [GitHub releases and assets](https://github.com/Inomiddinov/Nexora-OS/releases) · [VM test results](docs/QA.md)

The MIT license covers original NEXORA code and artwork. Arch Linux, Hyprland, Archinstall, fonts, firmware and all other upstream packages retain their respective licenses and trademarks. NEXORA is an independent derivative.
