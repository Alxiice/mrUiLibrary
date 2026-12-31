import QtQuick

/**
 * Text box for a number. Enter rounds and applies it.
 */

TextBox {
    id: root

    required property real value
    property int decimals: 0

    signal entered(real value)

    shown: value.toFixed(decimals)
    horizontalAlignment: Text.AlignHCenter
    validator: RegularExpressionValidator {
        regularExpression: /-?(\d+[.,]?\d*|[.,]\d+)/
    }
    onSubmitted: typed => entered(Number(Number(typed.replace(",", ".")).toFixed(decimals)))
}
