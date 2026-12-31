pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import MrUiLibrary

/**
 * Window of the demo. It edits a square with the components of the library.
 */

EditorWindow {
    id: root

    required property string nodeLabel
    required property var backend

    /// Name of the active tool.
    property string tool: "Select"

    title: `${nodeLabel} - mrUiLibrary demo`
    undoStack: backend.undoStack
    minimumWidth: 640
    minimumHeight: 480

    header: Bar {
        objectName: "topBar"

        RowLayout {
            anchors.fill: parent
            spacing: 8

            UndoButtons {
                undoStack: root.backend.undoStack
            }

            BarGroup {
                Repeater {
                    model: [
                        { name: "Blue", color: "#2a82da", shortcut: "1" },
                        { name: "Red", color: "#d9534f", shortcut: "2" },
                        { name: "Green", color: "#5cb85c", shortcut: "3" }
                    ]

                    BarButton {
                        required property var modelData

                        objectName: `${modelData.name}Button`
                        text: modelData.name
                        description: `Make the square ${modelData.name.toLowerCase()}`
                        shortcut: modelData.shortcut
                        highlighted: root.backend.color === modelData.color
                        onClicked: root.backend.setColor(modelData.color)
                    }
                }
            }

            // A setting of the view, so it is not in the undo stack.
            LevelControl {
                id: gainControl
                name: "Gain"
                minimum: 0.01
            }

            Item {
                Layout.fillWidth: true
            }
        }
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        ToolPanel {
            objectName: "toolPanel"
            Layout.fillHeight: true

            Repeater {
                model: [
                    { name: "Select", icon: "select", shortcut: "Q",
                      description: "Do nothing to the square" },
                    { name: "Larger", icon: "plus", shortcut: "+",
                      description: "Click the square to make it larger" },
                    { name: "Smaller", icon: "minus", shortcut: "-",
                      description: "Click the square to make it smaller" }
                ]

                BarButton {
                    required property var modelData

                    objectName: `${modelData.name}Tool`
                    icon.source: Theme.icon(modelData.icon)
                    description: modelData.description
                    shortcut: modelData.shortcut
                    highlighted: root.tool === modelData.name
                    onClicked: root.tool = modelData.name
                }
            }

            Rectangle {
                width: parent.width
                height: 1
                color: Theme.separator
            }

            BarButton {
                objectName: "fullScreenButton"
                icon.source: Theme.icon("fullScreen")
                description: "Full screen (F11)"
                highlighted: root.visibility === Window.FullScreen
                onClicked: root.toggleFullScreen()
            }
        }

        Rectangle {
            color: "#16181a"
            clip: true
            Layout.fillWidth: true
            Layout.fillHeight: true

            TapHandler {
                onPressedChanged: {
                    if (pressed)
                        parent.forceActiveFocus()  // Takes the keyboard back from the text boxes.
                }
            }

            Rectangle {
                objectName: "square"
                anchors.centerIn: parent
                width: root.backend.size
                height: root.backend.size
                visible: root.backend.visible
                color: Qt.lighter(root.backend.color, gainControl.value)

                Label {
                    anchors.centerIn: parent
                    text: root.backend.name
                }

                TapHandler {
                    enabled: root.tool !== "Select"
                    onTapped: root.backend.setSize(
                        root.backend.size + (root.tool === "Larger" ? 20 : -20))
                }
            }
        }

        Pane {
            objectName: "settings"
            focusPolicy: Qt.ClickFocus
            Layout.preferredWidth: 220
            Layout.fillHeight: true

            GridLayout {
                width: parent.width
                columns: 2
                columnSpacing: 12
                rowSpacing: 8

                Label {
                    text: "Name"
                }

                TextBox {
                    objectName: "nameBox"
                    shown: root.backend.name
                    description: "Enter applies the name, Escape cancels it"
                    onSubmitted: typed => root.backend.setName(typed)
                    Layout.fillWidth: true
                }

                Label {
                    text: "Size"
                }

                NumberBox {
                    objectName: "sizeBox"
                    value: root.backend.size
                    description: "From 20 to 400"
                    onEntered: value => root.backend.setSize(value)
                    Layout.preferredWidth: 60
                }

                PanelCheckBox {
                    objectName: "visibleBox"
                    text: "Visible"
                    checked: root.backend.visible
                    leftPadding: 0
                    onToggled: root.backend.setVisible(checked)
                    Layout.column: 1
                    Layout.row: 2
                }
            }
        }
    }

    footer: Bar {
        RowLayout {
            anchors.fill: parent
            spacing: 8

            Label {
                text: `Active tool: ${root.tool}`
                Layout.fillWidth: true
            }

            Label {
                text: "Icons of the library:"
            }

            BarGroup {
                Repeater {
                    model: ["delete", "fullScreen", "minus", "plus", "redo", "save", "select",
                            "undo"]

                    BarButton {
                        required property string modelData

                        icon.source: Theme.icon(modelData)
                        description: modelData
                        flat: true
                    }
                }
            }
        }
    }
}
