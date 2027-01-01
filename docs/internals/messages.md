# Messages with Meshroom

`nodeLink/launcher.py`, in Meshroom, and `session.py`, in the editor, are the two ends of the link.

- A **session file** holds the data: the name and the inputs of the node, and the saved text. It is
  in a temporary folder, deleted when the editor closes.
- **Messages** say what to do with it. Each one is a line of text, on the standard input and output
  of the editor.

| From the editor | Meaning |
|---|---|
| `saved` | The work is in the file. Put it in the node |
| `reload` | Start the editor again, with the node as it is now |
| `savedForReload` | Both: put the work in the node, then start again |

| From Meshroom | Meaning |
|---|---|
| `ok` | The node has the work |
| `refused: <reason>` | The save failed |
| `show` | The user has clicked the button again: bring the window forward |
| `changed` | The name, an input or the saved text of the node is different |
| `deleted` | The node is no longer in the scene |
| `same` | The node is back as it was |

!!! warning "Do not use `print` in an editor"

    Its text would mix with the messages. Use `logging`, which writes in the error output: the
    launcher copies it in the log of Meshroom.

## A save

```mermaid
sequenceDiagram
    participant W as Window
    participant S as Session
    participant L as Launcher
    participant N as Node
    W->>S: save()
    Note over S: In a thread: turns the work<br>into a text, in the file
    S->>L: saved
    Note over L: Checks the node,<br>and reads the file
    L->>N: new text
    L->>S: ok
    S->>W: saved, isUnsaved is false
```

The launcher answers `refused` instead of `ok` if the node:

- is deleted, or has changed since the editor has opened
- is computing
- refuses the text, because it is not valid JSON

Meshroom gets no undo step for a save. The launcher only marks the project as modified.

## A change of the node

The launcher reads the node twice per second, and compares it with what the editor received. No
signal of Meshroom covers every case: a new link, a deleted node, an undo, another scene.

```mermaid
sequenceDiagram
    actor U as User
    participant N as Node
    participant L as Launcher
    participant S as Session
    U->>N: changes an input
    L->>N: reads it
    L->>S: changed
    Note over S: BlockedDialog opens
    alt Save
        S->>L: savedForReload
        L->>N: new text
        Note over L: Starts the editor again
    else Don't Save
        S->>L: reload
        Note over L: Starts the editor again
    else The user undoes the change
        L->>S: same
        Note over S: BlockedDialog closes
    end
```

"Starting again" stops the process, writes a new session file, and runs the editor on it.

## The end

| What happens | Result |
|---|---|
| The user closes the window | The launcher forgets the editor, and deletes its folder |
| The editor stops with an error | Meshroom shows the last lines of the error |
| Meshroom closes | The editor can no longer save, so its unsaved work is lost |
