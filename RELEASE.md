**PixelParrot OS 0.1.0**: an unofficial Parrot Security OS 7 ("echo") remix with a macOS-style layout, an orange-on-black pixel skin, a DKMS driver for the BrosTrend BE6500 Wi-Fi 7 USB adapter (Realtek RTL8912AU), and a point-and-click Toolbox for security tools.

Use the included security tools only on systems you own or have written permission to test.

## Download

The ISO is 8.3 GB, so it's split into 5 parts (GitHub allows at most 2 GB per file). Download **all five `.part` files** and the two `.sha256` files into one folder, then join them:

**Linux / macOS**
```bash
cat PixelParrot-0.1.0_amd64.iso.part0 PixelParrot-0.1.0_amd64.iso.part1 PixelParrot-0.1.0_amd64.iso.part2 PixelParrot-0.1.0_amd64.iso.part3 PixelParrot-0.1.0_amd64.iso.part4 > PixelParrot-0.1.0_amd64.iso
sha256sum -c PixelParrot-0.1.0_amd64.iso.sha256
```
(On macOS use `shasum -a 256 -c` instead of `sha256sum -c`.)

**Windows (Command Prompt)**
```
copy /b PixelParrot-0.1.0_amd64.iso.part0 + PixelParrot-0.1.0_amd64.iso.part1 + PixelParrot-0.1.0_amd64.iso.part2 + PixelParrot-0.1.0_amd64.iso.part3 + PixelParrot-0.1.0_amd64.iso.part4 PixelParrot-0.1.0_amd64.iso
certutil -hashfile PixelParrot-0.1.0_amd64.iso SHA256
```

The joined ISO's SHA-256 must match the one in `PixelParrot-0.1.0_amd64.iso.sha256`.
`PARTS.sha256` lists the checksum of each part, if you need to find which download was damaged.

## Write it to USB

Use a USB stick of **16 GB or larger** (everything on it will be erased). Use balenaEtcher or Rufus (choose DD mode if asked), or on Linux:

```bash
sudo dd if=PixelParrot-0.1.0_amd64.iso of=/dev/sdX bs=4M status=progress conv=fsync
```
(Replace `/dev/sdX` with your USB stick, not your hard drive.)

## Booting

* **Turn Secure Boot off** in your PC's UEFI/BIOS settings. The ISO's UEFI bootloader isn't Microsoft-signed, and the Wi-Fi driver needs it off on the live system too.
* Choose **Try / Install** in the boot menu. On first login the Welcome app gives a tour, checks the Wi-Fi adapter, and introduces the Toolbox.
* To install, use the **Install Parrot** icon on the desktop.

## Known limitations

* Built automatically by GitHub Actions from this branch. The same build was boot-tested in a virtual machine (BIOS and UEFI boot menus, boot splash, live desktop), but not yet on real hardware or with the BE6500 adapter plugged in.
* The BE6500's exact USB ID is unconfirmed. If Wi-Fi Doctor doesn't detect it, run `lsusb` and add the ID to `/etc/pixelparrot/wifi-extra-ids.conf`.
* No MLO (Wi-Fi 7 multi-link); packet injection unverified.
* Old Broadcom b43 Wi-Fi firmware isn't preinstalled (`sudo apt install firmware-b43-installer` if you need it).
* Not affiliated with or endorsed by Parrot Security.
