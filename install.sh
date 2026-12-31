#!/usr/bin/env bash
# Run as your normal user (not with sudo):  bash install.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$EUID" -ne 0 ] || { echo "Don't run this with sudo. Just: bash install.sh"; exit 1; }
. ./backup.sh

dry=0
case "${1:-}" in
  "") ;;
  --dry-run) dry=1 ;;
  *) echo "Use: bash install.sh [--dry-run]"; exit 2 ;;
esac

# true unless nordend is missing or its pacman package is older than ours
nordend_current() {
  command -v nordend >/dev/null || return 1
  local have; have=$(pacman -Q nordend 2>/dev/null | awk '{print $2}')
  [ -z "$have" ] || [ "$(vercmp "${have%-*}" "$(sed -n 's/^pkgver=//p' nordend/PKGBUILD)")" -ge 0 ]
}

PACKAGES=(
  hyprland hyprpaper hyprpicker hyprpolkitagent hyprlock hypridle xdg-desktop-portal-hyprland xdg-desktop-portal-gtk
  pipewire wireplumber pipewire-pulse libpulse qt6-wayland
  waybar mako libnotify swayosd kitty alacritty fastfetch dolphin
  grim slurp wl-clipboard wf-recorder jq brightnessctl playerctl
  python-gobject python-cairo gtk3 gtk-layer-shell webp-pixbuf-loader
  ttf-hack noto-fonts ttf-nerd-fonts-symbols ydotool cliphist wtype breeze breeze-icons
  networkmanager bluez bluez-utils
  base-devel cmake meson cpio git pkgconf
  gtk4 libadwaita lua python-pipx
)

# --dry-run: says what the install below would do. Changes nothing, never uses sudo.
# If you add a step to the install, add it here too.
dry_run() {
  local tmp p src d f t note
  echo "DRY RUN: nothing is installed or changed."

  echo; echo "PACKAGES (pacman; a full system update is offered first)"
  for p in "${PACKAGES[@]}"; do
    if pacman -Qq "$p" >/dev/null 2>&1; then echo "  installed  $p"; else echo "  INSTALL    $p"; fi
  done
  if lspci 2>/dev/null | grep -qiE '(vga|3d).*nvidia'; then
    echo "  asks first: nvidia-open-dkms nvidia-utils egl-wayland + kernel headers,"
    echo "              and writes ~/.config/hypr/gpu.lua"
  fi
  nordend_current && echo "  installed  nordend" || echo "  BUILD      nordend (nordend/PKGBUILD, pulls its own build packages)"
  echo "  INSTALL    HyprMod v0.6.0 with pipx (replaces an existing one)"
  echo "  INSTALL    pointer-blur plugin with hyprpm"

  echo; echo "SERVICES AND SYSTEM FILES"
  echo "  asks first: enable --now bluetooth, and NetworkManager unless another network service runs"
  echo "  write      /etc/modules-load.d/uinput.conf"
  echo "  write      /etc/udev/rules.d/60-uinput-uaccess.rules"
  echo "  run        modprobe uinput, udevadm control --reload, udevadm trigger"
  echo "  edit       /etc/locale.gen (en_GB it_IT es_ES fr_FR de_DE), then locale-gen"

  # env-setup.sh writes into a temporary folder here, only to learn the paths
  tmp=$(mktemp -d)
  [ -d "$HOME/.config/halocline" ] && cp -a "$HOME/.config/halocline/." "$tmp/"
  HALOCLINE_CONF="$tmp" bash env-setup.sh
  . "$tmp/paths.sh"
  rm -rf "$tmp"

  echo; echo "FILES"
  echo "  backup     old configs and .bashrc go to ~/.config/halocline-backup-<date>/"
  for f in paths.sh keyboard; do
    [ -f "$HOME/.config/halocline/$f" ] && note=keep || note=new
    printf '  %-10s %s\n' "$note" "~/.config/halocline/$f"
  done
  for src in config/*/*; do
    d=${src#config/}; t="$HOME/.config/$d"
    if [ ! -e "$t" ]; then note=new
    elif [ "$d" = hypr/user.lua ] || [ "$d" = hypr/hyprpaper.conf ]; then note=keep
    elif cmp -s "$src" "$t"; then note=same
    else note=REPLACE; fi
    printf '  %-10s %s\n' "$note" "~/.config/$d"
  done
  for f in hypr/theme.colors hypr/theme.lua waybar/config.jsonc waybar/style.css mako/config \
           swayosd/config.toml swayosd/style.css kitty/theme.conf alacritty/theme.toml; do
    [ -e "$HOME/.config/$f" ] && note=REPLACE || note=new
    printf '  %-10s %s\n' "$note" "~/.config/$f (colors, by theme.py)"
  done
  for f in waybar/config waybar/theme.css mako/theme hypr/music.py; do
    [ -e "$HOME/.config/$f" ] && echo "  DELETE     ~/.config/$f"
  done
  echo "  edit       ~/.config/hypr/hyprlock.conf (language); HyprMod adds a line to hyprland.lua"
  echo "  edit       ~/.bashrc (prompt, fastfetch, PATH; your own fastfetch and green PS1 lines are removed)"
  [ -e "$HOME/.local/bin/halocline" ] && note=REPLACE || note=new
  printf '  %-10s %s\n' "$note" "~/.local/bin/halocline"
  echo "  write      ~/.config/halocline/source, ~/.config/hypr/ram-report.py"
  for d in "$WALLPAPERS" "$SCREENSHOTS" "$RECORDINGS"; do
    [ -d "$d" ] || echo "  new        $d/"
  done
  for f in wallpapers/*; do
    [ -e "$WALLPAPERS/$(basename "$f")" ] && note=keep || note=new
    printf '  %-10s %s\n' "$note" "$WALLPAPERS/$(basename "$f")"
  done

  if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]; then
    echo; echo "PROCESSES"; echo "  restart    tray-watch.py"
  fi
}
[ "$dry" = 0 ] || { dry_run; exit 0; }

ask() { local a; read -rp "$1 [y/N] " a || return 1; [[ "$a" =~ ^[yYsS] ]]; }

echo ">>> Installing packages"
upgrade=-S
ask "Update the whole system first? (recommended on Arch)" && upgrade=-Syu
sudo pacman "$upgrade" --needed "${PACKAGES[@]}"

if ask "Turn on NetworkManager and Bluetooth for the system panel?"; then
echo ">>> Turning on network and Bluetooth for the system panel"
# don't start NetworkManager on top of another network service: it can cut the connection
if systemctl is-active --quiet NetworkManager; then
  echo "NetworkManager is already running."
elif systemctl is-active --quiet systemd-networkd || systemctl is-active --quiet iwd ||
     systemctl is-active --quiet 'dhcpcd*'; then
  echo "!!! Another network service is in use, so NetworkManager was left off."
  echo "!!! The Wi-Fi page of the panel needs NetworkManager (see README.txt)."
else
  sudo systemctl enable --now NetworkManager || echo "!!! Could not start NetworkManager."
fi
sudo systemctl enable --now bluetooth || echo "!!! Could not start Bluetooth."
fi

bash env-setup.sh
. "$HOME/.config/halocline/paths.sh"

if lspci 2>/dev/null | grep -qiE '(vga|3d).*nvidia' &&
   ask "NVIDIA card found. Install the driver? (GTX 16 / RTX 20 or newer)"; then
  headers=(); for f in /usr/lib/modules/*/pkgbase; do headers+=("$(cat "$f")-headers"); done
  sudo pacman -S --needed nvidia-open-dkms nvidia-utils egl-wayland "${headers[@]}"
  mkdir -p "$HOME/.config/hypr"
  printf 'hl.env("%s", "%s")\n' LIBVA_DRIVER_NAME nvidia __GLX_VENDOR_LIBRARY_NAME nvidia NVD_BACKEND direct \
    > "$HOME/.config/hypr/gpu.lua"
  echo "Reboot after the install for the NVIDIA driver."
fi

echo ">>> Copying configs (old ones are backed up)"
backup="$HOME/.config/halocline-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup"
# these two have no folder in config/ (theme.py writes them), so back them up here
for d in mako swayosd; do
  [ -d "$HOME/.config/$d" ] && copy_dir "$HOME/.config/$d" "$backup/$d"
done
for src in config/*/; do
  d=$(basename "$src")
  [ -d "$HOME/.config/$d" ] && copy_dir "$HOME/.config/$d" "$backup/$d"
  mkdir -p "$HOME/.config/$d"
  # keep the wallpaper you already chose
  [ "$d" = hypr ] && [ -f "$HOME/.config/hypr/hyprpaper.conf" ] && keep=1 || keep=0
  cp -a "$src." "$HOME/.config/$d/"
  [ "$d" = hypr ] && [ -f "$backup/hypr/user.lua" ] && cp "$backup/hypr/user.lua" "$HOME/.config/hypr/"
  [ "$keep" = 1 ] && cp "$backup/hypr/hyprpaper.conf" "$HOME/.config/hypr/"
  [ "$d" = hypr ] && [ "$keep" = 0 ] && sed -i --follow-symlinks "s|path = .*|path = $WALLPAPERS/bliss.jpg|" "$HOME/.config/hypr/hyprpaper.conf"
done
# keep HyprMod's settings: it adds its own line to hyprland.lua
if [ -f "$backup/hypr/hyprland.lua" ]; then
  grep 'hyprland-gui' "$backup/hypr/hyprland.lua" >> "$HOME/.config/hypr/hyprland.lua" || true
fi
# Waybar would read an old "config" file instead of ours
rm -f "$HOME/.config/waybar/config"   # still saved in the backup
chmod +x "$HOME"/.config/hypr/*.sh
# the music pill moved into the corner tray
rm -f "$HOME/.config/hypr/music.py"

mkdir -p "$WALLPAPERS" "$SCREENSHOTS" "$RECORDINGS"
# never overwrites a picture you already have
for w in wallpapers/*; do
  [ -e "$WALLPAPERS/$(basename "$w")" ] || cp "$w" "$WALLPAPERS/"
done

# writes the colors and the waybar, mako and swayosd configs
if python3 "$HOME/.config/hypr/theme.py"; then
  rm -f "$HOME/.config/waybar/theme.css" "$HOME/.config/mako/theme"   # no longer used
else
  echo "!!! Bar and popup configs not written. Run: python3 ~/.config/hypr/theme.py"
fi

# colored prompt, then fastfetch (Arch logo) as the last line of .bashrc
touch "$HOME/.bashrc"
cp "$HOME/.bashrc" "$backup/bashrc"
sed -i --follow-symlinks -e '/^# rice-nixos-look$/d' -e '/^PS1=.*1;32m/d' \
       -e '/^alias fastfetch=/d' -e '/^fastfetch$/d' "$HOME/.bashrc"
cat >> "$HOME/.bashrc" <<'RC'
# rice-nixos-look
PS1='\[\033]0;[\u@\h:\w]$\007\]\n\[\033[1;32m\][\u@\h:\w]\$\[\033[0m\] '
fastfetch
RC

echo ">>> Installing the halocline command"
bash install-cli.sh

echo ">>> Installing the nordend file manager"
if nordend_current; then
  echo "nordend is already installed and up to date."
else
  tmp=$(mktemp -d)
  cp nordend/PKGBUILD "$tmp/"
  if (cd "$tmp" && makepkg -si --needed --nocheck); then
    rm -rf "$tmp"
  else
    echo "!!! nordend failed to build. Everything else is fine; run this script again later."
  fi
fi

echo ">>> Installing HyprMod (the gear button in the corner tray)"
# --system-site-packages: use pacman's python-gobject instead of building it
if pipx install --force --system-site-packages \
     "git+https://github.com/BlueManCZ/hyprmod.git@v0.6.0" &&
   "$HOME/.local/bin/hyprmod" --install; then
  echo "HyprMod installed."
else
  echo "!!! HyprMod failed to install. Everything else is fine; run this script again later."
fi

echo ">>> Setting up the autoclicker"
# let the logged-in user send virtual clicks (needed by the autoclicker)
echo uinput | sudo tee /etc/modules-load.d/uinput.conf >/dev/null
echo 'KERNEL=="uinput", SUBSYSTEM=="misc", TAG+="uaccess", OPTIONS+="static_node=uinput"' |
  sudo tee /etc/udev/rules.d/60-uinput-uaccess.rules >/dev/null
sudo modprobe uinput || true
sudo udevadm control --reload && sudo udevadm trigger /sys/class/misc/uinput || true

# month and day names for each language on the globe button
for l in en_GB it_IT es_ES fr_FR de_DE; do
  sudo sed -i "s/^#[[:space:]]*\($l\.UTF-8 UTF-8\)/\1/" /etc/locale.gen
done
sudo locale-gen
python3 "$HOME/.config/hypr/i18n.py" apply   # bar and lock screen language

echo ">>> Installing the pointer blur plugin"
url=https://github.com/OmarHesham2356/hyprland-pointer-blur
plugin() {
  hyprpm update || return 1
  hyprpm list 2>/dev/null | grep -q pointer-blur || hyprpm add "$url" || return 1
  hyprpm enable pointer-blur || return 1
}
if plugin; then
  [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ] && hyprpm reload -n || true
  echo "Pointer blur installed."
else
  echo "!!! Pointer blur failed. Everything else is installed."
  echo "!!! Log into Hyprland and run this script again."
fi

# inside Hyprland, restart the tray so the new version is used right away
if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]; then
  pkill -f 'python3 .*/hypr/tray(-watch)?\.py' || true
  setsid -f python3 "$HOME/.config/hypr/tray-watch.py" >/tmp/tray.log 2>&1
fi

echo
echo "Done. Backup: $backup"
echo "Log out, then pick 'Hyprland' from the gear icon."
