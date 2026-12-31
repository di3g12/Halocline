#!/usr/bin/env bash
# toggle.sh NAME [args]: the one place that opens and closes panels, one at a time
all='launcher|syspanel|tray|caffeine|autoclicker|clipboard|power-menu|wallpaper-picker|switcher|keybinds'
pkill -f "python3 .*/hypr/$1\.py" && exit 0
pkill -f "python3 .*/hypr/($all)\.py"
exec python3 "$HOME/.config/hypr/$1.py" "${@:2}"
