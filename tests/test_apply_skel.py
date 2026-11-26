"""apply-skel must merge PixelParrot keys into Parrot's skel files without losing theirs."""
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
SCRIPT = os.path.join(ROOT, "theme", "layout", "apply-skel")


def test_merge_keeps_parrot_settings(tmp_path):
    cfg = tmp_path / "skel" / ".config"
    cfg.mkdir(parents=True)
    (cfg / "kdeglobals").write_text("[KDE]\nLookAndFeelPackage=org.echo.desktop\nSingleClick=true\n\n"
                                    "[KDE Action Restrictions]\naction/lock_screen=true\n")
    (cfg / "kwinrc").write_text("[Desktops]\nNumber=4\n")
    (cfg / "dolphinrc").write_text("MenuBar=Disabled\n[General]\nShowFullPath=true\n")
    (cfg / "plasma-org.kde.plasma.desktop-appletsrc").write_text("[Containments][1]\n")
    env = dict(os.environ, PIXELPARROT_SKEL=str(tmp_path / "skel"),
               PIXELPARROT_XDG=os.path.join(ROOT, "theme", "layout", "xdg"),
               PIXELPARROT_OWN_SKEL=os.path.join(ROOT, "theme", "layout", "skel"))
    subprocess.run([sys.executable, SCRIPT], check=True, env=env)
    kg = (cfg / "kdeglobals").read_text()
    assert "LookAndFeelPackage=org.pixelparrot.desktop" in kg
    assert "SingleClick=false" in kg                       # ours wins for shared keys
    assert "action/lock_screen=true" in kg                 # Parrot's other groups kept
    kw = (cfg / "kwinrc").read_text()
    assert "Number=4" in kw and "ButtonsOnLeft=XIA" in kw
    assert (cfg / "dolphinrc").read_text().startswith("MenuBar=Disabled\n")   # prelude kept
    assert not (cfg / "plasma-org.kde.plasma.desktop-appletsrc").exists()
    assert (cfg / "Kvantum" / "kvantum.kvconfig").exists()
    # idempotent
    before = kg
    subprocess.run([sys.executable, SCRIPT], check=True, env=env)
    assert (cfg / "kdeglobals").read_text() == before
