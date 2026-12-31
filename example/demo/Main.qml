pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import MrUiLibrary

/**
 * Window of the demo.
 */

EditorWindow {
    id: root

    required property string nodeLabel
    required property var backend

    title: `${nodeLabel} - mrUiLibrary demo`
    undoStack: backend.undoStack

    Column {
        anchors.centerIn: parent
        spacing: 16

        Rectangle {
            objectName: "square"
            width: 200
            height: 200
            color: root.backend.color
        }

        Row {
            spacing: 8

            Repeater {
                model: ["#2a82da", "#d9534f", "#5cb85c"]

                Button {
                    required property string modelData

                    objectName: modelData
                    palette.button: modelData
                    onClicked: root.backend.setColor(modelData)
                }
            }
        }

        Label {
            text: "Ctrl+Z: undo\nCtrl+Shift+Z: redo\nF11: full screen"
        }
    }
}
