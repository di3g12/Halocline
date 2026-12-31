#!/usr/bin/env python3
"""Slanted-card wallpaper picker. Arrows/scroll move, Enter applies, Esc closes."""
import math, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import cairo
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib, GtkLayerShell
import theme
from i18n import t

try:
    DIR = Path(next(l for l in (Path.home() / ".config/halocline/paths.sh").read_text().splitlines()
                    if l.startswith("WALLPAPERS=")).split('"')[1])
except (OSError, StopIteration):
    DIR = Path.home() / "Pictures" / "Wallpapers"
CONF = Path.home() / ".config" / "hypr" / "hyprpaper.conf"
SKEW = -0.35
ACCENT = theme.rgb("accent")

files = sorted((p for p in DIR.glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")),
               key=lambda p: p.name.lower())

def current_index():
    try:
        for line in CONF.read_text().splitlines():
            if line.strip().startswith("path"):
                name = Path(line.split("=", 1)[1].strip()).name
                return next(i for i, p in enumerate(files) if p.name == name)
    except (OSError, StopIteration):
        pass
    return 0

class Picker:
    def __init__(self):
        self.target = current_index()
        self.pos = float(self.target)
        self.fade = 0.0
        self.thumbs, self.hits = {}, []
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.scale = 1.0

    # images load in the background, so they never freeze the animation
    def thumb(self, i):
        if i not in self.thumbs:
            self.thumbs[i] = None
            self.pool.submit(self.load, i)
        return self.thumbs[i]

    def load(self, i):
        try:
            result = self.prepare(files[i])
        except Exception:
            result = False
        GLib.idle_add(self.loaded, i, result)

    def loaded(self, i, result):
        self.thumbs[i] = result
        self.area.queue_draw()
        return False

    def prepare(self, path):
        s = self.scale
        box_w, box_h = math.ceil((600 + abs(SKEW) * 450) * s), math.ceil(450 * s)
        _fmt, width, height = GdkPixbuf.Pixbuf.get_file_info(str(path))
        ratio = max(box_w / width, box_h / height)
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(
            str(path), math.ceil(width * ratio), math.ceil(height * ratio), False)
        zoom = max(box_w / pix.get_width(), box_h / pix.get_height())
        pix = pix.scale_simple(math.ceil(pix.get_width() * zoom), math.ceil(pix.get_height() * zoom),
                               GdkPixbuf.InterpType.BILINEAR)
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, box_w, box_h)
        cr = cairo.Context(surf)
        Gdk.cairo_set_source_pixbuf(cr, pix, (box_w - pix.get_width()) // 2, (box_h - pix.get_height()) // 2)
        cr.paint()
        return surf

    def size(self, d, s):
        a = abs(d)
        near = max(0.0, 1.0 - a)  # 1 = selected, 0 = a side card
        side_h = 420 * max(0.62, 0.9 ** max(0.0, a - 1))
        return (192 + (600 - 192) * near) * s, (side_h + (450 - side_h) * near) * s

    def draw(self, cr, width, height):
        s = self.scale
        cr.set_operator(cairo.OPERATOR_SOURCE)
        cr.set_source_rgba(0, 0, 0, 0.45 * self.fade)
        cr.paint()
        cr.set_operator(cairo.OPERATOR_OVER)
        self.hits = []
        if not files:
            self.text(cr, t("No images in") + f" {DIR}", width / 2, height / 2, 22 * s)
            return

        lo, hi = max(0, int(self.pos) - 9), min(len(files), int(self.pos) + 11)
        sizes = {i: self.size(i - self.pos, s) for i in range(lo, hi)}
        centres, x, gap = {}, 0.0, 6 * s
        for i in range(lo, hi):
            centres[i] = x + sizes[i][0] / 2
            x += sizes[i][0] + gap
        a = max(lo, min(hi - 1, math.floor(self.pos)))
        b = min(hi - 1, a + 1)
        middle = centres[a] + (centres[b] - centres[a]) * (self.pos - a)
        cy = height / 2 + (1 - self.fade) * 40 * s

        for i in range(lo, hi):
            w, h = sizes[i]
            cx = width / 2 + centres[i] - middle
            lean = abs(SKEW) * h / 2
            if cx + w / 2 + lean < 0 or cx - w / 2 - lean > width:
                continue
            top, bottom = cy - h / 2, cy + h / 2
            corners = [(cx - w / 2 + lean, top), (cx + w / 2 + lean, top),
                       (cx + w / 2 - lean, bottom), (cx - w / 2 - lean, bottom)]
            self.hits.append((i, cx, cy, w, h))
            self.path(cr, corners)
            cr.save()
            cr.clip_preserve()
            cr.set_source_rgba(0.12, 0.15, 0.28, self.fade)
            cr.paint()
            surf = self.thumb(i)
            if surf:  # plain copy, no resizing while animating
                cr.set_source_surface(surf, round(cx - surf.get_width() / 2), round(cy - surf.get_height() / 2))
                cr.paint_with_alpha(self.fade)
            cr.restore()
            near = max(0.0, 1.0 - abs(i - self.pos))
            self.path(cr, corners)
            colour = [1 + (c - 1) * near for c in ACCENT]
            cr.set_source_rgba(*colour, (0.25 + 0.75 * near) * self.fade)
            cr.set_line_width((1.5 + 2.5 * near) * s)
            cr.stroke()

        self.text(cr, files[self.target].stem, width / 2, cy + 275 * s, 18 * s)

    @staticmethod
    def path(cr, pts):
        cr.new_path()
        for x, y in pts:
            cr.line_to(x, y)
        cr.close_path()

    def text(self, cr, label, x, y, size):
        cr.select_font_face("Hack", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(size)
        ext = cr.text_extents(label)
        cr.set_source_rgba(1, 1, 1, self.fade)
        cr.move_to(x - ext.width / 2, y)
        cr.show_text(label)

    def move(self, step):
        if files:
            self.target = max(0, min(len(files) - 1, self.target + step))

    def apply(self):
        CONF.write_text("splash = false\n\nwallpaper {\n    monitor =\n"
                        f"    path = {files[self.target]}\n    fit_mode = cover\n}}\n")
        subprocess.run(["python3", theme.__file__, str(files[self.target])])
        subprocess.run("pkill -x hyprpaper; while pgrep -x hyprpaper >/dev/null; do sleep 0.1; done; "
                       "setsid -f hyprpaper >/dev/null 2>&1", shell=True)
        Gtk.main_quit()

    def tick(self, widget, clock):
        now = clock.get_frame_time() / 1e6
        dt, self.last = min(0.05, now - getattr(self, "last", now)), now
        moved = abs(self.target - self.pos) > 0.001 or self.fade < 1
        self.pos += (self.target - self.pos) * (1 - math.exp(-14 * dt))
        self.fade = min(1.0, self.fade + dt * 6)
        if moved:
            widget.queue_draw()
        return True

    def key(self, _w, event):
        k = event.keyval
        if k == Gdk.KEY_Escape:
            Gtk.main_quit()
        elif k in (Gdk.KEY_Left, Gdk.KEY_a):
            self.move(-1)
        elif k in (Gdk.KEY_Right, Gdk.KEY_d):
            self.move(1)
        elif k in (Gdk.KEY_Return, Gdk.KEY_KP_Enter, Gdk.KEY_space) and files:
            self.apply()

    def scroll(self, _w, event):
        if event.direction in (Gdk.ScrollDirection.UP, Gdk.ScrollDirection.LEFT):
            self.move(-1)
        elif event.direction in (Gdk.ScrollDirection.DOWN, Gdk.ScrollDirection.RIGHT):
            self.move(1)
        elif event.direction == Gdk.ScrollDirection.SMOOTH:  # touchpad
            self.swipe = getattr(self, "swipe", 0.0) + event.delta_x + event.delta_y
            if abs(self.swipe) >= 1:
                self.move(1 if self.swipe > 0 else -1)
                self.swipe = 0.0

    def click(self, _w, event):
        if event.type != Gdk.EventType.BUTTON_PRESS or event.button != 1:
            return
        for i, cx, cy, w, h in self.hits:
            if abs(event.y - cy) <= h / 2 and abs(event.x - (cx + SKEW * (event.y - cy))) <= w / 2:
                if i == self.target:
                    self.apply()
                else:
                    self.target = i
                return
        Gtk.main_quit()

    def run(self):
        win = Gtk.Window()
        win.set_app_paintable(True)
        win.set_visual(win.get_screen().get_rgba_visual())
        GtkLayerShell.init_for_window(win)
        GtkLayerShell.set_namespace(win, "wallpaper-picker")
        GtkLayerShell.set_layer(win, GtkLayerShell.Layer.OVERLAY)
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        geo = monitor.get_geometry()
        self.scale = min(geo.height / 1080, geo.width / 1920)
        for edge in (GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
            GtkLayerShell.set_anchor(win, edge, True)
        GtkLayerShell.set_exclusive_zone(win, -1)
        GtkLayerShell.set_keyboard_mode(win, GtkLayerShell.KeyboardMode.EXCLUSIVE)
        self.area = Gtk.DrawingArea()
        self.area.set_size_request(-1, round(600 * self.scale))
        self.area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.SCROLL_MASK
                             | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        self.area.connect("draw", lambda w, cr: self.draw(cr, w.get_allocated_width(), w.get_allocated_height()))
        self.area.connect("button-press-event", self.click)
        self.area.connect("scroll-event", self.scroll)
        self.area.add_tick_callback(self.tick)
        win.connect("key-press-event", self.key)
        win.add(self.area)
        win.show_all()
        Gtk.main()

if __name__ == "__main__":
    Picker().run()
