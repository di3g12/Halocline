"""Shared bits for launcher.py and syspanel.py."""
import os, subprocess
from theme import themed
from i18n import t, app_language, time_language
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, GtkLayerShell
time_language()

USER = os.environ.get("USER", "user")

def out(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=4).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""

def spawn(*cmd):
    try:
        subprocess.Popen(cmd, start_new_session=True)
    except OSError:
        pass

def box(*children, v=False, gap=8, cls=None):
    b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if v else Gtk.Orientation.HORIZONTAL, spacing=gap)
    for c in children:
        b.pack_start(c, False, False, 0)
    if cls:
        b.get_style_context().add_class(cls)
    return b

def label(text, cls=None, width=40):
    l = Gtk.Label(label=text, xalign=0)
    l.set_ellipsize(3)
    l.set_max_width_chars(width)
    if cls:
        l.get_style_context().add_class(cls)
    return l

def button(child, action, cls=None):
    b = Gtk.Button()
    b.add(label(child) if isinstance(child, str) else child)
    b.connect("clicked", lambda _b: action())
    if cls:
        b.get_style_context().add_class(cls)
    return b

def scroller(child, w, h):
    s = Gtk.ScrolledWindow()
    s.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    s.set_size_request(w, h)
    s.add(child)
    return s

def avatar(size):
    for p in (os.path.expanduser("~/.face"), "/var/lib/AccountsService/icons/" + USER):
        try:
            return Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_scale(p, size, size, False))
        except GLib.Error:
            pass
    return Gtk.Image.new_from_icon_name("avatar-default", Gtk.IconSize.DND)

CSS = b"""
window { background: rgba(10,12,20,0.80); border: 1px solid rgba(166,227,161,0.35); border-radius: 22px; }
* { font-family: Hack, "Symbols Nerd Font"; font-size: 12px; color: #ffffff; text-shadow: none; }
button { background: rgba(255,255,255,0.08); border: none; box-shadow: none; outline: none; border-radius: 15px; padding: 6px 14px; }
button:hover, button:focus { background: rgba(166,227,161,0.25); }
.on, .on label { background: #a6e3a1; color: #14182c; }
list, row, scrolledwindow, viewport { background: transparent; border: none; }
row { padding: 8px 10px; border-radius: 14px; }
row:selected { background: rgba(166,227,161,0.22); }
entry { background: rgba(255,255,255,0.08); border: 1px solid transparent; border-radius: 15px; box-shadow: none; padding: 7px 14px; }
entry:focus { border-color: #a6e3a1; }
.card { background: rgba(255,255,255,0.06); border-radius: 16px; padding: 14px; }
.card.flash { background: rgba(166,227,161,0.22); box-shadow: 0 0 0 2px #a6e3a1 inset; }
switch { background: rgba(255,255,255,0.15); border: 2px solid transparent; border-radius: 12px; }
switch:checked { background: #a6e3a1; }
switch:focus { border-color: #ffffff; }
switch slider { background: #ffffff; border: none; box-shadow: none; border-radius: 10px; min-width: 20px; min-height: 20px; }
switch image { color: transparent; }
.side { background: rgba(255,255,255,0.05); border-radius: 18px; padding: 6px; }
.side button { background: transparent; min-width: 20px; padding: 9px; }
.side button.on { background: #a6e3a1; }
.side button label { font-size: 16px; }
.dim { color: rgba(255,255,255,0.55); }
.head { font-weight: bold; font-size: 14px; }
.big { font-size: 38px; font-weight: bold; color: #a6e3a1; }
.value { font-size: 20px; font-weight: bold; color: #a6e3a1; }
scale trough { background: rgba(255,255,255,0.12); border: none; border-radius: 8px; min-height: 8px; }
scale highlight { background: #a6e3a1; border-radius: 8px; }
scale slider { background: #ffffff; border: none; box-shadow: none; border-radius: 10px; min-width: 16px; min-height: 16px; margin: -5px; }
spinbutton, spinbutton entry { background: rgba(255,255,255,0.08); border: none; box-shadow: none; border-radius: 10px; }
spinbutton entry { background: transparent; padding: 4px 8px; }
spinbutton button { border-radius: 8px; padding: 2px 6px; }
calendar { background: transparent; border: none; padding: 4px; }
calendar:selected { background: #a6e3a1; color: #14182c; border-radius: 8px; }
"""

def window(namespace):
    css = Gtk.CssProvider()
    css.load_from_data(themed(CSS))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, 600)
    win = Gtk.Window()
    win.set_app_paintable(False)
    win.set_visual(win.get_screen().get_rgba_visual())
    GtkLayerShell.init_for_window(win)
    GtkLayerShell.set_namespace(win, namespace)
    GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
    GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)
    win.connect("key-press-event", lambda _w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
    win.connect("destroy", Gtk.main_quit)
    return win
