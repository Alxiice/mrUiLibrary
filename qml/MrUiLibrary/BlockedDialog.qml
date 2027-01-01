import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

/**
 * Dialog that blocks the window when the name, the inputs or the saved data of its node change, or
 * when the node is deleted. It closes by itself if the node is back as it was.
 */

Dialog {
    id: root

    required property Window window
    required property var session

    readonly property bool isChanged: session.nodeState === "changed"

    /// The user wants to keep the work. The plugin calls `session.save`, and the window reloads.
    signal saveRequested

    anchors.centerIn: parent
    width: 440
    title: isChanged ? "The node has changed" : "The node is deleted"
    modal: true  // This also blocks the shortcuts of the window.
    closePolicy: Popup.NoAutoClose
    visible: session.nodeState !== "same"
    // Not standard buttons, which would close this dialog even if the save fails.
    footer: Pane {
        background: null  // It would hide the border of the dialog.

        RowLayout {
            anchors.right: parent.right
            enabled: !root.session.isSaving

            Button {
                objectName: "saveAndReloadButton"
                text: "Save"
                visible: root.isChanged
                onClicked: root.saveRequested()
            }

            Button {
                objectName: "reloadButton"
                text: "Don't Save"
                visible: root.isChanged
                onClicked: root.session.reload()
            }

            Button {
                objectName: "closeButton"
                text: "Close"
                visible: !root.isChanged
                onClicked: root.window.close()
            }
        }
    }

    ColumnLayout {
        width: parent.width
        spacing: 12

        Label {
            wrapMode: Text.Wrap
            text: root.isChanged
                ? "The name, the inputs or the saved data of the node have changed. Do you want to "
                    + "save your work in the node? The window then reloads.\n\nUndo the change in "
                    + "Meshroom to continue instead."
                : "The node is no longer in the scene. Undo its deletion in Meshroom to continue."
            Layout.fillWidth: true
        }

        Label {
            visible: root.isChanged && root.session.saveError !== ""
            wrapMode: Text.Wrap
            text: `Not saved: ${root.session.saveError}`
            Layout.fillWidth: true
        }
    }
}
