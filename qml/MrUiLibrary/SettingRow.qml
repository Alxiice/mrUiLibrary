import QtQuick
import QtQuick.Layouts

/**
 * Name, slider and box of a setting. A click on the name, or a double click on
 * the slider, resets it.
 *
 * Bind `value` to the backend. It receives `previewed` for each move of a drag, then `edited` once,
 * which is made for the `preview` and `add` functions of an `UndoStack`. `from` is lower than `to`.
 */

RowLayout {
    id: root

    required property string name
    required property real value
    property real from: 0
    property real to: 1
    property real defaultValue: from
    property int decimals: 2
    property real nameWidth: 80  // The same in the rows of a panel, to align them.

    signal previewed(real value)
    signal edited(real value)

    spacing: 8

    function round(number: real): real {
        return Number(number.toFixed(decimals))
    }

    /// Return the value in the range of the slider. It is read again when this range changes.
    function getSliderValue(): real {
        return Math.max(slider.from, Math.min(value, slider.to))
    }

    function apply(number: real) {
        edited(round(Math.max(from, Math.min(number, to))))
        showValue()  // Even if the backend has refused the change.
    }

    /// Put the slider back at the value.
    function showValue() {
        slider.value = Qt.binding(getSliderValue)
    }

    Item {
        Layout.preferredWidth: root.nameWidth
        Layout.preferredHeight: nameButton.height

        BarButton {
            id: nameButton
            objectName: `${root.name}Button`
            text: root.name
            description: `Reset the ${root.name.toLowerCase()}`
            flat: true
            focusPolicy: Qt.ClickFocus  // Tab goes from a box to the next one.
            x: -leftPadding  // Aligns the text with the other rows of the panel.
            width: implicitContentWidth + 2 * leftPadding
            leftPadding: 6
            onClicked: root.apply(root.defaultValue)
        }
    }

    BarSlider {
        id: slider
        objectName: `${root.name}Slider`
        from: root.from
        to: root.to
        origin: Math.max(from, Math.min(0, to))
        stepSize: Math.pow(10, -root.decimals)
        value: root.getSliderValue()
        onMoved: {
            if (isHeld)
                root.showValue()
            else
                root.previewed(root.round(value))
        }
        onPressedChanged: {
            if (!pressed && !isHeld)
                root.apply(value)
        }
        onResetRequested: root.apply(root.defaultValue)
        Layout.fillWidth: true
        Layout.minimumWidth: 50
    }

    NumberBox {
        objectName: `${root.name}Box`
        value: slider.value
        decimals: root.decimals
        description: `From ${root.from} to ${root.to}`
        onEntered: entered => root.apply(entered)
        Layout.preferredWidth: 60
    }
}
