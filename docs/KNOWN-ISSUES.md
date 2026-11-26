# Known issues and limitations

## Not yet verified on real hardware

The ISO build and boot have **not** been run end to end yet: the development
environment could not reach Parrot's package mirror and has no container
runtime or KVM. Everything that could be checked offline was (see the end of
this file). Run `make iso` and the VM checklist in `VM-TESTING.md` before
relying on it.

## Desktop

* **No dock magnification.** Plasma 6 has no magnify-on-hover for panels, and
  Latte Dock is unmaintained for Plasma 6. The dock is a floating, centred,
  fit-to-content Plasma panel that dodges windows.
* **Global menu and GTK apps on Wayland.** Qt/KDE apps show their menus in the
  top bar. GTK apps (Firefox, Wireshark's GTK parts, etc.) only do so in the X11
  session with `appmenu-gtk3-module`. On Wayland they keep their own menus.
* **Pixel font size.** Departure Mono is drawn on an 11 px grid. The defaults use
  8.25 pt (11 px at 96 DPI). With fractional display scaling (125%, 150%) it can
  look uneven; use 100% or 200% scaling, or pick another font in
  *System Settings > Text & Fonts*.
* **Plasma style.** The `PixelParrot` Plasma style only changes colours; panel and
  widget shapes come from Breeze.
* **Parrot updates** that change Parrot's own `/etc/xdg` defaults cannot override
  PixelParrot's (our layer comes first), but a Parrot package that rewrites the
  Plymouth/SDDM theme on upgrade can. Run
  `sudo dpkg-reconfigure pixelparrot-theme` to re-apply.

## Wi-Fi (BrosTrend BE6500 / RTL8912AU)

See `WIFI-BE6500.md` for full details.

* BrosTrend does not support Linux. The driver is the community `rtw89` driver.
* BrosTrend's own USB ID is not confirmed; add it to
  `/etc/pixelparrot/wifi-extra-ids.conf` if it is not detected.
* No MLO. Packet injection is unverified.
* Secure Boot needs a one-time MOK enrolment. On the live ISO with Secure Boot
  enabled the driver will not load.
* The package blacklists the in-kernel `rtw89_*` modules, because otherwise both
  drivers would fight over the adapter. The DKMS build also includes the PCIe
  variants, so built-in Realtek Wi-Fi cards keep working. **If a future kernel
  breaks the DKMS build**, Realtek Wi-Fi (USB and built-in) stops working until
  the driver is updated. To recover, boot the previous kernel from the GRUB
  *Advanced options* menu, or remove the package
  (`sudo apt remove pixelparrot-wifi-rtl8912au`) to fall back to the in-kernel driver.

## Toolbox

* The first tool pack covers 17 command-line tools and 6 GUI launchers. Parrot
  ships hundreds more. Add them as YAML files (`ADDING-A-TOOL.md`).
* Output is shown as plain text. Interactive programs (that ask questions while
  running) should use *Open in terminal*.
* Tools run as root through `pkexec` lose the desktop environment variables.
  That is fine for CLI scanners, but not for GUI programs.
* The scope check works on what you type. It cannot know where a hostname
  resolves, and it does not follow redirects or links a tool discovers itself.

## What was verified during development

* All shell scripts pass `shellcheck`. All Python compiles. 9 Toolbox unit tests pass
  (spec loading, argv building, option-injection rejection, scope logic, report escaping).
* All theme assets are generated. SVGs parse as XML. The Kvantum theme keeps all
  520 element IDs of its base theme. Cursor files have valid Xcursor headers.
  GRUB fonts are named as `theme.txt` expects.
* The Toolbox ran offscreen: forms, presets, command preview, scope refusal,
  and a real run with logging and history.
* The four `.deb` packages build, and their contents and control files were inspected.
