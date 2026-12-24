# AGENTS.md

`ovos-pyhtmx-gui-client` is a web client of the OVOS GUI websocket. It shows the screen of an OpenVoiceOS device in a browser with HTMX.

## Map

| Path | Content |
|---|---|
| `src/pyhtmx_gui/bin/gui_cli.py` | The `pyhtmx-gui` command |
| `src/pyhtmx_gui/app.py` | FastAPI application, routes and static directories |
| `src/pyhtmx_gui/gui_client.py` | Websocket client of `ovos-gui` and the message handlers |
| `src/pyhtmx_gui/gui_manager.py` | Screen list and pages of each skill |
| `src/pyhtmx_gui/page_group.py`, `page_manager.py` | Pages of one skill, and registration of their interactions |
| `src/pyhtmx_gui/renderer.py` | HTML updates to the browsers |
| `src/pyhtmx_gui/kit.py` | `Page`, `Widget`, `SessionItem`, `Trigger`, `Control` |
| `src/pyhtmx_gui/status_bar.py`, `status_handler.py` | Status bar |
| `src/pyhtmx_gui/config/config.toml` | All settings |
| `skill-pyhtmx-hello-world/` | Example skill with `py-htmx` pages |
| `docs/` | User and page author documentation |

The package has no `__init__.py` at `src/pyhtmx_gui/`. The module `config.py` and the directory `config/` have the same name, and Python imports the module.

## Setup

```bash
uv venv
uv pip install --python .venv/bin/python -e .
```

## Test and lint

The repository has no workflow file and no test. Check the documentation against the source with this command:

```bash
python3 docs/check_examples.py
```

It needs Python 3.11 or later, because it uses `tomllib`.

## Rules

- When you change a config key, a route, a command option, a message type or a status event, update the table in `docs/`. The check script compares these tables with the source.
- `docs/pages.md` holds code copies of the example skill. The check script compares them with the files.
- Importing `pyhtmx_gui.app` or `pyhtmx_gui.gui_client` opens the websocket connection and starts threads.
