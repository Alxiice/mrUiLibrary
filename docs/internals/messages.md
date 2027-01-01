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
{"kind": "file", "size": 1024, "name": "masks/3fa9c1.png"}
<1024 bytes>
```

- `kind` says what the message is.
- `size` says where the data ends. So the data can be an image, with any bytes.
- The other values depend on the kind.

| From Meshroom | Values | Data | Meaning |
|---|---|---|---|
| `file` | `name` | Its content | A file of the node |
| `node` | `label`, `inputs`, `dataNames` | The saved text | The node. It comes after its files, and the editor can open |
| `saved` | | | The node has the work |
| `refused` | `reason` | | The save failed |
| `state` | `state` | | `changed`: the name, an input or the saved text is different. `deleted`: the node is no longer in the scene. `same`: it is back as it was |
| `show` | | | The user has clicked the button again: bring the window forward |

| From the editor | Values | Data | Meaning |
|---|---|---|---|
| `file` | `name` | Its content | A new file, for the next save |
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
    Note over S: In a thread: turns the work<br>into a text and files
    S->>L: file, for each new file
    S->>L: save, with the text
    Note over L: Checks the node
    L->>N: new text, with its files
    L->>S: saved
    S->>W: saved, isUnsaved is false
```

The launcher answers `refused` instead of `saved` if the node:

- is deleted, or has changed since the editor has opened
- is computing
- refuses the text, because it is not valid JSON

A save is one undo step in Meshroom, with the text and the files of the node before and after it.
Undoing it is a [change of the node](#a-change-of-the-node) like any other.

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

## The files of the node

Each [file of the node](../guides/files.md) is sent only once:

1. When the editor connects, it receives the files that the node has.
2. Before a save, it sends the new ones.
3. The launcher keeps them all while the editor is open. It puts in the node those that the new
   text names, together with this text.

So undoing a stroke then saving works, without sending its file again. In the node, the older files
are removed.

The undo steps of Meshroom keep the older files in memory. They share the files that did not change,
so that a node with many images does not take the memory of all of them at each save.

## The end

| What happens | Result |
|---|---|
| The user closes the window | The launcher forgets the editor |
| The editor stops with an error | Meshroom shows the last lines of the error |
| Meshroom closes | The editor can no longer save, so its unsaved work is lost |
