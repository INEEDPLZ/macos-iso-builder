# BrosTrend BE6500 Wi-Fi 7 USB adapter on PixelParrot

## What the adapter is

| | |
|---|---|
| Product | BrosTrend BE6500 USB Wi-Fi 7 adapter (model **BE1**), tri-band 2.4/5/6 GHz |
| Chipset | **Realtek RTL8912AU** (per BrosTrend's specification page) |
| Vendor Linux support | **None.** BrosTrend lists Windows 10/11 only. |
| Linux driver used here | `rtw89` out-of-tree driver by morrownr (`rtw89_8922au_git` module, which covers RTL8912AU and RTL8922AU) |

Mainline Linux's in-kernel `rtw89` driver is only gaining RTL8912AU USB support
in late 2026 kernels (and early versions ran it in USB 2 mode only), so
PixelParrot ships the out-of-tree driver as a DKMS package instead. It
rebuilds itself automatically for every new kernel.

## What PixelParrot sets up for you (package `pixelparrot-wifi-rtl8912au`)

* **DKMS driver** in `/usr/src/rtw89-<version>/`, built for each installed kernel.
* **Firmware** in `/usr/lib/firmware/updates/rtw89/` (takes priority over the
  distro firmware without overwriting it).
* **Blacklist** of the in-kernel `rtw89_*` modules so the two drivers do not fight
  (`/usr/lib/modprobe.d/pixelparrot-rtw89.conf`).
* **USB 3 mode switching** enabled (`switch_usb_mode=y`).
* **usb-storage quirk + usb-modeswitch**: Realtek dongles first appear as a fake
  "driver CD" (`0bda:1a2b`); this makes them switch to Wi-Fi mode right away.
* **Hotplug rule** (`/usr/lib/udev/rules.d/90-pixelparrot-wifi.rules`) that binds
  any extra USB IDs you list in `/etc/pixelparrot/wifi-extra-ids.conf`.
* **NetworkManager** manages the adapter like any other Wi-Fi card: pick a
  network from the Wi-Fi icon in the top bar.
* **`wifi-doctor`**: a read-only check you can run in a terminal, from the
  Toolbox (*Wireless > Wi-Fi Doctor*), from the app menu, or from the Welcome app.

## First plug-in

1. Plug the adapter into a **USB 3** port directly on the computer (not a hub).
2. Run `wifi-doctor` (or open **Wi-Fi Doctor** from the menu).
3. Connect from the Wi-Fi icon in the top bar.

### If wifi-doctor says "no supported adapter found"

The driver recognises the Realtek reference ID `0bda:8912` and a list of
third-party IDs, but **BrosTrend's exact USB ID has not been verified yet**.
If yours is not recognised:

```bash
lsusb
```

Find the Realtek / BrosTrend line, for example `ID 1234:abcd Realtek ...`, then:

```bash
echo 1234:abcd | sudo tee -a /etc/pixelparrot/wifi-extra-ids.conf
```

Unplug and replug the adapter, then run `wifi-doctor` again. If it works, please
report the ID so it can be added to the defaults.

## Secure Boot

DKMS modules have to be signed with a key your firmware trusts. PixelParrot
never ships a shared signing key in the ISO, so on an installed system with
Secure Boot enabled:

```bash
sudo dpkg-reconfigure pixelparrot-wifi-rtl8912au
```

```bash
sudo mokutil --import /var/lib/dkms/mok.pub
```

Reboot, choose **Enroll MOK** in the blue MOK manager screen, and enter the
password you set. On the **live ISO** with Secure Boot on, the driver cannot
load; boot with Secure Boot disabled to use the adapter live.

## Bands, Wi-Fi 7 features and limitations (be honest)

| Feature | Status |
|---|---|
| 2.4 GHz / 5 GHz | Expected to work |
| 6 GHz | Needs a correct regulatory domain (`sudo iw reg set US`, or set the country in Wi-Fi settings), an AP that offers 6 GHz, and WPA3 |
| Wi-Fi 7 (EHT) rates, 320 MHz | Depends on driver maturity; `wifi-doctor` reports whether EHT is advertised |
| MLO (multi-link) | **Not supported** by the Linux driver |
| USB 3 speed | Needs a USB 3 port; `wifi-doctor` warns if it is stuck in USB 2 mode |
| Monitor mode | `rtw89` lists monitor mode; `wifi-doctor` shows what the driver reports |
| Packet injection | **Not verified.** Injection support in `rtw89` is limited/unproven. For wireless security work, use an adapter with well-known injection support |
| Bluetooth | The BE6500 has none |

If the adapter disconnects in a loop, set `switch_usb_mode=n` in
`/usr/lib/modprobe.d/pixelparrot-rtw89.conf` (copy it to `/etc/modprobe.d/`
first so updates keep your change) and replug.

## Removing the driver

```bash
sudo apt remove pixelparrot-wifi-rtl8912au
```

This unregisters the DKMS module and removes the blacklist, so the in-kernel
driver takes over again.
