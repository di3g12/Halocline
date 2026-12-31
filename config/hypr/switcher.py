#!/usr/bin/env python3
"""Super+Tab: list the open windows. Tab/arrows + Enter or click, Esc closes."""
import json, subprocess
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0"); gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, Pango, GtkLayerShell
from theme import themed

css = Gtk.CssProvider()
css.load_from_data(themed(b"""
window { background: transparent; }
#panel { background: rgba(10,12,20,0.82); border: 1px solid rgba(166,227,161,0.45); border-radius: 14px; padding: 12px; }
button { background: rgba(255,255,255,0.07); background-image: none; border: none; box-shadow: none; text-shadow: none; border-radius: 9px; padding: 9px 14px; }
label { color: #ffffff; font-family: "Noto Sans"; }
button:focus, button:hover { background: #a6e3a1; }
button:focus label, button:hover label { color: #14182c; }
"""))
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

out = subprocess.run(["hyprctl", "clients", "-j"], capture_output=True, text=True).stdout
windows = sorted((w for w in json.loads(out or "[]") if w.get("mapped", True)), key=lambda w: w.get("focusHistoryID", 0))
if not windows:
    raise SystemExit

def go(_b, address):
    win.hide()
    subprocess.run(["hyprctl", "dispatch", f'hl.dsp.focus({{ window = "address:{address}" }})'])
    Gtk.main_quit()

win = Gtk.Window(); win.set_app_paintable(True)
win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "switcher")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)
panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6); panel.set_name("panel")
buttons = []
for w in windows[:14]:
    text = Gtk.Label(label=f'{w.get("workspace", {}).get("id", "")}   {w.get("class", "")}  -  {w.get("title", "")}', xalign=0)
    text.set_ellipsize(Pango.EllipsizeMode.END); text.set_width_chars(56); text.set_max_width_chars(56)
    b = Gtk.Button(); b.add(text); b.connect("clicked", go, w["address"]); panel.add(b); buttons.append(b)
win.add(panel)
win.connect("key-press-event", lambda _w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
win.show_all()
buttons[1 if len(buttons) > 1 else 0].grab_focus()   # start on the previous window
Gtk.main()
