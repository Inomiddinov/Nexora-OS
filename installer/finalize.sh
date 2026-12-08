#!/usr/bin/env bash
set -Eeuo pipefail
cd /var/lib/nexora-install
trust=$(mktemp -d /run/nexora-trust.XXXXXXXX)
trap 'gpgconf --homedir "$trust" --kill gpg-agent; rm -rf -- "$trust"' EXIT
pacman-key --gpgdir "$trust" --init
pacman-key --gpgdir "$trust" --add build-key.gpg
fingerprint=$(gpg --batch --show-keys --with-colons build-key.gpg | awk -F: '$1=="fpr"{print $10;exit}')
pacman-key --gpgdir "$trust" --lsign-key "$fingerprint"
pacman --gpgdir "$trust" -U --noconfirm "./$1"
install -m644 /usr/share/nexora/os-release /etc/os-release.nexora
mv -Tf /etc/os-release.nexora /etc/os-release
printf 'Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch\n' > /etc/pacman.d/mirrorlist
install -m644 /usr/share/nexora/nftables.conf /etc/nftables.conf
systemctl enable NetworkManager bluetooth nftables sddm systemd-timesyncd
systemctl set-default graphical.target
passwd --lock root
id "$2"
visudo -c
plymouth-set-default-theme nexora
# Archinstall handles the encryption hook. Retain its generated hook order.
sed -Ei '/^HOOKS=/ { /plymouth/! s/(udev|systemd)([ )])/\1 plymouth\2/; }' /etc/mkinitcpio.conf
mkinitcpio -P
install -Dm644 /usr/share/grub/themes/nexora/theme.txt /boot/grub/themes/nexora/theme.txt
printf '\nGRUB_DISTRIBUTOR="NEXORA OS"\nGRUB_THEME="/boot/grub/themes/nexora/theme.txt"\n' >> /etc/default/grub
grub-install --target=x86_64-efi --efi-directory=/boot --bootloader-id=NEXORA
printf '%s\n' 'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT quiet splash"' >> /etc/default/grub
grub-mkconfig -o /boot/grub/grub.cfg
test -s /boot/vmlinuz-linux
test -s /boot/initramfs-linux.img
test -s /boot/grub/grub.cfg
test -x /usr/bin/nexora
test ! -e /usr/lib/nexora/install-helper
