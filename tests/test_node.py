"""Tests of the node of the demos in the code of Meshroom. They are skipped without it."""
import json
import os
import sys
from functools import partial
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtGui import QImage, QUndoStack
from PySide6.QtTest import QTest

if "MESHROOM_INSTALL_DIR" not in os.environ:
    pytest.skip("The code of Meshroom is needed.", allow_module_level=True)

from meshroom.core.graph import Graph  # noqa: E402

from demo.painting import Stroke, addStroke, fromJson, toJson  # noqa: E402
from fakeChannel import FakeChannel, receive  # noqa: E402
from mrUiLibrary.nodeLink import launcher  # noqa: E402
from mrUiLibrary.nodeLink.dataEmbedding import readData  # noqa: E402
from test_backgroundTask import waitUntil  # noqa: E402

RED = "#ff0000"


@pytest.fixture(scope="module")
def plugin():
    """Load the example plugin, like Meshroom does."""
    import meshroom.core
    os.environ["MESHROOM_PLUGINS_PATH"] = str(Path(__file__).parents[1] / "example")
    meshroom.core.initPlugins()


@pytest.fixture
def node(plugin, app, monkeypatch):
    """A node in a fake scene."""
    graph = Graph("test")
    errors = []
    scene = SimpleNamespace(graph=graph, undoStack=QUndoStack(), errors=errors,
                            error=SimpleNamespace(emit=errors.append))
    monkeypatch.setattr(app, "activeProject", scene, raising=False)
    return graph.addNewNode("UiDemo")


@pytest.fixture
def paintNode(node):
    """A node with a painting, in a project that was never saved."""
    paintNode = node.graph.addNewNode("PaintDemo")
    paint(paintNode, "red")
    return paintNode


def paint(node, color):
    """Add a stroke to the node, like its editor."""
    editor = launcher.Editor(node, "demo.paint", [], "painting", ["images", "strokes"])
    editor.start = lambda program, arguments: None
    editor.waitForStarted = lambda: True
    editor.launch()
    editor.channel = FakeChannel()

    def writeData(attributeName, content, extension):
        name = f"{attributeName}/{sha256(content).hexdigest()}{extension}"
        receive(editor, "file", content, name=name)
        return name

    painting = fromJson(node.painting.value, partial(readData, node))
    text = toJson(addStroke(painting, Stroke(color, ((100, 100),))), writeData)
    receive(editor, "save", text.encode(), reload=False)
    assert editor.channel.sent == [("saved", {}, b"")]


def compute(node):
    """Return the color that the node draws."""
    Path(node.internalFolder).mkdir(parents=True)
    node.nodeDesc.processChunk(SimpleNamespace(node=node))
    return QImage(node.output.value).pixelColor(100, 100).name()


def findEditors(app):
    """Return the running processes that Meshroom has started."""
    from PySide6.QtCore import QProcess
    return app.findChildren(QProcess)


def click(node, button):
    node.onAttributeClicked(node.attribute(button))


def testLayersRefuseACutText(node):
    node.layers.value = "[]"
    with pytest.raises(ValueError):
        node.layers.value = "["
    assert node.layers.value == "[]"


def testEachButtonOpensOneWindow(app, node):
    buttons = ["openComponents", "openSquare", "openLayers", "openPlainWindow"]
    try:
        for button in buttons + buttons:
            click(node, button)
        QTest.qWait(3000)  # A demo with an error would stop.
        editors = findEditors(app)
        assert [editor.state().name for editor in editors] == ["Running"] * 4
        assert [editor.errors for editor in editors if "Error" in editor.errors] == []
        # These tests run in the venv of the example.
        assert {Path(editor.program()).parent for editor in editors} == {
            Path(sys.executable).parent}
    finally:
        for editor in findEditors(app):
            editor.finished.disconnect()
            editor.kill()
            editor.waitForFinished()


def testEditorReloadsWithTheChangedNode(app, node):
    click(node, "openLayers")
    editor = findEditors(app)[-1]
    errors = []
    editor.showError = errors.append
    try:
        waitUntil(lambda: editor.channel is not None)
        assert editor._save("[]") is None
        editor._checkNode()  # The saved data is not an input.
        assert editor.nodeState == "same"
        node.background.value = "#ffffff"
        assert editor._save("[1]") == "The node has changed."
        first = editor.processId()
        editor._reload()
        QTest.qWait(3000)  # A demo with an error would stop.
        assert editor.processId() not in (0, first)
        assert (editor.identity["inputs"], editor.identity["data"]) == (
            {"background": "#ffffff"}, "[]")
        assert editor.state().name == "Running" and errors == []
    finally:
        editor.kill()
        editor.waitForFinished()


def testNodeWithoutAPaintingComputesABlankImage(node, tmp_path):
    node.graph.cacheDir = str(tmp_path)
    assert compute(node.graph.addNewNode("PaintDemo")) == "#e8e4da"


def testPaintingIsInTheProjectFile(paintNode, tmp_path):
    uid = paintNode._uid
    paintNode.graph.save(str(tmp_path / "scene.mg"))
    assert paintNode._uid == uid  # Saving the project does not make it compute again.
    (tmp_path / "other").mkdir()
    (tmp_path / "scene.mg").rename(tmp_path / "other" / "moved.mg")
    loaded = Graph("loaded")
    loaded.load(str(tmp_path / "other" / "moved.mg"))
    node = loaded.node(paintNode.name)
    assert node._uid == uid and compute(node) == RED
    paint(paintNode, "blue")
    assert paintNode._uid != uid


def testPaintingFollowsACopyAndAnImport(paintNode, tmp_path):
    paintNode.graph.save(str(tmp_path / "scene.mg"))
    (copy,), = paintNode.graph.duplicateNodes([paintNode]).values()
    other = Graph("other")
    other.cacheDir = str(tmp_path / "otherCache")
    imported, = [node for node in other.importGraphContentFromFile(str(tmp_path / "scene.mg"))
                 if node.nodeType == "PaintDemo"]
    assert compute(copy) == compute(imported) == RED


def testSaveAndResetAreUndoneInMeshroom(app, node):
    from meshroom.ui.commands import SetAttributeCommand, UndoStack
    undoStack = app.activeProject.undoStack = UndoStack()
    paintNode = node.graph.addNewNode("PaintDemo")
    paint(paintNode, "red")
    text, strokes = paintNode.painting.value, paintNode.strokes.value
    undoStack.tryAndPush(SetAttributeCommand(node.graph, paintNode.painting, ""))
    paint(paintNode, "blue")
    assert len(json.loads(paintNode.strokes.value)) == 1 and paintNode.strokes.value != strokes
    undoStack.undo()
    undoStack.undo()
    assert (paintNode.painting.value, paintNode.strokes.value) == (text, strokes)
    undoStack.undo()
    assert paintNode.painting.value == paintNode.strokes.value == ""


def testSaveOnlyAddsTheNewStroke(app, paintNode):
    undoStack = app.activeProject.undoStack
    paint(paintNode, "blue")
    (_, first), (_, second) = (undoStack.command(index)._after for index in range(2))
    assert len(first) == 2 and len(second) == 3  # The image, and the strokes.
    assert all(second[name] is content for name, content in first.items())


def testFilesAreHiddenInMeshroom(paintNode):
    for files in (paintNode.images, paintNode.strokes):
        assert not files.enabled and not files.invalidate
        # Another class would prevent Meshroom from opening the project without the plugin.
        assert type(files.desc).__name__ == "StringParam"


def testRealEditorOpensThePaintingOfANewProject(app, paintNode):
    click(paintNode, "edit")
    editor = findEditors(app)[-1]
    errors = []
    editor.showError = errors.append
    try:
        QTest.qWait(3000)  # A painting that it cannot read would stop it.
        assert editor.state().name == "Running" and errors == []
    finally:
        editor.kill()
        editor.waitForFinished()


def testInvalidLayersAreReported(app, node):
    node.layers.value = json.dumps([{"size": 1}])
    click(node, "openLayers")
    editor = findEditors(app)[-1]
    messages = []
    editor.showError = messages.append
    waitUntil(lambda: messages)
    assert "Invalid layers" in messages[0]
