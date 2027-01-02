"""Tests of the Meshroom side of the link, with a fake scene."""
import json
import logging
import os
import sys
from base64 import b64encode
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtCore import QProcess
from PySide6.QtGui import QUndoCommand, QUndoStack

from fakeChannel import FakeChannel, receive
from mrUiLibrary.nodeLink import dataEmbedding, launcher
from mrUiLibrary.nodeLink.dataEmbedding import readData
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
        if value:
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


class ResetCommand(QUndoCommand):
    """Reset of an attribute in Meshroom."""

    def __init__(self, attribute):
        super().__init__()
        self.attribute = attribute
        self.before = attribute.value

    def redo(self):
        self.attribute._value = ""

    def undo(self):
        self.attribute._value = self.before


class FakeNode:
    """Node with an input and the data of an editor."""

    locked = False
    label = "Node 1"
    nodeDesc = SimpleNamespace(provider=SimpleNamespace(runtimeEnv={}))

    def __init__(self, graph):
        self.graph = graph
        self.name = "Node_1"
        self.attribute = {"image": FakePath("/a.png"),
                          "data": FakeAttribute('"old"'),
                          "masks": SimpleNamespace(value="")}.get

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
    editor = Editor(nodes["Node_1"], "plugin.editor", ["image"], "data", ["masks"])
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


def saveMask(editor, name, reload=False):
    """Save a file and its name in the node, like an editor. The content is the name."""
    receive(editor, "file", name.encode(), name=f"masks/{name}")
    save(editor, json.dumps({"image": f"masks/{name}"}), reload)


def getMasks(editor):
    return list(json.loads(editor.node.attribute("masks").value or "{}"))


def testNodeKeepsOnlyTheFilesOfItsText(editor):
    saveMask(editor, "a.png")
    assert getMasks(editor) == ["a.png"]
    saveMask(editor, "b.png")
    assert getMasks(editor) == ["b.png"] and readData(editor.node, "masks/b.png") == b"b.png"
    with pytest.raises(FileNotFoundError, match="masks/a.png"):
        readData(editor.node, "masks/a.png")
    # The user undoes the second stroke in the editor, which does not send the file again.
    save(editor, '{"image": "masks/a.png"}')
    assert readData(editor.node, "masks/a.png") == b"a.png"
    assert editor.sent == [SAVED] * 3


def testUndoOfASaveBringsBackTheTextWithItsFile(app, editor):
    undoStack = app.activeProject.undoStack
    saveMask(editor, "a.png")
    saveMask(editor, "b.png")
    editor.sent.clear()
    undoStack.undo()
    assert savedData(editor) == '{"image": "masks/a.png"}' and getMasks(editor) == ["a.png"]
    editor._checkNode()
    assert editor.sent == [state("changed")]  # The editor does not show the work of the node.
    undoStack.redo()
    assert savedData(editor) == '{"image": "masks/b.png"}' and getMasks(editor) == ["b.png"]
    editor._checkNode()
    assert editor.sent == [state("changed"), state("same")]


def testUndoOfAResetStillHasItsFile(app, editor):
    undoStack = app.activeProject.undoStack
    saveMask(editor, "a.png")
    undoStack.push(ResetCommand(editor.node.attribute("data")))
    save(editor, '{"image": "masks/a.png"}', reload=True)  # The user keeps the work.
    editor.launch()
    saveMask(editor, "b.png")
    assert getMasks(editor) == ["b.png"]
    for _ in range(3):  # The two saves, then the reset.
        undoStack.undo()
    assert savedData(editor) == '{"image": "masks/a.png"}'
    assert readData(editor.node, "masks/a.png") == b"a.png"


def testUndoStepsShareTheFilesThatDidNotChange(app, editor):
    undoStack = app.activeProject.undoStack
    saveMask(editor, "a.png")
    receive(editor, "file", b"b.png", name="masks/b.png")
    save(editor, '["masks/a.png", "masks/b.png"]')
    (_, first), (_, second) = (undoStack.command(index)._after for index in range(2))
    assert list(second) == ["masks/a.png", "masks/b.png"]
    assert first["masks/a.png"] is second["masks/a.png"]


def testFilesReadOneByOneAreParsedOnce(editor):
    files = {f"{index}.png": b64encode(bytes([index])).decode() for index in range(3)}
    editor.node.attribute("masks").value = json.dumps(files)
    dataEmbedding._parseFiles.cache_clear()
    contents = [readData(editor.node, f"masks/{index}.png") for index in range(3)]
    assert contents == [b"\x00", b"\x01", b"\x02"]
    assert dataEmbedding._parseFiles.cache_info().misses == 1


def testRefusedSaveKeepsTheFilesOfTheNode(editor):
    saveMask(editor, "a.png")
    receive(editor, "file", b"b.png", name="masks/b.png")
    save(editor, "{masks/b.png")
    assert editor.sent[-1][0] == "refused" and getMasks(editor) == ["a.png"]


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


def testEditorStartsWithThePythonOfThePlugin(editor, monkeypatch, tmp_path):
    isWindows = sys.platform == "win32"
    python = tmp_path / "venv" / ("Scripts/python.exe" if isWindows else "bin/python")
    python.parent.mkdir(parents=True)
    python.touch(mode=0o755)
    provider = editor.node.nodeDesc.provider
    # Meshroom gives this folder on Windows too.
    monkeypatch.setattr(provider, "runtimeEnv", {"PATH": str(tmp_path / "venv" / "bin")})
    programs = []
    editor.start = lambda program, arguments: programs.append(Path(program))
    editor.launch()
    python.unlink()
    editor.launch()  # Qt reports that it is missing.
    assert programs == [python, Path("python")]


def testEditorThatCannotStartIsForgotten(editor, monkeypatch):
    errors = []
    editor.showError = errors.append
    editor.start = lambda program, arguments: QProcess.start(editor, "missingProgram")
    del editor.waitForStarted
    monkeypatch.setattr(launcher, "_editors", [editor])
    editor.launch()
    assert errors and launcher._editors == []


# An editor without a window. It adds a file to those of the node, and prints during the save.
EDITOR = """
import json
import sys
from PySide6.QtCore import QCoreApplication
from mrUiLibrary import Session
app = QCoreApplication([])
session = Session(sys.argv[1])
old = json.loads(session.data)

def toText(work):
    print("no end of line", end="")
    return json.dumps([*old, session.writeData("masks", session.readData(old[0]) * 2, ".png")])

session.saved.connect(lambda: print("node has", session.data))
session.shown.connect(app.quit)
session.startWork(1, toText)
session.save()
app.exec()
"""


def testEditorReadsAndSavesInAnotherProcess(editor, monkeypatch, caplog):
    caplog.set_level(logging.INFO)
    monkeypatch.setattr(launcher, "_editors", [editor])
    provider = editor.node.nodeDesc.provider
    monkeypatch.setattr(provider, "runtimeEnv",
                        {**os.environ, "PYTHONPATH": str(Path(__file__).parents[2])})
    mask = bytes(range(256)) * 10000
    editor.node.attribute("data").value = '["masks/a.png"]'
    editor.node.attribute("masks").value = json.dumps({"a.png": b64encode(mask).decode()})
    editor.channel = None
    editor.start = lambda program, arguments: QProcess.start(
        editor, sys.executable, ["-c", EDITOR, arguments[-1]])
    del editor.waitForStarted
    editor.launch()
    waitUntil(lambda: "node has" in caplog.text)
    first, second = json.loads(savedData(editor))
    assert first == "masks/a.png" and readData(editor.node, first) == mask
    assert readData(editor.node, second) == mask * 2
    assert "no end of line" in caplog.text
    editor.bringForward()
    waitUntil(lambda: launcher._editors == [])  # The window has closed.
