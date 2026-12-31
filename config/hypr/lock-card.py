#!/usr/bin/env python3
"""Draws the lock screen's music card.  once | watch PID | face FILE"""
import hashlib, math, os, subprocess, sys, time, urllib.request
import cairo, gi
gi.require_version("Gdk", "3.0"); gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf

RUN = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "halocline-lock")
W, H = 500, 140

def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -1), (x + w - r, y + h - r, 0), (x + r, y + h - r, 1), (x + r, y + r, 2)):
        cr.arc(cx, cy, r, a * math.pi / 2, (a + 1) * math.pi / 2)
    cr.close_path()

def text(cr, s, x, y, size, alpha=1.0, bold=False, width=None, align=0.5):
    cr.select_font_face("Noto Sans", cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)
    if width and cr.text_extents(s).x_advance > width:
        while s and cr.text_extents(s + "…").x_advance > width:
            s = s[:-1]
        s += "…"
    cr.set_source_rgba(1, 1, 1, alpha)
    cr.move_to(x - cr.text_extents(s).x_advance * align, y)
    cr.show_text(s)

def player():
    fmt = "\x1f".join("{{%s}}" % k for k in
                      ("title", "artist", "mpris:artUrl", "position", "mpris:length", "status", "playerName"))
    r = subprocess.run(["playerctl", "metadata", "-f", fmt], capture_output=True, text=True, timeout=2)
    p = r.stdout.rstrip("\n").split("\x1f")
    return p if r.returncode == 0 and len(p) == 7 and p[0] else None

def artwork(url, download):
    if url.startswith("file://"):
        return urllib.request.url2pathname(url[7:])
    if not url.startswith(("https://", "http://")):
        return None
    path = os.path.join(RUN, "art-" + hashlib.md5(url.encode()).hexdigest())
    if not os.path.exists(path) and download:
        try:
            data = urllib.request.urlopen(url, timeout=3).read(5_000_000)
            with open(path, "wb") as f:
                f.write(data)
        except Exception:
            return None
    return path if os.path.exists(path) else None

def clock(us):
    s = int(float(us or 0) / 1e6)
    return "%d:%02d" % (s // 60, s % 60)

def draw(info, download):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if not info:           # nothing playing: a fully transparent picture
        return surf
    title, artist, url, pos, length, status, name = info
    cr = cairo.Context(surf)
    rounded(cr, 0, 0, W, H, 14); cr.set_source_rgba(0.55, 0.58, 0.68, 0.22); cr.fill()

    rounded(cr, 20, 18, 104, 104, 9)
    cr.save(); cr.clip_preserve(); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill_preserve()
    try:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(artwork(url, download), -1, 104, True)
        Gdk.cairo_set_source_pixbuf(cr, pix, 72 - pix.get_width() / 2, 18)
        cr.paint()
    except Exception:
        text(cr, "♪", 72, 84, 40, 0.8)
    cr.restore()
    rounded(cr, 20, 18, 104, 104, 9); cr.set_source_rgba(1, 1, 1, 0.65); cr.set_line_width(2.5); cr.stroke()

    mid = 305
    text(cr, title, mid, 35, 18, bold=True, width=330)
    text(cr, artist, mid, 57, 13, 0.75, width=330)
    text(cr, clock(pos), 163, 81, 11, 0.75, align=1.0)
    text(cr, clock(length), 448, 81, 11, 0.75, align=0.0)
    done = min(1.0, float(pos or 0) / float(length)) if float(length or 0) > 0 else 0
    x0, x1, y = 170, 440, 77
    cr.set_line_width(2); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for end, alpha in ((x1, 0.25), (x0 + (x1 - x0) * done, 0.8)):
        cr.set_source_rgba(1, 1, 1, alpha); cr.move_to(x0, y); cr.line_to(end, y); cr.stroke()
    cr.new_sub_path(); cr.arc(x0 + (x1 - x0) * done, y, 6, 0, 2 * math.pi); cr.set_line_width(1.5); cr.stroke()

    cr.set_source_rgba(1, 1, 1, 0.9)
    def triangle(x, direction):
        cr.move_to(x - 7 * direction, 95); cr.line_to(x + 6 * direction, 103); cr.line_to(x - 7 * direction, 111)
        cr.close_path(); cr.fill()
    triangle(247, -1); cr.rectangle(237, 95, 3, 16); cr.fill()      # previous
    triangle(363, 1); cr.rectangle(370, 95, 3, 16); cr.fill()       # next
    if status == "Playing":
        cr.rectangle(298, 94, 5, 18); cr.rectangle(308, 94, 5, 18); cr.fill()
    else:
        triangle(306, 1)
    text(cr, name.title(), 490, 130, 13, 0.7, bold=True, align=1.0)
    return surf

def frame(n, download):
    try:
        info = player()
    except Exception:
        info = None
    path = os.path.join(RUN, f"card-{n % 3}.png")     # a changing name makes hyprlock reload it
    draw(info, download).write_to_png(path + ".tmp")
    os.replace(path + ".tmp", path)
    with open(os.path.join(RUN, "card.tmp"), "w") as f:
        f.write(path + "\n")
    os.replace(os.path.join(RUN, "card.tmp"), os.path.join(RUN, "card.path"))

def face(path):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 200, 200); cr = cairo.Context(s)
    cr.set_source_rgb(0.25, 0.27, 0.36); cr.paint()
    cr.set_source_rgb(0.85, 0.86, 0.92)
    cr.arc(100, 78, 36, 0, 2 * math.pi); cr.fill()
    cr.arc(100, 190, 68, math.pi, 2 * math.pi); cr.fill()
    s.write_to_png(path)

if __name__ == "__main__":
    os.makedirs(RUN, exist_ok=True)
    if sys.argv[1] == "face":
        face(sys.argv[2])
    elif sys.argv[1] == "once":
        frame(0, False)
    else:
        n, pid = 1, int(sys.argv[2])
        while os.path.exists(f"/proc/{pid}"):
            frame(n, True); n += 1; time.sleep(1)
