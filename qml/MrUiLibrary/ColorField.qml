import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs

/**
 * Color of a setting. A click opens the color dialog of Qt.
 *
 * Bind `value` to the backend. It receives `previewed` for each color tried in the dialog, then
 * `edited` once, or `previewCanceled`. They are made for `preview`, `add` and `cancelPreview` of
 * an `UndoStack`.
 */

AbstractButton {
    id: root

    required property color value
    property string description: "Choose a color"

    signal previewed(color value)
    signal edited(color value)
    signal previewCanceled()

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    implicitWidth: 60
    implicitHeight: 28
    opacity: enabled ? 1 : 0.4
    onClicked: {
        dialog.selectedColor = value
        dialog.open()
    }

    background: Rectangle {
        radius: 4
        color: root.value
        border.color: root.hovered ? Theme.brightText : Theme.outline
    }

    ToolTip.text: description
    ToolTip.visible: hovered && description !== ""
    ToolTip.delay: 500

    ColorDialog {
        id: dialog
        objectName: "colorDialog"
        popupType: Popup.Item  // Inside the window, to open faster. It cannot be moved.

        onSelectedColorChanged: {
            if (visible)
                root.previewed(selectedColor)
        }
        onAccepted: root.edited(selectedColor)
        onRejected: root.previewCanceled()
    }
}
