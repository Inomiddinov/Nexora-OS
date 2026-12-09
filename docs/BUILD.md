# Build in an isolated Arch Linux guest

The image definition targets the **2026-12-01 Arch Linux Archive**, Archiso 92, Archinstall 4.5 and Hyprland 0.57.2. The original core and extra database hashes are in `configs/snapshot.json`. The installed machine follows normal rolling Arch repositories after setup. Reusing the snapshot reproduces the package inputs. Build timestamps and the image-local signing key can change image bytes.

The profile uses Archiso's GRUB boot mode. The Qt installer hands a validated configuration to Archinstall's guided engine, which drives partitioning, Pacstrap, user creation and fstab generation. Only the helper receives elevated privileges. [Archiso profile format](https://github.com/archlinux/archiso/blob/master/docs/README.profile.rst) · [Archinstall 4.5 source](https://github.com/archlinux/archinstall/tree/4.5)

## Create the build machine from Windows

1. Use a computer with a hypervisor already configured and enough free memory for the guest. A practical build allocation is 4 virtual CPUs, 6–8 GiB RAM and a new **80 GiB or larger dynamically allocated virtual disk**. Keep RAM available for Windows. The separate acceptance VM needs about 4 GiB. Run it on another host or shut down the builder first if memory is limited.
2. Download the official x86_64 Arch installation ISO for December 2026 and its detached signature. Verify it using the Arch installation guide and the signer's fingerprint from Arch's developer directory. The Arch archive is at [December media](https://archive.archlinux.org/iso/2026.12.01/). [Signature verification](https://wiki.archlinux.org/title/Installation_guide#Verify_signature)
3. In an existing hypervisor such as Hyper-V Manager choose **New → Virtual Machine**, Generation 2 (UEFI), the new empty VHDX, and the official ISO as a virtual DVD. Use a virtual network with Internet access. For VirtualBox choose Linux / Arch Linux (64-bit), enable EFI, attach only a new VDI and the virtual ISO, and select NAT. Disable Secure Boot **in the guest firmware settings**. Keep host disks and physical USB storage detached.
4. Boot the VM. In the guest console set the mirror for this build, then run the official installer. In its Mirrors screen keep the archive URL below as the only custom mirror. Choose the minimal profile, a regular administrator user, and only the newly created virtual disk. Review the displayed model and size before confirming. Shut down after installation, detach the Arch ISO, then boot the guest.

```sh
printf '%s\n' 'Server = https://archive.archlinux.org/repos/2026/12/01/$repo/os/$arch' > /etc/pacman.d/mirrorlist
archinstall
```

5. In the fresh guest, verify that `/etc/pacman.d/mirrorlist` has the same archive URL. Run a full upgrade and install the initial tools.

```sh
sudo pacman -Syu --needed git make python
```

6. Transfer the repository **with Git history**. The Windows handoff bundle is `build/transfer/nexora-source.bundle`. To regenerate it after new commits, use `git bundle create nexora-source.bundle --all` with a destination outside the checkout or in the build tree. Copy the bundle into the guest via a read-only share or file transfer. Clone onto the guest's native Linux filesystem, in a directory without spaces.

```sh
git clone /path/to/nexora-source.bundle ~/nexora-os
cd ~/nexora-os
make setup
make packages
make validate
make test
make iso
make release
```

`make setup` performs a full Pacman upgrade in the disposable guest and installs the builder and QA tools. `make packages` produces the distributable package using makepkg as the regular user. `make iso` builds a fresh copy, downloads the complete offline package closure, checks archived database hashes and package identities, signs the NEXORA package with a new local build key, then runs mkarchiso. Pacman verifies Arch package signatures. The NEXORA signer is scoped to this image. The detached key and signature inside an ISO do not authenticate downloads of the ISO itself.

## Outputs and cleanup

Set `NEXORA_SNAPSHOT_MIRROR` to the base URL of a local copy of the pinned archive to reuse downloads across guest builds. It must serve the dated core and extra databases and their packages under `$repo/os/x86_64/`. The build checks the database hashes and package signatures and falls back to the dated Arch archive for missing files.

A successful build writes `releases/0.1.0-dev/nexora-os-x86_64.iso`, `SHA256SUMS`, `live-packages.txt`, `offline-packages.txt`, `build.log`, `source-commit.txt`, `VERSION` and `CHANGELOG.md`. Full logs, package archives and intermediate files are under `build/run.*/` even when a build fails. `make release` checks the bundle. It does not publish it. Keep a candidate separate from a release that has passed the [QA matrix](QA.md).

`make clean` checks the checkout marker and mount table before removing the project build tree. Export any disposable test disks you need first. Release bundles live outside the build tree.

## Test in QEMU

### Resume the prepared Windows lab

This checkout's disposable VMs are under `build/lab/`. The Arch builder uses the verified cloud image in `downloads/`, a writable 88 GiB overlay, a read-only package DVD, and a separate virtual export disk. The test guest uses a 48 GiB virtio disk, OVMF, and a virtio display. The Windows launcher uses the QEMU distribution inside the lab. The builder and test guest can run sequentially.

To open the existing installed guest from the project directory in PowerShell, run the following command after the previous guest has powered off.

```powershell
python build/lab/launch.py installed --ram 3072 --display sdl
```

Keep `build/lab/acceptance/target.qcow2` and `vars.fd` together. The installed launch attaches those files and the read-only firmware, with networking disabled. Sign in as `nexoraqa` using the local password in `build/lab/acceptance/qa-password.txt`. This account belongs to the installed test disk. New installations use the credentials entered in the installer.

### Start a new test on Linux

From a graphical Arch x86_64 host with qemu-desktop and edk2-ovmf, copy the checkout and candidate release to matching paths. Run `make vm`. The launcher checks the checksum, copies the UEFI variable store and creates a new 48 GiB qcow2 in the project. It supplies no physical disks. Networking starts disconnected. It prints a command of the form `bash scripts/vm.sh installed guest.ABCDEFGH` to restart the same disk with the ISO detached. Use that exact printed directory name.

Use `NEXORA_VM_NETWORK=on make vm` for a separate online case. KVM is preferred, with software emulation as fallback. On a host lacking virgl, enable software rendering for a test by selecting the software-rendered GRUB entry. A VM display and RAM reading do not certify a laptop panel, touch mapping or battery life.
