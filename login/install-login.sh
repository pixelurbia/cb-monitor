#!/usr/bin/env bash
# Install the CB Lock-On animated backdrop for Plasma Login Manager (Plasma 6.6+), and as a desktop wallpaper.
#
#   ./install-login.sh            install for you (desktop + Settings list) and, with sudo, for the login screen
#   ./install-login.sh --remove   remove it again
#
# Plasma Login Manager draws its own login box; only the wallpaper and the synced colours/fonts can change.
# It runs as the 'plasmalogin' user, so the plugin and the B612 Mono font are copied into that user's home
# (/var/lib/plasmalogin/.local/share). /usr is read-only on Fedora Atomic / Bazzite, so nothing goes there.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ID=org.cbmonitor.lockon
FONTS="$HERE/../fonts/B612Mono"
GREETER_HOME=$(getent passwd plasmalogin | cut -d: -f6 || true)

if [[ "${1:-}" == "--remove" ]]; then
  rm -rf "$HOME/.local/share/plasma/wallpapers/$ID"
  [ -n "$GREETER_HOME" ] && sudo rm -rf "$GREETER_HOME/.local/share/plasma/wallpapers/$ID" "$GREETER_HOME/.local/share/fonts/B612Mono" \
    /etc/plasmalogin.conf.d/cb-lockon.conf
  echo "Removed CB Lock-On. Pick another wallpaper in System Settings → Login Screen if it was selected."
  exit 0
fi

# 1. For you: shows up in System Settings (Login Screen and desktop wallpaper lists).
mkdir -p "$HOME/.local/share/plasma/wallpapers"
rm -rf "$HOME/.local/share/plasma/wallpapers/$ID"
cp -r "$HERE/$ID" "$HOME/.local/share/plasma/wallpapers/$ID"
echo "Installed for you: ~/.local/share/plasma/wallpapers/$ID"

# 2. For the login screen (needs sudo).
if [ -z "$GREETER_HOME" ]; then
  echo "No 'plasmalogin' user: Plasma Login Manager isn't installed, so only the desktop wallpaper was installed."
  exit 0
fi
echo "Copying into the login screen's home ($GREETER_HOME); sudo will ask for your password."
sudo install -d -o plasmalogin -g plasmalogin "$GREETER_HOME/.local" "$GREETER_HOME/.local/share" \
  "$GREETER_HOME/.local/share/plasma" "$GREETER_HOME/.local/share/plasma/wallpapers" "$GREETER_HOME/.local/share/fonts"
sudo rm -rf "$GREETER_HOME/.local/share/plasma/wallpapers/$ID" "$GREETER_HOME/.local/share/fonts/B612Mono"
sudo cp -r "$HERE/$ID" "$GREETER_HOME/.local/share/plasma/wallpapers/$ID"
sudo cp -r "$FONTS" "$GREETER_HOME/.local/share/fonts/B612Mono"
sudo chown -R plasmalogin:plasmalogin "$GREETER_HOME/.local/share/plasma/wallpapers/$ID" "$GREETER_HOME/.local/share/fonts/B612Mono"
# Select it: a drop-in in /etc/plasmalogin.conf.d ([Greeter] WallpaperPluginId), read by the login screen.
sudo install -d /etc/plasmalogin.conf.d
printf '# CB Monitor: animated CB Lock-On login backdrop (remove this file for the default)\n[Greeter]\nWallpaperPluginId=%s\nWallpaperPlugin=%s\n' "$ID" "$ID" \
  | sudo tee /etc/plasmalogin.conf.d/cb-lockon.conf >/dev/null
echo
echo "Done: the login screen now uses CB Lock-On (log out to see it)."
echo "Optional: System Settings → Login Screen → apply/sync Plasma settings, so the login box itself"
echo "uses the CB Monitor colours and font."
