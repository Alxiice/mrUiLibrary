"""Tests of the button that chooses a file or a folder, and of its bookmarks."""
import pytest
from PySide6.QtCore import QObject, QPointF, Qt, QUrl
from PySide6.QtTest import QTest

from mrUiLibrary import Bookmarks


@pytest.fixture
def folder(tmp_path):
    """A folder with an image, whose name is hard to read for some code."""
    folder = tmp_path / "Été, #1 100%"
    folder.mkdir()
    (folder / "mask.exr").touch()
    return folder


@pytest.fixture
def openButton(app, openQml):
    """Return a function that shows the button. The title of the window is the chosen path."""
    def openWith(properties=""):
        window = openQml("import QtQuick\nimport MrUiLibrary\nEditorWindow {\nid: root\n"
                         "required property QtObject bookmarks\n"
                         "PathButton { text: 'Choose'; bookmarks: root.bookmarks\n"
                         f"onChosen: path => root.title = path; {properties} }} }}",
                         bookmarks=Bookmarks("test"))
        window.requestActivate()
        assert QTest.qWaitForWindowActive(window)
        return window
    return openWith


def findItem(window, name):
    items = [window.contentItem()]
    for item in items:  # The list grows with the children of each item.
        if item.objectName() == name:
            return item
        items.extend(item.childItems())
    raise LookupError(name)


def click(window, name):
    QTest.qWait(50)  # Places the new items.
    item = findItem(window, name)
    point = item.mapToScene(QPointF(item.width() / 2, item.height() / 2)).toPoint()
    QTest.mouseClick(window, Qt.LeftButton, pos=point)


def accept(window, name, **selection):
    """Choose a path in an open dialog. The one of the tests is made by Qt, not by the system."""
    # `accept` would forget the file, because nobody has clicked it in the list.
    dialog = window.findChild(QObject, name)
    assert dialog.property("visible")
    for key, path in selection.items():
        dialog.setProperty(key, QUrl.fromLocalFile(str(path)))
        QTest.qWait(100)  # The dialog reads the folder.
    dialog.accepted.emit()
    dialog.close()


def testFileIsChosen(openButton, folder):
    window = openButton("extensions: ['png', 'exr']")
    dialog = window.findChild(QObject, "fileDialog")
    assert dialog.property("nameFilters") == ["Files (*.png *.exr)"]
    click(window, "chooseButton")
    accept(window, "fileDialog", currentFolder=folder, selectedFile=folder / "mask.exr")
    assert window.title() == (folder / "mask.exr").as_posix()
    click(window, "chooseButton")  # The next dialog opens in the same folder.
    assert dialog.property("currentFolder").toLocalFile() == folder.as_posix()


def testFolderIsChosen(openButton, folder):
    window = openButton("choosesFolder: true")
    click(window, "chooseButton")
    accept(window, "folderDialog", currentFolder=folder.parent, selectedFolder=folder)
    assert window.title() == folder.as_posix()
    assert Bookmarks("test").getLastFolder() == folder.as_posix()


def testBookmarkIsAddedUsedAndRemoved(openButton, folder):
    window = openButton()
    click(window, "bookmarkButton")
    click(window, "addBookmarkItem")
    accept(window, "bookmarkDialog", currentFolder=folder.parent, selectedFolder=folder)
    assert Bookmarks("test").paths == [folder.as_posix()] and window.title() == ""
    Bookmarks("test").usePath(QUrl.fromLocalFile(str(folder.parent)))  # The last folder changes.
    QTest.qWait(300)  # The dialog and the menu close with an animation.
    click(window, "bookmarkButton")
    click(window, "bookmark0")
    dialog = window.findChild(QObject, "fileDialog")
    assert dialog.property("visible")
    assert dialog.property("currentFolder").toLocalFile() == folder.as_posix()
    dialog.reject()
    QTest.qWait(300)
    click(window, "bookmarkButton")
    click(window, "removeBookmarkButton")
    assert Bookmarks("test").paths == [] and not dialog.property("visible")


def testMenuShowsTheBookmarksOfAnotherEditor(openButton, folder):
    window = openButton()
    Bookmarks("test").add("/other")
    click(window, "bookmarkButton")
    QTest.qWait(50)
    assert findItem(window, "bookmark0").property("modelData") == "/other"


def testTwoEditorsKeepTheBookmarksOfEachOther(app):
    first, second = Bookmarks("test"), Bookmarks("test")
    first.add("/a")
    second.add("/b")
    first.add("/c")
    second.remove("/a")
    second.add("/b")  # It is already there.
    assert first.paths == second.paths == ["/c", "/b"]
    assert Bookmarks("other tool").paths == []


def testBookmarksAreReadFromTheDisk(app, settingsFolder, folder):
    Bookmarks("test").add(str(folder))
    copy = settingsFolder / "mrPlugins" / "copy.ini"  # Qt keeps the first file in memory.
    copy.write_bytes((settingsFolder / "mrPlugins" / "test.ini").read_bytes())
    assert Bookmarks("copy").paths == [str(folder)]
