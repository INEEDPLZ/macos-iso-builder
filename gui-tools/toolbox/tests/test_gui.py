"""Offscreen GUI tests for the Toolbox (skipped when PyQt6 can't start)."""
import os
import sys

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

QtWidgets = pytest.importorskip("PyQt6.QtWidgets")

TOOLS_DIR = os.path.join(os.path.dirname(__file__), "..", "tools")


@pytest.fixture(scope="module")
def window(tmp_path_factory):
    home = tmp_path_factory.mktemp("home")
    os.environ["HOME"] = str(home)
    os.environ["XDG_CONFIG_HOME"] = str(home / ".config")
    from pixeltoolbox import projects
    projects.ROOT = str(home / "Projects")
    from PyQt6.QtCore import QSettings
    from pixeltoolbox import app as A
    from pixeltoolbox import style
    from pixeltoolbox.schema import load_tools
    qa = QtWidgets.QApplication.instance() or QtWidgets.QApplication(["test"])
    style.apply(qa)
    QSettings("PixelParrot", "Toolbox").setValue("authorized_use_accepted", True)
    w = A.MainWindow(load_tools([TOOLS_DIR]))
    w.project.save_scope("192.168.56.0/24\n")
    w.show()
    yield w, qa
    w.close()


def test_switching_tools_replaces_presets(window):
    w, qa = window
    assert w.select_tool("nmap")
    assert w.page.preset_box.count() == 3
    assert w.select_tool("hashes")            # no presets: old buttons must go
    assert w.page.preset_box.count() == 0
    assert w.select_tool("dig")
    assert w.page.preset_box.count() == 2


def test_preview_and_scope(window):
    w, qa = window
    w.select_tool("nmap")
    w.page.load_values(w.page.tool.preset_values("quick") | {"target": "192.168.56.10"})
    assert w.page.command.toPlainText() == "nmap -sT -F -T4 192.168.56.10"
    assert w.page.error.text() == ""
    w.page.load_values(w.page.tool.preset_values("quick") | {"target": "8.8.8.8"})
    assert "outside this project's scope" in w.page.error.text()
    assert not w.page.run_btn.isEnabled()


def test_real_run_is_logged(window, tmp_path):
    w, qa = window
    sample = tmp_path / "s.txt"
    sample.write_text("hi\n")
    w.select_tool("hashes")
    w.page.load_values({"file": str(sample)})
    w.page.run()
    assert w.page.proc is not None
    w.page.proc.waitForFinished(5000)
    qa.processEvents()
    out = w.page.output.toPlainText()
    assert "98ea6e4f216f2fb4b69fff9b3a44842c38686ca685f3f55dc48c5d3fb1107be4" in out
    assert w.project.history()[-1]["exit_code"] == 0
