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
        // The texts do not use Theme.text, because Qt would also give it to the disabled texts.
        window: "#323437"
        windowText: "#c8c8c8"
        base: "#212325"
        text: "#c8c8c8"
        button: "#3a3c3f"
        buttonText: "#c8c8c8"
        highlight: "#2a82da"
        highlightedText: Theme.brightText
        toolTipBase: "#212325"
        toolTipText: Theme.text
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

    Shortcut {
        sequence: "Ctrl+Z"
        enabled: root.undoStack?.canUndo ?? false
        onActivated: root.undoStack.undo()
    }

    Shortcut {
        sequence: "Ctrl+Shift+Z"
        enabled: root.undoStack?.canRedo ?? false
        onActivated: root.undoStack.redo()
    }
}
