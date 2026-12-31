#!/usr/bin/env bash
t() { python3 "$HOME/.config/hypr/i18n.py" get "$@"; }
# SUPER+G: turn effects off for performance, and back on
flag="${XDG_RUNTIME_DIR:-/tmp}/hypr-gamemode"
if [ -f "$flag" ]; then
    rm "$flag"
    hyprctl reload
    hyprpm reload -n
    pgrep -f -- "^systemd-inhibit .*--who=caffeine" >/dev/null || pgrep -x hypridle >/dev/null || setsid -f hypridle >/dev/null 2>&1
    notify-send -i applications-games "$(t "Game mode OFF")"
else
    touch "$flag"
    hyprctl reload
    so=$(find /var/cache/hyprpm -name 'pointer-blur.so' 2>/dev/null | head -n 1)
    [ -n "$so" ] && hyprctl plugin unload "$so"
    pkill -x hypridle   # no auto-lock in the middle of a game
    notify-send -i applications-games "$(t "Game mode ON")"
fi
