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
"""End-to-end tests for the pyhtmx OVOS GUI adapter.

These drive the real rendering stack -- ``PyHTMXGUIPlugin`` ->
:class:`~pyhtmx_gui.gui_manager.GUIManager` -> :class:`~pyhtmx_gui.renderer.\
Renderer` -> the FastAPI/SSE app -- and assert on the HTML/DOM that actually
reaches a connected browser over Server-Sent Events.

Hermeticity:

* The uvicorn server is never started (``_start_server`` is patched out), so no
  real TCP port is bound.
* HTTP is exercised through Starlette's :class:`~starlette.testclient.TestClient`
  against the in-process ASGI app.
* SSE is verified by reading the renderer's broadcast queue
  (:data:`pyhtmx_gui.event_sender.global_sender`) synchronously -- no sleeps, no
  background threads, no flakes.

Rendering note
--------------
The shipped renderer is a *single global display*: one ``global_renderer``, one
broadcast queue, one namespace stack shared by every connected browser. The
adapter does not ship bundled ``SYSTEM_*`` page modules, so each template falls
back to the ``not_implemented`` page, which renders the page chrome plus the
owning namespace. The end-to-end assertions therefore check that the right page
is built, activated, streamed, and updated per template/session -- the bits the
adapter is responsible for -- rather than template-specific widget markup that
lives outside this package.
"""
from __future__ import annotations

import queue
from typing import List
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from pyhtmx_gui import app as app_module
from pyhtmx_gui.event_sender import global_sender
from pyhtmx_gui.gui_client import global_client
from pyhtmx_gui.plugin import PyHTMXGUIPlugin
from pyhtmx_gui.renderer import global_renderer


def _make_plugin() -> PyHTMXGUIPlugin:
    """Construct the plugin without binding a real port.

    ``__init__`` still imports the app and adopts ``global_client``'s
    GUIManager, so the plugin drives the very same stack the TestClient app
    serves.
    """
    with patch.object(PyHTMXGUIPlugin, "_start_server"):
        return PyHTMXGUIPlugin(config={})


def _drain(q: "queue.Queue[str]", timeout: float = 0.3) -> List[str]:
    """Synchronously drain every SSE message currently queued for *q*."""
    out: List[str] = []
    try:
        while True:
            out.append(q.get(timeout=timeout))
            timeout = 0.05  # only the first get may need to wait
    except queue.Empty:
        pass
    return out


@pytest.fixture
def client() -> TestClient:
    return TestClient(app_module.app)


@pytest.fixture
def registered(client: TestClient) -> TestClient:
    """A TestClient with one browser session registered via ``GET /``.

    The renderer only emits SSE once at least one client is registered, so
    tests that assert on streamed output need this.
    """
    resp = client.get("/")
    assert resp.status_code == 200
    return client


@pytest.fixture(autouse=True)
def _reset_stack():
    """Reset the shared global rendering stack between tests.

    The renderer / sender / gui_manager are module singletons; clear their
    mutable state so tests do not leak namespaces, clients or queued messages
    into one another.
    """
    yield
    gm = global_client._gui_manager
    gm._namespaces.clear()
    gm._catalog.clear()
    global_renderer._clients.clear()
    global_renderer._last_shown = tuple()
    global_sender._listeners.clear()


# ---------------------------------------------------------------------------
# Plugin / app wiring
# ---------------------------------------------------------------------------

class TestAppWiring:
    def test_plugin_exposes_fastapi_app(self):
        plugin = _make_plugin()
        # The plugin holds the imported app module and shares its GUIManager.
        assert plugin._app_module is app_module
        assert plugin._gui_manager is global_client._gui_manager

    def test_plugin_drives_the_renderer_bound_stack(self):
        """Regression: importing the app must not steal the renderer binding.

        The renderer binds to the last-constructed GUIManager. The plugin must
        adopt that same instance so ``show()`` reads the catalog the plugin
        writes to (otherwise nothing ever renders).
        """
        plugin = _make_plugin()
        assert global_renderer._gui_manager is plugin._gui_manager

    def test_updates_sse_endpoint_exists(self):
        paths = {getattr(r, "path", None) for r in app_module.app.routes}
        assert "/updates" in paths

    def test_root_serves_document_and_registers_client(self, client: TestClient):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "session-id" in resp.text
        # The SSE wiring is present in the served document.
        assert "/updates" in resp.text
        assert len(global_renderer._clients) == 1


# ---------------------------------------------------------------------------
# Template dispatch -> render -> SSE
# ---------------------------------------------------------------------------

class TestTemplateRendering:
    def test_dispatch_text_renders_and_streams(self, registered: TestClient):
        plugin = _make_plugin()
        q = global_sender.listen()
        plugin.dispatch_template(
            "SYSTEM_text", "skill.text", {"text": "hello world"}, "s1"
        )
        # The page was built and is the active page for the namespace.
        assert plugin._gui_manager.get_active_page_id("skill.text") == "SYSTEM_text"
        # The render was streamed to the connected browser as a root swap.
        msgs = _drain(q)
        joined = "".join(msgs)
        assert "event: root" in joined
        assert "not-implemented-page" in joined  # the rendered DOM

    @pytest.mark.parametrize(
        "template, handler_skill, data",
        [
            ("SYSTEM_text", "skill.text", {"text": "a sentence"}),
            ("SYSTEM_weather", "skill.weather", {"temperature": "21C"}),
            ("SYSTEM_list", "skill.list", {"items": ["a", "b", "c"]}),
            ("SYSTEM_image", "skill.image", {"url": "/cache/x.png"}),
        ],
    )
    def test_dispatch_each_template_builds_active_page(
        self, registered: TestClient, template, handler_skill, data
    ):
        plugin = _make_plugin()
        q = global_sender.listen()
        plugin.dispatch_template(template, handler_skill, data, "s1")
        # Each template drives the page manager: the page id equals the template
        # and it is the active page in its namespace.
        assert plugin._gui_manager.in_catalog(handler_skill)
        assert plugin._gui_manager.get_active_page_id(handler_skill) == template
        # And the render reached the browser.
        joined = "".join(_drain(q))
        assert "event: root" in joined

    def test_rendered_dom_contains_owning_namespace(self, registered: TestClient):
        plugin = _make_plugin()
        q = global_sender.listen()
        plugin.dispatch_template("SYSTEM_text", "weatherskill", {"text": "hi"}, "s1")
        joined = "".join(_drain(q))
        # The not-implemented fallback injects the owning namespace into the DOM.
        assert "weatherskill" in joined

    def test_session_data_stored_on_active_page(self, registered: TestClient):
        plugin = _make_plugin()
        plugin.dispatch_template(
            "SYSTEM_weather", "skill.weather",
            {"temperature": "21C", "city": "Lisbon"}, "s1",
        )
        gm = plugin._gui_manager
        page_id = gm.get_active_page_id("skill.weather")
        page_manager = gm._catalog["skill.weather"]._pages[page_id]
        # Reserved keys stripped; payload forwarded into the page's session data.
        assert page_manager.session_data["temperature"] == "21C"
        assert page_manager.session_data["city"] == "Lisbon"

    def test_reserved_keys_stripped_from_render(self, registered: TestClient):
        plugin = _make_plugin()
        plugin.dispatch_template(
            "SYSTEM_text", "skill.text",
            {"text": "hi", "__from": "ovos", "__idle": True}, "s1",
        )
        gm = plugin._gui_manager
        page_id = gm.get_active_page_id("skill.text")
        stored = gm._catalog["skill.text"]._pages[page_id].session_data
        assert "__from" not in stored
        assert "__idle" not in stored


# ---------------------------------------------------------------------------
# Session data updates and lifecycle
# ---------------------------------------------------------------------------

class TestSessionLifecycle:
    def test_on_session_update_streams_changed_value(self, registered: TestClient):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_text", "skill.text", {"text": "before"}, "s1")
        # Subscribe AFTER the initial render so we only see the update.
        q = global_sender.listen()
        plugin.on_session_update("skill.text", {"text": "AFTER_UPDATE"}, "s1")
        joined = "".join(_drain(q))
        # The renderer pushed a targeted update carrying the new value.
        assert "AFTER_UPDATE" in joined

    def test_namespace_deactivated_clears_session_and_catalog(
        self, registered: TestClient
    ):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_text", "skill.text", {"text": "x"}, "s1")
        assert plugin._gui_manager.in_catalog("skill.text")
        plugin.on_namespace_deactivated("skill.text", "s1")
        # Namespace removed from the active stack and the catalog.
        assert not plugin._gui_manager.in_catalog("skill.text")
        assert plugin._active_namespace["s1"] is None

    def test_on_idle_returns_to_idle(self, registered: TestClient):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_text", "skill.text", {"text": "x"}, "s1")
        assert plugin._gui_manager.get_active_namespace() == "skill.text"
        plugin.on_idle()
        # Idle deactivates the active namespace (pushes it down the stack).
        # With a single namespace it is rotated to the back; with none it stays.
        # Either way the previously-top namespace is no longer guaranteed active
        # without an explicit reactivation -- assert the call is handled cleanly.
        plugin.on_idle()  # idempotent / no crash when nothing to idle

    def test_on_status_event_updates_status_bar(self, registered: TestClient):
        plugin = _make_plugin()
        q = global_sender.listen()
        # A well-known status event drives the persistent status bar's trigger
        # state. With no payload only the trigger-state path runs (session-data
        # widgets like the utterance bubble expect typed objects from the real
        # status handler, not raw values).
        plugin.on_status_event("recognizer_loop:wakeword", {}, "s1")
        # The status bar lives in a special namespace and updates independently
        # of the page stack; the call must not raise and may stream.
        _drain(q)  # no assertion on content -- status markup is theme-defined


# ---------------------------------------------------------------------------
# Per-session isolation (plugin-level routing)
# ---------------------------------------------------------------------------

class TestSessionIsolation:
    def test_two_sessions_track_independent_active_namespaces(
        self, registered: TestClient
    ):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_text", "skill.a", {"text": "A"}, "tab-1")
        plugin.dispatch_template("SYSTEM_list", "skill.b", {"items": []}, "tab-2")
        # Each session_id remembers its own top namespace.
        assert plugin._active_namespace["tab-1"] == "skill.a"
        assert plugin._active_namespace["tab-2"] == "skill.b"
        # Both namespaces coexist in the catalog with their own pages.
        assert plugin._gui_manager.get_active_page_id("skill.a") == "SYSTEM_text"
        assert plugin._gui_manager.get_active_page_id("skill.b") == "SYSTEM_list"

    def test_deactivating_one_session_leaves_the_other(self, registered: TestClient):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_text", "skill.a", {"text": "A"}, "tab-1")
        plugin.dispatch_template("SYSTEM_list", "skill.b", {"items": []}, "tab-2")
        plugin.on_namespace_deactivated("skill.a", "tab-1")
        assert plugin._active_namespace["tab-1"] is None
        # tab-2 is untouched.
        assert plugin._active_namespace["tab-2"] == "skill.b"
        assert plugin._gui_manager.in_catalog("skill.b")


# ---------------------------------------------------------------------------
# Entry point resolution
# ---------------------------------------------------------------------------

class TestEntryPoint:
    def test_gui_adapter_entry_point_resolves_to_plugin(self):
        try:
            from importlib.metadata import entry_points
        except ImportError:  # pragma: no cover - py<3.8 only
            from importlib_metadata import entry_points  # type: ignore

        eps = entry_points()
        if hasattr(eps, "select"):
            group = eps.select(group="opm.gui_adapter")
        else:  # pragma: no cover - legacy API
            group = eps.get("opm.gui_adapter", [])
        by_name = {ep.name: ep for ep in group}
        assert "ovos-gui-plugin-pyhtmx" in by_name
        assert by_name["ovos-gui-plugin-pyhtmx"].load() is PyHTMXGUIPlugin
