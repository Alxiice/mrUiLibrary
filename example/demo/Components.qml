pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import MrUiLibrary

/**
 * Demo that shows every component of the library, in its different states.
 */

EditorWindow {
    id: root

    required property string nodeLabel
    required property var bookmarks

    /// What the last component did.
    property string lastAction: "Use a component to see what it does here"

    title: `${nodeLabel} - Components`
    minimumWidth: 720
    minimumHeight: 400

    /// Name and description of a component, with examples of it on the right.
    component Example: RowLayout {
        id: example

        required property string name
        required property string description
        default property alias items: row.data

        objectName: `${name}Example`
        spacing: 24
        Layout.fillWidth: true

        Column {
            spacing: 2
            Layout.preferredWidth: 260
            Layout.alignment: Qt.AlignTop

            Label {
                text: example.name
                font.bold: true
            }

            Label {
                width: parent.width
                text: example.description
                wrapMode: Text.Wrap
                opacity: 0.7
            }
        }

        Flow {
            id: row
            spacing: 8
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignTop
        }
    }

    footer: Bar {
        Label {
            objectName: "lastAction"
            text: root.lastAction
        }
    }

    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth

        ColumnLayout {
            x: 24
            y: 24
            width: parent.width - 48
            spacing: 24

            TapHandler {
                onPressedChanged: {
                    if (pressed)
                        parent.forceActiveFocus()  // Takes the keyboard back from the text boxes.
                }
            }

            Example {
                name: "EditorWindow"
                description: "This window. It has the colors of Meshroom, and F11 fills the "
                    + "screen."

                BarButton {
                    text: "Full screen"
                    description: "Full screen (F11)"
                    highlighted: root.visibility === Window.FullScreen
                    onClicked: root.toggleFullScreen()
                }
            }

            Example {
                name: "Bar"
                description: "Bar at the top or at the bottom of a window, like the one "
                    + "below. It can hold any items."

                Bar {
                    background: Rectangle {
                        color: palette.base
                    }

                    Label {
                        text: "A bar with a text"
                    }
                }
            }

            Example {
                name: "StatusBar"
                description: "Thin bar at the bottom of a window. The text on the right says how "
                    + "to use the mouse and the keys."

                StatusBar {
                    width: 400
                    hint: "Zoom: wheel    Pan: middle button"
                    background: Rectangle {
                        color: palette.base
                    }

                    Label {
                        text: "4096 x 4096"
                    }
                }
            }

            Example {
                name: "BarButton"
                description: "Button with a text, an icon or both. Its tooltip shows its "
                    + "shortcut: B, for the first one."

                BarButton {
                    objectName: "textButton"
                    text: "Text"
                    description: "Button with a shortcut"
                    shortcut: "B"
                    onClicked: root.lastAction = "BarButton: clicked"
                }

                BarButton {
                    icon.source: Theme.getIcon("save")
                    description: "Icon only"
                    onClicked: root.lastAction = "BarButton: icon clicked"
                }

                BarButton {
                    text: "Both"
                    icon.source: Theme.getIcon("save")
                    description: "Icon and text"
                    onClicked: root.lastAction = "BarButton: icon and text clicked"
                }

                BarButton {
                    text: "Flat"
                    flat: true
                    description: "Without a background"
                    onClicked: root.lastAction = "BarButton: flat button clicked"
                }

                BarButton {
                    text: "On or off"
                    checkable: true
                    highlighted: checked
                    description: "Each click switches it"
                    onToggled: root.lastAction = `BarButton: ${checked ? "on" : "off"}`
                }

                BarButton {
                    text: "Disabled"
                    enabled: false
                    description: ""
                }
            }

            Example {
                name: "BarGroup"
                description: "Dark frame around the buttons that belong together."

                BarGroup {
                    id: views

                    property string current: "Front"

                    Repeater {
                        model: ["Front", "Side", "Top"]

                        BarButton {
                            required property string modelData

                            text: modelData
                            description: `${modelData} view`
                            highlighted: views.current === modelData
                            onClicked: {
                                views.current = modelData
                                root.lastAction = `BarGroup: ${modelData}`
                            }
                        }
                    }
                }
            }

            Example {
                name: "UndoButtons"
                description: "Undo and redo buttons of an undo stack. Here there is no stack, "
                    + "so they are disabled. The Square and Layers demos have one."

                UndoButtons {
                    undoStack: null
                }
            }

            Example {
                name: "BarSlider"
                description: "Slider, with a line from its center to the value, or from another "
                    + "origin."

                Repeater {
                    model: [0.5, 0]

                    BarSlider {
                        id: slider

                        required property real modelData
                        property real level: 0.7  // A plugin keeps it in its backend.

                        objectName: `slider${modelData}`
                        origin: modelData
                        value: level
                        onMoved: {
                            if (!isHeld) {
                                level = value
                                root.lastAction = `BarSlider: ${level.toFixed(2)}`
                            }
                            value = Qt.binding(() => slider.level)
                        }
                        onResetRequested: root.lastAction = "BarSlider: reset requested"
                    }
                }

                BarSlider {
                    value: 0.3
                    enabled: false
                }
            }

            Example {
                name: "LevelControl"
                description: "Setting that is 1 by default, like a gain. A click on its name, "
                    + "or a double click on its slider, resets it."

                LevelControl {
                    name: "Gamma"
                    minimum: 0.01
                    onValueChanged: root.lastAction = `LevelControl: ${value.toFixed(2)}`
                }
            }

            Example {
                name: "SettingRow"
                description: "Setting with any range. It tells the moves of a drag, then its end. "
                    + "It is reset like a LevelControl."

                component Setting: SettingRow {
                    width: 300
                    value: defaultValue
                    onPreviewed: moved => {
                        value = moved
                        root.lastAction = `SettingRow: ${moved}...`
                    }
                    onEdited: entered => {
                        value = entered
                        root.lastAction = `SettingRow: ${entered}`
                    }
                }

                Setting {
                    name: "Roughness"
                    defaultValue: 0.6
                }

                Setting {
                    name: "Height"
                    from: -1
                    defaultValue: 0
                }

                Setting {
                    name: "Size"
                    from: 1
                    to: 200
                    decimals: 0
                    defaultValue: 40
                    enabled: false
                }
            }

            Example {
                name: "ColorField"
                description: "Color of a setting. A click opens the color dialog of Qt."

                ColorField {
                    property color chosenColor: "#4d6a22"

                    objectName: "colorField"
                    value: chosenColor
                    onPreviewed: tried => {
                        value = tried
                        root.lastAction = `ColorField: ${tried}...`
                    }
                    onEdited: chosen => {
                        chosenColor = value = chosen
                        root.lastAction = `ColorField: ${chosen}`
                    }
                    onPreviewCanceled: {
                        value = chosenColor
                        root.lastAction = "ColorField: canceled"
                    }
                }

                ColorField {
                    value: "#4d6a22"
                    enabled: false
                }
            }

            Example {
                name: "TextBox"
                description: "Enter applies the text. Escape or a click elsewhere cancels it."

                TextBox {
                    id: textBox

                    property string current: "Some text"

                    objectName: "textBox"
                    shown: current
                    description: "Type something, then press Enter"
                    onSubmitted: typed => {
                        current = typed
                        root.lastAction = `TextBox: ${typed}`
                    }
                }

                TextBox {
                    shown: "Disabled"
                    enabled: false
                }
            }

            Example {
                name: "NumberBox"
                description: "Text box for a number, with a chosen number of decimals."

                NumberBox {
                    value: 12
                    description: "Whole number"
                    width: 60
                    onEntered: entered => {
                        value = entered
                        root.lastAction = `NumberBox: ${entered}`
                    }
                }

                NumberBox {
                    value: 0.5
                    decimals: 2
                    description: "Two decimals"
                    width: 60
                    onEntered: entered => {
                        value = entered
                        root.lastAction = `NumberBox: ${entered}`
                    }
                }
            }

            Example {
                name: "PanelCheckBox"
                description: "Checkbox that is easy to see on the dark panels."

                PanelCheckBox {
                    text: "On or off"
                    checked: true
                    onToggled: root.lastAction = `PanelCheckBox: ${checked ? "on" : "off"}`
                }

                PanelCheckBox {
                    text: "Disabled"
                    checked: true
                    enabled: false
                }
            }

            Example {
                name: "PanelTitle"
                description: "Title of a section in a panel, with any items on its right."

                PanelTitle {
                    width: 300
                    text: "Material"

                    BarButton {
                        text: "Load"
                        description: "Button of the section"
                        implicitHeight: 24
                        onClicked: root.lastAction = "PanelTitle: button clicked"
                    }
                }
            }

            Example {
                name: "ReorderList"
                description: "List whose rows are selected by a click, and moved by dragging them. "
                    + "The Layers demo has a real one."

                ReorderList {
                    id: reorderList

                    property var names: ["Paint", "Rust", "Metal", "Dust"]

                    width: 200
                    height: 112
                    model: names.length
                    selectedIndex: 0
                    onMoved: (from, to) => {
                        const changed = [...names]
                        changed.splice(to, 0, ...changed.splice(from, 1))
                        names = changed
                        selectedIndex = to
                        root.lastAction = `ReorderList: ${from} to ${to}`
                    }
                    delegate: ReorderRow {
                        objectName: `nameRow${index}`
                        height: 28

                        TapHandler {
                            onPressedChanged: {
                                if (pressed)
                                    reorderList.selectedIndex = parent.index
                            }
                        }

                        Label {
                            x: 10
                            anchors.verticalCenter: parent.verticalCenter
                            text: reorderList.names[parent.index]
                        }
                    }
                }
            }

            Example {
                name: "HistoryPanel"
                description: "List of the undo steps. A click goes to any of them, and the undone "
                    + "steps are dimmed. The Layers demo has a real one."

                HistoryPanel {
                    width: 220
                    height: 164
                    undoStack: fakeStack
                }

                QtObject {
                    id: fakeStack

                    readonly property var stepNames: [
                        "Open the editor", "Rust: add", "Rust: color", "Rust: move up",
                        "Paint: delete"
                    ]
                    property int currentStep: 3

                    function setIndex(index: int) {
                        currentStep = index
                        root.lastAction = `HistoryPanel: ${stepNames[index]}`
                    }
                }
            }

            Example {
                name: "ImageView"
                description: "View of an image. The wheel zooms, and the middle button pans. It "
                    + "tells the pixel under the mouse."

                ImageView {
                    id: imageView
                    width: 300
                    height: 160
                    imageSize: Qt.size(16, 8)
                    onPixelChanged: {
                        if (hovered)
                            root.lastAction = `ImageView: ${pixel.x}, ${pixel.y}`
                    }

                    Repeater {
                        model: 16 * 8

                        Rectangle {
                            required property int index

                            x: index % 16
                            y: Math.floor(index / 16)
                            width: 1
                            height: 1
                            color: Qt.hsva(x / 16, 0.6, (x + y) % 2 ? 0.8 : 0.6)
                        }
                    }
                }

                BarButton {
                    text: "Fit"
                    description: "Show the whole image"
                    onClicked: imageView.fit()
                }
            }

            Example {
                name: "ToolPanel"
                description: "Column on the side of a window, for the tools or anything else. "
                    + "The Plain Window demo puts a slider in it."

                ToolPanel {
                    background: Rectangle {
                        color: palette.base
                    }

                    Repeater {
                        model: ["select", "plus", "minus"]

                        BarButton {
                            required property string modelData

                            icon.source: Theme.getIcon(modelData)
                            description: modelData
                            onClicked: root.lastAction = `ToolPanel: ${modelData}`
                        }
                    }
                }
            }

            Example {
                name: "SaveStatus"
                description: "Says whether the node of Meshroom has the current data."

                SaveStatus {
                    session: ({ isSaving: false, saveError: "", isUnsaved: false })
                }

                SaveStatus {
                    session: ({ isSaving: false, saveError: "", isUnsaved: true })
                }

                SaveStatus {
                    session: ({ isSaving: false, saveError: "The node is computing." })
                }
            }

            Example {
                name: "LoadingIndicator"
                description: "Animation to wait. The second one uses a shader of the demo, with "
                    + "its own settings."

                LoadingIndicator {}

                LoadingIndicator {
                    property real thickness: 0.12
                    property color ringColor: "#e0a33a"

                    loopDuration: 1000
                    fragmentShader: Qt.resolvedUrl("shaders/ring.frag.qsb")
                }
            }

            Example {
                name: "LoadingCover"
                description: "Blocks a panel while something loads in it. Here, it takes three "
                    + "seconds. The Layers demo has a real one."

                Rectangle {
                    width: 300
                    height: 120
                    color: palette.base

                    BarButton {
                        objectName: "loadButton"
                        x: 10
                        y: 10
                        text: "Load"
                        description: "Block this panel"
                        onClicked: loading.start()
                    }

                    LoadingCover {
                        running: loading.running
                        text: "Loading textures"
                    }

                    Timer {
                        id: loading
                        interval: 3000
                    }
                }
            }

            Example {
                name: "TaskProgress"
                description: "Text and progress of a job done in the background. The Layers demo "
                    + "has a real one."

                TaskProgress {
                    task: ({ isRunning: true, progress: 0.6, text: "Loading textures (3 of 5)" })
                }
            }

            Example {
                name: "AlertDialog"
                description: "Information, warning or error. Its long description scrolls. The "
                    + "three dialogs below are made with it."

                Repeater {
                    model: ["info", "warning", "error"]

                    BarButton {
                        required property string modelData

                        objectName: `${modelData}AlertButton`
                        text: modelData
                        description: `Show a dialog of the level "${modelData}"`
                        onClicked: {
                            alertDialog.level = modelData
                            alertDialog.open()
                        }
                    }
                }

                AlertDialog {
                    id: alertDialog
                    objectName: "alertDialog"
                    parent: Overlay.overlay
                    title: "Title of the dialog"
                    description: "This text says what happens, and what the user can do."
                    longDescription: "The exact problem goes here. This text can be copied.\n"
                        + "It scrolls when it is long.\n".repeat(20)

                    buttons: BarButton {
                        text: "Close"
                        highlighted: true
                        onClicked: alertDialog.close()
                    }
                }
            }

            Example {
                name: "PathButton"
                description: "Button that opens the dialog of the system, to choose a file or a "
                    + "folder. Its menu has the bookmarks of the user for this tool."

                PathButton {
                    text: "Choose an image"
                    description: "Choose a file with one of these extensions: png, jpg, exr"
                    bookmarks: root.bookmarks
                    extensions: ["png", "jpg", "exr"]
                    onChosen: path => root.lastAction = `PathButton: ${path}`
                }

                PathButton {
                    text: "Choose a folder"
                    bookmarks: root.bookmarks
                    choosesFolder: true
                    onChosen: path => root.lastAction = `PathButton: ${path}`
                }
            }

            Example {
                name: "UnsavedDialog"
                description: "Asks before closing a window with unsaved changes. Check the box, "
                    + "then close this window."

                PanelCheckBox {
                    id: unsavedBox
                    objectName: "unsavedBox"
                    text: "Unsaved changes"
                }

                UnsavedDialog {
                    objectName: "unsavedDialog"
                    parent: Overlay.overlay
                    window: root
                    isUnsaved: unsavedBox.checked
                }
            }

            Example {
                name: "BlockedDialog"
                description: "Asks what to do with the work when the node changes. Here, it frees "
                    + "the window after two seconds."

                BarButton {
                    objectName: "blockButton"
                    text: "Block"
                    description: "Block this window for two seconds"
                    onClicked: blockTimer.start()
                }

                Timer {
                    id: blockTimer
                    interval: 2000
                }

                BlockedDialog {
                    objectName: "blockedDialog"
                    parent: Overlay.overlay
                    window: root
                    session: ({
                        nodeState: blockTimer.running ? "changed" : "same",
                        isSaving: false,
                        saveError: "",
                        save: () => blockTimer.stop(),
                        reload: () => blockTimer.stop()
                    })
                }
            }

            Example {
                name: "ErrorDialog"
                description: "Shows the errors that Python would only write in the console. The "
                    + "Layers demo shows a real one."

                BarButton {
                    objectName: "errorButton"
                    text: "Show an error"
                    description: "Show an example of an error"
                    onClicked: fakeErrors.message = "ValueError: this is only a test"
                }

                QtObject {
                    id: fakeErrors

                    property string message

                    function clear() {
                        message = ""
                    }
                }

                ErrorDialog {
                    objectName: "errorDialog"
                    parent: Overlay.overlay
                    errors: fakeErrors
                }
            }

            Example {
                name: "Controls of Qt"
                description: "They have the colors of the window. The Layers demo also has a "
                    + "SplitView, to resize its panel."

                ComboBox {
                    model: ["Normal", "Multiply", "Screen"]
                    onActivated: root.lastAction = `ComboBox: ${currentText}`
                }

                SpinBox {
                    value: 12
                    onValueModified: root.lastAction = `SpinBox: ${value}`
                }

                Switch {
                    text: "Switch"
                    checked: true
                    onToggled: root.lastAction = `Switch: ${checked}`
                }

                ProgressBar {
                    width: 100
                    height: 28
                    value: 0.6
                }

                Slider {
                    width: 100
                    value: 0.6
                    enabled: false
                }
            }

            Example {
                name: "Theme"
                description: "Colors that the palette of the window does not have, and icons."

                Repeater {
                    model: ["text", "brightText", "active", "control", "controlHovered",
                            "controlPressed", "selected", "title", "outline", "separator", "info",
                            "warning", "error"]

                    Column {
                        id: swatch

                        required property string modelData

                        width: 100
                        spacing: 4

                        Rectangle {
                            width: 28
                            height: 28
                            radius: 4
                            color: Theme[swatch.modelData]
                            border.color: Theme.outline
                        }

                        Label {
                            text: swatch.modelData
                        }
                    }
                }

                BarGroup {
                    Repeater {
                        model: ["bookmark", "delete", "down", "error", "fullScreen", "hidden",
                                "history", "image", "info", "minus", "plus", "redo", "save",
                                "select", "undo", "up", "visible", "warning"]

                        BarButton {
                            required property string modelData

                            icon.source: Theme.getIcon(modelData)
                            description: `Theme.getIcon("${modelData}")`
                            flat: true
                            onClicked: root.lastAction = description
                        }
                    }
                }
            }

            Item {
                Layout.preferredHeight: 24  // Space under the last example.
            }
        }
    }
}
