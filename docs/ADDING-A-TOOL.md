# Adding a tool to the Toolbox

Each Toolbox entry is one YAML file. No Python needed.

* System-wide: `/usr/share/pixelparrot/toolbox/tools/` (shipped by the package)
* Your own: `~/.local/share/pixelparrot/toolbox/tools/` (same `id` overrides the system one)
* In this repo: `gui-tools/toolbox/tools/` (run `make test` after editing)

Restart the Toolbox to pick up changes. A spec with a mistake is reported on
start-up with the file name and the problem.

## Minimal example

```yaml
id: traceroute
name: Trace the route to a host
category: info            # info | vuln | web | wireless | passwords | forensics | reversing | reporting | gui
icon_label: TRC           # 3 letters drawn on the generated pixel icon
binary: traceroute
package: traceroute       # offered by the "Install tool" button when missing
description: |
  Shows every router between you and the target.
options:
  - id: target
    label: Target
    type: target          # scope-checked: must be inside the project scope
    required: true
  - id: icmp
    label: Use ICMP
    type: bool
    flag: -I
    needs_root: true      # ticking it makes the Toolbox run the tool via pkexec
```

## Tool fields

| Field | Meaning |
|---|---|
| `id`, `name`, `category`, `description` | required |
| `kind` | `cli` (default) or `launcher` (just starts a GUI app via `exec`) |
| `binary` | program to run (looked up in `PATH`) |
| `exec` | launcher command as a list, e.g. `[wireshark]` |
| `base_args` / `trailing_args` | fixed arguments before the options / at the very end |
| `presets` | named value sets shown as buttons, e.g. `quick`, `full` (`quick` loads by default) |
| `needs_root` | always run with `pkexec` |
| `allow_root` | show a "Run as administrator" switch |
| `passive` | only queries public information: skip the scope check (e.g. WHOIS) |
| `docs` | URL opened by the Docs button |

## Option fields

| Field | Meaning |
|---|---|
| `id`, `label`, `type` | required. Types: `bool`, `string`, `int`, `choice`, `target`, `url`, `ports`, `file`, `savefile`, `dir`, `iface` |
| `flag` | e.g. `-p`. Omit for positional arguments (added after all flags) |
| `style` | `separate` (`-p 80`, default), `equals` (`--port=80`), `joined` (`-p80`) |
| `default`, `required`, `placeholder`, `help` | form behaviour |
| `advanced` | only shown when "Advanced options" is ticked |
| `choices` | for `choice`: list of `{value, label}`; add `root: true` to a choice that needs root. A `choice` without `flag` inserts its value as raw flags (e.g. `-sS`) |
| `pattern` | regex a `string` must fully match |
| `min`, `max` | bounds for `int` |
| `scoped` | for a `string` like `host:port`: scope-check the host part |
| `allow_dash` | allow a value starting with `-` (off by default to prevent option injection) |

## Safety rules built into the Toolbox

* Commands run as an argument list, never through a shell, so `;`, `$( )` and similar cannot inject commands.
* Values cannot start with `-` unless `allow_dash` is set, so they cannot become extra options.
* `target`, `url` and `scoped` values must be inside the current project's scope.
* Every run is logged to the project's `logs/` folder and listed in the HTML report.
