// LockOnScene: the CB Monitor "Lock-On" login backdrop (design C), day palette.
// Pure QtQuick + Shapes so it runs in the login greeter, on the desktop, or in a test window.
// Sizes are designed at 900 px screen height and scale with the screen.
import QtQuick
import QtQuick.Shapes

Rectangle {
    id: scene
    property int bracketWidth: 460
    property int bracketHeight: 520
    property int bracketOffsetY: 0
    property bool animate: true

    readonly property color ink: "#121314"
    readonly property color ink2: "#4a4d50"
    readonly property color rule: "#9a9d9f"
    readonly property color alt: "#e2e5e0"
    readonly property real s: Math.max(0.5, height / 900)
    readonly property real cx: width / 2
    readonly property real cy: height / 2

    color: "#eef0ec"
    clip: true

    // ---- falling GN particles: columns of dots that slide down one gap and repeat (seamless)
    Repeater {
        model: [
            { x: 0.083, gap: 34, w: 2.5, dur: 9000 },  { x: 0.18, gap: 52, w: 2, dur: 14000 },
            { x: 0.285, gap: 44, w: 3, dur: 11000 },   { x: 0.715, gap: 40, w: 2, dur: 12000 },
            { x: 0.82, gap: 30, w: 3, dur: 8000 },     { x: 0.925, gap: 58, w: 2, dur: 15000 }
        ]
        delegate: Item {
            id: col
            required property var modelData
            readonly property real gap: modelData.gap * scene.s
            x: scene.width * modelData.x
            width: 1; height: scene.height
            opacity: 0.35
            Item {
                id: dots
                width: 1; height: scene.height + col.gap
                y: -col.gap
                Repeater {
                    model: Math.ceil(dots.height / col.gap) + 1
                    delegate: Rectangle {
                        required property int index
                        width: col.modelData.w * scene.s; height: width; radius: width / 2
                        x: -width / 2; y: index * col.gap
                        color: scene.ink
                    }
                }
                NumberAnimation on y {
                    from: -col.gap; to: 0
                    duration: col.modelData.dur * col.gap / 240 / scene.s
                    loops: Animation.Infinite
                    running: scene.animate
                }
            }
        }
    }

    // ---- planet horizon (bottom)
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            fillColor: scene.alt
            strokeColor: scene.ink
            strokeWidth: 1.5
            startX: -0.07 * scene.width; startY: scene.height
            PathQuad { controlX: scene.cx; controlY: scene.height - 260 * scene.s; x: 1.07 * scene.width; y: scene.height }
        }
        ShapePath {
            fillColor: "transparent"
            strokeColor: scene.rule
            strokeWidth: 1
            startX: -0.07 * scene.width; startY: scene.height
            PathQuad { controlX: scene.cx; controlY: scene.height - 200 * scene.s; x: 1.07 * scene.width; y: scene.height }
        }
    }

    // ---- static reticle: circle + four ticks
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            fillColor: "transparent"; strokeColor: scene.rule; strokeWidth: 1
            PathAngleArc { centerX: scene.cx; centerY: scene.cy; radiusX: 300 * scene.s; radiusY: 300 * scene.s; startAngle: 0; sweepAngle: 360 }
        }
        ShapePath {
            fillColor: "transparent"; strokeColor: scene.rule; strokeWidth: 1
            startX: scene.cx - 320 * scene.s; startY: scene.cy
            PathLine { x: scene.cx - 250 * scene.s; y: scene.cy }
            PathMove { x: scene.cx + 250 * scene.s; y: scene.cy }
            PathLine { x: scene.cx + 320 * scene.s; y: scene.cy }
            PathMove { x: scene.cx; y: scene.cy - 320 * scene.s }
            PathLine { x: scene.cx; y: scene.cy - 250 * scene.s }
            PathMove { x: scene.cx; y: scene.cy + 250 * scene.s }
            PathLine { x: scene.cx; y: scene.cy + 320 * scene.s }
        }
    }

    // ---- outer dashed ring, slow clockwise
    Item {
        width: 700 * scene.s; height: width
        x: scene.cx - width / 2; y: scene.cy - height / 2
        Shape {
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                fillColor: "transparent"; strokeColor: scene.ink; strokeWidth: 1.5
                strokeStyle: ShapePath.DashLine
                dashPattern: [40 * scene.s, 20 * scene.s, 4 * scene.s, 20 * scene.s]
                PathAngleArc { centerX: 350 * scene.s; centerY: 350 * scene.s; radiusX: 340 * scene.s; radiusY: 340 * scene.s; startAngle: 0; sweepAngle: 360 }
            }
        }
        RotationAnimation on rotation { from: 0; to: 360; duration: 40000; loops: Animation.Infinite; running: scene.animate }
    }

    // ---- inner dotted ring with two markers, slow anticlockwise
    Item {
        width: 560 * scene.s; height: width
        x: scene.cx - width / 2; y: scene.cy - height / 2
        Shape {
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                fillColor: "transparent"; strokeColor: scene.ink2; strokeWidth: 1
                strokeStyle: ShapePath.DashLine
                dashPattern: [2 * scene.s, 8 * scene.s]
                PathAngleArc { centerX: 280 * scene.s; centerY: 280 * scene.s; radiusX: 268 * scene.s; radiusY: 268 * scene.s; startAngle: 0; sweepAngle: 360 }
            }
            ShapePath {
                fillColor: scene.ink; strokeColor: "transparent"
                startX: 280 * scene.s; startY: 10 * scene.s
                PathLine { x: 272 * scene.s; y: -4 * scene.s }
                PathLine { x: 288 * scene.s; y: -4 * scene.s }
                PathLine { x: 280 * scene.s; y: 10 * scene.s }
                PathMove { x: 280 * scene.s; y: 550 * scene.s }
                PathLine { x: 272 * scene.s; y: 564 * scene.s }
                PathLine { x: 288 * scene.s; y: 564 * scene.s }
                PathLine { x: 280 * scene.s; y: 550 * scene.s }
            }
        }
        RotationAnimation on rotation { from: 360; to: 0; duration: 70000; loops: Animation.Infinite; running: scene.animate }
    }

    // ---- lock-on brackets around the login box: snap in, flash, then breathe
    Item {
        id: brackets
        readonly property real bw: scene.bracketWidth * scene.s
        readonly property real bh: scene.bracketHeight * scene.s
        readonly property real arm: 38 * scene.s
        width: bw; height: bh
        x: scene.cx - bw / 2; y: scene.cy - bh / 2 + scene.bracketOffsetY * scene.s
        transformOrigin: Item.Center
        Shape {
            anchors.fill: parent
            preferredRendererType: Shape.CurveRenderer
            ShapePath {
                fillColor: "transparent"; strokeColor: scene.ink; strokeWidth: 3
                capStyle: ShapePath.FlatCap; joinStyle: ShapePath.MiterJoin
                startX: 1.5; startY: brackets.arm
                PathLine { x: 1.5; y: 1.5 }
                PathLine { x: brackets.arm; y: 1.5 }
                PathMove { x: brackets.bw - brackets.arm; y: 1.5 }
                PathLine { x: brackets.bw - 1.5; y: 1.5 }
                PathLine { x: brackets.bw - 1.5; y: brackets.arm }
                PathMove { x: brackets.bw - 1.5; y: brackets.bh - brackets.arm }
                PathLine { x: brackets.bw - 1.5; y: brackets.bh - 1.5 }
                PathLine { x: brackets.bw - brackets.arm; y: brackets.bh - 1.5 }
                PathMove { x: brackets.arm; y: brackets.bh - 1.5 }
                PathLine { x: 1.5; y: brackets.bh - 1.5 }
                PathLine { x: 1.5; y: brackets.bh - brackets.arm }
            }
        }
        SequentialAnimation {
            running: scene.animate
            ParallelAnimation {
                NumberAnimation { target: brackets; property: "scale"; from: 1.5; to: 1; duration: 1300; easing.type: Easing.OutCubic }
                NumberAnimation { target: brackets; property: "opacity"; from: 0; to: 1; duration: 1300 }
            }
            NumberAnimation { target: brackets; property: "opacity"; to: 0.3; duration: 110 }
            NumberAnimation { target: brackets; property: "opacity"; to: 1; duration: 110 }
            NumberAnimation { target: brackets; property: "opacity"; to: 0.3; duration: 110 }
            NumberAnimation { target: brackets; property: "opacity"; to: 1; duration: 110 }
            SequentialAnimation {
                loops: Animation.Infinite
                PauseAnimation { duration: 2600 }
                NumberAnimation { target: brackets; property: "scale"; to: 1.025; duration: 900; easing.type: Easing.InOutSine }
                NumberAnimation { target: brackets; property: "scale"; to: 1; duration: 900; easing.type: Easing.InOutSine }
            }
        }
    }

    // ---- corner readout
    Text {
        x: 56 * scene.s
        y: scene.height - height - 48 * scene.s
        text: "CB MONITOR · ORBIT 03\nGN-LINK STABLE"
        font.family: "B612 Mono"
        font.bold: true
        font.pixelSize: 11 * scene.s
        font.letterSpacing: 2 * scene.s
        lineHeight: 1.5
        color: scene.ink2
    }
}
