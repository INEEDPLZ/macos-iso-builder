"""Generate the PixelParrot freedesktop icon theme."""
from __future__ import annotations

import glob
import os

import yaml

from pixelart import best_render, ensure_dir
from sprites import (EMBLEMS, GLYPHS, TRASH, TRASH_FULL, device_icon, folder_icon,
                     label_icon, logo_icon)

SIZES = (16, 22, 24, 32, 48, 64, 96, 128, 256)

# Context= values must be the freedesktop names; KDE ignores directories with
# anything else (e.g. "Apps"), so their icons silently fall back to other themes.
SPEC_CONTEXT = {"apps": "Applications", "places": "Places", "categories": "Categories"}

# icon name(s) -> (context, sprite factory)
def _catalog():
    places = {
        ("folder", "inode-directory", "folder-orange"): folder_icon(),
        ("folder-home", "user-home"): folder_icon(EMBLEMS["home"]),
        ("folder-documents",): folder_icon(EMBLEMS["docs"]),
        ("folder-download", "folder-downloads"): folder_icon(EMBLEMS["download"]),
        ("folder-music",): folder_icon(EMBLEMS["music"]),
        ("folder-pictures", "folder-images"): folder_icon(EMBLEMS["pictures"]),
        ("folder-videos",): folder_icon(EMBLEMS["videos"]),
        ("folder-desktop", "user-desktop"): folder_icon(EMBLEMS["desktop"]),
        ("folder-network", "folder-remote", "network-workgroup"): folder_icon(EMBLEMS["network"]),
        ("folder-templates",): folder_icon(EMBLEMS["templates"]),
        ("user-trash", "trash-empty"): TRASH,
        ("user-trash-full", "trash-full"): TRASH_FULL,
    }
    apps = {
        ("utilities-terminal", "org.kde.konsole", "konsole", "terminal"): device_icon(GLYPHS["terminal"]),
        ("system-file-manager", "org.kde.dolphin", "dolphin"): device_icon(GLYPHS["folder"]),
        ("firefox-esr", "firefox", "web-browser", "internet-web-browser"): device_icon(GLYPHS["globe"]),
        ("preferences-system", "systemsettings", "org.kde.systemsettings"): device_icon(GLYPHS["gear"]),
        ("system-software-install", "plasmadiscover", "org.kde.discover"): device_icon(GLYPHS["bag"]),
        ("accessories-text-editor", "org.kde.kate", "kate", "org.kde.kwrite", "kwrite"): device_icon(GLYPHS["page"]),
        ("utilities-system-monitor", "org.kde.plasma-systemmonitor", "ksysguard"): device_icon(GLYPHS["monitor"]),
        ("org.kde.spectacle", "spectacle", "applets-screenshooter"): device_icon(GLYPHS["camera"]),
        ("help-browser", "help-contents", "khelpcenter", "org.kde.khelpcenter"): device_icon(GLYPHS["help"]),
        ("accessories-calculator", "org.kde.kcalc", "kcalc"): device_icon(GLYPHS["calc"]),
        ("pixelparrot-toolbox",): device_icon(GLYPHS["toolbox"]),
        ("pixelparrot-welcome",): device_icon(GLYPHS["star"]),
        ("pixelparrot-wifi-doctor",): device_icon(GLYPHS["wifi"]),
        ("start-here", "start-here-kde", "start-here-kde-plasma", "start-here-pixelparrot",
         "distributor-logo", "pixelparrot"): logo_icon(),
    }
    categories = {
        ("pixelparrot-cat-info",): device_icon(GLYPHS["magnifier"]),
        ("pixelparrot-cat-vuln",): device_icon(GLYPHS["bug"]),
        ("pixelparrot-cat-web",): device_icon(GLYPHS["globe"]),
        ("pixelparrot-cat-wireless",): device_icon(GLYPHS["wifi"]),
        ("pixelparrot-cat-passwords",): device_icon(GLYPHS["lock"]),
        ("pixelparrot-cat-forensics",): device_icon(GLYPHS["eye"]),
        ("pixelparrot-cat-reversing",): device_icon(GLYPHS["chip"]),
        ("pixelparrot-cat-reporting",): device_icon(GLYPHS["doc"]),
        ("pixelparrot-cat-gui",): device_icon(GLYPHS["radar"]),
    }
    return {"places": places, "apps": apps, "categories": categories}


def _tool_icons(tools_dir: str):
    out = {}
    for path in sorted(glob.glob(os.path.join(tools_dir, "*.yaml"))):
        with open(path, encoding="utf-8") as fh:
            spec = yaml.safe_load(fh)
        label = spec.get("icon_label") or spec["id"][:3]
        out[(f"pixelparrot-tool-{spec['id']}",)] = label_icon(label)
    return out


def generate(out_dir: str, tools_dir: str) -> None:
    root = ensure_dir(os.path.join(out_dir, "icons", "PixelParrot"))
    catalog = _catalog()
    catalog["apps"].update(_tool_icons(tools_dir))
    dirs = []
    for context, entries in catalog.items():
        for size in SIZES:
            d = f"{size}x{size}/{context}"
            dirs.append((d, size, context, "Fixed"))
            ensure_dir(os.path.join(root, d))
        dirs.append((f"scalable/{context}", 16, context, "Scalable"))
        ensure_dir(os.path.join(root, "scalable", context))
        for names, sprite in entries.items():
            for size in SIZES:
                img = best_render(sprite, size)
                img.save(os.path.join(root, f"{size}x{size}", context, f"{names[0]}.png"), optimize=True)
            with open(os.path.join(root, "scalable", context, f"{names[0]}.svg"), "w") as fh:
                fh.write(sprite.to_svg())
            # aliases as relative symlinks (kept small, survive packaging)
            for alias in names[1:]:
                for size in SIZES:
                    link = os.path.join(root, f"{size}x{size}", context, f"{alias}.png")
                    if not os.path.lexists(link):
                        os.symlink(f"{names[0]}.png", link)
                link = os.path.join(root, "scalable", context, f"{alias}.svg")
                if not os.path.lexists(link):
                    os.symlink(f"{names[0]}.svg", link)

    lines = [
        "[Icon Theme]",
        "Name=PixelParrot",
        "Comment=Original pixel-art icons for PixelParrot OS",
        # Parrot launchers use Flat-Remix icon names; fall back to it before Breeze
        "Inherits=Flat-Remix-Green-Dark,breeze-dark,breeze,hicolor",
        "Example=folder",
        "DisplayDepth=32",
        "Directories=" + ",".join(d for d, *_ in dirs),
        "",
    ]
    for d, size, context, typ in dirs:
        lines += [f"[{d}]", f"Size={size}", f"Context={SPEC_CONTEXT[context]}", f"Type={typ}"]
        if typ == "Scalable":
            lines += ["MinSize=8", "MaxSize=512"]
        lines.append("")
    with open(os.path.join(root, "index.theme"), "w") as fh:
        fh.write("\n".join(lines))
