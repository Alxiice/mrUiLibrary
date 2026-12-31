import QtQuick

/**
 * View with zoom and pan, for an image and what is drawn on it. The wheel zooms, and the middle
 * button pans. The left button is free for the tools of the plugin.
 *
 * The coordinates of its children are the pixels of the image. An item that draws at the size of the
 * view, like an OpenGL one, stays outside and uses `zoom` and `offset`.
 */

Rectangle {
    id: root

    required property size imageSize
    default property alias items: content.data

    readonly property real zoom: content.scale
    readonly property point offset: Qt.point(content.x, content.y)  // Corner of the image.
    property bool isFitted: true  // True until the user zooms or pans.

    /// Position of the mouse in the view, also while a tool drags.
    property point mouse
    /// Pixel under the mouse. It also changes with the zoom.
    readonly property point pixel: Qt.point(Math.floor((mouse.x - offset.x) / zoom),
                                            Math.floor((mouse.y - offset.y) / zoom))
    /// True when the mouse is on the image.
    readonly property bool hovered: hover.hovered
        && pixel.x >= 0 && pixel.x < imageSize.width
        && pixel.y >= 0 && pixel.y < imageSize.height

    color: "#16181a"
    clip: true
    onWidthChanged: if (isFitted) fit()
    onHeightChanged: if (isFitted) fit()
    onImageSizeChanged: if (isFitted) fit()

    /// Show the whole image, in the center.
    function fit() {
        isFitted = true
        if (imageSize.width <= 0 || imageSize.height <= 0)
            return  // There is no image yet.
        content.scale = Math.min(width / imageSize.width, height / imageSize.height)
        content.x = (width - imageSize.width * zoom) / 2
        content.y = (height - imageSize.height * zoom) / 2
    }

    /// Zoom around a point of the view, which does not move. The default point is the center.
    function zoomBy(factor: real, x = width / 2, y = height / 2) {
        if (imageSize.width <= 0 || imageSize.height <= 0)
            return
        // The zoom of a tiny or huge image that is fitted can already be out of the limits.
        const scale = Math.max(Math.min(0.01, zoom), Math.min(zoom * factor, Math.max(64, zoom)))
        content.x = x - (x - content.x) * scale / zoom
        content.y = y - (y - content.y) * scale / zoom
        content.scale = scale
        isFitted = false
    }

    Item {
        id: content
        width: root.imageSize.width
        height: root.imageSize.height
        transformOrigin: Item.TopLeft
    }

    // Above the items of the image, to also see the clicks that they keep.
    Item {
        anchors.fill: parent

        // HoverHandler does not follow the mouse during a drag, and this one does.
        PointHandler {
            acceptedButtons: Qt.AllButtons
            onPointChanged: {
                if (active)
                    root.mouse = point.position
            }
            onActiveChanged: {
                if (active)
                    root.forceActiveFocus()  // Takes the keyboard back from the text boxes.
            }
        }
    }

    HoverHandler {
        id: hover
        onPointChanged: root.mouse = point.position
    }

    WheelHandler {
        acceptedDevices: PointerDevice.Mouse | PointerDevice.TouchPad
        onWheel: event => root.zoomBy(Math.pow(1.25, event.angleDelta.y / 120), event.x, event.y)
    }

    DragHandler {
        acceptedButtons: Qt.MiddleButton
        target: content
        dragThreshold: 0
        onActiveChanged: root.isFitted = false
    }
}
