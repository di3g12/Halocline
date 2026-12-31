#!/usr/bin/env python3
"""Light apps while the wallpaper is mostly white or light grey.

autolight.py notify   shows the first-time notification (started by this file)"""
import colorsys, json, subprocess, sys
from pathlib import Path
from i18n import t

HYPR = Path.home() / ".config" / "hypr"
STATE = Path.home() / ".config" / "halocline" / "autolight.json"
SHARE = 0.60   # how much of the picture must be white or light grey
SCHEMA = "org.gnome.desktop.interface"

def state():
    try:
        return {"enabled": True} | json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {"enabled": True}

def save(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s) + "\n")

def get(key):
    r = subprocess.run(["gsettings", "get", SCHEMA, key], capture_output=True, text=True, timeout=5, check=True)
    return r.stdout.strip().strip("'")

def put(key, value):
    subprocess.run(["gsettings", "set", SCHEMA, key, value], timeout=5, check=True)

def very_white(picture):
    from theme import pixels
    hits = total = 0
    for rgb in pixels(picture):
        _h, s, v = colorsys.rgb_to_hsv(*rgb)
        total += 1
        hits += s < 0.15 and v > 0.70
    return total > 0 and hits / total >= SHARE

def light_theme(now=None):
    """Are apps light right now?"""
    now = now or {k: get(k) for k in ("color-scheme", "gtk-theme")}
    dark = "dark" in now["gtk-theme"].lower()
    return now["color-scheme"] == "prefer-light" or (now["color-scheme"] == "default" and not dark)

def open_settings(card):
    """The Display page, with one card highlighted."""
    subprocess.run(["pkill", "-f", r"python3 .*/hypr/syspanel\.py"])
    subprocess.run(["sleep", "0.3"])
    subprocess.Popen([str(HYPR / "toggle.sh"), "syspanel", "Display", card], start_new_session=True)

def go_light(s):
    if "saved" in s:          # already switched by us: keep the original theme
        return
    now = {k: get(k) for k in ("color-scheme", "gtk-theme")}
    if light_theme(now):
        return                # the computer is light already
    name = now["gtk-theme"]
    if name.lower().endswith("-dark"):
        name = name[:-5]
    new = {"color-scheme": "prefer-light", "gtk-theme": name}
    s["saved"], s["set"] = now, new
    save(s)                   # first, so the old theme is never lost
    for key, value in new.items():
        put(key, value)
    if not s.get("notified"):
        s["notified"] = True  # marked now, so a quick second change cannot repeat it
        save(s)
        subprocess.Popen([sys.executable, __file__, "notify"], start_new_session=True)

def restore(s):
    if "saved" not in s:
        return
    for key, value in s["saved"].items():
        if get(key) == s["set"][key]:   # leave alone what you changed yourself since
            put(key, value)
    del s["saved"], s["set"]
    save(s)

def update(picture):
    try:
        s = state()
        if s["enabled"] and very_white(picture):
            go_light(s)
        else:
            restore(s)
    except Exception as error:   # never stop the wallpaper colours because of this
        print("Auto light theme:", error)

def set_enabled(on):
    s = state()
    s["enabled"] = on
    save(s)
    from theme import current_wallpaper
    try:
        update(current_wallpaper())
    except (OSError, ValueError) as error:
        print("Auto light theme:", error)

def notify():
    r = subprocess.run(["notify-send", "--wait", "-t", "15000", "--action=default=" + t("Open settings"),
                        t("Light theme turned on"),
                        t("This wallpaper is very bright, so your apps are now light. You can turn this off in "
                          "Settings > Display (SUPER+A). Click here to go there.")],
                       capture_output=True, text=True)
    if r.returncode != 0:     # not shown: try again next time
        save(state() | {"notified": False})
        return
    if r.stdout.strip() == "default":
        open_settings("autolight")

if __name__ == "__main__" and sys.argv[1:] == ["notify"]:
    notify()
