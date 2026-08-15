#!/usr/bin/env bash
# Generic MPRIS now-playing for polybar.
#
# Replaces the upstream repo's three Spotify-specific modules with one that
# works with any MPRIS player — Spotify, Firefox/YouTube, Chrome, VLC, mpv.
# Prints nothing at all when no player is active, so the module collapses
# instead of leaving a stray icon in the middle of the bar.

ACCENT="#d08a45"
DIM="#a89a8c"
MAXLEN=45

command -v playerctl >/dev/null 2>&1 || exit 0

# Prefer a playing source over a merely-open one: Firefox can hold a paused
# MPRIS session forever, which would otherwise mask actual playback.
player=""
while read -r p; do
    [[ -z "$p" ]] && continue
    case "$(playerctl -p "$p" status 2>/dev/null)" in
        Playing) player="$p"; break ;;
        Paused)  [[ -z "$player" ]] && player="$p" ;;
    esac
done < <(playerctl -l 2>/dev/null)

[[ -z "$player" ]] && exit 0

status=$(playerctl -p "$player" status 2>/dev/null) || exit 0
artist=$(playerctl -p "$player" metadata artist 2>/dev/null)
title=$(playerctl -p "$player" metadata title 2>/dev/null)

# Browsers often report no artist; fall back to the title alone.
if [[ -n "$artist" && -n "$title" ]]; then
    text="$artist — $title"
elif [[ -n "$title" ]]; then
    text="$title"
else
    exit 0
fi

text="${text//$'\n'/ }"
(( ${#text} > MAXLEN )) && text="${text:0:MAXLEN}…"

# Font index 2 = Font Awesome (polybar's %{T} is 1-based).
case "$status" in
    Playing) icon=$'' ;;   # play
    Paused)  icon=$'' ;;   # pause
    *)       exit 0 ;;
esac

printf '%%{F%s}%%{T2}%s%%{T-}%%{F-} %%{F%s}%s%%{F-}\n' "$ACCENT" "$icon" "$DIM" "$text"
