#!/usr/bin/env bash
set -Eeuo pipefail
getent passwd live >/dev/null || useradd --create-home --shell /bin/bash live
passwd --lock live
passwd --lock root
# Archinstall's systemd-backed chroots must see mounts under this root-only directory.
install -d -m700 /mnt/nexora
mountpoint -q /mnt/nexora || mount --bind /mnt/nexora /mnt/nexora
mount --make-shared /mnt/nexora
install -m644 /usr/share/nexora/os-release /etc/os-release.nexora
mv -Tf /etc/os-release.nexora /etc/os-release
install -m644 /usr/share/nexora/nftables.conf /etc/nftables.conf
printf 'Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch\n' > /etc/pacman.d/mirrorlist
# Provide read-only package search before networking is available.
install -d /var/lib/pacman/sync
for repo in core extra; do
    install -m644 "/usr/share/nexora-media/mirror/$repo/$repo.db" "/var/lib/pacman/sync/$repo.db"
done
