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

    /// The selected layer, or null without any layer.
    readonly property var selectedLayer: backend.layers[backend.selected] ?? null

    title: `${nodeLabel} - Layers`
    undoStack: backend.undoStack
    minimumWidth: 640
    minimumHeight: 480

    function moveSelected(offset: int) {
        const from = backend.selected
        backend.moveSelected(offset)
        layerList.animateMove(from, from + offset)
    }

    header: Bar {
        RowLayout {
            anchors.fill: parent
            spacing: 8

            UndoButtons {
                undoStack: root.backend.undoStack
            }

            BarButton {
                id: historyButton
                objectName: "historyButton"
                icon.source: Theme.getIcon("history")
                description: "History of the changes"
                checkable: true
                highlighted: checked
            }

            BarButton {
                text: "Fit"
                description: "Show the whole image"
                shortcut: "F"
                onClicked: view.fit()
            }

            BarButton {
                objectName: "loadButton"
                text: "Load"
                icon.source: Theme.getIcon("image")
                description: "Add a layer that takes time to load, in the background"
                enabled: !root.backend.task.isRunning
                onClicked: root.backend.loadLayer()
            }

            BarButton {
                objectName: "failButton"
                text: "Fail"
                description: "Make an error in Python, to see how the window shows it"
                onClicked: root.backend.fail()
            }

            BarButton {
                objectName: "failInBackgroundButton"
                text: "Fail in Background"
                description: "Make an error in the thread of a job"
                enabled: !root.backend.task.isRunning
                onClicked: root.backend.failInBackground()
            }

            SaveStatus {
                objectName: "saveStatus"
                session: root.session
                horizontalAlignment: Text.AlignRight
                elide: Text.ElideRight
                Layout.fillWidth: true
            }

            BarButton {
                objectName: "saveButton"
                text: "Save"
                icon.source: Theme.getIcon("save")
                description: "Put the layers in the node of Meshroom"
                shortcut: "Ctrl+S"
                enabled: !root.session.isSaving
                onClicked: {
                    forceActiveFocus()  // A text box would keep a name that is not saved.
                    root.session.save()
                }
            }
        }
    }

    footer: StatusBar {
        hint: "Zoom: wheel    Pan: middle button    Fit: F"

        Label {
            text: `${Math.round(view.zoom * 100)} %`
        }

        Label {
            objectName: "pixelLabel"
            text: view.hovered ? `${view.pixel.x}, ${view.pixel.y}` : ""
        }
    }

    BlockedDialog {
        objectName: "blockedDialog"
        window: root
        session: root.session
    }

    UnsavedDialog {
        objectName: "unsavedDialog"
        window: root
        isUnsaved: root.session.isUnsaved
    }

    ErrorDialog {
        objectName: "errorDialog"
        errors: root.errors
    }

    TaskProgress {
        x: (view.width - width) / 2
        y: 20
        z: 1  // Above the view.
        task: root.backend.task
    }

    SplitView {
        anchors.fill: parent

        // It only exists while it is open, so that a long history does not slow down the changes.
        Loader {
            active: historyButton.checked
            visible: active
            SplitView.preferredWidth: 200
            SplitView.minimumWidth: 120
            sourceComponent: HistoryPanel {
                objectName: "historyPanel"
                undoStack: root.backend.undoStack
            }
        }

        ImageView {
            id: view
            objectName: "view"
            imageSize: Qt.size(480, 480)
            SplitView.fillWidth: true
            SplitView.minimumWidth: 200

            Rectangle {
                objectName: "canvas"
                anchors.fill: parent
                color: root.backend.background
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
                    opacity: shownLayer?.opacity ?? 0

                    // The border keeps the same width on the screen.
                    Rectangle {
                        anchors.fill: parent
                        visible: parent.selected
                        color: "transparent"
                        border.color: Theme.brightText
                        border.width: 2 / view.zoom
                    }

                    TapHandler {
                        // Keeps the click, so that the squares below do not receive it.
                        gesturePolicy: TapHandler.ReleaseWithinBounds
                        onPressedChanged: {
                            if (pressed)
                                root.backend.select(parent.index)
                        }
                    }
                }
            }
        }

        Pane {
            focusPolicy: Qt.ClickFocus
            padding: 0
            SplitView.preferredWidth: 280
            SplitView.minimumWidth: 240

            ColumnLayout {
                anchors.fill: parent
                spacing: 8

                PanelTitle {
                    text: "Layers"
                    Layout.fillWidth: true
                }

                RowLayout {
                    spacing: 4
                    Layout.leftMargin: 10
                    Layout.rightMargin: 10

                    BarButton {
                        objectName: "newButton"
                        text: "New Layer"
                        icon.source: Theme.getIcon("plus")
                        description: "Add a layer on top"
                        shortcut: "N"
                        onClicked: root.backend.addLayer()
                    }

                    Item {
                        Layout.fillWidth: true
                    }

                    BarButton {
                        objectName: "upButton"
                        icon.source: Theme.getIcon("up")
                        description: "Move the layer up"
                        shortcut: "Ctrl+Up"
                        enabled: root.backend.selected > 0
                        onClicked: root.moveSelected(-1)
                    }

                    BarButton {
                        objectName: "downButton"
                        icon.source: Theme.getIcon("down")
                        description: "Move the layer down"
                        shortcut: "Ctrl+Down"
                        enabled: root.selectedLayer !== null
                            && root.backend.selected < root.backend.layers.length - 1
                        onClicked: root.moveSelected(1)
                    }

                    BarButton {
                        objectName: "deleteButton"
                        icon.source: Theme.getIcon("delete")
                        description: "Delete the layer"
                        shortcut: "Del"
                        enabled: root.selectedLayer !== null
                        onClicked: root.backend.deleteSelected()
                    }
                }

                ReorderList {
                    id: layerList
                    model: root.backend.layers.length
                    selectedIndex: root.backend.selected
                    onMoved: (from, to) => {
                        root.backend.select(from)
                        root.backend.moveSelected(to - from)
                    }
                    Layout.fillWidth: true
                    Layout.fillHeight: true

                    delegate: ReorderRow {
                        id: row

                        readonly property var shownLayer: root.backend.layers[index] ?? null
                        readonly property bool isVisible: shownLayer?.visible ?? false

                        objectName: `row${index}`
                        height: 32

                        TapHandler {
                            onPressedChanged: {
                                if (pressed) {
                                    row.forceActiveFocus()
                                    root.backend.select(row.index)
                                }
                            }
                        }

                        BarButton {
                            objectName: `visibleButton${row.index}`
                            x: 4
                            anchors.verticalCenter: parent.verticalCenter
                            icon.source: Theme.getIcon(row.isVisible ? "visible" : "hidden")
                            description: row.isVisible ? "Hide the layer" : "Show the layer"
                            flat: true
                            onClicked: root.backend.setVisible(row.index, !row.isVisible)
                        }

                        Label {
                            anchors.fill: parent
                            anchors.leftMargin: 42
                            text: row.shownLayer?.name ?? ""
                            textFormat: Text.PlainText
                            verticalAlignment: Text.AlignVCenter
                            elide: Text.ElideRight
                        }
                    }
                }

                PanelTitle {
                    text: root.selectedLayer?.name ?? "No layer"
                    Layout.fillWidth: true
                }

                GridLayout {
                    enabled: root.selectedLayer !== null
                    Layout.margins: 10
                    Layout.topMargin: 0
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

                    ColorField {
                        objectName: "colorField"
                        value: root.selectedLayer?.color ?? "black"
                        onPreviewed: value => root.backend.previewColor(value)
                        onEdited: value => root.backend.setColor(value)
                        onPreviewCanceled: root.backend.undoStack.cancelPreview()
                    }

                    SettingRow {
                        name: "Opacity"
                        nameWidth: 60
                        value: root.selectedLayer?.opacity ?? 0
                        defaultValue: 1
                        onPreviewed: value => root.backend.previewOpacity(value)
                        onEdited: value => root.backend.setOpacity(value)
                        Layout.columnSpan: 2
                        Layout.fillWidth: true
                    }
                }
            }

            // Blocks the panel while a layer loads. The view stays usable.
            LoadingCover {
                running: root.backend.task.isRunning
            }
        }
    }
}
