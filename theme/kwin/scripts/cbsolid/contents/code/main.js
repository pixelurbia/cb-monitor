// CB Solid Window: a shortcut that keeps the focused window 100% opaque while it is unfocused.
// The CB Monitor glass rule (kwinrulesrc) makes unfocused windows see-through. KWin re-applies that
// rule on every focus change, so pinned windows are set back to opaque right after each change.
// Pins last until the window closes (or the toggle is pressed again).

var pinned = [];   // windows kept solid
var watched = [];  // windows whose signals are connected (KWin windows can't take custom properties)

function isPinned(w) { return pinned.indexOf(w) >= 0; }

function keepSolid(w) {
    if (isPinned(w) && w.opacity < 1.0) w.opacity = 1.0;
}

function osd(text, icon) {
    callDBus("org.kde.plasmashell", "/org/kde/osdService", "org.kde.osdService", "showText", icon, text);
}

function watch(w) {
    if (!w || watched.indexOf(w) >= 0) return;
    watched.push(w);
    w.activeChanged.connect(function () { keepSolid(w); });
    w.opacityChanged.connect(function () { keepSolid(w); });
}

function toggle() {
    var w = workspace.activeWindow;
    if (!w || w.desktopWindow || w.dock) return;
    watch(w);
    var i = pinned.indexOf(w);
    if (i >= 0) {
        pinned.splice(i, 1);
        osd("Window: normal (see-through when unfocused)", "view-visible-symbolic");
    } else {
        pinned.push(w);
        w.opacity = 1.0;
        osd("Window: stays solid", "window-pin-symbolic");
    }
}

workspace.windowRemoved.connect(function (w) {
    var i = pinned.indexOf(w);
    if (i >= 0) pinned.splice(i, 1);
    i = watched.indexOf(w);
    if (i >= 0) watched.splice(i, 1);
});

registerShortcut("CB Solid Window", "CB Monitor: keep this window solid when unfocused (toggle)",
                 "Ctrl+0", toggle);
