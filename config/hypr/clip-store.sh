#!/usr/bin/env bash
# saves a copy to the history, unless it's private or the history is paused
skip() { cat >/dev/null; exit 0; }
[ -f "${XDG_RUNTIME_DIR:-/tmp}/clipboard-paused" ] && skip
[ "${CLIPBOARD_STATE:-}" = sensitive ] && skip
wl-paste --list-types 2>/dev/null | grep -qx 'x-kde-passwordManagerHint' && skip
exec cliphist store
