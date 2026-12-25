# Command and web server
<!-- agent-hint
covers: The pyhtmx-gui command options and the HTTP routes of the server.
source: src/pyhtmx_gui/bin/gui_cli.py, src/pyhtmx_gui/app.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md, pages.md
-->

This page lists the command and the web routes of the client.

## Command

```bash
pyhtmx-gui --host 127.0.0.1 --port 8000
```

| Option | Value | Default |
|---|---|---|
| `--host` | Address of the web server | `server-host` in [`config.toml`](configuration.md) |
| `--port` | Port of the web server | `server-port` in [`config.toml`](configuration.md) |

## Routes

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | The screen page. Each load opens a new session |
| `GET` | `/updates` | Server-sent events with the changes of the screen |
| `GET` | `/local-event/{event_id}` | Events of a local control |
| `POST` | `/global-event/{event_id}` | Events of a global control |
| `POST` | `/ping/{session_id}` | Ping of a browser |
| static | `/assets` | Scripts, styles, fonts and icons of the package |
| static | `/cache` | The directory in `cache-dir` |
| static | `/skills` | The `filesystem/skills` directory of the OpenVoiceOS data directory |

The web server has no login. See the note on the host in the [README](../README.md#start).

---
[← Prev](pages.md) · [Home](index.md)
