# Credits and licences

PixelParrot's own code, configuration and pixel art (everything in this
repository unless listed below) is licensed **GPL-3.0-or-later** (see `LICENSE`).
All artwork (mascot "Pix", icons, cursors, wallpapers, window buttons, boot and
login art) is original and generated from the ASCII sprites in
`theme/generator/sprites.py`. No logos, mascots, fonts or icons from other
products are included.

| Component | Source | Licence | Used for |
|---|---|---|---|
| Parrot Security OS + `echo-iso-build` | https://gitlab.com/parrotsec/build/echo-iso-build (pinned in `config.mk`) | GPL-3.0 and package licences | Base system and live-build configuration (fetched at build time, not vendored) |
| Departure Mono font | https://github.com/rektdeckard/departure-mono, © 2024 Helena Zhang & Tobias Fried | MIT (`theme/fonts/LICENSE-DepartureMono.txt`) | UI, terminal, GRUB, login and boot pixel font |
| Kvantum `KvSimplicityDark` theme | https://github.com/tsujan/Kvantum, © Pedram Pourang (tsujan) | GPL-3.0 | Recoloured and squared into the `PixelParrot` Kvantum theme at build time |
| rtw89 out-of-tree driver | https://github.com/morrownr/rtw89 (pinned in `drivers/rtw89/upstream.lock`) | GPL-2.0 OR BSD-3-Clause | DKMS driver for the Realtek RTL8912AU (BrosTrend BE6500) |
| Realtek rtw89 firmware | shipped with the driver above | Realtek redistribution licence (`LICENCE.rtlwifi_firmware.txt`) | Adapter firmware, installed to `/usr/lib/firmware/updates/rtw89` |
| KDE Plasma, KWin, SDDM, Plymouth, GRUB, live-build | Debian/Parrot packages | various free licences | Desktop, boot and build infrastructure (installed from the Parrot archive) |

Trademarks: "Parrot" and "Parrot Security" belong to their owners.
PixelParrot is an unofficial remix and is not endorsed by Parrot Security.
The visual style is *inspired by* retro monochrome handheld gadgets and classic
desktop layouts; it does not use any third-party product's branding.
