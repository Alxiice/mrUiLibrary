"""Tests of the editor side of the link with Meshroom."""
import json
import threading

import pytest

from fakeChannel import openSession, receive
from mrUiLibrary import Session
from test_backgroundTask import waitForEnd


@pytest.fixture
def session(app):
    """The session of an editor that is open on a new node."""
    return openSession(inputs={"image": "/a.png"}, dataNames=["masks"])


def save(session, work=None):
    """Save the work, and wait until the thread has made the text."""
    session.setWork(work)
    session.save()
    waitForEnd(session._task)


def testSaveSendsTheText(session):
    assert (session.nodeLabel, session.inputs, session.data) == ("Node", {"image": "/a.png"}, "")
    save(session, [1])
    assert session.sent == [("save", {"reload": False}, b"[1]")] and session.isSaving
    receive(session, "saved")
    assert (session.isSaving, session.saveError, session.data) == (False, "", "[1]")


def testWorkIsComparedWithTheOneInTheNode(session):
    unsaved = [session.isUnsaved]
    session.startWork((1,), json.dumps)  # A new node does not have it.
    unsaved.append(session.isUnsaved)
    save(session, (1,))
    session.setWork((2,))  # A change before the answer.
    receive(session, "saved")
    unsaved.append(session.isUnsaved)
    session.setWork((1,))
    unsaved.append(session.isUnsaved)
    assert unsaved == [False, True, True, False]


def testWorkOfTheNodeIsSavedAtTheStart(app):
    session = openSession("[1]")
    session.startWork((1,), json.dumps)
    assert not session.isUnsaved
    session.setWork((2,))
    assert session.isUnsaved


def testWorkIsOnlyTurnedIntoTextByASave(session):
    texts = []
    session.startWork(1, lambda work: texts.append(work) or "1")
    session.setWork(2)
    assert session.isUnsaved and texts == []
    save(session, 2)
    assert texts == [2]


def testSecondSaveIsIgnoredDuringTheFirst(session):
    save(session, [1])
    save(session, [2])
    receive(session, "saved")
    assert session.isUnsaved
    save(session, [2])
    assert [data for _, _, data in session.sent] == [b"[1]", b"[2]"]


def testChangedNodeAsksForAReload(session):
    receive(session, "state", state="changed")
    save(session)
    session.reload()
    receive(session, "refused", reason="The node is computing.")
    assert session.saveError == "The node is computing." and not session.isSaving
    receive(session, "state", state="same")
    save(session)
    assert session.sent == [("save", {"reload": True}, b"null"), ("reload", {}, b""),
                            ("save", {"reload": False}, b"null")]


@pytest.mark.parametrize("toText, error", [
    (json.dumps, "JSON"),  # It has no sets.
    (lambda work: work, "AttributeError"),  # It is not a text.
    (lambda work: {}["missing"], "KeyError")])
def testWorkWithoutATextEndsTheSave(session, toText, error):
    session.startWork({1, 2}, toText)
    save(session, {1, 2})
    assert error in session.saveError and not session.isSaving and session.isUnsaved
    assert session.sent == []


def testErrorWithoutAMessageEndsTheSave(session):
    def fail(work):
        raise MemoryError

    session.startWork([1], fail)
    save(session, [2])
    assert session.saveError == "MemoryError: " and session.sent == []


def testNewFilesAreSentOnceAndBeforeTheText(session):
    session.startWork(b"", lambda work: json.dumps(session.writeData("masks", work, ".png")))
    for work in (b"red", b"blue", b"red"):  # Like an undo of the second stroke.
        save(session, work)
        receive(session, "saved")
    assert [(kind, data) for kind, _, data in session.sent if kind == "file"] == [
        ("file", b"red"), ("file", b"blue")]
    assert [kind for kind, _, _ in session.sent] == ["file", "save", "file", "save", "save"]
    name = session.sent[0][1]["name"]
    assert name.startswith("masks/") and name.endswith(".png")
    assert json.loads(session.data) == name and session.readData(name) == b"red"


def testFilesOfTheNodeAreReadAndNotSentAgain(session):
    session.startWork(b"", lambda work: json.dumps(session.writeData("masks", work, ".png")))
    save(session, b"red")
    name = session.sent[0][1]["name"]
    again = openSession(json.dumps(name), dataNames=["masks"])
    receive(again, "file", b"red", name=name)
    assert again.readData(name) == b"red"
    again.startWork(b"", lambda work: json.dumps(again.writeData("masks", work, ".png")))
    save(again, b"red")
    assert [kind for kind, _, _ in again.sent] == ["save"]


def testMissingFileSaysWhy(session):
    with pytest.raises(FileNotFoundError, match="'Node' does not have the file 'masks/a.png'"):
        session.readData("masks/a.png")


def testFileOfAFailedSaveIsSentByTheNextOne(session):
    def fail(work):
        session.writeData("masks", work, ".png")
        raise ValueError

    session.startWork(b"", fail)
    save(session, b"red")
    assert session.sent == []
    session.startWork(b"", lambda work: json.dumps(session.writeData("masks", work, ".png")))
    save(session, b"red")
    assert [kind for kind, _, _ in session.sent] == ["file", "save"]


def testFileForAnUnknownAttributeSaysWhy(session):
    session.startWork(b"", lambda work: session.writeData("images", work, ".png"))
    save(session, b"red")
    assert "dataNames" in session.saveError


def testWorkIsTurnedIntoTextInAThread(session):
    threads = []
    session.startWork(1, lambda work: threads.append(threading.current_thread()) or "1")
    save(session, 2)
    assert threads != [threading.current_thread()]


def testNodeChangedDuringASaveDoesNotReload(session):
    session.save()
    receive(session, "state", state="changed")  # The user has not accepted to reload.
    waitForEnd(session._task)
    assert session.sent == [("save", {"reload": False}, b"null")]


def testMeshroomClosedDuringASaveSaysWhy(session):
    session.startWork([1], json.dumps)
    session.save()
    session._onClosed()
    waitForEnd(session._task)
    assert "closed" in session.saveError and session.sent == []


def testSaveAfterMeshroomIsClosedSaysWhy(session):
    session._channel.isOpen = False
    session.save()
    assert "not connected" in session.saveError and not session.isSaving and session.sent == []


def testSessionWorksWithoutMeshroom(app):
    session = Session()
    session.save()
    assert (session.inputs, session.data) == ({}, "")
    assert "not connected" in session.saveError


def testEditorThatCannotConnectSaysWhy(app):
    with pytest.raises(OSError, match="did not send the node"):
        Session("missingServer")
