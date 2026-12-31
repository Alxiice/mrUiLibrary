import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

/**
 * Thin bar at the bottom of the window. Its children are on the left, and a text on the right says
 * how to use the mouse and the keys.
 */

Bar {
    id: root

    property alias hint: hintLabel.text
    default property alias items: row.data

    topPadding: 5
    bottomPadding: 5

    contentItem: RowLayout {
        spacing: 20

        RowLayout {
            id: row
            spacing: 20
        }

        Label {
            id: hintLabel
            horizontalAlignment: Text.AlignRight
            elide: Text.ElideRight
            opacity: 0.7
            Layout.fillWidth: true
        }
    }
}
