#!/usr/bin/env bash
iso_name=nexora-os
iso_label=NEXORA_LIVE
iso_publisher='NEXORA OS contributors'
iso_application='NEXORA OS live desktop'
iso_version="$(cat "$(dirname "${BASH_SOURCE[0]}")/VERSION")"
install_dir=nexora
arch=x86_64
bootmodes=('uefi.grub')
pacman_conf=pacman.conf
airootfs_image_type=squashfs
airootfs_image_tool_options=(-comp zstd -Xcompression-level 6 -b 1M)
file_permissions=(
    ["/usr/bin/nexora-reset-desktop"]="0:0:755"
    ["/usr/lib/nexora/install-helper"]="0:0:755"
    ["/usr/lib/nexora/admin"]="0:0:755"
    ["/usr/bin/nexora"]="0:0:755"
    ["/usr/bin/nexora-session"]="0:0:755"
    ["/usr/bin/nexora-install"]="0:0:755"
    ["/usr/bin/nexora-action"]="0:0:755"
)
