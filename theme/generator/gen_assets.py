"""Generate wallpapers, window decoration, cursors, sounds, boot and login art."""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import struct
import subprocess
import wave

from PIL import Image

import pixelart as px
from pixelart import Sprite, ensure_dir, text_sprite
from sprites import (BUTTON_COLORS, CURSOR_ALIASES, CURSORS, MASCOT, cursor_sprite,
                     window_button)

DISTRO = os.environ.get("DISTRO_NAME", "PixelParrot")


# =============================================================================
# Wallpapers / backgrounds
# =============================================================================
def _scene(vw: int, vh: int, dark: bool, label: bool = True, mascot: bool = True) -> Image.Image:
    """Draw the PixelParrot scene on a low-res 'virtual pixel' canvas."""
    bg = px.BLACK if dark else px.CREAM
    dot = "#2A2622" if dark else "#D9CDBB"
    ink = px.CREAM if dark else px.BLACK
    s = Sprite.blank(vw, vh, bg)
    for y in range(3, vh, 6):                       # dot grid
        for x in range(3, vw, 6):
            s.rows[y][x] = dot
    # handheld-style screen frame (corner brackets)
    m, arm = 8, 14
    for (cx, cy, dx, dy) in ((m, m, 1, 1), (vw - m - 1, m, -1, 1),
                             (m, vh - m - 1, 1, -1), (vw - m - 1, vh - m - 1, -1, -1)):
        for i in range(arm):
            s.rows[cy][cx + dx * i] = px.ORANGE
            s.rows[cy + dy * i][cx] = px.ORANGE
    # mascot, 3x, centred slightly above the middle
    if not mascot:
        return s.to_image(1)
    big = Sprite([[c for c in row for _ in range(3)] for row in MASCOT.rows for _ in range(3)])
    s.paste(big, (vw - big.width) // 2, vh // 2 - big.height // 2 - 10)
    if label:
        t = text_sprite(DISTRO, ink)
        t2 = Sprite([[c for c in row for _ in range(2)] for row in t.rows for _ in range(2)])
        s.paste(t2, (vw - t2.width) // 2, vh // 2 + big.height // 2)
        tag = text_sprite("hack. learn. repeat.", px.ORANGE)
        s.paste(tag, (vw - tag.width) // 2, vh // 2 + big.height // 2 + 14)
    return s.to_image(1)


def render_background(width: int, height: int, dark: bool = True, label: bool = True,
                      mascot: bool = True) -> Image.Image:
    scale = max(2, height // 270)
    vw, vh = math.ceil(width / scale), math.ceil(height / scale)
    img = _scene(vw, vh, dark, label, mascot).resize((vw * scale, vh * scale), Image.NEAREST)
    return img.crop((0, 0, width, height)).convert("RGB")


WALLPAPER_SIZES = ((1280, 800), (1366, 768), (1920, 1080), (1920, 1200),
                   (2560, 1440), (2560, 1600), (3840, 2160))


def gen_wallpapers(out: str) -> None:
    root = ensure_dir(os.path.join(out, "wallpapers", "PixelParrot"))
    for sub, dark in (("images", False), ("images_dark", True)):
        d = ensure_dir(os.path.join(root, "contents", sub))
        for w, h in WALLPAPER_SIZES:
            render_background(w, h, dark).save(os.path.join(d, f"{w}x{h}.png"), optimize=True)
    render_background(400, 250, True).save(os.path.join(root, "contents", "screenshot.png"))
    meta = {
        "KPlugin": {
            "Id": "PixelParrot", "Name": f"{DISTRO}", "License": "GPL-3.0-or-later",
            "Authors": [{"Name": f"{DISTRO} contributors"}],
        }
    }
    with open(os.path.join(root, "metadata.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


# =============================================================================
# Aurorae window decoration with pixel "traffic light" buttons
# =============================================================================
def _rects_svg_group(gid: str, sprite: Sprite, ox: int, oy: int) -> str:
    body = sprite.to_svg()
    inner = body[body.index(">") + 1: body.rindex("</svg>")]
    return f'<g id="{gid}" transform="translate({ox},{oy})">{inner}</g>'


def gen_aurorae(out: str) -> None:
    root = ensure_dir(os.path.join(out, "aurorae", "PixelParrot"))
    title_h = 24  # TitleEdgeTop + TitleHeight + TitleEdgeBottom
    border = 2

    def frame_parts(prefix: str, line: str) -> str:
        bar, edge = px.SURFACE, "#000000"
        parts, x = [], 0

        def el(name, w, h, draw):
            nonlocal x
            s = Sprite.blank(w, h)
            draw(s, w, h)
            parts.append(_rects_svg_group(f"{prefix}{name}", s, x, 0))
            x += w + 2

        def top_left(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, 0, w, 1, edge)
            s.fill_rect(0, 0, 1, h, edge); s.fill_rect(0, h - 1, w, 1, line)

        def top(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, 0, w, 1, edge); s.fill_rect(0, h - 1, w, 1, line)

        def top_right(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, 0, w, 1, edge)
            s.fill_rect(w - 1, 0, 1, h, edge); s.fill_rect(0, h - 1, w, 1, line)

        def left(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, 0, 1, h, edge)

        def right(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(w - 1, 0, 1, h, edge)

        def center(s, w, h):
            s.fill_rect(0, 0, w, h, bar)

        def bottom_left(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, 0, 1, h, edge); s.fill_rect(0, h - 1, w, 1, edge)

        def bottom(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(0, h - 1, w, 1, edge)

        def bottom_right(s, w, h):
            s.fill_rect(0, 0, w, h, bar); s.fill_rect(w - 1, 0, 1, h, edge); s.fill_rect(0, h - 1, w, 1, edge)

        el("topleft", border, title_h, top_left)
        el("top", 4, title_h, top)
        el("topright", border, title_h, top_right)
        el("left", border, 4, left)
        el("center", 4, 4, center)
        el("right", border, 4, right)
        el("bottomleft", border, border, bottom_left)
        el("bottom", 4, border, bottom)
        el("bottomright", border, border, bottom_right)
        return "".join(parts)

    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="60" '
           'shape-rendering="crispEdges">'
           f'<g transform="translate(0,0)">{frame_parts("decoration-", px.ORANGE)}</g>'
           f'<g transform="translate(0,30)">{frame_parts("decoration-inactive-", px.GREY)}</g>'
           '</svg>')
    with open(os.path.join(root, "decoration.svg"), "w") as fh:
        fh.write(svg)

    for kind in BUTTON_COLORS:
        groups = []
        for n, state in enumerate(("active", "hover", "pressed", "inactive", "deactivated")):
            groups.append(_rects_svg_group(f"{state}-center", window_button(kind, state), n * 9, 0))
        with open(os.path.join(root, f"{kind}.svg"), "w") as fh:
            fh.write('<svg xmlns="http://www.w3.org/2000/svg" width="45" height="7" '
                     'shape-rendering="crispEdges">' + "".join(groups) + "</svg>")

    rc = f"""[General]
ActiveTextColor=244,235,221
InactiveTextColor=140,132,124
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=0
Shadow=true
UseTextShadow=false
LeftButtons=XIA
RightButtons=

[Layout]
BorderLeft={border}
BorderRight={border}
BorderBottom={border}
TitleEdgeTop=5
TitleEdgeBottom=5
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized=5
TitleEdgeBottomMaximized=5
TitleEdgeLeftMaximized=6
TitleEdgeRightMaximized=6
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight=14
ButtonWidth=14
ButtonHeight=14
ButtonSpacing=6
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop=0
PaddingBottom=0
PaddingLeft=0
PaddingRight=0
"""
    with open(os.path.join(root, "PixelParrotrc"), "w") as fh:
        fh.write(rc)
    with open(os.path.join(root, "metadata.desktop"), "w") as fh:
        fh.write(f"""[Desktop Entry]
Name={DISTRO}
Comment=Pixel window frame with traffic-light buttons on the left
X-KDE-PluginInfo-Author={DISTRO} contributors
X-KDE-PluginInfo-Name=PixelParrot
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=GPL-3.0-or-later
X-KDE-PluginInfo-EnabledByDefault=true
""")


# =============================================================================
# Xcursor theme (pure-python writer, no xcursorgen needed)
# =============================================================================
def _xcursor_bytes(images) -> bytes:
    """images: list of (nominal_size, PIL RGBA image, (xhot, yhot))."""
    ntoc = len(images)
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    pos = 16 + ntoc * 12
    toc, chunks = b"", b""
    for nominal, img, (hx, hy) in images:
        w, h = img.size
        toc += struct.pack("<III", 0xFFFD0002, nominal, pos)
        chunk = struct.pack("<IIIIIIIII", 36, 0xFFFD0002, nominal, 1, w, h, hx, hy, 0)
        pixels = bytearray()
        for r, g, b, a in img.getdata():
            # premultiplied ARGB, little-endian
            pixels += struct.pack("<BBBB", b * a // 255, g * a // 255, r * a // 255, a)
        chunk += bytes(pixels)
        chunks += chunk
        pos += len(chunk)
    return header + toc + chunks


def gen_cursors(out: str) -> None:
    root = ensure_dir(os.path.join(out, "icons", "PixelParrot-cursors", "cursors"))
    for name in CURSORS:
        (hx, hy), sprite = cursor_sprite(name)
        images = []
        for scale, nominal in ((2, 24), (3, 36), (4, 48), (6, 72), (8, 96)):
            img = sprite.to_image(scale)
            images.append((nominal, img, (hx * scale, hy * scale)))
        with open(os.path.join(root, name), "wb") as fh:
            fh.write(_xcursor_bytes(images))
        for alias in CURSOR_ALIASES.get(name, []):
            link = os.path.join(root, alias)
            if not os.path.lexists(link):
                os.symlink(name, link)
    with open(os.path.join(out, "icons", "PixelParrot-cursors", "index.theme"), "w") as fh:
        fh.write("[Icon Theme]\nName=PixelParrot Cursors\n"
                 "Comment=Pixel cursors (missing shapes come from Breeze)\n"
                 "Inherits=breeze_cursors\n")
    with open(os.path.join(out, "icons", "PixelParrot-cursors", "cursor.theme"), "w") as fh:
        fh.write("[Icon Theme]\nName=PixelParrot Cursors\nInherits=breeze_cursors\n")


# =============================================================================
# 8-bit sound theme (freedesktop sound theme spec)
# =============================================================================
RATE = 22050


def _square(notes, volume=0.25) -> bytes:
    frames = bytearray()
    for freq, ms in notes:
        n = int(RATE * ms / 1000)
        for i in range(n):
            env = min(1.0, (n - i) / (RATE * 0.01))  # 10ms release, no clicks
            if freq <= 0:
                v = 0.0
            else:
                v = volume * env * (1.0 if (i * freq / RATE) % 1.0 < 0.5 else -1.0)
            frames += struct.pack("<h", int(v * 32767))
    return bytes(frames)


SOUNDS = {
    "bell": [(880, 60), (0, 20), (660, 60)],
    "message-new-instant": [(988, 70), (1319, 110)],
    "message": [(784, 70), (1047, 110)],
    "dialog-information": [(659, 80), (784, 80)],
    "dialog-warning": [(440, 90), (0, 30), (440, 90)],
    "dialog-error": [(330, 120), (247, 180)],
    "complete": [(523, 70), (659, 70), (784, 70), (1047, 140)],
    "device-added": [(523, 60), (784, 90)],
    "device-removed": [(784, 60), (523, 90)],
    "desktop-login": [(392, 90), (523, 90), (659, 90), (784, 90), (1047, 220)],
    "desktop-logout": [(1047, 90), (784, 90), (659, 90), (523, 90), (392, 220)],
    "power-plug": [(659, 60), (988, 90)],
    "power-unplug": [(988, 60), (659, 90)],
    "battery-low": [(330, 100), (0, 60), (330, 100)],
    "trash-empty": [(196, 50), (147, 50), (110, 90)],
    "audio-volume-change": [(1319, 35)],
}


def gen_sounds(out: str) -> None:
    root = ensure_dir(os.path.join(out, "sounds", "pixelparrot", "stereo"))
    for name, notes in SOUNDS.items():
        with wave.open(os.path.join(root, f"{name}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(_square(notes))
    with open(os.path.join(out, "sounds", "pixelparrot", "index.theme"), "w") as fh:
        fh.write("[Sound Theme]\nName=PixelParrot 8-bit\n"
                 "Comment=Square-wave UI sounds\nInherits=freedesktop\nDirectories=stereo\n\n"
                 "[stereo]\nOutputProfile=stereo\n")


# =============================================================================
# Plymouth (boot splash) – script theme with a bobbing mascot + pixel bar
# =============================================================================
def gen_plymouth(out: str, static_dir: str) -> None:
    root = ensure_dir(os.path.join(out, "plymouth", "pixelparrot"))
    for n, dy in enumerate((0, 1, 2, 1)):
        s = Sprite.blank(MASCOT.width, MASCOT.height + 2)
        s.paste(MASCOT, 0, 2 - dy)
        s.to_image(6).save(os.path.join(root, f"mascot-{n}.png"))
    Sprite.blank(1, 1, px.ORANGE).to_image(1).save(os.path.join(root, "seg-on.png"))
    Sprite.blank(1, 1, "#2A2622").to_image(1).save(os.path.join(root, "seg-off.png"))
    Sprite.blank(1, 1, px.CREAM).to_image(1).save(os.path.join(root, "bullet.png"))
    label = text_sprite(DISTRO, px.CREAM)
    label.to_image(4).save(os.path.join(root, "label.png"))
    for f in ("pixelparrot.plymouth", "pixelparrot.script"):
        shutil.copy(os.path.join(static_dir, "plymouth", f), os.path.join(root, f))


# =============================================================================
# GRUB themes (installed system + live ISO) and isolinux splash
# =============================================================================
def _grub_font(font_path: str, out_dir: str, size: int) -> str:
    target = os.path.join(out_dir, f"departure-{size}.pf2")
    subprocess.run(["grub-mkfont", "-s", str(size), "-o", target, font_path], check=True,
                   stderr=subprocess.DEVNULL)  # silences harmless "font feature" warnings
    return target


def _grub_pixmaps(d: str) -> None:
    # 9-slice pixmaps used by boot_menu/progress styles
    def solid(name, color, w=4, h=4):
        Sprite.blank(w, h, color).to_image(1).save(os.path.join(d, name))
    for part in ("c", "n", "s", "e", "w", "ne", "nw", "se", "sw"):
        solid(f"select_{part}.png", px.ORANGE)
        solid(f"menu_{part}.png", px.PANEL if part == "c" else px.ORANGE)
        solid(f"progress_bar_{part}.png", px.PANEL)
        solid(f"progress_highlight_{part}.png", px.ORANGE)
        solid(f"slider_{part}.png", px.ORANGE_DARK)


def gen_grub(out: str, static_dir: str, font_path: str) -> None:
    # Installed-system theme
    d = ensure_dir(os.path.join(out, "grub", "pixelparrot"))
    render_background(1920, 1080, True, label=False).save(os.path.join(d, "background.png"))
    _grub_pixmaps(d)
    for size in (16, 22, 33):
        _grub_font(font_path, d, size)
    shutil.copy(os.path.join(static_dir, "grub", "theme.txt"), os.path.join(d, "theme.txt"))

    # Live ISO theme: same look, file names expected by Parrot's live grub.cfg
    live = ensure_dir(os.path.join(out, "grub-live", "live-theme"))
    _grub_pixmaps(live)
    for size in (16, 22, 33):
        _grub_font(font_path, live, size)
    shutil.copy(os.path.join(static_dir, "grub", "live-theme.txt"), os.path.join(live, "theme.txt"))
    # icons per menu class (--class iso / ram / hdd / nvidia / memtest ...)
    from sprites import GLYPHS, device_icon
    classes = {"iso": "star", "ram": "chip", "hdd": "doc", "nvidia": "monitor",
               "memtest": "chip", "settings": "gear", "display": "monitor",
               "shutdown": "terminal", "reboot": "terminal", "unknown": "help",
               "install": "star", "debian": "terminal", "linux": "terminal"}
    icons = ensure_dir(os.path.join(live, "icons"))
    for cls, glyph in classes.items():
        device_icon(GLYPHS[glyph]).to_image(2).save(os.path.join(icons, f"{cls}.png"))
    text_sprite("ENTER: BOOT   E: EDIT   C: CONSOLE", px.ORANGE).to_image(2).save(
        os.path.join(live, "info.png"))
    render_background(1920, 1080, True, label=False).save(os.path.join(out, "grub-live", "splash.png"))
    render_background(640, 480, True, label=False, mascot=False).save(
        os.path.join(out, "grub-live", "isolinux-splash.png"))


# =============================================================================
# Kvantum widget theme – recoloured, square-cornered KvSimplicityDark (GPL-3)
# =============================================================================
def _lum(hexv: str) -> float:
    r, g, b = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def _mix(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ca, cb))


def _remap(hexv: str) -> str:
    hexv = "#" + hexv.lstrip("#").upper()
    if len(hexv) != 7:
        return hexv
    r, g, b = (int(hexv[i:i + 2], 16) for i in (1, 3, 5))
    if b - max(r, g) > 30:                           # Kvantum blues -> orange accent
        return _mix(px.ORANGE_DARK, px.ORANGE_LIGHT, min(1.0, _lum(hexv) * 1.4))
    # greys -> warm near-blacks, lightness slightly compressed
    return _mix(px.BLACK, px.CREAM, min(1.0, _lum(hexv) * 0.92))


def gen_kvantum(out: str, kvantum_src: str) -> None:
    src = os.path.join(kvantum_src, "KvSimplicityDark")
    if not os.path.isdir(src):
        raise SystemExit(f"Kvantum source not found at {src} (run `make fetch`)")
    root = ensure_dir(os.path.join(out, "Kvantum", "PixelParrot"))
    with open(os.path.join(src, "KvSimplicityDark.svg"), encoding="utf-8") as fh:
        svg = fh.read()
    svg = re.sub(r"#[0-9a-fA-F]{6}\b", lambda m: _remap(m.group(0)), svg)
    svg = re.sub(r'\b(rx|ry)="[0-9.]+"', r'\1="0"', svg)    # square, pixel corners
    with open(os.path.join(root, "PixelParrot.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg)

    with open(os.path.join(src, "KvSimplicityDark.kvconfig"), encoding="utf-8") as fh:
        cfg = fh.read()
    overrides = {
        "window.color": px.SURFACE, "base.color": px.PANEL, "alt.base.color": "#1A1714",
        "button.color": "#2A2622", "light.color": "#3A3530", "mid.light.color": "#2F2A26",
        "dark.color": px.BLACK, "mid.color": "#24201C", "highlight.color": px.ORANGE,
        "inactive.highlight.color": px.ORANGE_DARK, "tooltip.base.color": px.BLACK,
        "text.color": px.CREAM, "window.text.color": px.CREAM, "button.text.color": px.CREAM,
        "disabled.text.color": px.GREY_LIGHT, "tooltip.text.color": px.CREAM,
        "highlight.text.color": px.BLACK, "link.color": px.ORANGE_LIGHT,
        "link.visited.color": px.ORANGE_DARK,
    }
    for key, val in overrides.items():
        cfg = re.sub(rf"^{re.escape(key)}=.*$", f"{key}={val}", cfg, flags=re.M)
    cfg = re.sub(r"^text\.focus\.color=.*$", f"text.focus.color={px.ORANGE_LIGHT}", cfg, flags=re.M)
    cfg = re.sub(r"^(text\.(normal|press|toggle)\.color)=white$", rf"\1={px.CREAM}", cfg, flags=re.M)
    cfg = re.sub(r"^(menu|tooltip)_blur_radius=.*$", r"\1_blur_radius=0", cfg, flags=re.M)
    cfg = re.sub(r"^#?\s*author=.*$", "author=PixelParrot (derived from KvSimplicityDark by Pedram Pourang, GPL-3.0)", cfg, flags=re.M)
    with open(os.path.join(root, "PixelParrot.kvconfig"), "w", encoding="utf-8") as fh:
        fh.write(cfg)


# =============================================================================
# KSplash + SDDM backgrounds and mascot PNGs reused by apps
# =============================================================================
def gen_misc(out: str) -> None:
    d = ensure_dir(os.path.join(out, "misc"))
    MASCOT.to_image(8).save(os.path.join(d, "mascot.png"))
    MASCOT.to_image(4).save(os.path.join(d, "mascot-small.png"))
    render_background(1920, 1080, True, label=False).save(os.path.join(d, "login-background.png"))
    render_background(1920, 1080, True, label=True).save(os.path.join(d, "splash-background.png"))
    render_background(800, 450, True, label=True).save(os.path.join(d, "preview.png"))
