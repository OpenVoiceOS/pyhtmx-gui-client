# PyHTMX GUI client documentation
<!-- agent-hint
covers: The path of a screen from a skill to the web browser, and the table of pages.
source: src/pyhtmx_gui/gui_client.py, src/pyhtmx_gui/app.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, screen.md
-->

This client shows the screen of an OpenVoiceOS device in a web browser.

```mermaid
flowchart LR
    S[skill] -->|messagebus| G[ovos-gui]
    G -->|GUI websocket| C[pyhtmx-gui]
    C -->|HTML and server-sent events| B[web browser]
    B -->|HTTP requests| C
```

The [README](../README.md) gives the install and start steps.

| Page | What you get there |
|---|---|
| [What the screen shows](screen.md) | The status bar, the skill pages and the messages that the client reads |
| [Configuration](configuration.md) | Each key of `config.toml` and the log messages to look for |
| [Write a page](pages.md) | How a skill gives the client a page in Python |
| [Command and web server](http.md) | The command options and the HTTP routes |
