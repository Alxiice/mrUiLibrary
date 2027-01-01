import QtQuick
import QtQuick.Controls

/**
 * Dialog that blocks the window when the name, the inputs or the saved data of its node change, or
 * when the node is deleted. It closes by itself if the node is back as it was.
 */

AlertDialog {
    id: root

    required property Window window
    required property var session

    readonly property bool isChanged: session.nodeState === "changed"

    level: isChanged ? "warning" : "error"
    title: isChanged ? "The node has changed" : "The node is deleted"
    description: isChanged
        ? "The name, the inputs or the saved data of the node have changed. Do you want to save "
            + "your work in the node? The window then reloads.\n\nUndo the change in Meshroom to "
            + "continue instead."
        : "The node is no longer in the scene. Undo its deletion in Meshroom to continue."
    longDescription: isChanged && session.saveError ? `Not saved: ${session.saveError}` : ""
    closePolicy: Popup.NoAutoClose
    visible: session.nodeState !== "same"

    buttons: [
        BarButton {
            objectName: "reloadButton"
            text: "Don't Save"
            visible: root.isChanged
            enabled: !root.session.isSaving
            onClicked: root.session.reload()
        },
        BarButton {
            objectName: "saveAndReloadButton"
            text: "Save"
            highlighted: true
            visible: root.isChanged
            enabled: !root.session.isSaving
            onClicked: root.session.save()  // Then the window reloads.
        },
        BarButton {
            objectName: "closeButton"
            text: "Close"
            highlighted: true
            visible: !root.isChanged
            onClicked: root.window.close()
        }
    ]
}
