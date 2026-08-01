# PyHTMX OpenVoiceOS GUI Client

`ovos-pyhtmx-gui-client` is a GUI client for OpenVoiceOS. It renders the OVOS GUI protocol with HTMX, TailwindCSS, and daisyUI, and connects to the OVOS message bus over a websocket.

## Install

Install the package as editable from a clone of this repository.

```bash
git clone https://github.com/femelo/pyhtmx-gui-client.git
cd pyhtmx-gui-client
python3 -m pip install -e .
```

Also install the pyhtmx-lib rendering library.

```bash
python3 -m pip install pyhtmx-lib
```

## Usage

Start the client with the `pyhtmx-gui` command. It starts a server on `http://localhost:8000` and connects to the OVOS GUI websocket at the address set in `config.toml` (`src/pyhtmx_gui/config/config.toml`).

```bash
pyhtmx-gui
```

The command accepts an optional host and port to override the values in `config.toml`.

```bash
pyhtmx-gui --host 0.0.0.0 --port 8080
```

## Related projects

- [OpenVoiceOS/ovos-gui](https://github.com/OpenVoiceOS/ovos-gui): the OVOS GUI service that this client connects to.
- [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the skill framework this client depends on.

## License

This project is under the MIT License. See [LICENSE](LICENSE).
