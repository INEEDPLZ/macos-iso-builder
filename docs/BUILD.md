# Building PixelParrot

## Requirements

* x86-64 Linux machine with **about 50 GB free disk** and 8 GB RAM (16 GB is more comfortable)
* Internet access to `deb.parrot.sh` / `deb.parrotsec.io`, `gitlab.com` and `github.com`
* Either **Docker/Podman** (any distro) or a **Parrot OS / Debian** host for a native build
* For `make debs` alone: `python3`, `python3-pil`, `python3-yaml`, `grub-common` (for `grub-mkfont`), `dpkg-dev`, `git`

## One command

```bash
make iso
```

This runs everything inside a privileged `parrotsec/core` container:

1. `make fetch`: clones the **pinned** commits of Parrot's `echo-iso-build`, Kvantum and the `rtw89` driver into `build/cache/`.
2. `make theme`: regenerates every pixel asset into `build/theme-out/`.
3. `make debs`: builds the four packages into `build/out/debs/`.
4. `build/build.sh`: copies Parrot's live-build tree to `build/work/`, creates a
   `pixelparrot` template (Parrot's `security` template + `build/variant/` + the
   .debs + the pixel boot menu), then runs Parrot's own `auto/config` and `lb build`.

The result is `build/out/iso/PixelParrot-<version>_amd64.iso` plus a `.sha256` file.
A first build typically takes 1 to 2 hours, depending on mirror speed.

Using Podman: `make iso CONTAINER=podman`

## Native build (on Parrot or Debian)

```bash
sudo apt install live-build debootstrap cdebootstrap squashfs-tools xorriso rsync git make apt-utils python3-pil python3-yaml grub-common dpkg-dev parrot-archive-keyring
```

```bash
sudo make iso-native
```

On plain Debian you also need Parrot's archive keyring (`parrot-archive-keyring`)
from the Parrot repository.

## Configuration (`config.mk`)

| Variable | Default | Meaning |
|---|---|---|
| `DISTRO_NAME` | `PixelParrot` | Name in the boot menu, wallpapers, ISO label |
| `VERSION` | `0.1.0` | Package and ISO version |
| `PARROT_DIST` | `echo` | Parrot release (echo = Parrot 7, Debian 13 based, Plasma 6) |
| `BASE_VARIANT` | `security` | Parrot template to extend: `security` (all tools) or `home` (no tools, smaller) |
| `PARROT_BUILD_COMMIT`, `KVANTUM_COMMIT` | pinned SHAs | Upstream revisions; `drivers/rtw89/upstream.lock` pins the driver |
| `BUILDER_IMAGE` | `parrotsec/core:latest` | Pin it by digest for fully repeatable builds |

Override on the command line, e.g. `make iso BASE_VARIANT=home VERSION=0.2.0`.

Extra build-environment switches (environment variables):

| Variable | Use |
|---|---|
| `PARROT_MIRROR` | Mirror used while building (e.g. a local apt cache `http://127.0.0.1:3142`) |
| `PARROT_BINARY_MIRROR` | Mirror written into the finished system (e.g. `https://deb.parrot.sh/parrot`) when `PARROT_MIRROR` is a local cache |
| `EXCLUDE_PACKAGES` | Space-separated packages to keep out of the image (e.g. firmware installers that download from the internet, which fails behind TLS-intercepting proxies) |
| `LB_CACHE_PACKAGES=false` | Don't keep downloaded .debs (saves about 7 GB of disk, but rebuilds are slower) |

## Reproducibility

* All upstream sources are fetched by **exact commit**, verified after checkout.
* All generated art comes from scripts in `theme/generator/`, so the same inputs give the same files.
* Packages still come from the live Parrot archive at build time. For byte-identical
  rebuilds, point the build at a dated snapshot mirror with
  `make iso PARROT_MIRROR=https://your.snapshot/parrot` (written to the `.mirror`
  file that Parrot's `auto/config` reads) and pin `BUILDER_IMAGE` by digest.

## Updating pinned sources

1. Change the commit in `config.mk` or `drivers/rtw89/upstream.lock` (also bump `RTW89_DATE`).
2. `make fetch && make debs && make test`.
3. Build and boot-test the ISO (see `VM-TESTING.md`) before committing.

## Repository layout

```
build/      build.sh (ISO), container-entry.sh, variant/ (live-build overlay: package list, chroot hook)
theme/      generator/ (pixel-art + asset generators), static/ (hand-written theme files),
            layout/ (macOS-style desktop defaults: /etc/xdg layer, skel, sddm), fonts/
drivers/    rtw89/ (BE6500 driver packaging, udev, modprobe), wifi-doctor/
gui-tools/  toolbox/ (PyQt6 app + YAML tool specs + tests), welcome/, desktop/, bin/
packaging/  build-debs.sh + maintainer scripts
scripts/    fetch-sources.sh, vm.sh, lint.sh, clean.sh
docs/       this documentation
```
