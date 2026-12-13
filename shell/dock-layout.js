// CB Monitor dock layout (Plasma desktop scripting, run by `cb-theme dock on`).
// Replaces the panels with:
//   - a centred floating dock: app-grid launcher + icon-only task manager
//   - a small floating pill at the bottom right: system tray + clock
// Pinned apps are carried over from the old task manager. `cb-theme dock off`
// (and `cb-theme default`) put the original panel config back from a backup.
var ICON = "@ICON@";
var ISLAND = "@ISLAND@";
var ISLAND_SCREEN = "@ISLAND_SCREEN@";   // a number, or "auto" = the primary monitor
@PRIMARY_JS@   // sets prim: Plasma's number for the primary monitor (its screen 0 isn't always the primary)
var launchers = "";
var old = panels();
for (var i = 0; i < old.length && !launchers; i++) {
    var ws = old[i].widgets("org.kde.plasma.icontasks").concat(old[i].widgets("org.kde.plasma.taskmanager"));
    for (var j = 0; j < ws.length && !launchers; j++) {
        ws[j].currentConfigGroup = ["General"];
        launchers = ws[j].readConfig("launchers", "");
    }
}
// Remove the old panels, except the CB Island's: leaving it in place keeps the island's settings
// (Plasma forgets a widget's settings when its panel goes).
var hasIsland = false;
for (var i = 0; i < old.length; i++) {
    if (old[i].widgets("org.cbmonitor.island").length) {
        if (ISLAND === "on") { hasIsland = true; continue; }
    }
    old[i].remove();
}

var dock = new Panel("org.kde.panel");
dock.screen = prim;
dock.location = "bottom";
dock.height = 54;
dock.floating = true;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.hiding = "none";

var menu = dock.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", ICON);

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
if (launchers) {
    tasks.writeConfig("launchers", launchers);
}

var tray = new Panel("org.kde.panel");
tray.screen = prim;
tray.location = "bottom";
tray.height = 38;
tray.floating = true;
tray.lengthMode = "fit";
tray.alignment = "right";
tray.hiding = "none";
tray.addWidget("org.kde.plasma.systemtray");
tray.addWidget("org.kde.plasma.digitalclock");

if (ISLAND === "on" && !hasIsland) {
    // No-background panel layout from the island install (falls back to a normal panel).
    var top;
    try { top = new Panel("org.cbmonitor.islandpanel"); } catch (e) { top = null; }
    if (!top) top = new Panel("org.kde.panel");
    var isc = /^[0-9]+$/.test(ISLAND_SCREEN) ? parseInt(ISLAND_SCREEN, 10) : prim;
    top.screen = isc < screenCount ? isc : prim;
    top.location = "top";
    top.height = 38;
    // Not floating: a floating panel only takes clicks where its background is, and the
    // island panel has none, so the middle of the pill was click-through.
    top.floating = false;
    top.lengthMode = "fit";
    top.alignment = "center";
    top.hiding = "none";
    top.addWidget("org.cbmonitor.island");
}

print("cb-dock: ok, launchers=" + launchers + ", island=" + ISLAND);
