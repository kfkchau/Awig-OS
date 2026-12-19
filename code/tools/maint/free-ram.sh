#!/bin/bash
# tools/maint/free-ram.sh — free the host's memory for the lab, at once, any time.
# OWNER RULING, 22 Nov 2026 about 15:05 AEDT, his words in mtr's window:
#   "max fuck kill shit to clean up ram and we have z ram right why fucking wait I need max max max speed!!!!"
#   and then: "keep this fucking in mind carve into your shit brain and make sure you can do this anytime"
# What it does: prints free memory, swap and zram; lists the biggest holders (resident plus swapped);
# stops, by pid with TERM, ONLY the idle desktop apps named in STOP_NAMES below, owned by this user;
# prints the memory again; names any big ROOT process with the one command the owner runs himself.
# It never stops a claude process, the lab guest (qemu), the desktop shell, a test run or anything
# of the work. Usage: bash tools/maint/free-ram.sh [--dry]   (--dry lists and stops nothing)
set -u
DRY=0; [ "${1:-}" = "--dry" ] && DRY=1
STOP_NAMES="gnome-software update-manager tracker-miner-fs-3 tracker-extract-3 evolution-alarm-notify"
me=$(id -un)
mem() { awk '/MemAvailable/{a=$2} /SwapTotal/{t=$2} /SwapFree/{f=$2} END{printf "MemAvailable %d MB, swap used %d MB\n", a/1024, (t-f)/1024}' /proc/meminfo; command -v zramctl >/dev/null && zramctl --noheadings 2>/dev/null | awk '{print "zram " $1 " " $2 " size " $3 " data " $4 " compressed " $5 " real " $6}'; }
echo "BEFORE $(date '+%H:%M:%S')"; mem
echo "BIGGEST HOLDERS (resident + swapped):"
for p in $(ps -eo pid --no-headers); do
  r=$(awk '/VmRSS/{print $2}' /proc/$p/status 2>/dev/null); s=$(awk '/VmSwap/{print $2}' /proc/$p/status 2>/dev/null)
  [ -z "$r" ] && continue; t=$(( (${r:-0} + ${s:-0}) / 1024 )); [ $t -lt 60 ] && continue
  echo "$t MB $p $(ps -o user=,comm= -p $p 2>/dev/null)"
done | sort -rn | head -15
stopped=0
for n in $STOP_NAMES; do
  for p in $(pgrep -u "$me" -x "$n" 2>/dev/null; pgrep -u "$me" -f "/usr/bin/$n" 2>/dev/null); do
    c=$(ps -o comm= -p $p 2>/dev/null) || continue
    case "$c" in *claude*|*qemu*|gnome-shell|Xorg) continue;; esac
    if [ $DRY -eq 1 ]; then echo "WOULD STOP $p $c"; else kill -TERM "$p" 2>/dev/null && echo "STOPPED $p $c" && stopped=$((stopped+1)); fi
  done
done
[ $DRY -eq 0 ] && [ $stopped -gt 0 ] && sleep 5
echo "AFTER $(date '+%H:%M:%S') (stopped $stopped)"; mem
ps -eo user=,pid=,rss=,comm= | awk '$1=="root" && $3>80000 {print "ROOT HOLDER " $4 " pid " $2 " rss " int($3/1024) " MB: the owner'"'"'s act, never a seat'"'"'s"}'
pgrep -u root -x llama-server >/dev/null && echo "  llama-server (snap gemma4): the owner runs: sudo snap stop gemma4"

# ADDENDUM 6 Dec 2026 (mgr; owner: "fuckkng clean memory up many times ... write down how you did it"): THE MOST
# EFFECTIVE STEP, run by hand and now by this tool: ask the kernel to push the COLD pages of the user's own processes
# to swap/zram through the user service's cgroup, three to six rounds, no kill, no window closed. It raised
# MemAvailable from about 2,300 MB to about 4,000 MB in six rounds on 6 Dec (swap 3.9 GB to 5.7 GB of 20 GB):
#   for i in 1 2 3 4 5 6; do echo 3000M > /sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/memory.reclaim; sleep 3; done
# (only the user@1000.service file is writable by this user; user-1000.slice is not). Pages come back from disk on use.
if [ "${1:-}" != "--dry" ]; then
  RF=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/memory.reclaim
  if [ -w "$RF" ]; then
    echo "RECLAIM: cold pages of this user's processes to swap (6 rounds)"
    for i in 1 2 3 4 5 6; do echo 3000M > "$RF" 2>/dev/null; sleep 3; done
    echo "AFTER RECLAIM $(date '+%H:%M:%S')"; mem
  fi
fi
exit 0
