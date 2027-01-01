# Add a component

First, check [the rules](overview.md#the-rules): a component must be useful to several plugins, and
work alone.

## Steps

1. Write `qml/MrUiLibrary/MyComponent.qml`. Start with a comment that says what it does.
2. Add it to `qml/MrUiLibrary/qmldir`:

    ```
    MyComponent 1.0 MyComponent.qml
    ```

3. Add an example in `example/demo/Components.qml`, with its different states.
4. Test it in `tests/`, with the mouse and the keyboard.
5. Describe it in `docs/reference/components.md`. A test fails if you forget it.
6. Add its name to `COMPONENTS` in `tools/pictures/makePictures.py`, to
   [make its picture](development.md#pictures).

## Habits

**The value stays in the backend.** The component shows `value`, and tells what the user wants with a
signal. If it set its own property, the binding of the plugin would break.

```qml
NumberBox {
    value: backend.size                      // From the backend.
    onEntered: value => backend.setSize(value)  // To the backend.
}
```

**A drag uses two signals:** `previewed` for each move, and `edited` once at the end. They match
`preview` and `add` of the undo stack.

**Colors** come from `palette` if Qt has the right one, and from `Theme` otherwise. Never write one
in a component that a plugin could want to change.

**The keyboard** goes back to the shortcuts after a click. Give `focusPolicy: Qt.ClickFocus` to the
controls and the panels, so that the text boxes lose it.

**Names for the tests:** give an `objectName` to the parts that a test must find.
