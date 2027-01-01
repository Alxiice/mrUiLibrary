import QtQuick

/**
 * Row of a `ReorderList`. It shows the selection, and slides when a row is moved.
 */

Item {
    id: root

    required property int index

    readonly property var list: ListView.view
    readonly property int duration: 150  // Of the slides, in milliseconds.
    readonly property bool isSelected: list?.selectedIndex === index
    readonly property bool isDragged: list?.draggedIndex === index

    /// Distance from the place of the row during a drag.
    property real shift: list?.getShift(index) ?? 0
    /// Distance from the place of the row after a move. It goes back to 0.
    property real slide: 0

    /// Show the row at a distance from its place, then bring it there.
    function slideFrom(distance: real) {
        slideAnimation.from = distance
        slideAnimation.restart()
    }

    width: list?.width ?? 0
    z: isDragged || slide !== 0 ? 1 : 0  // Above the rows that it crosses.
    transform: Translate {
        y: root.shift + root.slide
    }

    // The dragged row follows the mouse without a delay.
    Behavior on shift {
        enabled: (root.list?.isAnimated ?? false) && !root.isDragged

        NumberAnimation {
            duration: root.duration
            easing.type: Easing.OutCubic
        }
    }

    NumberAnimation {
        id: slideAnimation
        target: root
        property: "slide"
        to: 0
        duration: root.duration
        easing.type: Easing.OutCubic
    }

    Rectangle {
        objectName: "rowBackground"
        anchors.fill: parent
        color: {
            if (root.isSelected)
                return Theme.selected
            return root.z > 0 ? Theme.control : "transparent"  // Hides the rows below it.
        }
        border.color: root.isDragged ? Theme.outline : "transparent"
    }
}
