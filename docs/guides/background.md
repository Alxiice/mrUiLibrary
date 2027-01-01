# Work in the background

A long job in a slot freezes the window. A `BackgroundTask` does it in a thread, then gives the
result back.

```python
class Backend(QObject):
    def __init__(self):
        super().__init__()
        self._task = BackgroundTask()

    @Slot()
    def loadTextures(self):
        self._task.run(self._readTextures, self._showTextures)

    def _readTextures(self, report):
        """In the thread: do not touch the window or the backend."""
        textures = []
        for index, path in enumerate(PATHS):
            report(index / len(PATHS), f"Loading textures ({index + 1} of {len(PATHS)})")
            textures.append(readImage(path))
        return textures

    def _showTextures(self, textures):
        """In the window again, with the result."""
        self._textures = textures
        self.texturesChanged.emit()

    task = Property(QObject, lambda self: self._task, constant=True)
```

A task does one job at a time, and `run` raises an error during another one. Disable the button
meanwhile:

```qml
BarButton {
    text: "Load"
    enabled: !backend.task.isRunning
    onClicked: backend.loadTextures()
}
```

??? question "The window is still slow"

    Python only runs one thread at a time. The window stays smooth if the job spends most of its
    time in libraries such as NumPy, OpenImageIO or Qt. A long loop in Python still slows it down.

## Show the progress

![A text and a progress line](../images/components/TaskProgress.png){ width="244" }

```qml
TaskProgress { task: backend.task }
```

It is only visible while the task runs.

## Block a panel

To keep the user away from a panel while its data loads, put a `LoadingCover` at the end of this
panel. The rest of the window stays usable.

```qml
Pane {
    ColumnLayout {
        // The settings.
    }

    LoadingCover {
        running: backend.task.isRunning
        text: backend.task.text
    }
}
```

!!! warning "Not directly in a layout"

    The cover fills its parent, which cannot be a `Column` or a `ColumnLayout`. Put both in a
    `Pane`, as above. In a `ToolPanel`, set its parent:

    ```qml
    ToolPanel {
        id: tools

        LoadingCover {
            parent: tools
            running: backend.task.isRunning
        }
    }
    ```

## Show the errors

Python writes its errors in the console, where the user does not see them. An `ErrorCatcher` keeps
the last one, also from a thread, and an `ErrorDialog` shows it:

```python
engine = openWindow(mainFile, backend=Backend(), errors=ErrorCatcher())
```

```qml
ErrorDialog { errors: root.errors }
```

After an error in a job, the task stops and its second function is not called.

## Use your own animation

`LoadingCover` and `LoadingIndicator` show the cube of Meshroom. To draw something else, write a
fragment shader, like
[`ring.frag`](https://github.com/Alxiice/mrUiLibrary/blob/main/example/demo/shaders/ring.frag) in the
demos. Compile it with `pyside6-qsb`, from the `PySide6-Addons` package:

```
pyside6-qsb --glsl "120,150" --hlsl 50 --msl 12 -o ring.frag.qsb ring.frag
```

Then give its address to the cover:

```qml
LoadingCover {
    running: backend.task.isRunning
    shader: Qt.resolvedUrl("shaders/ring.frag.qsb")
}
```
