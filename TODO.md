# TODO — pyhtmx-gui-client

## Open issues

No remote yet. (GitHub issues are disabled on `OpenVoiceOS/pyhtmx-gui-client`.)

## Gaps

- [ ] Real test coverage: `test/unittests/test_plugin.py` is a stub whose body is
      `pass`; only `test_version.py` asserts anything. No GUI event-handler tests,
      no integration/E2E browser tests.
- [ ] `build-tests.yml` requests `install_extras: 'test'`, but `pyproject.toml`
      has no `[project.optional-dependencies] test` extra — add it or drop the flag.
- [ ] `pyproject.toml` `[project.urls]` Homepage/Issues point at
      `OpenVoiceOS/ovos-gui-plugin-pyhtmx`; the actual repo is
      `OpenVoiceOS/pyhtmx-gui-client`. Reconcile name/URLs.
- [ ] Committed scratch artifact: `src/ovos_gui_plugin_pyhtmx.egg-info/`
      (matches `.gitignore` `*.egg-info/` but is tracked). Remove from VCS.
- [ ] CI branch triggers list `main`; org convention is `dev`/`master` only.
      Drop `main` from workflow `branches:` filters.
- [ ] `skill-check.yml` is present, but the only skill (`skill-pyhtmx-hello-world`)
      lives in a subdirectory; confirm the check targets it or remove the workflow.
- [ ] Prune root-level scratch docs (`AUDIT.md`, `FAQ.md`, `QUICK_FACTS.md`,
      `SUGGESTIONS.md`, `MAINTENANCE_REPORT.md`) — overlap with `docs/`.

## Code TODOs

- [ ] `src/pyhtmx_gui/status_handler.py:255` — transitions should be handled by a
      dedicated mechanism.
- [ ] `src/pyhtmx_gui/page_manager.py:119` — for multiple events, use `hx_vals`.
- [ ] `src/pyhtmx_gui/kit.py:249` — create a generic class with registration methods.
- [ ] `src/pyhtmx_gui/templates/__init__.py:1355` — input box: get value from DOM
      instead of placeholder `"TODO: get value from DOM"`.
- [ ] `src/pyhtmx_gui/types.py:74` — `framework` field marked for removal.
