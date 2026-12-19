#!/usr/bin/env bash
# THE CLOSE RUN, ONE SCRIPT (owner's word 'go all', 11 Dec 2026, on mtr's list: the verifier's work as a
# command script). DRAFT FOR mgr's READ, then archi's (the owner's ruling of 19 Nov: a change of how a bot
# works goes in after the other bots read it). It runs, in order and never two at once, the checks of a
# part's close that mgr has written by hand for each part (his scratch close scripts of 10 and 11 Dec):
#   (1) the chain run at a commit, under the one lock (only with --make);
#   (2) the three measures over the made copy: the comparison's first acts and later classes, and the
#       scenario run (each under the measure lock);
#   (3) the constitution's math: the two modules;
#   (4) the old modules of each tool that the part changed (git diff --name-only BASE HEAD under tools/,
#       each test module that names a changed module's file name);
#   (5) the long gate-loop module, nice, last;
#   (6) the owner's page of the 291 checks, made again from (2)'s result files.
# Each step writes its output and exit code into OUT and one line into OUT/STEPS.txt. It reads and runs; it
# edits no file of the tree. A step that fails does not stop the next: the summary names each rc.
#
# Usage: bash tools/maint/close-run.sh --out DIR (--copy FOLDER --combined FILE | --make COMMIT) --base COMMIT [--skip-gl1] [--base-reds FILE] [--measures-only] [--measures-anyway]
# mgr's six changes of his read (board :13433) are in: the scenario folder made; the math, the old modules and gl1 under the one lock;
# the copy's check; the old modules found by their import of a changed tool; each red named base or NEW from --base-reds.
#   --copy   the made copy's folder (the one that holds carry/experiment/shell/copy)
#   --make   make the copy at COMMIT first (stick_copy.py make), then find it
#   --base   the part's base commit, for the list of changed tools
#   OUT must lie outside the repository (long runs write outside it).
set -u
R0=<HOME>/Documents/Claude/apps/gov-os
REC=<HOME>/Documents/Claude/kept-recordings/sw6e-second-run
LOCK=${MEASURE_LOCK:-/tmp/claude-1000/-home-kelvin-Documents-Claude-apps-gov-os/5562077e-c223-4304-a7b5-e7701ab96e01/scratchpad/measure.lock}          # the one lock mgr's runs take today: never two measures at once
OUT=""; COPY=""; MAKE=""; BASE=""; SKIPGL1=0; BASEREDS=""; COMBINED=""; MEASURESONLY=0; MEASURESANYWAY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --out) OUT=$2; shift 2;; --copy) COPY=$2; shift 2;; --make) MAKE=$2; shift 2;;
    --base) BASE=$2; shift 2;; --skip-gl1) SKIPGL1=1; shift;; --base-reds) BASEREDS=$2; shift 2;; --combined) COMBINED=$2; shift 2;; --measures-only) MEASURESONLY=1; shift;; --measures-anyway) MEASURESANYWAY=1; shift;; *) echo "close-run: unknown $1"; exit 2;;
  esac
done
[ -n "$OUT" ] && [ -n "$BASE" ] && { [ -n "$COPY" ] || [ -n "$MAKE" ]; } || { echo "close-run: --out, --base and --copy or --make are required"; exit 2; }
case "$(realpath -m "$OUT")" in "$R0"*) echo "close-run: OUT must lie outside the repository"; exit 2;; esac
mkdir -p "$OUT" || exit 2
cd "$R0" || exit 2
log() { echo "$(date +%T) $*" | tee -a "$OUT/STEPS.txt"; }
log "START head $(git rev-parse --short HEAD) base $BASE loop $(sha256sum tools/constitution/loop.py | cut -c1-8) side $(sha256sum planning/method/AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv | cut -c1-8)"

if [ -n "$MAKE" ]; then
  # MENDED 12 Dec 00:40 (mtr): the copy is made in OUT/made with its work folder KEPT in OUT/work, because the comparison reads the
  # chain's round table run/COMBINED-TABLE.txt from that work folder; the one place's make removed its work folder, and part 4's
  # first close run (12 Dec 00:16) failed 'first' and 'later' on the missing table.
  flock -o "$LOCK" python3 -I tools/probe/stick_copy.py make --commit "$MAKE" --work "$OUT/work" > "$OUT/make.out" 2>&1; log "make rc=$?"          # MENDED 12 Dec 07:10 (mtr): the copy in THE ONE PLACE (old modules look it up there), its work folder kept in OUT/work
  python3 -I tools/probe/stick_copy.py find --commit "$MAKE" > "$OUT/find.out" 2>&1; log "find rc=$?"
  COPY=$(tail -1 "$OUT/find.out" | tr -d '[:space:]'); [ -d "$COPY" ] || { log "STOP: find gave no folder (see find.out)"; exit 3; }
  [ -n "$COMBINED" ] || COMBINED="$OUT/work/run/COMBINED-TABLE.txt"
fi
[ -n "$COMBINED" ] && [ -f "$COMBINED" ] || { log "STOP: no round table for the comparison (give --combined FILE: a chain work folder's run/COMBINED-TABLE.txt)"; exit 3; }
log "combined $COMBINED sha $(sha256sum "$COMBINED" | cut -c1-8)"
K="$COPY/carry/experiment/shell/copy"
[ -d "$K" ] || { log "STOP: no copy at $K"; exit 3; }
log "copy $COPY"
if [ -n "$MAKE" ]; then python3 -I tools/probe/stick_copy.py check --commit "$MAKE" --dir "$COPY" --by-seed > "$OUT/check.out" 2>&1; else python3 -I tools/probe/stick_copy.py check --commit HEAD --dir "$COPY" --by-seed > "$OUT/check.out" 2>&1; fi; log "check rc=$? $(tail -1 "$OUT/check.out" | cut -c1-90)"          # mgr's read (4), board :13433
mkdir -p "$OUT/scen" "$OUT/first" "$OUT/later"          # mgr's read (1): the scenario run's --write folder must exist


if [ "$MEASURESONLY" = 1 ]; then SKIPGL1=1; fi
for m in $( [ "$MEASURESONLY" = 1 ] || echo test_awigos_laws_over_random_records test_awigos_foundation_words ); do
  flock -o "$LOCK" python3 tools/test/run.py "tests/$m.py" > "$OUT/math-$m.out" 2>&1;          # mgr's read (2): under the one lock
  log "math $m rc=$? $(head -1 "$OUT/math-$m.out" | cut -c1-90)"
done

[ "$MEASURESONLY" = 1 ] && : > "$OUT/changed-tools.txt" || git diff --name-only "$BASE" HEAD -- tools/ | sed -n 's#.*/\([^/]*\)\.py$#\1#p' | sort -u > "$OUT/changed-tools.txt"
: > "$OUT/old-modules.txt"
# mgr's read (5): a module that IMPORTS the tool, not one that names the word in a comment
while read -r t; do grep -l -E "^[[:space:]]*(from ([A-Za-z0-9_]+\.)*$t import|from [A-Za-z0-9_.]+ import ([A-Za-z0-9_, ]*, *)?$t\b|import ([A-Za-z0-9_.]+\.)?$t\b|$t = importlib|spec_from_file_location\([^)]*$t\.py)" tests/test_*.py 2>/dev/null; done < "$OUT/changed-tools.txt" | sort -u > "$OUT/old-modules.txt"
log "changed tools $(wc -l < "$OUT/changed-tools.txt"); old modules $(wc -l < "$OUT/old-modules.txt")"
while read -r f; do
  m=$(basename "$f" .py); [ "$m" = test_awigos_gl1_gate_loop ] && continue
  flock -o "$LOCK" python3 tools/test/run.py "$f" > "$OUT/mod-$m.out" 2>&1; echo "$m rc=$? $(head -1 "$OUT/mod-$m.out" | cut -c1-90)" >> "$OUT/MODULES.txt"          # mgr's read (3): under the one lock
  grep -E "^(FAIL|ERROR): " "$OUT/mod-$m.out" | while read -r _ tn _; do if [ -n "$BASEREDS" ] && grep -q -x "$m $tn" "$BASEREDS"; then echo "  $m $tn base" >> "$OUT/REDS.txt"; else echo "  $m $tn NEW" >> "$OUT/REDS.txt"; fi; done          # mgr's read (6): each red named base or NEW (BASE-REDS: 'module test' a line)
done < "$OUT/old-modules.txt"
log "old modules done: $(grep -c 'rc=0' "$OUT/MODULES.txt" 2>/dev/null || echo 0) pass of $(wc -l < "$OUT/MODULES.txt" 2>/dev/null || echo 0)"

if [ "$SKIPGL1" = 0 ]; then
  flock -o "$LOCK" nice python3 tools/test/run.py tests/test_awigos_gl1_gate_loop.py > "$OUT/gl1.out" 2>&1; log "gl1 rc=$? $(head -1 "$OUT/gl1.out" | cut -c1-90)"
fi

# THE MEASURES COME LAST (mtr, 12 Dec, on the owner's order "aggressively look at test legitimacy from a governed point of view,
# remove step that is not quality justified"): the math, the old modules and gl1 run first; a NEW red that is no pin stops the close
# BEFORE the 60 minutes of comparison, which must run again after any fix anyway (part 4 ran it three times on 11-12 Dec).
NEWREDS=$( [ -f "$OUT/REDS.txt" ] && grep -c " NEW$" "$OUT/REDS.txt" || echo 0 )
if [ -n "$BASEREDS" ] && [ "$NEWREDS" -gt 0 ] && [ "$MEASURESANYWAY" = 0 ]; then
  log "STOP BEFORE THE MEASURES: $NEWREDS NEW reds (REDS.txt); class each as a pin or a moved behavior, mend, then run again (--measures-anyway runs them now)"
else
  flock -o "$LOCK" python3 -I tools/constitution/sw6e_comparison.py first --copy "$K" --recorded "$REC" --combined "$COMBINED" --out "$OUT/first" --work "$OUT/w-first" > "$OUT/first.out" 2>&1; log "first rc=$?"
  flock -o "$LOCK" python3 -I tools/constitution/scenarios.py --second --copy "$K" --write "$OUT/scen" > "$OUT/scen.out" 2>&1; log "scen rc=$?"
  flock -o "$LOCK" python3 -I tools/constitution/sw6e_comparison.py later --copy "$K" --recorded "$REC" --combined "$COMBINED" --out "$OUT/later" --work "$OUT/w-later" > "$OUT/later.out" 2>&1; log "later rc=$?"
fi

python3 -I planning/exec/preflight/AWIG-SWITCH-THE-OWNERS-PAGE-OF-THE-291-CHECKS.py planning/method/THE-OLD-GATES-291-CHECKS-WHERE-EACH-STANDS-2026-11-27.md "$OUT/first/RESULTS-FIRST.json.gz" "$OUT/later/RESULTS-LATER.json.gz" > "$OUT/owners-page.out" 2>&1; log "owners page rc=$?"
for c in first later; do [ -f "$OUT/$c/COUNTS.txt" ] && log "$c counts: $(head -3 "$OUT/$c/COUNTS.txt" | tr '\n' ' ' | cut -c1-200)"; done
[ -f "$OUT/REDS.txt" ] && log "reds: $(grep -c " NEW$" "$OUT/REDS.txt") NEW, $(grep -c " base$" "$OUT/REDS.txt") base (REDS.txt)"
log "ALL DONE"
