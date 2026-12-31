import QtQuick
import QtQuick.Controls

/**
 * Covers a panel while something loads in it. The panel does not receive the mouse and the keys,
 * and the rest of the window stays usable. Put it at the end of the panel.
 *
 * It fills its parent, which cannot be a Column or a layout. Put it next to them in a Pane. In a
 * `ToolPanel`, which has a Column, set its `parent` to the panel.
 */

Rectangle {
    id: root

    required property bool running
    property string text: ""
    property alias shader: indicator.fragmentShader  // See `LoadingIndicator`.

    anchors.fill: parent
    z: 1
    visible: running
    color: Qt.alpha(palette.window, 0.8)

    // Disables everything in the panel.
    Binding {
        target: root.parent
        property: "enabled"
        value: false
        when: root.running
    }

    Column {
        anchors.centerIn: parent
        spacing: 10

        LoadingIndicator {
            id: indicator
            anchors.horizontalCenter: parent.horizontalCenter
        }

        Label {
            visible: text !== ""
            text: root.text
            color: Theme.text  // The cover is disabled too, but its text stays easy to read.
        }
    }
}
