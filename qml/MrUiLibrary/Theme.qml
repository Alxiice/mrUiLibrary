pragma Singleton

import QtQuick

/**
 * Colors that the palette of the window does not have, and icons of the library.
 *
 * A plugin can change the colors when its window opens. The windows of the same QML engine
 * share them.
 */

QtObject {
    property color text: "#c8c8c8"
    property color brightText: "#ffffff"
    property color active: "#2a6fb8"
    property color control: "#45484c"
    property color controlHovered: "#55585c"
    property color controlPressed: "#2a2c2f"
    property color selected: "#2a4a6b"  // Row of a list.
    property color title: "#2b2d30"
    property color outline: "#8a8d91"
    property color separator: "#55585c"
    property color info: "#2a82da"
    property color warning: "#e08a1e"
    property color error: "#d9403c"

    /// Return the address of an icon, like "undo".
    function getIcon(name: string): url {
        return Qt.resolvedUrl(`icons/${name}.svg`)
    }
}
