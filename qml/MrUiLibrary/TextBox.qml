import QtQuick
import QtQuick.Controls

/**
 * Text box that shows a value. Enter applies the text, if it changed. Leaving the box shows the
 * current value again.
 */

TextField {
    id: root

    required property string shown
    property string description

    signal submitted(string typed)

    text: shown
    leftPadding: 8
    rightPadding: 8
    background: Rectangle {
        implicitHeight: 28
        radius: 4
        color: palette.base
        border.color: root.activeFocus ? palette.highlight : "transparent"
    }
    ToolTip.text: description
    ToolTip.visible: hovered && description !== ""
    ToolTip.delay: 500

    onTextEdited: text = text  // Removes the binding: a new value must not replace the typing.

    // Losing the focus also gives the keyboard back to the shortcuts.
    onAccepted: {
        if (text !== shown)
            submitted(text)
        focus = false
    }
    Keys.onEscapePressed: focus = false
    // These keys can also be shortcuts of the window. The box goes first.
    Keys.onShortcutOverride: event => {
        if ([Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape].includes(event.key))
            event.accepted = true
    }
    onActiveFocusChanged: {
        // A menu or another window takes the keyboard for a moment, so the typed text stays.
        if (focusReason === Qt.PopupFocusReason || focusReason === Qt.ActiveWindowFocusReason)
            return
        if (activeFocus)
            Qt.callLater(selectAll)  // The click that gives the focus would undo the selection.
        else
            text = Qt.binding(() => shown)
    }
}
