import QtQuick
import QtQuick.Controls

/**
 * List whose rows are moved by dragging them. A line shows where the row will go. The delegate is a
 * `ReorderRow`, and all the rows have the same height.
 *
 * It does not change the model: the backend does it when it receives `moved`.
 */

ListView {
    id: root

    /// Index of the selected row, or -1. Bind it to the backend.
    property int selectedIndex: -1
    /// Index of the row that is dragged, or -1.
    property int draggedIndex: -1
    /// Index that the dragged row will have.
    readonly property int targetIndex: gapIndex > draggedIndex ? gapIndex - 1 : gapIndex

    // Space between two rows that is the closest to the mouse: 0 is above the first row.
    readonly property int gapIndex: Math.max(
        0, Math.min(Math.round((mouseY - firstRowY) / rowHeight), count))
    // Position of the mouse among the rows. It also changes when the wheel scrolls.
    readonly property real mouseY: contentY + mapFromItem(null, drag.centroid.scenePosition).y
    // Measured when a drag starts: Qt can move the first row away from 0.
    property real firstRowY: 0
    property real rowHeight: 1  // With the spacing.

    signal moved(int from, int to)

    acceptedButtons: Qt.NoButton  // The list scrolls with the wheel. A drag is for the rows.
    keyNavigationEnabled: false  // The arrow keys would select a row that the backend ignores.
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    highlightMoveDuration: 0
    currentIndex: selectedIndex  // Keeps the selected row visible.
    onModelChanged: currentIndex = Qt.binding(() => selectedIndex)  // Qt has put it back to 0.
    onCountChanged: draggedIndex = -1  // Stops the drag, because its row may have another index.

    ScrollBar.vertical: ScrollBar {}

    function startDrag(index: int) {
        const row = itemAtIndex(index)
        if (!row)
            return  // The mouse is between two rows.
        rowHeight = row.height + spacing
        firstRowY = row.y - index * rowHeight
        draggedIndex = index
    }

    // The coordinates of these two are those of the rows, even when the list is scrolled.
    DragHandler {
        id: drag
        target: null
        xAxis.enabled: false
        onActiveChanged: {
            if (active) {
                root.startDrag(root.indexAt(0, centroid.pressPosition.y))
                return
            }
            const from = root.draggedIndex
            const to = root.targetIndex
            root.draggedIndex = -1
            if (from !== -1 && from !== to)
                root.moved(from, to)
        }
    }

    Rectangle {
        objectName: "dropLine"
        y: Math.min(root.firstRowY + root.gapIndex * root.rowHeight,
                    root.originY + root.contentHeight - height)
        z: 2  // Above the rows.
        width: root.width
        height: 2
        color: palette.highlight
        visible: root.draggedIndex !== -1 && root.draggedIndex !== root.targetIndex
    }
}
