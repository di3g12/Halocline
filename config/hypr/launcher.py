#!/usr/bin/env python3
"""App launcher: Recent / All / Categories, search at the bottom."""
import json
from pathlib import Path
from ui import *
from gi.repository import Gio

STORE = Path.home() / ".cache" / "launcher-recent.json"
try:
    recent = json.loads(STORE.read_text())
except (OSError, ValueError):
    recent = []
undo = app_language()
apps = sorted((a for a in Gio.AppInfo.get_all() if a.should_show()), key=lambda a: a.get_display_name().lower())
undo()
CATS = {"Internet": "Network", "Games": "Game", "Development": "Development", "Media": "AudioVideo",
        "Graphics": "Graphics", "Office": "Office", "System": "System", "Settings": "Settings", "Tools": "Utility"}
tab, cat = ["Recent" if recent else "All"], [None]

def launch(app):
    STORE.parent.mkdir(exist_ok=True)
    STORE.write_text(json.dumps([app.get_id()] + [i for i in recent if i != app.get_id()][:19]))
    app.launch([], None)
    Gtk.main_quit()

def matches():
    q = entry.get_text().lower().strip()
    if q:
        found = [a for a in apps if q in f"{a.get_display_name()} {a.get_description()} {a.get_executable()}".lower()]
        return sorted(found, key=lambda a: not a.get_display_name().lower().startswith(q))
    if tab[0] == "Recent":
        by_id = {a.get_id(): a for a in apps}
        return [by_id[i] for i in recent if i in by_id]
    if tab[0] == "Categories":
        return [a for a in apps if CATS[cat[0]] in (getattr(a, "get_categories", lambda: "")() or "").split(";")] if cat[0] else []
    return apps

def row(widget, action):
    r = Gtk.ListBoxRow()
    r.add(widget)
    r.action = action
    listing.add(r)

def pick(name):
    cat[0] = name
    refresh()

def refresh(*_):
    for c in listing.get_children():
        listing.remove(c)
    for name, b in tabs.items():
        ctx = b.get_style_context()
        ctx.add_class("on") if name == tab[0] else ctx.remove_class("on")
    if tab[0] == "Categories" and not cat[0] and not entry.get_text():
        for name in CATS:
            row(label(t(name)), lambda n=name: pick(n))
    for a in matches():
        icon = Gtk.Image.new_from_gicon(a.get_icon() or Gio.ThemedIcon.new("application-x-executable"), Gtk.IconSize.DND)
        icon.set_pixel_size(30)
        text = box(label(a.get_display_name(), width=55), label(a.get_description() or "", "dim", 55), v=True, gap=1)
        row(box(icon, text, gap=12), lambda a=a: launch(a))
    listing.show_all()
    first = listing.get_row_at_index(0)
    if first:
        listing.select_row(first)

def switch(name):
    tab[0], cat[0] = name, None
    entry.set_text("")
    refresh()
    entry.grab_focus()

def keys(_w, e):
    if e.keyval in (Gdk.KEY_Down, Gdk.KEY_Up):
        cur = listing.get_selected_row()
        nxt = listing.get_row_at_index((cur.get_index() if cur else 0) + (1 if e.keyval == Gdk.KEY_Down else -1))
        if nxt:
            listing.select_row(nxt)
            adj, a = sc.get_vadjustment(), nxt.get_allocation()
            adj.clamp_page(a.y, a.y + a.height)
        return True
    if e.keyval == Gdk.KEY_Tab:
        names = list(tabs)
        switch(names[(names.index(tab[0]) + 1) % len(names)])
        return True
    return False

win = window("launcher")
tabs = {n: button(t(n), lambda n=n: switch(n)) for n in ("Recent", "All", "Categories")}
listing = Gtk.ListBox()
listing.connect("row-activated", lambda _l, r: r.action())
sc = scroller(listing, 520, 420)
entry = Gtk.Entry(placeholder_text=t("Search applications..."))
entry.connect("changed", refresh)
entry.connect("activate", lambda _e: listing.get_selected_row() and listing.get_selected_row().action())
entry.connect("key-press-event", keys)
bottom = box(avatar(38), gap=10, cls="card")
bottom.pack_start(entry, True, True, 0)
bottom.pack_start(button("\uf011", lambda: (spawn(str(Path.home() / ".config/hypr/toggle.sh"), "power-menu"), Gtk.main_quit())), False, False, 0)
root = box(box(*tabs.values()), sc, bottom, v=True, gap=10)
root.set_property("margin", 12)
win.add(root)
refresh()
win.show_all()
entry.grab_focus()
Gtk.main()
