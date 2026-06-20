# QUICK FACTS — pyhtmx-gui-client

| Field | Value |
|:------|:------|
| **Package Name** | `ovos-gui-plugin-pyhtmx` |
| **Version** | 0.1.0 |
| **Language** | Python 3.9+ |
| **Framework** | FastAPI, HTMX, SSE, TailwindCSS |
| **Entry Point** | `pyhtmx_gui:PyHTMXGUIPlugin` |
| **Adapter Type** | `opm.gui_adapter` |
| **Transport** | FastAPI/uvicorn (HTTP + SSE) |
| **Default Port** | 8080 |

## Key Classes

| Class | File | Description |
|:------|:-----|:------------|
| `PyHTMXGUIPlugin` | `src/pyhtmx_gui/__init__.py:1` | Main adapter plugin (AbstractGUIPlugin subclass) |
| `GUIManager` | `src/pyhtmx_gui/gui_manager.py:1` | Manages browser sessions and page rendering |
| `Renderer` | `src/pyhtmx_gui/renderer.py:1` | HTMX template rendering |
| `EventSender` | `src/pyhtmx_gui/event_sender.py:1` | SSE push to browser clients |
| `PageManager` | `src/pyhtmx_gui/page_manager.py:1` | Page lifecycle and routing |

## Configuration

| Config Key | Default | Description |
|:-----------|:--------|:------------|
| `host` | `0.0.0.0` | HTTP server bind address |
| `port` | `8080` | HTTP server port |
| `routing_key` | `default` | Default site_id for routing |

## Dependencies

- FastAPI >= 0.110.0
- uvicorn >= 0.24.0
- pyhtmx-lib >= 0.1.0
- pillow >= 11.0.0
- pydantic >= 2.7.0
- colorlog >= 6.8.0
- ovos-plugin-manager >= 0.5.5

## Protocol

- **Inbound**: WebSocket → `ovos-legacy-mycroft-gui-plugin` (port 18181)
- **Outbound**: SSE (Server-Sent Events) to browser

## Architecture

The pyhtmx-gui-client is a **GUI adapter plugin** (not a GUI client itself). It:
1. Receives GUI events from `ovos-gui` via the adapter system
2. Renders HTML templates using HTMX
3. Pushes DOM updates to browsers via SSE

## See Also

- [FAQ](FAQ.md)
- [AUDIT](AUDIT.md)
- [SUGGESTIONS.md](SUGGESTIONS.md)
- [docs/index.md](docs/index.md)
