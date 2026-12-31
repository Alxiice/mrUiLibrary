import QtQuick
import QtQuick.Controls

/**
 * Slider of a bar. A blue line goes from its origin to the value. A double click asks for the
 * default value, which the slider does not know.
 */

Slider {
    id: root

    property real origin: (from + to) / 2  // Value where the line starts.

    signal resetRequested()

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    implicitWidth: 140
    implicitHeight: 28
    opacity: enabled ? 1 : 0.4

    // Without this, Qt ends a drag when any key is released, like the Ctrl of a shortcut.
    Keys.onReleased: event => event.accepted = mouse.active

    PointHandler {
        id: mouse
    }

    TapHandler {
        // Waits for the release, which also sets the value.
        onDoubleTapped: Qt.callLater(root.resetRequested)
    }

    background: Rectangle {
        x: root.leftPadding
        y: (root.height - height) / 2
        width: root.availableWidth
        height: 4
        radius: 2
        color: palette.base

        Rectangle {
            readonly property real start: (root.origin - root.from) / (root.to - root.from)
                * parent.width
            readonly property real end: root.visualPosition * parent.width

            x: Math.min(start, end)
            width: Math.abs(end - start)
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
