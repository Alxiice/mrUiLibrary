"""Start the editor of a node from Meshroom, and put the saved data in the node.

The editor is another process, because Meshroom does not have the libraries of the plugin. The
messages between them are described in session.py, which is the other side of the link.
"""
import json
import logging
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from PySide6.QtCore import QCoreApplication, QProcess, QProcessEnvironment, QTimer

_editors: list["Editor"] = []  # The open editors.


def openEditor(node, module: str, inputNames: Sequence[str] = (),
               savedAttribute: str | None = None) -> None:
    """Open an editor of a node, or bring it forward if it is already open.

    module: Python module of the plugin that opens the window, as in `python -m module`.
    inputNames: names of the attributes that the editor reads. It reloads when they change. They
        can be lists, but not groups.
    savedAttribute: name of the attribute that keeps the data of the editor, a JsonParam. A window
        that saves nothing does not need it.
    """
    for editor in _editors:
        if editor.module == module and editor.findNode() is node:
            editor.bringForward()
            return
    editor = Editor(node, module, inputNames, savedAttribute)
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


class Editor(QProcess):
    """The process of an editor of one node.

    The editor is attached to the name of the node, to the values of its inputs and to its saved
    data. When one of them changes, the editor asks what to do with the work, then reloads.
    """

    def __init__(self, node, module: str, inputNames: Sequence[str],
                 savedAttribute: str | None) -> None:
        super().__init__(QCoreApplication.instance())
        self.node = node
        self.graph = node.graph
        self.module: str = module
        self.inputNames: Sequence[str] = inputNames
        self.savedAttribute: str | None = savedAttribute
        # Name, inputs and data of the node that the editor shows.
        self.identity: dict[str, Any] = {}
        self.nodeState: str = "same"  # Or "changed" or "deleted", as the editor knows it.
        self.isReloading: bool = False
        self.errors: str = ""  # The end of what the editor wrote in its error output.
        self.folder: TemporaryDirectory[str] = TemporaryDirectory(prefix="meshroomEditor_")
        self.sessionPath: Path = Path(self.folder.name, "session.json")
        self.readyReadStandardOutput.connect(self._readMessages)
        self.readyReadStandardError.connect(self._readErrors)
        self.finished.connect(self._onFinished)
        # No single signal covers a changed link, a deleted node, an undo and another scene.
        timer = QTimer(self, interval=500)
        timer.timeout.connect(self._checkNode)
        self.started.connect(timer.start)

    def launch(self) -> None:
        """Start the editor of the node as it is now, or forget it if it cannot start."""
        try:
            self._prepare()
        except Exception as error:  # Such as the wrong name of an attribute, or a full disk.
            self.showError(f"{type(error).__name__}: {error}")
            self._delete()  # Otherwise, the next click would only bring it forward.
            raise
        self.start(self._findPython(), ["-m", self.module, str(self.sessionPath)])
        if not self.waitForStarted():
            self.showError(self.errorString())
            self._delete()

    def _prepare(self) -> None:
        """Read the node, write the session file and set the environment of the process."""
        self.identity = self._readIdentity(self.node)
        self.nodeState = "same"
        self.errors = ""
        session = {
            "nodeLabel": self.node.label,
            "inputs": self.identity["inputs"],
            "data": self.identity["data"],
        }
        self.sessionPath.write_text(json.dumps(session), "utf-8")
        environment = QProcessEnvironment()
        for name, value in self.node.nodeDesc.provider.runtimeEnv.items():
            environment.insert(name, value)
        # These are for Meshroom's version of Qt.
        environment.remove("QT_PLUGIN_PATH")
        environment.remove("QML2_IMPORT_PATH")
        # Windows would use another encoding, and break the accents of the errors.
        environment.insert("PYTHONIOENCODING", "utf-8")
        self.setProcessEnvironment(environment)

    def _findPython(self) -> str:
        """Return the Python of the plugin, or only its name if Qt must find it or report it."""
        if sys.platform == "win32":
            return "python"
        # Here, Qt would look for it in the PATH of Meshroom, not in the one of the plugin.
        return shutil.which("python", path=self.processEnvironment().value("PATH")) or "python"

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
            # Windows lets a program come forward only if the current one allows it.
            import ctypes
            ctypes.windll.user32.AllowSetForegroundWindow(self.processId())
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
            self._send(state)

    def _send(self, message: str) -> None:
        self.write(f"{message}\n".encode())

    def _readMessages(self) -> None:
        while self.canReadLine():
            message = bytes(self.readLine().data()).strip()
            if message == b"reload":
                self._reload()
            elif message in (b"saved", b"savedForReload"):
                forReload = message == b"savedForReload"
                problem = self._save(canHaveChanged=forReload)
                if problem:
                    self._send(f"refused: {problem}")
                elif forReload:
                    self._reload()
                else:
                    self._send("ok")

    def _reload(self) -> None:
        """Start the editor again, with the node as it is now."""
        node = self.findNode()
        if node is None:
            return  # The editor learns it from _checkNode.
        self.node = node
        self.isReloading = True
        self.kill()

    def _save(self, canHaveChanged: bool = False) -> str | None:
        """Put the data of the session file in the node. Return the problem, if any."""
        node = self.findNode()
        if node is None:
            return "The node is no longer in the scene."
        if self._readIdentity(node) != self.identity and not canHaveChanged:
            return "The node has changed."
        if node.locked:
            return "The node is computing."
        data = json.loads(self.sessionPath.read_text("utf-8"))["data"]
        attribute = node.attribute(self.savedAttribute)
        if data != attribute.value:
            try:
                attribute.value = data
            except ValueError as error:
                return str(error)
            self.identity["data"] = data
            # The editor has its own history, so this adds no undo step in Meshroom.
            # Meshroom must still know that the project has changed, to offer to save it.
            _getScene().undoStack.resetClean()
        return None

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
        self.folder.cleanup()
        self.deleteLater()
