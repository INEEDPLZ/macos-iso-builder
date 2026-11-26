#!/bin/bash
# Remove build outputs. Usage: scripts/clean.sh outputs|all
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD="$ROOT/build"
[ -d "$BUILD/variant" ] || { echo "refusing: $BUILD does not look like the repo's build dir" >&2; exit 1; }

targets=("$BUILD/theme-out" "$BUILD/out" "$BUILD/work")
[ "${1:-outputs}" = "all" ] && targets+=("$BUILD/cache")

for t in "${targets[@]}"; do
    if [ -d "$BUILD/work/chroot/proc" ] && mountpoint -q "$BUILD/work/chroot/proc" 2>/dev/null; then
        echo "refusing: live-build chroot still has mounts under $BUILD/work (run 'lb clean' there as root)" >&2
        exit 1
    fi
    if [ -e "$t" ]; then
        echo "removing $t"
        rm -rf -- "$t"
    fi
done
