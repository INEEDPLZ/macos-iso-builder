#!/bin/bash
# Runs inside the privileged parrotsec/core container started by `make iso`.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
echo "== installing build dependencies in the container"
apt-get update -qq
apt-get install -y -qq --no-install-recommends \
    live-build debootstrap cdebootstrap squashfs-tools xorriso rsync git make apt-utils \
    ca-certificates curl dpkg-dev util-linux grub-common python3 python3-pil \
    python3-yaml parrot-archive-keyring >/dev/null
git config --global --add safe.directory '*'
make iso-native
