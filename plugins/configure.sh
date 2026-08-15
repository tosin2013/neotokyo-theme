#!/usr/bin/env bash
# Tune panel plugins to the Neotokyo palette.
#
# Property names here were verified against the installed .so files, not
# guessed. Two traps worth recording:
#
#   * cpugraph ignores hex strings entirely. Its keys are lowercase and
#     hyphenated (foreground-1, not Foreground1) and hold GdkRGBA as an
#     ARRAY OF 4 DOUBLES. Its stock foreground-1 is literally [0,1,0,1] —
#     pure green — which is what showed up on the panel.
#   * systemload uses flat hyphenated keys (cpu-color), not paths
#     (cpu/color), also as RGBA double arrays.
#
# Safe to re-run.
set -uo pipefail

CH=xfce4-panel

# --- palette as RGBA components (0-1) --------------------------------------
rgba_accent="0.815686 0.541176 0.270588 1.0"   # #d08a45
rgba_amber="1.0 0.623529 0.109804 1.0"         # #ff9f1c
rgba_rust="0.756863 0.266667 0.054902 1.0"     # #c1440e
rgba_red="0.898039 0.282353 0.301961 1.0"      # #e5484d
rgba_blue="0.356863 0.560784 0.658824 1.0"     # #5b8fa8
rgba_green="0.541176 0.603922 0.356863 1.0"    # #8a9a5b
rgba_clear="0.078431 0.066667 0.058824 0.0"    # surface_0, fully transparent

set_rgba() {  # set_rgba <path> <"r g b a">
  local path="$1"; shift
  local args=()
  for c in $1; do args+=(-t double -s "$c"); done
  # Setting works only if the property already exists; creating one needs -n.
  # Try the plain form first, then fall back to creating it.
  if xfconf-query -c "$CH" -p "$path" "${args[@]}" 2>/dev/null; then
    echo "      $path = [$1]"
  elif xfconf-query -c "$CH" -p "$path" -n "${args[@]}" 2>/dev/null; then
    echo "      $path = [$1]  (created)"
  else
    echo "      $path  FAILED" >&2
  fi
}

set_val() {  # set_val <path> <type> <value>
  local path="$1" type="$2" val="$3"
  xfconf-query -c "$CH" -p "$path" -s "$val" 2>/dev/null \
    || xfconf-query -c "$CH" -p "$path" -n -t "$type" -s "$val" 2>/dev/null
  echo "      $path = $val"
}

found=0
for path in $(xfconf-query -c "$CH" -l | grep -E '^/plugins/plugin-[0-9]+$'); do
  id="${path##*/}"
  type=$(xfconf-query -c "$CH" -p "$path" 2>/dev/null)
  case "$type" in

    cpugraph)
      found=1; echo "  [$id] cpugraph"
      set_rgba "/plugins/$id/foreground-1" "$rgba_accent"
      set_rgba "/plugins/$id/foreground-2" "$rgba_amber"
      set_rgba "/plugins/$id/foreground-3" "$rgba_rust"
      set_rgba "/plugins/$id/background"   "$rgba_clear"
      # colour-mode 1 splits the graph by cpu state; keep those on-palette too
      set_rgba "/plugins/$id/foreground-user"   "$rgba_accent"
      set_rgba "/plugins/$id/foreground-system" "$rgba_amber"
      set_rgba "/plugins/$id/foreground-nice"   "$rgba_green"
      set_rgba "/plugins/$id/foreground-iowait" "$rgba_blue"
      set_val  "/plugins/$id/frame"  bool false
      set_val  "/plugins/$id/border" bool false
      set_val  "/plugins/$id/size"   int  42
      # Clear the junk keys an earlier guess created, so they can't confuse.
      for junk in Foreground1 Foreground2 Foreground3 Background Mode color0 color1 color2; do
        xfconf-query -c "$CH" -p "/plugins/$id/$junk" -r >/dev/null 2>&1
      done
      ;;

    systemload)
      found=1; echo "  [$id] systemload"
      set_rgba "/plugins/$id/cpu-color"     "$rgba_accent"
      set_rgba "/plugins/$id/memory-color"  "$rgba_amber"
      set_rgba "/plugins/$id/swap-color"    "$rgba_red"
      set_rgba "/plugins/$id/network-color" "$rgba_blue"
      set_val  "/plugins/$id/uptime-enabled"  bool false
      set_val  "/plugins/$id/swap-enabled"    bool false
      set_val  "/plugins/$id/network-enabled" bool true
      set_val  "/plugins/$id/cpu-use-label"    bool true
      set_val  "/plugins/$id/memory-use-label" bool true
      set_val  "/plugins/$id/cpu-label"    string "cpu"
      set_val  "/plugins/$id/memory-label" string "ram"
      # Remove the earlier wrong-shaped keys.
      for junk in cpu memory swap network uptime; do
        xfconf-query -c "$CH" -p "/plugins/$id/$junk" -r -R >/dev/null 2>&1
      done
      ;;

    genmon)
      found=1; echo "  [$id] genmon"
      set_val "/plugins/$id/command" string "$HOME/.local/src/neotokyo-theme/plugins/genmon-sysinfo.sh"
      set_val "/plugins/$id/update-period" int 2000
      set_val "/plugins/$id/use-label" bool false
      ;;

    docklike)
      found=1; echo "  [$id] docklike"
      set_val "/plugins/$id/indicator-style" int 1
      set_val "/plugins/$id/no-window-action" int 0
      ;;
  esac
done

[[ $found -eq 0 ]] && { echo "  No configurable plugins on the panel."; exit 0; }

echo
echo "  Reloading panel..."
xfce4-panel -r >/dev/null 2>&1 || true
echo "  Done."
