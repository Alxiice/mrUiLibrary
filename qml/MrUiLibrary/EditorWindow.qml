import QtQuick
import QtQuick.Controls

/**
 * Window of a plugin, with the dark colors of Meshroom. F11 fills the screen.
 * Ctrl+Z and Ctrl+Shift+Z use the undo stack of this window, if it has one.
 */

ApplicationWindow {
    id: root

    property var undoStack: null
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
        // Every color that the controls of Qt use. The others would follow the theme of the system.
        // The texts do not use Theme, because Qt would also give its colors to the disabled texts.
        window: "#323437"
        windowText: "#c8c8c8"
        base: "#212325"
        alternateBase: "#2e2f30"
        text: "#c8c8c8"
        brightText: Theme.brightText
        button: "#3a3c3f"
        buttonText: "#c8c8c8"
        light: "#565a5f"
        midlight: "#55585c"
        mid: "#45484c"
        dark: "#1d1f20"
        shadow: "#000000"
        highlight: "#2a82da"
        highlightedText: "#ffffff"
        accent: "#2a82da"
        link: "#4ea6ff"
        toolTipBase: "#212325"
        toolTipText: Theme.text
        placeholderText: "#80c8c8c8"

        disabled {
            windowText: "#767676"
            text: "#767676"
            buttonText: "#767676"
            highlight: "#505050"
            highlightedText: "#7f7f7f"
            accent: "#505050"
        }
    }

    Shortcut {
        sequence: "F11"
        onActivated: root.toggleFullScreen()
    }

    // Without the first condition, these would also work while a dialog has the keyboard.
    Shortcut {
        sequence: "Ctrl+Z"
        enabled: root.activeFocusItem !== null && (root.undoStack?.canUndo ?? false)
        onActivated: root.undoStack.undo()
    }

    Shortcut {
        sequence: "Ctrl+Shift+Z"
        enabled: root.activeFocusItem !== null && (root.undoStack?.canRedo ?? false)
        onActivated: root.undoStack.redo()
    }
}
