#!/usr/bin/env bash
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
#
# RUNHOST — a host-side shell tool that runs a list of test modules one after another
# through the one-line runner (tools/test/run.py), keeps its working file OUTSIDE the synced
# tree, copies that file in ONCE at the end, and counts pass lines against zero return codes
# so a lost line cannot pass unseen. Plan: planning/exec/C9-MAINT-42-CURE-A-*.md. Definitive:
# planning/method/BATCH-LOG-LAW.md.
#
#   runhost.sh MODULES-FILE OUT-FILE        (the call shape of the loop it replaces)
#
# WHY. A loop that redirects the runner's output onto a tracked file of the synced tree holds
# a descriptor on that file for the whole module. The sync cycle's `git pull --rebase
# --autostash` gives the path a new inode; the runner's line goes to the unlinked old file:
# code 0, no line, no error. This tool never holds a descriptor on a file of the tree.
#
#   1 the working file is made by mktemp under $TMPDIR (default /tmp; a $TMPDIR that lies
#     inside the repo root falls back to /tmp, as run.py's state file does)
#   2 per module the runner's output is CAPTURED in a variable and appended, with the line
#     `rc=N <module>`, to the working file in ONE short append by path
#   3 after the last module it COUNTS: `^PASS ` and `^NOTHING TO RE-RUN` lines against `^rc=0 `
#     lines, and prints `COUNT pass_lines=P rc0_lines=C -> MATCH` or `-> MISMATCH lost=N`
#     (a FAIL block carries rc=1 and is not counted); on a mismatch it also prints one
#     `LOST <module>` line for each module that ended at code 0 with no pass line before it
#     and then the records: `RECORDS records=R modules=M -> MATCH` or `-> MISMATCH missing=N`, R the
#     `rc=N <module>` lines written, M the non-empty lines of MODULES-FILE; a module with no record
#     is named by a `LOST <module>` line (this catches the pass line and the rc line of one module
#     vanishing together, which the pass-against-codes ratio cannot see; board :7666)
#   4 it COPIES the working file to OUT-FILE once (a sibling temp name, then a rename, so an
#     interrupted batch never leaves a half-written OUT-FILE) and removes the working file
#   5 exit 0 on MATCH, 1 on MISMATCH, 2 bad call, 3 the copy failed (working file kept),
#     130 interrupted (no OUT-FILE written, working file kept)
#
# It takes no lock and runs no sweep. Test-only overrides: AWIGOS_RUNHOST_ROOT (the repo root,
# default this tool's own) and AWIGOS_RUNHOST_RUN (the runner command, default
# `python3 tools/test/run.py`, run from the root).
# RESIDUAL: the final copy and each short append are still one open-write-close; a stash
# landing in those microseconds can cost a line, and the count then says so.
set -u

usage() { echo "usage: runhost.sh MODULES-FILE OUT-FILE" >&2; exit 2; }
[ $# -eq 2 ] || usage
[ -f "$1" ] || { echo "runhost: no modules file: $1" >&2; exit 2; }
mods=$(readlink -f -- "$1")
out=$(readlink -m -- "$2")
[ -d "$(dirname -- "$out")" ] || { echo "runhost: no folder for the out-file: $out" >&2; exit 2; }

here=$(cd "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(readlink -f -- "${AWIGOS_RUNHOST_ROOT:-$here/../..}")
read -r -a runcmd <<< "${AWIGOS_RUNHOST_RUN:-python3 tools/test/run.py}"

# 1  the working file: outside the repo root, always
base=$(readlink -f -- "${TMPDIR:-/tmp}" 2>/dev/null) || base=/tmp
case "$base/" in "$root"/*) base=/tmp ;; esac
[ -d "$base" ] && [ -w "$base" ] || base=/tmp
work=$(mktemp "$base/awigos-runhost.XXXXXX") || { echo "runhost: cannot make the working file under $base" >&2; exit 2; }

n=0
on_interrupt() {
  echo "INTERRUPTED after $n module(s): no out-file written; the working file is kept at $work" >&2
  exit 130
}
trap on_interrupt INT TERM

cd "$root" || { echo "runhost: no repo root: $root" >&2; exit 2; }

# 2  capture, then ONE short append by path; no descriptor is held for the module
while IFS= read -r m || [ -n "$m" ]; do
  [ -z "$m" ] && continue
  n=$((n + 1))
  captured=$("${runcmd[@]}" "$m" 2>&1 < /dev/null); rc=$?
  rec="rc=$rc $m"
  [ -n "$captured" ] && rec="$captured"$'\n'"$rec"
  printf '%s\n' "$rec" >> "$work"
done < "$mods"
echo ALL-DONE >> "$work"

# 3  the count: pass lines against zero codes
p=$(grep -cE '^(PASS |NOTHING TO RE-RUN)' "$work")
c=$(grep -c '^rc=0 ' "$work")
if [ "$p" -eq "$c" ]; then
  line="COUNT pass_lines=$p rc0_lines=$c -> MATCH"; verdict=0
else
  line="COUNT pass_lines=$p rc0_lines=$c -> MISMATCH lost=$((c - p))"; verdict=1
fi
echo "$line" >> "$work"
lost=""
if [ "$verdict" -ne 0 ]; then
  lost=$(awk '/^rc=0 /{ if (prev !~ /^(PASS |NOTHING TO RE-RUN)/) print "LOST " substr($0, 6) } { prev = $0 }' "$work")
  [ -n "$lost" ] && printf '%s\n' "$lost" >> "$work"
fi

# 3b the records: one `rc=N <module>` line per module of the file this tool was given. The ratio above cannot see a record whose pass line
#    and rc line vanish together (both sides fall at once); the modules file, the tool's own input, can.
modcount=$(grep -c . "$mods")
reccount=$(grep -cE '^rc=[0-9]+ ' "$work")
rlost=""
if [ "$reccount" -eq "$modcount" ]; then
  rline="RECORDS records=$reccount modules=$modcount -> MATCH"
else
  rline="RECORDS records=$reccount modules=$modcount -> MISMATCH missing=$((modcount - reccount))"; verdict=1
  rlost=$(awk 'NR == FNR { if ($0 ~ /^rc=[0-9]+ /) { sub(/^rc=[0-9]+ /, ""); have[$0]++ } next }
               length($0) { if (have[$0] > 0) have[$0]--; else print "LOST " $0 }' "$work" "$mods")
fi
echo "$rline" >> "$work"
[ -n "$rlost" ] && printf '%s\n' "$rlost" >> "$work"

# 4  one copy into place, then the working file goes
tmpout="$out.runhost-$$"
if cp "$work" "$tmpout" && mv -f "$tmpout" "$out"; then
  rm -f "$work"
else
  rm -f "$tmpout"
  echo "runhost: COPY-FAILED to $out; the working file is kept at $work" >&2
  echo "$line"
  echo "$rline"
  exit 3
fi

echo "$line"
[ -n "$lost" ] && printf '%s\n' "$lost"
echo "$rline"
[ -n "$rlost" ] && printf '%s\n' "$rlost"
exit "$verdict"
