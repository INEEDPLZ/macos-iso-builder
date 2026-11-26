#!/bin/bash
# shellcheck disable=SC2054  # commas in arrays below are QEMU option syntax
# Boot a PixelParrot ISO in QEMU for testing.
#
#   scripts/vm.sh --bios ISO                 legacy BIOS boot (isolinux)
#   scripts/vm.sh --uefi ISO                 UEFI boot (GRUB, needs the ovmf package)
#   options:
#     --disk [SIZE]       attach a scratch disk (default 40G) to test the installer
#     --usb VVVV:PPPP     pass a USB device through, e.g. the BrosTrend BE6500
#                         (find the ID with lsusb; needs root or udev permission)
#     --mem MB            RAM (default 4096)
#     --gl                3D-accelerated display (virtio-vga-gl; needs host GPU/GL)
#     --audio             add a sound card (PulseAudio/PipeWire on the host)
set -euo pipefail

mode=""; iso=""; disk=""; disk_size=40G; usb=""; mem=4096; gl=""; audio=""
while [ $# -gt 0 ]; do
    case "$1" in
        --bios) mode=bios ;;
        --uefi) mode=uefi ;;
        --disk) disk=1; if [[ "${2:-}" =~ ^[0-9]+[GM]$ ]]; then disk_size=$2; shift; fi ;;
        --usb) usb=${2:?--usb needs VVVV:PPPP}; shift ;;
        --mem) mem=${2:?--mem needs a size}; shift ;;
        --gl) gl=1 ;;
        --audio) audio=1 ;;
        -h|--help) sed -n '3,15p' "$0"; exit 0 ;;
        *) iso=$1 ;;
    esac
    shift
done
[ -n "$mode" ] || { echo "choose --bios or --uefi" >&2; exit 1; }
[ -f "$iso" ] || { echo "ISO not found: $iso (build it with 'make iso')" >&2; exit 1; }
command -v qemu-system-x86_64 >/dev/null || { echo "install qemu-system-x86" >&2; exit 1; }


args=(-m "$mem" -smp "$(nproc 2>/dev/null || echo 2)" -cdrom "$iso" -boot d
      -device qemu-xhci -device usb-tablet
      -nic user,model=virtio-net-pci)
if [ -n "$gl" ]; then
    args+=(-device virtio-vga-gl -display gtk,gl=on)
else
    args+=(-device virtio-vga -display gtk)
fi
if [ -n "$audio" ]; then
    args+=(-audiodev pa,id=snd0 -device intel-hda -device hda-output,audiodev=snd0)
fi
if [ -w /dev/kvm ]; then
    args+=(-enable-kvm -cpu host)
else
    echo "warning: /dev/kvm not available, the VM will be slow" >&2
fi

state="${XDG_CACHE_HOME:-$HOME/.cache}/pixelparrot-vm"
mkdir -p "$state"
if [ "$mode" = uefi ]; then
    code=""; vars=""
    for c in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/ovmf/OVMF.fd; do
        [ -f "$c" ] && { code=$c; break; }
    done
    [ -n "$code" ] || { echo "UEFI firmware not found: sudo apt install ovmf" >&2; exit 1; }
    for v in /usr/share/OVMF/OVMF_VARS_4M.fd /usr/share/OVMF/OVMF_VARS.fd; do
        [ -f "$v" ] && { vars=$v; break; }
    done
    if [ -n "$vars" ]; then
        [ -f "$state/OVMF_VARS.fd" ] || cp "$vars" "$state/OVMF_VARS.fd"
        args+=(-drive "if=pflash,format=raw,readonly=on,file=$code"
               -drive "if=pflash,format=raw,file=$state/OVMF_VARS.fd")
    else
        args+=(-bios "$code")
    fi
fi

if [ -n "$disk" ]; then
    img="$state/disk-$mode.qcow2"
    [ -f "$img" ] || qemu-img create -f qcow2 "$img" "$disk_size" >/dev/null
    args+=(-drive "file=$img,if=virtio,format=qcow2")
    echo "scratch disk: $img"
fi

if [ -n "$usb" ]; then
    [[ "$usb" =~ ^([0-9a-fA-F]{4}):([0-9a-fA-F]{4})$ ]] || { echo "--usb wants VVVV:PPPP" >&2; exit 1; }
    args+=(-device "usb-host,vendorid=0x${BASH_REMATCH[1]},productid=0x${BASH_REMATCH[2]}")
    echo "passing through USB device $usb (the host loses it while the VM runs)"
fi

echo "booting $iso ($mode)"
exec qemu-system-x86_64 "${args[@]}"
