#!/usr/bin/env bash
# Neotokyo genmon readout — CPU / RAM / temp, in the theme's amber.
#
# Add a "Generic Monitor" plugin to the panel, set its command to this file,
# and set the refresh period to ~2 seconds.
#
# genmon reads Pango markup from <txt>...</txt> and a tooltip from <tool>...</tool>.

ACCENT="#d08a45"
DIM="#a89a8c"
WARN="#ff9f1c"
HOT="#e5484d"

# --- CPU: percentage busy since the last call -------------------------------
# /proc/stat is cumulative, so a single read cannot give a rate. Cache the
# previous sample and diff against it.
CACHE="${XDG_RUNTIME_DIR:-/tmp}/.neotokyo-genmon-cpu"
read -r _ u n s i rest < /proc/stat
total=$((u + n + s + i))
busy=$((u + n + s))

if [[ -f "$CACHE" ]]; then
    read -r ptotal pbusy < "$CACHE"
    dt=$((total - ptotal))
    db=$((busy - pbusy))
    cpu=$(( dt > 0 ? (100 * db) / dt : 0 ))
else
    cpu=0
fi
echo "$total $busy" > "$CACHE"

# --- RAM --------------------------------------------------------------------
mem=$(awk '/MemTotal/{t=$2} /MemAvailable/{a=$2} END{if(t>0) printf "%d", (t-a)*100/t}' /proc/meminfo)
memgb=$(awk '/MemTotal/{t=$2} /MemAvailable/{a=$2} END{printf "%.1f", (t-a)/1048576}' /proc/meminfo)

# --- Temperature (first thermal zone that reports something sane) ----------
temp=""
for z in /sys/class/thermal/thermal_zone*/temp; do
    [[ -r "$z" ]] || continue
    v=$(<"$z")
    (( v > 1000 )) && { temp=$((v / 1000)); break; }
done

col() {  # col <value> <warn-at> <hot-at>
    if   (( $1 >= $3 )); then echo "$HOT"
    elif (( $1 >= $2 )); then echo "$WARN"
    else echo "$ACCENT"; fi
}

out="<span foreground='$(col "$cpu" 60 85)'>CPU $(printf '%2d' "$cpu")%</span>"
out+="<span foreground='$DIM'>  ·  </span>"
out+="<span foreground='$(col "$mem" 70 90)'>RAM ${mem}%</span>"
if [[ -n "$temp" ]]; then
    out+="<span foreground='$DIM'>  ·  </span>"
    out+="<span foreground='$(col "$temp" 70 85)'>${temp}°</span>"
fi

echo "<txt>$out</txt>"
echo "<tool>CPU ${cpu}%   RAM ${mem}% (${memgb} GiB)${temp:+   ${temp}°C}</tool>"
