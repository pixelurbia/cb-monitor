import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_BracketWidth: bw.value
    property alias cfg_BracketHeight: bh.value
    property alias cfg_BracketOffsetY: by.value
    property alias cfg_Animate: anim.checked

    QQC2.CheckBox { id: anim; Kirigami.FormData.label: i18n("Animation:"); text: i18n("Animate") }
    QQC2.SpinBox { id: bw; Kirigami.FormData.label: i18n("Bracket width:"); from: 200; to: 1600; stepSize: 10 }
    QQC2.SpinBox { id: bh; Kirigami.FormData.label: i18n("Bracket height:"); from: 200; to: 1200; stepSize: 10 }
    QQC2.SpinBox { id: by; Kirigami.FormData.label: i18n("Bracket offset (down):"); from: -400; to: 400; stepSize: 10 }
    QQC2.Label { text: i18n("Brackets are in px at 900 px screen height; they scale with the screen.") ; opacity: 0.7 }
}
