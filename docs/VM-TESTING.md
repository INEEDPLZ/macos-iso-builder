# Testing the ISO in a VM

Install QEMU (and OVMF for UEFI):

```bash
sudo apt install qemu-system-x86 qemu-utils ovmf
```

Boot the freshly built ISO:

```bash
make vm
```

```bash
make vm-uefi
```

More control with the script directly:

```bash
scripts/vm.sh --uefi --disk 40G build/out/iso/PixelParrot-0.1.0_amd64.iso
```

`--disk` attaches a persistent scratch disk (in `~/.cache/pixelparrot-vm/`) so you
can run the installer and reboot into the installed system.

## Testing the BrosTrend BE6500 inside the VM

Find the adapter's ID with `lsusb`, then pass it through (needs root or a udev
rule giving you access to the USB device):

```bash
sudo scripts/vm.sh --uefi --usb 0bda:8912 build/out/iso/PixelParrot-0.1.0_amd64.iso
```

Inside the VM, open **Wi-Fi Doctor**. USB pass-through is slower than real
hardware; do the speed checks on bare metal.

## VirtualBox

Create a "Debian (64-bit)" VM with 4 GB RAM, 2+ CPUs, VMSVGA graphics with 3D
acceleration and 128 MB video memory. Tick *Enable EFI* for the UEFI test. Attach
the ISO as the optical drive. For the Wi-Fi adapter, install the Extension Pack
and add a USB 3.0 (xHCI) filter for the adapter.

## Smoke-test checklist

| Area | Check |
|---|---|
| Boot | GRUB (UEFI) and isolinux (BIOS) menus show the pixel theme; Plymouth shows the mascot and segmented bar |
| Login | Live session starts; on an installed system SDDM shows the pixel login |
| Layout | Top bar: parrot launcher, global menu, tray, clock. Floating centred dock at the bottom. Window buttons on the left |
| Shortcuts | Meta+Space opens the centred KRunner; top-left hot corner opens Overview; bottom-right shows the desktop |
| Skin | Konsole uses the pixel font and palette; Dolphin icons are pixel folders; cursor is the pixel arrow; UI sounds are 8-bit |
| Welcome | Appears on first login; all 4 pages work; "Don't show again" sticks |
| Toolbox | Authorised-use prompt; create a project, add `10.0.2.0/24` (QEMU user network) as scope, run Nmap *Quick* against `10.0.2.2`; out-of-scope target is refused; Export report opens HTML |
| Wi-Fi | `wifi-doctor` runs; with the adapter passed through it reports the driver as bound |
| Installer | Install to the scratch disk, reboot, re-check theme, GRUB theme and Wi-Fi driver (`dkms status`) |
