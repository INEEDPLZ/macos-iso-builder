# ---- Branding / versions ------------------------------------------------------
DISTRO_NAME     ?= PixelParrot
DISTRO_ID       ?= pixelparrot
VERSION         ?= 0.1.0
ISO_VERSION     ?= $(VERSION)
ARCH            ?= amd64
# Parrot base: "echo" = Parrot 7 (Debian 13 based, KDE Plasma 6)
PARROT_DIST     ?= echo
# Parrot ISO template to build on ("security" = full tool set, "home" = no tools)
BASE_VARIANT    ?= security
MAINTAINER      ?= PixelParrot Builders <builders@pixelparrot.invalid>
# Optional Parrot mirror/snapshot URL (empty = Parrot's default mirror)
PARROT_MIRROR   ?=

# ---- Pinned upstream sources (bump deliberately, see docs/BUILD.md) -------------
PARROT_BUILD_URL    ?= https://gitlab.com/parrotsec/build/echo-iso-build.git
PARROT_BUILD_COMMIT ?= 864241ac3a2804daa870507d3959c1543a49728b
KVANTUM_URL         ?= https://github.com/tsujan/Kvantum.git
KVANTUM_COMMIT      ?= 21bcf482871807c887ee90bfcd95191a93d37e27

# ---- Builder container -------------------------------------------------------------
# Pin by digest for bit-for-bit reproducibility, e.g. parrotsec/core@sha256:...
BUILDER_IMAGE   ?= docker.io/parrotsec/core:latest
CONTAINER       ?= docker
