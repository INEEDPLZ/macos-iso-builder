"""The generated icon theme must use freedesktop Context names (KDE rejects others)."""
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "theme", "generator"))

VALID = {"Actions", "Animations", "Applications", "Categories", "Devices", "Emblems",
         "Emotes", "FileSystems", "International", "MimeTypes", "Places", "Status"}


def test_index_theme_contexts(tmp_path):
    import gen_icons
    gen_icons.generate(str(tmp_path), os.path.join(ROOT, "gui-tools", "toolbox", "tools"))
    index = (tmp_path / "icons" / "PixelParrot" / "index.theme").read_text()
    contexts = {ln.split("=", 1)[1] for ln in index.splitlines() if ln.startswith("Context=")}
    assert contexts and contexts <= VALID, contexts
    assert (tmp_path / "icons" / "PixelParrot" / "48x48" / "apps" / "pixelparrot-toolbox.png").exists()
