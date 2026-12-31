"""Link between an editor and its node in Meshroom.

A session file holds the inputs of the node and the data of the editor. Standard input and output
carry short messages, one per line:

- editor to Meshroom: `saved` when the data is in the file, `reload` to start again with the node as
  it is now, and `savedForReload` to do both.
- Meshroom to editor: `ok` or `refused: reason` after a save, `show` to bring the window forward.
  `changed` when the name, an input or the saved data of the node changes, `deleted` when the node
  is no longer in the scene, and `same` when it is back as it was.

The other side of the link is nodeLink/launcher.py.
"""
import json
import os
import sys
from collections.abc import Callable
from pathlib import Path
from threading import Thread
from typing import Any

from PySide6.QtCore import Property, QObject, Signal, Slot

REFUSED = "refused: "
NODE_STATES: tuple[str, ...] = ("same", "changed", "deleted")


class Session(QObject):
    """What Meshroom gives to the editor, and the state of the last save.

    Without a file, the editor works alone, to try it without Meshroom. It cannot save.
    """

    shown = Signal()  # Meshroom asks for the window.
    saved = Signal()  # The node has the data.
    saveChanged = Signal()
    nodeStateChanged = Signal()
    _received = Signal(str)

    def __init__(self, path: str | Path | None = None) -> None:
        super().__init__()
        self._path: Path | None = Path(path) if path else None
        content: dict[str, Any] = json.loads(self._path.read_text("utf-8")) if self._path else {}
        self._content: dict[str, Any] = content
        self.nodeLabel: str = content.get("nodeLabel", "No node")
        self.inputs: dict[str, Any] = content.get("inputs", {})  # Value of each input, by name.
        self.data: str = content.get("data", "")  # Text in the node. Empty for a new node.
        self._work: Any = None
        self._nodeWork: Any = None  # The work that the node has. None for a new node.
        self._sentWork: Any = None  # The work of the last save.
        self._toText: Callable[[Any], str] = json.dumps
        self._isSaving: bool = False
        self._saveError: str = ""
        self._nodeState: str = "same"
        # The messages come from a thread, and Qt brings them to the thread of the window.
        self._received.connect(self.receive)

    def listen(self) -> None:
        """Receive the messages in a thread, as reading them blocks."""
        if self._path:
            Thread(target=self._readMessages, daemon=True).start()

    def startWork(self, work: Any, toText: Callable[[Any], str]) -> None:
        """Give the first work of the editor, which comes from `data` or is new.

        work: any object that is never modified, like a state of an `UndoStack`.
        toText: function that turns a work into a JSON text, for the node.
        """
        self._toText = toText
        self._nodeWork = work if self.data else None
        self.setWork(work)

    def setWork(self, work: Any) -> None:
        """Give the work of the editor after each change.

        This is fast: `isUnsaved` compares it with the work in the node, and only `save` turns it
        into a text.
        """
        self._work = work
        self.saveChanged.emit()

    @Slot()
    def save(self) -> None:
        """Send the work to the node. The answer comes later: `saved`, or a new `saveError`.

        If the node has changed, Meshroom starts the editor again after the save.
        """
        if self._isSaving:
            return  # Meshroom may be reading the file.
        if not self._path:
            self._setSave(error="Meshroom is not connected.")
            return
        # The file is not read again: a failed save can leave it empty.
        self._content["data"] = self._toText(self._work)
        self._sentWork = self._work
        try:
            self._path.write_text(json.dumps(self._content), "utf-8")
        except OSError as error:
            self._setSave(error=str(error.strerror))
            return
        self._setSave(isSaving=True)
        print("saved" if self._nodeState == "same" else "savedForReload", flush=True)

    @Slot()
    def reload(self) -> None:
        """Ask Meshroom to start the editor again with the node as it is now, without saving."""
        print("reload", flush=True)

    def receive(self, message: str) -> None:
        """Apply a message of Meshroom."""
        if message == "ok":
            self.data = self._content["data"]
            self._nodeWork = self._sentWork
            self._setSave()
            self.saved.emit()
        elif message.startswith(REFUSED):
            self._setSave(error=message.removeprefix(REFUSED))
        elif message == "show":
            self.shown.emit()
        elif message in NODE_STATES:
            self._nodeState = message
            self.nodeStateChanged.emit()

    def _readMessages(self) -> None:
        received = b""
        # Reading sys.stdin would keep it locked, and Python could not exit.
        while part := os.read(sys.stdin.fileno(), 4096):
            *lines, received = (received + part).split(b"\n")
            for line in lines:
                self._received.emit(line.decode("utf-8").strip())
        self._path = None  # Another save cannot reach Meshroom.
        self._received.emit(f"{REFUSED}Meshroom is closed.")

    def _setSave(self, isSaving: bool = False, error: str = "") -> None:
        self._isSaving = isSaving
        self._saveError = error
        self.saveChanged.emit()

    isUnsaved = Property(bool, lambda self: self._work != self._nodeWork, notify=saveChanged)
    isSaving = Property(bool, lambda self: self._isSaving, notify=saveChanged)
    saveError = Property(str, lambda self: self._saveError, notify=saveChanged)
    nodeState = Property(str, lambda self: self._nodeState, notify=nodeStateChanged)
