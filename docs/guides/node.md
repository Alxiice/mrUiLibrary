# Link with the node

The window runs in its own process, with the libraries of the plugin. A slow or broken editor never
blocks Meshroom. The library carries the data between the two.

```mermaid
flowchart LR
    node["Node, in Meshroom"] -->|"click: inputs and saved text"| editor["Editor, in its process"]
    editor -->|"save: new text"| node
```

Try it with an editor that changes the brightness of an image. Click **Edit**, move the slider, then
click **Save**. The boxes with a colored border are those that have just changed:

<session-drawing></session-drawing>

So the work is only in the editor until **Save** puts it in the node.

## Open the editor from a button

The node needs a button, and a `JsonParam` if the editor saves something:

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

| Argument of `openEditor` | |
|---|---|
| `module` | Python module to run, as in `python -m paintLib.editor` |
| `inputNames` | Attributes that the editor reads. Lists work, groups do not |
| `savedAttribute` | The `JsonParam` that keeps the work. Without it, the editor cannot save |
| `dataNames` | Attributes that keep the [images and files](files.md) of the editor |

A second click brings the window forward. It does not open another one.

!!! warning "Import the launcher in the function"

    Meshroom also loads the nodes where there is no Qt, such as on a farm. An import at the top of
    the file would break the node there.

## Read the node

Meshroom gives the name of its server as the first argument. Give it to a `Session`, which connects
and receives the node. The Qt application must already exist:

```python
app = QGuiApplication(sys.argv)
session = Session(*sys.argv[1:])

session.nodeLabel        # "Paint"
session.inputs["image"]  # Value of this input.
session.data             # Saved text. Empty for a new node.
```

Without a name, the session is empty and cannot save. This lets you run the editor alone.

Then let Meshroom bring the window forward:

```python
session.shown.connect(lambda: bringForward(engine.rootObjects()[0]))
```

## Save the work

Give the work to the session at the start, then at each undo step:

```python
session.startWork(stack.state, toJson)  # toJson turns a state into a JSON text.
stack.stepChanged.connect(lambda: session.setWork(stack.state))
```

`session.save()` then puts it in the node. It calls `toJson` in a thread, so a large work does not
freeze the window.

In the window, connect a button, and say what happens:

```qml
BarButton {
    text: "Save"
    shortcut: "Ctrl+S"
    onClicked: session.save()
}

SaveStatus { session: root.session }

UnsavedDialog {  // Asks before closing with unsaved changes.
    window: root
    isUnsaved: root.session.isUnsaved
}
```

!!! note "The project is not saved yet"

    The work is in the node, and the user must still save the project.

!!! note "Undo in Meshroom"

    Each save is one undo step in Meshroom. Undoing it brings back the work of the previous save,
    with its images. If the editor is open, its `BlockedDialog` opens, as for any
    [change of the node](#when-the-node-changes). The steps inside the window stay in the window.

!!! tip "Images and other large files"

    The text should stay under a few megabytes. For painted images, see
    [Save images and files](files.md).

## When the node changes

The user can change the node while the editor is open: rename it, change one of its `inputNames`, or
undo in Meshroom. The editor would then work on old data.

Add a `BlockedDialog`. It blocks the window and asks what to do:

```qml
BlockedDialog {
    window: root
    session: root.session
}
```

![The dialog that asks whether to save](../images/blocked.png)

- **Save** puts the work in the node, then opens the editor again with the new inputs.
- **Don't Save** only opens it again.
- If the user undoes the change in Meshroom, the dialog closes and the work continues.

If the node is deleted, the dialog says so. Undoing the deletion also closes it.
