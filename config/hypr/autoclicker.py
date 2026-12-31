#!/usr/bin/env python3
"""Settings window for the autoclicker."""
from theme import themed, rgb
import math, re, subprocess
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0"); gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GtkLayerShell
from i18n import t, time_language
time_language()

DIR = Path.home() / ".config" / "hypr"
KEYS = ["F6", "F7", "F8", "F9", "F10", "SUPER + A"]
conf = {"BUTTON": "left", "CPS": "10"}
try:
    conf.update(re.findall(r"^(\w+)=(\w+)$", (DIR / "autoclicker.conf").read_text(), re.M))
except OSError:
    pass
try:
    key = (DIR / "autoclicker.key").read_text().strip()
except OSError:
    key = "F6"

def save():
    (DIR / "autoclicker.conf").write_text(f"BUTTON={conf['BUTTON']}\nCPS={conf['CPS']}\n")

def mouse_icon(which):
    area = Gtk.DrawingArea(); area.set_size_request(36, 48)
    def draw(_w, cr):
        def body():
            cr.new_sub_path()
            cr.arc(18, 17, 13, math.pi, 2 * math.pi); cr.arc(18, 32, 13, 0, math.pi); cr.close_path()
        cr.save(); body(); cr.clip()
        cr.set_source_rgb(*rgb("accent"))
        x, w = {"left": (5, 9), "middle": (14, 8), "right": (22, 9)}[which]
        cr.rectangle(x, 4, w, 18); cr.fill(); cr.restore()
        cr.set_source_rgb(1, 1, 1); cr.set_line_width(2)
        body(); cr.stroke()
        for x in (14, 22):
            cr.move_to(x, 4.5); cr.line_to(x, 22); cr.stroke()
        cr.move_to(5, 22); cr.line_to(31, 22); cr.stroke()
    area.connect("draw", draw)
    return area

css = Gtk.CssProvider()
css.load_from_data(themed(b"""
window { background: transparent; }
#panel { background: rgba(10,12,20,0.95); border: 1px solid rgba(255,255,255,0.18); border-radius: 18px; padding: 16px; }
label { color: #ffffff; font-family: "Noto Sans"; }
button, combobox button, spinbutton, spinbutton entry { background: rgba(255,255,255,0.10); color: #ffffff; border: none; box-shadow: none; text-shadow: none; }
button { border-radius: 10px; padding: 8px 10px; }
button:checked { background: rgba(166,227,161,0.28); }
#start { background: #a6e3a1; } #start label { color: #14182c; font-weight: bold; }
#stop { background: #f38ba8; } #stop label { color: #14182c; font-weight: bold; }
"""))
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

win = Gtk.Window(); win.set_app_paintable(True)
win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "autoclicker")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for edge, gap in ((GtkLayerShell.Edge.TOP, 6), (GtkLayerShell.Edge.RIGHT, 180)):
    GtkLayerShell.set_anchor(win, edge, True); GtkLayerShell.set_margin(win, edge, gap)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.ON_DEMAND)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10); panel.set_name("panel")
panel.add(Gtk.Label(label=t("Mouse button"), xalign=0))
row = Gtk.Box(spacing=8, homogeneous=True); first = None
for which in ("left", "middle", "right"):
    b = Gtk.RadioButton.new_from_widget(first); first = first or b
    b.set_mode(False)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
    icon = mouse_icon(which); icon.set_halign(Gtk.Align.CENTER)
    box.add(icon); box.add(Gtk.Label(label=t(which.title()))); b.add(box)
    b.set_active(conf["BUTTON"] == which)
    b.connect("toggled", lambda w, n=which: w.get_active() and (conf.update(BUTTON=n), save()))
    row.add(b)
panel.add(row)

panel.add(Gtk.Label(label=t("Clicks per second"), xalign=0))
spin = Gtk.SpinButton.new_with_range(1, 50, 1); spin.set_value(int(conf["CPS"]))
spin.connect("value-changed", lambda w: (conf.update(CPS=str(w.get_value_as_int())), save()))
panel.add(spin)

panel.add(Gtk.Label(label=t("Start / stop key"), xalign=0))
combo = Gtk.ComboBoxText()
for k in KEYS:
    combo.append_text(k)
combo.set_active(KEYS.index(key) if key in KEYS else 0)
def change_key(w):
    (DIR / "autoclicker.key").write_text(w.get_active_text() + "\n")
    subprocess.run(["hyprctl", "reload"], stdout=subprocess.DEVNULL)
combo.connect("changed", change_key)
panel.add(combo)

def act(*args):
    win.hide()     # so the clicks don't land on this window
    subprocess.run([str(DIR / "autoclicker.sh"), *args])
    Gtk.main_quit()
row = Gtk.Box(spacing=8, homogeneous=True)
for name, text, args in (("start", "Start (3 s)", ("start", "3")), ("stop", "Stop", ("stop",))):
    b = Gtk.Button(label=t(text)); b.set_name(name)
    b.connect("clicked", lambda _b, a=args: act(*a))
    row.add(b)
panel.add(row)
win.add(panel)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", Gtk.main_quit)
win.show_all()
Gtk.main()
