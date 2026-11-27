#!/bin/bash
# Static checks + unit tests. Usage: scripts/lint.sh
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 1
fail=0
step() { printf '\n== %s\n' "$*"; }
bad() { echo "FAIL: $*"; fail=1; }

step "shellcheck"
if command -v shellcheck >/dev/null; then
    # only tracked files: never scan build/ (chroots, multi-GB ISOs)
    mapfile -t sh_files < <(git ls-files -z | xargs -0 grep -lE '^#!(/usr)?/bin/(env )?(ba)?sh' 2>/dev/null)
    for f in packaging/scripts/*.in; do sh_files+=("$f"); done
    shellcheck -S warning "${sh_files[@]}" || bad "shellcheck"
else
    echo "shellcheck not installed, skipping"
fi

step "python compile"
python3 -m py_compile theme/layout/apply-skel theme/generator/*.py gui-tools/toolbox/pixeltoolbox/*.py \
    gui-tools/welcome/pixelwelcome.py gui-tools/bin/pixelparrot-* || bad "py_compile"

step "unit tests"
python3 -m pytest -q gui-tools/toolbox/tests tests || bad "pytest"

step "palette / config consistency"
python3 - <<'EOF' || fail=1
import re, sys, configparser
sys.path.insert(0, "theme/generator")
import pixelart
sys.path.insert(0, "gui-tools/toolbox")
from pixeltoolbox import style
errors = []
for name in ("ORANGE", "ORANGE_DARK", "ORANGE_LIGHT", "BLACK", "PANEL", "SURFACE",
             "GREY", "GREY_LIGHT", "CREAM", "RED", "GREEN"):
    if getattr(pixelart, name).upper() != getattr(style, name).upper():
        errors.append(f"palette {name}: generator {getattr(pixelart, name)} != toolbox {getattr(style, name)}")

def rgb(h):
    h = h.lstrip("#"); return ",".join(str(int(h[i:i+2], 16)) for i in (0, 2, 4))
colors = open("theme/static/color-schemes/PixelParrot.colors").read()
if f"BackgroundNormal={rgb(pixelart.ORANGE)}" not in colors:
    errors.append("color scheme selection colour != palette ORANGE")

# Look-and-feel defaults must agree with the /etc/xdg layer for shared keys
lnf = open("theme/static/look-and-feel/org.pixelparrot.desktop/contents/defaults").read()
pairs = re.findall(r"^\[(\w+)\]\[([^\]]+)\]\n((?:[^\[\n].*\n?)*)", lnf, re.M)
for fname, group, body in pairs:
    path = f"theme/layout/xdg/{fname}"
    try:
        cp = configparser.RawConfigParser(strict=False, interpolation=None)
        cp.optionxform = str
        cp.read(path)
    except Exception as exc:
        errors.append(f"{path}: {exc}"); continue
    for line in body.splitlines():
        if "=" not in line or line.startswith("#"):
            continue
        k, v = line.split("=", 1)
        if cp.has_option(group, k) and cp.get(group, k) != v:
            errors.append(f"{fname}[{group}]{k}: LnF={v} xdg={cp.get(group, k)}")
for e in errors:
    print("FAIL:", e)
sys.exit(1 if errors else 0)
EOF

step "tool specs"
python3 - <<'EOF' || fail=1
import sys
sys.path.insert(0, "gui-tools/toolbox")
from pixeltoolbox.schema import load_tools
tools = load_tools(["gui-tools/toolbox/tools"])
print(f"{len(tools)} tool specs OK")
EOF

step "desktop files"
if command -v desktop-file-validate >/dev/null; then
    desktop-file-validate gui-tools/desktop/*.desktop || bad "desktop files"
else
    echo "desktop-file-validate not installed, skipping"
fi

step "result"
if [ $fail -eq 0 ]; then echo "all checks passed"; else echo "some checks FAILED"; fi
exit $fail
