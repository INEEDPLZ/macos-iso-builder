import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pixeltoolbox import projects  # noqa: E402
from pixeltoolbox.schema import CATEGORY_IDS, SpecError, load_tools, parse_tool  # noqa: E402
from pixeltoolbox.scope import Scope  # noqa: E402
from pixeltoolbox.validators import ValidationError  # noqa: E402

TOOLS_DIR = os.path.join(os.path.dirname(__file__), "..", "tools")


@pytest.fixture(scope="module")
def tools():
    return {t.id: t for t in load_tools([TOOLS_DIR])}


def test_all_specs_load(tools):
    assert len(tools) >= 15
    for t in tools.values():
        assert t.category in CATEGORY_IDS
        for name in t.presets:
            t.preset_values(name)  # unknown keys would have raised


def test_every_cli_tool_builds_with_defaults(tools, tmp_path):
    sample = tmp_path / "sample.bin"
    sample.write_bytes(b"hello")
    fill = {"target": "10.0.0.5", "url": "http://10.0.0.5/", "ports": "80",
            "file": str(sample), "savefile": str(tmp_path / "out"), "dir": str(tmp_path),
            "iface": "wlan0", "string": "abc", "int": "5"}
    for t in tools.values():
        if t.kind != "cli":
            continue
        vals = t.defaults()
        for o in t.options:
            if o.type == "file" and vals.get(o.id) and not os.path.exists(vals[o.id]):
                vals[o.id] = str(sample)   # e.g. wordlists not installed on the test host
            if o.required and not vals.get(o.id):
                vals[o.id] = {"hashid": "5f4dcc3b5aa765d61d8327deb882cf99",
                              "sslscan": "10.0.0.5:443"}.get(t.id, fill[o.type])
        clean = t.validate(vals)
        argv = t.build_argv(clean)
        assert argv[0] == t.binary
        assert all(isinstance(a, str) and a for a in argv)


def test_nmap_full_preset_needs_root(tools):
    t = tools["nmap"]
    clean = t.validate({**t.preset_values("full"), "target": "192.168.56.10"})
    assert t.requires_root(clean)
    assert t.command_preview(clean).startswith("pkexec nmap ")
    quick = t.validate({**t.preset_values("quick"), "target": "192.168.56.10"})
    assert not t.requires_root(quick)
    assert t.build_argv(quick) == ["nmap", "-sT", "-F", "-T4", "192.168.56.10"]


def test_option_injection_rejected(tools):
    t = tools["nmap"]
    for bad in ("-iL /etc/shadow", "--script=x", "10.0.0.1\n-oN x", "a;b", "$(id)"):
        with pytest.raises(ValidationError):
            t.validate({"target": bad, "scan_type": "-sT", "timing": "-T3"})


def test_ports_validation(tools):
    t = tools["nmap"]
    t.validate({"target": "h.lab", "ports": "22,80,1000-2000"})
    for bad in ("0", "70000", "80-20", "80,,90", "abc"):
        with pytest.raises(ValidationError):
            t.validate({"target": "h.lab", "ports": bad})


def test_scope():
    s = Scope.parse("# lab\n192.168.56.0/24\nlab.example\n")
    assert s.contains("192.168.56.10")
    assert s.contains("192.168.56.0/25")
    assert not s.contains("192.168.0.0/16")
    assert s.contains("http://www.lab.example:8080/x")
    assert not s.contains("example.com")
    assert not s.contains("notlab.example")
    assert not s.contains("10.0.0.1")
    assert Scope.parse("").explain("1.2.3.4")
    with pytest.raises(ValueError):
        Scope.parse("not a valid entry!")


def test_scope_targets(tools):
    t = tools["sslscan"]
    clean = t.validate({"host": "lab.example:443"})
    assert t.scope_targets(clean) == ["lab.example"]
    assert tools["whois"].scope_targets(tools["whois"].validate({"query": "example.com"})) == []


def test_bad_spec_rejected():
    with pytest.raises(SpecError):
        parse_tool({"id": "x", "name": "x", "category": "nope", "description": "d", "binary": "x"})
    with pytest.raises(SpecError):
        parse_tool({"id": "x", "name": "x", "category": "info", "description": "d", "binary": "x",
                    "options": [{"id": "a", "label": "A", "type": "bool"}]})
    with pytest.raises(SpecError):
        parse_tool({"id": "x", "name": "x", "category": "info", "description": "d", "binary": "x",
                    "surprise": 1})


def test_project_roundtrip(tmp_path):
    p = projects.create_project("My Lab!", root=str(tmp_path))
    assert p.name == "My-Lab"
    p.save_scope("10.0.0.0/24")
    log = p.new_log_path("nmap")
    with open(log, "w") as fh:
        fh.write("<script>alert(1)</script>")
    p.record_run({"tool": "nmap", "command": "nmap 10.0.0.1", "log": log, "exit_code": 0,
                  "started": "now"})
    report = open(p.export_report()).read()
    assert "&lt;script&gt;" in report and "<script>alert" not in report
