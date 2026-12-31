#!/usr/bin/env python3
"""Late at night, turn a bright screen down (once per night), whatever the theme
or wallpaper.

tray-watch.py calls check() once a minute, so no extra program runs.
nightdim.py notify LEVEL   shows the notification (started by this file)"""
import json, os, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
import autolight
from i18n import t

STATE = Path.home() / ".config" / "halocline" / "nightdim.json"
DEFAULTS = {"enabled": True, "time": "22:30", "level": 40}
MORNING = 6 * 60   # the night ends at 06:00
handled = None     # also remembered by the watcher, in case the file loses it

def state():
    try:
        return DEFAULTS | json.loads(STATE.read_text())
    except (OSError, ValueError, TypeError):
        return dict(DEFAULTS)

def save(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(f".{os.getpid()}.tmp")   # never leave half a file
    tmp.write_text(json.dumps(s) + "\n")
    tmp.replace(STATE)

def start_time(s):
    """The chosen time as (hour, minute)."""
    try:
        h, m = (int(v) for v in s["time"].split(":"))
        if 0 <= h < 24 and 0 <= m < 60:
            return h, m
    except (AttributeError, ValueError):
        pass
    return 22, 30

def night_of(s, now):
    """Date of the evening this night began, or None if it isn't late."""
    h, m = start_time(s)
    start = h * 60 + m
    since = (now.hour * 60 + now.minute - start) % 1440
    if since >= (MORNING - start) % 1440:
        return None
    return (now - timedelta(minutes=since)).date().isoformat()

def brightness():
    """Screen brightness in percent, or None without a laptop-style backlight."""
    r = subprocess.run(["brightnessctl", "-m", "-c", "backlight"], capture_output=True, text=True, timeout=5)
    info = r.stdout.split("\n")[0].split(",")
    return int(info[3].rstrip("%")) if r.returncode == 0 and len(info) > 3 else None

def check():
    global handled
    try:
        s = state()
        night = night_of(s, datetime.now())
        if not s["enabled"] or not night:
            return
        key = f"{night} {s['time']} {s.get('armed', 0)}"   # one dim per key
        if key == handled or s.get("done") == key:
            return                      # the usual case: nothing is started
        now = brightness()
        if now is None:
            return
        handled = key                   # once per night, dimmed or not
        save(s | {"done": key})
        level = int(s["level"])
        if now > level:                 # never touch an already dim screen
            subprocess.run(["brightnessctl", "-q", "-c", "backlight", "set", f"{level}%"], timeout=5, check=True)
            subprocess.Popen([sys.executable, __file__, "notify", str(level)], start_new_session=True)
    except Exception as error:          # never take the corner tray down
        print("Night dimming:", error)

def change(**new):
    """Settings from the panel. A new time or switching on counts for tonight too."""
    old = state()
    s = old | new
    # only a real change dims again, not the same value being set once more
    if s["time"] != old["time"] or (s["enabled"] and not old["enabled"]):
        s["armed"] = old.get("armed", 0) + 1
    save(s)

def notify(level):
    r = subprocess.run(["notify-send", "--wait", "-t", "15000", "--action=default=" + t("Open settings"),
                        t("It's late!"),
                        t("I turned the brightness down to %s%% so you don't get flashbanged! You can turn this off "
                          "in Settings > Display (SUPER+A). Click here to go there.", level)],
                       capture_output=True, text=True)
    if r.stdout.strip() == "default":
        autolight.open_settings("nightdim")

if __name__ == "__main__" and sys.argv[1:2] == ["notify"]:
    notify(sys.argv[2])
