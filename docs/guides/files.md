# Save images and files

The [text of the node](node.md#save-the-work) is enough for settings, shapes and layers. For painted
images and other files, the library keeps the files **in the node too**, in a second attribute:

| | Text | Files |
|---|---|---|
| **For** | Settings, shapes, layers, and the **names** of the files | Painted images |
| **Attribute** | `JsonParam` | `makeDataEmbedding`, which Meshroom does not show |
| **Example** | `{"image": "masks/c46d43bd2bcc.png", "opacity": 0.5}` | `{"c46d43bd2bcc.png": "iVBORw0KGgo..."}` |
| **A change computes the node again** | Yes | No |

Everything is in the `.mg` file. So the user can paint in a project that was never saved, and the
images follow the project when it is moved, sent, copied or imported.

## 1. Add the attribute

Give it a name, such as `masks`, and add it to the `dataNames` of `openEditor`:

```python
from pathlib import Path

from meshroom.core import desc

from .nodeLink.dataEmbedding import makeDataEmbedding, readData
from .nodeLink.jsonParam import JsonParam


class Paint(desc.Node):
    inputs = [
        desc.PushButtonParam(name="edit", label="Edit", description="Open the editor."),
        JsonParam(name="painting", label="Painting", description="Saved by the editor.",
                  value=""),
        makeDataEmbedding("masks"),
    ]
    outputs = [
        desc.File(name="output", label="Image", description="The painted image.",
                  value="{nodeCacheFolder}/painting.png"),
    ]

    def onEditClicked(self, node):
        from .nodeLink.launcher import openEditor
        openEditor(node, "paintLib.editor", savedAttribute="painting", dataNames=["masks"])
```

## 2. Write the files in the editor

`session.writeData` keeps a file for the node, and returns its name. Call it in the function that
you give to `startWork`:

```python
def toJson(painting):
    name = session.writeData("masks", toPng(painting.image), ".png")
    return json.dumps({"image": name, "opacity": painting.opacity})

session.startWork(stack.state, toJson)
```

`toPng` is yours: it returns the bytes of the file. The session calls `toJson` only when the user
saves, in a thread. So a large image does not freeze the window.

!!! warning "Put the whole name in the text"

    The node only keeps the files that its text names. A file whose name is not in the text, or is
    cut, is not saved.

The name comes from the content of the file. So another content gives another name, the text
changes, and Meshroom computes the node again.

??? question "With many images?"

    `toJson` encodes all of them at each save, even those that have not changed. Keep the names of
    those that you have already given:

    ```python
    fileNames = WeakKeyDictionary()  # Forgets the images that are no longer used.

    def writeImage(image):
        if image not in fileNames:
            fileNames[image] = session.writeData("masks", toPng(image.pixels), ".png")
        return fileNames[image]
    ```

    Here, `image` is an object of your own that is never modified, like the
    [states](undo.md#choose-a-state) of the undo stack.

## 3. Read them again

In the editor:

```python
if session.data:
    painting = json.loads(session.data)
    image = fromPng(session.readData(painting["image"]))
```

In the node:

```python
def processChunk(self, chunk):
    if chunk.node.painting.value:
        painting = json.loads(chunk.node.painting.value)
        png = readData(chunk.node, painting["image"])
    else:  # The user can compute before the first save.
        png = toPng(makeBlank())
    Path(chunk.node.output.value).write_bytes(png)
```

Both return the bytes of the file. `makeBlank` is yours, like `toPng`: it returns the image that the
editor shows for a new node.

With several attributes for files, read all the files of one before those of the next. The node only
remembers the last attribute that it has read, and reading a large one again is slow.

## Save only what changed

A file can be anything, not only an image. The undo steps of Meshroom share the files that did not
change, so small files make small steps:

- Write one file for each thing that changes alone, such as a mask or a stroke.
- The same content must always give the same bytes. So do not put a date in a file.
- Put the names of **all** the files in the text. The node does not look for names inside a file.

For example, the `PaintDemo` node saves an image, and the strokes painted on it since:

```json
{"image": "images/29c2a8af0d0a.png", "strokes": ["strokes/cc30e069d9eb.json"]}
```

A save then adds a file of about 1 KB for a new stroke, whatever the size of the image. The node
draws the strokes again when it computes, with the same code as the editor. After 20 strokes, the
image with its strokes becomes the new image: `MAX_STROKES`, in `example/demo/painting.py`, changes
this number.

!!! note "When is it worth it?"

    For large images, or to let the user edit the strokes later. A small image with few details can
    be as small as its strokes. And if the code that draws changes, the older paintings change too.

## What happens to the files

| The user | The files |
|---|---|
| Saves the project, in any folder | Are in the `.mg` file |
| Duplicates or pastes the node, or imports the project | Are in the new node too |
| Saves another image in the editor | The older file leaves the node. It is still in the older versions of the project |
| Undoes a stroke in the editor, then saves | The older file is back |
| Undoes a save in Meshroom | The older file is back too, with its text |
| Resets the text in Meshroom | Stay in the node, so that the user can undo it. They leave at the next save in the editor |

!!! note "Size of the project"

    The files take a third more space in the `.mg` than on the disk, and Meshroom saves the project
    before each computation. Thirty masks of 1.6 MB make a `.mg` of 64 MB, saved in about 0.4 s.

    The older files are only in the memory of Meshroom, for its undo. A save takes the memory of
    its new files, about 2 MB for one of these masks, until the project is closed.

The `PaintDemo` node of [the demos](../start/demos.md) is a complete example.
