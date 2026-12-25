# Configuration
<!-- agent-hint
covers: The keys of config.toml, their defaults, and the start messages of the client.
source: src/pyhtmx_gui/config/config.toml, src/pyhtmx_gui/config.py, src/pyhtmx_gui/app.py, src/pyhtmx_gui/gui_client.py, src/pyhtmx_gui/master.py
generated: no
verify: python3 docs/check_examples.py
see: http.md, screen.md
-->

This page lists the settings of the client.

The client reads one file, `config.toml`, from its own package directory. In a clone, the path is `src/pyhtmx_gui/config/config.toml`. It takes no setting from `mycroft.conf`. Change a value in the file, then start the client again. Keep every key.

| Key | Default | Effect |
|---|---|---|
| `server-host` | `"127.0.0.1"` | Address of the web server. `--host` replaces it |
| `server-port` | `8000` | Port of the web server. `--port` replaces it |
| `ovos-server-url` | `"ws://localhost:18181/gui"` | GUI websocket of `ovos-gui` |
| `client-id` | `"pyhtmx-gui-client"` | ID that the client sends to `ovos-gui` |
| `cache-dir` | `"~/.cache/ovos_gui"` | Directory with the page resources of skills |
| `log-level` | `"debug"` | Log level: `debug`, `info`, `warning`, `error` or `critical` |
| `ping-period` | `5.0` | Seconds between two pings of a browser, rounded to a whole number for the browser |
| `connection-check-wait` | `0.5` | Seconds between two checks for closed browsers |

The default `ovos-server-url` matches the `gui_websocket` settings of OpenVoiceOS: port `18181` and route `/gui`.

The client removes a browser when `ping-period` plus three times `connection-check-wait` pass after its last ping. With the defaults, this is 6.5 seconds. It does not remove a browser that closes before its first ping.

## The cache directory

The directory in `cache-dir` must exist at start. If it does not, the client stops with the error `Cache directory does not exist`. `ovos-gui` creates this directory when it starts. `ovos-gui` uses `$XDG_CACHE_HOME/ovos_gui`. When you set `XDG_CACHE_HOME`, set `cache-dir` to the same directory.

## Log messages

| Message | Meaning |
|---|---|
| `Connected to ovos-gui websocket` | The client has its connection to `ovos-gui` |
| `Error connecting to ovos-gui` | `ovos-gui` does not answer at `ovos-server-url` |
| `PyHTMX GUI started...` | The web server opens its port next. If the client then stops with an error, the server cannot use the address or the port |
| `Session opened` | A browser opened the screen |
| `Session closed` | A browser stopped its pings |

---
[← Prev](screen.md) · [Home](index.md) · [Next →](pages.md)
