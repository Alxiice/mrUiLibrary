# Recipes

Short answers to common needs. They use the library and Qt together.

## Show an image made in Python

Qt asks an **image provider** for the image. Add yours to the engine before the window opens, so use
`createEngine` and `loadWindow` instead of `openWindow`:

```python
class FrameProvider(QQuickImageProvider):
    """Gives the images to the window, by number."""

    def __init__(self, images):
        super().__init__(QQuickImageProvider.ImageType.Image)
        self._images = images

    def requestImage(self, address, size, requestedSize):
        return self._images[int(address)]  # A QImage.


engine = createEngine()
provider = FrameProvider(images)
engine.addImageProvider("frames", provider)
loadWindow(engine, mainFile, backend=backend)
```

Then show it in an `ImageView`, which adds the zoom and the pan:

```qml
ImageView {
    imageSize: Qt.size(image.implicitWidth, image.implicitHeight)

    Image {
        id: image
        source: `image://frames/${backend.frame}`
        smooth: false  // Sharp pixels when zoomed.
    }
}
```

??? question "The image does not change"

    Qt keeps the images it knows by address. When the content changes, change the address too, for
    example with a number that grows.

## Draw on an image

The children of an `ImageView` use the pixels of the image as coordinates. Divide by `zoom` to keep
the same thickness on the screen:

```qml
ImageView {
    id: view
    imageSize: Qt.size(1920, 1080)

    Rectangle {
        x: 100
        y: 50
        width: 300
        height: 200
        color: "transparent"
        border.color: Theme.brightText
        border.width: 2 / view.zoom
    }
}
```

## Resize a panel, and remember its size

Use the `SplitView` of Qt, and save its state with `Settings`:

```qml
import QtCore

SplitView {
    id: splitView
    anchors.fill: parent

    ImageView {
        imageSize: Qt.size(1920, 1080)
        SplitView.fillWidth: true
    }

    Pane {
        SplitView.preferredWidth: 280
        SplitView.minimumWidth: 240
    }

    Component.onCompleted: restoreState(settings.panels)
    Component.onDestruction: settings.panels = saveState()

    Settings {
        id: settings
        property var panels
    }
}
```

Qt needs names to know where to save. Set them in Python, before the window opens:

```python
app.setOrganizationName("mrPlugins")
app.setApplicationName("paint")
```

## Choose a file or a folder

A `PathButton` opens the dialog of the system. The menu next to it has the bookmarks of the user,
which a `Bookmarks` keeps for each tool:

```python
self._bookmarks = Bookmarks("paint")  # The name of the tool.
```

```qml
PathButton {
    text: "Choose an image"
    bookmarks: backend.bookmarks
    extensions: ["png", "exr"]  // Or `choosesFolder: true`.
    onChosen: path => backend.loadImage(path)
}
```

## Move the rows of a list

`ReorderList` shows the move, and your backend does it:

```qml
ReorderList {
    model: backend.layers.length
    selectedIndex: backend.selected
    onMoved: (from, to) => backend.moveLayer(from, to)

    delegate: ReorderRow {
        height: 32  // The same for all the rows.

        Label {
            text: backend.layers[parent.index].name
        }
    }
}
```

With a button, call `animateMove(from, to)` after the change, so that the rows also slide.

## Give a shortcut to a button

```qml
BarButton {
    text: "New Layer"
    shortcut: "N"
    onClicked: backend.addLayer()
}
```

The tooltip shows it. It does nothing while a dialog is open. In a text box, a letter is typed instead.
