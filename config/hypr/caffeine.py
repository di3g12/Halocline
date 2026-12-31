#!/usr/bin/env python3
"""Settings panel for caffeine."""
from theme import themed
import re, subprocess, time
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0"); gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GLib, GtkLayerShell
from i18n import t, time_language
time_language()

SCRIPT = str(Path.home() / ".config/hypr/caffeine.sh")
STATE = Path.home() / ".local/state/caffeine.state"

def read():
    s = {"ACTIVE": 0, "END": 0, "MINUTES": 0, "REMEMBER": 0}
    try:
        s.update({k: int(v) for k, v in re.findall(r"^(\w+)=(\d+)$", STATE.read_text(), re.M)})
    except OSError:
        pass
    return s

def running():
    return subprocess.run(["pgrep", "-f", "--", "^systemd-inhibit .*--who=caffeine"], capture_output=True).returncode == 0

css = Gtk.CssProvider()
css.load_from_data(themed(b"""
window { background: transparent; }
#panel { background: rgba(10,12,20,0.95); border: 1px solid rgba(255,255,255,0.18); border-radius: 18px; padding: 16px; }
label { color: #ffffff; font-family: "Noto Sans"; }
#title { font-weight: bold; font-size: 15px; }
button, spinbutton, spinbutton entry { background: rgba(255,255,255,0.10); color: #ffffff; border: none; box-shadow: none; text-shadow: none; }
button { border-radius: 10px; padding: 7px 10px; }
button:checked { background: rgba(249,226,175,0.35); }
switch { background: rgba(255,255,255,0.15); border: none; }
switch:checked { background: #a6e3a1; }
#start { background: #a6e3a1; } #start label { color: #14182c; font-weight: bold; }
#stop { background: #f38ba8; } #stop label { color: #14182c; font-weight: bold; }
"""))
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

win = Gtk.Window(); win.set_app_paintable(True)
win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "caffeine")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for edge, gap in ((GtkLayerShell.Edge.BOTTOM, 10), (GtkLayerShell.Edge.RIGHT, 10)):
    GtkLayerShell.set_anchor(win, edge, True); GtkLayerShell.set_margin(win, edge, gap)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.ON_DEMAND)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); panel.set_name("panel")
title = Gtk.Label(label=t("Caffeine"), xalign=0); title.set_name("title")
head = Gtk.Box(); head.pack_start(title, True, True, 0)
close = Gtk.Button(label="\u2715"); close.connect("clicked", lambda _b: Gtk.main_quit())
head.pack_end(close, False, False, 0); panel.add(head)
status = Gtk.Label(xalign=0); panel.add(status)
panel.add(Gtk.Label(label=t("Stay on for"), xalign=0))

saved = read()["MINUTES"]
choices = [("Until I stop it", 0), ("15 min", 15), ("30 min", 30), ("1 hour", 60), ("2 hours", 120), ("4 hours", 240), ("Custom", -1)]
known = [m for _, m in choices if m >= 0]
grid = Gtk.Grid(row_spacing=8, column_spacing=8, column_homogeneous=True)
buttons, first = {}, None
for i, (text, minutes) in enumerate(choices):
    text = t(text)
    b = Gtk.RadioButton.new_with_label_from_widget(first, text); first = first or b
    b.set_mode(False); buttons[minutes] = b
    if minutes == 0:
        grid.attach(b, 0, 0, 3, 1)
    else:
        grid.attach(b, (i - 1) % 3, 1 + (i - 1) // 3, 1, 1)
panel.add(grid)
spin = Gtk.SpinButton.new_with_range(1, 1440, 5)
spin.set_value(saved if saved not in known else 90)
custom = Gtk.Box(spacing=8); custom.add(spin); custom.add(Gtk.Label(label=t("minutes (custom)"))); panel.add(custom)
buttons[saved if saved in known else -1].set_active(True)
spin.connect("value-changed", lambda _w: buttons[-1].set_active(True))

row = Gtk.Box(spacing=12)
row.pack_start(Gtk.Label(label=t("Remember after restart"), xalign=0), True, True, 0)
switch = Gtk.Switch(); switch.set_active(read()["REMEMBER"] == 1)
switch.connect("notify::active", lambda w, _p: subprocess.run([SCRIPT, "remember", "1" if w.get_active() else "0"]))
row.pack_end(switch, False, False, 0); panel.add(row)

def start(_b):
    minutes = next(m for m, b in buttons.items() if b.get_active())
    if minutes == -1:
        spin.update(); minutes = spin.get_value_as_int()
    subprocess.run([SCRIPT, "on", str(minutes)]); update()

def stop(_b):
    subprocess.run([SCRIPT, "off"]); update()

actions = Gtk.Box(spacing=8, homogeneous=True)
on_button = Gtk.Button(label=t("Turn on")); on_button.set_name("start"); on_button.connect("clicked", start)
off_button = Gtk.Button(label=t("Turn off")); off_button.set_name("stop"); off_button.connect("clicked", stop)
actions.add(on_button); actions.add(off_button); panel.add(actions)

def update():
    s = read()
    if not running():
        status.set_text(t("Off"))
    elif s["END"]:
        left = max(0, s["END"] - int(time.time()))
        status.set_text(t("On, %d:%02d:%02d left") % (left // 3600, left % 3600 // 60, left % 60))
    else:
        status.set_text(t("On, until you turn it off"))
    on_button.set_label(t("Apply new time") if running() else t("Turn on"))
    return True

win.add(panel)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", Gtk.main_quit)
update(); GLib.timeout_add(1000, update)
win.show_all()
Gtk.main()
