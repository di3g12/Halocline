HALOCLINE
=========

INSTALL
Download hyprland-setup.zip, open a terminal and run:

    cd "$(xdg-user-dir DOWNLOAD 2>/dev/null || echo "$HOME/Downloads")" && unzip -o "$(ls -t hyprland-setup*.zip | head -n 1)" && bash hyprland-setup/install.sh

This automatically finds your downloads folder (e.g. ~/Downloads or
~/Scaricati) and takes the newest copy, even if it was saved as
"hyprland-setup(1).zip".

Run it as your normal user (no sudo). It asks for your password when needed.
To preview every package install, service toggle, and file copy before
changing anything:

    bash hyprland-setup/install.sh --dry-run

Then log out and pick "Hyprland" from the gear icon on the login screen.

To update from an older copy without replacing your configs:

    halocline update    (or: bash hyprland-setup/update.sh)

To uninstall Halocline, stop tray-watch.py, remove ~/.config/halocline/, and
restore the latest ~/.config/halocline-backup-... snapshot:

    bash hyprland-setup/uninstall.sh

CLI & DIAGNOSTICS
install.sh installs the halocline CLI (~/.local/bin/halocline via
install-cli.sh) as a single entry point for common tasks:

    halocline theme     regenerate wallpaper colors and waybar/mako/swayosd configs
    halocline lang en   switch UI language (en, it, es, fr, de)
    halocline update    find the newest hyprland-setup*.zip in your downloads
                        folder, ask before unpacking, and run update.sh without
                        touching user.lua
    halocline ram       inspect RAM usage (wraps ram-report.py)
    halocline doctor    print Hyprland version, active monitors/scales, GPU driver
                        (env-setup.sh state), running daemons, and missing binaries
                        for bug reports

GOOD TO KNOW
- For Arch Linux with a login screen already set up.
- It asks before updating the system and before turning on network services.
  If an install fails without the update, run it again and answer y.
- It also installs HyprMod. This needs an internet connection.
- ~/.config/hypr/hyprland.lua loads Halocline (halocline.lua) and your own
  overrides (user.lua). Updates leave user.lua and HyprMod's settings alone.
- Old configs are backed up in ~/.config/halocline-backup-... (also available
  via backup.sh).
- It turns on Bluetooth and NetworkManager (after asking). If another network
  service is already running, NetworkManager stays off so you don't lose the
  connection. The panel's Wi-Fi page works once you switch to NetworkManager.
- Keyboard layout is detected automatically. Display scaling defaults to auto;
  to override it without touching Halocline's files:

    echo 'hl.monitor({ output = "", mode = "preferred", position = "auto", scale = 1.25 })' >> ~/.config/hypr/user.lua && hyprctl reload

- NVIDIA driver setup is offered if an NVIDIA GPU is found (handled via
  env-setup.sh).
- The colors follow your wallpaper (see COLORS below).
- If the pointer blur step fails, run install.sh again from inside Hyprland.

CORNER TRAY
Rest the mouse pointer in the bottom right corner for a moment and the tray
slides up. It closes when you move the pointer away. A fullscreen window
covers the corner, so it never pops up over games or videos.
The tray is only loaded while it is visible, which saves some memory.
A small watcher (tray-watch.py) waits for the pointer in the corner.

Caffeine          switch: on / off. Click the name: timers and
                  "Remember after restart".
Night mode        toggle warm night mode on / off from the bottom-right tray.
Music             previous, play/pause, next. Scroll on the card to skip.
Speaker           click: mute, scroll: louder / quieter
Microphone        click: mute / unmute every microphone
Bell              do not disturb: popups are hidden, urgent ones still show.
                  They are still listed in the system panel.
Camera            screenshot: a 2x2 popover asks With blur / No blur, then
                  Area or Screen
Video camera      screen recording, same 2x2 choices. While recording it turns
                  into a red stop button.
Gear              HyprMod, the Hyprland settings app
                  (the system panel is still on Super+A or the clock)
Power             power panel

Speaker and microphone buttons stay in step with the F keys. All keybinds
work as before.

PROGRAMS
Terminal        kitty (Alacritty is also installed and styled)
File manager    nordend 0.21.1 (from github.com/0rgl/nordend; built from the
                bundled nordend/PKGBUILD or installed via Arch's prebuilt
                home_0rgl_nordend_Arch repository). Dolphin is installed too:
                to use it, override it in ~/.config/hypr/user.lua (default
                lives in halocline.lua).
App launcher    launcher.py (switcher.py is the Super+Tab window list)
Keybind sheet   keybinds.py (searchable Super+/ overlay parsed live from
                halocline.lua + user.lua)
System panel    syspanel.py
Settings app    HyprMod 0.6.0 (installed by install.sh with pipx from
                github.com/BlueManCZ/hyprmod; stores its own edits in
                hyprland-gui.conf)
Top bar         waybar (config and CSS generated by theme.py; power.svg kept
                in ~/.config/waybar)
Corner tray     tray.py, opened on demand by tray-watch.py
Notifications   mako (config generated by theme.py)
OSD sliders     swayosd (config generated by theme.py)
Wallpaper       hyprpaper (picked with wallpaper-picker.py)
Lock screen     hyprlock + lock.sh + lock-card.py (hypridle locks automatically)
Screenshots     grim + slurp + hyprpicker (screenshot.sh)
Recording       wf-recorder (record.sh)
Theme colors    theme.py, autolight.py, nightdim.py (in ~/.config/hypr)

COLORS & AUTO LIGHT / NIGHT BRIGHTNESS
The theme follows the main color of your wallpaper: blue wallpaper, blue
theme; red wallpaper, red theme. A mostly gray one gives a soft gray theme.
It changes when you pick a wallpaper with Super+W.

theme.py acts as the single source of truth: besides recalculating colors and
clamping accent luminance for readable contrast on light or saturated
wallpapers, it generates the configs and styles for waybar, mako and swayosd.
Floating sub-popovers (such as the 2x2 Screenshot and Record boxes) use higher
backdrop opacity so underlying labels stay crisp and do not bleed through.

Auto light theme (autolight.py, optional, on by default):
- When a wallpaper is mostly white or light gray, apps switch to light mode
  automatically; switching back to a normal wallpaper restores your chosen
  base theme.
- Turning the option off while a white wallpaper is active immediately returns
  to your chosen base theme.
- The first time it triggers, a notification explains what happened and where
  to disable it; clicking the notification opens System Panel > Display and
  highlights the switch.

Late-night brightness cap (nightdim.py, optional):
- Checks once a minute with near-zero overhead. If light mode (manual or from a
  white/gray wallpaper) is active past the configured time threshold (default
  22:30, customizable e.g. to 23:30), it lowers brightness once for the night
  to the target percentage set with the slider (only if current brightness is
  above that target).
- Shows a notification explaining why brightness was lowered and where to turn
  it off; clicking the notification opens System Panel > Display.

What changes with theme colors: window borders, top bar and active desktop
number, terminal prompt and fastfetch, app launcher, notifications, wallpaper
picker, corner tray and the popup panels, including the app launcher, keybind
sheet and system panel. Red and yellow warnings stay as they are.

In the terminal, green, blue and cyan text all use shades of the theme color.
The terminal background is a bit less transparent (0.60) to keep it readable.

To redo the colors by hand:  halocline theme

MEMORY
To see what is using RAM, run:

    halocline ram    (or: sudo python3 hyprland-setup/ram-report.py)

It lists the programs using the most memory, and the memory held outside
programs. If usage climbs, run it before rebooting.

LANGUAGE
English, Italiano, Español, Français, Deutsch. The default follows your system
language. To switch: click the clock, then the globe next to the X.
Or in a terminal:  halocline lang en   (or it, es, fr, de)
It covers the panels, tray, keybind sheet, notifications, bar and lock screen.
Panels that are already open need reopening. The words live in
~/.config/hypr/i18n.py.

CLIPBOARD PRIVACY
Copies marked as passwords by a password manager are not saved (filtered by
clip-store.sh). The Pause button stops saving until you press Resume (or log
out). Passwords copied from a web page or a text file ARE saved: use Pause or
Delete all.

OTHER FILES
In ~/.config/hypr:
autolight.py (white/gray wallpaper light-theme switcher), nightdim.py (late-night
brightness cap), lock-card.py and lock.sh (lock screen card and helper),
power-menu.py (power actions panel), color-picker.py (pixel-zoom loupe with
live hex readout), wallpaper-picker.py (slanted carousel picker), keybinds.py
(searchable shortcut sheet), switcher.py (window list), caffeine.py,
caffeine.sh, autoclicker.py, autoclicker.sh, ui.py (shared panel components),
i18n.py (translations), clip-store.sh (clipboard filter), toggle.sh (panel
open/close helper), brightness.sh, mic-toggle.sh, game-mode.sh, box-line.sh.

In hyprland-setup/:
bin/halocline (CLI wrapper), install-cli.sh (installs the CLI), env-setup.sh
(environment and GPU setup), backup.sh (config backups), update.sh (in-place
updater), uninstall.sh (clean removal and backup restore), release.sh (syntax
smoke checks with py_compile, luac -p, and bash -n before packaging),
ROADMAP.md (planned changes).

YOUR OWN SETTINGS
~/.config/hypr/user.lua is yours: updates never replace it. Halocline itself
is in ~/.config/hypr/halocline.lua. Folders are listed in
~/.config/halocline/paths.sh and the keyboard layout in
~/.config/halocline/keyboard (edit, then reboot).
On other computers the folders follow your system (Pictures, Videos...).

FOLDERS
Wallpapers      ~/Immagini/Wallpapers  (or your system Pictures/Wallpapers)
                11 included: aerolinux, archvista, bliss, bliss2, cloud,
                cloud2, ghibli, linbliss, linux, modernbliss, wallpaper2
Screenshots     ~/Immagini/Schermate   (or your system Pictures folder)
Recordings      ~/Video/Video          (or your system Videos folder)
Configs         ~/.config/hypr  (loader: hyprland.lua, core: halocline.lua,
                yours: user.lua)

KEYBINDS   (Super = Windows key; press Super+/ anytime for the live list)
Apps
Super+Return              terminal (kitty)
Super+T                   terminal (kitty)
Super+E                   file manager (nordend)
Super+Space               app launcher (again or Esc closes it)
Super+A                   system panel (again or Esc closes it)
Super+Tab                 list of open windows (switcher.py)
Super+W                   wallpaper picker (slanted card carousel)
Super+/                   searchable keybind cheat sheet (keybinds.py)

Windows
Super+Q                   close the window
Super+V                   toggle floating / tiled
Super+F                   toggle fullscreen
Super+Arrow keys          move focus left / right / up / down
Super+left mouse drag     move a window
Super+right mouse drag    resize a window

Desktops
Super+1 ... 9, 0          go to desktop 1 ... 10
Super+Shift+1 ... 9, 0    move the window to desktop 1 ... 10
Super+scroll down         next existing desktop
Super+scroll up           previous existing desktop
3-finger touchpad swipe   switch desktop

Screenshots and recording
Print                     screenshot of an area, WITH blur
Shift+Print               screenshot of the whole screen, WITH blur
Alt+Print                 screenshot of an area, NO blur
Alt+Shift+Print           screenshot of the whole screen, NO blur
                          The screen freezes while you select. Saved and copied.
                          The frozen picture and the selection box do not fade,
                          so there is no dark border.
Super+R                   record the whole screen, WITH blur / stop
Super+Shift+R             record a selected area, WITH blur / stop
Super+Alt+R               record the whole screen, NO blur / stop
Super+Alt+Shift+R         record a selected area, NO blur / stop
                          Any of these four stops a running recording.
                          Recording starts after about 2 seconds. Pressing
                          again before that cancels it. When you stop, a popup
                          shows where the video was saved.
                          During a no-blur recording your desktop also shows no
                          blur; it comes back when you stop.
                          Recordings have desktop sound, not the microphone.
                          Saved, and copied as a file (Ctrl+V to attach).
                          From clipboard history you may get only the path.

Tools
Super+C                   clipboard history: click a card to paste it,
                          x removes one, Delete all empties it, Pause stops
                          saving new copies. It updates live.
                          Super+C again closes it (Esc too, once clicked).
Super+P                   color picker (screen freezes, never shows blur)
                          scroll: zoom, arrows: move 1 pixel,
                          click or Enter: copy the #code, Esc or right click: cancel
F6 (changeable)           autoclicker start / stop

System
Super+L                   lock screen
Super+Esc                 power panel: shut down, sleep, restart, log out, lock
                          (one click acts immediately)
Super+M                   DISABLED (commented out in halocline.lua), because it
                          logged out instantly. Log out from the power panel.
                          To enable it, add the bind in ~/.config/hypr/user.lua.
Super+G                   game mode on / off: no blur, animations, gaps,
                          pointer trail or auto-lock

Media keys (the special functions on your F keys)
Volume up / down          change volume, shows a slider (swayosd)
Mute                      mute / unmute the speakers
Mic mute                  mute / unmute every microphone
Brightness up / down      change brightness by 5%, shows a slider (swayosd)
Play / Pause              play or pause media
Next / Previous           skip track

APP LAUNCHER   (Super+Space)
Tabs                      Recent, All, Categories (Tab key switches)
Search box                at the bottom, just start typing
Up / Down, Enter          pick an app and open it
Power button              opens the power panel

SYSTEM PANEL   (Super+A, or click the clock; opens at the top center)
Home                      time, calendar, notifications, music controls
System                    live CPU, memory and network graphs, temperature,
                          disk and swap
Audio                     speaker and microphone volume and mute
Display                   brightness (laptops), wallpaper, game mode, caffeine,
                          auto light theme toggle, late-night brightness time
                          threshold (default 22:30) and target percentage slider
Network                   Wi-Fi on / off and connect (a terminal asks for the
                          password)
Bluetooth                 on / off, connect devices you already paired.
                          Pair new ones with: bluetoothctl
Language                  globe icon next to the X switches en / it / es / fr / de
Picture                   both panels use ~/.face if you have one

TOP BAR
Clock                     click: system panel, Home page
Desktop numbers           click to switch
Active window title       centered readout showing the focused app/window
Power icon                click: power panel
Clipboard                 click: clipboard history (see CLIPBOARD PRIVACY above)
Eyedropper                click: color picker
Mouse pointer             click: autoclicker settings (button, clicks per second,
                          start/stop key). Turns red while running; click to stop.
                          It stops by itself after 10 minutes.
Volume                    click: mute, scroll: louder / quieter
Network / battery         click: system panel (Network / System page);
                          hover over network for details

CAFFEINE   (corner tray, or System panel > Display)
While on, the PC never auto-locks or sleeps, even with the lid closed, and
Sleep is blocked.
Timers: until you stop it, 15 min to 4 hours, or custom.
"Remember after restart" keeps it on after a reboot.
A timer keeps counting while the PC is off.
The window opens in the bottom right; close it with the X.
Opening the caffeine, autoclicker or clipboard panel closes the other ones.

AUTOMATIC
The screen locks after 10 minutes idle and turns off after 11.
It also locks before the computer sleeps.

LICENSE
MIT License (see LICENSE). Bundled wallpapers belong to their respective
authors.
