#!/bin/bash
# Build the PixelParrot .deb packages from the repo + generated theme assets.
#
# Usage: packaging/build-debs.sh <theme-out-dir> <rtw89-src-dir> <output-dir>
# Env:   VERSION, MAINTAINER, DISTRO_NAME (normally passed by the Makefile)
#
# Uses only dpkg-deb, so it runs on any Debian/Ubuntu/Parrot host.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
THEME=$(realpath "$1")
RTW89=$(realpath "$2")
OUT=$(realpath -m "$3")
VERSION=${VERSION:?VERSION not set}
MAINTAINER=${MAINTAINER:?MAINTAINER not set}
DISTRO_NAME=${DISTRO_NAME:-PixelParrot}
STAGE="$OUT/.stage"

SCRIPTS="$STAGE/scripts"
rm -rf "$STAGE"
mkdir -p "$STAGE" "$OUT" "$SCRIPTS"
rm -f "$OUT"/pixelparrot-*.deb
# maintainer scripts: static ones as-is, *.in templates rendered later
find "$ROOT/packaging/scripts" -maxdepth 1 -type f ! -name '*.in' -exec cp {} "$SCRIPTS/" \;

# install_file <src> <pkgroot> <dest path> [mode]
inst() { install -D -m "${4:-0644}" "$1" "$2$3"; }
# copy_tree <src dir> <pkgroot> <dest dir>   (keeps symlinks)
copy_tree() { mkdir -p "$2$3"; cp -a "$1/." "$2$3/"; }

# finish_pkg <pkgroot> <name> <version> <arch> <depends> <recommends> <description...>
finish_pkg() {
    local root=$1 name=$2 ver=$3 arch=$4 deps=$5 recs=$6 desc=$7
    mkdir -p "$root/DEBIAN"
    # normalise permissions (executables keep their x bit)
    find "$root" -path "$root/DEBIAN" -prune -o -type d -exec chmod 0755 {} +
    find "$root" -path "$root/DEBIAN" -prune -o -type f ! -perm -u+x -exec chmod 0644 {} +
    find "$root" -path "$root/DEBIAN" -prune -o -type f -perm -u+x -exec chmod 0755 {} +
    # every file under /etc is a conffile
    if [ -d "$root/etc" ]; then
        (cd "$root" && find etc -type f | sed 's#^#/#' | sort) > "$root/DEBIAN/conffiles"
    fi
    local size
    size=$(du -sk --exclude=DEBIAN "$root" | cut -f1)
    {
        echo "Package: $name"
        echo "Version: $ver"
        echo "Architecture: $arch"
        echo "Maintainer: $MAINTAINER"
        echo "Installed-Size: $size"
        [ -n "$deps" ] && echo "Depends: $deps"
        [ -n "$recs" ] && echo "Recommends: $recs"
        echo "Section: misc"
        echo "Priority: optional"
        echo "Homepage: https://parrotsec.org"
        printf 'Description: %s\n' "$desc"
    } > "$root/DEBIAN/control"
    for s in postinst prerm postrm triggers; do
        if [ -f "$SCRIPTS/$name.$s" ]; then
            mode=0755; [ "$s" = triggers ] && mode=0644
            install -m "$mode" "$SCRIPTS/$name.$s" "$root/DEBIAN/$s"
        fi
    done
    dpkg-deb --root-owner-group -Zxz --build "$root" "$OUT/${name}_${ver}_${arch}.deb" >/dev/null
    echo "  [deb] ${name}_${ver}_${arch}.deb ($size KiB)"
}

# ============================================================================
# pixelparrot-theme
# ============================================================================
P="$STAGE/pixelparrot-theme"
S="$ROOT/theme/static"
inst "$ROOT/theme/fonts/DepartureMono-Regular.otf" "$P" /usr/share/fonts/opentype/pixelparrot/DepartureMono-Regular.otf
inst "$ROOT/theme/fonts/LICENSE-DepartureMono.txt" "$P" /usr/share/doc/pixelparrot-theme/LICENSE-DepartureMono.txt
for f in "$S"/color-schemes/*.colors; do inst "$f" "$P" "/usr/share/color-schemes/$(basename "$f")"; done
copy_tree "$S/look-and-feel/org.pixelparrot.desktop" "$P" /usr/share/plasma/look-and-feel/org.pixelparrot.desktop
inst "$THEME/misc/mascot.png" "$P" /usr/share/plasma/look-and-feel/org.pixelparrot.desktop/contents/splash/images/mascot.png
inst "$THEME/misc/preview.png" "$P" /usr/share/plasma/look-and-feel/org.pixelparrot.desktop/contents/previews/preview.png
inst "$THEME/misc/splash-background.png" "$P" /usr/share/plasma/look-and-feel/org.pixelparrot.desktop/contents/previews/splash.png
copy_tree "$S/plasma-theme/PixelParrot" "$P" /usr/share/plasma/desktoptheme/PixelParrot
copy_tree "$THEME/aurorae/PixelParrot" "$P" /usr/share/aurorae/themes/PixelParrot
copy_tree "$THEME/Kvantum/PixelParrot" "$P" /usr/share/Kvantum/PixelParrot
copy_tree "$THEME/icons/PixelParrot" "$P" /usr/share/icons/PixelParrot
copy_tree "$THEME/icons/PixelParrot-cursors" "$P" /usr/share/icons/PixelParrot-cursors
copy_tree "$THEME/wallpapers/PixelParrot" "$P" /usr/share/wallpapers/PixelParrot
copy_tree "$THEME/sounds/pixelparrot" "$P" /usr/share/sounds/pixelparrot
inst "$S/konsole/PixelParrot.colorscheme" "$P" /usr/share/konsole/PixelParrot.colorscheme
inst "$S/konsole/PixelParrot.profile" "$P" /usr/share/konsole/PixelParrot.profile
copy_tree "$S/sddm/pixelparrot" "$P" /usr/share/sddm/themes/pixelparrot
inst "$THEME/misc/login-background.png" "$P" /usr/share/sddm/themes/pixelparrot/background.png
inst "$ROOT/theme/fonts/DepartureMono-Regular.otf" "$P" /usr/share/sddm/themes/pixelparrot/DepartureMono-Regular.otf
copy_tree "$THEME/plymouth/pixelparrot" "$P" /usr/share/plymouth/themes/pixelparrot
copy_tree "$THEME/grub/pixelparrot" "$P" /usr/share/grub/themes/pixelparrot
inst "$THEME/misc/mascot.png" "$P" /usr/share/pixelparrot/mascot.png
mkdir -p "$P/etc/default/grub.d"
cat > "$P/etc/default/grub.d/zz-pixelparrot.cfg" <<'EOF'
# PixelParrot boot menu theme (copied to /boot by pixelparrot-theme's postinst
# so it is readable even when /usr is on an encrypted or separate volume).
GRUB_THEME=/boot/grub/themes/pixelparrot/theme.txt
GRUB_GFXMODE=auto
EOF
inst "$ROOT/LICENSES/CREDITS.md" "$P" /usr/share/doc/pixelparrot-theme/CREDITS.md
finish_pkg "$P" pixelparrot-theme "$VERSION" all \
    "fontconfig, qt6-style-kvantum | qt-style-kvantum" \
    "plymouth, plymouth-label, sddm, breeze-cursor-theme, breeze-icon-theme, breeze-gtk-theme" \
    "$DISTRO_NAME pixel theme (icons, cursors, wallpapers, decorations, boot and login)
 Original orange-on-black pixel-art theme: Plasma global theme, Kvantum widget
 style, Aurorae window decoration with traffic-light buttons, icon and cursor
 themes, 8-bit sound theme, Konsole profile, SDDM login, Plymouth boot splash
 and GRUB theme."

# ============================================================================
# pixelparrot-desktop (macOS-style layout defaults)
# ============================================================================
P="$STAGE/pixelparrot-desktop"
L="$ROOT/theme/layout"
for f in "$L"/xdg/*; do inst "$f" "$P" "/etc/xdg/pixelparrot/$(basename "$f")"; done
inst "$L/env/10-pixelparrot.sh" "$P" /etc/xdg/plasma-workspace/env/10-pixelparrot.sh
# skel files live under /usr/share and are applied to /etc/skel by apply-skel:
# parrot-core rsyncs /etc/skel with --delete, so files dpkg owned there would vanish
copy_tree "$L/skel" "$P" /usr/share/pixelparrot/skel
inst "$L/apply-skel" "$P" /usr/lib/pixelparrot/apply-skel 0755
inst "$L/sddm/zz-pixelparrot.conf" "$P" /etc/sddm.conf.d/zz-pixelparrot.conf
finish_pkg "$P" pixelparrot-desktop "$VERSION" all \
    "pixelparrot-theme (= $VERSION), plasma-workspace, kwin-wayland | kwin-x11, qt6-style-kvantum | qt-style-kvantum" \
    "appmenu-gtk3-module, dolphin, konsole, kate, plasma-discover, echo-themes" \
    "$DISTRO_NAME desktop defaults (macOS-style layout)
 Top menu bar with global menu, centred floating dock, Spotlight-style KRunner
 on Meta+Space, window buttons on the left, Overview hot corner and Finder-like
 Dolphin defaults. Ships as an XDG defaults layer so users' own settings win."

# ============================================================================
# pixelparrot-wifi-rtl8912au (DKMS driver for the BrosTrend BE6500)
# ============================================================================
P="$STAGE/pixelparrot-wifi-rtl8912au"
# shellcheck disable=SC1091
. "$ROOT/drivers/rtw89/upstream.lock"
upstream_ver=$(sed -n 's/^PACKAGE_VERSION="\(.*\)"/\1/p' "$RTW89/dkms.conf")
DKMS_VER="${upstream_ver}.git${RTW89_DATE}"
WIFI_VER="${DKMS_VER}~pp${VERSION}"
SRC="/usr/src/rtw89-$DKMS_VER"
mkdir -p "$P$SRC"
(cd "$RTW89" && find . -maxdepth 1 -type f \( -name '*.c' -o -name '*.h' -o -name Makefile -o -name dkms.conf -o -name '*.conf' -o -name 'LICENSE*' -o -name 'README*' \) -exec cp {} "$P$SRC/" \;)
sed -i "s/^PACKAGE_VERSION=.*/PACKAGE_VERSION=\"$DKMS_VER\"/" "$P$SRC/dkms.conf"
for fw in "$RTW89"/firmware/*.bin; do inst "$fw" "$P" "/usr/lib/firmware/updates/rtw89/$(basename "$fw")"; done
inst "$RTW89/firmware/LICENCE.rtlwifi_firmware.txt" "$P" /usr/share/doc/pixelparrot-wifi-rtl8912au/LICENCE.rtlwifi_firmware.txt
F="$ROOT/drivers/rtw89/files"
inst "$F/pixelparrot-rtw89.conf" "$P" /usr/lib/modprobe.d/pixelparrot-rtw89.conf
inst "$F/pixelparrot-usb-storage-realtek.conf" "$P" /usr/lib/modprobe.d/pixelparrot-usb-storage-realtek.conf
inst "$F/90-pixelparrot-wifi.rules" "$P" /usr/lib/udev/rules.d/90-pixelparrot-wifi.rules
inst "$F/wifi-extra-ids" "$P" /usr/lib/pixelparrot/wifi-extra-ids 0755
inst "$F/wifi-extra-ids.conf" "$P" /etc/pixelparrot/wifi-extra-ids.conf
inst "$ROOT/drivers/wifi-doctor/wifi-doctor" "$P" /usr/bin/wifi-doctor 0755
inst "$ROOT/docs/WIFI-BE6500.md" "$P" /usr/share/doc/pixelparrot-wifi-rtl8912au/WIFI-BE6500.md
for s in postinst prerm; do
    sed "s/@DKMS_VER@/$DKMS_VER/g" "$ROOT/packaging/scripts/pixelparrot-wifi-rtl8912au.$s.in" \
        > "$SCRIPTS/pixelparrot-wifi-rtl8912au.$s"
done
finish_pkg "$P" pixelparrot-wifi-rtl8912au "$WIFI_VER" all \
    "dkms, usb-modeswitch, iw, kmod, udev" \
    "linux-headers-amd64 | linux-headers-generic, mokutil, network-manager, wireless-regdb" \
    "Plug-and-play driver for the BrosTrend BE6500 Wi-Fi 7 USB adapter
 DKMS package of the out-of-tree rtw89 driver (morrownr/rtw89) for Realtek
 RTL8912AU / RTL8922AU and other Realtek Wi-Fi 6/6E/7 chips, with firmware,
 hotplug rules, usb-storage quirks and the wifi-doctor diagnostic tool."

# ============================================================================
# pixelparrot-toolbox (Toolbox + Welcome apps)
# ============================================================================
P="$STAGE/pixelparrot-toolbox"
G="$ROOT/gui-tools"
for f in "$G"/toolbox/pixeltoolbox/*.py; do inst "$f" "$P" "/usr/share/pixelparrot/python/pixeltoolbox/$(basename "$f")"; done
inst "$G/welcome/pixelwelcome.py" "$P" /usr/share/pixelparrot/python/pixelwelcome.py
for f in "$G"/toolbox/tools/*.yaml; do inst "$f" "$P" "/usr/share/pixelparrot/toolbox/tools/$(basename "$f")"; done
inst "$G/bin/pixelparrot-toolbox" "$P" /usr/bin/pixelparrot-toolbox 0755
inst "$G/bin/pixelparrot-welcome" "$P" /usr/bin/pixelparrot-welcome 0755
for d in pixelparrot-toolbox pixelparrot-welcome pixelparrot-wifi-doctor; do
    inst "$G/desktop/$d.desktop" "$P" "/usr/share/applications/$d.desktop"
done
inst "$G/desktop/pixelparrot-welcome-autostart.desktop" "$P" /etc/xdg/autostart/pixelparrot-welcome.desktop
inst "$ROOT/docs/ADDING-A-TOOL.md" "$P" /usr/share/doc/pixelparrot-toolbox/ADDING-A-TOOL.md
finish_pkg "$P" pixelparrot-toolbox "$VERSION" all \
    "python3, python3-pyqt6, python3-yaml, pixelparrot-theme (= $VERSION), pkexec | policykit-1" \
    "konsole, nmap, whois, bind9-dnsutils, sslscan, whatweb, nikto, gobuster, dirb, curl, hashid, libimage-exiftool-perl, binwalk, foremost, binutils, radare2, network-manager" \
    "$DISTRO_NAME Toolbox: point-and-click forms for security tools
 Schema-driven GUI for command-line security tools: beginner presets,
 advanced options, live command preview (teaching mode), embedded output,
 per-project scope enforcement, logs and HTML reports. Also ships the
 first-boot Welcome app."

rm -rf "$STAGE"
