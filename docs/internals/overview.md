# How the library works

This part is for those who change the library. To use it in a plugin, see
[Your first editor](../start/firstEditor.md).

## Two processes

Meshroom does not have the libraries of the plugin, so the editor is another process. The library
has a part on each side:

```mermaid
flowchart TB
    subgraph meshroom["Meshroom"]
        direction LR
        node["Node of the plugin"] <--> launcher["nodeLink/launcher.py"]
    end
    subgraph editor["Process of the editor"]
        direction LR
        session["session.py"] <--> backend["Backend of the plugin"] <--> qml["Window of the plugin"]
    end
    meshroom <-->|"messages on a local socket"| editor
```

- **In Meshroom,** `nodeLink` starts the editor, watches the node, and puts the work in it.
- **In the editor,** everything else. It never imports Meshroom, so a window also opens without it.

[Messages with Meshroom](messages.md) explains what goes between them.

## Inside the editor

Data goes around in one direction. The window never changes a value itself: it asks the backend, and
shows the result.

```mermaid
flowchart LR
    window["Window (QML)"] -->|"calls a slot"| backend["Backend (Python)"]
    backend -->|"add or preview"| stack["UndoStack"]
    stack -->|"stateChanged"| window
    stack -->|"stepChanged"| session["Session"]
```

The library does not know what the plugin edits. For `UndoStack` and `Session`, it is an object that
can be compared with `==`.

## The files

| File | Content |
|---|---|
| `qml/MrUiLibrary/` | The components. `qmldir` lists them for Qt |
| `window.py` | Opens a window, and tells Qt where the components are |
| `undoStack.py` | The undo stack, made with the `QUndoStack` of Qt |
| `session.py` | The link with the node, in the editor |
| `nodeLink/launcher.py` | The link with the editor, in Meshroom |
| `nodeLink/channel.py` | The messages between the two, for both sides |
| `nodeLink/jsonParam.py` | The attribute that keeps the work |
| `nodeLink/dataEmbedding.py` | The attribute that keeps files in the node |
| `backgroundTask.py` | A job in a thread, and its progress |
| `errorCatcher.py` | The errors of Python, for the window |
| `bookmarks.py` | The folders that the user keeps |
| `testing.py` | Fixtures for the tests of the plugins, and ours |
| `example/` | The plugin of the demos |

The root of the repository is the Python package: `pyproject.toml` says which files a plugin installs,
in a `mrUiLibrary` folder. The example, the tests and the documentation stay out.

## The rules

Plugins keep full control of their interface: they call the library, and it never runs them.

1. The plugin has its own `main()`, its own `Main.qml` and its own backend.
2. Every part works alone. A component never forces a plugin to use another one, such as
   `EditorWindow`.
3. Layouts take children, not descriptions, so that a plugin can put anything in them.
4. A component is here only if several plugins can use it. If one does not fit, the plugin writes
   its own, instead of adding options here.

## Why it is made this way

| Choice | Reason |
|---|---|
| A package in the `venv` of each plugin, not a Git submodule | Meshroom installs it with the plugin. The zips that GitHub makes leave the submodules out |
| The address of a zip, not the one of the Git repository | uv cannot read a repository that uses SHA-256 |
| `nodeLink` is imported from the package of the node | Otherwise, the plugins would share the first copy that Meshroom loads. Each one has its own version |
| The work is compared as an object, and only becomes a text at a save | Writing a large JSON at each change would freeze the window |
| The two processes use a local socket, not the standard input and output | A `print` of the plugin cannot mix with the messages |
| A message gives the size of its data | The data can have any bytes, so nothing goes through a temporary file |
| The files are in the node, not in a folder | They follow the project everywhere, even before its first save |
| The files are in their own attribute, not in the text | The text stays small, and it alone decides when Meshroom computes the node again |
| The files are named by their content | Meshroom only computes a node again when its text changes |
| The window has its own undo, and Meshroom only gets the saves | Each step would change the node, and Meshroom would keep a full copy of its text |
| The text and its files are in the same undo step of Meshroom | Otherwise, an undo could bring back a text without its files |
| The keys of undo belong to the window, not to the buttons | They work without the buttons. Qt ignores a key that two items use |
