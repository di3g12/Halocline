#!/usr/bin/env bash
# updates an existing Halocline; keeps wallpaper, theme, user.lua and your folders
set -e
root="$(dirname "$(readlink -f "$0")")"; cd "$root"
H="$HOME/.config/hypr"; backup="$HOME/.config/halocline-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup"
. "$root/backup.sh"
for d in hypr waybar mako swayosd; do
    [ -d "$HOME/.config/$d" ] && copy_dir "$HOME/.config/$d" "$backup/$d"
done
# older copies had the layout written in the config: keep it, otherwise detect it
layout=$(cat "$H/halocline.lua" "$H/hyprland.lua" "$H/hyprland.conf" 2>/dev/null |
    sed -nE -e 's/^[^-#]*kb_layout *= *"([a-z]{2}(,[a-z]{2})*)".*/\1/p' -e 's/^ *kb_layout *= *([a-z]{2}(,[a-z]{2})*) *$/\1/p' |
    head -n 1)
bash env-setup.sh "$layout"
for f in config/hypr/*.py config/hypr/*.sh config/hypr/halocline.lua; do cp "$f" "$H/"; done
[ -f "$H/user.lua" ] || cp config/hypr/user.lua "$H/"
cp config/hypr/hyprland.lua "$H/hyprland.lua"
grep 'hyprland-gui' "$backup/hypr/hyprland.lua" >> "$H/hyprland.lua" || true
cp config/hypr/hyprlock.conf config/hypr/hypridle.conf "$H/"
rm -f "$H/box-line.sh"
chmod +x "$H"/*.sh
pkill -x hypridle && setsid -f hypridle >/dev/null 2>&1 || true
bash "$root/install-cli.sh"
rm -f "$H"/{power-menu.sh,clipboard.sh,cambia-sfondo.sh,notif-toggle.sh,notif-center.py,launcher.rasi}
pkill -f 'hypr/(tray|syspanel|launcher|caffeine|autoclicker|clipboard|keybinds)\.py' || true
for l in en_GB it_IT es_ES fr_FR de_DE; do
  sudo sed -i "s/^#[[:space:]]*\($l\.UTF-8 UTF-8\)/\1/" /etc/locale.gen
done
sudo locale-gen
pkill -f 'wl-paste .*--watch' || true
for type in text image; do setsid -f wl-paste --type $type --watch "$H/clip-store.sh" >/dev/null 2>&1; done
mkdir -p "$HOME/.config/waybar"; cp config/waybar/power.svg "$HOME/.config/waybar/"
rm -f "$HOME/.config/waybar/config"
K="$HOME/.config/kitty/kitty.conf"
if [ -f "$K" ] && ! grep -q '^remember_window_size' "$K"; then
    cp "$K" "$backup/kitty.conf"; sed -i '1i remember_window_size no' "$K"
fi
python3 "$H/theme.py" && rm -f "$HOME/.config/waybar/theme.css" "$HOME/.config/mako/theme" ||
    echo "!!! Bar and popup configs not written. Run: python3 ~/.config/hypr/theme.py"
python3 "$H/i18n.py" apply
# the corner watcher also does night dimming, so start the new one
if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]; then
    pkill -f 'python3 .*/hypr/tray-watch\.py' || true
    setsid -f python3 "$H/tray-watch.py" >/tmp/tray.log 2>&1
fi
hyprctl reload
echo "Done. Backup: $backup"
