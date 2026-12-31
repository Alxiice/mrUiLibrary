import QtQuick

/**
 * Undo and redo buttons. The keys work without them, as they belong to the window.
 */

BarGroup {
    id: root

    required property var undoStack

    BarButton {
        objectName: "undoButton"
        icon.source: Theme.icon("undo")
        description: "Undo (Ctrl+Z)"
        enabled: root.undoStack?.canUndo ?? false
        onClicked: root.undoStack.undo()
    }

    BarButton {
        objectName: "redoButton"
        icon.source: Theme.icon("redo")
        description: "Redo (Ctrl+Shift+Z)"
        enabled: root.undoStack?.canRedo ?? false
        onClicked: root.undoStack.redo()
    }
}
