# AGENTS.md — pyhtmx-gui-client

OVOS GUI adapter plugin (`ovos-gui-plugin-pyhtmx`) that renders OVOS `SYSTEM_*` GUI
template events as HTMX pages, served by a FastAPI/uvicorn server and pushed to
connected browsers over Server-Sent Events (SSE). Styled with TailwindCSS + daisyUI.

## Setup

```bash
uv pip install -e .
```

Runtime deps: `fastapi`, `uvicorn`, `ovos-plugin-manager`, `pyhtmx-lib`, `pydantic`,
`pillow`, `colorlog`. Python >= 3.9.

The plugin is not run directly. It is loaded by `ovos-gui` via its entry point and
configured in `mycroft.conf` under `gui.ovos-gui-plugin-pyhtmx` (`host`, `port`).

## Test

```bash
pytest test
```

Tests live in `test/unittests/`. Current coverage is thin: `test_plugin.py` is a
stub (the only test body is `pass`); `test_version.py` checks the version string.

## Lint/Typecheck

No linter or type-checker configured. Source uses `from __future__ import annotations`
and inline `# type: ignore` on `pyhtmx` imports.

## Layout

- `src/pyhtmx_gui/__init__.py` — `PyHTMXGUIPlugin(AbstractGUIPlugin)`. Maps each
  `SYSTEM_*` template event to a `handle_show_*` method and dispatches via
  `_show_template` -> `TEMPLATE_PAGE_MAP`.
- `src/pyhtmx_gui/app.py` — FastAPI app. Routes: `/` (master doc), `/updates` (SSE),
  `/local-event/{id}`, `/global-event/{id}`, `/ping/{session_id}`, `/assets/*`.
- `src/pyhtmx_gui/templates/__init__.py` — `Page` subclasses for each template, plus
  `TEMPLATE_PAGE_MAP`, `ConfirmPage`, `SelectPage`.
- `src/pyhtmx_gui/gui_manager.py` — `GUIManager`: namespace/session/status state.
- `src/pyhtmx_gui/renderer.py` — `global_renderer`: per-`site_id` client tracking and
  DOM patch delivery (multi-site isolation).
- `src/pyhtmx_gui/page_manager.py`, `page_group.py` — page lifecycle/grouping.
- `src/pyhtmx_gui/event_sender.py` — `global_sender`: SSE event queue.
- `src/pyhtmx_gui/kit.py` — `Page`, `SessionItem`, `Control` base building blocks.
- `src/pyhtmx_gui/status_bar.py`, `status_handler.py` — status bar widgets.
- `src/pyhtmx_gui/assets/` — bundled htmx.min.js, daisyUI CSS, fonts, lottie animations.
- `skill-pyhtmx-hello-world/` — example OVOS skill demonstrating py-htmx GUI pages
  (entry-point group `ovos.plugin.skill`).

Entry-point group: `opm.gui_adapter` -> `ovos-gui-plugin-pyhtmx = pyhtmx_gui:PyHTMXGUIPlugin`.

## Conventions

Org hard rules:
- Branches: `dev` (work) and `master` (stable). NEVER `main`.
- Never edit `version.py` — gh-automations bumps semver from conventional-commit
  prefixes (`feat:` / `fix:` / `feat!:`).
- New repos are private by default.
- Commit identity: JarbasAi <jarbasai@mailfence.com>.
- Reference `OpenVoiceOS/gh-automations` reusable workflows at `@dev`.
- No Neon / `neon-*` references.
- No meta-commentary (no history, no dates) in docs, commits, code comments.
- CI is provided by `OpenVoiceOS/gh-automations`.

## Gotchas

- The plugin starts uvicorn in a daemon thread inside `__init__` (`_start_server`),
  so instantiating `PyHTMXGUIPlugin` opens a port. Mock `uvicorn.run` in tests.
- `pyproject.toml` `[project.urls]` point at `OpenVoiceOS/ovos-gui-plugin-pyhtmx`,
  but the repo is `OpenVoiceOS/pyhtmx-gui-client` (issues are disabled there).
- `build-tests.yml` sets `install_extras: 'test'`, but `pyproject.toml` declares no
  `[project.optional-dependencies] test` extra — install of the extra is a no-op.
- `on_pages_show` is a deliberate no-op: only modern `SYSTEM_*` templates are
  supported, no legacy GUI page support.
- `src/ovos_gui_plugin_pyhtmx.egg-info/` is committed despite being in `.gitignore`.
- Repo root carries scratch docs (`AUDIT.md`, `FAQ.md`, `QUICK_FACTS.md`,
  `SUGGESTIONS.md`, `MAINTENANCE_REPORT.md`, `DEVELOPMENT.md`) alongside `docs/`.
