#!/usr/bin/env bash
# bash release.sh          check every script, then build ../hyprland-setup.zip
# bash release.sh --check  only check
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")"
case "${1:-}" in ""|--check) ;; *) echo "Use: bash release.sh [--check]"; exit 2 ;; esac
command -v luac >/dev/null || { echo "luac is missing: sudo pacman -S lua"; exit 1; }
failed=0

while IFS= read -r -d '' f; do
    case "$f" in
        *.py|./bin/halocline)   # compile() leaves no __pycache__ in the release
            python3 -c 'import sys; compile(open(sys.argv[1], "rb").read(), sys.argv[1], "exec")' "$f" ;;
        *.sh)      bash -n "$f" ;;
        *.lua)     luac -p "$f" ;;
        *PKGBUILD) bash -n "$f" ;;
    esac || { echo "FAILED: $f"; failed=1; }
done < <(find . -type f -print0)

[ "$failed" = 0 ] || { echo "Checks failed, no zip written."; exit 1; }
echo "All checks passed."
[ "${1:-}" = "--check" ] && exit 0

python3 - <<'PY'
import os, zipfile
root = os.getcwd(); name = os.path.basename(root)
target = os.path.join(os.path.dirname(root), "hyprland-setup.zip")
with zipfile.ZipFile(target + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in ("__pycache__", ".git"))
        for f in sorted(files):
            path = os.path.join(folder, f)
            z.write(path, os.path.join("hyprland-setup", os.path.relpath(path, root)))
os.replace(target + ".tmp", target)
print("Wrote", target)
PY
