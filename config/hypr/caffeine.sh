#!/usr/bin/env bash
t() { python3 "$HOME/.config/hypr/i18n.py" get "$@"; }
# caffeine.sh menu | on [minutes, 0 = until turned off] | off | toggle | remember 0|1 | restore | status
dir="${XDG_STATE_HOME:-$HOME/.local/state}"; state="$dir/caffeine.state"
runtime="${XDG_RUNTIME_DIR:-/tmp}"
self="$HOME/.config/hypr/caffeine.sh"
mkdir -p "$dir"
ACTIVE=0; END=0; MINUTES=0; REMEMBER=0
[ -f "$state" ] && . "$state"

save() { printf 'ACTIVE=%s\nEND=%s\nMINUTES=%s\nREMEMBER=%s\n' "$ACTIVE" "$END" "$MINUTES" "$REMEMBER" > "$state"; }
pid() { pgrep -o -f -- '^systemd-inhibit .*--who=caffeine'; }

kill_inhibitor() {
    p=$(pid) || return 0
    kill -- "-$(ps -o pgid= -p "$p" | tr -d ' ')" 2>/dev/null
}
resume_idle() {
    [ -f "$runtime/hypr-gamemode" ] || pgrep -x hypridle >/dev/null || setsid -f hypridle >/dev/null 2>&1
}
run() {   # $1 = seconds, or "infinity"
    kill_inhibitor
    setsid -f bash -c 'systemd-inhibit --what=idle:sleep:handle-lid-switch --who=caffeine --why="Caffeine is on" --mode=block sleep "$1"; "$2" expired' \
        _ "$1" "$self" >/dev/null 2>&1
    sleep 0.3
    [ -n "$(pid)" ] || return 1
    pkill -x hypridle
    return 0
}
on() {
    MINUTES=${1:-$MINUTES}; ACTIVE=1
    if [ "$MINUTES" -gt 0 ]; then END=$(( $(date +%s) + MINUTES * 60 )); secs=$((MINUTES * 60)); else END=0; secs=infinity; fi
    if run "$secs"; then
        save
        if [ "$END" = 0 ]; then notify-send -i preferences-system-power "$(t "Caffeine ON")" "$(t "Until you turn it off")"
        else notify-send -i preferences-system-power "$(t "Caffeine ON")" "$(t "Until %s" "$(date -d "@$END" +%H:%M)")"; fi
    else
        ACTIVE=0; save; resume_idle
        notify-send -i preferences-system-power "$(t "Caffeine failed")" "$(t "Could not block sleep")"
    fi
}
off() {
    ACTIVE=0; END=0; save
    kill_inhibitor; resume_idle
    notify-send -i preferences-system-power "$(t "Caffeine OFF")" "${1:-$(t "Auto-lock and sleep are back")}"
}

case "$1" in
    on) on "$2" ;;
    off) off ;;
    toggle) if [ -n "$(pid)" ]; then off; else on; fi ;;
    remember) REMEMBER=$2; save ;;
    expired)   # the timer ran out
        # ignore it if the process was only killed, e.g. during shutdown
        { [ "$END" -gt 0 ] && [ "$(date +%s)" -ge "$END" ]; } || exit 0
        ACTIVE=0; END=0; save; resume_idle
        notify-send -i preferences-system-power "$(t "Caffeine OFF")" "$(t "The time is up")" ;;
    restore)   # run at login
        sleep 2
        left=$(( END - $(date +%s) ))
        if [ "$REMEMBER" = 1 ] && [ "$ACTIVE" = 1 ] && { [ "$END" = 0 ] || [ "$left" -gt 0 ]; }; then
            [ "$END" = 0 ] && left=infinity
            run "$left" && notify-send -i preferences-system-power "$(t "Caffeine still ON")" "$(t "Remembered from before")"
        else
            ACTIVE=0; END=0; save
        fi
        ;;
    menu) exec "$HOME/.config/hypr/toggle.sh" caffeine ;;
    status)
        if [ -n "$(pid)" ]; then
            if [ "$END" -gt 0 ]; then
                m=$(( (END - $(date +%s) + 59) / 60 ))
                printf '{"text":"\uf0f4  %sm","class":"on","tooltip":"%s"}\n' "$m" "$(t "Caffeine ON until %s" "$(date -d "@$END" +%H:%M)")"
            else
                printf '{"text":"\uf0f4","class":"on","tooltip":"%s"}\n' "$(t "Caffeine ON until turned off")"
            fi
        else
            printf '{"text":"\uf0f4","class":"off","tooltip":"%s"}\n' "$(t "Caffeine off")"
        fi ;;
esac
