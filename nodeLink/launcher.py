"""Start the editor of a node from Meshroom, and put the saved data in the node.

The editor is another process, because Meshroom does not have the libraries of the plugin. The
messages between them are described in session.py, which is the other side of the link.
"""
import logging
import shutil
import sys
from base64 import b64decode, b64encode
from collections.abc import Sequence
from typing import Any
from uuid import uuid4

from PySide6.QtCore import QCoreApplication, QProcess, QProcessEnvironment, QTimer
from PySide6.QtGui import QUndoCommand
from PySide6.QtNetwork import QLocalServer

from .channel import Channel
from .dataEmbedding import readFiles, writeFiles

_editors: list["Editor"] = []  # The open editors.

_Work = tuple[str, dict[str, str]]  # The text of a node, and its files by name, in base64.


def openEditor(node, module: str, inputNames: Sequence[str] = (),
               savedAttribute: str | None = None, dataNames: Sequence[str] = ()) -> None:
    """Open an editor of a node, or bring it forward if it is already open.

    module: Python module of the plugin that opens the window, as in `python -m module`.
    inputNames: names of the attributes that the editor reads. It reloads when they change. They
        can be lists, but not groups.
    savedAttribute: name of the attribute that keeps the data of the editor, a JsonParam. A window
        that saves nothing does not need it.
    dataNames: names of the attributes that keep the files of the editor, from makeDataEmbedding.
    """
    for editor in _editors:
        if editor.module == module and editor.findNode() is node:
            editor.bringForward()
            return
    editor = Editor(node, module, inputNames, savedAttribute, dataNames)
    _editors.append(editor)
    editor.launch()


def _getScene() -> Any:
    """Return the open scene of Meshroom."""
    application: Any = QCoreApplication.instance()  # Meshroom adds activeProject to it.
    return application.activeProject


def _readValue(attribute) -> Any:
    """Return the value of an input. The value of a list in Meshroom is a Qt object.

    A path can have variables, like `${ASSETS}/a.png`. Only Meshroom can replace them.
    """
    if attribute.type == "ListAttribute":
        return [_readValue(item) for item in attribute.value]
    return attribute.evalValue if attribute.type == "File" else attribute.value


class _SaveCommand(QUndoCommand):
    """A save of an editor, which the user can undo in Meshroom.

    before, after: the text and the files of the node. They change together, so a text never names
        a file that is missing.
    """

    def __init__(self, node, savedAttribute: str | None, dataNames: Sequence[str],
                 before: _Work, after: _Work) -> None:
        super().__init__(f"Save the Editor of {node.getName()}")
        self._graph = node.graph
        self._nodeName: str = node.getName()  # An undone deletion makes another object.
        self._savedAttribute: str | None = savedAttribute
        self._dataNames: Sequence[str] = dataNames
        self._before: _Work = before
        self._after: _Work = after

    def undo(self) -> None:
        self._apply(*self._before)

    def redo(self) -> None:
        """Qt also calls this when the save is added to the undo stack."""
        self._apply(*self._after)

    def _apply(self, text: str, files: dict[str, str]) -> None:
        node = self._graph.node(self._nodeName)
        writeFiles(node, self._dataNames, files)
        node.attribute(self._savedAttribute).value = text


class Editor(QProcess):
    """The process of an editor of one node.

    The editor is attached to the name of the node, to the values of its inputs and to its saved
    data. When one of them changes, the editor asks what to do with the work, then reloads.
    """

    def __init__(self, node, module: str, inputNames: Sequence[str],
                 savedAttribute: str | None, dataNames: Sequence[str] = ()) -> None:
        super().__init__(QCoreApplication.instance())
        self.node = node
        self.graph = node.graph
        self.module: str = module
        self.inputNames: Sequence[str] = inputNames
        self.savedAttribute: str | None = savedAttribute
        self.dataNames: Sequence[str] = dataNames
        # Name, inputs and data of the node that the editor shows.
        self.identity: dict[str, Any] = {}
        self.label: str = ""
        self.nodeState: str = "same"  # Or "changed" or "deleted", as the editor knows it.
        self.isReloading: bool = False
        self.errors: str = ""  # The end of what the editor wrote in its error output.
        self.files: dict[str, str] = {}  # Those that the editor has, in base64.
        self.channel: Channel | None = None  # None until the editor is connected.
        self.server: QLocalServer = QLocalServer(self)
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)  # Not others.
        self.server.newConnection.connect(self._onConnected)
        self.readyReadStandardOutput.connect(self._readOutput)
        self.readyReadStandardError.connect(self._readErrors)
        self.finished.connect(self._onFinished)
        # No single signal covers a changed link, a deleted node, an undo and another scene.
        self.timer: QTimer = QTimer(self, interval=500)
        self.timer.timeout.connect(self._checkNode)

    def launch(self) -> None:
        """Start the editor of the node as it is now, or forget it if it cannot start."""
        try:
            self._prepare()
        except Exception as error:  # Such as the wrong name of an attribute.
            self.showError(f"{type(error).__name__}: {error}")
            self._delete()  # Otherwise, the next click would only bring it forward.
            raise
        self.start(self._findPython(), ["-m", self.module, self.server.serverName()])
        if not self.waitForStarted():
            self.showError(self.errorString())
            self._delete()

    def _prepare(self) -> None:
        """Read the node, and set the server and the environment of the process."""
        self.identity = self._readIdentity(self.node)
        self.nodeState = "same"
        self.errors = ""
        self.label = self.node.label
        self.files = readFiles(self.node, self.dataNames)
        name = f"meshroomEditor_{uuid4().hex}"
        if not (self.server.isListening() or self.server.listen(name)):
            raise OSError(self.server.errorString())
        environment = QProcessEnvironment()
        for name, value in self.node.nodeDesc.provider.runtimeEnv.items():
            environment.insert(name, value)
        # These are for Meshroom's version of Qt.
        environment.remove("QT_PLUGIN_PATH")
        environment.remove("QML2_IMPORT_PATH")
        # Windows would use another encoding, and break the accents of the errors.
        environment.insert("PYTHONIOENCODING", "utf-8")
        environment.insert("PYTHONUNBUFFERED", "1")  # A print goes in the log immediately.
        self.setProcessEnvironment(environment)

    def _findPython(self) -> str:
        """Return the Python of the plugin, or only its name if Qt must report it."""
        # Qt would look for it in the PATH of Meshroom, not in the one of the plugin.
        path = self.processEnvironment().value("PATH")
        if sys.platform == "win32":
            # Meshroom adds the folder that Linux uses. On Windows, a venv has another one.
            path = path.replace(r"\venv\bin", r"\venv\Scripts")
        return shutil.which("python", path=path) or "python"

    def findNode(self):
        """Return the node, or None if it is no longer in the scene.

        A deleted node comes back as another object when the deletion is undone, so the node is
        found by its name. A deleted object keeps getName(), but not the name property.
        """
        scene = _getScene()
        return scene.graph.node(self.node.getName()) if scene.graph is self.graph else None

    def bringForward(self) -> None:
        """Show the window of the editor above the others."""
        if sys.platform == "win32":
            # Windows lets a program come forward only if the current one allows it. This allows
            # all of them: the Python of a venv runs the editor in another process, whose
            # identifier is not known here.
            import ctypes
            ctypes.windll.user32.AllowSetForegroundWindow(-1)
        self._send("show")

    def showError(self, details: str) -> None:
        """Show why the editor has stopped, in Meshroom's own dialog."""
        from meshroom.ui.scene import Message  # pyright: ignore[reportMissingImports]
        _getScene().error.emit(Message(self.node.nodeType, "The editor has stopped.", details))

    def _readIdentity(self, node) -> dict[str, Any]:
        """Return the name, the inputs and the saved data.

        A path changes with the node that writes it. The data changes without the editor when
        Meshroom resets it, or adds the node again without it after an undo.
        """
        return {"name": node.getName(),
                "inputs": {name: _readValue(node.attribute(name)) for name in self.inputNames},
                "data": node.attribute(self.savedAttribute).value if self.savedAttribute else ""}

    def _checkNode(self) -> None:
        """Tell the editor when its node changes, is deleted, or is the same again."""
        node = self.findNode()
        if node is None:
            state = "deleted"
        else:
            self.node = node  # An undone deletion makes another object.
            state = "same" if self._readIdentity(node) == self.identity else "changed"
        if state != self.nodeState:
            self.nodeState = state
            self._send("state", state=state)

    def _send(self, kind: str, **values: Any) -> None:
        if self.channel:  # Otherwise, the window is still opening.
            self.channel.send(kind, **values)

    def _onConnected(self) -> None:
        """Send the node to the editor that has just started. The text comes after its files."""
        self.channel = Channel(self.server.nextPendingConnection())
        self.channel.received.connect(self._receive)
        for name, content in self.files.items():
            self.channel.send("file", b64decode(content), name=name)
        self.channel.send("node", self.identity["data"].encode(), label=self.label,
                           inputs=self.identity["inputs"], dataNames=list(self.dataNames))
        self.timer.start()

    def _receive(self, kind: str, values: dict[str, Any], data: bytes) -> None:
        """Apply a message of the editor."""
        if kind == "file":
            self.files[values["name"]] = sys.intern(b64encode(data).decode())
        elif kind == "save":
            problem = self._save(data.decode(), canHaveChanged=values["reload"])
            if problem:
                self._send("refused", reason=problem)
            elif values["reload"]:
                self._reload()
            else:
                self._send("saved")
        elif kind == "reload":
            self._reload()

    def _reload(self) -> None:
        """Start the editor again, with the node as it is now."""
        node = self.findNode()
        if node is None:
            return  # The editor learns it from _checkNode.
        self.node = node
        self.isReloading = True
        self.timer.stop()  # Until the new editor is connected.
        self.kill()

    def _save(self, text: str, canHaveChanged: bool = False) -> str | None:
        """Put the work of the editor in the node. Return the problem, if any."""
        node = self.findNode()
        if node is None:
            return "The node is no longer in the scene."
        if self._readIdentity(node) != self.identity and not canHaveChanged:
            return "The node has changed."
        if node.locked:
            return "The node is computing."
        attribute = node.attribute(self.savedAttribute)
        if text != attribute.value:
            before = (attribute.value, readFiles(node, self.dataNames))
            # The node only keeps the files that its text names.
            after = (text, {name: content for name, content in self.files.items()
                            if name in text})
            try:
                attribute.value = text  # Before the undo step, as the node can refuse it.
            except ValueError as error:
                return str(error)
            _getScene().undoStack.push(
                _SaveCommand(node, self.savedAttribute, self.dataNames, before, after))
            self.identity["data"] = text
        return None

    def _readOutput(self) -> None:
        """Write what the editor prints in the log of Meshroom."""
        text = bytes(self.readAllStandardOutput().data()).decode("utf-8", "replace")
        logging.info(f"[{self.module}] {text.rstrip()}")

    def _readErrors(self) -> None:
        """Write the errors of the editor in the log of Meshroom, and keep the last ones."""
        text = bytes(self.readAllStandardError().data()).decode("utf-8", "replace")
        logging.warning(f"[{self.module}] {text.rstrip()}")
        self.errors = (self.errors + text)[-2000:]

    def _onFinished(self, exitCode: int) -> None:
        if self.isReloading:
            self.isReloading = False
            self.launch()
            return
        if exitCode != 0:
            self.showError("\n".join(self.errors.splitlines()[-3:]))
        self._delete()

    def _delete(self) -> None:
        _editors.remove(self)
        self.deleteLater()
