#!/usr/bin/env python3
"""Regenerate every generated theme asset into an output directory.

Usage: gen_all.py OUT_DIR --static theme/static --tools gui-tools/toolbox/tools
                 --font theme/fonts/DepartureMono-Regular.otf --kvantum DIR
"""
import argparse
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import gen_assets  # noqa: E402
import gen_icons  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--static", required=True)
    ap.add_argument("--tools", required=True)
    ap.add_argument("--font", required=True)
    ap.add_argument("--kvantum", required=True, help="dir containing KvSimplicityDark/")
    ap.add_argument("--skip-grub", action="store_true", help="skip steps needing grub-mkfont")
    a = ap.parse_args()

    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    os.makedirs(a.out)
    steps = [
        ("icons", lambda: gen_icons.generate(a.out, a.tools)),
        ("cursors", lambda: gen_assets.gen_cursors(a.out)),
        ("wallpapers", lambda: gen_assets.gen_wallpapers(a.out)),
        ("aurorae", lambda: gen_assets.gen_aurorae(a.out)),
        ("sounds", lambda: gen_assets.gen_sounds(a.out)),
        ("plymouth", lambda: gen_assets.gen_plymouth(a.out, a.static)),
        ("kvantum", lambda: gen_assets.gen_kvantum(a.out, a.kvantum)),
        ("misc", lambda: gen_assets.gen_misc(a.out)),
    ]
    if not a.skip_grub:
        steps.append(("grub", lambda: gen_assets.gen_grub(a.out, a.static, a.font)))
    for name, fn in steps:
        print(f"  [gen] {name}")
        fn()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
