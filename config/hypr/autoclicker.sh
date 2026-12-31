#!/usr/bin/env bash
t() { python3 "$HOME/.config/hypr/i18n.py" get "$@"; }
# autoclicker.sh start [delay] | stop | toggle | status
conf="$HOME/.config/hypr/autoclicker.conf"
pidfile="${XDG_RUNTIME_DIR:-/tmp}/autoclicker.pid"
BUTTON=left; CPS=10
[ -f "$conf" ] && . "$conf"
case "$BUTTON" in right) code=1 ;; middle) code=2 ;; *) code=0 ;; esac

running() { [ -f "$pidfile" ] && kill -0 "$(cat "$pidfile")" 2>/dev/null; }
refresh() { pkill -RTMIN+9 -x waybar; }

stop() {
    if running; then
        kill -- "-$(cat "$pidfile")" 2>/dev/null
        ydotool click "0x8$code" >/dev/null 2>&1   # make sure the button isn't left held
        notify-send -i input-mouse -t 1500 "$(t "Autoclicker stopped")"
    fi
    rm -f "$pidfile"; refresh
}

start() {
    running && return
    if ! pgrep -x ydotoold >/dev/null; then setsid -f ydotoold >/dev/null 2>&1; sleep 0.5; fi
    if ! pgrep -x ydotoold >/dev/null; then
        notify-send -i input-mouse "$(t "Autoclicker failed")" "$(t "ydotoold could not start (log out and in once)")"; return
    fi
    delay=${1:-0}
    [ "$delay" -gt 0 ] && notify-send -i input-mouse -t $((delay * 1000)) "$(t "Autoclicker starts in %s s" "$delay")" "$(t "Move the mouse into place")"
    gap=$((1000 / CPS))
    # stops by itself after 10 minutes, as a safety net
    setsid bash -c 'sleep "$1"; ydotool click --repeat "$2" --next-delay "$3" "$4"; rm -f "$5"; pkill -RTMIN+9 -x waybar' \
        _ "$delay" $((CPS * 600)) "$gap" "0xC$code" "$pidfile" >/dev/null 2>&1 &
    echo $! > "$pidfile"; refresh
}

case "$1" in
    start)  start "$2" ;;
    stop)   stop ;;
    toggle) if running; then stop; else start; fi ;;
    status)
        if running; then printf '{"text":"\uf245","class":"on","tooltip":"%s"}\n' "$(t "Autoclicker running - click to stop")"
        else printf '{"text":"\uf245","class":"off","tooltip":"Autoclicker"}\n'; fi ;;
    button)  # left click on the bar icon
        if running; then stop
        else exec "$HOME/.config/hypr/toggle.sh" autoclicker; fi ;;
esac
