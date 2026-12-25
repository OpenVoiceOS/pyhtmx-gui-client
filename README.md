# PyHTMX OpenVoiceOS GUI Client
<!-- agent-hint
covers: What the client does, how to install and start it, its limits, and where the pages are.
source: pyproject.toml, src/pyhtmx_gui/bin/gui_cli.py, src/pyhtmx_gui/app.py, src/pyhtmx_gui/config/config.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`ovos-pyhtmx-gui-client` shows the screen of an [OpenVoiceOS](https://github.com/OpenVoiceOS) device in a web browser. It connects to the GUI websocket of [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui) and serves web pages that use HTMX, TailwindCSS and daisyUI.

The screen has two parts. A status bar shows the words that you say and a spinner. The client also shows the pages of skills that have `py-htmx` page files. Read [Limits](#limits) first: a released `ovos-gui` does not send these files to the client.

## Install

The package is not on PyPI. Install it from a clone.

```bash
git clone https://github.com/OpenVoiceOS/pyhtmx-gui-client.git
cd pyhtmx-gui-client
uv pip install -e .
```

The `-e` flag keeps the configuration file in the clone, where you can edit it.

The client needs a running `ovos-gui` with a GUI websocket. Use an `ovos-gui` release before 1.6.0a1, because later releases have no websocket. The client reads page files from the local disk, so run it on the same computer as `ovos-gui`.

## Start

1. Start OpenVoiceOS with `ovos-gui`.
2. Start the client.

   ```bash
   pyhtmx-gui
   ```

3. Open `http://127.0.0.1:8000` in a web browser.

The client connects to `ovos-gui` one time, at start. When the connection fails, the client logs `Error connecting to ovos-gui`. Start the client again after `ovos-gui` runs.

The `--host` and `--port` options replace the values of the configuration file.

```bash
pyhtmx-gui --port 8080
```

The web server asks for no password. Keep the host at `127.0.0.1`, unless you trust every device on your network.

## Limits

- A released `ovos-gui` gives the client no path to a `py-htmx` page file. Thus a page that a skill opens after the client connects appears as `Not Implemented`. A page with a `qt5` file that is open when the client connects does not appear.
- `ovos-gui` 1.6.0a1 and later releases have no GUI websocket, so the client cannot connect to them.
- With `ovos-gui` up to 1.5.4a1, the status bar does not show the words of the assistant.

[What the screen shows](docs/screen.md) gives the cause of each limit.

## Documentation

| Page | What you get there |
|---|---|
| [What the screen shows](docs/screen.md) | The status bar, the skill pages and the messages that the client reads |
| [Configuration](docs/configuration.md) | Each key of `config.toml` and the log messages to look for |
| [Write a page](docs/pages.md) | How a skill gives the client a page in Python |
| [Command and web server](docs/http.md) | The command options and the HTTP routes |
| [OVOS technical manual: GUI adapters](https://openvoiceos.github.io/beta-technical-manual/gui-adapters/) | Where this client fits beside the GUI adapter plugins |

## Credits

Flávio De Melo and Timon van Hasselt are the authors of the client.

## License

This project uses the MIT License. See [LICENSE](LICENSE).
