"""Tests of the editor side of the link with Meshroom."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from mrUiLibrary import Session

# An editor without a window, which saves then writes what it receives.
EDITOR = """
import sys
from PySide6.QtCore import QCoreApplication
from mrUiLibrary import Session
app = QCoreApplication([])
session = Session(sys.argv[1])
session.saved.connect(lambda: print("node has", session.data, flush=True))
session.nodeStateChanged.connect(lambda: print("node is", session.nodeState, flush=True))
session.shown.connect(app.quit)
session.listen()
session.save("[1]")
app.exec()
"""


@pytest.fixture
def path(tmp_path):
    """The session file of a new node."""
    path = tmp_path / "session.json"
    path.write_text(json.dumps({"nodeLabel": "Node", "inputs": {"image": "/a.png"}, "data": ""}))
    return path


def testSaveWritesTheDataInTheFile(path, capsys):
    session = Session(path)
    session.save("[1]")
    assert (capsys.readouterr().out, session.isSaving) == ("saved\n", True)
    content = json.loads(path.read_text())
    assert (content["data"], content["inputs"]) == ("[1]", {"image": "/a.png"})
    session.receive("ok")
    assert (session.isSaving, session.saveError, session.data) == (False, "", "[1]")


def testSaveWorksAfterAFailedOne(path):
    session = Session(path)
    path.write_text("")  # What a full disk can leave.
    session.save("[1]")
    assert json.loads(path.read_text())["nodeLabel"] == "Node"


def testChangedNodeAsksForAReload(path, capsys):
    session = Session(path)
    session.receive("changed")
    session.save("[1]")
    session.reload()
    session.receive("same")
    session.save("[1]")
    assert capsys.readouterr().out == "savedForReload\nreload\nsaved\n"


def testFailedSaveSaysWhy(path):
    session = Session(path)
    path.unlink()
    path.mkdir()  # Nothing can be written there.
    session.save("[1]")
    assert session.saveError and not session.isSaving


def testSaveAfterMeshroomIsClosedSaysWhy(path, monkeypatch, capsys):
    session = Session(path)
    with open(os.devnull) as closedInput:
        monkeypatch.setattr(sys, "stdin", closedInput)
        session._readMessages()
    assert "closed" in session.saveError
    session.save("[1]")
    assert "not connected" in session.saveError and not session.isSaving
    assert capsys.readouterr().out == ""  # Writing to a closed Meshroom would be an error.


def testSessionWorksWithoutMeshroom(capsys):
    session = Session()
    session.listen()
    session.save("[1]")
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
