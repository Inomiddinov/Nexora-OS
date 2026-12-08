#!/usr/bin/env bash
set -Eeuo pipefail
root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
python3 scripts/builddir.py init
vmroot="$root/build/vms"
mkdir -p "$vmroot"
case ${1:-live} in
    live)
        release="$root/releases/$(cat VERSION)"
        (cd "$release" && sha256sum -c SHA256SUMS)
        vm=$(mktemp -d "$vmroot/guest.XXXXXXXX")
        code=/usr/share/edk2/x64/OVMF_CODE.4m.fd
        vars=/usr/share/edk2/x64/OVMF_VARS.4m.fd
        [[ -r $code && -r $vars ]] || { echo 'Install edk2-ovmf with 4 MiB x64 OVMF firmware.' >&2; exit 1; }
        cp "$vars" "$vm/vars.fd"
        cp "$code" "$vm/code.fd"
        qemu-img create -f qcow2 "$vm/disk.qcow2" 48G
        args=(-cdrom "$release/nexora-os-x86_64.iso" -boot once=d)
        echo "After shutdown: bash scripts/vm.sh installed $(basename "$vm")"
        ;;
    installed)
        [[ ${2:-} =~ ^guest\.[[:alnum:]]{8}$ ]] || exit 2
        vm="$vmroot/$2"
        args=(-boot c)
        ;;
    *) exit 2 ;;
esac
[[ $(realpath "$vm") == "$vmroot/"* && -f $vm/disk.qcow2 && ! -L $vm/disk.qcow2 ]] || exit 2
network=(-nic none)
[[ ${NEXORA_VM_NETWORK:-off} != on ]] || network=(-nic user,model=virtio-net-pci)
# Software rendering works on hosts lacking virgl; test the GL path separately.
exec qemu-system-x86_64 -machine q35,accel=kvm:tcg -m "${NEXORA_VM_RAM:-4096}" -smp 2 -cpu max \
    -drive "if=pflash,format=raw,readonly=on,file=$vm/code.fd" -drive "if=pflash,format=raw,file=$vm/vars.fd" \
    -drive "if=virtio,format=qcow2,file=$vm/disk.qcow2" -device virtio-vga -display gtk \
    -device qemu-xhci -device usb-tablet "${network[@]}" "${args[@]}"
