"""Tests of the editor side of the link with Meshroom."""
import json
import os
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from mrUiLibrary import Session
from test_backgroundTask import waitForEnd

# An editor without a window, which saves then writes what it receives.
EDITOR = """
import json
import sys
from PySide6.QtCore import QCoreApplication
from mrUiLibrary import Session
app = QCoreApplication([])
session = Session(sys.argv[1])
session.saved.connect(lambda: print("node has", session.data, flush=True))
session.nodeStateChanged.connect(lambda: print("node is", session.nodeState, flush=True))
session.shown.connect(app.quit)
session.listen()
session.startWork([1], json.dumps)
session.save()
app.exec()
"""


@pytest.fixture
def path(app, tmp_path):
    """The session file of a new node."""
    path = tmp_path / "session.json"
    path.write_text(json.dumps({"nodeLabel": "Node", "inputs": {"image": "/a.png"}, "data": ""}))
    return path


def save(session, work=None):
    """Save the work, and wait until the thread has written the file."""
    session.setWork(work)
    session.save()
    waitForEnd(session._task)


def testSaveWritesTheDataInTheFile(path, capsys):
    session = Session(path)
    save(session, [1])
    assert (capsys.readouterr().out, session.isSaving) == ("saved\n", True)
    content = json.loads(path.read_text())
    assert (content["data"], content["inputs"]) == ("[1]", {"image": "/a.png"})
    session.receive("ok")
    assert (session.isSaving, session.saveError, session.data) == (False, "", "[1]")


def testWorkIsComparedWithTheOneInTheNode(path):
    session = Session(path)
    unsaved = [session.isUnsaved]
    session.startWork((1,), json.dumps)  # A new node does not have it.
    unsaved.append(session.isUnsaved)
    save(session, (1,))
    session.setWork((2,))  # A change before the answer.
    session.receive("ok")
    unsaved.append(session.isUnsaved)
    session.setWork((1,))
    unsaved.append(session.isUnsaved)
    assert unsaved == [False, True, True, False]


def testWorkOfTheNodeIsSavedAtTheStart(path):
    path.write_text(json.dumps({"data": "[1]"}))
    session = Session(path)
    session.startWork((1,), json.dumps)
    assert not session.isUnsaved
    session.setWork((2,))
    assert session.isUnsaved


def testWorkIsOnlyTurnedIntoTextByASave(path):
    texts = []
    session = Session(path)
    session.startWork(1, lambda work: texts.append(work) or "1")
    session.setWork(2)
    assert session.isUnsaved and texts == []
    save(session, 2)
    assert texts == [2]


def testSecondSaveIsIgnoredDuringTheFirst(path, capsys):
    session = Session(path)
    save(session, [1])
    save(session, [2])
    assert json.loads(path.read_text())["data"] == "[1]"
    session.receive("ok")
    assert session.isUnsaved
    save(session, [2])
    assert json.loads(path.read_text())["data"] == "[2]"
    assert capsys.readouterr().out == "saved\nsaved\n"


def testSaveWorksAfterAFailedOne(path):
    session = Session(path)
    path.write_text("")  # What a full disk can leave.
    save(session, [1])
    assert json.loads(path.read_text())["nodeLabel"] == "Node"


def testChangedNodeAsksForAReload(path, capsys):
    session = Session(path)
    session.receive("changed")
    save(session)
    session.reload()
    session.receive("refused: The node is computing.")
    session.receive("same")
    save(session)
    assert capsys.readouterr().out == "savedForReload\nreload\nsaved\n"


def testFailedSaveSaysWhy(path):
    session = Session(path)
    path.unlink()
    path.mkdir()  # Nothing can be written there.
    save(session)
    assert session.saveError and not session.isSaving


def testWorkWithoutATextEndsTheSave(path, capsys):
    session = Session(path)
    save(session, {1, 2})  # JSON has no sets.
    assert "JSON" in session.saveError and not session.isSaving
    assert capsys.readouterr().out == ""


def testErrorWithoutAMessageEndsTheSave(path, capsys):
    def fail(work):
        raise MemoryError

    session = Session(path)
    session.startWork([1], fail)
    save(session, [2])
    assert session.saveError == "MemoryError: " and session.isUnsaved
    assert capsys.readouterr().out == ""


def testWorkIsTurnedIntoTextInAThread(path):
    threads = []
    session = Session(path)
    session.startWork(1, lambda work: threads.append(threading.current_thread()) or "1")
    save(session, 2)
    assert threads != [threading.current_thread()]


def testNodeChangedDuringASaveDoesNotReload(path, capsys):
    session = Session(path)
    session.save()
    session.receive("changed")  # The user has not accepted to reload.
    waitForEnd(session._task)
    assert capsys.readouterr().out == "saved\n"


def testMeshroomClosedDuringASaveSaysWhy(path, capsys):
    session = Session(path)
    session.startWork([1], json.dumps)
    session.save()
    session.receive("refused: Meshroom is closed.")
    waitForEnd(session._task)
    assert "closed" in session.saveError and capsys.readouterr().out == ""


def testSaveAfterMeshroomIsClosedSaysWhy(path, monkeypatch, capsys):
    session = Session(path)
    with open(os.devnull) as closedInput:
        monkeypatch.setattr(sys, "stdin", closedInput)
        session._readMessages()
    assert "closed" in session.saveError
    session.save()
    assert "not connected" in session.saveError and not session.isSaving
    assert capsys.readouterr().out == ""  # Writing to a closed Meshroom would be an error.


def testSessionWorksWithoutMeshroom(capsys):
    session = Session()
    session.listen()
    session.save()
    assert (session.inputs, session.data, capsys.readouterr().out) == ({}, "", "")
    assert "not connected" in session.saveError


def testMessagesCrossTheProcesses(path):
    folder = Path(__file__).parents[2]
    process = subprocess.Popen([sys.executable, "-c", EDITOR, path], cwd=folder, text=True,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    assert process.stdout.readline() == "saved\n"
    output, _ = process.communicate("ok\nchanged\nsame\nshow\n", timeout=20)
    assert output == "node has [1]\nnode is changed\nnode is same\n"
    assert process.returncode == 0
