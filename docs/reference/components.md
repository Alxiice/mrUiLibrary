# QML components

Import them with `import MrUiLibrary`. If it is not found, see
[Load the QML components](../start/installation.md#load-the-qml-components). Each one works alone, next to those of Qt.

The tables list what the library adds. A component also has the properties of the Qt type that it
extends, such as `enabled` or `width`. To see them all in a window, open the
[`demo.components`](../start/demos.md) demo.

## Windows and bars

### EditorWindow

Window with the colors of Meshroom. Extends `ApplicationWindow`.

| Property | |
|---|---|
| `undoStack` | An `UndoStack`. ++ctrl+z++ and ++ctrl+shift+z++ use it |
| `toggleFullScreen()` | Fills the screen, or goes back. ++f11++ does the same |

### Bar

Bar at the top or at the bottom of a window. It can hold any items. Extends `ToolBar`.

### StatusBar

Thin bar at the bottom of a window. Its children are on the left. Extends `Bar`.

![StatusBar](../images/components/StatusBar.png){ width="424" }

| Property | |
|---|---|
| `hint` | Text on the right, which says how to use the mouse and the keys |

### ToolPanel

Column on the side of a window, for the tools or anything else. Extends `Pane`.

![ToolPanel](../images/components/ToolPanel.png){ width="66" }

### PanelTitle

Title of a section in a panel. Its children, such as buttons, are on the right. Extends `Pane`.

![PanelTitle](../images/components/PanelTitle.png){ width="324" }

| Property | |
|---|---|
| `text` | The title |

## Buttons

### BarButton

Button with a text, an icon or both. Extends `ToolButton`.

![BarButton](../images/components/BarButton.png){ width="376" }

| Property | |
|---|---|
| `description` | Text of the tooltip |
| `shortcut` | Keys that click the button, like `"Ctrl+S"`. The tooltip shows them |

These come from Qt, and are often used:

| Property | |
|---|---|
| `icon.source` | Address of the icon, like `Theme.getIcon("save")` |
| `highlighted` | Shows that the button is on |
| `flat` | Hides the background |

### BarGroup

Dark frame around the buttons that belong together.

![BarGroup](../images/components/BarGroup.png){ width="161" }

### UndoButtons

Undo and redo buttons. Extends `BarGroup`.

| Property | |
|---|---|
| `undoStack` | The same `UndoStack` as the window |

### PathButton

Button that opens the file dialog of the system, next to a menu with the bookmarks of the user.
Extends `BarGroup`.

![PathButton](../images/components/PathButton.png){ width="317" }

| Property | |
|---|---|
| `text`, `description` | Text of the button, and its tooltip |
| `bookmarks` | A [`Bookmarks`](python.md#bookmarks). Several buttons can share it |
| `choosesFolder` | `true` to choose a folder instead of a file |
| `extensions` | Files to show, like `["png", "exr"]`. All of them by default |
| `chosen(path)` | Signal. The path uses `/` on every system |
| `open(folder)` | Opens the dialog in a folder. By default, the last one used |

## Settings

### SettingRow

Name, slider and box of a setting. A click on the name, or a double click on the slider, resets it.

![SettingRow](../images/components/SettingRow.png){ width="632" }

| Property | |
|---|---|
| `name` | Text on the left |
| `value` | Bind it to the backend |
| `from`, `to` | Range. From 0 to 1 by default |
| `defaultValue` | Value after a reset. `from` by default |
| `decimals` | 2 by default |
| `nameWidth` | Width of the name. Use the same one to align several rows |
| `previewed(value)` | Signal, for each move of a drag |
| `edited(value)` | Signal, once at the end of a change |

### LevelControl

Setting that is 1 by default, like a gain. It goes up to 16 with the slider, and further with the
box.

![LevelControl](../images/components/LevelControl.png){ width="292" }

| Property | |
|---|---|
| `name` | Text on the left |
| `value` | Read it, but do not bind it: the control keeps its own value |
| `minimum` | 0 by default |

### BarSlider

Slider, with a line from an origin to the value. Extends `Slider`. `SettingRow` is easier for most
settings.

![BarSlider](../images/components/BarSlider.png){ width="460" }

| Property | |
|---|---|
| `origin` | Value where the line starts. The center by default |
| `isHeld` | `true` while the user holds the handle without moving it. `onMoved` must then put the value back, as in `Components.qml` of the demos |
| `resetRequested()` | Signal, after a double click |

### ColorField

Color of a setting. A click opens the color dialog of Qt, inside the window.

![ColorField](../images/components/ColorField.png){ width="152" }

| Property | |
|---|---|
| `value` | Bind it to the backend |
| `description` | Text of the tooltip |
| `previewed(value)` | Signal, for each color tried in the dialog |
| `edited(value)` | Signal, when the user accepts |
| `previewCanceled()` | Signal, when the user cancels. Call `cancelPreview` of the undo stack |

### TextBox

Box for a text. ++enter++ applies it. ++escape++ or a click elsewhere cancels it. Extends
`TextField`.

![TextBox](../images/components/TextBox.png){ width="161" }

| Property | |
|---|---|
| `shown` | The current text. Bind it to the backend |
| `description` | Text of the tooltip |
| `submitted(typed)` | Signal, when the user applies another text |

### NumberBox

Box for a number. Extends `TextBox`.

![NumberBox](../images/components/NumberBox.png){ width="152" }

| Property | |
|---|---|
| `value` | The current number. Bind it to the backend |
| `decimals` | 0 by default |
| `entered(value)` | Signal, with the rounded number. It can be out of your limits |

### PanelCheckBox

Checkbox that is easy to see on the dark panels. Extends `CheckBox`.

![PanelCheckBox](../images/components/PanelCheckBox.png){ width="197" }

## Images and lists

### ImageView

View of an image. The wheel zooms, and the middle button pans. The left button is free for your
tools. Its children use the pixels of the image as coordinates.

![ImageView](../images/components/ImageView.png){ width="365" }

| Property | |
|---|---|
| `imageSize` | Size of the image, like `Qt.size(1920, 1080)` |
| `zoom` | 1 when a pixel of the image is a pixel of the window |
| `offset` | Position of the corner of the image in the view |
| `mouse` | Position of the mouse in the view |
| `pixel` | Pixel of the image under the mouse |
| `hovered` | `true` when the mouse is on the image |
| `fit()` | Shows the whole image |
| `zoomBy(factor, x, y)` | Zooms around a point of the view. The center by default |

### ReorderList

List whose rows are moved by dragging them. Extends `ListView`.

![ReorderList](../images/components/ReorderList.png){ width="224" }

| Property | |
|---|---|
| `selectedIndex` | Selected row, or -1. Bind it to the backend |
| `moved(from, to)` | Signal. The backend does the move |
| `animateMove(from, to)` | Slides the rows after a move without a drag, such as with a button |

### ReorderRow

Row of a `ReorderList`, to use as its `delegate`. All the rows have the same height.

| Property | |
|---|---|
| `index` | Position in the list |
| `isSelected`, `isDragged` | State of the row |

### HistoryPanel

List of the undo steps. A click goes to any of them, and the undone steps are dimmed. Put it in a
`Loader`, as in [Show the history](../guides/undo.md#show-the-history). Extends `Pane`.

![HistoryPanel](../images/components/HistoryPanel.png){ width="244" }

| Property | |
|---|---|
| `undoStack` | The same `UndoStack` as the window |

## Loading

### TaskProgress

Text and progress of a `BackgroundTask`, visible while it runs.

![TaskProgress](../images/components/TaskProgress.png){ width="244" }

| Property | |
|---|---|
| `task` | A [`BackgroundTask`](python.md#backgroundtask) |

### LoadingCover

Blocks a panel while something loads in it. Put it at the end of the panel, which
[cannot be a layout](../guides/background.md#block-a-panel).

| Property | |
|---|---|
| `running` | `true` to block the panel |
| `text` | Text under the animation |
| `shader` | Address of [another animation](../guides/background.md#use-your-own-animation) |

### LoadingIndicator

Cube of the Meshroom logo that tumbles. Extends `ShaderEffect`.

| Property | |
|---|---|
| `fragmentShader` | Address of another compiled shader |
| `loopDuration` | In milliseconds. 3000 by default |
| `edgeColor`, `faceColor`, `lightColor` | Colors of the cube |

## Saving and dialogs

### SaveStatus

Says whether the node has the current work. Extends `Label`.

![SaveStatus](../images/components/SaveStatus.png){ width="346" }

| Property | |
|---|---|
| `session` | The [`Session`](python.md#session) |

### UnsavedDialog

Asks before closing a window with unsaved changes. Extends `AlertDialog`.

| Property | |
|---|---|
| `window` | The window to protect |
| `isUnsaved` | Usually `session.isUnsaved` |

### BlockedDialog

Blocks the window when [its node changes](../guides/node.md#when-the-node-changes) or is deleted.
Extends `AlertDialog`.

| Property | |
|---|---|
| `window` | The window to close, if the node is deleted |
| `session` | The [`Session`](python.md#session) |

### ErrorDialog

Shows the last error of Python. Extends `AlertDialog`.

| Property | |
|---|---|
| `errors` | An [`ErrorCatcher`](python.md#errorcatcher) |

### AlertDialog

Information, warning or error. The three dialogs above are made with it. Extends `Dialog`.

| Property | |
|---|---|
| `level` | `"info"`, `"warning"` or `"error"` |
| `title` | What happens, in a few words |
| `description` | What the user can do |
| `longDescription` | Text of any length, which scrolls and can be copied |
| `buttons` | The buttons at the bottom |

```qml
AlertDialog {
    id: dialog
    level: "warning"
    title: "Delete the layer?"
    description: "You can undo it."
    buttons: [
        BarButton {
            text: "Delete"
            onClicked: {
                backend.deleteLayer()
                dialog.close()
            }
        },
        BarButton {
            text: "Cancel"
            highlighted: true
            onClicked: dialog.close()
        }
    ]
}
```

## Theme

Colors that the palette of Qt does not have, and the icons of the library. A plugin can
[change the colors](../guides/window.md#change-the-colors).

![The colors and the icons of Theme](../images/components/Theme.png){ width="678" }

`Theme.getIcon(name)` returns the address of an icon: `bookmark`, `delete`, `down`, `error`,
`fullScreen`, `hidden`, `history`, `image`, `info`, `minus`, `plus`, `redo`, `save`, `select`,
`undo`, `up`, `visible` or `warning`.
