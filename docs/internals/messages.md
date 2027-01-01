# Messages with Meshroom

`nodeLink/launcher.py`, in Meshroom, and `session.py`, in the editor, are the two ends of the link.
They exchange messages on a **local socket**: a link between two programs of the same computer. Only
the user who opened Meshroom can use it. `nodeLink/channel.py` sends and receives the messages, on
both sides.

1. The launcher opens a server with a unique name, and starts the editor with this name as its
   argument.
2. The editor connects to it.
3. The launcher sends the node, and the editor opens its window.

## A message

A message is a line of JSON, then its data, if it has some:

```
{"kind": "save", "size": 19, "reload": false}
{"brightness": 0.5}
```

- `kind` says what the message is.
- `size` says where the data ends. So the data can have any bytes.
- The other values depend on the kind.

| From Meshroom | Values | Data | Meaning |
|---|---|---|---|
| `node` | `label`, `inputs` | The saved text | The node. The editor waits for it to open |
| `saved` | | | The node has the work |
| `refused` | `reason` | | The save failed |
| `state` | `state` | | `changed`: the name, an input or the saved text is different. `deleted`: the node is no longer in the scene. `same`: it is back as it was |
| `show` | | | The user has clicked the button again: bring the window forward |

| From the editor | Values | Data | Meaning |
|---|---|---|---|
| `save` | `reload` | The text | Put the work in the node. With `reload`, then start the editor again |
| `reload` | | | Start the editor again, with the node as it is now |

!!! tip "An editor can use `print`"

    Its text does not go in the socket. The launcher copies it in the log of Meshroom, like the
    errors.

## A save

```mermaid
sequenceDiagram
    participant W as Window
    participant S as Session
    participant L as Launcher
    participant N as Node
    W->>S: save()
    Note over S: In a thread: turns the work<br>into a text
    S->>L: save, with the text
    Note over L: Checks the node
    L->>N: new text
    L->>S: saved
    S->>W: saved, isUnsaved is false
```

The launcher answers `refused` instead of `saved` if the node:

- is deleted, or has changed since the editor has opened
- is computing
- refuses the text, because it is not valid JSON

A save is one undo step in Meshroom, with the text of the node before and after it. Undoing it is
a [change of the node](#a-change-of-the-node) like any other.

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
    L->>S: state: changed
    Note over S: BlockedDialog opens
    alt Save
        S->>L: save, with reload
        L->>N: new text
        Note over L: Starts the editor again
    else Don't Save
        S->>L: reload
        Note over L: Starts the editor again
    else The user undoes the change
        L->>S: state: same
        Note over S: BlockedDialog closes
    end
```

"Starting again" stops the process and runs the editor again. It connects, and receives the node as
it is now.

## The end

| What happens | Result |
|---|---|
| The user closes the window | The launcher forgets the editor |
| The editor stops with an error | Meshroom shows the last lines of the error |
| Meshroom closes | The editor can no longer save, so its unsaved work is lost |
