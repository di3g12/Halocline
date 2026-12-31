#!/usr/bin/env bash
# writes ~/.config/halocline/{paths.sh,keyboard} once.  env-setup.sh [layout]
H="${HALOCLINE_CONF:-$HOME/.config/halocline}"; mkdir -p "$H"
xdg() {   # $1 = xdg name, $2 = Italian folder, $3 = English folder
    local d=""
    command -v xdg-user-dir >/dev/null && d=$(xdg-user-dir "$1")
    if [ -z "$d" ] || [ "$d" = "$HOME" ]; then
        if [ -d "$HOME/$2" ]; then d="$HOME/$2"; else d="$HOME/$3"; fi
    fi
    echo "$d"
}
if [ ! -f "$H/paths.sh" ]; then
    p=$(xdg PICTURES Immagini Pictures); v=$(xdg VIDEOS Video Videos)
    shots="$p/Screenshots"; [ -d "$p/Schermate" ] && shots="$p/Schermate"
    rec="$v/Recordings"; [ -d "$v/Video" ] && rec="$v/Video"
    printf 'WALLPAPERS="%s"\nSCREENSHOTS="%s"\nRECORDINGS="%s"\n' "$p/Wallpapers" "$shots" "$rec" > "$H/paths.sh"
fi
if [ ! -f "$H/keyboard" ]; then
    k=${1:-}
    [ -n "$k" ] || k=$(localectl status 2>/dev/null | sed -n 's/.*X11 Layout: *//p')
    [ -n "$k" ] && [ "$k" != "(unset)" ] || k=$(sed -n 's/^\(XKBLAYOUT\|KEYMAP\)=//p' /etc/vconsole.conf 2>/dev/null | head -n 1 | tr -d '"' | cut -c1-2)
    echo "${k:-us}" > "$H/keyboard"
fi
