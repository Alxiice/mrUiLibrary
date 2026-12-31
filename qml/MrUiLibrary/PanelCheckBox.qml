import QtQuick
import QtQuick.Controls

/**
 * Checkbox that is easy to see on the dark panels.
 */

CheckBox {
    id: root

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    spacing: 8

    indicator: Rectangle {
        x: root.leftPadding
        y: (root.height - height) / 2
        implicitWidth: 16
        implicitHeight: 16
        radius: 3
        opacity: root.enabled ? 1 : 0.4
        color: root.checked ? Theme.active : "transparent"
        border.color: root.checked ? Theme.active : Theme.outline

        Label {
            anchors.centerIn: parent
            text: "✓"
            color: Theme.brightText
            visible: root.checked
        }
    }
}
