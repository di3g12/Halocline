#!/usr/bin/env python3
"""Searchable keybind cheat sheet (Super+/ or Super+F1).

The list is read by running hyprland.lua against a stand-in "hl" that only
notes the binds, so loops, user.lua and hl.unbind() all count.
A bind can name itself:  hl.bind(keys, action, { description = "Browser" })"""
import os, re, subprocess
from i18n import t

HYPR = os.path.expanduser("~/.config/hypr")

LUA = r'''
local dir, binds = os.getenv("HOME") .. "/.config/hypr/", {}
package.path = dir .. "?.lua;" .. package.path
local function norm(k) return (k:gsub("%s", ""):upper()) end
local function any(name)
    return setmetatable({ name = name }, {
        __index = function(_, k) return any(name == "" and k or name .. "." .. k) end,
        __call = function(_, a) return { name = name, arg = a } end })
end
hl = any("")
rawset(hl, "bind", function(keys, action, opts)
    local where = debug.getinfo(2, "S").source
    local a = type(action) == "table" and action or {}
    local arg = a.arg
    if type(arg) == "table" then
        local parts = {}
        for k, v in pairs(arg) do parts[#parts + 1] = k .. "=" .. tostring(v) end
        arg = table.concat(parts, ",")
    end
    binds[#binds + 1] = { keys, rawget(a, "name") or "custom", tostring(arg or ""),
        type(opts) == "table" and opts.description or "", where:find("user%.lua$") and "1" or "0" }
end)
rawset(hl, "unbind", function(keys)
    for i = #binds, 1, -1 do
        if norm(binds[i][1]) == norm(keys) then table.remove(binds, i) end
    end
end)
local ok, err = pcall(dofile, dir .. "hyprland.lua")
for _, b in ipairs(binds) do
    for i = 1, 5 do b[i] = (b[i]:gsub("[\t\r\n]", " ")) end
    print(table.concat(b, "\t"))
end
if not ok then io.stderr:write(tostring(err)) end
'''

# piece of a command: what it does (first match wins, so longer ones come first)
COMMANDS = [
    ("toggle.sh launcher", "App launcher"), ("toggle.sh wallpaper-picker", "Wallpaper picker"),
    ("toggle.sh switcher", "Window list"), ("toggle.sh power-menu", "Power panel"),
    ("toggle.sh clipboard", "Clipboard history"), ("toggle.sh syspanel", "System panel"),
    ("toggle.sh keybinds", "Keybind cheat sheet"),
    ("screenshot.sh full noblur", "Screenshot: screen, no blur"),
    ("screenshot.sh area noblur", "Screenshot: area, no blur"),
    ("screenshot.sh full", "Screenshot: screen"), ("screenshot.sh", "Screenshot: area"),
    ("record.sh full noblur", "Record screen, no blur / stop"),
    ("record.sh area noblur", "Record area, no blur / stop"),
    ("record.sh area", "Record area / stop"), ("record.sh", "Record screen / stop"),
    ("mic-toggle.sh", "Microphone mute"), ("output-volume raise", "Volume up"),
    ("output-volume lower", "Volume down"), ("output-volume mute-toggle", "Mute speakers"),
    ("brightness.sh up", "Brightness up"), ("brightness.sh down", "Brightness down"),
    ("playerctl play-pause", "Play / pause"), ("playerctl next", "Next"),
    ("playerctl previous", "Previous"), ("game-mode.sh", "Game mode"), ("lock.sh", "Lock screen"),
    ("color-picker.py", "Color picker"), ("autoclicker.sh", "Autoclicker on / off"),
]
PROGRAMS = {"kitty": "Terminal", "nordend": "File manager"}
ARROWS = {"left": "Move focus left", "right": "Move focus right",
          "up": "Move focus up", "down": "Move focus down"}
WINDOW = {"window.close": "Close window", "window.float": "Floating / tiled",
          "window.fullscreen": "Fullscreen", "window.drag": "Move window (drag)",
          "window.resize": "Resize window (drag)", "exit": "Log out"}
NAMES = {"SUPER": "Super", "SHIFT": "Shift", "ALT": "Alt", "CTRL": "Ctrl", "SLASH": "/",
         "RETURN": "Return", "ESCAPE": "Esc", "SPACE": "Space", "TAB": "Tab", "PRINT": "Print",
         "MOUSE:272": "Left click", "MOUSE:273": "Right click",
         "UP": "Up", "XF86AUDIOMICMUTE": "Mic mute key", "XF86AUDIORAISEVOLUME": "Volume up key",
         "XF86AUDIOLOWERVOLUME": "Volume down key", "XF86AUDIOMUTE": "Mute key",
         "XF86MONBRIGHTNESSUP": "Brightness up key", "XF86MONBRIGHTNESSDOWN": "Brightness down key",
         "XF86AUDIOPLAY": "Play key", "XF86AUDIOPAUSE": "Pause key", "XF86AUDIONEXT": "Next key",
         "XF86AUDIOPREV": "Previous key", "MOUSE_DOWN": "Scroll down", "MOUSE_UP": "Scroll up"}

def describe(kind, arg):
    fields = dict(p.split("=", 1) for p in arg.split(",") if "=" in p)
    if kind == "dsp.exec_cmd":
        for piece, text in COMMANDS:
            if piece in arg:
                return t(text)
        return t(PROGRAMS[arg]) if arg in PROGRAMS else arg
    kind = kind.removeprefix("dsp.")
    if kind == "focus" and "workspace" in fields:
        ws = fields["workspace"]
        if ws.startswith("e"):
            return t("Next desktop" if "+" in ws else "Previous desktop")
        return t("Go to desktop %s", ws)
    if kind == "focus" and fields.get("direction") in ARROWS:
        return t(ARROWS[fields["direction"]])
    if kind == "window.move" and "workspace" in fields:
        return t("Move window to desktop %s", fields["workspace"])
    return t(WINDOW[kind]) if kind in WINDOW else f"{kind} {arg}".strip()

def pretty(keys):
    parts = [p.strip() for p in keys.split("+")]
    return " + ".join(NAMES.get(p.upper(), p.removeprefix("XF86").title() if len(p) > 3 else p.upper())
                      for p in parts)

def binds():
    """([(keys, description, is_yours)], error text), your own binds first."""
    try:
        for lua in ("lua", "lua5.4"):
            try:
                r = subprocess.run([lua, "-"], input=LUA, capture_output=True, text=True, timeout=4)
                break
            except FileNotFoundError:
                continue
        else:
            return [], "lua is not installed: sudo pacman -S lua"
    except subprocess.TimeoutExpired:
        return [], "user.lua took too long to read"
    found = []
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) == 5:   # anything else was printed by the config itself
            keys, kind, arg, name, mine = parts
            found.append((pretty(keys), name or describe(kind, arg), mine == "1"))
    # the ten desktop keys would be twenty rows: show each set as one
    for text in ("Go to desktop %s", "Move window to desktop %s"):
        wanted = {t(text, str(i)) for i in range(1, 11)}
        same = [b for b in found if b[1] in wanted and not b[2] and b[0][-1].isdigit()]
        if len(same) == 10:
            at = found.index(same[0])
            found = [b for b in found if b not in same]
            found.insert(at, (same[0][0][:-1] + "1 … 9, 0", t(text, "1 … 10"), False))
    return sorted(found, key=lambda b: not b[2]), r.stderr.strip()

def main():
    from ui import Gtk, Gdk, window, box, label, scroller

    found, error = binds()
    win = window("keybinds")
    listing = Gtk.ListBox()
    listing.set_selection_mode(Gtk.SelectionMode.NONE)
    entry = Gtk.Entry(placeholder_text=t("Search keybinds..."))

    def refresh(*_):
        for child in listing.get_children():
            listing.remove(child)
        words = entry.get_text().lower().split()
        for keys, text, mine in found:
            hay = f"{keys} {keys.replace(' ', '')} {text} {t('yours') if mine else ''}".lower()
            if all(w in hay for w in words):
                key = label(keys, "head", 30)
                key.set_size_request(250, -1)
                row = box(key, label(text, width=42), gap=14)
                if mine:
                    row.pack_end(label(t("yours"), "dim"), False, False, 0)
                listing.add(row)
        listing.show_all()

    def keys_pressed(_w, e):
        steps = {Gdk.KEY_Down: 60, Gdk.KEY_Up: -60, Gdk.KEY_Page_Down: 400, Gdk.KEY_Page_Up: -400}
        if e.keyval in steps:
            adj = view.get_vadjustment()
            adj.set_value(adj.get_value() + steps[e.keyval])
            return True
        return False

    view = scroller(listing, 620, 460)
    entry.connect("changed", refresh)
    entry.connect("key-press-event", keys_pressed)
    root = box(label(t("Keybind cheat sheet"), "head"), entry, view, v=True, gap=10)
    if error:
        root.pack_start(label(error, "dim", 70), False, False, 0)
    root.set_property("margin", 14)
    win.add(root)
    refresh()
    win.show_all()
    entry.grab_focus()
    Gtk.main()

if __name__ == "__main__":
    main()
