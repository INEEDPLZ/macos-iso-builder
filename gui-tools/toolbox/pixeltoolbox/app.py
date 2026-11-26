"""PixelParrot Toolbox: friendly forms for command-line security tools."""
from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import shlex
import shutil
import sys
from typing import Dict, List, Optional

from PyQt6.QtCore import QProcess, QSettings, Qt, QUrl
from PyQt6.QtGui import QAction, QDesktopServices, QIcon, QTextCursor
from PyQt6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog,
                             QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout,
                             QInputDialog, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QMainWindow, QMessageBox, QPlainTextEdit,
                             QPushButton, QScrollArea, QSplitter, QToolBar, QVBoxLayout,
                             QWidget)

from . import projects, style
from .schema import CATEGORIES, Option, Tool, default_tool_dirs, load_tools
from .validators import ValidationError

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07")

AUTHORIZED_USE = (
    "<b>Use these tools only on systems you own or have explicit, written "
    "permission to test.</b><br><br>"
    "Scanning or attacking other people's networks, websites or devices is "
    "illegal in most countries, even if you mean no harm.<br><br>"
    "Every Toolbox project has a <b>scope</b>: the IPs and domains you are allowed "
    "to test. Tools that touch the network refuse targets outside it.<br><br>"
    "Good places to practise: your own lab VMs (e.g. Metasploitable, DVWA, "
    "OWASP Juice Shop) and legal training platforms."
)


# =============================================================================
# Small dialogs
# =============================================================================
class ScopeDialog(QDialog):
    def __init__(self, project: projects.Project, parent=None):
        super().__init__(parent)
        self.project = project
        self.setWindowTitle(f"Scope: {project.name}")
        self.resize(520, 420)
        lay = QVBoxLayout(self)
        intro = QLabel("One entry per line: an IP (10.0.0.5), a range (10.0.0.0/24) "
                       "or a domain (lab.example, also covers its subdomains). "
                       "Lines starting with # are comments.")
        intro.setWordWrap(True)
        lay.addWidget(intro)
        self.edit = QPlainTextEdit(project.scope_text())
        lay.addWidget(self.edit)
        self.error = QLabel(objectName="Error")
        lay.addWidget(self.error)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save
                                   | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

    def _save(self):
        try:
            self.project.save_scope(self.edit.toPlainText())
        except ValueError as exc:
            self.error.setText(str(exc))
            return
        self.accept()


def ensure_authorized_use(parent=None) -> bool:
    settings = QSettings("PixelParrot", "Toolbox")
    if settings.value("authorized_use_accepted", False, type=bool):
        return True
    box = QMessageBox(parent)
    box.setWindowTitle("Before you start")
    box.setTextFormat(Qt.TextFormat.RichText)
    box.setText(AUTHORIZED_USE)
    box.setIcon(QMessageBox.Icon.Warning)
    ok = box.addButton("I understand and will only test with permission",
                       QMessageBox.ButtonRole.AcceptRole)
    box.addButton("Quit", QMessageBox.ButtonRole.RejectRole)
    box.exec()
    if box.clickedButton() is ok:
        settings.setValue("authorized_use_accepted", True)
        return True
    return False


# =============================================================================
# Tool page: form -> command preview -> run with live output
# =============================================================================
class ToolPage(QWidget):
    def __init__(self, window: "MainWindow"):
        super().__init__()
        self.win = window
        self.tool: Optional[Tool] = None
        self.widgets: Dict[str, QWidget] = {}
        self.rows: Dict[str, List[QWidget]] = {}
        self.proc: Optional[QProcess] = None
        self.log_fh = None
        self.run_meta: Dict = {}

        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        self.title = QLabel(objectName="Title")
        self.desc = QLabel(objectName="Subtle")
        self.desc.setWordWrap(True)
        self.banner = QLabel(objectName="Warn")
        self.banner.setWordWrap(True)
        self.banner.hide()
        outer.addWidget(self.title)
        outer.addWidget(self.desc)
        outer.addWidget(self.banner)

        # presets + advanced toggle
        row = QHBoxLayout()
        self.preset_box = QHBoxLayout()
        row.addLayout(self.preset_box)
        row.addStretch(1)
        self.as_root = QCheckBox("Run as administrator")
        self.as_root.toggled.connect(self.update_preview)
        row.addWidget(self.as_root)
        self.advanced = QCheckBox("Advanced options")
        self.advanced.toggled.connect(self._apply_advanced)
        row.addWidget(self.advanced)
        outer.addLayout(row)

        self.form_host = QWidget()
        self.form = QFormLayout(self.form_host)
        self.form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.form_host)
        scroll.setMinimumHeight(160)

        # command preview (teaching mode)
        cmd_label = QLabel("COMMAND THAT WILL RUN")
        cmd_label.setObjectName("Subtle")
        self.command = QPlainTextEdit(objectName="Command")
        self.command.setReadOnly(True)
        self.command.setMaximumHeight(56)
        self.error = QLabel(objectName="Error")
        self.error.setWordWrap(True)

        buttons = QHBoxLayout()
        self.run_btn = QPushButton("RUN", objectName="Primary")
        self.run_btn.clicked.connect(self.run)
        self.stop_btn = QPushButton("STOP", objectName="Danger")
        self.stop_btn.clicked.connect(self.stop)
        self.stop_btn.setEnabled(False)
        self.copy_btn = QPushButton("Copy command")
        self.copy_btn.clicked.connect(lambda: QApplication.clipboard().setText(self.command.toPlainText()))
        self.term_btn = QPushButton("Open in terminal")
        self.term_btn.clicked.connect(self.open_in_terminal)
        self.install_btn = QPushButton("Install tool")
        self.install_btn.clicked.connect(self.install)
        self.docs_btn = QPushButton("Docs")
        self.docs_btn.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(self.tool.docs)))
        for b in (self.run_btn, self.stop_btn, self.copy_btn, self.term_btn, self.install_btn, self.docs_btn):
            buttons.addWidget(b)
        buttons.addStretch(1)

        self.output = QPlainTextEdit(objectName="Output")
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(20000)
        self.output.setPlaceholderText("Output appears here. Every run is saved in the project's logs folder.")

        top = QWidget()
        tl = QVBoxLayout(top)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.addWidget(scroll)
        tl.addWidget(cmd_label)
        tl.addWidget(self.command)
        tl.addWidget(self.error)
        tl.addLayout(buttons)
        split = QSplitter(Qt.Orientation.Vertical)
        split.addWidget(top)
        split.addWidget(self.output)
        split.setStretchFactor(1, 1)
        outer.addWidget(split, 1)

    # ---- building the form ----------------------------------------------------
    def set_tool(self, tool: Tool) -> None:
        if self.proc is not None:
            return  # keep the running tool's page
        self.tool = tool
        self.title.setText(tool.name.upper())
        self.desc.setText(tool.description)
        self.widgets.clear()
        self.rows.clear()
        while self.form.rowCount():
            self.form.removeRow(0)
        while self.preset_box.count():
            widget = self.preset_box.takeAt(0).widget()
            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()
        for name in tool.presets:
            b = QPushButton(name.capitalize())
            b.setToolTip(f"Fill the form with the '{name}' preset")
            b.clicked.connect(lambda _=False, n=name: self.load_values(self.tool.preset_values(n)))
            self.preset_box.addWidget(b)

        for opt in tool.options:
            w = self._widget_for(opt)
            self.widgets[opt.id] = w
            label = QLabel(opt.label + (" *" if opt.required else ""))
            if opt.help:
                label.setToolTip(opt.help)
                w.setToolTip(opt.help)
            self.form.addRow(label, w)
            self.rows[opt.id] = [label, w]

        self.as_root.setVisible(tool.allow_root)
        self.as_root.setChecked(False)
        self.advanced.setVisible(any(o.advanced for o in tool.options))
        self.docs_btn.setVisible(bool(tool.docs))
        is_launcher = tool.kind == "launcher"
        for b in (self.copy_btn, self.term_btn, self.stop_btn):
            b.setVisible(not is_launcher)
        self.run_btn.setText("LAUNCH" if is_launcher else "RUN")

        installed = tool.installed()
        self.install_btn.setVisible(not installed and bool(tool.package))
        if not installed:
            pkg = tool.package or "?"
            self.banner.setText(f"Not installed. Click 'Install tool' or run: sudo apt install {pkg}")
            self.banner.show()
        else:
            self.banner.hide()
        start = "quick" if "quick" in tool.presets else None
        self.load_values(tool.preset_values(start) if start else tool.defaults())
        self._apply_advanced()

    def _widget_for(self, opt: Option) -> QWidget:
        if opt.type == "bool":
            w = QCheckBox()
            w.toggled.connect(self.update_preview)
            return w
        if opt.type == "choice":
            w = QComboBox()
            for c in opt.choices:
                w.addItem(c.get("label", c["value"]), c["value"])
            w.currentIndexChanged.connect(self.update_preview)
            return w
        line = QLineEdit()
        line.setPlaceholderText(opt.placeholder)
        line.textChanged.connect(self.update_preview)
        if opt.type in ("file", "savefile", "dir"):
            host = QWidget()
            lay = QHBoxLayout(host)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.addWidget(line, 1)
            browse = QPushButton("Browse")
            browse.clicked.connect(lambda _=False, o=opt, le=line: self._browse(o, le))
            lay.addWidget(browse)
            host.line = line  # type: ignore[attr-defined]
            return host
        return line

    def _browse(self, opt: Option, line: QLineEdit) -> None:
        start = line.text() or os.path.expanduser("~")
        if opt.type == "dir":
            path = QFileDialog.getExistingDirectory(self, opt.label, start)
        elif opt.type == "savefile":
            path, _ = QFileDialog.getSaveFileName(self, opt.label, start)
        else:
            path, _ = QFileDialog.getOpenFileName(self, opt.label, start)
        if path:
            line.setText(path)

    def _apply_advanced(self) -> None:
        if not self.tool:
            return
        show_all = self.advanced.isChecked()
        for opt in self.tool.options:
            for w in self.rows.get(opt.id, []):
                w.setVisible(show_all or not opt.advanced)

    # ---- values -----------------------------------------------------------------
    def load_values(self, values: Dict) -> None:
        for opt in self.tool.options:
            w = self.widgets[opt.id]
            val = values.get(opt.id)
            if isinstance(w, QCheckBox):
                w.setChecked(bool(val))
            elif isinstance(w, QComboBox):
                idx = w.findData(val if val is not None else (opt.default or ""))
                w.setCurrentIndex(max(idx, 0))
            else:
                line = getattr(w, "line", w)
                line.setText("" if val is None else str(val))
        self.update_preview()

    def values(self) -> Dict:
        out = {}
        for opt in self.tool.options:
            w = self.widgets[opt.id]
            if isinstance(w, QCheckBox):
                out[opt.id] = w.isChecked()
            elif isinstance(w, QComboBox):
                out[opt.id] = w.currentData()
            else:
                out[opt.id] = getattr(w, "line", w).text()
        return out

    def _validated(self):
        clean = self.tool.validate(self.values())
        for target in self.tool.scope_targets(clean):
            problem = self.win.project.scope().explain(target) if self.win.project else \
                "Create a project first."
            if problem:
                raise ValidationError(problem)
        return clean

    def update_preview(self, *_):
        if not self.tool:
            return
        if self.tool.kind == "launcher":
            self.command.setPlainText(shlex.join(self.tool.exec_cmd))
            self.error.clear()
            self.run_btn.setEnabled(self.tool.installed() and self.proc is None)
            return
        try:
            clean = self._validated()
        except ValidationError as exc:
            self.error.setText(str(exc))
            try:
                partial = self.tool.command_preview(
                    {o.id: (v if not isinstance(v, str) or v else None)
                     for o, v in zip(self.tool.options, self.values().values())},
                    self.as_root.isChecked())
            except Exception:  # preview is best-effort while the form is invalid
                partial = ""
            self.command.setPlainText(partial)
            self.run_btn.setEnabled(False)
            return
        self.error.clear()
        self.command.setPlainText(self.tool.command_preview(clean, self.as_root.isChecked()))
        self.run_btn.setEnabled(self.tool.installed() and self.proc is None)

    # ---- running ------------------------------------------------------------------
    def _argv(self, clean) -> List[str]:
        argv = self.tool.build_argv(clean)
        argv[0] = shutil.which(argv[0]) or argv[0]
        if self.tool.requires_root(clean, self.as_root.isChecked()):
            argv = ["pkexec"] + argv
        return argv

    def run(self) -> None:
        if self.tool.kind == "launcher":
            ok = QProcess.startDetached(self.tool.exec_cmd[0], self.tool.exec_cmd[1:])
            self.output.appendPlainText(
                f"> launched {self.tool.name}" if ok[0] else f"! could not start {self.tool.exec_cmd[0]}")
            return
        try:
            clean = self._validated()
        except ValidationError as exc:
            self.error.setText(str(exc))
            return
        self._start(self._argv(clean), self.tool.id)

    def install(self) -> None:
        if not self.tool or not self.tool.package:
            return
        pkgs = self.tool.package.split()
        if QMessageBox.question(self, "Install", f"Install {' '.join(pkgs)} with apt?") \
                != QMessageBox.StandardButton.Yes:
            return
        self._start(["pkexec", "apt-get", "install", "-y"] + pkgs, f"install-{self.tool.id}",
                    on_done=lambda: self.set_tool(self.tool))

    def _start(self, argv: List[str], label: str, on_done=None) -> None:
        proj = self.win.project
        log_path = proj.new_log_path(label) if proj else None
        cmdline = shlex.join(argv)
        self.output.clear()
        self.output.appendPlainText(f"$ {cmdline}\n")
        if log_path:
            self.log_fh = open(log_path, "w", encoding="utf-8")
            self.log_fh.write(f"# {_dt.datetime.now().isoformat(timespec='seconds')}\n$ {cmdline}\n\n")
        self.run_meta = {"tool": label, "command": cmdline, "log": log_path,
                         "started": _dt.datetime.now().isoformat(timespec="seconds")}
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self._read)
        self.proc.finished.connect(lambda code, _status: self._finished(code, on_done))
        self.proc.errorOccurred.connect(self._error)
        self.run_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.proc.start(argv[0], argv[1:])

    def _read(self) -> None:
        data = bytes(self.proc.readAllStandardOutput()).decode("utf-8", errors="replace")
        data = ANSI.sub("", data).replace("\r\n", "\n")
        if self.log_fh:
            self.log_fh.write(data)
        self.output.moveCursor(QTextCursor.MoveOperation.End)
        self.output.insertPlainText(data)
        self.output.moveCursor(QTextCursor.MoveOperation.End)

    def _error(self, err) -> None:
        if err == QProcess.ProcessError.FailedToStart:
            self.output.appendPlainText("! the program could not be started (is it installed?)")
            self._finished(-1, None)

    def _finished(self, code: int, on_done) -> None:
        if self.proc is None:
            return
        self.output.appendPlainText(f"\n[process finished, exit code {code}]")
        if self.log_fh:
            self.log_fh.write(f"\n[exit code {code}]\n")
            self.log_fh.close()
            self.log_fh = None
        if self.win.project and self.run_meta.get("log"):
            self.win.project.record_run({**self.run_meta, "exit_code": code})
        self.proc.deleteLater()
        self.proc = None
        self.stop_btn.setEnabled(False)
        if on_done:
            on_done()
        self.update_preview()

    def stop(self) -> None:
        if self.proc:
            self.proc.terminate()
            if not self.proc.waitForFinished(3000):
                self.proc.kill()

    def open_in_terminal(self) -> None:
        try:
            clean = self._validated()
        except ValidationError as exc:
            self.error.setText(str(exc))
            return
        term = shutil.which("konsole")
        if not term:
            self.error.setText("Konsole is not installed.")
            return
        QProcess.startDetached(term, ["--noclose", "-e"] + self._argv(clean))


# =============================================================================
# Main window
# =============================================================================
class MainWindow(QMainWindow):
    def __init__(self, tools: List[Tool]):
        super().__init__()
        self.tools = tools
        self.project: Optional[projects.Project] = None
        self.setWindowTitle("PixelParrot Toolbox")
        self.setWindowIcon(QIcon.fromTheme("pixelparrot-toolbox"))
        self.resize(1200, 760)

        tb = QToolBar("Project")
        tb.setMovable(False)
        self.addToolBar(tb)
        tb.addWidget(QLabel(" PROJECT "))
        self.project_box = QComboBox()
        self.project_box.setMinimumWidth(220)
        self.project_box.currentIndexChanged.connect(self._project_changed)
        tb.addWidget(self.project_box)
        for text, slot in (("New", self.new_project), ("Edit scope", self.edit_scope),
                           ("Export report", self.export_report), ("Open folder", self.open_folder)):
            act = QAction(text, self)
            act.triggered.connect(slot)
            tb.addAction(act)
        self.scope_label = QLabel(objectName="Subtle")
        tb.addWidget(self.scope_label)

        menu = self.menuBar().addMenu("&Help")
        act = QAction("Authorised use", self)
        act.triggered.connect(lambda: QMessageBox.information(self, "Authorised use", AUTHORIZED_USE))
        menu.addAction(act)
        act = QAction("Adding your own tools", self)
        act.triggered.connect(lambda: QMessageBox.information(
            self, "Adding tools",
            "Drop a YAML file describing the tool into\n"
            "~/.local/share/pixelparrot/toolbox/tools/ and restart the Toolbox.\n"
            "See /usr/share/doc/pixelparrot-toolbox/ADDING-A-TOOL.md"))
        menu.addAction(act)

        # left: search + categories + tools
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(8, 8, 8, 8)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search tools...")
        self.search.textChanged.connect(self._fill_tools)
        ll.addWidget(self.search)
        self.categories = QListWidget()
        for cid, cname in CATEGORIES:
            count = sum(1 for t in tools if t.category == cid)
            if count == 0:
                continue  # e.g. Reporting lives in the toolbar (Export report)
            item = QListWidgetItem(QIcon.fromTheme(f"pixelparrot-cat-{cid}"), f"{cname} ({count})")
            item.setData(Qt.ItemDataRole.UserRole, cid)
            self.categories.addItem(item)
        self.categories.currentRowChanged.connect(self._fill_tools)
        ll.addWidget(self.categories, 1)
        self.tool_list = QListWidget()
        self.tool_list.currentItemChanged.connect(self._tool_selected)
        ll.addWidget(self.tool_list, 2)

        self.page = ToolPage(self)
        split = QSplitter()
        split.addWidget(left)
        split.addWidget(self.page)
        split.setStretchFactor(1, 1)
        split.setSizes([300, 900])
        self.setCentralWidget(split)

        self._reload_projects()
        self.categories.setCurrentRow(0)

    # ---- projects ---------------------------------------------------------------
    def _reload_projects(self, select: Optional[str] = None) -> None:
        projs = projects.list_projects()
        if not projs:
            projs = [projects.create_project("my-lab")]
        self.project_box.blockSignals(True)
        self.project_box.clear()
        for p in projs:
            self.project_box.addItem(p.name, p.path)
        idx = self.project_box.findText(select) if select else 0
        self.project_box.setCurrentIndex(max(idx, 0))
        self.project_box.blockSignals(False)
        self._project_changed()

    def _project_changed(self, *_):
        path = self.project_box.currentData()
        self.project = projects.Project(path) if path else None
        self._update_scope_label()
        self.page.update_preview()

    def _update_scope_label(self):
        if not self.project:
            return
        try:
            scope = self.project.scope()
            n = len(scope.networks) + len(scope.domains)
            self.scope_label.setText(f"  scope: {n} entr{'y' if n == 1 else 'ies'}"
                                     + ("  (empty: add your lab!)" if n == 0 else ""))
        except ValueError as exc:
            self.scope_label.setText(f"  scope error: {exc}")

    def new_project(self):
        name, ok = QInputDialog.getText(self, "New project", "Project name:")
        if ok and name.strip():
            proj = projects.create_project(name)
            self._reload_projects(proj.name)
            self.edit_scope()

    def edit_scope(self):
        if self.project and ScopeDialog(self.project, self).exec():
            self._update_scope_label()
            self.page.update_preview()

    def export_report(self):
        if self.project:
            path = self.project.export_report()
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def open_folder(self):
        if self.project:
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.project.path))

    # ---- tool lists -----------------------------------------------------------------
    def _fill_tools(self, *_):
        query = self.search.text().strip().lower()
        item = self.categories.currentItem()
        cid = item.data(Qt.ItemDataRole.UserRole) if item else None
        self.tool_list.clear()
        for t in self.tools:
            if query:
                if query not in (t.name + " " + t.description + " " + t.id).lower():
                    continue
            elif t.category != cid:
                continue
            label = t.name + ("" if t.installed() else "  (not installed)")
            it = QListWidgetItem(QIcon.fromTheme(t.icon_name), label)
            it.setData(Qt.ItemDataRole.UserRole, t.id)
            self.tool_list.addItem(it)
        if self.tool_list.count():
            self.tool_list.setCurrentRow(0)

    def _tool_selected(self, item, _prev=None):
        if item is None:
            return
        tid = item.data(Qt.ItemDataRole.UserRole)
        tool = next(t for t in self.tools if t.id == tid)
        self.page.set_tool(tool)

    def select_tool(self, tid: str) -> bool:
        tool = next((t for t in self.tools if t.id == tid), None)
        if not tool:
            return False
        for row in range(self.categories.count()):
            if self.categories.item(row).data(Qt.ItemDataRole.UserRole) == tool.category:
                self.categories.setCurrentRow(row)
        for row in range(self.tool_list.count()):
            if self.tool_list.item(row).data(Qt.ItemDataRole.UserRole) == tid:
                self.tool_list.setCurrentRow(row)
        return True

    def closeEvent(self, event):
        if self.page.proc is not None:
            if QMessageBox.question(self, "Quit", "A tool is still running. Stop it and quit?") \
                    != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
            self.page.stop()
        event.accept()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pixelparrot-toolbox")
    ap.add_argument("--tool", help="open this tool id on start")
    ap.add_argument("--run", action="store_true", help="run the selected tool immediately")
    ap.add_argument("--tools-dir", action="append", default=[], help="extra tool spec directory")
    args, qt_args = ap.parse_known_args(argv)

    app = QApplication([sys.argv[0]] + qt_args)
    app.setApplicationName("pixelparrot-toolbox")
    app.setDesktopFileName("pixelparrot-toolbox")
    style.apply(app)
    if not ensure_authorized_use():
        return 0
    tools = load_tools(default_tool_dirs() + args.tools_dir)
    win = MainWindow(tools)
    win.show()
    if args.tool and win.select_tool(args.tool) and args.run:
        win.page.run()
    return app.exec()
