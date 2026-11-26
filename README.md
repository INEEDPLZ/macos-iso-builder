# PixelParrot OS

An unofficial **Parrot Security OS remix** with:

* a **macOS-style layout**: top menu bar with global app menu, centred floating dock,
  Spotlight-style search on <kbd>Meta</kbd>+<kbd>Space</kbd>, traffic-light window buttons on the
  left, Overview hot corner, "genie" minimise;
* an original **pixel skin** in the style of retro monochrome hacking gadgets:
  orange on black, pixel font, pixel icons, cursors, wallpapers, window frame,
  8-bit sounds, plus a matching boot menu, boot splash and login screen;
* **plug-and-play support for the BrosTrend BE6500 Wi-Fi 7 USB adapter**
  (Realtek RTL8912AU) through a DKMS driver, plus a `wifi-doctor` checker;
* a **Toolbox** app that turns command-line security tools into friendly forms with
  beginner presets, a live "this is the command" preview, per-project **scope
  enforcement**, logs and HTML reports, plus one-click launchers for GUI tools
  (Wireshark, Burp Suite, ZAP, Ghidra, Cutter, Kismet).

![wallpaper](docs/img/wallpaper.png)

![toolbox](docs/img/toolbox.png)

> **Use the security tools only on systems you own or have written permission to test.**

## Quick start

```bash
make iso
```

```bash
make vm-uefi
```

See [docs/BUILD.md](docs/BUILD.md) for requirements and options, and
[docs/VM-TESTING.md](docs/VM-TESTING.md) for the test checklist.

## Documentation

| Doc | What's in it |
|---|---|
| [BUILD.md](docs/BUILD.md) | Building the ISO and packages, config, pinning, repo layout |
| [VM-TESTING.md](docs/VM-TESTING.md) | QEMU/VirtualBox testing, USB pass-through, smoke-test checklist |
| [THEMING.md](docs/THEMING.md) | Palette, how each theme piece is generated, editing sprites |
| [ADDING-A-TOOL.md](docs/ADDING-A-TOOL.md) | Toolbox YAML spec reference |
| [WIFI-BE6500.md](docs/WIFI-BE6500.md) | The BE6500 driver: setup, Secure Boot, limitations |
| [KNOWN-ISSUES.md](docs/KNOWN-ISSUES.md) | Limitations and what has / hasn't been verified |
| [LICENSES/CREDITS.md](LICENSES/CREDITS.md) | Third-party components and licences |

## Packages

| Package | Contents |
|---|---|
| `pixelparrot-theme` | Global theme, colour schemes, Kvantum, Aurorae, icons, cursors, wallpapers, sounds, Konsole, SDDM, Plymouth, GRUB, font |
| `pixelparrot-desktop` | macOS-style layout defaults (`/etc/xdg/pixelparrot` layer, skel, SDDM config) |
| `pixelparrot-wifi-rtl8912au` | rtw89 DKMS driver + firmware, udev/modprobe config, `wifi-doctor` |
| `pixelparrot-toolbox` | Toolbox and Welcome apps, tool specs, menu entries |

## Licence

GPL-3.0-or-later for PixelParrot's own code and art. Third-party parts are listed in
[LICENSES/CREDITS.md](LICENSES/CREDITS.md). PixelParrot is not affiliated with or
endorsed by Parrot Security.
