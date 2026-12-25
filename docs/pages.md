# Write a page
<!-- agent-hint
covers: Where a skill puts its py-htmx page files, the page classes, and the example skill.
source: src/pyhtmx_gui/kit.py, src/pyhtmx_gui/utils.py, src/pyhtmx_gui/renderer.py, src/pyhtmx_gui/page_manager.py, skill-pyhtmx-hello-world/
generated: no
verify: python3 docs/check_examples.py
see: screen.md, http.md
-->

This page tells a skill author how to write a page that this client can load.

Read the [limits](../README.md#limits) first. A released `ovos-gui` does not give the client the path of a `py-htmx` page file.

## Where the files go

A skill puts one Python file for each page in `gui/py-htmx/`, in its package directory. The skill shows a page by the file name without `.py`. The example skill does this:

```python
            self.gui["title"] = "PyHTMX-based Hello World"
            self.gui["text"] = text
            self.gui.show_pages(
                [
                    "hello_world_page1",
                    "hello_world_page2",
                    "hello_world_page3",
                ],
                override_idle=20,
            )
```

## Rules for a page file

- Define a class that derives from `pyhtmx_gui.kit.Page`.
- Accept the keyword argument `session_data` in the constructor. It holds the values that the skill set.
- Define one page class in each file. With more than one, the client uses the first one in alphabetical order.
- Set `self._page` to the HTML element to show. Build elements with the `pyhtmx` package.

A widget is a part of a page. It derives from `Widget`, and the page adds it with `add_component`. The `_parameters` tuple of a widget names the values that the widget takes at start.

## Interactions

Call `add_interaction(key, value)` on a page or a widget. The class of `value` sets what the key means.

| Class | Key | Fields |
|---|---|---|
| `SessionItem` | Name of a value that the skill sets | `parameter`, `attribute`, `component`, `format_value=None`, `target_level="innerHTML"` |
| `Trigger` | Name of an event | `event`, `attribute`, `component`, `get_value=None`, `target_level="innerHTML"` |
| `Control` | Any name that is unique in the widget | `context`, `event`, `callback`, `source=None`, `target=None`, `target_level="innerHTML"` |

A `SessionItem` changes an element when the value changes. This is from the example page:

```python
        self.add_interaction(
            "title",
            SessionItem(
                parameter="title",
                attribute="inner_content",
                component=self._title,
            ),
        )
```

A `Control` calls a function when the browser fires an event. `event` is an HTMX trigger, for example `click`. `source` is the element that fires it. This control goes to the next page on the right arrow key:

```python
        self.add_interaction(
            "next-page-key-up",
            Control(
                context="global",
                event="keyup[event.code === 'ArrowRight'] from:body",
                callback=(
                    lambda renderer, _: renderer.show_next()
                ),
            ),
        )
```

Set `context` to `"global"`. A control with `context="local"` does not work. The client writes the target ID in `hx-target` without `#`. The browser thus finds no target element and does not send the event. A local control with no `target` also stops the page from loading.

## Actions in a callback

The client calls `callback(page, event)`. The first argument gives these methods.

| Method | Effect |
|---|---|
| `show(namespace=None, page_id=None)` | Shows a page |
| `show_next()` | Shows the next page of the skill |
| `show_previous()` | Shows the previous page of the skill |
| `close(namespace=None, page_id=None)` | Shows the skill that was in front before. With one skill only, the screen does not change |
| `close_page(namespace=None, page_id=None)` | Goes back to the page that the skill showed before |
| `open_dialog(dialog_id)` | Opens a widget of type `WidgetType.DIALOG` over the page |
| `close_dialog(dialog_id=None)` | Closes the dialog |
| `send_event_to_ovos(namespace, ovos_event, data=None)` | Sends an event to `ovos-gui` |
| `send_utterance_to_ovos(utterance)` | Sends an utterance event to `ovos-gui` |

`ovos-gui` up to 1.5.4a1 emits an event of the client on the bus as `<namespace>.<event_name>`, with no data. Thus `send_utterance_to_ovos` does not give a command to the assistant.

## The example skill

The directory `skill-pyhtmx-hello-world` is an example. It has three pages, the intent file `pyhtmx.intent` with the sentences `demo time` and `htmx test`, and the entry point `skill-pyhtmx-hello-world.femelo`. Use it to read how page files look.

OpenVoiceOS with `ovos-workshop` 8.0.0 does not load this skill. The loader passes `bus` to the constructor, and the constructor of the example has no `bus` argument.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](http.md)
