#!/usr/bin/env bash
# change brightness by 5% and show the same slider as the volume keys
if [ "$1" = "up" ]; then step="5%+"; else step="5%-"; fi
brightnessctl -q -n1 set "$step"
pct=$(brightnessctl -m | cut -d, -f4 | tr -d '%')
progress=$(LC_ALL=C awk -v v="$pct" 'BEGIN { printf "%.3f", v / 100 }')
swayosd-client --custom-icon display-brightness-symbolic --custom-progress "$progress" --custom-progress-text "${pct}%"
