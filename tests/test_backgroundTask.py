"""Tests of the work done in the background."""
import threading

import pytest
from PySide6.QtTest import QTest

from mrUiLibrary import BackgroundTask


@pytest.fixture
def task(app):
    return BackgroundTask()


def waitUntil(isDone):
    for _ in range(500):
        if isDone():
            return
        QTest.qWait(10)
    raise TimeoutError


def waitForEnd(task):
    waitUntil(lambda: not task.isRunning)


def testResultComesBackToTheThreadOfTheWindow(task):
    threads, results = [], []

    def work(report):
        threads.append(threading.current_thread())
        return "mesh"

    def onDone(result):
        threads.append(threading.current_thread())
        results.append((result, task.isRunning))

    task.run(work, onDone)
    assert task.isRunning
    waitForEnd(task)
    assert results == [("mesh", False)]
    assert threads[0] is not threading.main_thread() and threads[1] is threading.main_thread()


def testProgressIsShownThenHidden(task, openQml):
    window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                     "required property QtObject task\n"
                     "title: `${progress.visible} ${task.text} ${task.progress}`\n"
                     "TaskProgress { id: progress; task: root.task } }", task=task)
    mayEnd = threading.Event()

    def work(report):
        report(0.5, "Loading textures")
        mayEnd.wait(5)

    task.run(work, lambda result: None)
    waitUntil(lambda: window.title() == "true Loading textures 0.5")
    mayEnd.set()
    waitForEnd(task)
    assert window.title().startswith("false")


def testSecondWorkIsRefusedWhileOneRuns(task):
    mayEnd = threading.Event()
    results = []
    task.run(lambda report: mayEnd.wait(5), results.append)
    with pytest.raises(RuntimeError):
        task.run(lambda report: "second work", results.append)
    assert task.isRunning
    mayEnd.set()
    waitForEnd(task)
    assert results == [True]


def testErrorEndsTheWork(task, monkeypatch):
    errors, results = [], []
    monkeypatch.setattr(threading, "excepthook", lambda error: errors.append(error.exc_type))
    task.run(lambda report: 1 / 0, results.append)
    waitForEnd(task)
    waitUntil(lambda: errors)
    assert (errors, results) == ([ZeroDivisionError], [])
    task.run(lambda report: "second work", results.append)
    waitForEnd(task)
    assert results == ["second work"]
