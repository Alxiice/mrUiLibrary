# mrUiLibrary

Tools and components to build the windows of [Meshroom](https://github.com/alicevision/Meshroom)
plugins, in QML and Python.

A plugin with its own editor needs a window, an undo stack, and controls that look like Meshroom.
mrUiLibrary provides them, so that each plugin only writes what is specific to it.

**Status:** in development. The library has a window, an undo stack and components. The link
between the window and its node in Meshroom comes next.

## Add it to a plugin

The library is a git submodule, at the root of the plugin. The plugin's repository must use SHA-256,
like this one.

```
git submodule add https://github.com/Alxiice/mrUiLibrary.git mrUiLibrary
```

The folder must keep the name `mrUiLibrary`, which Python uses to import it. Add
`PySide6-Essentials>=6.8` to the dependencies of the plugin.

## Use

Describe the window in a QML file, from an `EditorWindow`:

```qml
import QtQuick.Controls
import MrUiLibrary

EditorWindow {
    required property string nodeLabel

    title: nodeLabel

    Label {
        text: "Everything here belongs to the plugin."
    }
}
```

Then open it from Python, in a process that has its own `QGuiApplication`. The arguments after the
file are the properties of the window:

```python
from mrUiLibrary import openWindow

engine = openWindow(mainFile, nodeLabel="Paint_1")  # The window is open while `engine` exists.
```

The undo stack keeps the successive states of what the window edits. A state is any object that is
never modified, like a frozen dataclass:

```python
stack = UndoStack(Paint(color="red"))
stack.add(Paint(color="blue"))
stack.undo()
stack.state  # Paint(color="red")
```

Give it to the window with `undoStack: backend.undoStack`, and the keys work. The stack belongs to
this window: undoing here changes neither the other windows nor Meshroom. `example/demo/square.py`
shows a complete case.

| Python | Use |
|---|---|
| `openWindow` | Opens the window of a QML file |
| `bringForward` | Shows a window above the others |
| `UndoStack` | Undo and redo. Its `indexChanged` signal says when to show another state |

| QML | Use |
|---|---|
| `EditorWindow` | Window with the colors of Meshroom. F11 fills the screen, Ctrl+Z and Ctrl+Shift+Z undo and redo |
| `Bar` | Bar at the top or at the bottom of the window |
| `BarGroup` | Dark frame around the buttons that belong together |
| `BarButton` | Button with a text, an icon or both, a tooltip and a shortcut |
| `BarSlider` | Slider, with a line from its center to the value |
| `LevelControl` | Name, box and slider of a setting that is 1 by default. The name resets it |
| `TextBox`, `NumberBox` | Boxes that Enter applies and Escape cancels |
| `PanelCheckBox` | Checkbox that is easy to see on the dark panels |
| `ToolPanel` | Column on the side of the window, for the tools or anything else |
| `UndoButtons` | Undo and redo buttons of an undo stack |
| `Theme` | Other colors, like `Theme.active`, and icons, like `Theme.icon("save")` |

A plugin combines them as it wants, with its own components and those of Qt. The components are made
for dark windows. Without `EditorWindow`, give the window a dark palette.

## Example

The `example` folder is a small Meshroom plugin that uses the library. It needs
[uv](https://docs.astral.sh/uv/). From the folder of the library, create its environment:

```
uv venv --python 3.11 example/venv
uv pip install --python example/venv -r pyproject.toml --group dev
```

- **In Meshroom:** add the `example` folder to the `MESHROOM_PLUGINS_PATH` environment variable, and
  start Meshroom. Add a `UiDemo` node and click one of its buttons.
- **Without Meshroom,** from the `example` folder. On Linux, use `venv/bin/python`.

  ```
  venv/Scripts/python -m demo.square
  ```

| Demo | What it shows |
|---|---|
| `demo.components` | Every component, in its different states |
| `demo.square` | Tools, settings and undo |
| `demo.layers` | A list with undo, and a slider that adds one undo step per drag |
| `demo.plainWindow` | A window of Qt with its own colors, which only uses some components |

## Tests

From the folder of the library, which must be named `mrUiLibrary`:

```
example/venv/Scripts/python -m pytest
```

They also check the QML files with `qmllint`.

## Licence

mrUiLibrary is released under the [Mozilla Public License 2.0](LICENSE).
