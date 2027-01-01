# Undo and redo

An `UndoStack` keeps the successive **states** of what the window edits. Undoing shows the state
before.

```python
stack = UndoStack(Paint(color="red"))
stack.add(Paint(color="blue"))
stack.undo()
stack.state  # Paint(color="red")
```

## Choose a state

A state is any object that is **never modified**, like a tuple or a frozen dataclass. To change
something, make a new state from the current one:

```python
@dataclass(frozen=True)
class Paint:
    color: str
    width: float = 10

stack.add(replace(stack.state, width=20))
```

??? question "With NumPy arrays?"

    States are compared with `==`, which arrays do not support. Put each array in a dataclass with
    `eq=False`. Two of them are then equal only if they are the same object.

## Connect it to the window

Give the stack to the window, and the keys work: ++ctrl+z++ and ++ctrl+shift+z++.

```qml
EditorWindow {
    undoStack: backend.undoStack
}
```

`UndoButtons` adds the buttons. The stack belongs to this window: undoing here changes neither the
other windows nor Meshroom.

## Show a drag as it happens

During a drag, the window must show each move, but the user wants only **one** step to undo. Use
`preview` for the moves, and `add` at the end:

```python
stack.preview(Paint(color="green"))  # For each move of the mouse.
stack.add(Paint(color="green"))      # When the button is released.
```

`cancelPreview` goes back to the state before the drag.

`SettingRow` and `ColorField` have the signals for it:

```qml
SettingRow {
    name: "Width"
    value: backend.width
    to: 100
    onPreviewed: value => backend.previewWidth(value)  // Calls preview.
    onEdited: value => backend.setWidth(value)         // Calls add.
}
```

## Follow the changes

The stack has two signals:

| | `stateChanged` | `stepChanged` |
|---|---|---|
| **Use it to** | Update the window | Give the work to the [session](node.md#save-the-work) |
| `add` | Yes | Yes |
| `undo`, `redo` | Yes | Yes |
| `preview`, `cancelPreview` | Yes | No |

Adding a state that is equal to the last step makes no new step: only `stateChanged` is emitted.
