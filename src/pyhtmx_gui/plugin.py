# Copyright 2026 OpenVoiceOS
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""PyHTMX GUI adapter for OpenVoiceOS.

``PyHTMXGUIPlugin`` implements the :class:`~ovos_plugin_manager.templates.gui.\
AbstractGUIPlugin` contract on top of the existing pyhtmx rendering stack
(:class:`~pyhtmx_gui.gui_manager.GUIManager`, :class:`~pyhtmx_gui.renderer.\
Renderer` and the FastAPI/SSE application in :mod:`pyhtmx_gui.app`).

ovos-gui dispatches semantic ``SYSTEM_*`` template events and lifecycle hooks
to this plugin; the plugin drives the page manager/renderer, which streams the
resulting HTML to connected browsers over Server-Sent Events.

Routing is keyed solely on ``session_id`` per the ``opm.gui_adapter`` contract:
browser tabs that share a screen share a ``session_id``; there is no separate
``site_id`` / location dimension.

Entry point group: ``opm.gui_adapter``.
"""
from __future__ import annotations

from threading import Thread
from typing import Any, Dict, Optional

from ovos_plugin_manager.templates.gui import AbstractGUIPlugin

from .gui_manager import GUIManager  # noqa: F401  (used in type annotation)
from .logger import logger

# Session-data keys never forwarded to rendered pages
_RESERVED = {"__from", "__idle", "__animations"}


class PyHTMXGUIPlugin(AbstractGUIPlugin):
    """Render OVOS template events as HTML over SSE using the pyhtmx stack.

    On construction the plugin:

    1. Wires a :class:`~pyhtmx_gui.gui_manager.GUIManager` to the shared
       renderer.
    2. Starts the FastAPI/SSE server (uvicorn) in a daemon thread so browsers
       can connect to ``/`` and stream updates from ``/updates``.

    Every ``handle_show_*`` handler maps a ``SYSTEM_*`` template to a page in
    the active namespace and shows it; lifecycle hooks keep the namespace stack
    and session data in sync.
    """

    def __init__(self, config: Dict[str, Any], bus: Optional[Any] = None):
        super().__init__(config, bus)
        self.config = config or {}
        self._host: str = self.config.get("host", "127.0.0.1")
        self._port: int = int(self.config.get("port", 8000))
        # Per-session_id active skill (the namespace currently on top)
        self._active_namespace: Dict[str, Optional[str]] = {}
        self._server_thread: Optional[Thread] = None

        # Import the FastAPI app on the *main* thread (in __init__) rather than
        # inside the server thread. This is deliberate:
        #
        #   * ``app`` installs a ``signal(SIGINT, ...)`` handler at import time,
        #     which only works on the main thread; importing here avoids a
        #     ``ValueError`` in a worker thread.
        #   * importing ``app`` imports ``gui_client``, constructing the module
        #     singleton ``global_client`` (and its :class:`GUIManager`) exactly
        #     once.
        #   * the renderer binds to whichever ``GUIManager`` is constructed
        #     *last* (``GUIManager.renderer`` is a shared class attribute), and
        #     the app's HTTP routes drive ``global_client._gui_manager``.
        #
        # Reusing ``global_client._gui_manager`` means the plugin, the renderer
        # and the running app all drive a single manager -- no
        # last-constructor-wins race, and no re-binding gymnastics.
        from . import app as app_module
        from .gui_client import global_client

        self._app_module = app_module
        self._gui_manager: GUIManager = global_client._gui_manager

        self._start_server()
        logger.info("PyHTMXGUIPlugin ready")

    # ------------------------------------------------------------------
    # Server lifecycle
    # ------------------------------------------------------------------

    def _start_server(self) -> None:
        """Run the (already-imported) FastAPI/SSE app in a daemon thread.

        Only uvicorn runs off the main thread; the import (with its
        main-thread-only signal handler and ``global_client`` construction)
        already happened in :meth:`__init__`. Tests patch this method out to
        avoid binding a real port -- they still share
        ``global_client._gui_manager`` because the app was imported above.
        """
        def _run() -> None:
            self._app_module.run(host=self._host, port=self._port)

        self._server_thread = Thread(target=_run, daemon=True)
        self._server_thread.start()
        logger.info(f"PyHTMX GUI server starting on {self._host}:{self._port}")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _clean(data: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in (data or {}).items() if k not in _RESERVED}

    def _show_template(
        self,
        template: str,
        skill_id: str,
        data: Dict[str, Any],
        session_id: str = "default",
    ) -> None:
        """Insert and show a page for *template* in *skill_id*'s namespace."""
        session_data = self._clean(data)
        # A single page per namespace in the template model. The renderer
        # resolves the page source; templates with no bundled page fall back to
        # the not-implemented page.
        self._gui_manager.insert_pages(
            namespace=skill_id,
            page_args=[{"page": template}],
            session_data=session_data,
            position=0,
        )
        self._gui_manager.activate_page(namespace=skill_id, id=0)
        self._gui_manager.show(namespace=skill_id, id=0)
        self._active_namespace[session_id] = skill_id

    # ------------------------------------------------------------------
    # Lifecycle hooks
    # ------------------------------------------------------------------

    def on_namespace_activated(self, skill_id: str, session_id: str = "default") -> None:
        self._gui_manager.activate_namespace(skill_id)
        self._active_namespace[session_id] = skill_id

    def on_namespace_deactivated(self, skill_id: str, session_id: str = "default") -> None:
        self._gui_manager.remove_namespace(skill_id)
        if self._active_namespace.get(session_id) == skill_id:
            self._active_namespace[session_id] = None

    def on_session_update(
        self,
        skill_id: str,
        data: Dict[str, Any],
        session_id: str = "default",
    ) -> None:
        self._gui_manager.update_data(
            namespace=skill_id,
            session_data=self._clean(data),
        )

    def on_status_event(
        self,
        event_name: str,
        data: Dict[str, Any],
        session_id: str = "default",
    ) -> None:
        self._gui_manager.update_status(ovos_event=event_name, data=self._clean(data))

    def on_idle(self) -> None:
        active = self._gui_manager.get_active_namespace()
        if active:
            self._gui_manager.deactivate_namespace()

    # ------------------------------------------------------------------
    # Template handlers
    # ------------------------------------------------------------------

    def handle_show_idle(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_idle", skill_id, data, session_id)

    def handle_show_loading(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_loading", skill_id, data, session_id)

    def handle_show_status(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_status", skill_id, data, session_id)

    def handle_show_error(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_error", skill_id, data, session_id)

    def handle_show_text(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_text", skill_id, data, session_id)

    def handle_show_image(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_image", skill_id, data, session_id)

    def handle_show_animated_image(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_animated_image", skill_id, data, session_id)

    def handle_show_list(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_list", skill_id, data, session_id)

    def handle_show_grid(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_grid", skill_id, data, session_id)

    def handle_show_table(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_table", skill_id, data, session_id)

    def handle_show_html(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_html", skill_id, data, session_id)

    def handle_show_url(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_url", skill_id, data, session_id)

    def handle_show_audio_player(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_audio_player", skill_id, data, session_id)

    def handle_show_video_player(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_video_player", skill_id, data, session_id)

    def handle_show_media_player(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_media_player", skill_id, data, session_id)

    def handle_show_clock(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_clock", skill_id, data, session_id)

    def handle_show_timer(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_timer", skill_id, data, session_id)

    def handle_show_weather(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_weather", skill_id, data, session_id)

    def handle_show_map(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_map", skill_id, data, session_id)

    def handle_show_confirm(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_confirm", skill_id, data, session_id)

    def handle_show_select(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_select", skill_id, data, session_id)

    def handle_show_face(self, skill_id, data, session_id="default"):
        self._show_template("SYSTEM_face", skill_id, data, session_id)
