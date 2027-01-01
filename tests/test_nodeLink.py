"""Tests of the Meshroom side of the link, with a fake scene."""
import json
import logging
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QProcess
from PySide6.QtGui import QUndoStack

from fakeChannel import FakeChannel, receive
from mrUiLibrary.nodeLink import launcher
from mrUiLibrary.nodeLink.launcher import Editor
from test_backgroundTask import waitUntil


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
    """The editor of a node. Its process does not start. Its messages are in `sent`."""
    nodes = {}
    graph = SimpleNamespace(node=nodes.get, nodes=nodes)
    nodes["Node_1"] = FakeNode(graph)
    scene = SimpleNamespace(graph=graph, undoStack=QUndoStack())
    monkeypatch.setattr(app, "activeProject", scene, raising=False)
    editor = Editor(nodes["Node_1"], "plugin.editor", ["image"], "data")
    editor.start = lambda program, arguments: None
    editor.waitForStarted = lambda: True
    editor.launch()
    editor.channel = FakeChannel()
    editor.sent = editor.channel.sent
    editor.kill = lambda: editor.sent.append("killed")
    return editor


SAVED = ("saved", {}, b"")


def state(name):
    """Return the message that tells the state of the node."""
    return "state", {"state": name}, b""


def save(editor, text='"new"', reload=False):
    """Save a text, like the editor."""
    receive(editor, "save", text.encode(), reload=reload)


def savedData(editor):
    return editor.node.attribute("data").value


def testSavePutsTheTextInTheNodeWithoutBlocking(editor):
    save(editor)
    assert savedData(editor) == '"new"'
    editor._checkNode()
    assert editor.sent == [SAVED]


def testSaveIsAnUndoStepOfTheProject(app, editor):
    undoStack = app.activeProject.undoStack
    save(editor)
    assert not undoStack.isClean() and undoStack.count() == 1
    undoStack.setClean()  # Meshroom does this when it saves the project.
    save(editor)  # The text is the same.
    assert undoStack.isClean()
    undoStack.undo()
    assert savedData(editor) == '"old"' and not undoStack.isClean()


def testUndoOfASaveFindsTheNodeAfterItsDeletion(app, editor):
    save(editor)
    node = FakeNode(editor.graph)
    node.attribute("data").value = '"new"'
    editor.graph.nodes["Node_1"] = node  # Undoing the deletion makes another object.
    app.activeProject.undoStack.undo()
    assert node.attribute("data").value == '"old"'


def testSaveIsRefusedWhileTheNodeComputes(editor):
    editor.node.locked = True
    save(editor)
    assert editor.sent == [("refused", {"reason": "The node is computing."}, b"")]
    assert savedData(editor) == '"old"'


def testInvalidTextIsRefused(app, editor):
    save(editor, "{")
    assert editor.sent[0][0] == "refused"
    assert savedData(editor) == '"old"' and app.activeProject.undoStack.isClean()


def testChangedNodeBlocksUntilItIsBack(editor):
    image = editor.node.attribute("image")
    image.value = "/b.png"
    editor._checkNode()
    editor._checkNode()
    save(editor)
    assert savedData(editor) == '"old"'
    image.value = "/a.png"
    editor._checkNode()
    assert editor.sent == [
        state("changed"), ("refused", {"reason": "The node has changed."}, b""), state("same")]


def testListIsReadAndItsChangeBlocks(editor):
    image = editor.node.attribute("image")
    image.type = "ListAttribute"
    image.value = [FakePath("${ASSETS}/a.png")]  # Meshroom's list holds attributes.
    editor.launch()
    assert editor.identity["inputs"] == {"image": ["/assets/a.png"]}
    image.value.append(FakePath("/b.png"))
    editor._checkNode()
    assert editor.sent == [state("changed")]


def testVariablesOfAPathAreReplaced(editor):
    editor.node.attribute("image").value = "${ASSETS}/a.png"
    assert editor._readIdentity(editor.node)["inputs"] == {"image": "/assets/a.png"}


def testDeletedNodeBlocksUntilItIsBack(editor):
    del editor.graph.nodes["Node_1"]
    editor._checkNode()
    receive(editor, "reload")  # There is nothing to show.
    editor.graph.nodes["Node_1"] = FakeNode(editor.graph)  # An undo makes another object.
    editor._checkNode()
    assert editor.sent == [state("deleted"), state("same")]


def testSaveOfADeletedNodeIsRefused(editor):
    del editor.graph.nodes["Node_1"]
    save(editor)
    assert "no longer in the scene" in editor.sent[0][1]["reason"]


def testNodeThatComesBackWithoutTheSavedDataHasChanged(editor):
    save(editor)
    del editor.graph.nodes["Node_1"]
    editor._checkNode()
    editor.graph.nodes["Node_1"] = FakeNode(editor.graph)  # Redoing its creation does this.
    editor._checkNode()
    assert editor.sent == [SAVED, state("deleted"), state("changed")]
    save(editor, reload=True)
    assert savedData(editor) == '"new"'


def testNodeIsFollowedAfterItsDeletionIsUndone(editor):
    nodes = editor.graph.nodes
    nodes["Node_1"] = FakeNode(editor.graph)  # An undo makes another object.
    editor._checkNode()
    nodes["Node_2"] = nodes.pop("Node_1")
    nodes["Node_2"].name = "Node_2"
    editor._checkNode()
    assert editor.sent == [state("changed")] and editor.findNode() is nodes["Node_2"]


def testRenamedNodeHasChanged(editor):
    nodes = editor.graph.nodes
    editor.node.name = "Node_2"
    nodes["Node_2"] = nodes.pop("Node_1")
    editor._checkNode()
    editor.node.name = "Node_1"
    nodes["Node_1"] = nodes.pop("Node_2")
    editor._checkNode()
    assert editor.sent == [state("changed"), state("same")]


@pytest.mark.parametrize("message, data", [
    (("save", b'"new"', {"reload": True}), '"new"'), (("reload", b"", {}), '"old"')])
def testChangedNodeReloadsWithOrWithoutTheWork(editor, message, data):
    kind, content, values = message
    editor.node.attribute("image").value = "/b.png"
    receive(editor, kind, content, **values)
    assert editor.sent == ["killed"] and editor.isReloading
    assert savedData(editor) == data


def testRefusedSaveDoesNotReload(editor):
    editor.node.locked = True
    save(editor, reload=True)
    assert editor.sent == [("refused", {"reason": "The node is computing."}, b"")]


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
    editor.inputNames = ["missing"]
    with pytest.raises(AttributeError):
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
    editor.launch()
    python.unlink()
    editor.launch()  # Qt reports that it is missing.
    assert programs == [str(python), "python"]


def testEditorThatCannotStartIsForgotten(editor, monkeypatch):
    errors = []
    editor.showError = errors.append
    editor.start = lambda program, arguments: QProcess.start(editor, "missingProgram")
    del editor.waitForStarted
    monkeypatch.setattr(launcher, "_editors", [editor])
    editor.launch()
    assert errors and launcher._editors == []


# An editor without a window. It adds its work to the text of the node, and prints during the save.
EDITOR = """
import json
import sys
from PySide6.QtCore import QCoreApplication
from mrUiLibrary import Session
app = QCoreApplication([])
session = Session(sys.argv[1])

def toText(work):
    print("no end of line", end="")
    return json.dumps([json.loads(session.data), work])

session.saved.connect(lambda: print("node has", session.data))
session.shown.connect(app.quit)
session.startWork("new", toText)
session.save()
app.exec()
"""


def testEditorReadsAndSavesInAnotherProcess(editor, monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    monkeypatch.setattr(launcher, "_editors", [editor])
    provider = editor.node.nodeDesc.provider
    monkeypatch.setattr(provider, "runtimeEnv",
                        {**os.environ, "PYTHONPATH": str(Path(__file__).parents[2])})
    editor.channel = None
    editor.start = lambda program, arguments: QProcess.start(
        editor, sys.executable, ["-c", EDITOR, arguments[-1]])
    del editor.waitForStarted
    editor.launch()
    waitUntil(lambda: "node has" in caplog.text)
    assert savedData(editor) == '["old", "new"]' and "no end of line" in caplog.text
    editor.bringForward()
    waitUntil(lambda: launcher._editors == [])  # The window has closed.
