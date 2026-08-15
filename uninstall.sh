#!/usr/bin/env bash
# Revert everything install.sh changed, restoring the recorded baseline.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="Neotokyo"
BASELINE="$SRC/.baseline"

if [[ ! -f "$BASELINE" ]]; then
  echo "No baseline at $BASELINE — refusing to guess what to restore." >&2
  echo "Set your theme manually via Settings > Appearance." >&2
  exit 1
fi

# shellcheck disable=SC1090
source "$BASELINE"

echo "  restoring settings"
xfconf-query -c xsettings -p /Net/ThemeName          -s "$OLD_THEME"
xfconf-query -c xsettings -p /Net/IconThemeName      -s "$OLD_ICONS"
xfconf-query -c xfwm4     -p /general/theme          -s "$OLD_WM"
xfconf-query -c xsettings -p /Gtk/FontName           -s "$OLD_FONT"
xfconf-query -c xsettings -p /Gtk/MonospaceFontName  -s "$OLD_MONO"
xfconf-query -c xfwm4     -p /general/title_font     -s "$OLD_TITLEFONT"

# Terminal colours live in xfconf on XFCE 4.20, not terminalrc.
if [[ -n "${OLD_TERM_BG:-}" ]]; then
  echo "  restoring terminal colours"
  xfconf-query -c xfce4-terminal -p /color-background -s "$OLD_TERM_BG"
  xfconf-query -c xfce4-terminal -p /color-foreground -s "$OLD_TERM_FG"
  xfconf-query -c xfce4-terminal -p /color-cursor     -s "$OLD_TERM_CURSOR"
  xfconf-query -c xfce4-terminal -p /color-bold       -s "$OLD_TERM_BOLD"
  xfconf-query -c xfce4-terminal -p /color-selection  -s "$OLD_TERM_SEL"
  xfconf-query -c xfce4-terminal -p /font-name        -s "$OLD_TERM_FONT"
  xfconf-query -c xfce4-terminal -p /color-palette    -s "$OLD_TERM_PALETTE"
fi

echo "  removing installed files"
rm -rf "$HOME/.themes/$NAME"
rm -f  "$HOME/.local/share/xfce4/terminal/colorschemes/$NAME.theme"

# Restore any pre-existing user CSS / terminalrc, else remove ours.
restore() {  # restore <backup> <target>
  if [[ -f "$1" ]]; then cp "$1" "$2"; echo "    restored $2"
  else rm -f "$2"; echo "    removed  $2"; fi
}
restore "$SRC/.baseline-gtk3.css"   "$HOME/.config/gtk-3.0/gtk.css"
restore "$SRC/.baseline-gtk4.css"   "$HOME/.config/gtk-4.0/gtk.css"
restore "$SRC/.baseline-terminalrc" "$HOME/.config/xfce4/terminal/terminalrc"

xfce4-panel -r >/dev/null 2>&1 || true

echo
echo "  reverted to: $OLD_THEME / $OLD_WM / $OLD_FONT"
echo "  (wallpaper left in place — change it in Settings > Desktop if you want)"
