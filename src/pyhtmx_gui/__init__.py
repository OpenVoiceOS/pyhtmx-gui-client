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
"""pyhtmx_gui — PyHTMX GUI adapter for OpenVoiceOS.

The ``opm.gui_adapter`` entry point class is :class:`PyHTMXGUIPlugin`.
"""
from .version import __version__

__all__ = ["PyHTMXGUIPlugin", "__version__"]


def __getattr__(name: str):
    # Lazy import so that lightweight imports (e.g. ``pyhtmx_gui.version``) do
    # not pull in the full rendering stack.
    if name == "PyHTMXGUIPlugin":
        from .plugin import PyHTMXGUIPlugin
        return PyHTMXGUIPlugin
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
