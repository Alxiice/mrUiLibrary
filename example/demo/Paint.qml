pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts
import MrUiLibrary

/**
 * Demo that paints, and keeps its strokes in its node.
 */

EditorWindow {
    id: root

    required property string nodeLabel
    required property var backend
    required property var session

    property color brushColor: "#2a82da"

    title: `${nodeLabel} - Paint`
    undoStack: backend.undoStack
    minimumWidth: 640
    minimumHeight: 480

    header: Bar {
        RowLayout {
            anchors.fill: parent
            spacing: 8

            UndoButtons {
                undoStack: root.backend.undoStack
            }

            ColorField {
                objectName: "brushField"
                value: root.brushColor
                onEdited: value => root.brushColor = value
            }

            SaveStatus {
                session: root.session
                horizontalAlignment: Text.AlignRight
                elide: Text.ElideRight
                Layout.fillWidth: true
            }

            BarButton {
                objectName: "saveButton"
                text: "Save"
                icon.source: Theme.getIcon("save")
                description: "Save the strokes in the node"
                shortcut: "Ctrl+S"
                enabled: !root.session.isSaving
                onClicked: root.session.save()
            }
        }
    }

    footer: StatusBar {
        hint: "Paint: left button    Zoom: wheel    Pan: middle button"
    }

    ImageView {
        id: view
        anchors.fill: parent
        imageSize: Qt.size(image.implicitWidth, image.implicitHeight)

        Image {
            id: image
            objectName: "painting"
            source: root.backend.imageAddress
            cache: false

            MouseArea {
                property point last

                anchors.fill: parent

                function paintTo(x: real, y: real) {
                    root.backend.paintLine(last, Qt.point(x, y), root.brushColor)
                    last = Qt.point(x, y)
                }

                onPressed: mouse => {
                    last = Qt.point(mouse.x, mouse.y)
                    paintTo(mouse.x, mouse.y)
                }
                onPositionChanged: mouse => paintTo(mouse.x, mouse.y)
                onReleased: root.backend.endStroke(root.brushColor)
            }
        }
    }

    BlockedDialog {
        window: root
        session: root.session
    }

    UnsavedDialog {
        window: root
        isUnsaved: root.session.isUnsaved
    }
}
