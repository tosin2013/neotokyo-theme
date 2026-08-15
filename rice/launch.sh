#!/usr/bin/env bash
# Launch the three Neotokyo polybar segments.
# Safe to run repeatedly — it kills any previous instance first.

# Stop existing bars and wait for them to actually release their windows.
polybar-msg cmd quit >/dev/null 2>&1 || true
pkill -x polybar >/dev/null 2>&1 || true
for _ in $(seq 1 20); do
  pgrep -x polybar >/dev/null || break
  sleep 0.1
done

# Detect the live network interface from the default route, so the network
# module works on wired or wireless without hand-editing the config.
IFACE="$(ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="dev"){print $(i+1); exit}}')"
if [[ -n "$IFACE" ]]; then
  export NET_IFACE="$IFACE"
  if [[ -d "/sys/class/net/$IFACE/wireless" ]]; then
    export NET_TYPE="wireless"
  else
    export NET_TYPE="wired"
  fi
fi

# One set of bars per connected monitor.
MONITORS="$(xrandr --query 2>/dev/null | awk '/ connected/{print $1}')"
[[ -z "$MONITORS" ]] && MONITORS="$(polybar -m 2>/dev/null | cut -d: -f1)"

for m in $MONITORS; do
  export MONITOR="$m"
  for bar in top island; do
    polybar --reload "$bar" >"/tmp/polybar-$bar-$m.log" 2>&1 &
    disown
  done
done

echo "polybar launched on: ${MONITORS:-<none>}  iface=${NET_IFACE:-none}/${NET_TYPE:-}"
