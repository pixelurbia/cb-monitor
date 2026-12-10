# CB Monitor: Bazzite's welcome message, drawn with the CB Monitor style.
# Same text as the stock message (/usr/libexec/ublue-motd), but every colour
# uses terminal palette slot 4, so the Konsole colour scheme decides it.
# Installed by cb-monitor/install-motd.sh; remove with install-motd.sh --remove.
case $- in *i*) ;; *) return 0 ;; esac
if [ -z "$CBMOTDSOURCED" ] && [ -t 1 ] && command -v glow >/dev/null 2>&1 \
   && [ -f /usr/share/ublue-os/motd/env.sh ]; then
  CBMOTDSOURCED=Y
  . /usr/share/ublue-os/motd/env.sh
  envsubst < "${MOTD_TEMPLATE_FILE:-/usr/share/ublue-os/motd/template.md}" \
    | TERM=dumb glow -s "$HOME/.config/cb-monitor/motd.json" -w "$(tput cols 2>/dev/null || echo 80)" -
fi
