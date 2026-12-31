import QtQuick
import QtQuick.Controls

/**
 * Text and progress of a `BackgroundTask`, visible while it runs.
 */

Column {
    id: root

    required property var task

    width: 220
    spacing: 10
    visible: task.isRunning

    Label {
        width: parent.width
        horizontalAlignment: Text.AlignHCenter
        elide: Text.ElideRight
        text: root.task.text
    }

    Rectangle {
        width: parent.width
        height: 4
        radius: 2
        color: palette.base

        Rectangle {
            objectName: "progressLine"
            width: parent.width * Math.min(root.task.progress, 1)
            height: parent.height
            radius: 2
            color: palette.highlight
        }
    }
}
