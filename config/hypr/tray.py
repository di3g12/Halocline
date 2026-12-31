#!/usr/bin/env python3
"""Corner tray window. tray-watch.py starts it: tray.py MONITOR_X MONITOR_Y"""
import json, sys
from ui import *
from theme import themed

HYPR = os.path.expanduser("~/.config/hypr")
HYPRMOD = os.path.expanduser("~/.local/bin/hyprmod")
CLOSE_AFTER = 450   # ms outside the tray before it closes

CSS = b"""
window { background: transparent; }
* { font-family: Hack, "Symbols Nerd Font"; font-size: 12px; color: #ffffff; text-shadow: none; }
#panel { background: rgba(10,12,20,0.80); border: 1px solid rgba(166,227,161,0.35); border-radius: 10px; padding: 12px; }
.card { background: rgba(255,255,255,0.06); border-radius: 8px; padding: 12px; }
.head { font-weight: bold; font-size: 13px; }
.dim { color: rgba(255,255,255,0.55); }
.art, .art label { font-size: 18px; }
.art { background: rgba(255,255,255,0.08); border-radius: 6px; min-width: 44px; min-height: 44px; }
button { background: rgba(255,255,255,0.08); background-image: none; border: none; box-shadow: none; outline: none; border-radius: 7px; padding: 6px; min-width: 24px; min-height: 24px; }
button:hover { background: rgba(166,227,161,0.25); }
button label { font-size: 15px; }
button.on, button.on:hover { background: #a6e3a1; }
button.on label { color: #14182c; }
button.rec, button.rec:hover { background: #f38ba8; }
button.rec label { color: #14182c; }
.flat, .flat:hover { background: transparent; padding: 0; }
switch { background: rgba(255,255,255,0.15); background-image: none; border: none; border-radius: 7px; box-shadow: none; }
switch:checked { background: #a6e3a1; }
switch slider { background: #ffffff; background-image: none; border: none; box-shadow: none; border-radius: 6px; min-width: 20px; min-height: 20px; }
switch image { color: transparent; }
#choices { background: rgba(10,12,20,0.97); border: 1px solid rgba(166,227,161,0.55); border-radius: 8px; padding: 10px; }
#choices button { padding: 4px 10px; }
#choices button label { font-size: 12px; }
"""

provider = Gtk.CssProvider()
Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), provider, 600)


def css_class(widget, name, wanted=True):
    ctx = widget.get_style_context()
    ctx.add_class(name) if wanted else ctx.remove_class(name)


def icon_button(icon, tip, action, cls=None):
    b = Gtk.Button(label=icon)
    b.set_tooltip_text(t(tip))
    b.connect("clicked", lambda _b: action())
    if cls:
        css_class(b, cls)
    return b


def on_scroll(widget, up, down):
    widget.add_events(Gdk.EventMask.SCROLL_MASK)
    def scrolled(_w, e):
        if e.direction == Gdk.ScrollDirection.UP:
            up()
        elif e.direction == Gdk.ScrollDirection.DOWN:
            down()
        return True
    widget.connect("scroll-event", scrolled)


def layer(namespace, monitor, level):
    win = Gtk.Window()
    win.set_visual(win.get_screen().get_rgba_visual() or win.get_screen().get_system_visual())
    GtkLayerShell.init_for_window(win)
    GtkLayerShell.set_namespace(win, namespace)
    GtkLayerShell.set_layer(win, level)
    GtkLayerShell.set_monitor(win, monitor)
    GtkLayerShell.set_exclusive_zone(win, -1)   # reach the real screen corner
    for edge in (GtkLayerShell.Edge.BOTTOM, GtkLayerShell.Edge.RIGHT):
        GtkLayerShell.set_anchor(win, edge, True)
    return win


class Tray:
    def __init__(self, monitor):
        provider.load_from_data(themed(CSS))   # picks up a new wallpaper theme
        self.monitor = monitor
        self.outside = 0
        self.syncing = False
        self.hold_switch = 0
        self.chosen = None
        # TOP layer: a fullscreen window (game, video) covers the corner
        self.win = layer("tray", monitor, GtkLayerShell.Layer.TOP)

        self.root = box(self.caffeine_card(), self.music_card(), self.button_row(), v=True, gap=8)
        self.root.set_size_request(320, -1)
        self.popup = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.popup.set_name("choices")
        self.popup.set_halign(Gtk.Align.START)
        self.popup.set_valign(Gtk.Align.END)
        self.popup.set_no_show_all(True)
        overlay = Gtk.Overlay()
        overlay.add(self.root)
        overlay.add_overlay(self.popup)
        panel = Gtk.Box()
        panel.set_name("panel")
        panel.add(overlay)
        holder = Gtk.Box()
        holder.set_property("margin", 10)
        holder.add(panel)
        self.win.add(holder)

        self.refresh()
        self.win.show_all()
        self.timers = [GLib.timeout_add(700, self.refresh), GLib.timeout_add(150, self.watch)]

    # ---- cards ----
    def caffeine_card(self):
        self.caf_text = label("", "dim", 24)
        words = box(label(t("Caffeine"), "head"), self.caf_text, v=True, gap=2)
        cup = Gtk.Label(label="\uf0f4")
        css_class(cup, "art")
        menu = Gtk.Button()
        menu.add(box(cup, words, gap=12))
        menu.set_tooltip_text(t("Timer and options"))
        menu.connect("clicked", lambda _b: self.launch(f"{HYPR}/caffeine.sh", "menu"))
        css_class(menu, "flat")
        self.switch = Gtk.Switch()
        self.switch.set_valign(Gtk.Align.CENTER)
        self.switch.connect("notify::active", self.switched)
        card = box(menu, cls="card")
        card.pack_end(self.switch, False, False, 0)
        return card

    def switched(self, *_):
        if self.syncing:
            return
        self.hold_switch = GLib.get_monotonic_time() + 1500000   # give it time to start
        spawn(f"{HYPR}/caffeine.sh", "on" if self.switch.get_active() else "off")

    def music_card(self):
        self.title = label("", "head", 24)
        self.artist = label("", "dim", 24)
        note = Gtk.Label(label="\uf001")
        css_class(note, "art")
        self.play = icon_button("\uf04b", "Play / pause", lambda: spawn("playerctl", "play-pause"))
        controls = box(icon_button("\uf048", "Previous", lambda: spawn("playerctl", "previous")), self.play,
                       icon_button("\uf051", "Next", lambda: spawn("playerctl", "next")))
        controls.set_homogeneous(True)
        right = box(self.title, self.artist, controls, v=True, gap=4)
        card = Gtk.Box(spacing=12)
        css_class(card, "card")
        card.pack_start(box(note, v=True), False, False, 0)
        card.pack_start(right, True, True, 0)
        area = Gtk.EventBox()
        area.set_visible_window(False)
        area.add(card)
        on_scroll(area, lambda: spawn("playerctl", "next"), lambda: spawn("playerctl", "previous"))
        return area

    def button_row(self):
        # the same commands the F keys run, so both always agree
        volume = lambda how: spawn("swayosd-client", "--output-volume", how)
        self.speaker = icon_button("\uf028", "Speakers: click to mute, scroll for volume", lambda: volume("mute-toggle"))
        on_scroll(self.speaker, lambda: volume("raise"), lambda: volume("lower"))
        self.mic = icon_button("\uf130", "Microphone mute", lambda: spawn(f"{HYPR}/mic-toggle.sh"))
        self.bell = icon_button("\uf0f3", "Do not disturb", lambda: spawn("makoctl", "mode", "-t", "do-not-disturb"))
        self.camera = icon_button("\uf030", "Screenshot", lambda: self.choose("shot"))
        self.video = icon_button("\uf03d", "Record screen", self.record_clicked)
        row = box(self.speaker, self.mic, self.bell, self.camera, self.video,
                  icon_button("\uf013", "Hyprland settings (HyprMod)", lambda: self.launch(HYPRMOD)),
                  icon_button("\uf011", "Power", lambda: self.launch(f"{HYPR}/toggle.sh", "power-menu")), gap=6)
        row.set_homogeneous(True)
        return row

    # ---- screenshot / recording ----
    def record_clicked(self):
        if self.recording():
            spawn(f"{HYPR}/record.sh")   # any variant stops it
        else:
            self.choose("record")

    def recording(self):
        return bool(out("pgrep", "-x", "wf-recorder"))

    def choose(self, kind):
        if self.chosen == kind:
            return self.hide_choices()
        self.hide_choices()
        self.chosen = kind
        button_, script, title = ((self.camera, "screenshot.sh", t("Screenshot")) if kind == "shot"
                                  else (self.video, "record.sh", t("Record")))
        self.popup.pack_start(label(title, "head"), False, False, 0)
        for text, extra in ((t("With blur"), []), (t("No blur"), ["noblur"])):
            name = label(text, "dim")
            name.set_size_request(72, -1)
            row = box(name, gap=6)
            for shown, what in ((t("Area"), "area"), (t("Screen"), "full")):
                cmd = [f"{HYPR}/{script}", what] + extra
                row.pack_start(button(shown, lambda c=cmd: self.launch(*c)), False, False, 0)
            self.popup.pack_start(row, False, False, 0)
        for child in self.popup.get_children():
            child.show_all()
        self.popup.show()
        # sit right on top of the button that was pressed
        x, y = button_.translate_coordinates(self.root, 0, 0)
        width = self.popup.get_preferred_width()[1]
        left = x + button_.get_allocated_width() // 2 - width // 2
        self.popup.set_margin_start(max(0, min(left, self.root.get_allocated_width() - width)))
        self.popup.set_margin_bottom(self.root.get_allocated_height() - y + 8)
        css_class(button_, "on")

    def hide_choices(self):
        self.chosen = None
        for child in self.popup.get_children():
            child.destroy()
        self.popup.hide()
        css_class(self.camera, "on", False)
        css_class(self.video, "on", False)

    # ---- state ----
    def refresh(self):
        muted = out("env", "LC_ALL=C", "pactl", "get-sink-mute", "@DEFAULT_SINK@").endswith("yes")
        self.speaker.set_label("\U000f075f" if muted else "\uf028")
        css_class(self.speaker, "on", not muted)
        muted = out("env", "LC_ALL=C", "pactl", "get-source-mute", "@DEFAULT_SOURCE@").endswith("yes")
        self.mic.set_label("\uf131" if muted else "\uf130")
        css_class(self.mic, "on", not muted)

        quiet = "do-not-disturb" in out("makoctl", "mode").split()
        self.bell.set_label("\uf1f6" if quiet else "\uf0f3")
        css_class(self.bell, "on", quiet)

        rec = self.recording()
        self.video.set_label("\uf04d" if rec else "\uf03d")
        self.video.set_tooltip_text(t("Stop recording") if rec else t("Record screen"))
        css_class(self.video, "rec", rec)

        try:
            caf = json.loads(out(f"{HYPR}/caffeine.sh", "status"))
        except ValueError:
            caf = {}
        if GLib.get_monotonic_time() > self.hold_switch:
            on = caf.get("class") == "on"
            self.syncing = True
            self.switch.set_active(on)
            self.syncing = False
            self.caf_text.set_text(caf.get("tooltip", "") if on
                                   else t("Normal power saving"))

        meta = out("playerctl", "metadata", "-f", "{{status}}\x1f{{title}}\x1f{{artist}}").split("\x1f")
        status, title, artist = (meta + ["", "", ""])[:3]
        self.title.set_text(title or t("Nothing playing"))
        self.artist.set_text(artist)
        self.play.set_label("\uf04c" if status == "Playing" else "\uf04b")
        return True

    # ---- closing ----
    def watch(self):
        try:
            px, py = (int(v) for v in out("hyprctl", "cursorpos").split(","))
        except ValueError:
            return True
        screen = self.monitor.get_geometry()
        right, bottom = screen.x + screen.width, screen.y + screen.height
        size = self.win.get_allocation()
        inside = right - size.width <= px <= right and bottom - size.height <= py <= bottom
        self.outside = 0 if inside else self.outside + 150
        if self.outside >= CLOSE_AFTER:
            self.close()
            return False
        return True

    def close(self, quit=True):
        for timer in self.timers:
            if GLib.main_context_default().find_source_by_id(timer):
                GLib.source_remove(timer)
        self.win.destroy()
        if quit:
            Gtk.main_quit()   # the process ends, so its memory is freed

    def launch(self, *cmd):
        """Close the tray first, so it is never in a screenshot or recording."""
        self.close(quit=False)
        GLib.timeout_add(500, lambda: (spawn(*cmd), Gtk.main_quit()) and False)


display = Gdk.Display.get_default()
origin = (int(sys.argv[1]), int(sys.argv[2]))
monitors = [display.get_monitor(i) for i in range(display.get_n_monitors())]
monitor = next((m for m in monitors if (m.get_geometry().x, m.get_geometry().y) == origin), monitors[0])
tray = Tray(monitor)
Gtk.main()
