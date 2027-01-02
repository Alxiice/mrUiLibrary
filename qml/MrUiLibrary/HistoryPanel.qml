pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

/**
 * Panel with the name of each undo step. A click on one goes back to it, or forward.
 *
 * Put it in a `Loader` that is only active while the panel is open, so that a long history does
 * not slow down the changes.
 */

Pane {
    id: root

    required property var undoStack

    readonly property int currentStep: undoStack?.currentStep ?? 0

    focusPolicy: Qt.ClickFocus  // Takes the keyboard back from the text boxes.
    padding: 0
    background: Rectangle {
        color: palette.window
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 0

        PanelTitle {
            text: "History"
            Layout.fillWidth: true
        }

        // The last step is at the bottom.
        ListView {
            id: list
            objectName: "historyList"

            readonly property var names: root.undoStack?.stepNames ?? []

            // A new model moves the list to the top, so its position is put back.
            onNamesChanged: {
                const position = contentY
                model = names
                contentY = position
                showCurrent()
            }

            // When the panel opens, the rows only follow the height a moment later.
            onHeightChanged: Qt.callLater(showCurrent)

            /// Scroll to the current step, if it is not visible.
            function showCurrent() {
                positionViewAtIndex(root.undoStack?.currentStep ?? 0, ListView.Contain)
            }

            boundsBehavior: Flickable.StopAtBounds
            clip: true
            Layout.fillWidth: true
            Layout.fillHeight: true

            ScrollBar.vertical: ScrollBar {}

            delegate: Rectangle {
                id: row

                required property int index
                required property string modelData

                objectName: `step${index}`
                width: list.width
                height: 26
                color: {
                    if (index === root.currentStep)
                        return Theme.selected
                    return hover.hovered ? Theme.control : "transparent"
                }

                Label {
                    anchors.fill: parent
                    leftPadding: 10
                    rightPadding: 14  // Leaves room for the scroll bar.
                    verticalAlignment: Text.AlignVCenter
                    text: row.modelData
                    textFormat: Text.PlainText
                    elide: Text.ElideMiddle  // Shows the start and the end of a long name.
                    opacity: row.index > root.currentStep ? 0.45 : 1  // The undone steps.
                }

                HoverHandler {
                    id: hover
                }

                TapHandler {
                    onTapped: {
                        root.forceActiveFocus()
                        root.undoStack.setIndex(row.index)
                    }
                }
            }
        }
    }
}
