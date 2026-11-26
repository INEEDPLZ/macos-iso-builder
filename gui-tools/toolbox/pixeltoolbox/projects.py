"""Projects: a folder per engagement holding scope, run logs and a report."""
from __future__ import annotations

import datetime as _dt
import html
import json
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Optional

from .scope import Scope

ROOT = os.path.expanduser(os.environ.get("PIXELPARROT_PROJECTS", "~/PixelParrot/Projects"))
_SAFE = re.compile(r"[^A-Za-z0-9_.-]+")


def slug(name: str) -> str:
    s = _SAFE.sub("-", name.strip()).strip("-.")
    return s[:60] or "project"


@dataclass
class Project:
    path: str

    @property
    def name(self) -> str:
        return os.path.basename(self.path)

    @property
    def scope_file(self) -> str:
        return os.path.join(self.path, "scope.txt")

    @property
    def logs_dir(self) -> str:
        return os.path.join(self.path, "logs")

    @property
    def history_file(self) -> str:
        return os.path.join(self.path, "history.jsonl")

    # ---- scope -------------------------------------------------------------
    def scope_text(self) -> str:
        try:
            with open(self.scope_file, encoding="utf-8") as fh:
                return fh.read()
        except FileNotFoundError:
            return ""

    def save_scope(self, text: str) -> Scope:
        scope = Scope.parse(text)  # raises ValueError on bad lines
        with open(self.scope_file, "w", encoding="utf-8") as fh:
            fh.write(text.rstrip() + "\n")
        return scope

    def scope(self) -> Scope:
        return Scope.parse(self.scope_text())

    # ---- runs -------------------------------------------------------------------
    def new_log_path(self, tool_id: str) -> str:
        os.makedirs(self.logs_dir, exist_ok=True)
        ts = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        return os.path.join(self.logs_dir, f"{ts}-{slug(tool_id)}.log")

    def record_run(self, entry: Dict) -> None:
        with open(self.history_file, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    def history(self) -> List[Dict]:
        try:
            with open(self.history_file, encoding="utf-8") as fh:
                return [json.loads(line) for line in fh if line.strip()]
        except FileNotFoundError:
            return []

    def export_report(self) -> str:
        """Write report.html (all runs, commands and output) and return its path."""
        rows = []
        for run in self.history():
            output = ""
            try:
                with open(run.get("log", ""), encoding="utf-8", errors="replace") as fh:
                    output = fh.read()
            except OSError:
                output = "(log file missing)"
            rows.append(
                f"<section><h2>{html.escape(run.get('tool', '?'))}</h2>"
                f"<p class=meta>{html.escape(run.get('started', ''))} &middot; exit "
                f"{html.escape(str(run.get('exit_code', '?')))}</p>"
                f"<pre class=cmd>$ {html.escape(run.get('command', ''))}</pre>"
                f"<pre>{html.escape(output)}</pre></section>"
            )
        body = "\n".join(rows) or "<p>No runs yet.</p>"
        doc = f"""<!doctype html><html><head><meta charset="utf-8">
<title>{html.escape(self.name)} report</title>
<style>
body{{background:#0B0B0B;color:#F4EBDD;font-family:"Departure Mono",monospace;margin:2rem;}}
h1,h2{{color:#FF8200}} .meta{{color:#8C847C}}
pre{{background:#151311;border:2px solid #4A4540;padding:1rem;overflow:auto;white-space:pre-wrap}}
pre.cmd{{border-color:#FF8200}}
</style></head><body>
<h1>{html.escape(self.name)}</h1>
<p class=meta>Generated {_dt.datetime.now():%Y-%m-%d %H:%M}</p>
<h2>Scope</h2><pre>{html.escape(self.scope_text() or '(none)')}</pre>
{body}
</body></html>"""
        out = os.path.join(self.path, "report.html")
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(doc)
        return out


def list_projects(root: Optional[str] = None) -> List[Project]:
    root = root or ROOT
    if not os.path.isdir(root):
        return []
    return [Project(os.path.join(root, d)) for d in sorted(os.listdir(root))
            if os.path.isdir(os.path.join(root, d))]


def create_project(name: str, root: Optional[str] = None) -> Project:
    root = root or ROOT
    path = os.path.join(root, slug(name))
    os.makedirs(os.path.join(path, "logs"), exist_ok=True)
    proj = Project(path)
    if not os.path.exists(proj.scope_file):
        with open(proj.scope_file, "w", encoding="utf-8") as fh:
            fh.write("# One entry per line: IP, CIDR range or domain you are allowed to test.\n"
                     "# Example (your own lab):\n# 192.168.56.0/24\n# lab.example\n")
    return proj
