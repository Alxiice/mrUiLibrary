import QtQuick
import QtQuick.Controls

/**
 * Bar at the top or at the bottom of the window.
 */

ToolBar {
    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    topPadding: 7
    bottomPadding: 7
    leftPadding: 10
    rightPadding: 10
    background: Rectangle {
        color: palette.window
    }
}
