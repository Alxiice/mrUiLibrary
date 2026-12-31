import QtQuick
import QtQuick.Controls

/**
 * Dialog that shows the errors of Python, given by an `ErrorCatcher`.
 */

Dialog {
    id: root

    required property var errors

    anchors.centerIn: parent
    width: 440
    title: "Something went wrong"
    modal: true
    visible: errors.message !== ""
    standardButtons: Dialog.Close
    onClosed: errors.clear()

    Label {
        width: parent.width
        wrapMode: Text.Wrap
        textFormat: Text.PlainText
        text: `${root.errors.message}\n\nThe last action may be incomplete. The log of Meshroom `
            + "has the details."
    }
}
