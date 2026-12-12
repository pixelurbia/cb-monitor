// CB Lock-On: animated CB Monitor backdrop for the Plasma login screen (or the desktop).
import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    accentColor: "#121314"

    LockOnScene {
        anchors.fill: parent
        bracketWidth: root.configuration.BracketWidth
        bracketHeight: root.configuration.BracketHeight
        bracketOffsetY: root.configuration.BracketOffsetY
        animate: root.configuration.Animate
    }
}
