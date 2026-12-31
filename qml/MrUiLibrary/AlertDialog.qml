import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

/**
 * Dialog for an information, a warning or an error. It has a title, a description, and a long
 * description that scrolls. The window is dark behind it, and a click outside does not close it.
 *
 * If its window is not in front, its button in the taskbar asks for attention.
 */

Dialog {
    id: root

    /// "info", "warning" or "error". It gives the icon and its color.
    property string level: "info"
    property string description
    /// Text of any length, such as an exact error, which the user can select and copy.
    property string longDescription
    /// Buttons at the bottom, such as `BarButton`.
    property alias buttons: buttonRow.data

    anchors.centerIn: parent
    width: 460
    padding: 16
    modal: true  // This also blocks the shortcuts of the window.
    focus: true
    closePolicy: Popup.CloseOnEscape
    onOpened: parent.Window.window.alert(0)

    Overlay.modal: Rectangle {
        color: "#80000000"
    }

    background: Rectangle {
        color: palette.window
        radius: 4
        border.color: Theme.separator
    }

    header: null

    contentItem: RowLayout {
        spacing: 12

        Rectangle {
            objectName: "levelIcon"
            implicitWidth: 22
            implicitHeight: 22
            radius: 11
            color: Theme[root.level]
            Layout.alignment: Qt.AlignTop

            Image {
                anchors.centerIn: parent
                width: 16
                height: 16
                sourceSize: Qt.size(32, 32)  // Also sharp on a screen with small pixels.
                source: Theme.getIcon(root.level)
            }
        }

        ColumnLayout {
            spacing: 10
            Layout.alignment: Qt.AlignTop

            Label {
                text: root.title
                textFormat: Text.PlainText
                wrapMode: Text.Wrap
                font.bold: true
                verticalAlignment: Text.AlignVCenter
                Layout.minimumHeight: 22  // Aligned with the icon.
                Layout.fillWidth: true
            }

            Label {
                visible: text !== ""
                text: root.description
                textFormat: Text.PlainText
                wrapMode: Text.Wrap
                Layout.fillWidth: true
            }

            ScrollView {
                objectName: "longDescription"
                visible: root.longDescription !== ""
                contentWidth: availableWidth
                // Without this, it only appears under the mouse.
                ScrollBar.vertical.policy: contentHeight > height ? ScrollBar.AlwaysOn
                                                                  : ScrollBar.AsNeeded
                Layout.fillWidth: true
                Layout.maximumHeight: 180

                TextArea {
                    text: root.longDescription
                    textFormat: TextEdit.PlainText
                    wrapMode: TextEdit.Wrap
                    readOnly: true
                    selectByMouse: true
                    background: Rectangle {
                        color: palette.base
                        radius: 4
                    }
                }
            }
        }
    }

    footer: Pane {
        padding: 16
        topPadding: 0
        background: null  // It would hide the border of the dialog.

        RowLayout {
            id: buttonRow
            anchors.right: parent.right
            spacing: 8
        }
    }
}
