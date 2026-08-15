#!/usr/bin/env bash
# Revert the Neotokyo rice: stop polybar/picom/plank, restore the XFCE panel
# and xfwm4's own compositor.
set -uo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$SRC")"
BASE="$ROOT/.baseline-rice"

say() { printf '  %s\n' "$*"; }

say "stopping polybar / picom / plank"
polybar-msg cmd quit >/dev/null 2>&1 || true
pkill -x polybar >/dev/null 2>&1 || true
pkill -x picom   >/dev/null 2>&1 || true
pkill -x plank   >/dev/null 2>&1 || true
sleep 1

say "removing autostart entries"
rm -f ~/.config/autostart/neotokyo-picom.desktop \
      ~/.config/autostart/neotokyo-polybar.desktop \
      ~/.config/autostart/neotokyo-plank.desktop \
      ~/.config/autostart/xfce4-panel.desktop

# Restore xfwm4 compositing.
OLD_COMPOSITING=true
[[ -f "$BASE" ]] && source "$BASE"
say "restoring xfwm4 compositing = $OLD_COMPOSITING"
xfconf-query -c xfwm4 -p /general/use_compositing -s "$OLD_COMPOSITING"

# xfce4-session launches the panel as Client2 of the Failsafe session — NOT
# via an autostart .desktop — so this is what actually controls whether the
# panel returns at login.
OLD_SESSION_CLIENT2="${OLD_SESSION_CLIENT2:-xfce4-panel}"
say "restoring session Client2_Command = $OLD_SESSION_CLIENT2"
xfconf-query -c xfce4-session -p /sessions/Failsafe/Client2_Command \
  -t string -s "$OLD_SESSION_CLIENT2" --force-array

say "restarting xfce4-panel"
nohup xfce4-panel >/dev/null 2>&1 & disown
sleep 3

if pgrep -x xfce4-panel >/dev/null; then
  say "xfce4-panel is back."
else
  say "WARNING: panel did not start. Restore its config with:" >&2
  say "  cp $ROOT/backups/panel-prerice-*.xml \\" >&2
  say "     ~/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml" >&2
fi

echo
say "Polybar/picom/rofi configs are left in ~/.config (harmless when not running)."
