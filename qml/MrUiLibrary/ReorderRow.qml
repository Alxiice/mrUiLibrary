import QtQuick

/**
 * Row of a `ReorderList`, which shows the selection.
 */

Item {
    id: root

    required property int index

    readonly property var list: ListView.view
    readonly property bool isSelected: list?.selectedIndex === index

    width: list?.width ?? 0

    Rectangle {
        objectName: "rowBackground"
        anchors.fill: parent
        color: root.isSelected ? Theme.selected : "transparent"
    }
}
