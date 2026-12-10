#!/usr/bin/env bash
# Install (or remove) the CB Monitor Konsole colour schemes and profiles.
# Touches only ~/.local/share/konsole. Does not change your default profile.
#   ./install-konsole.sh            install
#   ./install-konsole.sh --remove   uninstall
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)/konsole"
DEST="${KONSOLE_DIR:-$HOME/.local/share/konsole}"
FILES=("CB-Monitor.colorscheme" "CB-Monitor-Night.colorscheme" "CB Monitor.profile" "CB Monitor Night.profile")

if [[ "${1:-}" == "--remove" ]]; then
  for f in "${FILES[@]}"; do rm -f -- "$DEST/$f" && echo "removed $DEST/$f"; done
  exit 0
fi

mkdir -p "$DEST"
for f in "${FILES[@]}"; do
  install -m 644 -- "$SRC/$f" "$DEST/$f"
  echo "installed $DEST/$f"
done
echo
echo "Open Konsole → Settings → Switch Profile → CB Monitor (or CB Monitor Night)."
echo "To make it the default: Settings → Configure Konsole → Profiles → select it → Set as Default."
