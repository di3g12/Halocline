#!/usr/bin/env python3
"""Waits for the pointer to rest in the bottom right corner, then opens tray.py.
Uses no GTK, so it stays small; the tray is only in memory while it is visible."""
import json, os, socket, subprocess, sys, time
import nightdim

CORNER = 6     # size of the hot corner, in pixels
TRAY = os.path.expanduser("~/.config/hypr/tray.py")
SOCKET = f"{os.environ['XDG_RUNTIME_DIR']}/hypr/{os.environ['HYPRLAND_INSTANCE_SIGNATURE']}/.socket.sock"

def ask(command):
    """Same as hyprctl, without starting a new program every time."""
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(2)
        s.connect(SOCKET)
        s.sendall(command.encode())
        return b"".join(iter(lambda: s.recv(8192), b"")).decode()

def corner():
    """Origin of the monitor whose corner the pointer is in, or None."""
    px, py = (int(v) for v in ask("cursorpos").split(","))
    for m in json.loads(ask("j/monitors")):
        w, h = m["width"], m["height"]
        if m["transform"] % 2:
            w, h = h, w
        right, bottom = m["x"] + round(w / m["scale"]), m["y"] + round(h / m["scale"])
        if right - CORNER <= px <= right and bottom - CORNER <= py <= bottom:
            return m["x"], m["y"]
    return None

resting, failures, minute = 0, 0, None
while failures < 200:          # give up if Hyprland is gone
    time.sleep(0.15)
    if minute != int(time.time() // 60):   # once a minute, and right after waking up
        minute = int(time.time() // 60)
        nightdim.check()
    try:
        at = corner()
        failures = 0
        resting = resting + 1 if at else 0
        # 2 checks, plus the moment the tray needs to load, is about half a second
        if resting != 2 or json.loads(ask("j/activewindow") or "{}").get("fullscreen"):
            continue           # never over games or videos
    except (OSError, ValueError, KeyError):
        failures += 1
        continue
    # the caffeine window sits in the same corner: leave it alone while open
    if subprocess.run(["pgrep", "-f", r"python3 .*/caffeine\.py"], capture_output=True).returncode:
        subprocess.run([sys.executable, TRAY, str(at[0]), str(at[1])])
        resting = 0
