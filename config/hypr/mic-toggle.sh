#!/usr/bin/env bash
# mute or unmute EVERY microphone, based on the default one's state
if [[ "$(LC_ALL=C pactl get-source-mute @DEFAULT_SOURCE@)" == *yes ]]; then state=0; else state=1; fi

pactl list short sources | awk '$2 !~ /\.monitor$/ {print $2}' |
    while read -r src; do pactl set-source-mute "$src" "$state"; done

if [ "$state" = 1 ]; then
    icon="microphone-sensitivity-muted-symbolic"; progress="0.001"; label=$(python3 "$HOME/.config/hypr/i18n.py" get muted)
else
    icon="microphone-sensitivity-high-symbolic"
    vol=$(LC_ALL=C pactl get-source-volume @DEFAULT_SOURCE@ | grep -o '[0-9]*%' | head -n 1 | tr -d '%')
    progress=$(LC_ALL=C awk -v v="$vol" 'BEGIN { p = v / 100; if (p > 1) p = 1; if (p < 0.001) p = 0.001; printf "%.3f", p }')
    label="${vol}%"
fi
swayosd-client --custom-icon "$icon" --custom-progress "$progress" --custom-progress-text "$label"
