#!/usr/bin/env python3
"""Frozen-screen colour picker. Scroll = zoom, arrows = 1 pixel, click/Enter = copy, Esc = cancel."""
import os, subprocess, sys, tempfile, time
import cairo, gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1"); gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, GtkLayerShell
from i18n import t, time_language
time_language()

def grab():
    """Screenshot with blur and transparency switched off."""
    flag = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "hypr-shot")
    path = os.path.join(tempfile.mkdtemp(), "screen.png")
    try:
        open(flag, "w").close()
        subprocess.run(["hyprctl", "reload"], stdout=subprocess.DEVNULL)
        time.sleep(0.4)
        subprocess.run(["grim", path], check=True)
    finally:
        if os.path.exists(flag):
            os.remove(flag)
            subprocess.run(["hyprctl", "reload"], stdout=subprocess.DEVNULL)
    pix = GdkPixbuf.Pixbuf.new_from_file(path)
    os.remove(path); os.rmdir(os.path.dirname(path))
    return pix

class Picker:
    def __init__(self, pix):
        self.pix = pix
        self.surf = Gdk.cairo_surface_create_from_pixbuf(pix, 1, None)
        self.zoom, self.ox, self.oy = 1.0, 0.0, 0.0   # ox, oy: image pixel at window's top-left
        self.mx, self.my = 0.0, 0.0                   # cursor, window coordinates
        self.W, self.H = pix.get_width(), pix.get_height()
        self.nudge = [0, 0]

    def base(self):                                   # window units per image pixel at zoom 1
        return self.W / self.pix.get_width()

    def pixel(self):
        s = self.base() * self.zoom
        x = int(self.ox + self.mx / s) + self.nudge[0]
        y = int(self.oy + self.my / s) + self.nudge[1]
        return (max(0, min(self.pix.get_width() - 1, x)), max(0, min(self.pix.get_height() - 1, y)))

    def colour(self):
        x, y = self.pixel()
        i = y * self.pix.get_rowstride() + x * self.pix.get_n_channels()
        r, g, b = self.pix.get_pixels()[i:i + 3]
        return r, g, b

    def draw(self, widget, cr):
        self.W, self.H = widget.get_allocated_width(), widget.get_allocated_height()
        s = self.base() * self.zoom
        cr.save()
        cr.scale(s, s)
        cr.set_source_surface(self.surf, -self.ox, -self.oy)
        cr.get_source().set_filter(cairo.FILTER_NEAREST)
        cr.paint()
        cr.restore()
        self.loupe(cr)

    def loupe(self, cr):
        cells, size = 11, 14
        side = cells * size
        lx = self.mx + 28 if self.mx + 28 + side < self.W else self.mx - 28 - side
        ly = self.my + 28 if self.my + 28 + side + 34 < self.H else self.my - 28 - side - 34
        x, y = self.pixel()
        cr.set_source_rgb(0.05, 0.06, 0.1); cr.rectangle(lx - 4, ly - 4, side + 8, side + 42); cr.fill()
        cr.save()
        cr.rectangle(lx, ly, side, side); cr.clip()
        cr.translate(lx, ly); cr.scale(size, size)
        cr.set_source_surface(self.surf, -(x - cells // 2), -(y - cells // 2))
        cr.get_source().set_filter(cairo.FILTER_NEAREST)
        cr.paint()
        cr.restore()
        mid = lx + (cells // 2) * size, ly + (cells // 2) * size
        for width, shade in ((3, 0), (1, 1)):
            cr.set_source_rgb(shade, shade, shade); cr.set_line_width(width)
            cr.rectangle(mid[0], mid[1], size, size); cr.stroke()
        r, g, b = self.colour()
        cr.set_source_rgb(r / 255, g / 255, b / 255); cr.rectangle(lx, ly + side + 8, 24, 24); cr.fill()
        cr.set_source_rgb(1, 1, 1)
        cr.select_font_face("Hack", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(15)
        cr.move_to(lx + 34, ly + side + 25); cr.show_text("#%02X%02X%02X" % (r, g, b))

    def move(self, w, e):
        self.mx, self.my = e.x, e.y
        self.nudge = [0, 0]
        w.queue_draw()

    def scroll(self, w, e):
        step = {Gdk.ScrollDirection.UP: 1, Gdk.ScrollDirection.DOWN: -1}.get(e.direction, 0)
        if e.direction == Gdk.ScrollDirection.SMOOTH:
            step = -e.delta_y
        if not step:
            return
        old = self.base() * self.zoom
        px, py = self.ox + e.x / old, self.oy + e.y / old      # keep this pixel under the cursor
        self.zoom = max(1.0, min(32.0, self.zoom * 1.25 ** step))
        new = self.base() * self.zoom
        self.ox = max(0, min(self.pix.get_width() - self.W / new, px - e.x / new))
        self.oy = max(0, min(self.pix.get_height() - self.H / new, py - e.y / new))
        w.queue_draw()

    def pick(self):
        code = "#%02X%02X%02X" % self.colour()
        self.win.hide()
        subprocess.run(["wl-copy", code])
        subprocess.run(["notify-send", "-i", "color-select-symbolic", t("Colour copied"), f"<span color='{code}'>\u25a0</span>  {code}"])
        Gtk.main_quit()

    def key(self, _w, e):
        moves = {Gdk.KEY_Left: (-1, 0), Gdk.KEY_Right: (1, 0), Gdk.KEY_Up: (0, -1), Gdk.KEY_Down: (0, 1)}
        if e.keyval == Gdk.KEY_Escape:
            Gtk.main_quit()
        elif e.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self.pick()
        elif e.keyval in moves:
            self.nudge = [a + b for a, b in zip(self.nudge, moves[e.keyval])]
            self.area.queue_draw()

    def run(self):
        self.win = win = Gtk.Window()
        GtkLayerShell.init_for_window(win)
        GtkLayerShell.set_namespace(win, "color-picker")
        GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
        for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
            GtkLayerShell.set_anchor(win, edge, True)
        GtkLayerShell.set_exclusive_zone(win, -1)
        GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)
        self.area = area = Gtk.DrawingArea()
        area.add_events(Gdk.EventMask.POINTER_MOTION_MASK | Gdk.EventMask.BUTTON_PRESS_MASK |
                        Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK | Gdk.EventMask.ENTER_NOTIFY_MASK)
        area.connect("draw", self.draw)
        area.connect("motion-notify-event", self.move)
        area.connect("enter-notify-event", self.move)
        area.connect("scroll-event", self.scroll)
        area.connect("button-press-event", lambda _w, e: self.pick() if e.button == 1 else Gtk.main_quit())
        win.connect("key-press-event", self.key)
        win.add(area)
        win.show_all()
        area.get_window().set_cursor(Gdk.Cursor.new_from_name(win.get_display(), "crosshair"))
        Gtk.main()

if __name__ == "__main__":
    if subprocess.run(["pgrep", "-fc", "color-picker\\.py"], capture_output=True, text=True).stdout.strip() in ("", "0", "1"):
        Picker(grab()).run()
