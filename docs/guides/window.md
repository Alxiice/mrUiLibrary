# Window and colors

## Open a window

Describe the window in a QML file, from an `EditorWindow`. It has the colors of Meshroom, and
++f11++ fills the screen.

```qml title="Main.qml"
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

Then open it from Python. The arguments after the file are the properties of the window:

```python
app = QGuiApplication(sys.argv)
engine = openWindow("Main.qml", nodeLabel="Paint_1")
app.exec()
```

`openWindow` also tells Qt where the components are, so `import MrUiLibrary` needs no other setup.
With your own engine, or in a code editor, see
[Load the QML components](../start/installation.md#load-the-qml-components).

!!! warning "Keep `engine` in a variable"

    The window closes when this object is deleted.

## Place the parts

Most editors use the same places. Nothing is mandatory: you can put anything anywhere, including the
controls of Qt.

![The parts of a window](../images/square.png)

| Place | Use |
|---|---|
| `header: Bar { }` | Undo, settings of the view, save |
| `ToolPanel` | Tools, on a side |
| Center | What the user edits, often in an `ImageView` |
| `Pane` or `SplitView` | Settings of what is selected |
| `footer: StatusBar { }` | State, and how to use the mouse |

See [all the components](../reference/components.md).

## Change the colors

The controls take their colors from two places:

- **`palette`,** from Qt: the backgrounds, the texts and the sliders.
- **`Theme`,** from the library: the buttons, the checkboxes, the lists and the titles.

Change both in the window of your plugin:

```qml
EditorWindow {
    palette.highlight: "#e08a3c"
    palette.disabled.highlight: "#505050"  // Otherwise, the line above also changes this one.

    Component.onCompleted: {
        Theme.active = "#b5651d"
        Theme.control = "#54463c"
        Theme.controlHovered = "#65554a"
        Theme.controlPressed = "#2a221d"
    }
}
```

The reference has [the list of the colors of `Theme`](../reference/components.md#theme).

## Use your own window

The components also work in an `ApplicationWindow` of Qt. They are made for dark windows, so give it
a dark palette.

![A window of Qt with its own colors](../images/plainWindow.png)

`PlainWindow.qml`, in [the demos](../start/demos.md), shows how.
