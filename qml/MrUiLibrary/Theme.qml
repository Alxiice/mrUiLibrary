pragma Singleton

import QtQuick

/**
 * Colors that the palette of the window does not have, and icons of the library.
 */

QtObject {
    readonly property color text: "#c8c8c8"
    readonly property color brightText: "#ffffff"
    readonly property color active: "#2a6fb8"
    readonly property color control: "#45484c"
    readonly property color controlHovered: "#55585c"
    readonly property color controlPressed: "#2a2c2f"
    readonly property color title: "#2b2d30"
    readonly property color outline: "#8a8d91"
    readonly property color separator: "#55585c"

    /// Return the address of an icon, like "undo".
    function icon(name: string): url {
        return Qt.resolvedUrl(`icons/${name}.svg`)
    }
}
