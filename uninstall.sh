#!/usr/bin/env bash
# Run as your normal user (not with sudo):  bash uninstall.sh
# Restores a backup you pick and removes Halocline. Packages and services stay.
set -euo pipefail
shopt -s nullglob
cd "$(dirname "$(readlink -f "$0")")"
[ "$EUID" -ne 0 ] || { echo "Don't run this with sudo. Just: bash uninstall.sh"; exit 1; }

. ./backup.sh
C="$HOME/.config"
DIRS=(hypr waybar mako swayosd kitty alacritty)
ask() { local a; read -rp "$1 [y/N] " a || return 1; [[ "$a" =~ ^[yYsS] ]]; }
has_halocline() { [ -f "$1/hypr/halocline.lua" ] || [ -f "$1/hypr/theme.py" ] || [ -f "$1/hypr/tray.py" ]; }

# ---- pick a backup ----
choices=()
echo "Backups:"
for b in "$C"/halocline-backup-*/; do
  b=${b%/}
  if has_halocline "$b"; then
    echo "  -  ${b##*/}   (already contains Halocline, can't be picked)"
  else
    choices+=("$b")
    echo "  ${#choices[@]}  ${b##*/}"
  fi
done
echo "  0  restore nothing, only remove Halocline"
read -rp "Number: " n || exit 1
[[ "$n" =~ ^(0|[1-9][0-9]*)$ ]] && [ "$n" -le "${#choices[@]}" ] || { echo "No such backup. Nothing was changed."; exit 1; }
chosen=""; [ "$n" = 0 ] || chosen=${choices[n-1]}

echo
echo "This stops Halocline's programs, removes its files and its .bashrc lines,"
if [ -n "$chosen" ]; then echo "and restores ${chosen##*/}."; else echo "and restores nothing."; fi
ask "Go on?" || { echo "Nothing was changed."; exit 0; }

# ---- save what is there now ----
safe="$C/halocline-uninstall-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$safe"
for d in "${DIRS[@]}" halocline; do
  if [ -d "$C/$d" ]; then copy_dir "$C/$d" "$safe/$d"; fi
done
[ -f "$HOME/.bashrc" ] && cp "$HOME/.bashrc" "$safe/bashrc"

# ---- stop what is running ----
echo ">>> Stopping Halocline"
pkill -f 'python3 .*/hypr/tray-watch\.py' || true   # first, or it reopens the tray
pkill -f 'python3 .*/hypr/(tray|launcher|syspanel|caffeine|autoclicker|clipboard|power-menu|wallpaper-picker|switcher|keybinds|color-picker)\.py' || true
pkill -f 'wl-paste .*--watch .*clip-store\.sh' || true
# caffeine would keep blocking sleep; a running autoclicker would keep clicking
for p in $(pgrep -f '^systemd-inhibit .*--who=caffeine' || true); do
  kill -- "-$(ps -o pgid= -p "$p" | tr -d ' ')" 2>/dev/null || true
done
pidfile="${XDG_RUNTIME_DIR:-/tmp}/autoclicker.pid"
[ -f "$pidfile" ] && { kill -- "-$(cat "$pidfile")" 2>/dev/null || true; rm -f "$pidfile"; }

# ---- remove Halocline's files ----
echo ">>> Removing Halocline"
for f in config/hypr/*; do rm -f "$C/hypr/${f##*/}"; done
rm -f "$C"/hypr/{theme.colors,theme.lua,gpu.lua,ram-report.py,autoclicker.conf,autoclicker.key,music.py}
rm -rf "$C/hypr/__pycache__"
rm -f "$C"/waybar/{config.jsonc,style.css,power.svg} "$C/mako/config" \
      "$C"/swayosd/{config.toml,style.css} "$C"/kitty/{kitty.conf,theme.conf} \
      "$C"/alacritty/{alacritty.toml,theme.toml}
rm -rf "$C/halocline"
rm -f "$HOME/.local/bin/halocline" "$HOME/.cache/launcher-recent.json" \
      "${XDG_STATE_HOME:-$HOME/.local/state}/caffeine.state"

rc="$HOME/.bashrc"
if [ -f "$rc" ]; then
  # only the lines Halocline added; your later edits stay
  new=$(mktemp)
  awk '/# halocline-path$/ { next }
       $0 == "# rice-nixos-look" { block = 1; next }
       block && (/^PS1=/ || $0 == "fastfetch") { next }
       { block = 0; print }' "$rc" > "$new"
  cat "$new" > "$rc"; rm "$new"   # keeps a symlinked .bashrc
fi

# ---- restore ----
if [ -n "$chosen" ]; then
  echo ">>> Restoring ${chosen##*/}"
  for d in "${DIRS[@]}"; do
    if [ -d "$chosen/$d" ]; then mkdir -p "$C/$d"; cp -a "$chosen/$d/." "$C/$d/"; fi
  done
fi
for d in "${DIRS[@]}"; do rmdir "$C/$d" 2>/dev/null || true; done   # empty ones only

system=(/etc/modules-load.d/uinput.conf /etc/udev/rules.d/60-uinput-uaccess.rules)
if [ -e "${system[0]}" ] || [ -e "${system[1]}" ]; then
  if ask "Remove the autoclicker's two system files in /etc? (needs sudo)"; then
    sudo rm -f "${system[@]}" && sudo udevadm control --reload || echo "!!! Could not remove them."
  fi
fi

echo
echo "Done. What you had before uninstalling: $safe"
if [ -n "$chosen" ] && [ -f "$chosen/bashrc" ]; then
  echo "Your .bashrc from before the install: $chosen/bashrc"
fi
echo "Left in place: packages, services, locales, wallpapers, screenshots, recordings."
echo "Optional:  sudo pacman -Rns nordend"
echo "           pipx uninstall hyprmod"
echo "           hyprpm disable pointer-blur"
echo "Log out to finish."
