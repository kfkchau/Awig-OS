#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: maintenance ·
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
#
# MEMORY-HYGIENE — a host-side script that reads the memory state of the machine
# that runs the lab guest, ends the leaked `sleep infinity` helpers of ONE named
# service, and appends ONE line to its log. Owner order of 2026-10-18 (keeping the
# RAM free is "just good hygiene", asked for mechanically, "auto trigger after the
# work", and no model needed each time). Definitive: planning/method/MEMORY-HYGIENE-LAW.md
# and the plan planning/exec/C9-MAINT-47-*.md.
#
# TWO ACTS AND ONE WARNING.
#   (a) MEASURE, always, read-only: MemAvailable, zram's data / compressed / total, each
#       qemu-system process's resident and swapped memory, the five largest resident
#       processes, the count of leaked helpers. One line to the log.
#   (b) END the leaked helpers: processes named exactly `sleep` with the single argument
#       `infinity` whose cgroup is claude-keepawake.service, ALL BUT THE NEWEST ONE (latest
#       start time, then highest pid). Nothing else is ever signalled. Each pid is
#       re-read (name, arguments, cgroup, start time) immediately before the signal and
#       skipped, with the skip logged, on any mismatch (a pid can die and be reused between
#       the listing and the act). Both of mgr's locks are tried first; either held, and
#       nothing is ended.
#   (c) WARN, never act: the lab VM's swapped memory above 2 GiB, or MemAvailable under
#       1.5 GiB with no boot lock held, writes RESTART-THE-LAB-GUEST-AT-THE-NEXT-GAP.
#       The restart is a boot: it stays mgr's act.
#
# Never needs root. Never starts or stops a boot. Never signals anything but the selected
# helper. Idempotent. Usage:
#   memory-hygiene.sh [--dry-run] [--after-gate] [--waited <seconds>]
# Environment overrides (the disk script's AWIGOS_HYGIENE_LOG form): AWIGOS_MEMHYG_LOG,
# AWIGOS_MEMHYG_SWEEP_LOCK, AWIGOS_MEMHYG_BOOT_LOCK, AWIGOS_MEMHYG_SERVICE, AWIGOS_MEMHYG_PROC,
# AWIGOS_MEMHYG_ZRAM_MMSTAT.
set -u
export LC_ALL=C

LOG="${AWIGOS_MEMHYG_LOG:-<HOME>/Documents/Claude/apps/gov-os/planning/method/MEMORY-HYGIENE.log}"
SWEEP_LOCK="${AWIGOS_MEMHYG_SWEEP_LOCK:-/tmp/awigos-sweep.lock}"
BOOT_LOCK="${AWIGOS_MEMHYG_BOOT_LOCK:-/tmp/awigos-body-boot.lock}"
SERVICE="${AWIGOS_MEMHYG_SERVICE:-claude-keepawake.service}"
PROC="${AWIGOS_MEMHYG_PROC:-/proc}"
ZRAM_MMSTAT="${AWIGOS_MEMHYG_ZRAM_MMSTAT:-/sys/block/zram0/mm_stat}"
WARN_TOKEN="RESTART-THE-LAB-GUEST-AT-THE-NEXT-GAP"
WARN_SWAP_MIB=2048        # lab VM swapped memory above this (2 GiB)
WARN_AVAIL_MIB=1536       # MemAvailable under this (1.5 GiB), with no boot lock held

ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }

# ---------------------------------------------------------------- readers (read-only)
# cgroup path of a pid (cgroup v2: the part after "0::"); empty if unreadable.
cgroup_of() { sed -n 's/^0:://p' "$PROC/$1/cgroup" 2>/dev/null | head -n 1; }

# start time of a pid in clock ticks (field 22 of stat, read after the LAST ')' so a comm with
# spaces or parentheses cannot shift the fields); empty if unreadable.
proc_start() {
  local s
  s=$(cat "$PROC/$1/stat" 2>/dev/null) || return 1
  s=${s##*) }
  set -- $s
  printf '%s' "${20:-}"
}

# the process listing the selector reads: one line per process whose comm is `sleep`, tab separated:
#   pid  start_ticks  comm  cgroup  args
proc_listing() {
  local d p comm args st
  for d in "$PROC"/[0-9]*; do
    p=${d##*/}
    { read -r comm < "$d/comm"; } 2>/dev/null || continue
    [ "$comm" = "sleep" ] || continue
    args=$({ tr '\0' ' ' < "$d/cmdline"; } 2>/dev/null) || continue
    args=${args% }
    st=$(proc_start "$p") || continue
    printf '%s\t%s\t%s\t%s\t%s\n' "$p" "$st" "$comm" "$(cgroup_of "$p")" "$args"
  done
}

# ---------------------------------------------------------------- the selector (pure)
# stdin: a listing (tab separated: pid, start_ticks, comm, cgroup, args). stdout: one line per helper,
#   KEEP<TAB>pid<TAB>start    the newest (latest start, then highest pid): the service's legitimate one
#   END<TAB>pid<TAB>start     every other
# A helper is a process named exactly `sleep`, whose arguments are exactly `infinity`, and whose cgroup's
# last component is exactly the service. Anything else in the listing is ignored.
select_leaked() {
  awk -F'\t' -v svc="$SERVICE" '
    function base(p,  n, a) { n = split(p, a, "/"); return a[n] }
    $3 == "sleep" && $5 == "sleep infinity" && base($4) == svc && $1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ {
      n++; pid[n] = $1; st[n] = $2
    }
    END {
      newest = 0
      for (i = 1; i <= n; i++) {
        if (!newest || st[i] + 0 > st[newest] + 0 || (st[i] + 0 == st[newest] + 0 && pid[i] + 0 > pid[newest] + 0)) newest = i
      }
      for (i = 1; i <= n; i++) {
        if (i == newest) print "KEEP\t" pid[i] "\t" st[i]
        else print "END\t" pid[i] "\t" st[i]
      }
    }'
}

# the identity re-read immediately before a signal: 0 only if the pid still is the listed helper.
still_same() {
  local pid=$1 start=$2 comm args cg st
  { read -r comm < "$PROC/$pid/comm"; } 2>/dev/null || return 1
  [ "$comm" = "sleep" ] || return 1
  args=$({ tr '\0' ' ' < "$PROC/$pid/cmdline"; } 2>/dev/null) || return 1
  args=${args% }
  [ "$args" = "sleep infinity" ] || return 1
  cg=$(cgroup_of "$pid")
  [ "${cg##*/}" = "$SERVICE" ] || return 1
  st=$(proc_start "$pid") || return 1
  [ "$st" = "$start" ] || return 1
  return 0
}

# the one place a signal is sent: plain TERM to ONE positive pid, and only against the real /proc.
signal_helper() {
  [ "$PROC" = "/proc" ] || return 1
  kill -TERM -- "$1" 2>/dev/null
}

# stdin: the selector's output. args: dry (1|0), locks_ok (0 = both locks taken). Sets HELPERS, KEPT, WOULD, ENDED, SKIPPED.
# With --dry-run it lists and ends nothing; with a lock held it ends nothing; otherwise each END pid is re-read
# (still_same) and signalled only if it still is the listed helper.
end_selected() {
  local dry=$1 locks_ok=$2 kind pid start
  HELPERS=0; KEPT="-"; WOULD=""; ENDED=""; SKIPPED=""
  while IFS=$'\t' read -r kind pid start; do
    [ -n "${kind:-}" ] || continue
    HELPERS=$((HELPERS + 1))
    if [ "$kind" = "KEEP" ]; then KEPT=$pid; continue; fi
    WOULD="${WOULD:+$WOULD,}$pid"
    if [ "$dry" -eq 1 ]; then
      echo "WOULD-END pid=$pid start_ticks=$start"
      continue
    fi
    if [ "$locks_ok" -ne 0 ]; then continue; fi
    if still_same "$pid" "$start"; then
      if signal_helper "$pid"; then ENDED="${ENDED:+$ENDED,}$pid"; else SKIPPED="${SKIPPED:+$SKIPPED,}$pid:signal-refused"; fi
    else
      SKIPPED="${SKIPPED:+$SKIPPED,}$pid:identity-changed"
      echo "SKIPPED pid=$pid: identity changed since the listing"
    fi
  done
}

# the warning rule (pure). args: lab-VM swapped MiB, MemAvailable MiB, boot-lock-held (1|0). prints the token or nothing.
warn_for() {
  local swap=$1 avail=$2 bootheld=$3
  if [ "$swap" -gt "$WARN_SWAP_MIB" ] || { [ "$avail" -lt "$WARN_AVAIL_MIB" ] && [ "$bootheld" -ne 1 ]; }; then
    printf '%s' "$WARN_TOKEN"
  fi
}

# ---------------------------------------------------------------- locks
# Try flock -n on the sweep lock first, then the boot lock (a sweep can hold the first while the second is free).
# The descriptors stay open (and the locks held) until the script exits. Sets LOCKS to free | held:sweep | held:boot |
# unavailable:sweep | unavailable:boot, and BOOT_HELD to 1 when the boot lock is held.
LOCKS="free"
BOOT_HELD=0
take_locks() {
  LOCKS="free"; BOOT_HELD=0
  { exec 8>>"$SWEEP_LOCK"; } 2>/dev/null || { LOCKS="unavailable:sweep"; return 1; }
  if ! flock -n 8; then LOCKS="held:sweep"; fi
  { exec 9>>"$BOOT_LOCK"; } 2>/dev/null || { [ "$LOCKS" = "free" ] && LOCKS="unavailable:boot"; return 1; }
  if ! flock -n 9; then BOOT_HELD=1; [ "$LOCKS" = "free" ] && LOCKS="held:boot"; fi
  [ "$LOCKS" = "free" ]
}

# ---------------------------------------------------------------- measure
meminfo_kb() { awk -v k="$1:" '$1 == k { print $2; exit }' "$PROC/meminfo" 2>/dev/null; }

# one pass over every status file: R<TAB>pid<TAB>name<TAB>rss_kb<TAB>swap_kb. grep -H (not awk on the file list): a process
# that exits between the glob and the read must cost one skipped file, not the whole pass.
status_pass() {
  grep -H -E '^(Name|VmRSS|VmSwap):' "$PROC"/[0-9]*/status 2>/dev/null | awk -F':' '
    { path = $1; key = $2; val = $0; sub(/^[^:]*:[^:]*:[ \t]*/, "", val)
      pid = path; sub(/\/status$/, "", pid); sub(/.*\//, "", pid)
      if (key == "Name") nm[pid] = val
      else if (key == "VmRSS") { split(val, a, " "); rss[pid] = a[1] }
      else if (key == "VmSwap") { split(val, a, " "); sw[pid] = a[1] } }
    END { for (p in rss) printf "R\t%s\t%s\t%d\t%d\n", p, nm[p], rss[p], sw[p] + 0 }'
}

# ---------------------------------------------------------------- main
main() {
  local dry=0 aftergate=0 waited="-" mode
  while [ $# -gt 0 ]; do
    case "$1" in
      --dry-run) dry=1 ;;
      --after-gate) aftergate=1 ;;
      --waited)
        shift
        case "${1:-}" in ''|*[!0-9.]*) echo "memory-hygiene: --waited needs a number of seconds" >&2; return 2 ;; esac
        waited=$1 ;;
      *) echo "usage: memory-hygiene.sh [--dry-run] [--after-gate] [--waited <seconds>]" >&2; return 2 ;;
    esac
    shift
  done
  mode="run"
  if [ "$dry" -eq 1 ] && [ "$aftergate" -eq 1 ]; then mode="dry-run+after-gate"
  elif [ "$dry" -eq 1 ]; then mode="dry-run"
  elif [ "$aftergate" -eq 1 ]; then mode="after-gate"; fi

  take_locks
  local locks_ok=$?

  # ---- (a) measure
  local avail_kb total_kb swapt_kb swapf_kb avail_mib total_mib swap_used_mib
  avail_kb=$(meminfo_kb MemAvailable); total_kb=$(meminfo_kb MemTotal)
  swapt_kb=$(meminfo_kb SwapTotal); swapf_kb=$(meminfo_kb SwapFree)
  avail_mib=$(( ${avail_kb:-0} / 1024 )); total_mib=$(( ${total_kb:-0} / 1024 ))
  swap_used_mib=$(( (${swapt_kb:-0} - ${swapf_kb:-0}) / 1024 ))

  local zdata="-" zcompr="-" ztotal="-" z1 z2 z3 zrest
  if [ -r "$ZRAM_MMSTAT" ]; then
    { read -r z1 z2 z3 zrest < "$ZRAM_MMSTAT"; } 2>/dev/null && { zdata=$(( z1 / 1048576 )); zcompr=$(( z2 / 1048576 )); ztotal=$(( z3 / 1048576 )); }
  fi

  local pass qemu top5 qemu_swap_mib=0
  pass=$(status_pass)
  qemu=$(printf '%s\n' "$pass" | awk -F'\t' '$3 ~ /^qemu-system/ { printf "%s%s:%d/%d", (c++ ? "," : ""), $2, $4 / 1024, $5 / 1024; s += $5 } END { if (!c) printf "none"; printf "\t%d", s / 1024 }')
  qemu_swap_mib=${qemu##*$'\t'}; qemu=${qemu%$'\t'*}
  top5=$(printf '%s\n' "$pass" | sort -t$'\t' -k4,4nr | head -n 5 | awk -F'\t' '{ gsub(/[ \t]/, "_", $3); printf "%s%s:%s:%d", (NR > 1 ? "," : ""), $3, $2, $4 / 1024 }')
  # an empty pass is a read that failed, never "no processes": say so rather than log a false none
  if [ -z "$pass" ]; then qemu="unreadable"; top5="unreadable"; fi

  # ---- (b) select, then end
  local listing sel
  listing=$(proc_listing)
  sel=$(printf '%s\n' "$listing" | select_leaked)
  end_selected "$dry" "$locks_ok" <<< "$sel"

  local after_n
  after_n=$(proc_listing | select_leaked | awk -F'\t' '$1 == "END" { n++ } END { print n + 0 }')

  # ---- (c) warn
  local warn
  warn=$(warn_for "$qemu_swap_mib" "$avail_mib" "$BOOT_HELD")

  local line
  line="$(ts) mode=$mode waited_s=$waited mem_avail_mib=$avail_mib mem_total_mib=$total_mib swap_used_mib=$swap_used_mib zram_data_mib=$zdata zram_compr_mib=$zcompr zram_total_mib=$ztotal qemu=$qemu qemu_swap_mib=$qemu_swap_mib top5=${top5:--} helpers=$HELPERS kept=$KEPT would_end=${WOULD:--} ended=${ENDED:--} skipped=${SKIPPED:--} leaked_after=$after_n locks=$LOCKS warn=${warn:-none}"
  printf '%s\n' "$line"
  printf '%s\n' "$line" >> "$LOG" 2>/dev/null || echo "memory-hygiene: could not append to $LOG" >&2
  return 0
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  main "$@"
  exit $?
fi
