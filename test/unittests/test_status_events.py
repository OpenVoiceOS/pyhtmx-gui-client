"""Status bar updates for the legacy and the spec names of OVOS status events."""
import json
import re
import time
from queue import Empty
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from pyhtmx_gui import status_handler
from pyhtmx_gui.status_handler import StatusEvent

# The module connects to ovos-gui on import
with patch("websocket.create_connection", side_effect=ConnectionRefusedError):
    from pyhtmx_gui.gui_client import GUIClient, global_client
from pyhtmx_gui.types import Message

LEGACY_WAKEWORD = {"utterance": "hey mycroft", "key_phrase": "hey_mycroft"}
SPEC_WAKEWORD = {"wake_word": "hey mycroft", "lang": "en-US"}


def stop_status_threads(client):
    for handler in client._status_handler._handlers.values():
        handler._close = True
        handler._thread.join()
        if handler._timer:
            handler._timer.cancel()


# Its threads poll without a pause and slow the tests down
stop_status_threads(global_client)


class Browser:
    """A browser connected to a client that receives frames from ovos-gui."""

    def __init__(self):
        self.client = GUIClient()
        renderer = self.client._gui_manager.renderer
        renderer.register_client("browser")
        self.stream = renderer.event_sender.listen()

    def receive(self, event_name, data):
        frame = {
            "type": "mycroft.events.triggered",
            "namespace": "system",
            "event_name": event_name,
            "data": data,
        }
        self.client.process_message(Message.model_validate_json(json.dumps(frame)))

    def updates(self):
        """HTML sent to the browser before the text of a last, known utterance."""
        self.receive("recognizer_loop:utterance", {"utterances": ["last one"]})
        updates = []
        while not any("Last one." in update for update in updates):
            try:
                updates.append(self.stream.get(timeout=10))
            except Empty:
                pytest.fail(f"the status bar stopped updating after {updates}")
        return updates[:-1]

    def utterances(self):
        texts = re.findall(r'id="utterance"[^>]*>([^<]+)<', "".join(self.updates()))
        return [text.strip() for text in texts]

    @property
    def spinner_timeout(self):
        timer = self.client._status_handler._handlers[StatusEvent.SPINNER]._timer
        return timer and timer.interval


@pytest.fixture
def browser(monkeypatch):
    # Show queued utterances without the reading pause between them
    monkeypatch.setattr(status_handler, "time", SimpleNamespace(
        time=time.time, monotonic=time.monotonic, sleep=lambda seconds: None,
    ))
    browser = Browser()
    yield browser
    stop_status_threads(browser.client)


@pytest.mark.parametrize("event_name", [
    "recognizer_loop:utterance",
    "ovos.utterance.handle",
])
def test_utterance_is_shown(browser, event_name):
    browser.receive(event_name, {"utterances": ["what time is it"], "lang": "en-US"})
    assert browser.utterances() == ["What time is it."]


@pytest.mark.parametrize("event_name, data", [
    ("recognizer_loop:wakeword", LEGACY_WAKEWORD),
    ("ovos.listener.wakeword", SPEC_WAKEWORD),
])
def test_wakeword_is_shown_and_starts_the_spinner(browser, event_name, data):
    browser.receive(event_name, data)
    updates = "".join(browser.updates())
    assert "Hey mycroft." in updates
    assert "visible" in updates
    assert browser.spinner_timeout == 20.0


@pytest.mark.parametrize("event_name, timeout", [
    ("recognizer_loop:audio_output_start", 60.0),
    ("recognizer_loop:audio_output_end", 10.0),
    ("ovos.audio.output.started", 60.0),
    ("ovos.audio.output.ended", 10.0),
])
def test_audio_output_postpones_the_spinner_fade_out(browser, event_name, timeout):
    browser.receive(event_name, {})
    assert browser.spinner_timeout == timeout


@pytest.mark.parametrize("names", [
    ("recognizer_loop:utterance", "ovos.utterance.handle"),
    ("ovos.utterance.handle", "recognizer_loop:utterance"),
])
def test_utterance_forwarded_under_both_names_is_shown_once(browser, names):
    for event_name in names:
        browser.receive(event_name, {"utterances": ["what time is it"]})
    assert browser.utterances() == ["What time is it."]


def test_wakeword_forwarded_under_both_names_is_shown_once(browser):
    browser.receive("recognizer_loop:wakeword", LEGACY_WAKEWORD)
    browser.receive("ovos.listener.wakeword", SPEC_WAKEWORD)
    assert browser.utterances() == ["Hey mycroft."]


def test_same_utterance_under_the_other_name_later_is_shown_again(browser, monkeypatch):
    browser.receive("recognizer_loop:utterance", {"utterances": ["yes"]})
    now = time.monotonic()
    monkeypatch.setattr(status_handler.time, "monotonic", lambda: now + 1.5)
    browser.receive("ovos.utterance.handle", {"utterances": ["yes"]})
    assert browser.utterances() == ["Yes.", "Yes."]


def test_different_utterance_under_the_other_name_is_shown(browser):
    browser.receive("recognizer_loop:utterance", {"utterances": ["yes"]})
    browser.receive("ovos.utterance.handle", {"utterances": ["no"]})
    assert browser.utterances() == ["Yes.", "No."]


@pytest.mark.parametrize("event_name, data", [
    ("ovos.listener.record.started", {}),
    ("ovos.listener.record.ended", {}),
    ("ovos.utterance.speak", {"utterance": "it is noon"}),
    ("ovos.intent.unmatched", {"utterances": ["blah"]}),
])
def test_status_event_is_not_sent_to_the_active_page(browser, event_name, data):
    with patch.object(browser.client._gui_manager, "update_state") as update_page:
        browser.receive(event_name, data)
    update_page.assert_not_called()
    assert browser.utterances() == []


def test_repeated_utterance_is_shown_each_time(browser):
    for _ in range(2):
        browser.receive("recognizer_loop:utterance", {"utterances": ["yes"]})
    assert browser.utterances() == ["Yes.", "Yes."]
