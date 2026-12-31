#!/usr/bin/env python3
"""Where is the RAM going?  sudo python3 ram-report.py"""
import collections, glob, os

def fields(path):
    out = {}
    for line in open(path):
        parts = line.split()
        if len(parts) > 1 and parts[1].isdigit():
            out[parts[0].rstrip(":")] = int(parts[1]) / 1024   # MB
    return out

mem = fields("/proc/meminfo")
apps, count, unreadable = collections.Counter(), collections.Counter(), 0
for d in glob.glob("/proc/[0-9]*"):
    try:
        if not open(d + "/cmdline", "rb").read():
            continue                                          # kernel thread
        args = open(d + "/cmdline", "rb").read().decode(errors="replace").split("\0")
        name = os.path.basename(args[0].split(" ")[0])
        if name.startswith(("python", "bash")):               # show which script it is
            name += " " + next((os.path.basename(a) for a in args[1:] if a.endswith((".py", ".sh"))), "")
        pss = fields(d + "/smaps_rollup")["Pss"]
    except (OSError, KeyError):
        unreadable += 1
        continue
    apps[name] += pss
    count[name] += 1

print(f"Total {mem['MemTotal']:.0f} MB, used {mem['MemTotal'] - mem['MemAvailable']:.0f} MB "
      f"(file cache that can be freed is not counted)\n")
print("Programs (shared memory split fairly between them):")
for name, mb in apps.most_common(20):
    print(f"  {mb:7.0f} MB  {name}  x{count[name]}")
print(f"  {sum(apps.values()):7.0f} MB  ALL PROGRAMS")
if unreadable:
    print(f"  ({unreadable} processes could not be read, run with sudo)")
print("\nOutside programs:")
for key in ("Shmem", "SUnreclaim", "KernelStack", "PageTables"):
    print(f"  {mem.get(key, 0):7.0f} MB  {key}")
for f in glob.glob("/sys/class/drm/card*/device/mem_info_*_used"):
    print(f"  {int(open(f).read()) / 2**20:7.0f} MB  GPU {os.path.basename(f)}")
for line in open("/proc/mounts"):
    dev, path, kind = line.split()[:3]
    if kind == "tmpfs":
        try:
            v = os.statvfs(path)
        except OSError:
            continue
        used = (v.f_blocks - v.f_bfree) * v.f_frsize / 2**20
        if used > 50:
            print(f"  {used:7.0f} MB  files kept in RAM at {path}")
