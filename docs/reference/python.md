# Python

Everything here comes from `mrUiLibrary`, except
[what runs in Meshroom](#in-meshroom) and [the fixtures](../guides/testing.md#set-up).

## Windows

### openWindow

`openWindow(mainFile, **properties)`

Opens the window of a QML file, and returns its engine. The window is open while this engine exists.
The properties are given to the window. An error in the file raises a `RuntimeError`.

### createEngine

`createEngine()`

First step of `openWindow`. It returns an engine that finds
[the QML components](../start/installation.md#load-the-qml-components). Use the two steps to add
something to the engine between them, such as
[an image provider](../guides/recipes.md#show-an-image-made-in-python).

### loadWindow

`loadWindow(engine, mainFile, **properties)`

Second step of `openWindow`.

### bringForward

`bringForward(window)`

Shows a window above the others.

## Data

### UndoStack

`UndoStack(state)`

Keeps the successive states of what the window edits. Extends `QUndoStack`, so it also has `undo`,
`redo`, `canUndo` and `canRedo`. See [Undo and redo](../guides/undo.md).

| | |
|---|---|
| `state` | The current state |
| `add(state, name="Change")` | Makes this state the current one, with an undo step. The [history](../guides/undo.md#show-the-history) shows its name |
| `preview(state)` | Shows a state without an undo step |
| `cancelPreview()` | Shows the state before the preview |
| `stepNames` | Names of the steps, from `"Open the editor"`. The undone ones are in it |
| `currentStep` | Position of the current state in `stepNames`. `setIndex` goes to another one |
| `stateChanged` | Signal: show another state |
| `stepChanged` | Signal: the same, but not for a preview |

### Session

`Session(serverName=None)`

What the node gives to the editor, and the save. Without the name that Meshroom gives, it is empty
and cannot save. See
[Link with the node](../guides/node.md).

| | |
|---|---|
| `nodeLabel` | Name to show in the title |
| `inputs` | Value of each input, by name |
| `data` | Text saved in the node. Empty for a new node |
| `writeData(attributeName, content, extension)` | Keeps these bytes as a file for the node, and returns its name, such as `masks/3fa9c1….png`. See [Save images and files](../guides/files.md) |
| `readData(name)` | Returns the bytes of this file |
| `startWork(work, toText)` | Gives the first work, and the function that turns it into a JSON text |
| `setWork(work)` | Gives the work after each change. It is fast |
| `save()` | Sends the work to the node. Does nothing during another save |
| `reload()` | Opens the editor again with the node as it is now, without saving |
| `shown` | Signal: Meshroom asks for the window |
| `saved` | Signal: the node has the work |

For QML, it also has these properties:

| | |
|---|---|
| `isUnsaved` | `true` if the work is not the one in the node, or if the node is new |
| `isSaving` | `true` during a save |
| `saveError` | Why the last save failed, or an empty text |
| `nodeState` | `"same"`, `"changed"` or `"deleted"` |

### Bookmarks

`Bookmarks(toolName)`

Bookmarks and last folder of the user, for a [`PathButton`](components.md#pathbutton). They are
saved in the settings of the user, separately for each tool.

## Background and errors

### BackgroundTask

`BackgroundTask()`

Does one job at a time in a thread. See [Work in the background](../guides/background.md).

| | |
|---|---|
| `run(job, onDone)` | Calls `job(report)` in the thread, then `onDone(result)` in the window |
| `isRunning` | `true` during a job |
| `progress`, `text` | What the job has given to `report(progress, text)`. The progress goes from 0 to 1 |
| `changed` | Signal, when one of these three changes |

### ErrorCatcher

`ErrorCatcher()`

Keeps the last error that no code has handled, also in a thread. Create only one.

| | |
|---|---|
| `message` | The error, or an empty text |
| `clear()` | Forgets it |

## In Meshroom

The nodes import these from their own package, as `.nodeLink`.
[Step 3 of the installation](../start/installation.md#steps) makes this possible.

### openEditor

`openEditor(node, module, inputNames=(), savedAttribute=None, dataNames=())`, in `nodeLink.launcher`

Opens the editor of a node, or brings it forward. See
[its arguments](../guides/node.md#open-the-editor-from-a-button).

### JsonParam

`JsonParam(name, label, description, value, ...)`, in `nodeLink.jsonParam`

Attribute for a JSON text that only an editor writes. It refuses a text that is not valid JSON. It
has the arguments of the `StringParam` of Meshroom.

### makeDataEmbedding

`makeDataEmbedding(name)`, in `nodeLink.dataEmbedding`

Returns the attribute that keeps the files of an editor in the node. Meshroom does not show it, and
it does not make the node compute again. See [Save images and files](../guides/files.md).

### readData

`readData(node, name)`, in `nodeLink.dataEmbedding`

Returns the bytes of a file of the node, from the name that is in its text.
