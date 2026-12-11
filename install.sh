#!/usr/bin/env bash
# Install the CB Monitor theme files into your home folder. Installing does NOT
# switch your theme: run `cb-theme day` (or click the CB Monitor Theme launcher).
#
#   ./install.sh            build + install (safe to re-run after changes)
#   ./install.sh --remove   switch back to your default theme and remove every installed file
#
# Writes only under ~/.local/share, ~/.local/bin and (when switching) ~/.config.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SHARE="$HOME/.local/share"
BIN="$HOME/.local/bin"
DATA="$SHARE/cb-monitor"

INSTALLED=(
  "$SHARE/color-schemes/CBMonitor.colors"
  "$SHARE/color-schemes/CBMonitorNight.colors"
  "$SHARE/plasma/desktoptheme/cb-monitor"
  "$SHARE/plasma/look-and-feel/org.cbmonitor.day.desktop"
  "$SHARE/plasma/look-and-feel/org.cbmonitor.night.desktop"
  "$SHARE/aurorae/themes/CBMonitor"
  "$SHARE/aurorae/themes/CBMonitorNight"
  "$SHARE/kwin/effects/cbscanopen"
  "$SHARE/kwin/scripts/cbsolid"
  "$SHARE/konsole/CB-Monitor.colorscheme"
  "$SHARE/konsole/CB-Monitor-Night.colorscheme"
  "$SHARE/konsole/CB Monitor.profile"
  "$SHARE/konsole/CB Monitor Night.profile"
  "$SHARE/applications/cb-monitor-theme.desktop"
  "$DATA"
  "$BIN/cb-theme"
  "$HOME/.config/opencode/themes/cb-monitor.json"
  "$SHARE/wallpapers/CBMonitor"
)

if [[ "${1:-}" == "--remove" ]]; then
  if [ -x "$BIN/cb-theme" ] && [ "$(cat "$HOME/.config/cb-monitor/current" 2>/dev/null || echo default)" != default ]; then
    "$BIN/cb-theme" default || true
  fi
  for p in "${INSTALLED[@]}"; do rm -rf -- "$p"; done
  echo "Removed CB Monitor. Your saved default and backups stay in ~/.config/cb-monitor."
  echo "The B612 Mono font stays in ~/.local/share/fonts/B612Mono (delete it by hand if you like)."
  exit 0
fi

python3 -I "$HERE/build/build.py" >/dev/null
python3 -I "$HERE/build/konsole.py" >/dev/null
python3 -I "$HERE/build/opencode.py" >/dev/null
# Wallpapers are pre-rendered in the repo; re-render only when rsvg-convert is available.
if command -v rsvg-convert >/dev/null; then python3 -I "$HERE/build/wallpaper.py" >/dev/null; fi

mkdir -p "$SHARE" "$BIN" "$DATA" "$SHARE/konsole" "$SHARE/applications"
# Theme packages: theme/ mirrors ~/.local/share.
for d in color-schemes plasma/desktoptheme/cb-monitor plasma/look-and-feel/org.cbmonitor.day.desktop \
         plasma/look-and-feel/org.cbmonitor.night.desktop aurorae/themes/CBMonitor \
         aurorae/themes/CBMonitorNight kwin/effects/cbscanopen kwin/scripts/cbsolid; do
  if [ -d "$HERE/theme/$d" ] && [ "$d" != color-schemes ]; then
    rm -rf -- "$SHARE/$d"
    mkdir -p "$(dirname "$SHARE/$d")"
    cp -r "$HERE/theme/$d" "$SHARE/$d"
  fi
done
mkdir -p "$SHARE/color-schemes"
install -m 644 "$HERE/theme/color-schemes/"*.colors "$SHARE/color-schemes/"

# Konsole, terminal welcome message, fastfetch.
install -m 644 "$HERE/konsole/"*.colorscheme "$HERE/konsole/"*.profile "$SHARE/konsole/"
install -m 644 "$HERE/motd/cb-motd.json" "$DATA/motd.json"
install -m 644 "$HERE/motd/cb-monitor-motd.sh" "$DATA/cb-monitor-motd.sh"
install -m 644 "$HERE/shell/cb-monitor-fetch.sh" "$HERE/shell/fastfetch.jsonc" "$HERE/shell/logo.txt" \
  "$HERE/shell/dock-layout.js" "$HERE/shell/kwin-glass.py" "$HERE/theme/cb-monitor/"launcher-*.svg "$DATA/"
# Drop Plasma's cached copy of the CB style so changed SVGs are picked up.
rm -f "$HOME/.cache/"plasma_theme_cb-monitor* "$HOME/.cache/"plasma-svgelements-cb-monitor* 2>/dev/null || true

# Wallpaper package (day in images/, night in images_dark/).
rm -rf -- "$SHARE/wallpapers/CBMonitor"
mkdir -p "$SHARE/wallpapers"
cp -r "$HERE/theme/wallpapers/CBMonitor" "$SHARE/wallpapers/CBMonitor"

# OpenCode theme (selectable as "cb-monitor"; cb-theme turns it on and off).
mkdir -p "$HOME/.config/opencode/themes"
install -m 644 "$HERE/opencode/cb-monitor.json" "$HOME/.config/opencode/themes/cb-monitor.json"

# Fonts (B612 Mono) if not already there.
if [ -d "$HERE/fonts/B612Mono" ] && [ ! -d "$SHARE/fonts/B612Mono" ]; then
  mkdir -p "$SHARE/fonts" && cp -r "$HERE/fonts/B612Mono" "$SHARE/fonts/"
fi

# Switch command + launcher entry.
install -m 755 "$HERE/bin/cb-theme" "$BIN/cb-theme"
cat > "$SHARE/applications/cb-monitor-theme.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=CB Monitor Theme
GenericName=Theme switcher
Comment=Click to cycle: Default → CB Monitor → CB Monitor Night
Icon=preferences-desktop-theme-global
Exec=$BIN/cb-theme cycle
Terminal=false
Categories=Settings;DesktopSettings;
Keywords=theme;gundam;monochrome;cb;
Actions=day;night;default;

[Desktop Action day]
Name=CB Monitor (day)
Exec=$BIN/cb-theme day

[Desktop Action night]
Name=CB Monitor (night)
Exec=$BIN/cb-theme night

[Desktop Action default]
Name=Default theme
Exec=$BIN/cb-theme default
EOF

echo "Installed CB Monitor. Your theme hasn't changed yet."
echo "Switch with:  cb-theme day | night | default | cycle | status"
echo "Or open the launcher, search 'CB Monitor Theme', and right-click it to pin it to the panel."
