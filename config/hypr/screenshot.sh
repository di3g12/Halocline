#!/usr/bin/env bash
# screenshot.sh [area|full] [noblur]
pgrep -x slurp >/dev/null && exit 0
. "$HOME/.config/halocline/paths.sh"
dir="$SCREENSHOTS"; mkdir -p "$dir"
file="$dir/$(date +%Y%m%d_%H%M%S).png"
flag="${XDG_RUNTIME_DIR:-/tmp}/hypr-shot"
freeze=""

restore() { [ -f "$flag" ] && rm -f "$flag" && hyprctl reload >/dev/null; }
trap 'restore; [ -n "$freeze" ] && kill $freeze 2>/dev/null' EXIT

# for a no-blur picture, switch the effects off before freezing the screen
if [ "${2:-}" = "noblur" ]; then
    touch "$flag"; hyprctl reload >/dev/null
    sleep 0.35
fi
hyprpicker -r -z &
freeze=$!
sleep 0.25
restore   # your blur comes back underneath the still picture

if [ "${1:-}" = "full" ]; then
    grim "$file"
else
    area=$(slurp) || exit 0
    sleep 0.1   # lets the pointer trail and selection box disappear
    grim -g "$area" "$file"
fi
[ -f "$file" ] && wl-copy -t image/png < "$file"
