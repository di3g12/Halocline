-- ~/.config/hypr/halocline.lua (managed: put your changes in user.lua)  (Hyprland 0.55+)

---- MONITOR ----
-- "auto" picks the scale from each screen's size and resolution.
-- To force one, copy this line into user.lua and change it, e.g. scale = 1.25
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "auto" })

---- PROGRAMS ----
local terminal    = "kitty"
local fileManager = "nordend"
local menu        = "$HOME/.config/hypr/toggle.sh launcher"

-- game mode is on while this file exists (toggled with SUPER+G)
local flag = io.open((os.getenv("XDG_RUNTIME_DIR") or "/tmp") .. "/hypr-gamemode")
local gameMode = flag ~= nil
if flag then flag:close() end

---- ENVIRONMENT ----
hl.env("XCURSOR_THEME", "breeze_cursors")
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")

---- POINTER MOTION BLUR ----
-- Requires the pointer-blur plugin to be installed and enabled with hyprpm.
-- These values are read when the plugin loads; changing them requires a reload.
hl.env("HYPR_POINTER_BLUR_TRAIL_MS", "32")
hl.env("HYPR_POINTER_BLUR_OPACITY", "0.55")
hl.env("HYPR_POINTER_BLUR_HIDE_SPEED", "2400")

---- AUTOSTART ----
hl.on("hyprland.start", function()
    -- Load plugins enabled through hyprpm at login.
    hl.exec_cmd("hyprpm reload -n")
    hl.exec_cmd("hyprpaper")
    -- remember what gets copied (text and pictures)
    hl.exec_cmd("wl-paste --type text --watch $HOME/.config/hypr/clip-store.sh")
    hl.exec_cmd("wl-paste --type image --watch $HOME/.config/hypr/clip-store.sh")
    hl.exec_cmd("hypridle")
    hl.exec_cmd("$HOME/.config/hypr/caffeine.sh restore")
    hl.exec_cmd("waybar")
    hl.exec_cmd("python3 $HOME/.config/hypr/tray-watch.py")
    hl.exec_cmd("mako")
    hl.exec_cmd("swayosd-server")
    hl.exec_cmd("systemctl --user start hyprpolkitagent")
    hl.exec_cmd("hyprctl setcursor breeze_cursors 24")
    hl.exec_cmd("gsettings set org.gnome.desktop.interface cursor-theme breeze_cursors")
    hl.exec_cmd("gsettings set org.gnome.desktop.interface icon-theme breeze")
    hl.exec_cmd("gsettings set org.gnome.desktop.interface font-name 'Noto Sans 10'")
end)

---- COLORS (written by theme.py from the wallpaper) ----
local ok, theme = pcall(dofile, os.getenv("HOME") .. "/.config/hypr/theme.lua")
if not ok then theme = { accent = "a6e3a1", accent2 = "7ccf5f", inactive = "3b4261" } end

---- KEYBOARD (detected at install, override in user.lua) ----
local kbFile = io.open(os.getenv("HOME") .. "/.config/halocline/keyboard")
local layout = kbFile and kbFile:read("l") or "us"
if kbFile then kbFile:close() end

---- LOOK ----
hl.config({
    general = {
        gaps_in = 5,
        gaps_out = 10,
        border_size = 2,
        col = {
            active_border = { colors = { "rgba(" .. theme.accent .. "ee)", "rgba(" .. theme.accent2 .. "ee)" }, angle = 45 },
            inactive_border = "rgba(" .. theme.inactive .. "aa)",
        },
        layout = "dwindle",
    },
    decoration = {
        rounding = 6,
        shadow = { enabled = true, range = 4, render_power = 3, color = 0xaa1a1a1a },
        blur = { enabled = true, size = 6, passes = 2, vibrancy = 0.17 },
    },
    animations = { enabled = true },
    dwindle = { preserve_split = true },
    misc = { force_default_wallpaper = 0, disable_hyprland_logo = true },
    input = {
        kb_layout = layout,
        follow_mouse = 1,
        touchpad = { natural_scroll = true },
    },
})

---- apps may not maximize themselves (SUPER+F still works) ----
hl.window_rule({ name = "suppress-maximize", match = { class = ".*" }, suppress_event = "maximize" })

---- TRANSPARENCY (blur only shows through see-through windows) ----
if not gameMode then
    -- values: focused, unfocused, fullscreen
    hl.window_rule({ name = "see-through", match = { class = ".*" }, opacity = "0.90 0.85 1.0" })
    -- the terminals have their own background transparency, keep their text solid
    hl.window_rule({ name = "terminal-solid-text", match = { class = "^(kitty|Alacritty)$" }, opacity = "1.0 1.0 1.0" })
end

---- BLUR behind notification popups and panel ----
hl.layer_rule({ name = "notif-blur", match = { namespace = "^(notifications|switcher)$" }, blur = true, ignore_alpha = 0.2 })

---- BLUR behind the top bar pills ----
hl.layer_rule({ name = "bar-blur", match = { namespace = "^waybar$" }, blur = true, ignore_alpha = 0.3 })

---- POWER PANEL: blurred, slides in from the right ----
hl.layer_rule({ name = "power-panel", match = { namespace = "^power-menu$" }, blur = true, ignore_alpha = 0.3, animation = "slide right" })

---- SCREENSHOTS: the frozen picture and the selection box appear and vanish at once ----
-- animated, they shrink and fade, leaving a dark border on screen or in the picture
hl.layer_rule({ name = "shot-instant", match = { namespace = "^(selection|hyprpicker)$" }, no_anim = true })

---- COLOR PICKER and AUTOCLICKER windows ----
hl.layer_rule({ name = "picker-instant", match = { namespace = "^color-picker$" }, no_anim = true })
hl.layer_rule({ name = "clicker-blur", match = { namespace = "^autoclicker$" }, blur = true, ignore_alpha = 0.3 })

---- CLIPBOARD panel: blurred ----
hl.layer_rule({ name = "clipboard-blur", match = { namespace = "^clipboard$" }, blur = true, ignore_alpha = 0.3 })

---- CAFFEINE panel: blurred ----
hl.layer_rule({ name = "caffeine-blur", match = { namespace = "^caffeine$" }, blur = true, ignore_alpha = 0.3 })

---- CORNER TRAY: blurred, slides up from the bottom right ----
hl.layer_rule({ name = "tray", match = { namespace = "^tray$" }, blur = true, ignore_alpha = 0.3, animation = "slide bottom" })

---- ANIMATIONS ----
hl.curve("smooth", { type = "bezier", points = { {0.23, 1},    {0.32, 1} } })
hl.curve("bounce", { type = "bezier", points = { {0.34, 1.45}, {0.64, 1} } })
hl.curve("linear", { type = "bezier", points = { {0, 0},       {1, 1} } })
hl.animation({ leaf = "windows",     enabled = true, speed = 5,   bezier = "bounce", style = "popin 70%" })
hl.animation({ leaf = "windowsOut",  enabled = true, speed = 3,   bezier = "smooth", style = "popin 80%" })
hl.animation({ leaf = "windowsMove", enabled = true, speed = 5,   bezier = "bounce" })
hl.animation({ leaf = "layers",      enabled = true, speed = 4,   bezier = "smooth", style = "popin 90%" })
hl.animation({ leaf = "fade",        enabled = true, speed = 4,   bezier = "smooth" })
hl.animation({ leaf = "workspaces",  enabled = true, speed = 5,   bezier = "bounce", style = "slidefade 30%" })
hl.animation({ leaf = "border",      enabled = true, speed = 6,   bezier = "smooth" })
-- spinning gradient border (delete this line to save battery)
hl.animation({ leaf = "borderangle", enabled = true, speed = 60,  bezier = "linear", style = "loop" })

hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })

---- KEYBINDS ----
local mod = "SUPER"

hl.bind(mod .. " + Return", hl.dsp.exec_cmd(terminal))
hl.bind(mod .. " + T", hl.dsp.exec_cmd(terminal))
hl.bind(mod .. " + Q", hl.dsp.window.close())
hl.bind(mod .. " + E", hl.dsp.exec_cmd(fileManager))
hl.bind(mod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + F", hl.dsp.window.fullscreen())
-- disabled: it logged out instantly. Use the power panel (SUPER+Escape) instead
-- hl.bind(mod .. " + M", hl.dsp.exit())

hl.bind(mod .. " + Space", hl.dsp.exec_cmd(menu))
hl.bind(mod .. " + W", hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh wallpaper-picker"))
hl.bind(mod .. " + Tab", hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh switcher"))
hl.bind(mod .. " + Escape", hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh power-menu"))

-- screenshots: add ALT for a picture without blur or transparency
hl.bind("Print", hl.dsp.exec_cmd("$HOME/.config/hypr/screenshot.sh"))
hl.bind("SHIFT + Print", hl.dsp.exec_cmd("$HOME/.config/hypr/screenshot.sh full"))
hl.bind("ALT + Print", hl.dsp.exec_cmd("$HOME/.config/hypr/screenshot.sh area noblur"))
hl.bind("ALT + SHIFT + Print", hl.dsp.exec_cmd("$HOME/.config/hypr/screenshot.sh full noblur"))

-- screen recording: press the same kind of bind again to stop
hl.bind(mod .. " + R", hl.dsp.exec_cmd("$HOME/.config/hypr/record.sh"))
hl.bind(mod .. " + SHIFT + R", hl.dsp.exec_cmd("$HOME/.config/hypr/record.sh area"))
-- same, but the video has no blur or transparency
hl.bind(mod .. " + ALT + R", hl.dsp.exec_cmd("$HOME/.config/hypr/record.sh full noblur"))
hl.bind(mod .. " + ALT + SHIFT + R", hl.dsp.exec_cmd("$HOME/.config/hypr/record.sh area noblur"))

for _, d in ipairs({ "left", "right", "up", "down" }) do
    hl.bind(mod .. " + " .. d, hl.dsp.focus({ direction = d }))
end

for i = 1, 10 do
    local key = i % 10
    hl.bind(mod .. " + " .. key, hl.dsp.focus({ workspace = i }))
    hl.bind(mod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }))
end

hl.bind(mod .. " + mouse_down", hl.dsp.focus({ workspace = "e+1" }))
hl.bind(mod .. " + mouse_up",   hl.dsp.focus({ workspace = "e-1" }))
hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(),   { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- microphone mute: only the media-key version of F4, same mode as the volume keys
local micToggle = hl.dsp.exec_cmd("$HOME/.config/hypr/mic-toggle.sh")
hl.bind("XF86AudioMicMute", micToggle, { locked = true })

local rep = { locked = true, repeating = true }
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("swayosd-client --output-volume raise"), rep)
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("swayosd-client --output-volume lower"), rep)
hl.bind("XF86AudioMute", hl.dsp.exec_cmd("swayosd-client --output-volume mute-toggle"), { locked = true })
hl.bind("XF86MonBrightnessUp", hl.dsp.exec_cmd("$HOME/.config/hypr/brightness.sh up"), rep)
hl.bind("XF86MonBrightnessDown", hl.dsp.exec_cmd("$HOME/.config/hypr/brightness.sh down"), rep)
hl.bind("XF86AudioPlay",  hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPause", hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioNext",  hl.dsp.exec_cmd("playerctl next"), { locked = true })
hl.bind(mod .. " + G", hl.dsp.exec_cmd("$HOME/.config/hypr/game-mode.sh"))
hl.bind(mod .. " + L", hl.dsp.exec_cmd("$HOME/.config/hypr/lock.sh"))

hl.bind("XF86AudioPrev",  hl.dsp.exec_cmd("playerctl previous"), { locked = true })

---- COLOR PICKER and AUTOCLICKER keys ----
hl.bind("SUPER + P", hl.dsp.exec_cmd("python3 $HOME/.config/hypr/color-picker.py"))
-- the autoclicker key is chosen in its window and saved in autoclicker.key
local keyFile = io.open(os.getenv("HOME") .. "/.config/hypr/autoclicker.key")
local clickKey = keyFile and keyFile:read("l")
if keyFile then keyFile:close() end
hl.bind(clickKey or "F6", hl.dsp.exec_cmd("$HOME/.config/hypr/autoclicker.sh toggle"))

---- CLIPBOARD key ----
hl.bind("SUPER + C", hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh clipboard"))

---- APP LAUNCHER and SYSTEM PANEL ----
hl.layer_rule({ name = "panels-blur", match = { namespace = "^(launcher|syspanel|keybinds)$" }, blur = true, ignore_alpha = 0.3 })
hl.bind("SUPER + A", hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh syspanel"))

---- KEYBIND CHEAT SHEET ----
-- "/" needs Shift on Italian, German and other layouts, so F1 opens it too
for _, key in ipairs({ "slash", "F1" }) do
    hl.bind("SUPER + " .. key, hl.dsp.exec_cmd("$HOME/.config/hypr/toggle.sh keybinds"))
end

---- GAME MODE (must stay last, it overrides the look above) ----
if gameMode then
    hl.config({
        general = { gaps_in = 0, gaps_out = 0, border_size = 1 },
        decoration = { rounding = 0, blur = { enabled = false }, shadow = { enabled = false } },
        animations = { enabled = false },
    })
end

---- CLEAN SCREENSHOTS (screenshot.sh turns this on for a moment) ----
local shot = io.open((os.getenv("XDG_RUNTIME_DIR") or "/tmp") .. "/hypr-shot")
if shot then
    shot:close()
    hl.config({ decoration = { blur = { enabled = false } }, animations = { enabled = false } })
    hl.window_rule({ name = "shot-opaque", match = { class = ".*" }, opaque = true })
end

---- NO-BLUR RECORDING (record.sh turns this on while it records) ----
local rec = io.open((os.getenv("XDG_RUNTIME_DIR") or "/tmp") .. "/hypr-record")
if rec then
    rec:close()
    hl.config({ decoration = { blur = { enabled = false } } })
    hl.window_rule({ name = "record-opaque", match = { class = ".*" }, opaque = true })
end
