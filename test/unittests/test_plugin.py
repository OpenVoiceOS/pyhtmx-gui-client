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
"""Hermetic unit tests for PyHTMXGUIPlugin.

The FastAPI/uvicorn server is never started: ``_start_server`` is patched out
so no real port is bound and no sockets are opened.
"""
import inspect
import unittest
from unittest.mock import patch

from ovos_plugin_manager.templates.gui import AbstractGUIPlugin
from pyhtmx_gui.plugin import PyHTMXGUIPlugin


def _make_plugin(config=None):
    """Instantiate the plugin without starting the server."""
    with patch.object(PyHTMXGUIPlugin, "_start_server") as mock_start:
        plugin = PyHTMXGUIPlugin(config=config or {})
        mock_start.assert_called_once()
    return plugin


class TestPluginContract(unittest.TestCase):
    def test_instantiates_as_abstract_gui_plugin(self):
        plugin = _make_plugin()
        self.assertIsInstance(plugin, AbstractGUIPlugin)

    def test_start_server_called_on_init(self):
        # _make_plugin asserts _start_server is invoked exactly once
        _make_plugin()

    def test_entry_point_resolves(self):
        try:
            from importlib.metadata import entry_points
        except ImportError:  # pragma: no cover - py<3.8 only
            from importlib_metadata import entry_points
        eps = entry_points()
        if hasattr(eps, "select"):
            group = eps.select(group="opm.gui_adapter")
        else:  # pragma: no cover - legacy API
            group = eps.get("opm.gui_adapter", [])
        by_name = {ep.name: ep for ep in group}
        self.assertIn("ovos-gui-plugin-pyhtmx", by_name)
        # The entry point must resolve to the plugin class.
        self.assertIs(by_name["ovos-gui-plugin-pyhtmx"].load(), PyHTMXGUIPlugin)

    def test_hooks_use_session_id_not_site_id(self):
        plugin = _make_plugin()
        hooks = [
            "on_namespace_activated",
            "on_namespace_deactivated",
            "on_session_update",
            "on_status_event",
        ]
        handlers = [n for n in dir(plugin) if n.startswith("handle_show_")]
        for name in hooks + handlers:
            params = list(inspect.signature(getattr(plugin, name)).parameters)
            self.assertNotIn("site_id", params, f"{name} exposes site_id")
            self.assertIn("session_id", params, f"{name} is missing session_id")


class TestDispatch(unittest.TestCase):
    def test_dispatch_routes_to_handler(self):
        plugin = _make_plugin()
        with patch.object(plugin, "handle_show_weather") as mock_handler:
            plugin.dispatch_template("SYSTEM_weather", "skill.test", {"temp": 20})
            mock_handler.assert_called_once_with("skill.test", {"temp": 20}, "default")

    def test_dispatch_unknown_template_is_noop(self):
        plugin = _make_plugin()
        plugin.dispatch_template("SYSTEM_does_not_exist", "skill.test", {})

    def test_show_template_drives_page_manager(self):
        plugin = _make_plugin()
        with patch.object(plugin._gui_manager, "insert_pages") as mock_insert, \
                patch.object(plugin._gui_manager, "activate_page"), \
                patch.object(plugin._gui_manager, "show"):
            plugin.handle_show_text("skill.test", {"text": "hi", "__from": "x"})
        mock_insert.assert_called_once()
        kwargs = mock_insert.call_args.kwargs
        self.assertEqual(kwargs["namespace"], "skill.test")
        # reserved keys must be stripped from forwarded session data
        self.assertNotIn("__from", kwargs["session_data"])
        self.assertEqual(kwargs["session_data"]["text"], "hi")


class TestSessionRouting(unittest.TestCase):
    def test_session_id_tracked_per_session(self):
        plugin = _make_plugin()
        with patch.object(plugin._gui_manager, "insert_pages"), \
                patch.object(plugin._gui_manager, "activate_page"), \
                patch.object(plugin._gui_manager, "show"):
            plugin.handle_show_text("skill.a", {}, session_id="tab-1")
            plugin.handle_show_text("skill.b", {}, session_id="tab-2")
        self.assertEqual(plugin._active_namespace["tab-1"], "skill.a")
        self.assertEqual(plugin._active_namespace["tab-2"], "skill.b")

    def test_namespace_deactivated_clears_session(self):
        plugin = _make_plugin()
        with patch.object(plugin._gui_manager, "insert_pages"), \
                patch.object(plugin._gui_manager, "activate_page"), \
                patch.object(plugin._gui_manager, "show"):
            plugin.handle_show_text("skill.a", {}, session_id="tab-1")
        with patch.object(plugin._gui_manager, "remove_namespace") as mock_remove:
            plugin.on_namespace_deactivated("skill.a", session_id="tab-1")
            mock_remove.assert_called_once_with("skill.a")
        self.assertIsNone(plugin._active_namespace["tab-1"])

    def test_on_session_update_forwards_clean_data(self):
        plugin = _make_plugin()
        with patch.object(plugin._gui_manager, "update_data") as mock_update:
            plugin.on_session_update("skill.a", {"k": "v", "__idle": True},
                                     session_id="tab-1")
        mock_update.assert_called_once()
        self.assertEqual(mock_update.call_args.kwargs["session_data"], {"k": "v"})


if __name__ == "__main__":
    unittest.main()
