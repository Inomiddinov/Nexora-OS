# Desktop, convertible controls and recovery

The panel opens the launcher, workspaces, calendar, sound, notifications and Control Center. The bottom dock shows running applications. The launcher searches installed desktop entries. Press Super+Tab to choose an open window by title. Screenshots go to Pictures, recordings go to Videos. Activate Record a second time to stop capture. The clipboard picker uses per-user cliphist storage. Media controls address the active MPRIS player.

| Shortcut | Action |
|---|---|
| Super+Space / Super+Return / Super+E | Launcher / terminal / files |
| Super+1 through 9 | Select a workspace |
| Super+Shift+1 through 9 | Move the selected window |
| Super+Shift+Space / Super+F | Toggle floating / fullscreen |
| Super+Q / Super+L / Super+Escape | Close window / lock installed session / power menu |
| Super+, / Super+Tab / Super+V | Control Center / window list / clipboard |
| Print / Super+Print | Capture a region / start or stop recording |

## Touch and power

Control Center offers manual **Tablet**, **Laptop** and **Automatic** modes. The session binds convertible switches reported by Hyprland with a tablet-related name. In automatic mode the switch changes the panel density. Tablet mode enlarges controls and maximizes the active window. Manual Laptop overrides further hardware events until Automatic is selected. Keyboard and touchpad stay available for recovery. libinput and firmware handle any built-in palm rejection and hardware inhibition.

Squeekboard supplies the on-screen keyboard through Wayland input-method and virtual-keyboard protocols. Control Center’s Keyboard button calls its session D-Bus interface. Automatic appearance depends on focus and client text-input support. SDDM uses Qt Virtual Keyboard. Three-finger horizontal workspace switching is configured for touchpads. Use a touchscreen edge swipe to change workspace or toggle this gesture in Control Center. Device tests for gesture conflicts and stylus calibration are outstanding. [Hardware qualification](HARDWARE.md)

The IIO sensor proxy supplies orientation events. Rotate and rotation lock are available without a sensor. For the internal panel the same transform is applied to the output, touch and stylus. Disconnect additional touch displays before mapping. The reference Lenovo IdeaPad 5 2-in-1 14IAL10 **83KR**, Core Ultra 5 225U, 8 GiB and 1920×1200 touch panel is untested. Check every corner after each 90° rotation. Screen rotation direction depends on the sensor mount matrix reported by the hardware.

Power profiles come from power-profiles-daemon. Firmware determines which are available. systemd-logind handles the lid. Installed sessions use hypridle and hyprlock. Reduced effects in Rice Manager disables blur and animations. Battery-saving mode is available in Control Center. ZRAM uses zstd up to half RAM, capped at 4 GiB. No idle-RAM or battery-life measurement is available.

## Software and appearance

Rice Manager previews Estuary and Daybreak, applies a light/dark palette and changes effects and inactive-window opacity. Imported themes are validated JSON presets. Backups are per user. Control Center’s shortcut editor assigns Super+Alt+letter combinations to six common actions and rejects duplicate bindings. Advanced compositor settings opens the user’s Lua file. First launch creates that file from the packaged default. System Monitor samples current processes, memory, traffic, battery and available CPU sensors.

Store uses official Arch repositories and optional per-user Flathub. Adding Flathub is an explicit action. Arch installs perform a full system upgrade. Update Manager checks with checkupdates, which uses a separate package database. Avoid syncing the installed system's database with a standalone pacman -Sy. AUR packages are outside the supported store. AUR recipes are user-submitted code and require independent review.

Mesa, firmware and both CPU microcode packages are supplied for Intel and AMD. Graphics selection uses the kernel and Mesa. NVIDIA proprietary drivers, camera ISP pipelines and manufacturer-specific pen buttons need separate qualification. A second kernel can be added on an installed system with `sudo pacman -Syu linux-lts`, followed by `sudo grub-mkconfig -o /boot/grub/grub.cfg`. Check available space on the EFI partition first.

## Recovery

From a working desktop use Recovery to back up and restore presets or reset a broken compositor configuration. From a TTY, sign in as your installed user and run `nexora-reset-desktop`. The command saves the current Lua, idle and lock files to a dated or uniquely named directory before restoring defaults. Logs for the current session are available with `journalctl --user -b`. Check `hyprctl configerrors` after changing compositor settings.

Read-only Btrfs root snapshots are stored in `/.nexora-snapshots/`. They exclude the separate home subvolume and EFI partition. A snapshot is not a full disk backup. For a failed upgrade, try the alternate kernel if present. Boot the live media, identify the installed disk with `lsblk -f` and mount the root and EFI filesystems deliberately. Inspect snapshots read-only and copy needed files to another drive before considering a subvolume rollback. EFI kernel and initramfs files must match restored kernel modules. No automatic rollback is performed.

The live account has permission for the installer helper on its active local seat. Installed accounts authenticate separately for package changes. The terminal installer fallback is for recovery from desktop startup failure. No SSH listener, default admin password or AUR helper is enabled by NEXORA.
