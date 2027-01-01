"""Tests of the Meshroom side of the link, with a fake scene and without starting a process."""
import json
import sys
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QByteArray, QProcess
from PySide6.QtGui import QUndoStack

from mrUiLibrary.nodeLink import launcher
from mrUiLibrary.nodeLink.launcher import Editor


class FakeAttribute:
    """Attribute that refuses invalid JSON, like a JsonParam."""

    def __init__(self, value):
        self._value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        json.loads(value)
        self._value = value


class FakePath:
    """Path whose variable is replaced by Meshroom."""

    type = "File"

    def __init__(self, value):
        self.value = value

    @property
    def evalValue(self):
        return self.value.replace("${ASSETS}", "/assets")


class FakeNode:
    """Node with an input and the data of an editor."""

    locked = False
    label = "Node 1"
    nodeDesc = SimpleNamespace(provider=SimpleNamespace(runtimeEnv={}))

    def __init__(self, graph):
        self.graph = graph
        self.name = "Node_1"
        self.attribute = {"image": FakePath("/a.png"),
                          "data": FakeAttribute('"old"')}.get

    def getName(self):
        return self.name


@pytest.fixture
def editor(app, monkeypatch):
    """The editor of a node, with new data in its session file. Its messages are in `sent`."""
    nodes = {}
    graph = SimpleNamespace(node=nodes.get, nodes=nodes)
    nodes["Node_1"] = FakeNode(graph)
    scene = SimpleNamespace(graph=graph, undoStack=QUndoStack())
    monkeypatch.setattr(app, "activeProject", scene, raising=False)
    editor = Editor(nodes["Node_1"], "plugin.editor", ["image"], "data")
    editor.identity = editor._readIdentity(editor.node)
    writeData(editor, '"new"')
    editor.sent = []
    editor.write = editor.sent.append
    editor.kill = lambda: editor.sent.append("killed")
    yield editor
    editor.folder.cleanup()


def receive(editor, message):
    """Give a message of the editor to Meshroom's side."""
    lines = [QByteArray(message + b"\n")]
    editor.canReadLine = lambda: bool(lines)
    editor.readLine = lines.pop
    editor._readMessages()


def writeData(editor, data):
    """Write the session file, like the editor before it sends `saved`."""
    editor.sessionPath.write_text(json.dumps({"data": data}), "utf-8")


def savedData(editor):
    return editor.node.attribute("data").value


def testSavePutsTheDataInTheNodeWithoutBlocking(editor):
    receive(editor, b"saved")
    assert savedData(editor) == '"new"'
    editor._checkNode()
    assert editor.sent == [b"ok\n"]


def testSaveMarksTheProjectAsModifiedWithoutAnUndoStep(app, editor):
    undoStack = app.activeProject.undoStack
    editor._save()
    assert not undoStack.isClean() and undoStack.count() == 0
    undoStack.setClean()  # Meshroom does this when it saves the project.
    editor._save()  # The data is the same.
    assert undoStack.isClean()


def testSaveIsRefusedWhileTheNodeComputes(editor):
    editor.node.locked = True
    assert "computing" in editor._save()
    assert savedData(editor) == '"old"'


def testInvalidDataIsRefused(app, editor):
    writeData(editor, "{")
    assert editor._save()
    assert savedData(editor) == '"old"' and app.activeProject.undoStack.isClean()


def testChangedNodeBlocksUntilItIsBack(editor):
    image = editor.node.attribute("image")
    image.value = "/b.png"
    editor._checkNode()
    editor._checkNode()
    receive(editor, b"saved")
    assert savedData(editor) == '"old"'
    image.value = "/a.png"
    editor._checkNode()
    assert editor.sent == [b"changed\n", b"refused: The node has changed.\n", b"same\n"]


def testListIsReadAndItsChangeBlocks(editor):
    image = editor.node.attribute("image")
    image.type = "ListAttribute"
    image.value = [FakePath("${ASSETS}/a.png")]  # Meshroom's list holds attributes.
    editor.start = lambda program, arguments: None
    editor.waitForStarted = lambda: True
    editor.launch()
    content = json.loads(editor.sessionPath.read_text("utf-8"))
    assert content["inputs"] == {"image": ["/assets/a.png"]}
    image.value.append(FakePath("/b.png"))
    editor._checkNode()
    assert editor.sent == [b"changed\n"]


def testVariablesOfAPathAreReplaced(editor):
    editor.node.attribute("image").value = "${ASSETS}/a.png"
    assert editor._readIdentity(editor.node)["inputs"] == {"image": "/assets/a.png"}


def testDeletedNodeBlocksUntilItIsBack(editor):
    del editor.graph.nodes["Node_1"]
    editor._checkNode()
    assert "no longer in the scene" in editor._save()
    receive(editor, b"reload")  # There is nothing to show.
    editor.graph.nodes["Node_1"] = FakeNode(editor.graph)  # An undo makes another object.
    editor._checkNode()
    assert editor.sent == [b"deleted\n", b"same\n"]


def testNodeThatComesBackWithoutTheSavedDataHasChanged(editor):
    receive(editor, b"saved")
    del editor.graph.nodes["Node_1"]
    editor._checkNode()
    editor.graph.nodes["Node_1"] = FakeNode(editor.graph)  # Redoing its creation does this.
    editor._checkNode()
    assert editor.sent == [b"ok\n", b"deleted\n", b"changed\n"]
    receive(editor, b"savedForReload")
    assert savedData(editor) == '"new"'


def testNodeIsFollowedAfterItsDeletionIsUndone(editor):
    nodes = editor.graph.nodes
    nodes["Node_1"] = FakeNode(editor.graph)  # An undo makes another object.
    editor._checkNode()
    nodes["Node_2"] = nodes.pop("Node_1")
    nodes["Node_2"].name = "Node_2"
    editor._checkNode()
    assert editor.sent == [b"changed\n"] and editor.findNode() is nodes["Node_2"]


def testRenamedNodeHasChanged(editor):
    nodes = editor.graph.nodes
    editor.node.name = "Node_2"
    nodes["Node_2"] = nodes.pop("Node_1")
    editor._checkNode()
    editor.node.name = "Node_1"
    nodes["Node_1"] = nodes.pop("Node_2")
    editor._checkNode()
    assert editor.sent == [b"changed\n", b"same\n"]


@pytest.mark.parametrize("message, data", [(b"savedForReload", '"new"'), (b"reload", '"old"')])
def testChangedNodeReloadsWithOrWithoutTheWork(editor, message, data):
    editor.node.attribute("image").value = "/b.png"
    receive(editor, message)
    assert editor.sent == ["killed"] and editor.isReloading
    assert savedData(editor) == data


def testRefusedSaveDoesNotReload(editor):
    editor.node.locked = True
    receive(editor, b"savedForReload")
    assert editor.sent == [b"refused: The node is computing.\n"]


def testEditorWithAWrongAttributeIsForgotten(editor, monkeypatch):
    errors = []
    monkeypatch.setattr(launcher.Editor, "showError", lambda self, details: errors.append(details))
    monkeypatch.setattr(launcher, "_editors", [])
    for _ in range(2):  # The second click tells the error again.
        with pytest.raises(AttributeError):
            launcher.openEditor(editor.node, "plugin.editor", ["missing"])
    assert len(errors) == 2 and "AttributeError" in errors[0]
    assert launcher._editors == []


def testEditorThatCannotReloadIsForgotten(editor, monkeypatch):
    errors = []
    editor.showError = errors.append
    monkeypatch.setattr(launcher, "_editors", [editor])
    editor.isReloading = True
    editor.sessionPath.unlink()
    editor.sessionPath.mkdir()  # Nothing can be written there.
    with pytest.raises(OSError):
        editor._onFinished(0)
    assert errors and launcher._editors == []


@pytest.mark.skipif(sys.platform == "win32", reason="Qt finds Python itself on Windows.")
def testEditorStartsWithThePythonOfThePlugin(editor, monkeypatch, tmp_path):
    python = tmp_path / "python"
    python.touch(mode=0o755)
    provider = editor.node.nodeDesc.provider
    monkeypatch.setattr(provider, "runtimeEnv", {"PATH": str(tmp_path)})
    programs = []
    editor.start = lambda program, arguments: programs.append(program)
    editor.waitForStarted = lambda: True
    editor.launch()
    python.unlink()
    editor.launch()  # Qt reports that it is missing.
    assert programs == [str(python), "python"]


def testEditorThatCannotStartIsForgotten(editor, monkeypatch):
    errors = []
    editor.showError = errors.append
    editor.start = lambda program, arguments: QProcess.start(editor, "missingProgram")
    monkeypatch.setattr(launcher, "_editors", [editor])
    editor.launch()
    assert errors and launcher._editors == []
    assert not editor.sessionPath.parent.exists()
