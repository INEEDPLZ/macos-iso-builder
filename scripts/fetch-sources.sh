#!/bin/bash
# Fetch pinned upstream sources into build/cache (idempotent).
# Usage: scripts/fetch-sources.sh   (reads pins from config.mk + drivers/rtw89/upstream.lock)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
CACHE="$ROOT/build/cache"
mkdir -p "$CACHE"

pin() { make -s -C "$ROOT" --no-print-directory print-"$1"; }

# fetch_commit <dir> <url> <commit> [sparse paths...]
fetch_commit() {
    local dir=$1 url=$2 commit=$3; shift 3
    if [ -d "$dir/.git" ] && [ "$(git -C "$dir" rev-parse HEAD 2>/dev/null)" = "$commit" ]; then
        echo "  [ok]    $(basename "$dir") @ ${commit:0:10}"
        return
    fi
    echo "  [fetch] $(basename "$dir") @ ${commit:0:10}"
    rm -rf "$dir"
    git init -q "$dir"
    git -C "$dir" remote add origin "$url"
    if [ $# -gt 0 ]; then
        git -C "$dir" config core.sparseCheckout true
        git -C "$dir" sparse-checkout set --no-cone "$@" >/dev/null
    fi
    for attempt in 1 2 3 4; do
        if git -C "$dir" fetch -q --depth 1 --filter=blob:none origin "$commit"; then break; fi
        [ $attempt -eq 4 ] && { echo "fetch failed: $url" >&2; exit 1; }
        sleep $((attempt * 2))
    done
    git -C "$dir" -c advice.detachedHead=false checkout -q FETCH_HEAD
    [ "$(git -C "$dir" rev-parse HEAD)" = "$commit" ] || { echo "commit mismatch for $url" >&2; exit 1; }
}

# shellcheck disable=SC1091
. "$ROOT/drivers/rtw89/upstream.lock"
fetch_commit "$CACHE/parrot-build" "$(pin PARROT_BUILD_URL)" "$(pin PARROT_BUILD_COMMIT)"
fetch_commit "$CACHE/kvantum" "$(pin KVANTUM_URL)" "$(pin KVANTUM_COMMIT)" \
    "/Kvantum/themes/kvthemes/KvSimplicityDark/" "/Kvantum/COPYING"
fetch_commit "$CACHE/rtw89" "$RTW89_URL" "$RTW89_COMMIT"
