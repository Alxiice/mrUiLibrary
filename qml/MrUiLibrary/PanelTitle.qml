import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

/**
 * Title of a section in a panel. Its children, like buttons, are on the right.
 */

Pane {
    id: root

    property alias text: label.text
    default property alias items: row.data

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    implicitHeight: 34
    topPadding: 0
    bottomPadding: 0
    leftPadding: 10
    rightPadding: 10
    background: Rectangle {
        color: Theme.title
    }
    contentItem: RowLayout {
        id: row
        spacing: 4

        Label {
            id: label
            font.bold: true
            textFormat: Text.PlainText
            elide: Text.ElideRight
            Layout.fillWidth: true
        }
    }
}
