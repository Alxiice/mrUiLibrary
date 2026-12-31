import QtQuick
import QtQuick.Controls

/**
 * Dialog that asks before closing a window with unsaved changes.
 */

Dialog {
    id: root

    required property Window window
    required property bool isUnsaved

    property bool canLoseChanges: false  // True when the user accepts it.

    anchors.centerIn: parent
    width: 440
    title: "Close without saving?"
    modal: true
    standardButtons: Dialog.Discard | Dialog.Cancel
    onDiscarded: {
        canLoseChanges = true
        window.close()
    }

    Label {
        width: parent.width
        wrapMode: Text.Wrap
        text: "The last changes are not in the node of Meshroom. Closing loses them."
    }

    Connections {
        target: root.window

        function onClosing(close) {
            if (root.isUnsaved && !root.canLoseChanges) {
                close.accepted = false
                root.open()
            }
        }
    }
}
