# Try the demos

The `example` folder of the library is a small Meshroom plugin. Its windows show the components, and
its code is a good place to copy from.

![The Layers demo](../images/layers.png)

## Install

```
git clone https://github.com/Alxiice/mrUiLibrary.git
cd mrUiLibrary
uv venv --python 3.11 example/venv
uv pip install --python example/venv -r pyproject.toml
```

Keep the name `mrUiLibrary` for the folder.

## Open a demo

**Without Meshroom,** from the `example` folder:

=== "Windows"

    ```
    cd example
    venv/Scripts/python -m demo.layers
    ```

=== "Linux"

    ```
    cd example
    venv/bin/python -m demo.layers
    ```

**In Meshroom,** add the `example` folder to the `MESHROOM_PLUGINS_PATH` environment variable, and
start Meshroom. Add a `UiDemo` node, and click one of its buttons. `demo.paint` has its own node,
`PaintDemo`.

## The demos

| Demo | What it shows |
|---|---|
| `demo.components` | Every component, in its different states |
| `demo.square` | Tools, settings and undo |
| `demo.layers` | An image editor saved in its node: zoom, layers to drag, undo with its history, dialogs, and a job in the background |
| `demo.paint` | A painting, which keeps only its new strokes [in its node](../guides/files.md#save-only-what-changed) |
| `demo.plainWindow` | A window of Qt with its own colors, which only uses some components |
