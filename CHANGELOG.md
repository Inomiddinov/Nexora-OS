# 0.1.0-dev

Initial development candidate. Includes a pinned Archiso profile, offline archive assembly, Archinstall frontend, Hyprland session, two original wallpapers and seven Qt desktop utilities. Adds manual and sensor-driven tablet controls, system snapshots, and English and Uzbek installation guides.

## Alpha VM qualification — 2026-12-09

- Verified the ISO built from `1b8f8bef7e0cbcded25d9188a969de010cff1059` and all seven release-file checksums.
- Fixed disk discovery and target mount visibility during GRUB installation. The graphical installer completed a full-disk Btrfs install with networking disabled.
- Fixed SDDM session selection when its model supplies absolute desktop-file paths. After removing the ISO, the test account logged in to NEXORA with Waybar. All seven native application windows opened and the kernel firewall rules were verified.

The tested configuration and remaining hardware and installation scenarios are recorded in the [QA record](docs/QA.md).
