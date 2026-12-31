import QtQuick
import QtQuick.Controls

/**
 * Column on the side of the window, for the tools or anything else.
 */

Pane {
    id: root

    default property alias items: column.data

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    padding: 6
    background: Rectangle {
        color: palette.window
    }
    contentItem: Column {
        id: column
        spacing: 4
    }
}
