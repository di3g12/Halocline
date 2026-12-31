#!/usr/bin/env bash
t() { python3 "$HOME/.config/hypr/i18n.py" get "$@"; }
# record.sh [full|area] [noblur] -- run any variant again to stop
run="${XDG_RUNTIME_DIR:-/tmp}"
flag="$run/hypr-record"; session="$run/record.session"; stopping="$run/record.stopping"
# only one press is handled at a time
exec 9>"$run/record.lock"; flock -n 9 || exit 0

if pgrep -x wf-recorder >/dev/null; then       # recording: stop it, once
    [ -f "$stopping" ] || { touch "$stopping"; pkill -INT -x wf-recorder; }
    exit 0
fi
rm -f "$stopping"
if [ -f "$session" ] && kill -0 "$(cat "$session")" 2>/dev/null; then
    [ -f "$session.saving" ] && exit 0          # still saving the last video
    kill -- "-$(cat "$session")" 2>/dev/null    # still starting: cancel it
    rm -f "$session"
    [ -f "$flag" ] && rm -f "$flag" && hyprctl reload >/dev/null
    notify-send -i camera-video -t 1500 "$(t "Recording cancelled")"
    exit 0
fi
rm -f "$session" "$session.saving"

. "$HOME/.config/halocline/paths.sh"
dir="$RECORDINGS"; mkdir -p "$dir"
file="$dir/$(date +%Y%m%d_%H%M%S).mp4"

if [ "${1:-}" = "area" ]; then
    area=$(slurp) || exit 0
    target=(-g "$area")
else
    target=(-o "$(hyprctl monitors -j | jq -r '.[] | select(.focused) | .name')")
fi

label="$(t "Recording started")"
if [ "${2:-}" = "noblur" ]; then
    label="$(t "Recording started (no blur)")"
    touch "$flag"; hyprctl reload >/dev/null
fi

notify-send -i camera-video -t 1500 "$label"

# when the recorder ends, for any reason, the blur is restored
FILE="$file" OK="$(t "Recording saved and copied")" FAIL="$(t "Recording failed")" NONE="$(t "No video was written")" SESSION="$session" STOPPING="$stopping" setsid -f bash -c '
    echo $$ > "$SESSION"
    flag=$1; shift
    sleep 1.8
    wf-recorder "$@"
    touch "$SESSION.saving"
    [ -f "$flag" ] && rm -f "$flag" && hyprctl reload
    file=$FILE
    if [ -s "$file" ]; then
        # copied as a file, so Ctrl+V attaches the video
        printf "file://%s\r\n" "$file" | wl-copy -t text/uri-list
        notify-send -i camera-video "$OK" "${file/#$HOME/\~}"
    else
        notify-send -i camera-video "$FAIL" "$NONE"
    fi
    rm -f "$SESSION" "$SESSION.saving" "$STOPPING"
' _ "$flag" "${target[@]}" -f "$file" -x yuv420p \
    -F "crop=trunc(iw/2)*2:trunc(ih/2)*2" \
    --audio="$(pactl get-default-sink).monitor" >/dev/null 2>&1 9>&-
# don't accept another press until the recording session is registered
for _ in {1..50}; do [ -f "$session" ] && break; sleep 0.02; done
