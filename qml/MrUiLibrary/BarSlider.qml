import QtQuick
import QtQuick.Controls

/**
 * Slider of a bar. A blue line goes from its center to the value.
 */

Slider {
    id: root

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    implicitWidth: 140
    implicitHeight: 28
    opacity: enabled ? 1 : 0.4

    background: Rectangle {
        x: root.leftPadding
        y: (root.height - height) / 2
        width: root.availableWidth
        height: 4
        radius: 2
        color: palette.base

        Rectangle {
            readonly property real end: root.visualPosition * parent.width

            x: Math.min(end, parent.width / 2)
            width: Math.abs(end - parent.width / 2)
            height: parent.height
            color: palette.highlight
        }
    }

    handle: Rectangle {
        x: root.leftPadding + root.visualPosition * (root.availableWidth - width)
        y: (root.height - height) / 2
        width: 12
        height: 12
        radius: 6
        color: root.pressed || root.hovered ? Theme.brightText : Theme.text
    }
}
