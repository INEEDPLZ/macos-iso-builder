"""Tool definitions: load YAML specs and turn form values into argv lists.

A tool spec (see docs/ADDING-A-TOOL.md) describes a command-line program's
options so the Toolbox can draw a form for it, validate input, show the exact
command it will run (teaching mode) and run it without a shell.
"""
from __future__ import annotations

import glob
import os
import shlex
import shutil
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import yaml

from . import validators as v

CATEGORIES = [
    ("info", "Info Gathering"),
    ("vuln", "Vulnerability Analysis"),
    ("web", "Web"),
    ("wireless", "Wireless"),
    ("passwords", "Passwords"),
    ("forensics", "Forensics"),
    ("reversing", "Reverse Engineering"),
    ("reporting", "Reporting"),
    ("gui", "GUI Apps"),
]
CATEGORY_IDS = {c for c, _ in CATEGORIES}

OPTION_TYPES = {"bool", "string", "int", "choice", "target", "url", "ports",
                "file", "savefile", "dir", "iface"}


class SpecError(ValueError):
    pass


@dataclass
class Option:
    id: str
    label: str
    type: str
    flag: Optional[str] = None          # e.g. "-p"; None = positional
    style: str = "separate"             # separate: ["-p", "80"]; equals: ["--x=80"]; joined: ["-p80"]
    help: str = ""
    default: Any = None
    required: bool = False
    advanced: bool = False
    needs_root: bool = False            # enabling/setting this option needs root
    choices: List[Dict[str, str]] = field(default_factory=list)   # [{value,label}]
    pattern: Optional[str] = None
    allow_dash: bool = False
    min: Optional[int] = None
    max: Optional[int] = None
    placeholder: str = ""
    scoped: bool = False                # string value whose host part must be in scope

    def validate(self, raw: Any) -> Any:
        """Return the cleaned value (None/False when unset) or raise ValidationError."""
        if self.type == "bool":
            return bool(raw)
        value = "" if raw is None else str(raw)
        if not value.strip():
            if self.required:
                raise v.ValidationError("required")
            return None
        if self.type == "choice":
            allowed = [c["value"] for c in self.choices]
            if value not in allowed:
                raise v.ValidationError("pick one of the listed options")
            return value
        checker = {
            "string": lambda x: v.validate_string(x, self.pattern, self.allow_dash),
            "int": lambda x: v.validate_int(x, self.min, self.max),
            "target": v.validate_target,
            "url": v.validate_url,
            "ports": v.validate_ports,
            "file": lambda x: v.validate_file(x, must_exist=True),
            "savefile": lambda x: v.validate_file(x, must_exist=False),
            "dir": lambda x: v.validate_dir(x, must_exist=True),
            "iface": v.validate_iface,
        }[self.type]
        return checker(value)

    def to_args(self, value: Any) -> List[str]:
        if self.type == "bool":
            return [self.flag] if value and self.flag else []
        if value in (None, ""):
            return []
        if self.type == "choice" and self.flag is None:
            # choice values may carry their own flag(s), e.g. "-T4" or "-sS"
            return shlex.split(value) if value else []
        if self.flag is None:
            return [str(value)]
        if self.style == "equals":
            return [f"{self.flag}={value}"]
        if self.style == "joined":
            return [f"{self.flag}{value}"]
        return [self.flag, str(value)]


@dataclass
class Tool:
    id: str
    name: str
    category: str
    description: str
    kind: str = "cli"                   # cli | launcher
    binary: Optional[str] = None
    package: Optional[str] = None
    base_args: List[str] = field(default_factory=list)
    trailing_args: List[str] = field(default_factory=list)
    options: List[Option] = field(default_factory=list)
    presets: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    needs_root: bool = False
    allow_root: bool = False            # offer a "run as administrator" switch
    passive: bool = False               # only queries public info: no scope check
    exec_cmd: List[str] = field(default_factory=list)   # launcher command
    docs: str = ""
    icon_label: str = ""
    path: str = ""

    # ---- helpers --------------------------------------------------------------
    @property
    def icon_name(self) -> str:
        return f"pixelparrot-tool-{self.id}"

    def installed(self) -> bool:
        if self.kind == "launcher":
            return bool(self.exec_cmd) and shutil.which(self.exec_cmd[0]) is not None
        return self.binary is not None and shutil.which(self.binary) is not None

    def defaults(self) -> Dict[str, Any]:
        return {o.id: o.default for o in self.options}

    def preset_values(self, name: str) -> Dict[str, Any]:
        values = self.defaults()
        values.update(self.presets.get(name, {}))
        return values

    def target_options(self) -> List[Option]:
        """Options whose value names a system the tool will talk to."""
        if self.passive:
            return []
        return [o for o in self.options if o.type in ("target", "url") or o.scoped]

    def scope_targets(self, clean: Dict[str, Any]) -> List[str]:
        out = []
        for opt in self.target_options():
            val = clean.get(opt.id)
            if not val:
                continue
            if opt.scoped and opt.type == "string" and val.count(":") == 1:
                val = val.split(":", 1)[0]          # host:port -> host
            out.append(str(val))
        return out

    def validate(self, values: Dict[str, Any]) -> Dict[str, Any]:
        """Validate all values; raise ValidationError naming the field."""
        clean = {}
        for opt in self.options:
            try:
                clean[opt.id] = opt.validate(values.get(opt.id))
            except v.ValidationError as exc:
                raise v.ValidationError(f"{opt.label}: {exc}") from None
        return clean

    def requires_root(self, clean: Dict[str, Any], as_root: bool = False) -> bool:
        if self.needs_root or (as_root and self.allow_root):
            return True
        for opt in self.options:
            val = clean.get(opt.id)
            if val in (None, False, ""):
                continue
            if opt.type == "choice":
                # per-choice flag, e.g. nmap's SYN scan needs root, connect scan doesn't
                if any(c.get("value") == val and c.get("root") for c in opt.choices):
                    return True
            elif opt.needs_root:
                return True
        return False

    def build_argv(self, clean: Dict[str, Any]) -> List[str]:
        """argv for an already-validated value dict (flags first, positionals last)."""
        flags, positional = [], []
        for opt in self.options:
            args = opt.to_args(clean.get(opt.id))
            (positional if (opt.flag is None and opt.type != "choice") else flags).extend(args)
        return [self.binary] + list(self.base_args) + flags + positional + list(self.trailing_args)

    def command_preview(self, clean: Dict[str, Any], as_root: bool = False) -> str:
        argv = self.build_argv(clean)
        prefix = ["pkexec"] if self.requires_root(clean, as_root) else []
        return shlex.join(prefix + argv)


def _parse_option(raw: Dict[str, Any], tool_id: str) -> Option:
    known = set(Option.__dataclass_fields__)
    unknown = set(raw) - known
    if unknown:
        raise SpecError(f"{tool_id}: unknown option keys {sorted(unknown)}")
    opt = Option(**raw)
    if opt.type not in OPTION_TYPES:
        raise SpecError(f"{tool_id}.{opt.id}: unknown type {opt.type!r}")
    if opt.type == "choice" and not opt.choices:
        raise SpecError(f"{tool_id}.{opt.id}: choice option needs 'choices'")
    if opt.type == "bool" and not opt.flag:
        raise SpecError(f"{tool_id}.{opt.id}: bool option needs a 'flag'")
    if opt.style not in ("separate", "equals", "joined"):
        raise SpecError(f"{tool_id}.{opt.id}: bad style {opt.style!r}")
    return opt


def parse_tool(data: Dict[str, Any], path: str = "") -> Tool:
    for key in ("id", "name", "category", "description"):
        if key not in data:
            raise SpecError(f"{path}: missing '{key}'")
    allowed = {"id", "name", "category", "description", "kind", "binary", "package",
               "base_args", "trailing_args", "options", "presets", "needs_root",
               "allow_root", "passive", "exec", "docs", "icon_label"}
    unknown = set(data) - allowed
    if unknown:
        raise SpecError(f"{data['id']}: unknown keys {sorted(unknown)}")
    tid = data["id"]
    if data["category"] not in CATEGORY_IDS:
        raise SpecError(f"{tid}: unknown category {data['category']!r}")
    kind = data.get("kind", "cli")
    opts = [_parse_option(o, tid) for o in data.get("options", [])]
    ids = [o.id for o in opts]
    if len(ids) != len(set(ids)):
        raise SpecError(f"{tid}: duplicate option ids")
    tool = Tool(
        id=tid, name=data["name"], category=data["category"],
        description=data["description"].strip(), kind=kind,
        binary=data.get("binary"), package=data.get("package"),
        base_args=[str(a) for a in data.get("base_args", [])],
        trailing_args=[str(a) for a in data.get("trailing_args", [])],
        options=opts, presets=data.get("presets", {}) or {},
        needs_root=bool(data.get("needs_root", False)),
        allow_root=bool(data.get("allow_root", False)),
        passive=bool(data.get("passive", False)),
        exec_cmd=[str(a) for a in data.get("exec", [])],
        docs=data.get("docs", ""), icon_label=data.get("icon_label", ""), path=path,
    )
    if kind == "cli" and not tool.binary:
        raise SpecError(f"{tid}: cli tools need 'binary'")
    if kind == "launcher" and not tool.exec_cmd:
        raise SpecError(f"{tid}: launcher tools need 'exec'")
    for pname, pvals in tool.presets.items():
        bad = set(pvals) - set(ids)
        if bad:
            raise SpecError(f"{tid}: preset {pname!r} sets unknown options {sorted(bad)}")
    return tool


def load_tools(dirs: List[str]) -> List[Tool]:
    """Load *.yaml from each dir; later dirs override earlier ones by id."""
    tools: Dict[str, Tool] = {}
    for d in dirs:
        for path in sorted(glob.glob(os.path.join(os.path.expanduser(d), "*.yaml"))):
            with open(path, encoding="utf-8") as fh:
                data = yaml.safe_load(fh)
            tool = parse_tool(data, path)
            tools[tool.id] = tool
    return sorted(tools.values(), key=lambda t: (t.category, t.name.lower()))


def default_tool_dirs() -> List[str]:
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        os.path.join(os.path.dirname(here), "tools"),      # source checkout
        "/usr/share/pixelparrot/toolbox/tools",            # installed package
        "~/.local/share/pixelparrot/toolbox/tools",        # user additions
    ]
