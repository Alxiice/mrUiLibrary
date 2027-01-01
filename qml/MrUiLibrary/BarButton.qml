import QtQuick
import QtQuick.Controls

/**
 * Button of a bar, blue when it is highlighted. Its tooltip shows its shortcut, if any.
 */

ToolButton {
    id: root

    property string description
    property string shortcut
    readonly property color textColor: highlighted ? Theme.brightText : Theme.text

    focusPolicy: Qt.StrongFocus  // Takes the keyboard back from the text boxes.
    implicitHeight: 28
    icon.width: 18
    icon.height: 18
    icon.color: textColor
    opacity: enabled ? 1 : 0.4
    palette.buttonText: textColor
    leftPadding: text ? 10 : 6
    rightPadding: leftPadding

    background: Rectangle {
        implicitWidth: 30
        radius: 4
        border.color: root.visualFocus ? Theme.brightText : "transparent"  // Reached with Tab.
        color: {
            if (root.highlighted)
                return Theme.active
            if (root.down)
                return Theme.controlPressed
            if (root.hovered)
                return Theme.controlHovered
            return root.flat ? "transparent" : Theme.control
        }
    }

    ToolTip.text: shortcut ? `${description} (${shortcut})` : description
    ToolTip.visible: hovered && ToolTip.text !== ""
    ToolTip.delay: 500

    Shortcut {
        sequence: root.shortcut
        // Without the first condition, it would also work while a dialog has the keyboard.
        enabled: root.Window.activeFocusItem !== null && root.enabled && root.visible
        autoRepeat: !root.checkable  // Holding the key would switch it on and off.
        onActivated: root.click()
    }
}
