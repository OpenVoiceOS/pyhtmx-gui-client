"""Compare the tables and code copies of the documentation with the source.

Reads the source files as text or as a syntax tree. Imports no package code.
Exits 1 when a page differs from the source.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "pyhtmx_gui"
failures = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def tree(name):
    return ast.parse((SRC / name).read_text(encoding="utf-8"))


def node(module, kind, name):
    return next(n for n in ast.walk(module) if isinstance(n, kind) and n.name == name)


def rows(page, *header):
    """Return the body rows of the table that starts with the given header cells."""
    lines = read(page).splitlines()
    for i, line in enumerate(lines):
        if [c.strip() for c in line.strip("|").split("|")][:len(header)] == list(header):
            body = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                body.append([c.strip() for c in row.strip("|").split("|")])
            return body
    failures.append(f"{page}: no table {header}")
    return []


def bare(cell):
    return cell.strip("`")


def compare(what, documented, source):
    print(f"compared {what}: {len(source)}")
    if documented != source:
        failures.append(f"{what}: pages say {documented}, source says {source}")


def config_table():
    config = tomllib.loads(read("src/pyhtmx_gui/config/config.toml"))
    documented = {}
    for key, default, _ in rows("docs/configuration.md", "Key", "Default", "Effect"):
        documented[bare(key)] = tomllib.loads(f"v = {bare(default)}")["v"]
    compare("config keys and defaults", documented, config)
    drop = config["ping-period"] + 3 * config["connection-check-wait"]
    if f"this is {drop} seconds" not in read("docs/configuration.md"):
        failures.append(f"configuration.md: browser drop time is not {drop} seconds")


def command_table():
    run_app = node(tree("bin/gui_cli.py"), ast.FunctionDef, "run_app")
    compare(
        "command options",
        [bare(r[0]) for r in rows("docs/http.md", "Option", "Value", "Default")],
        [f"--{a.arg}" for a in run_app.args.args],
    )
    scripts = tomllib.loads(read("pyproject.toml"))["project"]["scripts"]
    compare("console script", ["pyhtmx-gui"], list(scripts))


def route_table():
    routes = set()
    for n in ast.walk(tree("app.py")):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)):
            continue
        if ast.unparse(n.func.value) != "app":
            continue
        if n.func.attr in ("get", "post"):
            routes.add((n.func.attr.upper(), n.args[0].value))
        elif n.func.attr == "mount":
            routes.add(("static", n.args[0].value))
    documented = {(bare(r[0]), bare(r[1])) for r in rows("docs/http.md", "Method", "Path", "Purpose")}
    compare("routes", sorted(documented), sorted(routes))


def enum_values(name):
    cls = node(tree("types.py"), ast.ClassDef, name)
    return {
        s.targets[0].id: s.value.value
        for s in cls.body if isinstance(s, ast.Assign)
    }


def event_names(expr, events):
    return [
        events[n.attr] for n in ast.walk(expr)
        if isinstance(n, ast.Attribute) and ast.unparse(n.value) == "EventType"
    ]


def message_table():
    documented = [bare(r[0]) for r in rows("docs/screen.md", "Message type", "What the client does")]
    compare("message types", sorted(documented), sorted(enum_values("MessageType").values()))


def status_tables():
    events = enum_values("EventType")
    spinner = {}
    fn = node(tree("status_bar.py"), ast.FunctionDef, "get_spinner_class")
    for n in ast.walk(fn):
        if isinstance(n, ast.If):
            for event in event_names(n.test, events):
                spinner[event] = n.body[0].value.value
    # internal events of the client, not sent by ovos-gui
    for internal in ("UTTERANCE_UNDETECTED", "UTTERANCE_END"):
        spinner.pop(events[internal], None)
    documented = {
        bare(r[0]): bare(r[1])
        for r in rows("docs/screen.md", "Event", "Spinner state", "Effect") if r[1] != "-"
    }
    compare("spinner states", documented, spinner)

    process = node(tree("status_handler.py"), ast.FunctionDef, "process_event")
    # the events whose "utterance" field process_event reads
    with_text = next(
        n for n in ast.walk(process)
        if isinstance(n, ast.Compare) and isinstance(n.ops[0], ast.NotIn)
    )
    compare(
        "text events",
        [bare(r[0]) for r in rows("docs/screen.md", "Event", "Spinner state", "Effect") if r[1] == "-"],
        [e for e in event_names(with_text, events) if e not in spinner],
    )

    timeouts = {}
    for n in ast.walk(process):
        if isinstance(n, ast.If) and isinstance(n.body[0], ast.Assign) \
                and ast.unparse(n.body[0].targets[0]) == "timeout":
            for event in event_names(n.test, events):
                timeouts[event] = int(n.body[0].value.value)
    documented = {
        bare(r[0]): int(r[1])
        for r in rows("docs/screen.md", "Event", "Seconds until the spinner hides")
    }
    compare("spinner timeouts", documented, timeouts)

    handler = node(tree("status_handler.py"), ast.ClassDef, "StatusHandler")
    text_timeouts = set()
    for n in ast.walk(handler):
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "StatusEventHandler" \
                and ast.unparse(n.args[0]) != "StatusEvent.SPINNER":
            text_timeouts.update(int(k.value.value) for k in n.keywords if k.arg == "timeout")
    split = node(tree("utils.py"), ast.FunctionDef, "generate_split_utterance")
    length = split.args.defaults[0].value
    page = read("docs/screen.md")
    if f"parts of {length} characters" not in page:
        failures.append(f"screen.md: text part length is not {length}")
    if len(text_timeouts) != 1 or f"text {min(text_timeouts)} seconds after" not in page:
        failures.append(f"screen.md: text timeout is not {text_timeouts}")


def interaction_table():
    kit = tree("kit.py")
    source = {}
    for name in ("SessionItem", "Trigger", "Control"):
        source[name] = [
            s.target.id + (f"={ast.unparse(s.value)}".replace("'", '"') if s.value else "")
            for s in node(kit, ast.ClassDef, name).body if isinstance(s, ast.AnnAssign)
        ]
    documented = {
        bare(r[0]): re.findall(r"`([^`]+)`", r[2])
        for r in rows("docs/pages.md", "Class", "Key", "Fields")
    }
    compare("interaction fields", documented, source)


def signature(function):
    """Return the arguments of a method as the pages write them, without self."""
    args = function.args.args[1:]
    defaults = [None] * (len(args) - len(function.args.defaults)) + function.args.defaults
    return [a.arg if d is None else f"{a.arg}={ast.unparse(d)}" for a, d in zip(args, defaults)]


def method_table():
    renderer = node(tree("renderer.py"), ast.ClassDef, "Renderer")
    methods = {f.name: signature(f) for f in renderer.body if isinstance(f, ast.FunctionDef)}
    documented = {}
    for row in rows("docs/pages.md", "Method", "Effect"):
        name, args = bare(row[0]).rstrip(")").split("(")
        documented[name] = [a.strip() for a in args.split(",") if a.strip()]
    compare("callback methods", documented, {n: methods.get(n) for n in documented})


def example_skill():
    base = "skill-pyhtmx-hello-world"
    package = f"{base}/src/skill_pyhtmx_hello_world"
    sources = [read(f"{package}/__init__.py"), read(f"{package}/gui/py-htmx/hello_world_page1.py")]
    blocks = re.findall(r"^```python\n(.*?)^```", read("docs/pages.md"), re.S | re.M)
    for block in blocks:
        if not any(block in s for s in sources):
            failures.append(f"pages.md: code block is not in the example skill: {block.splitlines()[0].strip()}")
    print(f"compared code copies: {len(blocks)}")
    page = read("docs/pages.md")
    entry = tomllib.loads(read(f"{base}/pyproject.toml"))["project"]["entry-points"]["ovos.plugin.skill"]
    intent = read(f"{package}/locale/en-us/intent/pyhtmx.intent").split("\n")
    names = list(entry) + [line for line in intent if line]
    for name in names:
        if f"`{name}`" not in page:
            failures.append(f"pages.md: {name} is missing")
    print(f"compared entry point and intent sentences: {len(names)}")


for check in (config_table, command_table, route_table, message_table, status_tables,
              interaction_table, method_table, example_skill):
    check()
for failure in failures:
    print("FAIL", failure)
print(f"differences: {len(failures)}")
sys.exit(1 if failures else 0)
