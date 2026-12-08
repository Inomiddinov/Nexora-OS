# Try and install NEXORA OS

**Current status.** Check PROJECT_STATUS.md before using an image. The development source has no certified laptop build. Start with the disposable QEMU procedure in BUILD.md. Keep backups and any BitLocker recovery key separate from the computer.

## Try the live session

For a candidate you built, run `sha256sum -c SHA256SUMS` in its release directory. On Windows run `Get-FileHash -Algorithm SHA256 .\nexora-os-x86_64.iso` and compare all 64 hexadecimal characters with the ISO entry. Use a checksum obtained from a trusted source.

After VM acceptance, prepare a spare USB stick whose contents can be lost. Rufus: select that stick and the ISO, select DD image mode if offered, review the target and confirm. Balena Etcher: choose Flash from file, select the spare stick, verify its capacity, flash and wait for verification. These raw-write paths await testing with this image. If you already use Ventoy, copy the ISO onto its data volume and choose it from its boot menu. Installing Ventoy itself repartitions the USB stick. NEXORA's GRUB loopback entry and Ventoy compatibility still need end-to-end testing.

The boot chain is unsigned. Use UEFI with Secure Boot off for this candidate. Changing firmware settings on a Windows laptop may trigger BitLocker recovery. Use the one-time boot menu for the USB. Choose **Try NEXORA OS**. Try Wi-Fi, audio, touch, rotation, the on-screen keyboard, suspend and resume before considering installation.

## Installation

1. Open **NEXORA Install NEXORA OS** from the launcher or **Install NEXORA OS** from Welcome. Choose the installed language, time zone and keyboard. Wi-Fi is optional for installation.
2. Select the disk by model, capacity and device path. **Erase entire disk** replaces its partition table and destroys all its partitions. **Use unallocated GPT space** creates a separate 1 GiB EFI partition and a root partition inside the selected free region. Adjust its starting MiB and size for a manual extent. Allow at least 25 GiB. Root defaults to Btrfs. You can choose ext4 or enable LUKS and enter a separate disk passphrase.
3. For a disk shared with Windows, use only an existing unallocated GPT region. The review identifies EFI and Windows-compatible partitions. Read-only probes look for Windows Boot Manager on FAT and a Windows registry hive on readable NTFS. Encrypted volumes may show only their partition type. The installer creates a new ESP and leaves the Windows ESP in place. It cannot shrink existing filesystems. Dual-boot preservation awaits disposable-disk testing. Stop if any Windows or recovery partition is listed for erasure.
4. Enter the username and password for your new account. Review **each** planned operation. Type the displayed device confirmation and choose **Install NEXORA OS** only when the model and operations match your intent. Close or cancel before this point to leave the target untouched.
5. Leave the machine powered on during partitioning and package installation. Restart only after the completion message. Remove the USB when restarting. Sign in as your new user. Open Update Manager to perform a full system upgrade after connecting to the Internet.

If the desktop does not start, choose **NEXORA recovery console** in GRUB, or press Ctrl+Alt+F2. The live console signs in as the restricted live user. Run `startx /usr/bin/nexora-install -- :1` there for an X11 installer session. If graphics still fails, stop before writing to disk. After an interrupted install, inspect the partition table again from a freshly booted live session. Erased data is not restored by cancelling or rebooting.
