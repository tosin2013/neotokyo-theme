#!/usr/bin/env bash
# Install the Neotokyo theme. User-level only — no sudo, no system paths,
# no package installs. Fully reversible via uninstall.sh.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="Neotokyo"
THEME_DIR="$HOME/.themes/$NAME"
BASELINE="$SRC/.baseline"

say() { printf '  %s\n' "$*"; }

# --------------------------------------------------------------------------
# 1. Capture the baseline FIRST, before anything is touched.
# --------------------------------------------------------------------------
if [[ ! -f "$BASELINE" ]]; then
  say "capturing baseline -> $BASELINE"
  {
    echo "# Neotokyo rollback baseline, captured $(date -Iseconds)"
    echo "OLD_THEME=$(xfconf-query -c xsettings -p /Net/ThemeName 2>/dev/null || echo Greybird)"
    echo "OLD_ICONS=$(xfconf-query -c xsettings -p /Net/IconThemeName 2>/dev/null || echo elementary-xfce)"
    echo "OLD_WM=$(xfconf-query -c xfwm4 -p /general/theme 2>/dev/null || echo Default)"
    echo "OLD_FONT=$(xfconf-query -c xsettings -p /Gtk/FontName 2>/dev/null || echo 'Noto Sans 9')"
    echo "OLD_MONO=$(xfconf-query -c xsettings -p /Gtk/MonospaceFontName 2>/dev/null || echo 'Monospace 10')"
    echo "OLD_TITLEFONT=$(xfconf-query -c xfwm4 -p /general/title_font 2>/dev/null || echo 'Sans Bold 9')"
  } > "$BASELINE"
  # Preserve any pre-existing user CSS so uninstall can restore it.
  [[ -f "$HOME/.config/gtk-3.0/gtk.css" ]] && cp "$HOME/.config/gtk-3.0/gtk.css" "$SRC/.baseline-gtk3.css"
  [[ -f "$HOME/.config/gtk-4.0/gtk.css" ]] && cp "$HOME/.config/gtk-4.0/gtk.css" "$SRC/.baseline-gtk4.css"
  [[ -f "$HOME/.config/xfce4/terminal/terminalrc" ]] && cp "$HOME/.config/xfce4/terminal/terminalrc" "$SRC/.baseline-terminalrc"
else
  say "baseline already recorded, keeping it"
fi

# --------------------------------------------------------------------------
# 2. Regenerate everything from _palette.py
# --------------------------------------------------------------------------
say "generating assets"
cd "$SRC"
python3 gen_base.py     >/dev/null   # recolour GTK's built-in stylesheets
python3 gen_css.py      >/dev/null   # prepends the recoloured base
python3 gen_xfwm4.py    >/dev/null   # exits non-zero if the matrix is incomplete
python3 gen_misc.py     >/dev/null
[[ -f "$HOME/Pictures/wallpapers/neotokyo-fallback.png" ]] || python3 gen_wallpaper.py >/dev/null

# --------------------------------------------------------------------------
# 3. Install files
# --------------------------------------------------------------------------
say "installing to $THEME_DIR"
mkdir -p "$THEME_DIR"/{gtk-3.0,gtk-4.0,xfwm4}
mkdir -p "$HOME/.config/gtk-3.0" "$HOME/.config/gtk-4.0"
mkdir -p "$HOME/.config/xfce4/terminal"
mkdir -p "$HOME/.local/share/xfce4/terminal/colorschemes"

install -m644 "$SRC/gtk3.css"          "$THEME_DIR/gtk-3.0/gtk.css"
install -m644 "$SRC/gtk4.css"          "$THEME_DIR/gtk-4.0/gtk.css"
install -m644 "$SRC/misc/index.theme"  "$THEME_DIR/index.theme"
install -m644 "$SRC/xfwm4/themerc"     "$THEME_DIR/xfwm4/themerc"
install -m644 "$SRC"/xfwm4/*.png       "$THEME_DIR/xfwm4/"

# Panel CSS goes to the *user* stylesheet — the panel does not read theme CSS.
install -m644 "$SRC/panel.css"         "$HOME/.config/gtk-3.0/gtk.css"
# libadwaita override.
install -m644 "$SRC/gtk4.css"          "$HOME/.config/gtk-4.0/gtk.css"

install -m644 "$SRC/misc/terminalrc"   "$HOME/.config/xfce4/terminal/terminalrc"
install -m644 "$SRC/misc/$NAME.theme"  "$HOME/.local/share/xfce4/terminal/colorschemes/$NAME.theme"

# --------------------------------------------------------------------------
# 4. Wire it up
# --------------------------------------------------------------------------
say "applying settings"
xfconf-query -c xsettings -p /Net/ThemeName          -s "$NAME"
xfconf-query -c xfwm4     -p /general/theme          -s "$NAME"
xfconf-query -c xsettings -p /Gtk/FontName           -s "Ubuntu Sans 10"
xfconf-query -c xsettings -p /Gtk/MonospaceFontName  -s "Ubuntu Sans Mono 11"
xfconf-query -c xfwm4     -p /general/title_font     -s "Ubuntu Sans Medium 10"

# Font rendering
xfconf-query -c xsettings -p /Xft/Antialias -s 1
xfconf-query -c xsettings -p /Xft/Hinting   -s 1
xfconf-query -c xsettings -p /Xft/HintStyle -s "hintslight"
xfconf-query -c xsettings -p /Xft/RGBA      -s "rgb"

# Terminal colours.
# XFCE 4.20's terminal reads its palette from *xfconf*, not from terminalrc —
# writing terminalrc alone has no effect (verified: the menubar still showed
# despite MiscMenubarDefault=FALSE). terminalrc is still installed for the
# non-colour prefs and for older versions, but these are what actually apply.
TERM_PALETTE="$(python3 -c 'from _palette import ANSI; print(";".join(ANSI))')"
xfconf-query -c xfce4-terminal -p /color-background -n -t string -s "#14110f" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-background -s "#14110f"
xfconf-query -c xfce4-terminal -p /color-foreground -n -t string -s "#ece5dc" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-foreground -s "#ece5dc"
xfconf-query -c xfce4-terminal -p /color-cursor     -n -t string -s "#d08a45" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-cursor -s "#d08a45"
xfconf-query -c xfce4-terminal -p /color-bold       -n -t string -s "#ece5dc" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-bold -s "#ece5dc"
xfconf-query -c xfce4-terminal -p /color-selection  -n -t string -s "#d08a45" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-selection -s "#d08a45"
xfconf-query -c xfce4-terminal -p /font-name        -n -t string -s "Ubuntu Sans Mono 11" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /font-name -s "Ubuntu Sans Mono 11"
xfconf-query -c xfce4-terminal -p /color-palette    -n -t string -s "$TERM_PALETTE" 2>/dev/null \
  || xfconf-query -c xfce4-terminal -p /color-palette -s "$TERM_PALETTE"

# Let CSS own the panel background rather than xfconf's solid-color override.
for p in 1 2; do
  xfconf-query -c xfce4-panel -p "/panels/panel-$p/background-style" -n -t int -s 0 2>/dev/null \
    || xfconf-query -c xfce4-panel -p "/panels/panel-$p/background-style" -s 0 2>/dev/null || true
done

# Wallpaper, every workspace on the connected monitor.
WALL="$HOME/Pictures/wallpapers/neotokyo-fallback.png"
for mon in $(xrandr --current 2>/dev/null | awk '/ connected/{print $1}'); do
  for ws in 0 1 2 3; do
    prop="/backdrop/screen0/monitor${mon}/workspace${ws}"
    xfconf-query -c xfce4-desktop -p "$prop/last-image" -n -t string -s "$WALL" 2>/dev/null \
      || xfconf-query -c xfce4-desktop -p "$prop/last-image" -s "$WALL" 2>/dev/null || true
    xfconf-query -c xfce4-desktop -p "$prop/image-style" -n -t int -s 5 2>/dev/null \
      || xfconf-query -c xfce4-desktop -p "$prop/image-style" -s 5 2>/dev/null || true
  done
done

say "reloading panel"
xfce4-panel -r >/dev/null 2>&1 || true

echo
echo "  $NAME installed. Roll back any time with: $SRC/uninstall.sh"
