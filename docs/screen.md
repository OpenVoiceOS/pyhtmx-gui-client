# What the screen shows
<!-- agent-hint
covers: The status bar, the skill pages and the GUI websocket messages of the client.
source: src/pyhtmx_gui/gui_client.py, src/pyhtmx_gui/status_handler.py, src/pyhtmx_gui/status_bar.py, src/pyhtmx_gui/types.py, src/pyhtmx_gui/gui_manager.py, src/pyhtmx_gui/utils.py, src/pyhtmx_gui/not_implemented_page.py
generated: no
verify: python3 docs/check_examples.py
see: pages.md, configuration.md
-->

This page tells you what the client shows for the messages that `ovos-gui` sends.

All browsers that open the client see the same screen.

`ovos-gui` 1.6.0a1 and later releases have no GUI websocket. They send the screen to GUI adapter plugins, and this client is not such a plugin. Use an earlier release.

## Status bar

The status bar is at the top of the screen. It shows your words, the words of the assistant and a spinner. `ovos-gui` sends bus events to the client, and these events change the bar.

| Event | Spinner state | Effect |
|---|---|---|
| `recognizer_loop:wakeword` | `visible` | The bar shows the text of the event and the spinner |
| `recognizer_loop:utterance` | - | The bar shows your words |
| `recognizer_loop:utterance_start` | - | The bar shows the words of the assistant |
| `mycroft.skill.handler.start` | `visible` | The spinner appears |
| `ovos.utterance.handled` | `success` | The spinner shows success |
| `ovos.utterance.cancelled` | `cancelled` | The spinner shows a cancel |
| `complete_intent_failure` | `failure` | The spinner shows a failure |

These conditions apply:

- The wake word shows its text only when the event has an `utterance` or `utterances` field. Such a field also makes the spinner `visible`.
- An event with an `utterance` or `utterances` field changes the bar only for the first three events of the table. Thus `complete_intent_failure` shows no failure when it has such a field.
- The events `recognizer_loop:wakeword`, `recognizer_loop:audio_output_start`, `recognizer_loop:audio_output_end`, `mycroft.skill.handler.start`, `mycroft.skill.handler.complete`, `ovos.utterance.handled` and `ovos.utterance.cancelled` show a failure when they have an `exception` field. The same applies when the `skill_id` is `skill-ovos-fallback-unknown.openvoiceos`.
- `ovos-gui` up to 1.5.4a1 does not forward `recognizer_loop:utterance_start`. It forwards `speak`, which the client ignores. Thus the bar shows no words of the assistant.

The client cuts a long text into parts of 60 characters at most and shows one part after the other. It clears the text 6 seconds after the last part appears.

A timer hides the spinner. These events start the timer again. An event that has an `exception` field, or the `skill_id` `skill-ovos-fallback-unknown.openvoiceos`, does not start it. An event other than the wake word that has an `utterance` or `utterances` field does not start it.

| Event | Seconds until the spinner hides |
|---|---|
| `recognizer_loop:wakeword` | 20 |
| `mycroft.skill.handler.start` | 60 |
| `recognizer_loop:audio_output_start` | 60 |
| `recognizer_loop:audio_output_end` | 10 |
| `mycroft.skill.handler.complete` | 8 |
| `ovos.utterance.handled` | 8 |
| `ovos.utterance.cancelled` | 5 |

## Skill pages

`ovos-gui` sends a list of pages for each skill, with a file path for each page. The client loads each file as Python code and builds the page. It shows a page when `ovos-gui` gives that page the focus. It shows the first page immediately when one skill only is on the screen list.

When a page has no file path, the client shows a fallback page. This page opens with the title `Not Implemented`, the text `Page for <skill> not received.` and a `Back to Home` button. `<skill>` is the part of the skill ID before the first dot.

After the fallback page appears, the skill values `title` and `text` can change it. A change of `title` replaces the title. A change of `text` puts the value before the `Page for` text, which stays.

A released `ovos-gui` gives no file path for a `py-htmx` page. `ovos-gui` adds the extension `qml` to a page name for `qt5` and `qt6`, and an empty extension for each other framework. It thus looks for a file named `<page>.`, not `<page>.py`. A page that a skill opens while the client is connected thus appears as the fallback page. For a page that is open when the client connects, `ovos-gui` sends the path of its `qt5` file, if the skill has one. The client cannot load a `.qml` file. It logs `Error processing message` and does not show the page.

## GUI websocket messages

The client sends `mycroft.gui.connected` at start, with the framework `py-htmx` and the `client-id` of the [configuration](configuration.md) as `gui_id`.

| Message type | What the client does |
|---|---|
| `mycroft.gui.connected` | Sends it at start |
| `mycroft.gui.list.insert` | Adds pages to a skill |
| `mycroft.gui.list.move` | Moves pages of a skill |
| `mycroft.gui.list.remove` | Removes pages of a skill |
| `mycroft.events.triggered` | Changes the status bar, shows a page or changes a page |
| `mycroft.session.set` | Stores values and updates the active page |
| `mycroft.session.delete` | Removes a stored value. The page does not change |
| `mycroft.session.list.insert` | Adds a skill to the screen list, or sets a list value |
| `mycroft.session.list.update` | Nothing |
| `mycroft.session.list.move` | Nothing |
| `mycroft.session.list.remove` | Removes a skill from the screen list, or removes a stored value |

The client fails on a `mycroft.session.list.insert` for a list value when it already holds values of that skill. It logs `Error processing message`.

---
[Home](index.md) · [Next →](configuration.md)
