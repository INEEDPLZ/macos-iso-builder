"""PixelParrot first-boot welcome: layout tour, Wi-Fi check, authorised use, Toolbox."""
from __future__ import annotations

import os
import shutil
import sys

from PyQt6.QtCore import QProcess, QSettings, Qt
from PyQt6.QtGui import QIcon, QPixmap, QTextCursor
from PyQt6.QtWidgets import (QApplication, QCheckBox, QHBoxLayout, QLabel,
                             QPlainTextEdit, QPushButton, QStackedWidget, QVBoxLayout,
                             QWidget)

from pixeltoolbox import style
from pixeltoolbox.app import AUTHORIZED_USE

DONE_MARKER = os.path.expanduser("~/.config/pixelparrot/welcome-done")
MASCOT_PATHS = ["/usr/share/pixelparrot/mascot.png",
                os.path.join(os.path.dirname(__file__), "..", "..", "build", "theme-out", "misc", "mascot.png")]

TOUR = """
<h3>Top bar</h3>
<p><b>Pixel parrot (top-left)</b>: app launcher, like the Apple menu.<br>
<b>Next to it</b>: the menus of the app you are using (File, Edit, View...).<br>
<b>Right side</b>: Wi-Fi, sound, battery, notifications and the clock.</p>
<h3>Dock (bottom)</h3>
<p>Your favourite apps and running windows. Right-click an app to pin or unpin it.</p>
<h3>Shortcuts</h3>
<p><b>Meta+Space</b> search everything (like Spotlight)<br>
<b>Meta+W</b> or move the mouse to the <b>top-left corner</b>: see all windows<br>
<b>Bottom-right corner</b>: show the desktop<br>
<b>Meta+E</b> files, <b>Ctrl+Alt+T</b> terminal</p>
<h3>Windows</h3>
<p>Close / minimise / maximise buttons are the pixel traffic lights on the <b>left</b>.</p>
"""


class Welcome(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Welcome to PixelParrot")
        self.setWindowIcon(QIcon.fromTheme("pixelparrot-welcome"))
        self.resize(760, 560)
        self.stack = QStackedWidget()
        self.proc = None

        self.stack.addWidget(self._page_hello())
        self.stack.addWidget(self._page_text("1/4  YOUR DESKTOP", TOUR))
        self.stack.addWidget(self._page_wifi())
        self.stack.addWidget(self._page_rules())
        self.stack.addWidget(self._page_toolbox())

        nav = QHBoxLayout()
        self.dont_show = QCheckBox("Don't show again")
        self.dont_show.setChecked(True)
        nav.addWidget(self.dont_show)
        nav.addStretch(1)
        self.back = QPushButton("BACK")
        self.back.clicked.connect(lambda: self._go(-1))
        self.next = QPushButton("NEXT", objectName="Primary")
        self.next.clicked.connect(lambda: self._go(1))
        nav.addWidget(self.back)
        nav.addWidget(self.next)

        lay = QVBoxLayout(self)
        lay.addWidget(self.stack, 1)
        lay.addLayout(nav)
        self._go(0)

    # ---- pages --------------------------------------------------------------------
    def _page_hello(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addStretch(1)
        art = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
        for p in MASCOT_PATHS:
            if os.path.exists(p):
                art.setPixmap(QPixmap(p))
                break
        lay.addWidget(art)
        title = QLabel("WELCOME TO PIXELPARROT", objectName="Title",
                       alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title)
        sub = QLabel("A Parrot OS remix with a macOS-style layout, a pixel skin, "
                     "plug-and-play Wi-Fi 7 and point-and-click security tools.\n"
                     "This quick tour takes about a minute.",
                     objectName="Subtle", alignment=Qt.AlignmentFlag.AlignCenter)
        sub.setWordWrap(True)
        lay.addWidget(sub)
        lay.addStretch(2)
        return w

    def _page_text(self, title: str, html: str) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel(title, objectName="Title"))
        body = QLabel(html)
        body.setTextFormat(Qt.TextFormat.RichText)
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignmentFlag.AlignTop)
        lay.addWidget(body, 1)
        return w

    def _page_wifi(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("2/4  WI-FI ADAPTER CHECK", objectName="Title"))
        info = QLabel("Using the BrosTrend BE6500 (Wi-Fi 7, Realtek RTL8912AU)? Plug it into a "
                      "USB 3 port and press CHECK. The driver is already installed.")
        info.setWordWrap(True)
        lay.addWidget(info)
        btn = QPushButton("CHECK", objectName="Primary")
        btn.clicked.connect(self._run_wifi_doctor)
        lay.addWidget(btn, 0, Qt.AlignmentFlag.AlignLeft)
        self.wifi_out = QPlainTextEdit(objectName="Output")
        self.wifi_out.setReadOnly(True)
        lay.addWidget(self.wifi_out, 1)
        return w

    def _page_rules(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.addWidget(QLabel("3/4  THE ONE RULE", objectName="Title"))
        body = QLabel(AUTHORIZED_USE)
        body.setTextFormat(Qt.TextFormat.RichText)
        body.setWordWrap(True)
        lay.addWidget(body)
        self.accept_box = QCheckBox("I will only test systems I own or have written permission to test")
        self.accept_box.toggled.connect(lambda: self._go(0))
        lay.addWidget(self.accept_box)
        lay.addStretch(1)
        return w

    def _page_toolbox(self) -> QWidget:
        w = self._page_text("4/4  THE TOOLBOX", """
<p>The <b>Toolbox</b> (toolbox icon in the dock) turns command-line security tools
into simple forms:</p>
<p>1. Create a <b>project</b> and list your lab's IPs/domains as its <b>scope</b>.<br>
2. Pick a tool, press <b>Quick</b>, fill in the target.<br>
3. Read the <b>exact command</b> it will run (great for learning).<br>
4. Press <b>RUN</b>. Output is saved, and <b>Export report</b> gives you an HTML report.</p>
<p>Full GUI apps (Wireshark, Burp Suite, ZAP, Ghidra...) are under <b>GUI Apps</b>.</p>""")
        btn = QPushButton("OPEN TOOLBOX", objectName="Primary")
        btn.clicked.connect(lambda: QProcess.startDetached("pixelparrot-toolbox", []))
        w.layout().addWidget(btn, 0, Qt.AlignmentFlag.AlignLeft)
        return w

    # ---- behaviour --------------------------------------------------------------
    def _go(self, delta: int) -> None:
        last = self.stack.count() - 1
        idx = self.stack.currentIndex() + delta
        if idx > last:
            self._finish()
            return
        idx = max(0, idx)
        self.stack.setCurrentIndex(idx)
        self.back.setEnabled(idx > 0)
        self.next.setText("FINISH" if idx == last else "NEXT")
        on_rules = self.stack.currentWidget() is self.stack.widget(3)
        self.next.setEnabled(not on_rules or self.accept_box.isChecked())

    def _run_wifi_doctor(self) -> None:
        exe = shutil.which("wifi-doctor")
        if not exe:
            self.wifi_out.setPlainText("wifi-doctor is not installed (package pixelparrot-wifi-rtl8912au).")
            return
        if self.proc is not None:
            return
        self.wifi_out.clear()
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        env = self.proc.processEnvironment()
        env.insert("NO_COLOR", "1")
        self.proc.setProcessEnvironment(env)
        self.proc.readyReadStandardOutput.connect(self._wifi_read)
        self.proc.finished.connect(self._wifi_done)
        self.proc.start(exe, [])

    def _wifi_read(self) -> None:
        self.wifi_out.moveCursor(QTextCursor.MoveOperation.End)
        self.wifi_out.insertPlainText(bytes(self.proc.readAllStandardOutput()).decode(errors="replace"))

    def _wifi_done(self, *_):
        self.proc.deleteLater()
        self.proc = None

    def _finish(self) -> None:
        if self.accept_box.isChecked():
            QSettings("PixelParrot", "Toolbox").setValue("authorized_use_accepted", True)
        if self.dont_show.isChecked():
            os.makedirs(os.path.dirname(DONE_MARKER), exist_ok=True)
            open(DONE_MARKER, "w").close()
        self.close()


def main() -> int:
    if "--autostart" in sys.argv and os.path.exists(DONE_MARKER):
        return 0
    app = QApplication(sys.argv)
    app.setDesktopFileName("pixelparrot-welcome")
    style.apply(app)
    w = Welcome()
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
