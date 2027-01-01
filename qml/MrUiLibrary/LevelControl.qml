import QtQuick
import QtQuick.Layouts

/**
 * Name, box and slider of a setting like a gain, which is 1 by default.
 * A click on the name, or a double click on the slider, resets it. It keeps its own value: read it,
 * but do not bind it.
 */

RowLayout {
    id: root

    required property string name
    property real minimum: 0
    property real value: 1

    spacing: 4

    BarButton {
        objectName: `${root.name}Button`
        text: root.name
        description: `Reset the ${root.name.toLowerCase()}`
        flat: true
        focusPolicy: Qt.ClickFocus  // Tab goes from a box to the next one.
        onClicked: root.value = 1
    }

    // The box accepts values that the slider cannot reach.
    NumberBox {
        objectName: `${root.name}Box`
        value: root.value
        decimals: 2
        onEntered: value => root.value = Math.max(root.minimum, Math.min(value, 1000))
        Layout.preferredWidth: 60
    }

    // The fourth power goes from 0 to 16 with 1 in the center, like in Meshroom.
    BarSlider {
        objectName: `${root.name}Slider`
        to: 2
        stepSize: 0.01
        value: Math.pow(root.value, 1 / 4)
        onMoved: {
            if (!isHeld)
                root.value = Math.max(root.minimum, Math.pow(value, 4))
            // Goes back to the value, or to the minimum if the value was already there.
            value = Qt.binding(() => Math.pow(root.value, 1 / 4))
        }
        onResetRequested: root.value = 1
        Layout.fillWidth: true
        Layout.minimumWidth: 50
        Layout.maximumWidth: 140
    }
}
