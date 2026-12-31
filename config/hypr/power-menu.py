#!/usr/bin/env python3
"""Vertical power panel on the right edge. Arrows + Enter or click, Esc closes."""
from theme import themed
import math, subprocess
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GtkLayerShell
from i18n import t, time_language
time_language()

def power(cr):
    cr.arc(16, 17, 11, -math.pi / 2 + 0.6, 1.5 * math.pi - 0.6); cr.stroke()
    cr.move_to(16, 3); cr.line_to(16, 15); cr.stroke()

def moon(cr):
    cr.arc(15, 16, 12, 0.25 * math.pi, 1.65 * math.pi)
    cr.curve_to(14, 9, 15, 23, 15 + 12 * math.cos(0.25 * math.pi), 16 + 12 * math.sin(0.25 * math.pi))
    cr.stroke()

def restart(cr):
    cr.arc(16, 16, 11, -0.1 * math.pi, 1.6 * math.pi); cr.stroke()
    x, y = 16 + 11 * math.cos(1.6 * math.pi), 16 + 11 * math.sin(1.6 * math.pi)
    cr.move_to(x - 2, y - 5); cr.line_to(x + 3, y); cr.line_to(x - 3, y + 4); cr.stroke()

def logout(cr):
    cr.move_to(14, 5); cr.line_to(6, 5); cr.line_to(6, 27); cr.line_to(14, 27); cr.stroke()
    cr.move_to(13, 16); cr.line_to(27, 16); cr.stroke()
    cr.move_to(21, 10); cr.line_to(27, 16); cr.line_to(21, 22); cr.stroke()

def lock(cr):
    cr.rectangle(7, 14, 18, 14); cr.stroke()
    cr.move_to(11, 14); cr.line_to(11, 10); cr.arc(16, 10, 5, math.pi, 2 * math.pi); cr.line_to(21, 14); cr.stroke()

ITEMS = [
    ("Shut down", power, ["systemctl", "poweroff"]),
    ("Sleep", moon, ["systemctl", "suspend"]),
    ("Restart", restart, ["systemctl", "reboot"]),
    ("Log out", logout, ["hyprctl", "dispatch", "hl.dsp.exit()"]),
    ("Lock", lock, ["sh", "-c", "$HOME/.config/hypr/lock.sh"]),
]

def icon(shape):
    area = Gtk.DrawingArea()
    area.set_size_request(32, 32)
    area.set_halign(Gtk.Align.CENTER)

    def draw(_w, cr):
        cr.set_source_rgb(1, 1, 1)
        cr.set_line_width(2.2)
        cr.set_line_cap(1)
        cr.set_line_join(1)
        shape(cr)

    area.connect("draw", draw)
    return area

def run(_button, command):
    win.hide()
    subprocess.Popen(command, start_new_session=True)
    Gtk.main_quit()

css = Gtk.CssProvider()
css.load_from_data(themed(b"""
window { background: transparent; }
#panel { background: rgba(10,12,20,0.72); border: 1px solid rgba(255,255,255,0.14); border-radius: 24px; padding: 10px; }
button { background: transparent; border: none; box-shadow: none; outline: none; border-radius: 16px; padding: 14px 6px; min-width: 76px; }
button:hover, button:focus { background: rgba(255,255,255,0.16); }
label { color: rgba(255,255,255,0.8); font-family: "Noto Sans"; font-size: 11px; }
"""))
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

win = Gtk.Window()
win.set_app_paintable(True)
win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "power-menu")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
# anchored to the right edge only, so it is centred vertically
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.RIGHT, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.RIGHT, 12)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
panel.set_name("panel")
for name, shape, command in ITEMS:
    button = Gtk.Button()
    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    content.add(icon(shape))
    content.add(Gtk.Label(label=t(name)))
    button.add(content)
    button.connect("clicked", run, command)
    panel.add(button)
win.add(panel)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", Gtk.main_quit)
win.show_all()
win.set_focus(None)  # so a stray Enter can't shut the PC down
Gtk.main()
