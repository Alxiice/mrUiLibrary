import QtQuick

/**
 * Dialog that asks before closing a window with unsaved changes.
 */

AlertDialog {
    id: root

    required property Window window
    required property bool isUnsaved

    property bool canLoseChanges: false  // True when the user accepts it.

    level: "warning"
    title: "Close without saving?"
    description: "The last changes are not in the node of Meshroom. Closing loses them."

    buttons: [
        BarButton {
            objectName: "discardButton"
            text: "Discard Changes"
            onClicked: {
                root.canLoseChanges = true
                root.window.close()
            }
        },
        BarButton {
            objectName: "cancelButton"
            text: "Cancel"
            highlighted: true
            onClicked: root.close()
        }
    ]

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
