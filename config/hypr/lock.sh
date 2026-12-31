#!/usr/bin/env bash
# prepares the wallpaper, picture and music card, then locks
pidof hyprlock >/dev/null && exit 0
conf="$HOME/.config/halocline"; run="${XDG_RUNTIME_DIR:-/tmp}/halocline-lock"
mkdir -p "$conf" "$run"; chmod 700 "$run"

# wallpaper: your own lock.jpg/png/webp, else the desktop one, else a screenshot
wall=""
for f in "$conf"/lock.{jpg,jpeg,png,webp}; do [ -f "$f" ] && wall="$f" && break; done
[ -n "$wall" ] || wall=$(sed -n 's/^ *path *= *//p' "$HOME/.config/hypr/hyprpaper.conf" 2>/dev/null | head -n 1)
wall="${wall/#\~/$HOME}"
[ -f "$wall" ] || wall="screenshot"

# profile picture: ~/.face, else a plain silhouette
face="$HOME/.face"; [ -f "$face" ] || face="$HOME/.face.icon"
card="python3 $HOME/.config/hypr/lock-card.py"
if [ ! -f "$face" ]; then face="$run/face.png"; timeout 3 $card face "$face"; fi
timeout 3 $card once   # first frame; the lock never waits longer than this

printf '$wall = %s\n$face = %s\n$card = %s\n' "$wall" "$face" "$(cat "$run/card.path" 2>/dev/null)" > "$conf/lock-vars.conf"
hyprlock & pid=$!
$card watch "$pid" &
wait "$pid"
