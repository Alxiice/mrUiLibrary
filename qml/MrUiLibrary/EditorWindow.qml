import QtQuick
import QtQuick.Controls

/**
 * Window of a plugin, with the dark colors of Meshroom. F11 fills the screen.
 */

ApplicationWindow {
    id: root

    property int previousVisibility: Window.Windowed  // Before the full screen.

    width: 1280
    height: 820
    visible: true

    /// Fill the screen with the window, or put it back as it was.
    function toggleFullScreen() {
        if (visibility === Window.FullScreen) {
            visibility = previousVisibility
        } else {
            previousVisibility = visibility
            showFullScreen()
        }
    }

    palette {
        window: "#323437"
        windowText: "#c8c8c8"
        base: "#212325"
        text: "#c8c8c8"
        button: "#3a3c3f"
        buttonText: "#c8c8c8"
        highlight: "#2a82da"
        highlightedText: "#ffffff"
        toolTipBase: "#212325"
        toolTipText: "#c8c8c8"
        placeholderText: "#80c8c8c8"

        disabled {
            windowText: "#767676"
            text: "#767676"
            buttonText: "#767676"
        }
    }

    Shortcut {
        sequence: "F11"
        onActivated: root.toggleFullScreen()
    }
}
