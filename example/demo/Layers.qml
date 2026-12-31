pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import MrUiLibrary

/**
 * Demo that edits a list of layers, like an image editor, and saves it in its node.
 */

EditorWindow {
    id: root

    required property string nodeLabel
    required property var backend
    required property var session
    required property var errors

    readonly property bool unsaved: !backend.undoStack.clean

    /// The selected layer, or null without any layer.
    readonly property var selectedLayer: backend.layers[backend.selected] ?? null

    title: `${nodeLabel} - Layers`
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

            BarButton {
                objectName: "failButton"
                text: "Fail"
                description: "Make an error in Python, to see how the window shows it"
                onClicked: root.backend.fail()
            }

            SaveStatus {
                objectName: "saveStatus"
                session: root.session
                unsaved: root.unsaved
                horizontalAlignment: Text.AlignRight
                elide: Text.ElideRight
                Layout.fillWidth: true
            }

            BarButton {
                objectName: "saveButton"
                text: "Save"
                icon.source: Theme.icon("save")
                description: "Put the layers in the node of Meshroom"
                shortcut: "Ctrl+S"
                onClicked: {
                    forceActiveFocus()  // A text box would keep a name that is not saved.
                    root.backend.save()
                }
            }
        }
    }

    BlockedDialog {
        objectName: "blockedDialog"
        window: root
        session: root.session
        onSaveRequested: root.backend.save()
    }

    UnsavedDialog {
        objectName: "unsavedDialog"
        window: root
        unsaved: root.unsaved
    }

    ErrorDialog {
        objectName: "errorDialog"
        errors: root.errors
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Rectangle {
            color: root.backend.background
            clip: true
            Layout.fillWidth: true
            Layout.fillHeight: true

            TapHandler {
                onPressedChanged: {
                    if (pressed)
                        parent.forceActiveFocus()  // Takes the keyboard back from the text boxes.
                }
            }

            // The model is a number, so that a change of a layer does not create the items again.
            Repeater {
                model: root.backend.layers.length

                Rectangle {
                    required property int index
                    readonly property var shownLayer: root.backend.layers[index] ?? null
                    readonly property bool selected: root.backend.selected === index

                    objectName: `square${index}`
                    x: parent.width / 2 - 160 + 60 * index
                    y: parent.height / 2 - 160 + 60 * index
                    z: root.backend.layers.length - index  // The first one is on top.
                    width: 200
                    height: 200
                    color: shownLayer?.color ?? "black"
                    visible: shownLayer?.visible ?? false
                    // The slider shows its value before it is released, without an undo step.
                    opacity: selected && opacitySlider.pressed ? opacitySlider.value
                                                               : shownLayer?.opacity ?? 0
                    border.color: Theme.brightText
                    border.width: selected ? 2 : 0

                    TapHandler {
                        // Keeps the click, so that the squares below do not receive it.
                        gesturePolicy: TapHandler.ReleaseWithinBounds
                        onPressedChanged: {
                            if (pressed) {
                                parent.forceActiveFocus()
                                root.backend.select(parent.index)
                            }
                        }
                    }
                }
            }
        }

        Pane {
            focusPolicy: Qt.ClickFocus
            Layout.preferredWidth: 280
            Layout.fillHeight: true

            ColumnLayout {
                anchors.fill: parent
                spacing: 8

                RowLayout {
                    spacing: 4

                    BarButton {
                        objectName: "newButton"
                        text: "New Layer"
                        icon.source: Theme.icon("plus")
                        description: "Add a layer on top"
                        shortcut: "N"
                        onClicked: root.backend.addLayer()
                    }

                    Item {
                        Layout.fillWidth: true
                    }

                    BarButton {
                        objectName: "upButton"
                        text: "↑"
                        description: "Move the layer up"
                        shortcut: "Ctrl+Up"
                        enabled: root.backend.selected > 0
                        onClicked: root.backend.moveSelected(-1)
                    }

                    BarButton {
                        objectName: "downButton"
                        text: "↓"
                        description: "Move the layer down"
                        shortcut: "Ctrl+Down"
                        enabled: root.selectedLayer !== null
                            && root.backend.selected < root.backend.layers.length - 1
                        onClicked: root.backend.moveSelected(1)
                    }

                    BarButton {
                        objectName: "deleteButton"
                        icon.source: Theme.icon("delete")
                        description: "Delete the layer"
                        shortcut: "Del"
                        enabled: root.selectedLayer !== null
                        onClicked: root.backend.deleteSelected()
                    }
                }

                ListView {
                    model: root.backend.layers.length
                    currentIndex: root.backend.selected
                    highlightMoveDuration: 0
                    boundsBehavior: Flickable.StopAtBounds
                    clip: true
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    ScrollBar.vertical: ScrollBar {}

                    delegate: Rectangle {
                        id: row

                        required property int index
                        readonly property var shownLayer: root.backend.layers[index] ?? null

                        objectName: `row${index}`
                        width: ListView.view.width
                        height: 32
                        color: root.backend.selected === index ? "#2a4a6b" : palette.base

                        TapHandler {
                            onPressedChanged: {
                                if (pressed) {
                                    row.forceActiveFocus()
                                    root.backend.select(row.index)
                                }
                            }
                        }

                        PanelCheckBox {
                            objectName: `visibleBox${row.index}`
                            anchors.verticalCenter: parent.verticalCenter
                            checked: row.shownLayer?.visible ?? false
                            onToggled: root.backend.setVisible(row.index, checked)
                        }

                        Label {
                            anchors.fill: parent
                            anchors.leftMargin: 36
                            text: row.shownLayer?.name ?? ""
                            textFormat: Text.PlainText
                            verticalAlignment: Text.AlignVCenter
                            elide: Text.ElideRight
                        }
                    }
                }

                GridLayout {
                    enabled: root.selectedLayer !== null
                    columns: 2
                    columnSpacing: 12
                    rowSpacing: 8

                    Label {
                        text: "Name"
                    }

                    TextBox {
                        objectName: "nameBox"
                        shown: root.selectedLayer?.name ?? ""
                        description: "Enter applies the name, Escape cancels it"
                        onSubmitted: typed => root.backend.rename(typed)
                        Layout.fillWidth: true
                    }

                    Label {
                        text: "Color"
                    }

                    BarGroup {
                        Repeater {
                            model: root.backend.colors

                            BarButton {
                                id: swatch

                                required property string modelData

                                objectName: modelData
                                description: modelData
                                highlighted: root.selectedLayer?.color === modelData
                                onClicked: root.backend.setColor(modelData)
                                contentItem: Rectangle {
                                    implicitWidth: 18
                                    implicitHeight: 18
                                    radius: 3
                                    color: swatch.modelData
                                }
                            }
                        }
                    }

                    Label {
                        text: "Opacity"
                    }

                    RowLayout {
                        BarSlider {
                            id: opacitySlider
                            objectName: "opacitySlider"
                            value: root.selectedLayer?.opacity ?? 0
                            stepSize: 0.01
                            onPressedChanged: {
                                if (!pressed)
                                    root.backend.setOpacity(value)
                            }
                            Layout.fillWidth: true
                        }

                        NumberBox {
                            objectName: "opacityBox"
                            value: opacitySlider.value
                            decimals: 2
                            description: "From 0 to 1"
                            onEntered: entered => root.backend.setOpacity(entered)
                            Layout.preferredWidth: 50
                        }
                    }
                }
            }
        }
    }
}
