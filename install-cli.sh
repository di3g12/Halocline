#!/usr/bin/env bash
# puts the halocline command in ~/.local/bin (called by install.sh and update.sh)
set -e
root="$(dirname "$(readlink -f "$0")")"
mkdir -p "$HOME/.local/bin" "$HOME/.config/halocline" "$HOME/.config/hypr"
install -m 755 "$root/bin/halocline" "$HOME/.local/bin/halocline"
cp "$root/ram-report.py" "$HOME/.config/hypr/"
# "halocline update" without a folder runs update.sh from here
echo "$root" > "$HOME/.config/halocline/source"

# ~/.local/bin is not always in PATH; keep fastfetch as the last line
line='case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$HOME/.local/bin:$PATH" ;; esac # halocline-path'
rc="$HOME/.bashrc"; touch "$rc"
if ! grep -q '# halocline-path$' "$rc"; then
    if grep -qx fastfetch "$rc"; then
        L="$line" awk '$0 == "fastfetch" && !done { print ENVIRON["L"]; done = 1 } { print }' "$rc" > "$rc.halocline"
        cat "$rc.halocline" > "$rc"; rm "$rc.halocline"   # keeps a symlinked .bashrc
    else
        printf '%s\n' "$line" >> "$rc"
    fi
fi
