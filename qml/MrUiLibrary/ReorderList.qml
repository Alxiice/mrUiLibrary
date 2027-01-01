import QtQuick
import QtQuick.Controls

/**
 * List whose rows are moved by dragging them. The dragged row follows the mouse, and the others
 * make room for it. The delegate is a `ReorderRow`, and all the rows have the same height.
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
    property real pressY: 0
    // False before a drop, because the rows are then already at the places that they will have.
    property bool isAnimated: false

    signal moved(int from, int to)

    acceptedButtons: Qt.NoButton  // The list scrolls with the wheel. A drag is for the rows.
    keyNavigationEnabled: false  // The arrow keys would select a row that the backend ignores.
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    highlightMoveDuration: 0
    currentIndex: selectedIndex  // Keeps the selected row visible.
    onModelChanged: currentIndex = Qt.binding(() => selectedIndex)  // Qt has put it back to 0.
    onCountChanged: stopDrag()  // Its row may have another index.

    ScrollBar.vertical: ScrollBar {}

    /// Slide the rows after the backend has moved one of them without a drag, as with a button.
    function animateMove(from: int, to: int) {
        measureRows(to)
        slideRow(to, (from - to) * rowHeight)
        const step = Math.sign(to - from)
        for (let index = from; index !== to; index += step)
            slideRow(index, step * rowHeight)
    }

    /// Return the distance between a row and its place during a drag.
    function getShift(index: int): real {
        if (draggedIndex === -1)
            return 0
        if (index === draggedIndex)
            return Math.max(-index * rowHeight,
                            Math.min(mouseY - pressY, (count - 1 - index) * rowHeight))
        if (index > draggedIndex && index <= targetIndex)
            return -rowHeight
        return index < draggedIndex && index >= targetIndex ? rowHeight : 0
    }

    function measureRows(index: int) {
        const row = itemAtIndex(index)
        if (!row)
            return
        rowHeight = row.height + spacing
        firstRowY = row.y - index * rowHeight
    }

    function slideRow(index: int, distance: real) {
        (itemAtIndex(index) as ReorderRow)?.slideFrom(distance)  // No item if it is not visible.
    }

    function startDrag(index: int, mouseY: real) {
        measureRows(index)
        pressY = mouseY
        isAnimated = true
        draggedIndex = index  // It is -1 between two rows.
    }

    function stopDrag() {
        isAnimated = false
        draggedIndex = -1
    }

    // The coordinates of these two are those of the rows, even when the list is scrolled.
    DragHandler {
        id: drag
        target: null
        xAxis.enabled: false
        onActiveChanged: {
            if (active) {
                const y = centroid.pressPosition.y
                root.startDrag(root.indexAt(0, y), y)
                return
            }
            const from = root.draggedIndex
            if (from === -1)
                return
            const to = root.targetIndex
            const distance = root.getShift(from) - (to - from) * root.rowHeight
            root.stopDrag()
            if (from !== to)
                root.moved(from, to)
            root.forceLayout()  // The model may have created the rows again.
            root.slideRow(to, distance)
        }
    }

    // Shows where the row will go. Qt hides the dragged row itself when its old place
    // is scrolled out of view.
    Rectangle {
        y: root.firstRowY + root.targetIndex * root.rowHeight - root.contentY
        z: -1  // Below the rows.
        width: root.width
        height: root.rowHeight - root.spacing
        color: "transparent"
        border.color: Theme.outline
        visible: root.draggedIndex !== -1
    }
}
