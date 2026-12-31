import QtQuick

/**
 * Cube of the Meshroom logo that tumbles while something loads.
 *
 * A plugin can draw something else: give the address of its own compiled shader to `fragmentShader`.
 * The shader receives the properties below, and those that the plugin adds.
 */

ShaderEffect {
    id: root

    property real progress: 0  // Position in the loop, from 0 to 1.
    property int loopDuration: 3000

    property real extent: 1.8  // Half of the width, when the cube goes from -1 to 1.
    property real pixelSize: 2 * extent / Math.max(width, 1)
    property color edgeColor: "white"
    property color faceColor: "#2690d2"
    property color lightColor: "#41bef5"

    implicitWidth: 48
    implicitHeight: 48
    fragmentShader: Qt.resolvedUrl("shaders/loadingIndicator.frag.qsb")

    // Unlike the other animations, it can go on while the window is busy.
    UniformAnimator {
        target: root
        uniform: "progress"
        from: 0
        to: 1
        duration: root.loopDuration
        loops: Animation.Infinite
        running: root.visible
    }
}
