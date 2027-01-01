# Your first editor

You will make a small plugin: a node with an **Edit** button, which opens a window to change a disc.
The disc is saved in the node.

![A window with a disc, its size and its color](../images/firstEditor.png)

It needs four files:

```
mrDisc/
  meshroom/mrDisc/
    __init__.py
    DrawDisc.py      the node
  discLib/
    editor.py        the data and the actions
    Main.qml         the window
  mrUiLibrary/       the library
  pyproject.toml
  venv/
```

Start with a new folder named `mrDisc`, and [add the library to it](installation.md). Its
`__init__.py` is the one of step 4.

## 1. The node

The node has a button, and an attribute that keeps the disc as a text:

```python title="meshroom/mrDisc/DrawDisc.py"
__version__ = "1.0"

from meshroom.core import desc

from .nodeLink.jsonParam import JsonParam


class DrawDisc(desc.InitNode):
    """Keep a disc, drawn in an editor."""

    category = "Other"

    inputs = [
        desc.PushButtonParam(name="edit", label="Edit", description="Open the editor."),
        JsonParam(name="disc", label="Disc", description="Saved by the editor.", value="",
                  advanced=True),
    ]

    def onEditClicked(self, node):
        from .nodeLink.launcher import openEditor  # It needs Qt, which a farm does not have.
        openEditor(node, "discLib.editor", savedAttribute="disc")
```

Meshroom calls `onEditClicked` because the button is named `edit`. Then `openEditor` runs
`python -m discLib.editor` in another process.

## 2. The data and the actions

`Disc` is what the window edits. It is never modified: each change makes a new one, which the undo
stack keeps.

```python title="discLib/editor.py"
"""Editor of a disc."""
import json
import sys
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot
from PySide6.QtGui import QGuiApplication

from mrUiLibrary import Session, UndoStack, bringForward, openWindow

MAIN_FILE = Path(__file__).with_name("Main.qml")


@dataclass(frozen=True)
class Disc:
    size: float = 200
    color: str = "#2a82da"


def toJson(disc):
    return json.dumps(asdict(disc))


class Backend(QObject):
    """Gives the disc to the window, and keeps each change in the undo stack."""

    discChanged = Signal()

    def __init__(self, session):
        super().__init__()
        disc = Disc(**json.loads(session.data)) if session.data else Disc()
        self._undoStack = UndoStack(disc)
        self._undoStack.stateChanged.connect(self.discChanged)
        # The session compares the disc with the one in the node, and saves it.
        session.startWork(disc, toJson)
        self._undoStack.stepChanged.connect(lambda: session.setWork(self._undoStack.state))

    @Slot(float)
    def previewSize(self, size):
        """Show a size during a drag, without an undo step."""
        self._undoStack.preview(replace(self._undoStack.state, size=size))

    @Slot(float)
    def setSize(self, size):
        self._undoStack.add(replace(self._undoStack.state, size=size))

    @Slot(str)
    def previewColor(self, color):
        self._undoStack.preview(replace(self._undoStack.state, color=color))

    @Slot(str)
    def setColor(self, color):
        self._undoStack.add(replace(self._undoStack.state, color=color))

    undoStack = Property(QObject, lambda self: self._undoStack, constant=True)
    size = Property(float, lambda self: self._undoStack.state.size, notify=discChanged)
    color = Property(str, lambda self: self._undoStack.state.color, notify=discChanged)


def main():
    app = QGuiApplication(sys.argv)
    session = Session(*sys.argv[1:])  # Meshroom gives a session file.
    engine = openWindow(MAIN_FILE, nodeLabel=session.nodeLabel, session=session,
                        backend=Backend(session))
    session.shown.connect(lambda: bringForward(engine.rootObjects()[0]))
    session.listen()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
```

## 3. The window

The window shows the values of `backend`, and calls its functions. It never changes a value itself.

```qml title="discLib/Main.qml"
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import MrUiLibrary

EditorWindow {
    id: root

    required property string nodeLabel
    required property var session
    required property var backend

    title: `${nodeLabel} - Disc`
    undoStack: backend.undoStack
    width: 800
    height: 480

    header: Bar {
        RowLayout {
            anchors.fill: parent
            spacing: 8

            UndoButtons {
                undoStack: root.backend.undoStack
            }

            SaveStatus {
                session: root.session
                horizontalAlignment: Text.AlignRight
                Layout.fillWidth: true
            }

            BarButton {
                text: "Save"
                icon.source: Theme.getIcon("save")
                description: "Put the disc in the node"
                shortcut: "Ctrl+S"
                onClicked: root.session.save()
            }
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            color: "#16181a"
            clip: true
            Layout.fillWidth: true
            Layout.fillHeight: true

            Rectangle {
                anchors.centerIn: parent
                width: root.backend.size
                height: width
                radius: width / 2
                color: root.backend.color
            }
        }

        Pane {
            Layout.preferredWidth: 280
            Layout.fillHeight: true

            Column {
                width: parent.width
                spacing: 8

                SettingRow {
                    width: parent.width
                    name: "Size"
                    from: 20
                    to: 400
                    defaultValue: 200
                    decimals: 0
                    value: root.backend.size
                    onPreviewed: value => root.backend.previewSize(value)
                    onEdited: value => root.backend.setSize(value)
                }

                ColorField {
                    value: root.backend.color
                    onPreviewed: value => root.backend.previewColor(value)
                    onEdited: value => root.backend.setColor(value)
                    onPreviewCanceled: root.backend.undoStack.cancelPreview()
                }
            }
        }
    }

    UnsavedDialog {
        window: root
        isUnsaved: root.session.isUnsaved
    }

    BlockedDialog {
        window: root
        session: root.session
    }
}
```

## 4. Try it

**Without Meshroom,** from the `mrDisc` folder. This is the fastest way to work on a window, but it
cannot save.

=== "Windows"

    ```
    venv/Scripts/python -m discLib.editor
    ```

=== "Linux"

    ```
    venv/bin/python -m discLib.editor
    ```

**In Meshroom,** add the `mrDisc` folder to the `MESHROOM_PLUGINS_PATH` environment variable, and
start Meshroom. Add a `DrawDisc` node, and click **Edit**.

Then check what you got:

- Drag the size. The disc follows, and one ++ctrl+z++ undoes the whole drag.
- Click **Size** to go back to 200.
- Save, close the window, and open it again. The disc is the same.
- Change the disc, and close the window. It asks what to do.

## Next

- [Undo and redo](../guides/undo.md) explains previews and steps.
- [Link with the node](../guides/node.md) gives the inputs of the node to the editor.
- [QML components](../reference/components.md) shows everything that you can put in a window.
