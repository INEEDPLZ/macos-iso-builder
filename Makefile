# PixelParrot build entry points. Run `make help`.
include config.mk

SHELL      := /bin/bash
ROOT       := $(CURDIR)
CACHE      := $(ROOT)/build/cache
THEME_OUT  := $(ROOT)/build/theme-out
DEB_OUT    := $(ROOT)/build/out/debs
ISO_OUT    := $(ROOT)/build/out/iso
ISO        := $(ISO_OUT)/$(DISTRO_NAME)-$(ISO_VERSION)_$(ARCH).iso

export DISTRO_NAME DISTRO_ID VERSION ISO_VERSION ARCH PARROT_DIST BASE_VARIANT MAINTAINER PARROT_MIRROR \
       PARROT_BINARY_MIRROR EXCLUDE_PACKAGES LB_CACHE_PACKAGES

.PHONY: help fetch theme debs iso iso-native vm vm-uefi test lint clean distclean print-%

help:
	@echo "PixelParrot $(VERSION) - targets:"
	@echo "  make fetch       fetch pinned upstream sources (Parrot build, Kvantum, rtw89)"
	@echo "  make theme       regenerate all pixel-art/theme assets -> build/theme-out"
	@echo "  make debs        build the pixelparrot-*.deb packages -> build/out/debs"
	@echo "  make iso         build the ISO inside a privileged Parrot container ($(CONTAINER))"
	@echo "  make iso-native  build the ISO directly (root, on a Parrot/Debian host)"
	@echo "  make vm          boot the ISO in QEMU (BIOS);  make vm-uefi  (UEFI)"
	@echo "  make test        unit tests + linters"
	@echo "  make clean       remove build outputs (keeps the source cache)"

print-%:
	@echo '$($*)'

fetch:
	@scripts/fetch-sources.sh

theme: fetch
	@echo "== generating theme assets"
	python3 theme/generator/gen_all.py "$(THEME_OUT)" --static theme/static \
		--tools gui-tools/toolbox/tools --font theme/fonts/DepartureMono-Regular.otf \
		--kvantum "$(CACHE)/kvantum/Kvantum/themes/kvthemes"

debs: theme
	@echo "== building packages"
	packaging/build-debs.sh "$(THEME_OUT)" "$(CACHE)/rtw89" "$(DEB_OUT)"

iso-native: debs
	@if [ "$$(id -u)" != 0 ]; then echo "iso-native must run as root (try: sudo make iso-native)"; exit 1; fi
	build/build.sh

iso:
	$(CONTAINER) run --rm --privileged \
		-v "$(ROOT):/src" -w /src \
		-e DISTRO_NAME -e DISTRO_ID -e VERSION -e ISO_VERSION -e ARCH -e PARROT_DIST \
		-e BASE_VARIANT -e MAINTAINER -e PARROT_MIRROR -e PARROT_BINARY_MIRROR \
		-e EXCLUDE_PACKAGES -e LB_CACHE_PACKAGES \
		$(BUILDER_IMAGE) bash build/container-entry.sh

vm:
	scripts/vm.sh --bios "$(ISO)"

vm-uefi:
	scripts/vm.sh --uefi "$(ISO)"

test: lint

lint:
	@scripts/lint.sh

clean:
	scripts/clean.sh outputs

distclean:
	scripts/clean.sh all
