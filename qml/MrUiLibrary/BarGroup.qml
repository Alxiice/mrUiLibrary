import QtQuick
import QtQuick.Controls

/**
 * Dark frame around the buttons that belong together.
 */

Control {
    id: root

    default property alias buttons: row.data

    padding: 2
    background: Rectangle {
        radius: 5
        color: palette.base
    }
    contentItem: Row {
        id: row
        spacing: 2
    }
}
