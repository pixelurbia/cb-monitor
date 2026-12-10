#!/usr/bin/env bash
# Swap Bazzite's welcome message for the CB Monitor-styled one (or put it back).
#   ./install-motd.sh            install
#   ./install-motd.sh --remove   restore the stock welcome message
# Touches only: ~/.config/no-show-user-motd, ~/.config/cb-monitor/motd.json,
#               ~/.bashrc.d/cb-monitor-motd.sh
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)/motd"
FLAG="$HOME/.config/no-show-user-motd"
STYLE="$HOME/.config/cb-monitor/motd.json"
HOOK="$HOME/.bashrc.d/cb-monitor-motd.sh"

if [[ "${1:-}" == "--remove" ]]; then
  rm -f -- "$HOOK" "$STYLE" "$FLAG"
  rmdir "$HOME/.config/cb-monitor" 2>/dev/null || true
  echo "Removed the CB welcome message; Bazzite's own message is back."
  exit 0
fi

mkdir -p "$HOME/.config/cb-monitor" "$HOME/.bashrc.d"
install -m 644 "$SRC/cb-motd.json" "$STYLE"
install -m 644 "$SRC/cb-monitor-motd.sh" "$HOOK"
touch "$FLAG"   # same switch ujust toggle-user-motd uses to hide the stock message
echo "Installed. Open a new Konsole tab to see it."
