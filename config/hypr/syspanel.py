#!/usr/bin/env python3
"""Control panel: icon sidebar + pages, live graphs."""
import glob, json, platform, shutil, sys, time, urllib.request
from pathlib import Path
from ui import *
import os
from i18n import NAMES, lang
from theme import rgb
import autolight
import nightdim

HYPR = Path.home() / ".config" / "hypr"
hist = {k: [] for k in ("cpu", "mem", "down", "up")}
live = {}
last = [None, None]

def read(p):
    try:
        return Path(p).read_text()
    except OSError:
        return ""

def temp():
    for h in glob.glob("/sys/class/hwmon/hwmon*"):
        if read(h + "/name").strip() in ("coretemp", "k10temp", "zenpower"):
            return int(read(h + "/temp1_input") or 0) // 1000
    return 0

def sample():
    v = [int(x) for x in read("/proc/stat").split("\n")[0].split()[1:9]]
    total, idle = sum(v), v[3] + v[4]
    cpu = 0 if not last[0] else 100 * (1 - (idle - last[0][1]) / max(total - last[0][0], 1))
    last[0] = (total, idle)
    m = {l.split(":")[0]: int(l.split()[1]) for l in read("/proc/meminfo").splitlines()}
    used = m["MemTotal"] - m["MemAvailable"]
    rows = [l.replace(":", " ").split() for l in read("/proc/net/dev").splitlines()[2:]]
    rows = [r for r in rows if r[0] != "lo" and not r[0].startswith(("docker", "veth", "virbr", "tun"))]
    now = (time.monotonic(), sum(int(r[1]) for r in rows), sum(int(r[9]) for r in rows))
    old = last[1] or now
    dt = max(now[0] - old[0], 0.001)
    last[1] = now
    down, up = (now[1] - old[1]) / dt / 1024, (now[2] - old[2]) / dt / 1024
    for k, val in zip(hist, (cpu, 100 * used / m["MemTotal"], down, up)):
        hist[k] = (hist[k] + [val])[-60:]
    d = shutil.disk_usage("/")
    sw = m["SwapTotal"] - m["SwapFree"]
    g = 1048576
    texts = {
        "cpu": f"{cpu:.0f}%   {temp()}°C",
        "mem": f"{used / g:.1f} GiB   {100 * used / m['MemTotal']:.0f}%",
        "net": f"{t('down')} {down:.1f} kB/s   {t('up')} {up:.1f} kB/s",
        "res": f"{t('Load')}  {' / '.join(read('/proc/loadavg').split()[:3])}\nRAM   {used / g:.1f} / {m['MemTotal'] / g:.1f} GiB\n"
               f"Swap  {sw / g:.1f} / {m['SwapTotal'] / g:.1f} GiB\nDisk  {d.used / 2**30:.0f} / {d.total / 2**30:.0f} GiB",
        "time": time.strftime("%H:%M"),
    }
    for key, widget in live.items():
        if key.startswith("g_"):
            widget.queue_draw()
        else:
            widget.set_text(texts[key])
    return True

def graph(key, names, top=None):
    a = Gtk.DrawingArea()
    a.set_size_request(200, 90)
    def draw(w, cr):
        width, h = w.get_allocated_width(), w.get_allocated_height()
        peak = top or max([10] + [x for n in names for x in hist[n]])
        cr.set_line_width(1)
        cr.set_source_rgba(1, 1, 1, 0.07)
        for y in (0.25, 0.5, 0.75):
            cr.move_to(0, h * y); cr.line_to(width, h * y); cr.stroke()
        for i, n in enumerate(names):
            color = rgb("accent") if i == 0 else (1, 1, 1)
            pts = [(width - (len(hist[n]) - 1 - j) * width / 59, h - 2 - (h - 4) * min(x / peak, 1))
                   for j, x in enumerate(hist[n])]
            if len(pts) < 2:
                continue
            cr.move_to(pts[0][0], h)
            for point in pts:
                cr.line_to(*point)
            cr.line_to(width, h)
            cr.set_source_rgba(*color, 0.18 if i == 0 else 0.07)
            cr.fill()
            for point in pts:
                cr.line_to(*point)
            cr.set_source_rgba(*color, 1 if i == 0 else 0.55)
            cr.set_line_width(2)
            cr.stroke()
    a.connect("draw", draw)
    live["g_" + key] = a
    return a

def card(title, *children):
    return box(label(title, "head"), *children, v=True, cls="card")

def text(key, cls="dim"):
    live[key] = label("", cls)
    return live[key]

def note(s):
    l = label(s, "dim")
    l.set_ellipsize(0)
    l.set_line_wrap(True)
    return l

def slider(value, apply, low=0):
    s = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, low, 100, 1)
    s.set_value(value)
    s.set_draw_value(False)
    s.connect("value-changed", lambda w: apply(int(w.get_value())))
    return s

def run(*cmd, close=False):
    spawn(*cmd)
    if close:
        Gtk.main_quit()
    else:
        GLib.timeout_add(900, lambda: show(current[0]) and False)

def clear():
    subprocess.run("pkill -x mako; while pgrep -x mako >/dev/null; do sleep 0.1; done; setsid -f mako >/dev/null 2>&1", shell=True)
    GLib.timeout_add(300, lambda: show("Home") and False)

def music():
    meta = out("playerctl", "metadata", "-f", "{{title}}\x1f{{artist}}\x1f{{mpris:artUrl}}").split("\x1f")
    title, artist, url = (meta + ["", "", ""])[:3]
    items = []
    if url.startswith(("file://", "http")):
        try:
            loader = GdkPixbuf.PixbufLoader()
            loader.write(urllib.request.urlopen(url, timeout=2).read())
            loader.close()
            items.append(Gtk.Image.new_from_pixbuf(loader.get_pixbuf().scale_simple(120, 120, 2)))
        except Exception:
            pass
    controls = box(*[button(i, lambda a=a: run("playerctl", a)) for i, a in
                     (("\uf048", "previous"), ("\uf04b", "play-pause"), ("\uf051", "next"))])
    controls.set_halign(Gtk.Align.CENTER)
    return box(*items, label(title or t("Nothing playing"), "head", 24), label(artist, "dim", 24), controls, v=True, cls="card")

def home():
    live["time"] = label(time.strftime("%H:%M"), "big")
    clock = box(avatar(56), box(live["time"], label(time.strftime("%A %d %B"), "dim"), v=True, gap=0), gap=14, cls="card")
    notes = box(*notifications(), v=True)
    left = box(label(t("Notifications"), "head"), scroller(notes, 250, 330), button(t("Clear all"), clear), v=True, cls="card")
    right = box(box(Gtk.Calendar(), cls="card"), music(), v=True)
    return [clock, box(left, right)]

def system():
    info = "\n".join([next((l.split(": ")[1] for l in read("/proc/cpuinfo").splitlines() if l.startswith("model name")), "CPU"),
                      platform.freedesktop_os_release().get("NAME", "Linux"), "Linux " + platform.release(), "Hyprland"])
    res = text("res")
    res.set_ellipsize(0)
    pair = box(card("CPU", text("cpu", "value"), graph("c", ["cpu"], 100)), card(t("Memory"), text("mem", "value"), graph("m", ["mem"], 100)))
    pair.set_homogeneous(True)
    return [pair, card(t("Network"), graph("n", ["down", "up"]), text("net")),
            box(card(t("System"), note(info)), card(t("Resources"), res))]

def volume(title, target):
    state = out("wpctl", "get-volume", target).split()
    value = float(state[1]) * 100 if len(state) > 1 else 0
    return card(title, slider(value, lambda v: spawn("wpctl", "set-volume", target, f"{v}%")),
                button(t("Unmute") if "[MUTED]" in state else t("Mute"), lambda: run("wpctl", "set-mute", target, "toggle")))

def audio():
    return [volume(t("Speakers"), "@DEFAULT_AUDIO_SINK@"), volume(t("Microphone"), "@DEFAULT_AUDIO_SOURCE@")]

flash = sys.argv[2:3]   # card to highlight: opened from its notification

def switch_row(text, active, apply):
    switch = Gtk.Switch(active=active)
    switch.set_valign(Gtk.Align.CENTER)
    switch.connect("notify::active", lambda w, _p: apply(w.get_active()))
    row = Gtk.Box(spacing=12)
    row.pack_start(label(text), False, False, 0)
    row.pack_end(switch, False, False, 0)
    return row, switch

def highlight(name, card, switch):
    if name in flash:
        flash.clear()
        ctx = card.get_style_context()
        ctx.add_class("flash")
        GLib.timeout_add(4000, lambda: ctx.remove_class("flash"))
        GLib.idle_add(lambda: switch.grab_focus())

def light_card():
    row, switch = switch_row(t("Light theme on bright wallpapers"), autolight.state()["enabled"], autolight.set_enabled)
    c = card(t("Automatic theme"), row, note(t("Apps turn light while the wallpaper is mostly white, then go back.")))
    highlight("autolight", c, switch)
    return c

def spin(value, top):
    s = Gtk.SpinButton.new_with_range(0, top, 1)
    s.set_value(value)
    s.set_wrap(True)
    s.set_width_chars(2)
    s.connect("output", lambda w: w.set_text(f"{w.get_value_as_int():02d}") or True)
    return s

def night_card():
    s = nightdim.state()
    row, switch = switch_row(t("Dim the screen late at night"), s["enabled"], lambda on: nightdim.change(enabled=on))
    hour, minute = (spin(v, top) for v, top in zip(nightdim.start_time(s), (23, 59)))
    for w in (hour, minute):
        w.connect("value-changed", lambda _w: nightdim.change(time=f"{hour.get_value_as_int():02d}:{minute.get_value_as_int():02d}"))
    when = box(label(t("From")), hour, label(":"), minute)
    shown = label(t("Lower brightness to %s%%", s["level"]))
    def level(v):
        shown.set_text(t("Lower brightness to %s%%", v))
        nightdim.change(level=v)
    c = card(t("Night dimming"), row, when, shown, slider(s["level"], level, 5),
             note(t("If the screen is brighter than this. Once per night.")))
    highlight("nightdim", c, switch)
    return c

def display():
    cards = []
    info = out("brightnessctl", "-m", "-c", "backlight").split(",")
    if len(info) > 3:
        cards.append(card(t("Brightness"), slider(int(info[3].rstrip("%")), lambda v: spawn("brightnessctl", "-c", "backlight", "set", f"{v}%"), 5)))
        cards.append(night_card())
    cards.append(light_card())
    return cards + [card(t("Look"), button(t("Change wallpaper"), lambda: run(str(HYPR / "toggle.sh"), "wallpaper-picker", close=True)),
                         button(t("Game mode on / off"), lambda: run(str(HYPR / "game-mode.sh"), close=True)),
                         button(t("Caffeine"), lambda: run(str(HYPR / "caffeine.sh"), "menu", close=True)))]

def network():
    if not shutil.which("nmcli"):
        return [card(t("Network"), note(t("NetworkManager (nmcli) isn't installed.")))]
    on = out("nmcli", "radio", "wifi") == "enabled"
    rows = [button(t("Turn Wi-Fi off") if on else t("Turn Wi-Fi on"), lambda: run("nmcli", "radio", "wifi", "off" if on else "on"))]
    seen = set()
    for line in out("nmcli", "-t", "-f", "IN-USE,SIGNAL,SSID", "device", "wifi", "list").splitlines():
        used, sig, ssid = line.split(":", 2)
        ssid = ssid.replace("\\:", ":")
        if ssid and ssid not in seen and len(seen) < 8:
            seen.add(ssid)
            b = button(f"{ssid}   {sig}%", lambda s=ssid: run("kitty", "nmcli", "--ask", "device", "wifi", "connect", s, close=True))
            if used == "*":
                b.get_style_context().add_class("on")
            rows.append(b)
    return [card("Wi-Fi", *rows)]

def bluetooth():
    if not shutil.which("bluetoothctl"):
        return [card("Bluetooth", note(t("Install it with: sudo pacman -S bluez bluez-utils\nThen: sudo systemctl enable --now bluetooth")))]
    on = "Powered: yes" in out("bluetoothctl", "show")
    rows = [button(t("Turn off") if on else t("Turn on"), lambda: run("bluetoothctl", "power", "off" if on else "on"))]
    for line in out("bluetoothctl", "devices", "Paired").splitlines():
        _, mac, name = line.split(" ", 2)
        up = "Connected: yes" in out("bluetoothctl", "info", mac)
        b = button(name, lambda m=mac, u=up: run("bluetoothctl", "disconnect" if u else "connect", m))
        if up:
            b.get_style_context().add_class("on")
        rows.append(b)
    return [card("Bluetooth", *rows)]

def notifications():
    items = []
    for cmd in ("list", "history"):
        try:
            data = json.loads(out("makoctl", cmd, "-j"))
            if isinstance(data, dict):
                data = [{k: v.get("data") for k, v in n.items()} for g in data["data"] for n in g]
            items += data
        except ValueError:
            pass
    return [with_icon(n, card(n.get("summary") or t("Notification"), note(n.get("body") or ""))) for n in items] or [note(t("No notifications"))]

def with_icon(n, box):
    theme = Gtk.IconTheme.get_default()
    names = [n.get("app_icon"), n.get("desktop_entry"), (n.get("app_name") or "").lower()]
    icon = next((i for i in names if i and theme.has_icon(i)), "preferences-system-notifications-symbolic")
    row = Gtk.Box(spacing=8)
    image = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.LARGE_TOOLBAR)
    image.set_valign(Gtk.Align.START)
    row.pack_start(image, False, False, 0); row.pack_start(box, True, True, 0)
    return row

PAGES = [("Home", "\uf015", home), ("System", "\uf201", system), ("Audio", "\uf028", audio), ("Display", "\uf108", display),
         ("Network", "\uf1eb", network), ("Bluetooth", "\uf294", bluetooth)]
current = ["Home"]

def set_language(code):
    subprocess.run([sys.executable, str(HYPR / "i18n.py"), code])
    # other open panels would still show the old language
    subprocess.run(["pkill", "-f", r"hypr/(launcher|tray|caffeine|autoclicker|clipboard)\.py"])
    # reopen this panel so everything on it is redrawn
    os.execv(sys.executable, ["python3", str(HYPR / "syspanel.py"), "Language"])

def languages():
    rows = []
    for code, name in NAMES.items():
        b = button(name, lambda c=code: set_language(c))
        if code == lang():
            b.get_style_context().add_class("on")
        rows.append(b)
    return [card(t("Language"), *rows)]

def show(name):
    current[0] = name
    live.clear()
    for c in page.get_children():
        c.destroy()
    title.set_text(t(name))
    for n, b in side.items():
        ctx = b.get_style_context()
        ctx.add_class("on") if n == name else ctx.remove_class("on")
    for widget in dict([(n, f) for n, _, f in PAGES] + [("Language", languages)])[name]():
        page.pack_start(widget, False, False, 0)
    page.show_all()
    return True

win = window("syspanel")
GtkLayerShell.set_anchor(win, GtkLayerShell.Edge.TOP, True)
GtkLayerShell.set_margin(win, GtkLayerShell.Edge.TOP, 8)
side = {n: button(Gtk.Label(label=i), lambda n=n: show(n)) for n, i, _ in PAGES}
for n, b in side.items():
    b.set_tooltip_text(t(n))
title = label("", "head")
page = box(v=True)
head = box()
head.pack_start(title, False, False, 0)
head.pack_end(button("\uf00d", Gtk.main_quit), False, False, 0)
globe = button("\uf0ac", lambda: show("Language"))
globe.set_tooltip_text(t("Language"))
head.pack_end(globe, False, False, 0)
body = scroller(page, 540, 520)
page.set_focus_vadjustment(body.get_vadjustment())   # scroll to the highlighted switch
root = box(box(*side.values(), v=True, gap=6, cls="side"), box(head, body, v=True), gap=14)
root.set_property("margin", 14)
win.add(root)
show(sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in [*side, "Language"] else "Home")
sample()
win.show_all()
sample()
GLib.timeout_add(1000, sample)
Gtk.main()
