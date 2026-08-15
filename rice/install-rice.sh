#!/usr/bin/env bash
# Install the Neotokyo "full rice": polybar + picom + rofi + plank,
# replacing the XFCE panel.
#
# Everything is user-level and reversible via uninstall-rice.sh.
set -uo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$SRC")"
BASE="$ROOT/.baseline-rice"

say() { printf '  %s\n' "$*"; }

# --- preflight -------------------------------------------------------------
missing=()
for b in polybar picom rofi plank; do command -v "$b" >/dev/null || missing+=("$b"); done
if (( ${#missing[@]} )); then
  echo "Missing: ${missing[*]}" >&2
  echo "Install first:  sudo apt install -y polybar picom rofi plank fonts-font-awesome" >&2
  exit 1
fi

# --- 1. baseline -----------------------------------------------------------
if [[ ! -f "$BASE" ]]; then
  say "recording baseline -> $BASE"
  {
    echo "# Neotokyo rice baseline $(date -Iseconds)"
    echo "OLD_COMPOSITING=$(xfconf-query -c xfwm4 -p /general/use_compositing 2>/dev/null || echo true)"
    echo "OLD_SESSION_CLIENT2=$(xfconf-query -c xfce4-session -p /sessions/Failsafe/Client2_Command 2>/dev/null | tail -n +3 | tr '\n' ' ' | sed 's/ *$//')"
  } > "$BASE"
  cp ~/.config/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml \
     "$ROOT/backups/panel-prerice-$(date +%Y%m%d-%H%M%S).xml" 2>/dev/null || true
else
  say "baseline already recorded"
fi

# --- 2. configs ------------------------------------------------------------
say "installing configs"
mkdir -p ~/.config/polybar ~/.config/rofi ~/.config/autostart
install -m644 "$SRC/polybar-config.ini"   ~/.config/polybar/config.ini
install -m755 "$SRC/launch.sh"            ~/.config/polybar/launch.sh
install -m644 "$SRC/picom.conf"           ~/.config/picom.conf
install -m644 "$SRC/rofi-neotokyo.rasi"   ~/.config/rofi/neotokyo.rasi

# --- 3. stop the XFCE panel, hand compositing to picom ---------------------
say "stopping xfce4-panel"
xfce4-panel --quit >/dev/null 2>&1 || true

# xfwm4's compositor and picom fight over the same X composite overlay —
# running both gives flicker or a black screen. picom takes over.
say "disabling xfwm4 compositing (picom takes over)"
xfconf-query -c xfwm4 -p /general/use_compositing -s false

# --- 4. autostart ----------------------------------------------------------
say "writing autostart entries"
write_autostart() {  # write_autostart <name> <exec> <comment>
  cat > ~/.config/autostart/"$1".desktop <<EOF
[Desktop Entry]
Type=Application
Name=$1
Exec=$2
Comment=$3
X-GNOME-Autostart-enabled=true
NoDisplay=true
EOF
}
write_autostart "neotokyo-picom"   "picom --config $HOME/.config/picom.conf" "Neotokyo compositor"
write_autostart "neotokyo-polybar" "$HOME/.config/polybar/launch.sh"         "Neotokyo status bar"
write_autostart "neotokyo-plank"   "plank"                                    "Neotokyo dock"

# Stop the XFCE panel coming back on next login.
#
# The panel is NOT started by an autostart .desktop — xfce4-session launches
# it as Client2 of the Failsafe session, and SaveOnExit=false means that list
# is used on every login. Shadowing an autostart file therefore does nothing;
# this is the property that actually controls it.
say "disabling xfce4-panel in the session (Client2 -> /bin/true)"
xfconf-query -c xfce4-session -p /sessions/Failsafe/Client2_Command \
  -t string -s "/bin/true" --force-array

# --- 5. start everything ---------------------------------------------------
say "starting picom"
pkill -x picom >/dev/null 2>&1 || true
sleep 1
nohup picom --config ~/.config/picom.conf >/tmp/picom.log 2>&1 & disown
sleep 2

say "starting polybar"
~/.config/polybar/launch.sh

say "starting plank (left edge — the bottom island owns bottom-centre)"
PLANK="net.launchpad.plank.dock.settings:/net/launchpad/plank/docks/dock1/"
gsettings set "$PLANK" position  "left"        2>/dev/null || true
gsettings set "$PLANK" alignment "center"      2>/dev/null || true
gsettings set "$PLANK" icon-size 36            2>/dev/null || true
gsettings set "$PLANK" hide-mode "intelligent" 2>/dev/null || true
pkill -x plank >/dev/null 2>&1 || true
sleep 1
nohup plank >/tmp/plank.log 2>&1 & disown
sleep 2

echo
say "running:"
for p in picom polybar plank; do
  if pgrep -x "$p" >/dev/null; then say "   $p  OK ($(pgrep -xc "$p") proc)"; else say "   $p  NOT RUNNING — see /tmp/$p.log"; fi
done
echo
say "Revert any time:  $SRC/uninstall-rice.sh"
