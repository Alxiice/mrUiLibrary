import QtQuick
import QtQuick.Controls
import MrUiLibrary

/**
 * Window of the demo.
 */

EditorWindow {
    required property string nodeLabel

    title: `${nodeLabel} - mrUiLibrary demo`

    Label {
        anchors.centerIn: parent
        text: "This window comes from mrUiLibrary.\nF11: full screen"
    }
}
