#!/usr/bin/env python3
"""Generate polybar / picom / rofi / plank configs from the Neotokyo palette.

Same single-source-of-truth rule as the GTK side: colours come from
_palette.py so the bar, the launcher and the window chrome cannot drift
apart.
"""

import os
import pathlib
from string import Template

from _palette import UI, WALLPAPER

HERE = pathlib.Path(__file__).parent
OUT = HERE / "rice"

# Privacy mode. Masks everything in the bar that identifies you or what you
# are working on:
#   * network module -> wifi icon only, no SSID
#   * window title   -> static label, not the focused document/page
# Enable for screenshots you intend to publish:
#     NEOTOKYO_PRIVACY=1 python3 gen_rice.py
# Off by default, so day-to-day the bar stays informative.
PRIVACY = os.environ.get("NEOTOKYO_PRIVACY", "0") == "1"

SCREEN_W = 1920
BAR_H = 32
GAP = 10          # gap from screen edge and between floating segments
RADIUS = 12

# Three floating segments. Widths are tuned to their content; the centre one
# is centred on screen, the outer two hug the edges.
# Layout borrowed from aadityasinha-dotcom/dotfile: one wide floating top
# bar plus a small floating island at the bottom. Percentages (not the
# repo's raw pixels) so it survives a resolution change — its offset-x=36 /
# 43% are slightly off-centre on 1920.
TOP_W = "96%"
TOP_X = "2%"
TOP_Y = 10
ISLAND_W = "15%"
ISLAND_X = "42.5%"     # (100 - 15) / 2 — true centre
ISLAND_Y = 16
BAR_RADIUS = 8

# Font Awesome 4.7 codepoints. The Ubuntu package ships family "FontAwesome"
# (v4.7) — NOT "Font Awesome 5 Free", and FA4 uses different codepoints from
# FA5. Naming the wrong family makes fontconfig fall back to a text font and
# every icon silently disappears. Defined numerically so the file's own
# encoding can't mangle them.
I = {
    "menu":   chr(0xF0C9),   # bars
    "clock":  chr(0xF017),   # clock-o
    "cpu":    chr(0xF2DB),   # microchip
    "mem":    chr(0xF1C0),   # database
    "temp0":  chr(0xF2CB),   # thermometer-empty
    "temp1":  chr(0xF2C9),   # thermometer-half
    "temp2":  chr(0xF2C7),   # thermometer-full
    "vol0":   chr(0xF026),   # volume-off
    "vol1":   chr(0xF027),   # volume-down
    "vol2":   chr(0xF028),   # volume-up
    "mute":   chr(0xF6A9),   # volume-mute (falls back gracefully)
    "wifi0":  chr(0xF012),   # signal
    "wifi1":  chr(0xF1EB),   # wifi
    "wifi2":  chr(0xF1EB),
    "warn":   chr(0xF0E7),   # bolt
}


def pick_font(*candidates):
    """First candidate family actually installed, else the last as fallback.

    Naming a font that is not installed does NOT fail loudly — fontconfig
    silently substitutes something else (here, proportional Noto Sans in
    place of a monospace face). Resolving it at generation time keeps the
    config honest and lets it upgrade itself once fonts are installed.
    """
    import subprocess
    for fam in candidates[:-1]:
        try:
            out = subprocess.run(["fc-match", fam], capture_output=True,
                                 text=True, timeout=5).stdout
        except Exception:
            continue
        # fc-match always returns something; check it returned what we asked
        if fam.split(":")[0].lower() in out.lower():
            return fam
    return candidates[-1]


T = {
    "bg":        UI["surface_1"],
    "bg_alpha":  "cc" + UI["surface_1"].lstrip("#"),   # ~80%, glassy over picom blur
    "fg":        UI["text"],
    "dim":       UI["text_dim"],
    "faint":     UI["text_faint"],
    "accent":    UI["accent"],
    "accent_hi": UI["accent_hover"],
    "surface0":  UI["surface_0"],
    "surface2":  UI["surface_2"],
    "surface3":  UI["surface_3"],
    "border":    UI["border"],
    "red":       UI["destructive"],
    "amber":     WALLPAPER["amber"],
    "green":     "#8a9a5b",
    "blue":      "#5b8fa8",
    "bar_h":     str(BAR_H),
    "radius":    str(RADIUS),
    "gap":       str(GAP),
    "top_w":     TOP_W,
    "top_x":     TOP_X,
    "top_y":     str(TOP_Y),
    "island_w":  ISLAND_W,
    "island_x":  ISLAND_X,
    "island_y":  str(ISLAND_Y),
    "bar_radius": str(BAR_RADIUS),
    "essid":     "" if PRIVACY else "%essid%",
    "wintitle":  "Neotokyo" if PRIVACY else "%title:0:60:…%",
    "font0":     pick_font("JetBrains Mono", "Ubuntu Sans Mono",
                           "DejaVu Sans Mono") + ":style=Medium:size=10;2",
    "font1":     "FontAwesome:size=11;2",
    "font2":     pick_font("Material Design Icons", "FontAwesome") + ":size=12;3",
    "font3":     "Noto Sans Symbols2:size=10;2",
}
T.update({f"i_{k}": v for k, v in I.items()})

# FA4's microchip (F2DB) is a solid blob at 11px and does not read as "CPU"
# next to the memory stack. Material Design Icons 1.x ships a chip-with-pins
# outline (F35B, "memory") that does; use it when MDI resolved for font-2,
# otherwise stay on the FA glyph so the icon can't vanish.
if T["font2"].startswith("Material Design Icons"):
    T["i_cpu"], T["cpu_font"] = chr(0xF35B), "3"
else:
    T["cpu_font"] = "2"

# --------------------------------------------------------------------------
POLYBAR = Template("""; Neotokyo polybar — generated by gen_rice.py, do not edit by hand.

[colors]
bg        = #$bg_alpha
bg-solid  = $bg
fg        = $fg
dim       = $dim
faint     = $faint
accent    = $accent
accent-hi = $accent_hi
surface0  = $surface0
surface2  = $surface2
surface3  = $surface3
border    = $border
red       = $red
amber     = $amber
green     = $green
blue      = $blue

; ---------------------------------------------------------------- shared ---
[bar/base]
monitor          = $${env:MONITOR:}
fixed-center     = true
height           = $bar_h
radius           = $bar_radius
background       = $${colors.bg}
foreground       = $${colors.fg}
line-size        = 2
border-size      = 0
padding-left     = 2
padding-right    = 2
module-margin    = 1
font-0           = $font0
font-1           = $font1
font-2           = $font2
font-3           = $font3
enable-ipc       = true
cursor-click     = pointer
; xfwm4, not bspwm — the upstream repo's `wm-restack = bspwm` is invalid here
wm-restack       = generic

; ------------------------------------------------------- wide top bar ---
[bar/top]
inherit        = bar/base
bottom         = false
; MUST stay false: override-redirect bypasses the WM entirely, so the bar
; reserves no space and maximized windows render underneath it.
override-redirect = false
width          = $top_w
offset-x       = $top_x
offset-y       = $top_y
modules-left   = launcher sep xwindow
modules-center = media
modules-right  = cpu memory temperature pulseaudio network date systray

; --------------------------------------------------- bottom island ---
[bar/island]
inherit        = bar/base
bottom         = true
; Floats deliberately: it is only 15% wide, and reserving space would cost a
; full-width strip for it. Set to false if you would rather windows stop above it.
override-redirect = true
width          = $island_w
offset-x       = $island_x
offset-y       = $island_y
modules-center = workspaces

; --------------------------------------------------------------- modules ---
[module/xwindow]
type = internal/xwindow
; truncate hard — an untruncated title shoves the right-hand modules around
label = $wintitle
label-foreground = $${colors.dim}
label-empty = ""

[module/media]
type = custom/script
exec = ~/.local/src/neotokyo-theme/rice/media.sh
interval = 2
tail = false
click-left = playerctl play-pause
scroll-up = playerctl next
scroll-down = playerctl previous

[module/launcher]
type = custom/text
format = " $i_menu "
format-foreground = $${colors.accent}
format-font = 2
click-left = rofi -show drun -theme ~/.config/rofi/neotokyo.rasi &

[module/sep]
type = custom/text
format = "|"
format-foreground = $${colors.border}

[module/workspaces]
type = internal/xworkspaces
pin-workspaces = false
enable-click = true
enable-scroll = true
label-active = %index%
label-active-foreground = $${colors.accent}
; No underline: workspaces live on the *bottom* island, where polybar draws
; the line outside the rounded corner so it juts out as a stray tab.
; The amber colour alone marks the active workspace.
label-active-padding = 2
label-occupied = %index%
label-occupied-foreground = $${colors.dim}
label-occupied-padding = 2
label-empty = %index%
label-empty-foreground = $${colors.faint}
label-empty-padding = 2
label-urgent = %index%
label-urgent-foreground = $${colors.red}
label-urgent-padding = 2

[module/date]
type = internal/date
interval = 5
date = %a %d %b
time = %H:%M
label = %time%  %date%
label-foreground = $${colors.fg}
format-prefix = " $i_clock "
format-prefix-foreground = $${colors.accent}
format-prefix-font = 2

[module/cpu]
type = internal/cpu
interval = 2
format-prefix = " $i_cpu "
format-prefix-foreground = $${colors.accent}
format-prefix-font = $cpu_font
label = %{F$dim}cpu%{F-} %percentage:2%%
warn-percentage = 85
format-warn-prefix = " $i_warn "
format-warn-prefix-foreground = $${colors.red}
format-warn-prefix-font = 2
label-warn = %{F$dim}cpu%{F-} %percentage:2%%
label-warn-foreground = $${colors.red}

[module/memory]
type = internal/memory
interval = 3
format-prefix = " $i_mem "
format-prefix-foreground = $${colors.accent}
format-prefix-font = 2
label = %{F$dim}ram%{F-} %percentage_used:2%%
warn-percentage = 90

[module/temperature]
type = internal/temperature
interval = 5
thermal-zone = 0
base-temperature = 30
warn-temperature = 75
units = true
format = <ramp> <label>
format-warn = <ramp> <label-warn>
label = %temperature-c%
label-warn = %temperature-c%
label-warn-foreground = $${colors.red}
ramp-0 = " $i_temp0 "
ramp-1 = " $i_temp1 "
ramp-2 = " $i_temp2 "
ramp-0-foreground = $${colors.blue}
ramp-1-foreground = $${colors.accent}
ramp-2-foreground = $${colors.amber}
ramp-font = 2

[module/pulseaudio]
type = internal/pulseaudio
use-ui-max = false
interval = 5
format-volume = <ramp-volume> <label-volume>
label-volume = %percentage%%
label-muted = " $i_mute muted"
label-muted-foreground = $${colors.faint}
ramp-volume-0 = " $i_vol0 "
ramp-volume-1 = " $i_vol1 "
ramp-volume-2 = " $i_vol2 "
ramp-volume-foreground = $${colors.accent}
ramp-volume-font = 2
click-right = pavucontrol &

[module/network]
type = internal/network
; launch.sh detects the live interface and exports NET_IFACE / NET_TYPE,
; so this works on wired or wireless without editing the config.
interface = $${env:NET_IFACE:}
interface-type = $${env:NET_TYPE:wireless}
interval = 5
format-connected = <ramp-signal> <label-connected>
label-connected = $essid
label-connected-foreground = $${colors.fg}
format-disconnected = <label-disconnected>
label-disconnected = " $i_wifi0 off"
label-disconnected-foreground = $${colors.faint}
ramp-signal-0 = " $i_wifi0 "
ramp-signal-1 = " $i_wifi1 "
ramp-signal-2 = " $i_wifi2 "
ramp-signal-foreground = $${colors.accent}
ramp-signal-font = 2

[module/systray]
type = internal/tray
format-margin = 6px
tray-spacing = 6px
tray-size = 16px

[settings]
screenchange-reload = true
pseudo-transparency = false
""")

# --------------------------------------------------------------------------
# picom: real blur + rounded corners. NOTE: xfwm4's own compositor must be
# turned off first — running both fights over the same X composite overlay
# and produces flicker or a black screen.
PICOM = Template("""# Neotokyo picom — generated by gen_rice.py

backend = "glx";
vsync = true;
use-damage = true;

# ---- rounded corners -------------------------------------------------------
corner-radius = $radius;
rounded-corners-exclude = [
  "window_type = 'dock'",
  "window_type = 'desktop'",
  "class_g = 'Plank'"
];

# ---- blur ------------------------------------------------------------------
blur-method = "dual_kawase";
blur-strength = 6;
blur-background = true;
blur-background-frame = true;
blur-background-exclude = [
  "window_type = 'desktop'",
  "class_g = 'Plank'",
  "_GTK_FRAME_EXTENTS@:c"
];

# ---- shadows ---------------------------------------------------------------
shadow = true;
shadow-radius = 22;
shadow-opacity = 0.55;
shadow-offset-x = -22;
shadow-offset-y = -14;
shadow-color = "#000000";
shadow-exclude = [
  "window_type = 'desktop'",
  # Plank's window is full-screen-height (e.g. 117x1080) even though only the
  # icons are drawn. With a transparent dock theme the shadow has no visible
  # dock to belong to, so it renders as a hard-edged vertical band over
  # whatever is behind it. Measured: a #ffffff -> #dadada step at exactly the
  # window's width.
  "class_g = 'Plank'",
  "_GTK_FRAME_EXTENTS@:c"
];

# ---- opacity ---------------------------------------------------------------
frame-opacity = 1.0;
inactive-opacity = 1.0;
active-opacity = 1.0;
# Keep the bar itself crisp; blur comes from blur-background above.
opacity-rule = [
  "100:class_g = 'Polybar'",
  "100:class_g = 'Plank'"
];

# ---- fading ----------------------------------------------------------------
fading = true;
fade-in-step = 0.06;
fade-out-step = 0.06;
fade-delta = 8;

detect-rounded-corners = true;
detect-client-opacity = true;
detect-transient = true;
""")

# --------------------------------------------------------------------------
ROFI = Template("""/* Neotokyo rofi theme — generated by gen_rice.py */

* {
    bg:        $surface0;
    bg-alt:    $bg;
    bg-sel:    $accent;
    fg:        $fg;
    fg-dim:    $dim;
    accent:    $accent;
    border-c:  $border;

    background-color: transparent;
    text-color:       @fg;
    font: "Ubuntu Sans 11";
}

window {
    transparency: "real";
    background-color: @bg;
    border:        1px;
    border-color:  @border-c;
    border-radius: $radius px;
    width:         620px;
    padding:       0px;
}

mainbox { children: [ inputbar, listview ]; padding: 8px; spacing: 8px; }

inputbar {
    background-color: @bg-alt;
    border-radius: 8px;
    padding: 10px 14px;
    spacing: 10px;
    children: [ prompt, entry ];
}
prompt { text-color: @accent; }
entry  { placeholder: "Search…"; placeholder-color: @fg-dim; }

listview { lines: 8; scrollbar: false; spacing: 2px; }

element { padding: 8px 12px; border-radius: 8px; }
element normal normal   { text-color: @fg; }
element alternate normal{ text-color: @fg; }
element selected normal { background-color: @bg-sel; text-color: $surface0; }
element-icon { size: 20px; padding: 0 8px 0 0; }
element-text { vertical-align: 0.5; }
""")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "polybar-config.ini").write_text(POLYBAR.substitute(T))
    (OUT / "picom.conf").write_text(PICOM.substitute(T))
    (OUT / "rofi-neotokyo.rasi").write_text(ROFI.substitute(T))
    for f in sorted(OUT.iterdir()):
        print(f"  wrote {f.name} ({len(f.read_text().splitlines())} lines)")


if __name__ == "__main__":
    main()
