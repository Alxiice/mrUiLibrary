# mrUiLibrary

Tools and components to build the windows of [Meshroom](https://github.com/alicevision/Meshroom)
plugins, in QML and Python.

A plugin with its own editor needs a window, an undo stack, and controls that look like Meshroom.
mrUiLibrary provides them, so that each plugin only writes what is specific to it.

**Status:** in development. The library has a window, an undo stack, components, and the link between
the window and its node in Meshroom.

## Add it to a plugin

The library is a git submodule, at the root of the plugin. The plugin's repository must use SHA-256,
like this one.

```
git submodule add https://github.com/Alxiice/mrUiLibrary.git mrUiLibrary
```

The folder must keep the name `mrUiLibrary`, which Python uses to import it. Add
`PySide6-Essentials>=6.10` to the dependencies of the plugin.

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
never modified, like a frozen dataclass. States are compared with `==`, so put NumPy arrays in a
dataclass with `eq=False`.

```python
stack = UndoStack(Paint(color="red"))
stack.add(Paint(color="blue"))
stack.undo()
stack.state  # Paint(color="red")
```

During a drag, `preview` shows a state without an undo step. Then `add` makes one step for the whole
drag:

```python
stack.preview(Paint(color="green"))  # For each move of the mouse.
stack.add(Paint(color="green"))      # When the button is released.
```

`cancelPreview` shows the state before the preview again, for example when a dialog is canceled.

Give it to the window with `undoStack: backend.undoStack`, and the keys work. The stack belongs to
this window: undoing here changes neither the other windows nor Meshroom. `example/demo/square.py`
shows a complete case.

| Python | Use |
|---|---|
| `openWindow` | Opens the window of a QML file |
| `createEngine`, `loadWindow` | The two steps of `openWindow`, to add an image provider or anything else to the Qt engine between them |
| `Session` | What the node gives to the editor, and the save |
| `BackgroundTask` | Does a long work in a thread, such as loading textures, while the window stays usable |
| `ErrorCatcher` | Keeps the last error of Python, for an `ErrorDialog`. It also sees those of threads |
| `Bookmarks` | Saves the bookmarks and the last folder of the user, for a `PathButton` |
| `bringForward` | Shows a window above the others |
| `UndoStack` | Undo and redo. Its `stateChanged` signal says when to show another state, and `stepChanged` ignores the previews of a drag |

| QML | Use |
|---|---|
| `EditorWindow` | Window with the colors of Meshroom. F11 fills the screen, Ctrl+Z and Ctrl+Shift+Z undo and redo |
| `Bar` | Bar at the top or at the bottom of the window |
| `StatusBar` | Thin bar at the bottom, with a text that says how to use the mouse and the keys |
| `BarGroup` | Dark frame around the buttons that belong together |
| `BarButton` | Button with a text, an icon or both, a tooltip and a shortcut |
| `BarSlider` | Slider, with a line from its center to the value. `origin` starts the line somewhere else. A double click asks for the default value. While `isHeld` is true, `onMoved` must put the value back, as in the demo |
| `LevelControl` | Name, box and slider of a setting that is 1 by default. A click on the name, or a double click on the slider, resets it |
| `SettingRow` | Name, slider and box of a setting, with any range. A drag shows its changes, then makes one undo step. It is reset like a `LevelControl` |
| `ColorField` | Color of a setting. It opens the color dialog of Qt, and shows the colors that are tried |
| `TextBox`, `NumberBox` | Boxes that Enter applies and Escape cancels |
| `PanelCheckBox` | Checkbox that is easy to see on the dark panels |
| `PanelTitle` | Title of a section in a panel, with buttons on its right |
| `ReorderList`, `ReorderRow` | List whose rows are moved by dragging them, for layers or shapes. The rows slide to make room, and show the selected one |
| `ImageView` | View of an image, with zoom, pan and the pixel under the mouse. Its children use the pixels of the image as coordinates |
| `ToolPanel` | Column on the side of the window, for the tools or anything else |
| `UndoButtons` | Undo and redo buttons of an undo stack |
| `TaskProgress` | Text and progress of a `BackgroundTask` |
| `LoadingCover` | Blocks a panel while something loads in it, and keeps the rest of the window usable |
| `LoadingIndicator` | Animation of the Meshroom logo, or of another shader |
| `SaveStatus` | Says whether the node has the current data |
| `PathButton` | Button that opens the file dialog of the system, next to a menu with the bookmarks of the user for this tool |
| `AlertDialog` | Information, warning or error, with a title, a description, and a long description that scrolls. The three dialogs below are made with it |
| `UnsavedDialog` | Asks before closing a window with unsaved changes |
| `BlockedDialog` | Blocks the window when the name, the inputs or the saved data of its node change. It asks whether to save the work, then the window reloads |
| `ErrorDialog` | Shows the errors of Python, which only the console would show |
| `Theme` | Other colors, like `Theme.active`, and icons, like `Theme.getIcon("save")` |

A plugin combines them as it wants, with its own components and those of Qt. The components are made
for dark windows. Without `EditorWindow`, give the window a dark palette.

## Colors

The colors are those of Meshroom. A plugin can change them in its window:

```qml
EditorWindow {
    palette.highlight: "#e08a3c"  // Sliders, and the controls of Qt.
    palette.disabled.highlight: "#505050"  // Otherwise, the line above also changes this one.
    Component.onCompleted: {
        Theme.active = "#b5651d"  // Buttons that are on, and checkboxes.
        Theme.control = "#54463c"
        Theme.controlHovered = "#65554a"
        Theme.controlPressed = "#2a221d"
    }
}
```

## Choose a file or a folder

A `PathButton` opens the dialog of the system. Its menu has the bookmarks of the user, which are
kept by a `Bookmarks` in Python. The name of the tool says where to save them:

```python
self._bookmarks = Bookmarks("paint")  # mrPlugins/paint.ini, in the settings folder of the user.
```

```qml
PathButton {
    text: "Choose an image"
    bookmarks: backend.bookmarks
    extensions: ["png", "exr"]  // Or `choosesFolder: true`.
    onChosen: path => backend.loadImage(path)
}
```

## Work in the background

A long work in a slot freezes the window. A `BackgroundTask` does it in a thread, then gives the
result back:

```python
def load(report):  # In the thread: it does not touch the window or the backend.
    textures = []
    for index, path in enumerate(paths):
        report(index / len(paths), f"Loading textures ({index + 1} of {len(paths)})")
        textures.append(readImage(path))
    return textures

self._task.run(load, self._showTextures)  # _showTextures receives the list, and can use the window.
```

`TaskProgress { task: backend.task }` shows the progress. A task does one work at a time: check its
`isRunning` before `run`, or disable the button. Python only runs one thread at a time: the
window stays smooth if most of the time is spent in libraries such as NumPy, OpenImageIO or Qt.

To block a panel while its data loads, put a `LoadingCover` at the end of this panel:

```qml
LoadingCover {
    running: backend.task.isRunning
    text: backend.task.text
    shader: Qt.resolvedUrl("shaders/myIndicator.frag.qsb")  // Optional: another animation.
}
```

It cannot go directly in a `ColumnLayout` or another layout: put both in a `Pane`. In a `ToolPanel`,
set its parent: `ToolPanel { id: tools; LoadingCover { parent: tools; running: ... } }`.

The demo has a short example, [ring.frag](example/demo/shaders/ring.frag), which says how to compile
it. The compiler, `pyside6-qsb`, needs the `PySide6-Addons` package.

## Open the window from a node

The window runs in its own process, with the libraries of the plugin. First, the `__init__.py` next
to the node gives it access to the library:

```python
from pathlib import Path

__path__.append(str(Path(__file__).parents[2] / "mrUiLibrary"))
```

Then the node has a button, and an attribute that keeps the work:

```python
from meshroom.core import desc

from .nodeLink.jsonParam import JsonParam


class Paint(desc.Node):
    inputs = [
        desc.File(name="image", label="Image", description="Image to paint.", value=""),
        desc.PushButtonParam(name="edit", label="Edit", description="Open the editor."),
        JsonParam(name="strokes", label="Strokes", description="Saved by the editor.", value=""),
    ]

    def onEditClicked(self, node):
        from .nodeLink.launcher import openEditor  # It needs Qt, which a farm does not have.
        openEditor(node, "paintLib.editor", inputNames=["image"], savedAttribute="strokes")
```

`openEditor` runs `python -m paintLib.editor <session file>`. This module opens the window as it
wants:

```python
app = QGuiApplication(sys.argv)
session = Session(sys.argv[1])  # session.inputs["image"], and session.data: the saved text.
engine = openWindow(mainFile, session=session)
session.shown.connect(lambda: bringForward(engine.rootObjects()[0]))
session.listen()
app.exec()
```

Give the work to the session at the start, then at each undo step:

```python
session.startWork(stack.state, toJson)  # toJson turns a state into a JSON text.
stack.stepChanged.connect(lambda: session.setWork(stack.state))  # Not at each move of a drag.
```

`session.isUnsaved` compares the work with the one in the node, and `session.save()` puts it there.
Then `session.saved` tells that the node has it. A save does nothing while another one runs. It calls
`toJson` in a thread, to keep the window smooth. The project is then modified, but Meshroom gets no
undo step, because the window has its own.

The window is attached to the name of the node, to the inputs given to `openEditor` and to the saved
data. When one of them changes in Meshroom, `session.nodeState` becomes `changed`, and a
`BlockedDialog` asks whether to save the work in the node. Then Meshroom starts the window again, with
the node as it is now. If the change is undone first, the dialog closes and the work continues.

`example/demo/layers.py` shows a complete case, with the dialogs.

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
| `demo.layers` | An image editor saved in the node: zoom, layers to drag, undo, dialogs, and a work in the background |
| `demo.plainWindow` | A window of Qt with its own colors, which only uses some components |

## Tests

From the folder of the library, which must be named `mrUiLibrary`:

```
example/venv/Scripts/python -m pytest
```

They also check the QML files with `qmllint`. The tests of the node need Meshroom: set the
`MESHROOM_INSTALL_DIR` environment variable to the folder of an installed one. Without it, they are
skipped.

A plugin can use the same fixtures in its own tests: see `testing.py`.

## Type checking

[Pyright](https://github.com/microsoft/pyright), which is also in VS Code's Pylance, checks the
types of the library, and finds the imports and the variables that nothing uses. It does not check
the example and the tests. It is installed with the tools of the tests:

```
example/venv/Scripts/python -m pyright
```

## Licence

mrUiLibrary is released under the [Mozilla Public License 2.0](LICENSE).
