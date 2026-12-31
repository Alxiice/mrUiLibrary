import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import MrUiLibrary

/**
 * Demo of a plugin that keeps its own window, colors and layout. It uses some components of the
 * library, next to those of Qt.
 */

ApplicationWindow {
    id: root

    required property string nodeLabel

    property string shownText: "Any window can use the library"

    title: `${nodeLabel} - Plain Window`
    width: 900
    height: 520
    minimumWidth: 480
    minimumHeight: 360
    visible: true

    palette {
        window: "#3a3029"
        windowText: "#e8dccf"
        base: "#2a221d"
        text: "#e8dccf"
        button: "#54463c"
        buttonText: "#e8dccf"
        highlight: "#e08a3c"
        highlightedText: "#ffffff"
    }

    // The buttons of the library follow the colors of this window.
    Component.onCompleted: {
        Theme.text = "#e8dccf"
        Theme.active = "#b5651d"
        Theme.control = "#54463c"
        Theme.controlHovered = "#65554a"
        Theme.controlPressed = "#2a221d"
    }

    RowLayout {
        anchors.fill: parent
        spacing: 0

        Label {
            objectName: "preview"
            text: root.shownText
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
            wrapMode: Text.Wrap
            font.pixelSize: sizeSlider.value
            font.bold: boldButton.checked
            font.italic: italicButton.checked
            Layout.fillWidth: true
            Layout.fillHeight: true
        }

        // On the right, with a slider of Qt under the buttons.
        ToolPanel {
            Layout.fillHeight: true

            BarButton {
                id: boldButton
                objectName: "boldButton"
                text: "B"
                description: "Bold"
                shortcut: "B"
                checkable: true
                highlighted: checked
            }

            BarButton {
                id: italicButton
                text: "I"
                description: "Italic"
                shortcut: "I"
                checkable: true
                highlighted: checked
            }

            Slider {
                id: sizeSlider
                orientation: Qt.Vertical
                height: 200
                from: 12
                to: 96
                value: 36
            }
        }
    }

    footer: Bar {
        RowLayout {
            anchors.fill: parent
            spacing: 8

            Label {
                text: "Text"
            }

            TextBox {
                objectName: "textBox"
                shown: root.shownText
                description: "Enter applies the text"
                onSubmitted: typed => root.shownText = typed
                Layout.fillWidth: true
            }

            Button {
                text: "Button of Qt"
                onClicked: root.shownText = "The components of Qt work next to the others"
            }
        }
    }
}
