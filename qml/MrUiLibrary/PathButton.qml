pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs

/**
 * Button to choose a file or a folder with the dialog of the system. The menu next to it has the
 * bookmarks of the user for this tool, and opens the dialog in one of them.
 */

BarGroup {
    id: root

    required property string text
    /// A `Bookmarks`. Several buttons can share it.
    required property var bookmarks
    property string description
    /// Choose a folder instead of a file.
    property bool choosesFolder: false
    /// The files to show, like ["png", "exr"]. Without any, all of them are shown.
    property list<string> extensions

    /// The path uses `/` on every system.
    signal chosen(string path)

    /// Open the dialog in a folder. The default one is the last that the user has used.
    function open(folder = bookmarks.getLastFolder()) {
        openDialog(choosesFolder ? folderDialog : fileDialog, folder)
    }

    function openDialog(dialog: var, folder: string) {
        dialog.currentFolder = bookmarks.toUrl(folder)
        dialog.open()
    }

    BarButton {
        objectName: "chooseButton"
        text: root.text
        description: root.description
        onClicked: root.open()
    }

    BarButton {
        objectName: "bookmarkButton"
        icon.source: Theme.getIcon("bookmark")
        description: "Bookmarks"
        onClicked: menu.popup(this, 0, height)
    }

    Menu {
        id: menu
        objectName: "bookmarkMenu"
        width: 340
        onAboutToShow: root.bookmarks.changed()  // Another editor may have changed them.

        MenuItem {
            objectName: "addBookmarkItem"
            text: "Add a folder..."
            onTriggered: root.openDialog(bookmarkDialog, root.bookmarks.getLastFolder())
        }

        MenuSeparator {}

        Repeater {
            model: root.bookmarks.paths

            MenuItem {
                id: item

                required property string modelData
                required property int index

                objectName: `bookmark${index}`
                rightPadding: removeButton.width + 8
                onTriggered: root.open(modelData)

                contentItem: Label {
                    text: item.modelData
                    textFormat: Text.PlainText
                    elide: Text.ElideMiddle
                    verticalAlignment: Text.AlignVCenter
                }

                BarButton {
                    id: removeButton
                    objectName: "removeBookmarkButton"
                    anchors.right: parent.right
                    height: parent.height
                    icon.source: Theme.getIcon("minus")
                    icon.width: 14
                    icon.height: 14
                    description: "Remove this bookmark"
                    flat: true
                    onClicked: root.bookmarks.remove(item.modelData)
                }
            }
        }
    }

    FileDialog {
        id: fileDialog
        objectName: "fileDialog"
        title: root.text
        nameFilters: root.extensions.length === 0
            ? [] : [`Files (${root.extensions.map(extension => `*.${extension}`).join(" ")})`]
        onAccepted: root.chosen(root.bookmarks.usePath(selectedFile))
    }

    FolderDialog {
        id: folderDialog
        objectName: "folderDialog"
        title: root.text
        onAccepted: root.chosen(root.bookmarks.usePath(selectedFolder))
    }

    FolderDialog {
        id: bookmarkDialog
        objectName: "bookmarkDialog"
        title: "Add a folder to the bookmarks"
        onAccepted: root.bookmarks.add(root.bookmarks.usePath(selectedFolder))
    }
}
