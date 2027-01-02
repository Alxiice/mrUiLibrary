"""Check that the documentation follows the code."""
import json
from pathlib import Path

import pytest

import mrUiLibrary
from pageCode import writeCode

LIBRARY = Path(__file__).parents[1]
REFERENCE = LIBRARY / "docs" / "reference"


def testTutorialEditsAndSavesItsDisc(qmlWarnings, tmp_path, monkeypatch):
    writeCode("firstEditor.md", tmp_path)
    monkeypatch.syspath_prepend(tmp_path)
    from discLib.editor import MAIN_FILE, Backend, toJson
    session = mrUiLibrary.Session()
    backend = Backend(session)
    engine = mrUiLibrary.openWindow(MAIN_FILE, nodeLabel="DrawDisc_1", session=session,
                                    backend=backend)
    backend.previewSize(300)
    backend.setSize(300)
    assert engine.rootObjects()[0].title() == "DrawDisc_1 - Disc"
    assert json.loads(toJson(backend.undoStack.state)) == {"size": 300, "color": "#2a82da"}
    backend.undoStack.undo()
    assert backend.size == 200


@pytest.mark.parametrize("page, names", [
    ("python.md", mrUiLibrary.__all__),
    ("components.md", [path.stem for path in (LIBRARY / "qml" / "MrUiLibrary").glob("*.qml")])])
def testReferenceHasEveryName(page, names):
    titles = [line.strip("# ") for line in (REFERENCE / page).read_text("utf-8").splitlines()
              if line.startswith("##")]
    assert [name for name in names if name not in titles] == []
