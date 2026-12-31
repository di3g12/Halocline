#!/usr/bin/env python3
"""Colour the whole desktop from the wallpaper.  theme.py [picture]

Also the only source of the waybar, mako and swayosd configs: they are written
from the templates below, so change them here and then run this file."""
import colorsys, json, math, subprocess, sys
from pathlib import Path
from i18n import t

CONFIG = Path.home() / ".config"
SAVED = CONFIG / "hypr" / "theme.colors"

def pixels(path):
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf
    pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 128, 128, True)
    data, n, row = pix.get_pixels(), pix.get_n_channels(), pix.get_rowstride()
    for y in range(pix.get_height()):
        for x in range(pix.get_width()):
            i = y * row + x * n
            yield data[i] / 255, data[i + 1] / 255, data[i + 2] / 255

def main_colour(path):
    """(hue, strength) of the most widespread colour; grey pictures give low strength."""
    bins, found, total = [0.0] * 36, [], 0
    for r, g, b in pixels(path):
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        total += 1
        if s > 0.18 and v > 0.18:
            bins[int(h * 36) % 36] += s * v
            found.append((h, s * v))
    if sum(bins) < total * 0.04:
        return 0.6, 0.12
    peak = max(range(36), key=lambda i: bins[i - 1] + 2 * bins[i] + bins[(i + 1) % 36])
    centre = (peak + 0.5) / 36
    x = y = 0.0
    for h, w in found:
        if abs((h - centre + 0.5) % 1 - 0.5) < 0.06:
            x += w * math.cos(h * math.tau)
            y += w * math.sin(h * math.tau)
    return (math.atan2(y, x) / math.tau) % 1, 1.0

def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        r, g, bl = (x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

def palette(hue, k):
    def c(light, sat):
        return "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(hue, light, sat * k))
    ink = c(.09, .55)
    def readable(light, sat, low, high):   # keep the contrast with dark text in range
        while light < .95 and contrast(c(light, sat), ink) < low:
            light += .02   # too dark to read on
        while contrast(c(light, sat), ink) > high:
            light -= .02   # glaring: yellows, greens and cyans
        return c(light, sat)
    return dict(accent=readable(.76, .85, 8, 11), accent2=readable(.56, .75, 5, 8), bright=c(.86, .95), pill=c(.18, .60),
                panel=c(.08, .50), ink=ink, muted=c(.62, .30), inactive=c(.30, .35),
                text=c(.95, .60), bg=c(.07, .55))

DEFAULTS = dict(accent="a6e3a1", accent2="7ccf5f", bright="c6f0c2", pill="1e2547",
                panel="0a0c14", ink="14182c", muted="6c7399", inactive="3b4261",
                text="ffffff", bg="0b1020")

def load():
    try:
        return DEFAULTS | dict(line.split("=") for line in SAVED.read_text().split())
    except (OSError, ValueError):
        return dict(DEFAULTS)

def rgb(name):
    value = load()[name]
    return tuple(int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))

def themed(css):
    """Swap the original colours inside a panel's CSS for the current ones."""
    p = load()
    def triple(name):
        return ",".join(str(int(p[name][i:i + 2], 16)) for i in (0, 2, 4))
    for old, new in ((b"#a6e3a1", "#" + p["accent"]), (b"#89b4fa", "#" + p["accent"]),
                     (b"#14182c", "#" + p["ink"]),
                     (b"rgba(166,227,161,", f"rgba({triple('accent')},"),
                     (b"rgba(10,12,20,", f"rgba({triple('panel')},")):
        css = css.replace(old, new.encode())
    return css

# ---- templates: waybar ----
def waybar_config():
    """The top bar, with its fixed texts in the chosen language."""
    panel = "~/.config/hypr/toggle.sh syspanel"
    return {
        "layer": "top", "position": "top", "height": 30,
        "margin-top": 8, "margin-left": 10, "margin-right": 10, "spacing": 10,
        "modules-left": ["clock", "hyprland/workspaces"],
        "modules-center": ["hyprland/window"],
        "modules-right": ["custom/clipboard", "custom/picker", "custom/clicker",
                          "pulseaudio", "network", "battery", "custom/power"],
        "hyprland/workspaces": {"format": "{id}", "on-click": "activate"},
        "hyprland/window": {"format": "{title}", "max-length": 60, "separate-outputs": True},
        "clock": {"format": "{:%H:%M  |  %d/%m/%Y}", "tooltip": False, "on-click": panel},
        "pulseaudio": {
            "format": "{icon}  {volume}%",
            "format-muted": "\uf026  " + t("muted"),
            "format-bluetooth": "\uf294  {volume}%",
            "format-icons": {"default": ["\uf026", "\uf027", "\uf028"]},
            "on-click": "swayosd-client --output-volume mute-toggle",
        },
        "network": {
            "on-click": panel + " Network",
            "format-wifi": "\uf1eb  {signalStrength}%",
            "format-ethernet": "\U000f0200",
            "format-disconnected": "\U000f05aa",
            "tooltip-format-wifi": "{essid}  {ipaddr}",
            "tooltip-format-ethernet": "Ethernet  {ipaddr}",
            "tooltip-format-disconnected": t("Offline"),
        },
        "battery": {
            "on-click": panel + " System",
            "format": "{icon}  {capacity}%",
            "format-charging": "\uf0e7  {capacity}%",
            "format-plugged": "\uf1e6  {capacity}%",
            "format-icons": ["\uf244", "\uf243", "\uf242", "\uf241", "\uf240"],
            "states": {"warning": 25, "critical": 10},
            "tooltip-format": "{capacity}%  {time}",   # the default one is English only
            "format-time": "{H} h {M} min",
        },
        "custom/clipboard": {"format": "\uf0ea", "tooltip-format": t("Clipboard"), "tooltip": True,
                             "on-click": "~/.config/hypr/toggle.sh clipboard"},
        "custom/picker": {"format": "\uf1fb", "tooltip-format": t("Color picker"), "tooltip": True,
                          "on-click": "sleep 0.2; python3 ~/.config/hypr/color-picker.py"},
        "custom/clicker": {"exec": "~/.config/hypr/autoclicker.sh status", "return-type": "json",
                           "format": "{}", "signal": 9, "interval": 5,
                           "on-click": "~/.config/hypr/autoclicker.sh button"},
        "custom/power": {"format": "    ", "tooltip": False,
                         "on-click": "~/.config/hypr/toggle.sh power-menu"},
    }

# the @names are the palette, defined at the top of the written file
WAYBAR_CSS = """
* {
  font-family: "Hack", "Symbols Nerd Font", monospace;
  font-size: 13px;
  font-weight: bold;
  min-height: 0;
  border: none;
  box-shadow: none;
}
window#waybar { background: transparent; color: @text; }
window#waybar.empty #window { background: transparent; }

#clock, #window, #pulseaudio, #network, #battery,
#custom-clipboard, #custom-picker, #custom-clicker, #custom-power {
  background: alpha(@pill, 0.75);
  border-radius: 15px;
  padding: 3px 14px;
}
#custom-clipboard, #custom-picker, #custom-clicker { color: @text; }
#custom-clicker.on { background: #f38ba8; color: @ink; }

/* desktop numbers: white with a dark outline, readable on any wallpaper */
#workspaces { background: alpha(@panel, 0.75); border-radius: 15px; padding: 3px 6px; }
#workspaces button { background: transparent; border-radius: 12px; padding: 0 8px; margin: 0 3px; }
#workspaces button label { color: #ffffff; text-shadow: 0 0 2px #000000, 0 1px 3px #000000; }
#workspaces button.active { background: @accent; padding: 0 14px; }
#workspaces button.active label { color: @ink; text-shadow: none; }

/* power icon instead of text */
#custom-power {
  color: #f38ba8;
  background-image: url("power.svg");
  background-repeat: no-repeat;
  background-position: center;
  background-size: 15px 15px;
  min-width: 14px;
}

#battery.warning:not(.charging) { color: #f9e2af; }
#battery.critical:not(.charging) { color: #f38ba8; }
"""

# ---- templates: mako ----
MAKO = """height=220
max-history=30
default-timeout=5000
layer=overlay
anchor=top-center
outer-margin=10
width=340
padding=14
font=Hack 11
text-alignment=center
background-color=#{panel}cc
text-color=#{text}
border-size=1
border-color=#{accent}
border-radius=16

# do not disturb (bell button in the corner tray); urgent ones still show
[mode=do-not-disturb]
invisible=1

[mode=do-not-disturb urgency=critical]
invisible=0
"""

# ---- templates: swayosd (volume and brightness sliders) ----
SWAYOSD_CONFIG = """[server]
show_percentage = true
top_margin = 0.9
max_volume = 100
"""

SWAYOSD_CSS = """window#osd {{ background: alpha(#{panel}, 0.85); border: 1px solid alpha(#{accent}, 0.45); border-radius: 999px; }}
window#osd image, window#osd label {{ color: #{text}; }}
window#osd progressbar, window#osd segmentedprogress {{ background: transparent; }}
window#osd trough, window#osd segment {{ background: alpha(#{text}, 0.18); }}
window#osd progress, window#osd segment.active {{ background: #{accent}; }}
"""

def write(name, text):
    path = CONFIG / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)

def write_waybar_config():
    """Also used by i18n.py after a language change."""
    write("waybar/config.jsonc",
          "// written by ~/.config/hypr/theme.py: edit the template there\n"
          + json.dumps(waybar_config(), indent=2) + "\n")

def apply(p):
    write("hypr/theme.colors", "".join(f"{k}={v}\n" for k, v in p.items()))
    write("hypr/theme.lua", "return {\n" + "".join(f'  {k} = "{v}",\n' for k, v in p.items()) + "}\n")
    write_waybar_config()
    write("waybar/style.css", "/* written by ~/.config/hypr/theme.py: edit the template there */\n"
          + "".join(f"@define-color {k} #{v};\n" for k, v in p.items()) + WAYBAR_CSS)
    write("mako/config", "# written by ~/.config/hypr/theme.py: edit the template there\n" + MAKO.format(**p))
    write("swayosd/config.toml", "# written by ~/.config/hypr/theme.py: edit the template there\n" + SWAYOSD_CONFIG)
    write("swayosd/style.css", "/* written by ~/.config/hypr/theme.py: edit the template there */\n"
          + SWAYOSD_CSS.format(**p))
    # green, blue and cyan slots follow the theme: prompt and fastfetch use them
    slots = {2: "accent", 10: "bright", 4: "accent2", 12: "accent", 6: "accent", 14: "bright"}
    write("kitty/theme.conf",
          f"background #{p['bg']}\nforeground #{p['text']}\ncursor #{p['accent']}\n"
          f"selection_background #{p['accent']}\nselection_foreground #{p['ink']}\n"
          + "".join(f"color{n} #{p[v]}\n" for n, v in slots.items()))
    names = {2: "green", 4: "blue", 6: "cyan"}
    ansi = "".join(f'\n[colors.{kind}]\n' + "".join(f'{names[n]} = "#{p[slots[n + add]]}"\n' for n in names)
                   for kind, add in (("normal", 0), ("bright", 8)))
    write("alacritty/theme.toml",
          f'[colors.primary]\nbackground = "#{p["bg"]}"\nforeground = "#{p["text"]}"\n'
          f'\n[colors.cursor]\ncursor = "#{p["accent"]}"\ntext = "#{p["ink"]}"\n' + ansi)

def reload():
    for cmd in (["hyprctl", "reload"], ["pkill", "-USR2", "-x", "waybar"],
                ["pkill", "-USR1", "-x", "kitty"], ["makoctl", "reload"],
                ["touch", str(CONFIG / "alacritty" / "alacritty.toml")]):
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass
    # swayosd only reads its style when it starts
    try:
        subprocess.run("pgrep -x swayosd-server >/dev/null && { pkill -x swayosd-server; sleep 0.3; "
                       "setsid -f swayosd-server >/dev/null 2>&1; }", shell=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        pass

def current_wallpaper():
    for line in (CONFIG / "hypr" / "hyprpaper.conf").read_text().splitlines():
        if line.strip().startswith("path"):
            return Path(line.split("=", 1)[1].strip()).expanduser()
    raise ValueError("no wallpaper in hyprpaper.conf")

if __name__ == "__main__":
    picture_ok = False
    try:
        picture = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else current_wallpaper()
        colours = palette(*main_colour(picture))
        picture_ok = True
    except Exception as error:   # the configs must be written even without a picture
        print("Colours not read from the wallpaper:", error)
        colours = load()
    apply(colours)
    reload()
    import autolight
    if picture_ok:
        autolight.update(picture)
