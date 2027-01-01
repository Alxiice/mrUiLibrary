import QtQuick

/**
 * Dialog that shows the errors of Python, given by an `ErrorCatcher`.
 */

AlertDialog {
    id: root

    required property var errors

    level: "error"
    title: "Something went wrong"
    description: "The last action may be incomplete. The log of Meshroom has more details."
    longDescription: errors.message
    visible: errors.message !== ""
    onClosed: errors.clear()

    buttons: BarButton {
        text: "Close"
        highlighted: true
        onClicked: root.close()
    }
}
