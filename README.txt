HYPRLAND SETUP
==============

INSTALL
Download hyprland-setup.zip, open a terminal and run:

    cd ~/Scaricati && unzip -o "$(ls -t hyprland-setup*.zip | head -n 1)" && bash hyprland-setup/install.sh

This takes the newest copy, even if it was saved as "hyprland-setup(1).zip".
If the zip is in another folder, change ~/Scaricati to that folder.

Run it as your normal user (no sudo). It asks for your password when needed.
Then log out and pick "Hyprland" from the gear icon on the login screen.

PREVIEW FIRST
    bash hyprland-setup/install.sh --dry-run
lists the packages, services and files the install would change.

UNINSTALL
    bash hyprland-setup/uninstall.sh
asks which backup to restore, then removes Halocline. Backups that already
contain Halocline can't be picked. What you have now is saved first in
~/.config/halocline-uninstall-<date>. Packages and services are left alone.

GOOD TO KNOW
- For Arch Linux with a login screen already set up.
- It asks before updating the system and before turning on network services.
  If an install fails without the update, run it again and answer y.
- It also installs HyprMod. This needs an internet connection.
- Running install.sh again replaces hyprland.lua. HyprMod's own settings are
  kept; other edits you made by hand are only in the backup.
- Old configs are backed up in ~/.config/halocline-backup-...
- It turns on Bluetooth and NetworkManager. If another network service is
  already running, NetworkManager stays off so you don't lose the connection.
  The panel's Wi-Fi page works once you switch to NetworkManager.
- The keyboard layout is detected. Screen scaling is automatic. NVIDIA driver is offered if found.
- The colors follow your wallpaper (see COLORS below).
- If the pointer blur step fails, run install.sh again from inside Hyprland.

THE HALOCLINE COMMAND   (open a new terminal after installing)
halocline theme [picture]   redo the colors
halocline lang [code]       show or switch the language
halocline update [folder]   update from a newer downloaded zip (asks), or a folder
halocline ram               what is using memory
halocline doctor            report to paste into a bug report
Release check (for maintainers): bash hyprland-setup/release.sh

CORNER TRAY
Rest the mouse pointer in the bottom right corner for a moment and the tray
slides up. It closes when you move the pointer away. A fullscreen window
covers the corner, so it never pops up over games or videos.
(new) The tray is only loaded while it is visible, which saves some memory.
A small watcher (tray-watch.py) waits for the pointer in the corner.

Caffeine          moved here from the top bar. Switch: on / off. Click the
                  name: timers and "Remember after restart".
Music             moved here from the top bar. Previous, play/pause, next.
                  Scroll on the card to skip tracks.
Speaker           click: mute, scroll: louder / quieter
Microphone        click: mute / unmute every microphone
Bell              do not disturb: popups are hidden, urgent ones still show.
                  They are still listed in the system panel.
Camera            screenshot: a small box asks With blur / No blur, then
                  Area or Screen
Video camera      screen recording, same choices. While recording it is a red
                  stop button.
Gear              HyprMod, the Hyprland settings app
                  (the system panel is still on Super+A or the clock)
Power             power panel

Speaker and microphone buttons stay in step with the F keys. All keybinds
work as before.

NIGHT DIMMING (laptops)
From 22:30, a screen brighter than 40% is turned down to 40%, with any theme or wallpaper.
Once per night (until 06:00), with a notification. Switch, time and level:
System panel > Display > Night dimming. The brightness stays where it is put;
use the brightness keys to raise it.

PROGRAMS
Terminal        kitty (Alacritty is also installed and styled)
File manager    nordend (built by the installer from github.com/0rgl/nordend,
                version 0.21.1; this takes a while on first install)
                Dolphin is installed too. To use it on Super+E, add to
                ~/.config/hypr/user.lua:
                  hl.unbind("SUPER + E")
                  hl.bind("SUPER + E", hl.dsp.exec_cmd("dolphin"))
App launcher    launcher.py (switcher.py is the Super+Tab window list)
System panel    syspanel.py
Settings app    HyprMod 0.6.0 (installed by install.sh with pipx from
                github.com/BlueManCZ/hyprmod)
Top bar         waybar
Corner tray     tray.py, opened by tray-watch.py (in ~/.config/hypr)
Notifications   mako
Lock screen     hyprlock (hypridle locks automatically)
Screenshots     grim + slurp + hyprpicker
Recording       wf-recorder
Theme colors    theme.py (in ~/.config/hypr)

COLORS
The theme follows the main color of your wallpaper: blue wallpaper, blue
theme; red wallpaper, red theme. A mostly gray one gives a soft gray theme.
It changes when you pick a wallpaper with Super+W.

What changes: window borders, top bar and active desktop number, terminal
prompt and fastfetch, app launcher, notifications, wallpaper picker, corner
tray and the popup panels, including the app launcher and system panel. Red and yellow warnings stay as they are.

In the terminal, green, blue and cyan text all use shades of the theme color.
The terminal background is a bit less transparent (0.60) to keep it readable.

To redo the colors by hand:  halocline theme

The top bar (waybar), popups (mako) and volume sliders (swayosd) are written by
theme.py, which now themes the sliders too. Edit the templates inside theme.py:
edits made directly in ~/.config/waybar, mako or swayosd are overwritten at the
next wallpaper or language change.

MEMORY   (new)
To see what is using RAM, run:

    halocline ram

It lists the programs using the most memory, and the memory held outside
programs. If usage climbs, run it before rebooting.

LANGUAGE
English, Italiano, Español, Français, Deutsch. The default follows your system
language. To switch: click the clock, then the globe next to the X.
Or in a terminal: halocline lang en   (or it, es, fr, de)
It covers the panels, tray, notifications, bar and lock screen. Panels that
are already open need reopening. The words live in ~/.config/hypr/i18n.py.
Updating from an older copy (old configs are backed up first):
    halocline update
The first time (before you have the halocline command):
    bash hyprland-setup/update.sh

CLIPBOARD PRIVACY
Copies marked as passwords by a password manager are not saved. The Pause
button stops saving until you press Resume (or log out). Passwords copied from
a web page or a text file ARE saved: use Pause or Delete all.

OTHER FILES  (~/.config/hypr unless noted)
swayosd (volume sliders), hyprpaper (wallpaper), power-menu.py, color-picker.py,
wallpaper-picker.py, caffeine.py, autoclicker.py, ui.py (shared panel parts),
i18n.py (translations), clip-store.sh (clipboard filter).
Super+R copies the recording as a file; clipboard history may keep only its path.

YOUR OWN SETTINGS
~/.config/hypr/user.lua is yours: updates never replace it. Halocline itself
is in halocline.lua. Folders are listed in ~/.config/halocline/paths.sh and the
keyboard layout in ~/.config/halocline/keyboard (edit, then reboot).
On other computers the folders follow your system (Pictures, Videos...).

LOCK SCREEN
Picture     cp /path/to/picture.png ~/.face      (a square one looks best)
Wallpaper   follows your desktop one. For a different one, save it as
            ~/.config/halocline/lock.jpg (or .png / .webp)
Music       the card appears while a player is running. Its buttons work
            without the password, and it shows the song title to anyone.
Made for screens at least 1080 pixels high (after scaling).

FOLDERS
Wallpapers      ~/Immagini/Wallpapers
                11 included: aerolinux, archvista, bliss, bliss2, cloud,
                cloud2, ghibli, linbliss, linux, modernbliss, wallpaper2
Screenshots     ~/Immagini/Schermate
Recordings      ~/Video/Video
Configs         ~/.config/hypr  (main file: hyprland.lua)

KEYBINDS   (Super = Windows key)

Apps
Super+/  or  Super+F1     searchable list of all keybinds, yours included
Super+Return              terminal (kitty)
Super+T                   terminal (kitty)
Super+E                   file manager (nordend)
Super+Space               app launcher (again or Esc closes it)
Super+A                   system panel (again or Esc closes it)
Super+Tab                 list of open windows, pick one to switch to it
Super+W                   wallpaper picker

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
                          (new) The frozen picture and the selection box no
                          longer fade, so there is no dark border.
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
                          x removes one, Delete all empties it. It updates live.
                          Super+C again closes it (Esc too, once clicked).
Super+P                   color picker (screen freezes, never shows blur)
                          scroll: zoom, arrows: move 1 pixel,
                          click or Enter: copy the #code, Esc or right click: cancel
F6 (changeable)           autoclicker start / stop

System
Super+L                   lock screen
Super+Esc                 power panel: shut down, sleep, restart, log out, lock
                          (one click acts immediately)
Super+M                   DISABLED, because it logged out instantly. Log out
                          from the power panel. To turn it back on, add to
                          ~/.config/hypr/user.lua:
                            hl.bind("SUPER + M", hl.dsp.exit())
Super+G                   game mode on / off: no blur, animations, gaps,
                          pointer trail or auto-lock

Media keys (the special functions on your F keys)
Volume up / down          change volume, shows a slider
Mute                      mute / unmute the speakers
Mic mute                  mute / unmute every microphone
Brightness up / down      change brightness by 5%, shows a slider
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
Display                   brightness (laptops), wallpaper, game mode, caffeine
Network                   Wi-Fi on / off and connect (a terminal asks for the
                          password)
Bluetooth                 on / off, connect devices you already paired.
                          Pair new ones with: bluetoothctl
Picture                   both panels use ~/.face if you have one

TOP BAR
Clock                     click: system panel, Home page
Desktop numbers           click to switch
Power icon                click: power panel
Clipboard                 click: clipboard history. Everything you copy is saved
                          on disk, which can include passwords.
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
