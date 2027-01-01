"""Link between an editor and its node in Meshroom.

The two programs exchange messages, described in nodeLink/channel.py. From Meshroom to the editor:

- `file`: a file of the node, with its name. The data is its content.
- `node`: the label and the inputs of the node, and the names of the attributes for its files. The
  data is the saved text. It comes after the files, and the editor waits for it to open.
- `saved` or `refused`, with the reason: the answer to a save.
- `state`: `changed` when the name, an input or the saved text of the node changes, `deleted` when
  the node is no longer in the scene, and `same` when it is back as it was.
- `show`: bring the window forward.

From the editor to Meshroom:

- `file`: a new file, before the save that needs it.
- `save`: put the text in the node. With `reload`, then start the editor again.
- `reload`: start the editor again, with the node as it is now.

The other side of the link is nodeLink/launcher.py.
"""
import json
import traceback
from collections.abc import Callable
from functools import partial
from hashlib import sha256
from typing import Any

from PySide6.QtCore import Property, QObject, Signal, Slot
from PySide6.QtNetwork import QLocalSocket

from .backgroundTask import BackgroundTask, Report
from .nodeLink.channel import Channel

TIMEOUT = 30_000  # Milliseconds. Meshroom can be busy when the editor opens.


class Session(QObject):
    """What Meshroom gives to the editor, and the state of the last save.

    Without the name of a server, the editor works alone, to try it without Meshroom. It cannot
    save.
    """

    shown = Signal()  # Meshroom asks for the window.
    saved = Signal()  # The node has the data.
    saveChanged = Signal()
    nodeStateChanged = Signal()

    def __init__(self, serverName: str | None = None) -> None:
        super().__init__()
        self.nodeLabel: str = "No node"
        self.inputs: dict[str, Any] = {}  # Value of each input, by name.
        self.data: str = ""  # Text in the node. Empty for a new node.
        self._dataNames: list[str] = []
        self._files: dict[str, bytes] = {}  # Those that Meshroom has, and the new ones.
        self._newFiles: list[str] = []  # Names of those to send at the next save.
        self._work: Any = None
        self._nodeWork: Any = None  # The work that the node has. None for a new node.
        self._sentWork: Any = None  # The work of the last save.
        self._sentText: bytes = b""  # The same, as a text for the node.
        self._toText: Callable[[Any], str] = json.dumps
        self._task: BackgroundTask = BackgroundTask()
        self._isSaving: bool = False
        self._saveError: str = ""
        self._nodeState: str = "same"
        self._hasNode: bool = False
        self._channel: Channel | None = None
        if serverName:
            self._connect(serverName)

    def _connect(self, serverName: str) -> None:
        """Connect to Meshroom, and wait until it has sent the node."""
        socket = QLocalSocket()
        self._channel = Channel(socket)
        self._channel.received.connect(self._receive)
        socket.connectToServer(serverName)
        isReady = socket.waitForConnected(TIMEOUT)
        while isReady and not self._hasNode:
            isReady = socket.waitForReadyRead(TIMEOUT)
        if not self._hasNode:
            raise OSError(f"Meshroom did not send the node: {socket.errorString()}")
        self._channel.closed.connect(self._onClosed)

    def startWork(self, work: Any, toText: Callable[[Any], str]) -> None:
        """Give the first work of the editor, which comes from `data` or is new.

        work: any object that is never modified, like a state of an `UndoStack`.
        toText: function that turns the work into a JSON text, for the node.
        """
        self._toText = toText
        self._nodeWork = work if self.data else None
        self.setWork(work)

    def setWork(self, work: Any) -> None:
        """Give the work of the editor after each change.

        This is fast: `isUnsaved` compares it with the work in the node, and only `save` turns it
        into a text, in a thread.
        """
        self._work = work
        self.saveChanged.emit()

    @Slot()
    def save(self) -> None:
        """Send the work to the node. The answer comes later: `saved`, or a new `saveError`.

        If the node has changed, Meshroom starts the editor again after the save.
        """
        if self._isSaving:
            return
        if not (self._channel and self._channel.isOpen):
            self._setSave(error="Meshroom is not connected.")
            return
        self._setSave(isSaving=True)
        self._sentWork = self._work
        # Chosen now: if the node changes before the end, Meshroom must refuse the save.
        reload = self._nodeState != "same"
        self._task.run(partial(self._makeText, self._work), partial(self._sendSave, reload))

    def writeData(self, attributeName: str, content: bytes, extension: str) -> str:
        """Keep a file for the node, and return its name, such as `masks/3fa9c1….png`.

        It is for the `toText` of `startWork`, which puts the name in the text of the node, as it
        is. The node only keeps the files that its text names. The name comes from the content, so
        another content changes the text, and Meshroom computes the node again.

        attributeName: one of the `dataNames` of openEditor.
        """
        if attributeName not in self._dataNames:
            raise ValueError(f"'{attributeName}' is not in the dataNames of openEditor.")
        name = f"{attributeName}/{sha256(content).hexdigest()[:20]}{extension}"
        if name not in self._files:
            self._files[name] = content
            self._newFiles.append(name)
        return name

    def readData(self, name: str) -> bytes:
        """Return the content of a file of the node, from the name that `writeData` gave."""
        if name not in self._files:
            raise FileNotFoundError(f"The node '{self.nodeLabel}' does not have the file "
                                    f"'{name}'.")
        return self._files[name]

    @Slot()
    def reload(self) -> None:
        """Ask Meshroom to start the editor again with the node as it is now, without saving."""
        if self._channel:
            self._channel.send("reload")

    def _makeText(self, work: Any, report: Report) -> str:
        """Turn the work into a text, in a thread. Return the problem, if any."""
        try:
            self._sentText = self._toText(work).encode()
        except Exception as error:  # Also those of the plugin: the save must always end.
            traceback.print_exc()
            return f"{type(error).__name__}: {error}"  # Some errors have no message.
        return ""

    def _sendSave(self, reload: bool, problem: str) -> None:
        """Send the new files, then the text that names them."""
        if not (self._isSaving and self._channel):
            return  # Meshroom was closed before the end of the thread.
        if problem:
            self._setSave(error=problem)
            return
        for name in self._newFiles:
            self._channel.send("file", self._files[name], name=name)
        self._newFiles.clear()
        self._channel.send("save", self._sentText, reload=reload)

    def _receive(self, kind: str, values: dict[str, Any], data: bytes) -> None:
        """Apply a message of Meshroom."""
        if kind == "file":
            self._files[values["name"]] = data
        elif kind == "node":
            self.nodeLabel = values["label"]
            self.inputs = values["inputs"]
            self._dataNames = values["dataNames"]
            self.data = data.decode()
            self._hasNode = True
        elif kind == "saved":
            self.data = self._sentText.decode()
            self._nodeWork = self._sentWork
            self._setSave()
            self.saved.emit()
        elif kind == "refused":
            self._setSave(error=values["reason"])
        elif kind == "state":
            self._nodeState = values["state"]
            self.nodeStateChanged.emit()
        elif kind == "show":
            self.shown.emit()

    def _onClosed(self) -> None:
        self._setSave(error="Meshroom is closed.")

    def _setSave(self, isSaving: bool = False, error: str = "") -> None:
        self._isSaving = isSaving
        self._saveError = error
        self.saveChanged.emit()

    isUnsaved = Property(bool, lambda self: self._work != self._nodeWork, notify=saveChanged)
    isSaving = Property(bool, lambda self: self._isSaving, notify=saveChanged)
    saveError = Property(str, lambda self: self._saveError, notify=saveChanged)
    nodeState = Property(str, lambda self: self._nodeState, notify=nodeStateChanged)
