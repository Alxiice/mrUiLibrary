"""Tests of the node of the demos in the code of Meshroom. They are skipped without it."""
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtGui import QUndoStack
from PySide6.QtTest import QTest

if "MESHROOM_INSTALL_DIR" not in os.environ:
    pytest.skip("The code of Meshroom is needed.", allow_module_level=True)

from meshroom.core.graph import Graph  # noqa: E402

from test_backgroundTask import waitUntil  # noqa: E402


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
    scene = SimpleNamespace(graph=graph, undoStack=QUndoStack(),
                            error=SimpleNamespace(emit=lambda message: errors.append(message)))
    errors = []
    monkeypatch.setattr(app, "activeProject", scene, raising=False)
    return graph.addNewNode("UiDemo")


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


def testInvalidLayersAreReported(app, node):
    node.layers.value = json.dumps([{"size": 1}])
    click(node, "openLayers")
    editor = findEditors(app)[-1]
    messages = []
    editor.showError = messages.append
    waitUntil(lambda: messages)
    assert "Invalid layers" in messages[0]
