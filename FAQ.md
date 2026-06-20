# FAQ — pyhtmx-gui-client

## Installation

### How do I install pyhtmx-gui-client?

```bash
pip install ovos-gui-plugin-pyhtmx
```

Or for development:
```bash
uv pip install -e /path/to/pyhtmx-gui-client
```

### What are the Python requirements?

- Python 3.9+
- FastAPI >= 0.110.0
- uvicorn >= 0.24.0
- pyhtmx-lib >= 0.1.0

## Deployment

### How do I run the GUI adapter?

The adapter is automatically loaded by `ovos-gui` when configured in `mycroft.conf`:

```json
{
  "gui": {
    "adapters": {
      "ovos-gui-plugin-pyhtmx": {
        "host": "0.0.0.0",
        "port": 8080
      }
    }
  }
}
```

### How do I access the browser interface?

Open `http://localhost:8080` in a web browser. Use the `routing_key` query parameter to specify a site ID:
- `http://localhost:8080?routing_key=default` (on-device)
- `http://localhost:8080?routing_key=living_room` (location group)

### Can I run multiple browser clients?

Yes. Each browser tab gets a unique session. Use `routing_key` to group tabs or target specific clients.

## Development

### How do I create a custom HTML template?

1. Create a Python class inheriting from a base page class
2. Implement the render method returning HTML
3. Register with the adapter via the plugin system

See `docs/skill-development.md` for detailed instructions.

### How do I debug the adapter?

```bash
uvicorn pyhtmx_gui.app:app --reload --log-level debug
```

### Where are the assets (CSS, JS, icons)?

Static assets are in `src/pyhtmx_gui/assets/`. They are automatically served by FastAPI.

## Architecture

### How does pyhtmx-gui-client differ from mycroft-gui-qt5?

| Aspect | pyhtmx-gui-client | mycroft-gui-qt5 |
|:-------|:------------------|:-----------------|
| Platform | Browser | Qt/QML |
| Rendering | HTMX + TailwindCSS | QML |
| No dependencies | None | Qt5, KF5 |
| Protocol | Via adapter | Direct WebSocket |
| Maintenance | Active | Legacy |

### What is the relationship to ovos-gui?

- `ovos-gui` manages namespaces and dispatches to adapters
- `pyhtmx-gui-client` is one such adapter (registered via `opm.gui_adapter`)
- It receives template events and renders HTML in browsers

### Can I use both Qt and browser GUIs simultaneously?

Yes. Both are independent adapters. `ovos-gui` dispatches to all loaded adapters.

## Troubleshooting

### Browser shows "Connection lost"

The SSE connection dropped. Refresh the page. Check network connectivity.

### Pages not rendering

Verify the adapter is loaded in `ovos-gui`. Check logs for template rendering errors.

### CORS errors

Configure CORS in the adapter settings or use a reverse proxy.

## See Also

- [QUICK FACTS](QUICK_FACTS.md)
- [AUDIT](AUDIT.md)
- [SUGGESTIONS.md](SUGGESTIONS.md)
- [docs/index.md](docs/index.md)
