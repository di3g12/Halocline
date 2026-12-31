#!/usr/bin/env python3
"""Clipboard history panel. Click a card to paste it, x removes one, Esc closes."""
from theme import themed
import json, os, re, subprocess
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1"); gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, Pango, GtkLayerShell
from i18n import t, time_language
time_language()

HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")

def kind(text):
    t = text.strip()
    if t.startswith("[[ binary data"):
        return "Image"
    if HEX.match(t):
        return "Color"
    if re.match(r"^(https?://|www\.)\S+$", t):
        return "Link"
    if re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", t):
        return "Email"
    if re.match(r"^(~|/)[^\s]*/[^\n]*$", t):
        return "Path"
    return "Text"

def history():
    out = subprocess.run(["cliphist", "list"], capture_output=True).stdout.decode("utf-8", "replace")
    return [line for line in out.split("\n") if "\t" in line][:60]

def decode(line):
    return subprocess.run(["cliphist", "decode"], input=line.encode(), capture_output=True).stdout

def terminal_focused():
    try:
        out = subprocess.run(["hyprctl", "activewindow", "-j"], capture_output=True, text=True).stdout
        return json.loads(out).get("class", "").lower() in ("kitty", "alacritty")
    except (ValueError, OSError):
        return False

def paste(line):
    in_terminal = terminal_focused()
    subprocess.run(["wl-copy"], input=decode(line))
    win.hide()
    keys = "-M ctrl -M shift -k v -m shift -m ctrl" if in_terminal else "-M ctrl -k v -m ctrl"
    # wait for the panel to close, so the keys reach your window
    subprocess.Popen(f"sleep 0.25; wtype {keys}", shell=True, start_new_session=True)
    Gtk.main_quit()

def style(widget, css):
    provider = Gtk.CssProvider()
    provider.load_from_data(css.encode())
    widget.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)

def label(text, name, lines=1):
    l = Gtk.Label(label=text, xalign=0, yalign=0)
    l.set_name(name)
    l.set_line_wrap(True); l.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    l.set_lines(lines); l.set_ellipsize(Pango.EllipsizeMode.END)
    l.set_width_chars(20); l.set_max_width_chars(20)
    return l

def card(line):
    text = line.split("\t", 1)[1]
    k = kind(text)
    button = Gtk.Button(); button.set_size_request(196, 118)
    button.get_style_context().add_class("card")
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
    head = label(t(k), "kind"); box.add(head)
    body = None
    if k == "Image":
        try:
            loader = GdkPixbuf.PixbufLoader(); loader.write(decode(line)); loader.close()
            pix = loader.get_pixbuf()
            zoom = min(170 / pix.get_width(), 74 / pix.get_height(), 1)
            pix = pix.scale_simple(max(1, int(pix.get_width() * zoom)), max(1, int(pix.get_height() * zoom)),
                                   GdkPixbuf.InterpType.BILINEAR)
            body = Gtk.Image.new_from_pixbuf(pix)
        except Exception:
            body = label(t("(picture)"), "body")
    elif k == "Color":
        code = text.strip().lstrip("#")
        if len(code) == 3:
            code = "".join(c * 2 for c in code)
        r, g, b = (int(code[i:i + 2], 16) for i in (0, 2, 4))
        ink = "#000000" if 0.299 * r + 0.587 * g + 0.114 * b > 140 else "#ffffff"
        style(button, f"button {{ background: #{code[:6]}; }}")
        body = label(text.strip().upper(), "hex")
        for l in (head, body):
            style(l, f"label {{ color: {ink}; }}")
    else:
        body = label(text.strip()[:200], "link" if k == "Link" else "body", 4)
    box.add(body)
    button.add(box)
    button.connect("clicked", lambda _b: paste(line))

    overlay = Gtk.Overlay(); overlay.add(button)
    close = Gtk.Button(label="\u00d7"); close.set_name("close")
    close.set_halign(Gtk.Align.END); close.set_valign(Gtk.Align.START)
    def remove(_b):
        subprocess.run(["cliphist", "delete"], input=(line + "\n").encode())
        fill()
    close.connect("clicked", remove)
    overlay.add_overlay(close)
    return overlay

def fill():
    for child in grid.get_children():
        grid.remove(child)
    items = history()
    for i, line in enumerate(items):
        grid.attach(card(line), i % 3, i // 3, 1, 1)
    if not items:
        grid.attach(label(t("Nothing copied yet"), "body"), 0, 0, 3, 1)
    grid.show_all()

def wipe(_b):
    subprocess.run(["cliphist", "wipe"])
    fill()

PAUSE = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "clipboard-paused")

def pause_text():
    return t("Resume") if os.path.exists(PAUSE) else t("Pause")

def toggle_pause(b):
    if os.path.exists(PAUSE):
        os.remove(PAUSE)
    else:
        open(PAUSE, "w").close()
    b.set_label(pause_text())

css = Gtk.CssProvider()
css.load_from_data(themed(b"""
window { background: transparent; }
#panel { background: rgba(10,12,20,0.95); border: 1px solid rgba(255,255,255,0.18); border-radius: 16px; padding: 14px; }
scrolledwindow, viewport { background: transparent; border: none; }
button { border: none; box-shadow: none; text-shadow: none; background-image: none; }
button.card { background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.10); border-radius: 12px; padding: 10px; }
button.card:hover, button.card:focus { border-color: #ffffff; }
label { color: #ffffff; font-family: "Noto Sans"; font-size: 12px; }
#kind { font-weight: bold; opacity: 0.75; font-size: 11px; }
#title { font-weight: bold; font-size: 15px; }
#link { color: #89b4fa; }
#hex { font-family: "Hack"; font-weight: bold; font-size: 17px; }
#close { background: rgba(0,0,0,0.45); color: #ffffff; border-radius: 9px; padding: 0 6px; min-height: 18px; min-width: 6px; margin: 5px; }
#wipe { background: rgba(243,139,168,0.85); border-radius: 10px; padding: 4px 12px; }
#pause { background: rgba(255,255,255,0.14); border-radius: 10px; padding: 4px 12px; }
#wipe label { color: #14182c; font-weight: bold; }
"""))
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

win = Gtk.Window(); win.set_app_paintable(True)
win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
GtkLayerShell.init_for_window(win)
GtkLayerShell.set_namespace(win, "clipboard")
GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
for edge, gap in ((GtkLayerShell.Edge.TOP, 6), (GtkLayerShell.Edge.RIGHT, 10)):
    GtkLayerShell.set_anchor(win, edge, True); GtkLayerShell.set_margin(win, edge, gap)
GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.ON_DEMAND)

panel = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12); panel.set_name("panel")
top = Gtk.Box()
top.pack_start(label(t("Clipboard"), "title"), False, False, 0)
clear = Gtk.Button(label=t("Delete all")); clear.set_name("wipe"); clear.connect("clicked", wipe)
top.pack_end(clear, False, False, 0)
pause = Gtk.Button(label=pause_text()); pause.set_name("pause"); pause.connect("clicked", toggle_pause)
top.pack_end(pause, False, False, 8)
panel.add(top)
grid = Gtk.Grid(row_spacing=10, column_spacing=10, column_homogeneous=True)
grid.set_valign(Gtk.Align.START)
scroll = Gtk.ScrolledWindow(); scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
scroll.set_size_request(632, 420); scroll.add(grid)
panel.add(scroll)
win.add(panel)
win.connect("key-press-event", lambda w, e: Gtk.main_quit() if e.keyval == Gdk.KEY_Escape else False)
win.connect("destroy", Gtk.main_quit)
fill()
seen = history()
def refresh():
    global seen
    now = history()
    if now != seen:   # redraw only when something changed
        seen = now
        fill()
    return True
GLib.timeout_add(400, refresh)
win.show_all()
win.set_focus(None)
Gtk.main()
