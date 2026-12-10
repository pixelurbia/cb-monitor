/*
    CB Monitor boot readout splash (shown after login while Plasma starts).
    Colours are replaced per variant by build.py: #16181b #e6e8e4 #9a9d9f #5b5f63 #5b5f63
*/
import QtQuick

Rectangle {
    id: root
    color: "#16181b"

    // Set by ksplashqml as Plasma starts up (roughly 1..6).
    property int stage: 0
    readonly property real progress: Math.min(stage / 6, 1)
    readonly property string mono: "B612 Mono"
    readonly property var lines: [
        "OSTREE DEPLOYMENT",
        "KWIN COMPOSITOR · WAYLAND",
        "PLASMASHELL",
        "PANELS + WIDGETS",
        "DESKTOP"
    ]

    // Bezel tabs at the screen edges, like the FMS monitor.
    Rectangle { width: 10; height: parent.height; color: "#5b5f63" }
    Rectangle { anchors.right: parent.right; width: 10; height: parent.height; color: "#5b5f63" }

    Text { x: 28; y: 24; text: "DEP 300.5 · DCPL"; color: "#e6e8e4"; font.family: root.mono; font.bold: true; font.pixelSize: 14 }
    Text { anchors.right: parent.right; anchors.rightMargin: 28; y: 24; text: "CNTL 8140.510"; color: "#e6e8e4"; font.family: root.mono; font.bold: true; font.pixelSize: 14 }
    Text { x: 28; anchors.bottom: parent.bottom; anchors.bottomMargin: 24; text: "CB MONITOR · BAZZITE"; color: "#9a9d9f"; font.family: root.mono; font.pixelSize: 12 }

    Row {
        anchors.centerIn: parent
        spacing: Math.round(root.width * 0.06)

        // Range ring: progress drawn as a heavy segment, thin outer ring, chevron.
        Canvas {
            id: ring
            width: Math.round(Math.min(root.width, root.height) * 0.42)
            height: width
            property real p: root.progress
            onPChanged: requestPaint()
            Behavior on p { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
            onPaint: {
                const c = getContext("2d");
                const w = width, cx = w / 2, cy = w / 2;
                c.reset();
                c.lineWidth = 1.5; c.strokeStyle = "#e6e8e4";
                c.beginPath(); c.arc(cx, cy, w * 0.47, 0, Math.PI * 2); c.stroke();
                c.lineWidth = 1; c.strokeStyle = "#5b5f63";
                c.beginPath(); c.arc(cx, cy, w * 0.31, 0, Math.PI * 2); c.stroke();
                c.beginPath(); c.moveTo(w * 0.03, cy); c.lineTo(w * 0.2, cy); c.moveTo(w * 0.8, cy); c.lineTo(w * 0.97, cy); c.stroke();
                // remaining track
                c.lineWidth = w * 0.02; c.strokeStyle = "#5b5f63";
                c.beginPath(); c.arc(cx, cy, w * 0.42, -Math.PI / 2 + p * Math.PI * 2, Math.PI * 1.5); c.stroke();
                // progress
                c.strokeStyle = "#e6e8e4";
                c.beginPath(); c.arc(cx, cy, w * 0.42, -Math.PI / 2, -Math.PI / 2 + p * Math.PI * 2); c.stroke();
                // chevron
                c.lineWidth = 3; c.strokeStyle = "#e6e8e4";
                c.beginPath();
                c.moveTo(cx, cy - w * 0.2); c.lineTo(cx + w * 0.12, cy + w * 0.07);
                c.lineTo(cx, cy + w * 0.01); c.lineTo(cx - w * 0.12, cy + w * 0.07); c.closePath(); c.stroke();
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                y: parent.height * 0.64
                text: Math.round(root.progress * 100) + "%"
                color: "#e6e8e4"; font.family: root.mono; font.bold: true
                font.pixelSize: Math.round(parent.width * 0.09)
            }
        }

        // Readout column.
        Column {
            anchors.verticalCenter: parent.verticalCenter
            width: Math.round(root.width * 0.34)
            spacing: 18

            Text { text: "SYSTEM START · DEPLOYMENT 0"; color: "#9a9d9f"; font.family: root.mono; font.pixelSize: 13; font.letterSpacing: 2 }
            Text { text: "CB-OS\nINITIALISING"; color: "#e6e8e4"; font.family: root.mono; font.bold: true; font.pixelSize: Math.round(root.height * 0.06); lineHeight: 0.95 }

            Column {
                width: parent.width
                Rectangle { width: parent.width; height: 1; color: "#e6e8e4" }
                Repeater {
                    model: root.lines
                    delegate: Item {
                        width: parent.width; height: 32
                        readonly property bool done: root.stage > index + 1
                        readonly property bool busy: root.stage === index + 1
                        Text { anchors.verticalCenter: parent.verticalCenter; text: modelData; font.family: root.mono; font.pixelSize: 15; color: parent.done || parent.busy ? "#e6e8e4" : "#5b5f63" }
                        Text { anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter; text: parent.done ? "OK" : (parent.busy ? "LOADING" : "QUEUED"); font.family: root.mono; font.bold: parent.done; font.pixelSize: 15; color: parent.done || parent.busy ? "#e6e8e4" : "#5b5f63" }
                        Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 1; color: "#5b5f63"; opacity: 0.5 }
                    }
                }
            }

            // Segmented progress bar.
            Row {
                spacing: 4
                Repeater {
                    model: 20
                    delegate: Rectangle {
                        width: 14; height: 16
                        color: index < Math.round(root.progress * 20) ? "#e6e8e4" : "transparent"
                        border.width: 1; border.color: "#e6e8e4"
                    }
                }
            }
        }
    }
}
