#!/usr/bin/env bash
set -Eeuo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
cd "$root"
die() { echo "$*" >&2; exit 1; }
[[ $(uname -m) == x86_64 && -e /etc/arch-release ]] || die 'Run inside an x86_64 Arch Linux build VM.'
[[ $EUID != 0 ]] || die 'Use a regular build user with sudo in the disposable guest.'
action=${1:?setup, packages, iso or release}
if [[ $action == setup ]]; then
    exec sudo pacman -Syu --needed base-devel archiso arch-install-scripts squashfs-tools grub dosfstools mtools libisoburn python python-pyqt6 python-psutil git gnupg qemu-desktop edk2-ovmf
fi
python3 scripts/builddir.py init
version=$(cat VERSION)
out="$root/releases/$version"
if [[ $action == release ]]; then
    (cd "$out" && sha256sum --check SHA256SUMS)
    exit
fi
# Use a fresh directory for each run; mkarchiso caches intermediate stages.
work=$(mktemp -d "$root/build/run.XXXXXXXX")
exec > >(tee "$work/build.log") 2>&1
trap 'echo "Build failed at line $LINENO. Log: $work/build.log" >&2' ERR
pkg="$work/pkg"
mkdir "$pkg"
python3 scripts/stage.py common "$pkg/tree"
tar --sort=name --mtime="@${SOURCE_DATE_EPOCH:-1796083200}" --owner=0 --group=0 --numeric-owner -C "$pkg" -czf "$pkg/tree.tar.gz" tree
cp packages/nexora-desktop/PKGBUILD "$pkg"
printf "source=('tree.tar.gz')\nsha256sums=('%s')\n" "$(sha256sum "$pkg/tree.tar.gz" | cut -d' ' -f1)" >> "$pkg/PKGBUILD"
(cd "$pkg" && makepkg --nodeps --cleanbuild --noconfirm)
if [[ $action == packages ]]; then
    echo "Package directory: $pkg"
    exit
fi
[[ $action == iso ]] || die 'Unknown action'
[[ ! -e $out ]] || die "Existing output $out; retain it or move it before building."
[[ $(pacman -Q archiso | cut -d' ' -f2) == 92-* ]] || die 'This profile is validated against archiso 92. Use the documented build guest snapshot.'
profile="$work/profile"
cp -a archiso "$profile"
cp branding/grub/theme.txt "$profile/grub/theme.txt"
cp VERSION "$profile"
overlay="$profile/airootfs"
cp -a "$pkg/tree" "$overlay"
python3 scripts/stage.py live "$overlay"
cat packages/desktop.list packages/live.list | sort -u > "$profile/packages.x86_64"
snapshot=$(python3 -c 'import json; print(json.load(open("configs/snapshot.json"))["date"])')
printf '[options]\nArchitecture = auto\nSigLevel = Required DatabaseOptional\nParallelDownloads = 5\n' > "$profile/pacman.conf"
# Let mkarchiso reuse the exact archives downloaded for the offline installation.
printf 'CacheDir = %s\n' "$work/cache" >> "$profile/pacman.conf"
for repo in core extra; do
    printf '\n[%s]\n' "$repo" >> "$profile/pacman.conf"
    if [[ -n ${NEXORA_SNAPSHOT_MIRROR:-} ]]; then
        printf 'Server = %s/$repo/os/$arch\n' "${NEXORA_SNAPSHOT_MIRROR%/}" >> "$profile/pacman.conf"
    fi
    printf 'Server = https://archive.archlinux.org/repos/%s/$repo/os/$arch\n' "$snapshot" >> "$profile/pacman.conf"
done
mkdir -p "$work/db/local" "$work/cache" "$work/empty"
chmod 755 "$work" "$work/cache"
mapfile -t packages < packages/desktop.list
pm=(sudo pacman --config "$profile/pacman.conf" --root "$work/empty" --dbpath "$work/db" --cachedir "$work/cache" --gpgdir /etc/pacman.d/gnupg --logfile "$work/pacman.log")
"${pm[@]}" -Syw --noconfirm -- "${packages[@]}"
media="$overlay/usr/share/nexora-media"
python3 scripts/offline.py "$root" "$work/db" "$work/cache" "$media/mirror"
cp packages/desktop.list "$media/desktop.list"
archive=("$pkg"/nexora-desktop-*.pkg.tar.*)
[[ ${#archive[@]} == 1 ]] || die 'Expected one locally built package'
cp "${archive[0]}" "$media/"
# Short-lived build identity signs only the distribution package. Never use the operator's GPG home.
export GNUPGHOME="$work/signing"
install -d -m700 "$GNUPGHOME"
gpg --batch --pinentry-mode loopback --passphrase '' --quick-generate-key 'NEXORA image-local package signer' ed25519 sign 0
gpg --batch --detach-sign "$media/$(basename "${archive[0]}")"
gpg --batch --export > "$media/build-key.gpg"
build_fingerprint=$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1=="fpr"{print $10;exit}')
gpg --batch --yes --delete-secret-keys "$build_fingerprint"
gpgconf --kill gpg-agent
unset GNUPGHOME
sudo mkarchiso -v -w "$work/archiso-work" -o "$work/output" "$profile"
image=("$work"/output/*.iso)
[[ ${#image[@]} == 1 && -s ${image[0]} ]] || die 'ISO missing'
mkdir -p "$root/releases"
bundle=$(mktemp -d "$root/releases/.candidate.XXXXXXXX")
cp "${image[0]}" "$bundle/nexora-os-x86_64.iso"
cp "$work/archiso-work/iso/nexora/pkglist.x86_64.txt" "$bundle/live-packages.txt"
cp "$media/mirror/packages.txt" "$bundle/offline-packages.txt"
cp VERSION CHANGELOG.md "$bundle/"
git rev-parse HEAD > "$bundle/source-commit.txt"
cp "$work/build.log" "$bundle/build.log"
(cd "$bundle" && sha256sum nexora-os-x86_64.iso live-packages.txt offline-packages.txt VERSION CHANGELOG.md source-commit.txt build.log > SHA256SUMS)
mv -T --no-clobber "$bundle" "$out"
[[ ! -e $bundle ]] || die 'Another build published this version'
echo "Candidate artifacts: $out"
