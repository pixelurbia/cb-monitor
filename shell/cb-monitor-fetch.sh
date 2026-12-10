# CB Monitor: point fastfetch / neofetch at the CB layout and logo.
# Placed in ~/.bashrc.d by `cb-theme day|night`, removed by `cb-theme default`.
case $- in *i*) ;; *) return 0 ;; esac
if [ -x /usr/bin/fastfetch ] && [ -f "$HOME/.local/share/cb-monitor/fastfetch.jsonc" ]; then
  alias fastfetch='/usr/bin/fastfetch -c "$HOME/.local/share/cb-monitor/fastfetch.jsonc"'
  alias neofetch='/usr/bin/fastfetch -c "$HOME/.local/share/cb-monitor/fastfetch.jsonc"'
  alias neowofetch='/usr/bin/fastfetch -c "$HOME/.local/share/cb-monitor/fastfetch.jsonc"'
fi
