# Theming guide

Everything visual is generated from code, so it can be changed in one place and
regenerated at every size.

## Palette

Defined in `theme/generator/pixelart.py` (and mirrored in
`gui-tools/toolbox/pixeltoolbox/style.py`; `make test` checks they match):

| Name | Hex | Use |
|---|---|---|
| ORANGE | `#FF8200` | accent, selection, screens on icons |
| ORANGE_DARK / ORANGE_LIGHT | `#B35B00` / `#FFB15C` | pressed states / links, focus |
| BLACK / PANEL / SURFACE | `#0B0B0B` / `#151311` / `#1E1B18` | backgrounds |
| GREY / GREY_LIGHT | `#4A4540` / `#8C847C` | borders / secondary text |
| CREAM | `#F4EBDD` | text |

The light variant (`PixelParrotLight` colour scheme, `images/` wallpapers) uses
cream backgrounds with black ink and the same orange.

## Where each piece comes from

| Piece | Source | Installed to |
|---|---|---|
| Sprites (mascot, glyphs, buttons, cursors) | `theme/generator/sprites.py` (ASCII art) | n/a |
| Icon theme | `gen_icons.py`: device-style app icons, pixel folders, 3-letter tool icons | `/usr/share/icons/PixelParrot` |
| Cursors | `gen_assets.gen_cursors` (writes Xcursor files directly) | `/usr/share/icons/PixelParrot-cursors` |
| Wallpapers (light + dark) | `gen_assets.gen_wallpapers` | `/usr/share/wallpapers/PixelParrot` |
| Window decoration | `gen_assets.gen_aurorae` | `/usr/share/aurorae/themes/PixelParrot` |
| Kvantum widget style | `gen_assets.gen_kvantum` (recolours KvSimplicityDark, squares corners) | `/usr/share/Kvantum/PixelParrot` |
| Colour schemes | `theme/static/color-schemes/` | `/usr/share/color-schemes` |
| Plasma style | `theme/static/plasma-theme/` (colours; shapes fall back to Breeze) | `/usr/share/plasma/desktoptheme/PixelParrot` |
| Global theme + layout | `theme/static/look-and-feel/` | `/usr/share/plasma/look-and-feel/org.pixelparrot.desktop` |
| Konsole | `theme/static/konsole/` | `/usr/share/konsole` |
| SDDM login | `theme/static/sddm/` | `/usr/share/sddm/themes/pixelparrot` |
| Plymouth | `theme/static/plymouth/` + generated frames | `/usr/share/plymouth/themes/pixelparrot` |
| GRUB (installed + live) | `theme/static/grub/` + generated pixmaps/fonts | `/boot/grub/themes/pixelparrot`, ISO `/boot/grub/live-theme` |
| 8-bit sounds | `gen_assets.gen_sounds` (square waves) | `/usr/share/sounds/pixelparrot` |
| Font | `theme/fonts/DepartureMono-Regular.otf` (MIT) | `/usr/share/fonts/opentype/pixelparrot` |

## Editing sprites

Sprites are ASCII grids. Each character is a colour (`.` is transparent):
`K` black, `O` orange, `o` dark orange, `l` light orange, `W` cream,
`G`/`g` greys, `R`/`Y`/`N` traffic-light red/yellow/green, `B` blue.

```python
GLYPHS["terminal"] = """
........
.K......
..K.....
...K....
..K.....
.K..KKK.
........
........"""
```

Then run:

```bash
make theme
```

Preview the results in `build/theme-out/`. PNGs are only ever scaled by whole
numbers (nearest neighbour), so pixels stay sharp. Sizes that are not a
multiple of 16 (22, 24 px) get padding instead of blurry scaling.

## Desktop layout defaults

`theme/layout/xdg/` holds default config files installed as
`/etc/xdg/pixelparrot/`. A Plasma start-up script puts that directory first in
`XDG_CONFIG_DIRS`, so PixelParrot's defaults beat Parrot's while anything a
user changes in System Settings still wins. The panel layout itself (top bar +
dock) is `look-and-feel/.../layouts/org.kde.plasma.desktop-layout.js`, which
Plasma runs for each new user. Keep the global theme's `contents/defaults` in
sync with the xdg files (`make test` compares them).
