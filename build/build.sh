#!/bin/bash
# Build the PixelParrot live ISO on top of Parrot's official live-build tree.
#
# Runs as root on a Parrot/Debian host (or inside the container via `make iso`).
# Expects `make debs` to have produced build/out/debs and build/theme-out.
#
# How it works:
#   1. copy the pinned Parrot echo-iso-build tree into build/work
#   2. create templates/pixelparrot = Parrot's $BASE_VARIANT template
#      + our overlay (build/variant) + our .debs + our boot theme
#   3. run Parrot's own auto/config + lb build with VARIANT=pixelparrot
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
DISTRO_NAME=${DISTRO_NAME:-PixelParrot}
DISTRO_ID=${DISTRO_ID:-pixelparrot}
ISO_VERSION=${ISO_VERSION:-${VERSION:-dev}}
ARCH=${ARCH:-amd64}
PARROT_DIST=${PARROT_DIST:-echo}
BASE_VARIANT=${BASE_VARIANT:-security}

UPSTREAM="$ROOT/build/cache/parrot-build"
WORK="$ROOT/build/work"
THEME="$ROOT/build/theme-out"
DEBS="$ROOT/build/out/debs"
OUT="$ROOT/build/out/iso"
VARIANT=pixelparrot

die() { echo "build.sh: $*" >&2; exit 1; }
[ "$(id -u)" = 0 ] || die "must run as root"
command -v lb >/dev/null || die "live-build is not installed (apt install live-build)"
[ -d "$UPSTREAM/templates/$BASE_VARIANT" ] || die "missing Parrot build tree; run 'make fetch'"
ls "$DEBS"/pixelparrot-*.deb >/dev/null 2>&1 || die "no packages in $DEBS; run 'make debs'"
[ -f "$THEME/grub-live/splash.png" ] || die "missing theme output; run 'make theme'"

echo "== preparing work tree ($WORK)"
if [ -d "$WORK" ]; then
    (cd "$WORK" && lb clean >/dev/null 2>&1 || true)   # keeps the package cache
fi
mkdir -p "$WORK"
rsync -a --delete --exclude .git --exclude 'templates/spin-*' --exclude iso/ \
    --exclude chroot/ --exclude binary/ --exclude cache/ \
    "$UPSTREAM/" "$WORK/"

# optional mirror (e.g. a dated snapshot for reproducible builds); read by auto/config
if [ -n "${PARROT_MIRROR:-}" ]; then
    echo "$PARROT_MIRROR" > "$WORK/.mirror"
fi

T="$WORK/templates/$VARIANT"
rm -rf -- "$T"
cp -a "$WORK/templates/$BASE_VARIANT" "$T"
rsync -a "$ROOT/build/variant/" "$T/"

# EXCLUDE_PACKAGES="a b": drop packages from the image, e.g. firmware installers
# that download from the internet during install (fails behind TLS-intercepting proxies)
if [ -n "${EXCLUDE_PACKAGES:-}" ]; then
    mkdir -p "$T/archives"
    : > "$T/archives/zz-exclude.pref.chroot"   # build-time only; users can still install them later
    for p in $EXCLUDE_PACKAGES; do
        # drop explicit requests (listing a package as both install and "pkg-" makes apt fail)
        find "$WORK/templates/common/package-lists" "$T/package-lists" -name '*.list.*' \
            -exec sed -i "/^[[:space:]]*${p}[[:space:]]*$/d" {} +
        # and block it when something merely recommends it
        printf 'Package: %s\nPin: version *\nPin-Priority: -1\n\n' "$p" >> "$T/archives/zz-exclude.pref.chroot"
    done
fi

# our packages go into live-build's local repository
mkdir -p "$T/packages.chroot"
cp "$DEBS"/pixelparrot-*.deb "$T/packages.chroot/"

# ---- boot menu theme (overrides files from templates/common) ----------------
C="$WORK/templates/common"
G="$T/bootloaders/grub-pc"
mkdir -p "$G/live-theme/icons" "$T/includes.binary/isolinux"
cp -a "$THEME/grub-live/live-theme/." "$G/live-theme/"
cp "$THEME/grub-live/splash.png" "$G/splash.png"
cp "$THEME/grub-live/isolinux-splash.png" "$T/includes.binary/isolinux/splash.png"

cp "$C/bootloaders/grub-pc/grub.cfg" "$G/grub.cfg"
# load our pixel fonts, brand the live hostname
sed -i 's|^loadfont \$prefix/unicode.pf2$|loadfont $prefix/unicode.pf2\nloadfont $prefix/live-theme/departure-16.pf2\nloadfont $prefix/live-theme/departure-22.pf2\nloadfont $prefix/live-theme/departure-33.pf2|' "$G/grub.cfg"
grep -q 'departure-22.pf2' "$G/grub.cfg" || die "could not patch grub.cfg loadfont lines (upstream changed?)"
sed -i "s/hostname=parrot /hostname=$DISTRO_ID /g" "$G/grub.cfg"

for f in menu.cfg stdmenu.cfg; do
    cp "$C/includes.binary/isolinux/$f" "$T/includes.binary/isolinux/$f"
done
sed -i "s/ISO_TITLE/$DISTRO_NAME/g; s/hostname=parrot /hostname=$DISTRO_ID /g" "$T/includes.binary/isolinux/menu.cfg"
# syslinux colours are #AARRGGBB; the BIOS menu runs at 640x480 and only shows a
# background image of exactly that size (our isolinux/splash.png)
sed -i -e 's/#76a1d0ff/#ffff8200/g' \
       -e 's|^menu background.*|menu background /isolinux/splash.png|' \
       "$T/includes.binary/isolinux/stdmenu.cfg"
grep -q '^menu background /isolinux/splash.png' "$T/includes.binary/isolinux/stdmenu.cfg" \
    || die "could not patch isolinux stdmenu.cfg (upstream changed?)"
sed -i "s/ISO_TITLE/$DISTRO_NAME/g" "$G/live-theme/theme.txt"

echo "== configuring (Parrot auto/config, variant=$VARIANT, base=$BASE_VARIANT)"
cd "$WORK"
export ARCH DIST="$PARROT_DIST" VARIANT ISO_VERSION
lb clean
extra=()
# When building through a local cache/relay (PARROT_MIRROR=http://127.0.0.1:...),
# the finished system must still point at a public mirror.
if [ -n "${PARROT_BINARY_MIRROR:-}" ]; then
    extra+=(--mirror-binary "$PARROT_BINARY_MIRROR" --parent-mirror-binary "$PARROT_BINARY_MIRROR"
            --mirror-binary-security "$PARROT_BINARY_MIRROR")
fi
# LB_CACHE_PACKAGES=false saves several GB of disk (slower rebuilds)
if [ "${LB_CACHE_PACKAGES:-true}" = false ]; then
    extra+=(--cache-packages false)
fi
lb config \
    --iso-application "$DISTRO_NAME" \
    --iso-publisher "$DISTRO_NAME (based on Parrot Security)" \
    --iso-volume "$DISTRO_NAME $ISO_VERSION" \
    "${extra[@]}"

echo "== building (this takes a while)"
mkdir -p "$OUT"
lb build 2>&1 | tee "$OUT/build.log"

iso=$(ls -t live-image-*.iso 2>/dev/null | head -n1 || true)
[ -n "$iso" ] || die "lb build produced no ISO; see $OUT/build.log"
final="$OUT/$DISTRO_NAME-${ISO_VERSION}_$ARCH.iso"
mv "$iso" "$final"
(cd "$OUT" && sha256sum "$(basename "$final")" > "$(basename "$final").sha256")
echo "== done: $final"
cat "$final.sha256"
