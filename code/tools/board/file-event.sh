#!/usr/bin/env bash
# APPEND GATE for planning/build/BOARD-EVENTS.log. Both halves, as a GATE and not
# a report.
#   BEFORE: drive the real fold. Refuse to append onto a broken board.
#   AFTER : (C9-MAINT-72) the fold is driven over a COPY of the log with the candidate
#           appended, under one exclusive flock on the log, BEFORE any byte touches the
#           log. A refusal leaves the log untouched; nothing is restored and nothing is
#           ever removed by a line count. The only removal left is of a tail whose bytes
#           equal this run's body by sha256.
# "A refusal you have to notice is not a gate." Nothing here depends on anyone
# reading the output.
#
# MOVED INTO THE REPO 2026-08-27. It lived in a /tmp scratchpad for its whole
# life and an app restart made it unreachable mid-arc — the tool enforcing this
# estate's append discipline was itself sitting somewhere that does not survive
# a restart. That is P4's own lesson (standing behaviour must live in files the
# harness reloads, never in ephemeral state) applied to the gate that enforces
# the rest of it. Four gaps were found and paid in this file on 2026-08-26; the
# comments below are kept because each one names what it cost.
set -uo pipefail
R=<HOME>/Documents/Claude/apps/gov-os
# BOARD_LOG override — default is the live board. The gate folds, range-checks,
# appends and re-folds THIS ONE log throughout (every board.py call below is passed
# --events "$LOG"), so a test can point every step at a TEMP board copy and never
# touch the record. UNSET in production => byte-identical behaviour to before.
LOG=${BOARD_LOG:-$R/planning/build/BOARD-EVENTS.log}
BODY=${1:?usage: file-event.sh <file-containing-one-EVT-line>}

# GAP 3, found 2026-08-26 the only way this estate ever finds anything — by an
# ATTEMPT. Called with five args instead of one, `cat` failed, the redirect wrote
# ZERO bytes, and this script printed "FILED". A gate that reports success on a
# total no-op is the check-that-cannot-fail in its worst form: it does not merely
# miss a defect, it MANUFACTURES a green. Four guards, each able to fail:
[ -f "$BODY" ] || { echo "REFUSED: '$BODY' is not a readable file. This gate takes ONE argument: a file holding one EVT line."; exit 6; }
[ -s "$BODY" ] || { echo "REFUSED: '$BODY' is empty. An empty append is a no-op that used to print FILED."; exit 6; }
NL=$(grep -c '' "$BODY")
[ "$NL" -eq 1 ] || { echo "REFUSED: '$BODY' holds $NL lines; exactly 1 is required."; exit 6; }
grep -qE '^EVT \| [0-9]{4}-[0-9]{2}-[0-9]{2} \| [^|]+ \| [^|]+ \| [^|]+ \| ' "$BODY" \
  || { echo "REFUSED: '$BODY' does not match the EVT grammar (EVT | date | item | verb | seat | body)."; exit 6; }

cd "$R" || exit 9

# THE FILING GATE TAKES THE FILE'S FIGURES (C9-MAINT-69; archi's ruling, board :8055).
# A filing that states a plan's or a method file's hash or line count used to be taken
# on the filer's word, and every seat spent a checking agent to learn whether it was
# true. Now the gate recomputes it. It CHECKS AND REFUSES and NEVER FILLS IN: a gate
# that supplied the figure would make "equal to the other seat's figure" mean nothing.
# There is no override and no skip flag: a gate with a skip is a report.
#   (a) READ  every path under planning/exec/ or planning/method/ ending in .md that the
#             line names; the figure it states is the NEAREST FOLLOWING 64-hex token
#             before the next such path, and the first '<n> lines' after that token. A
#             path with no 64-hex token after it is a cite only, and so is a hash
#             written as a prefix (shorter than 64 hex): neither is checked.
#   (b) CHECK sha256 and `wc -l` of that file against the stated figures. A mismatch, or
#             a figure stated for a file that does not exist, REFUSES, exit 12, both
#             figures printed.
#   (c) CITES for a checked file under planning/exec/, run plancites --advise and read
#             its SUMMARY line (not the exit code alone: an UNRESOLVED hash cite exits 0).
#             MISSING, BEYOND-EOF or UNRESOLVED above zero REFUSES, exit 13, SUMMARY
#             printed. GIT-OBJECT and FILE-SHA256 are plancites' RESOLVED hash states
#             (its docstring, 'THE STATUS OF A CITE') and do not refuse.
#   (d) ORDER all of this runs BEFORE the first fold and before the append, so a refusal
#             leaves the board byte-equal. A check that cannot run refuses (exit 14).
#   (e) ROOT  GATE_FILES_ROOT (default: the repository) is the directory the named paths
#             and plancites resolve against, so a test can use a temp tree.
filing_gate_figures() {
  GATE_FILES_ROOT=${GATE_FILES_ROOT:-$R} python3 - "$1" "$R" "$LOG" <<'PY'
import hashlib, os, posixpath, re, subprocess, sys

PATH_RE = re.compile(r'(?<![A-Za-z0-9_.\-])(planning/(?:exec|method)/[A-Za-z0-9_.\-/]+?\.md)(?![A-Za-z0-9_\-])')
HEX_RE = re.compile(r'(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])')
LINES_RE = re.compile(r'(?<![0-9,])([0-9][0-9,]*)\s+lines\b')
REFUSE = ('MISSING', 'BEYOND-EOF', 'UNRESOLVED')


def extract(line):
    """[(path, stated_sha_or_None, stated_lines_or_None)], one per path token."""
    ms = list(PATH_RE.finditer(line))
    out = []
    for i, m in enumerate(ms):
        bound = ms[i + 1].start() if i + 1 < len(ms) else len(line)
        seg = line[m.end():bound]
        hexes = list(HEX_RE.finditer(seg))
        if not hexes:
            out.append((m.group(1), None, None))
            continue
        h = hexes[0]
        end = hexes[1].start() if len(hexes) > 1 else len(seg)
        lm = LINES_RE.search(seg[h.end():end])
        n = int(lm.group(1).replace(',', '')) if lm else None
        out.append((m.group(1), h.group(0).lower(), n))
    return out


def main():
    body, repo, board = sys.argv[1], sys.argv[2], sys.argv[3]
    root = os.environ['GATE_FILES_ROOT']
    line = open(body, encoding='utf-8', errors='replace').read()
    bad = []
    checked = []
    for path, stated, stated_n in extract(line):
        norm = posixpath.normpath(path)
        if stated is None or not norm.startswith(('planning/exec/', 'planning/method/')):
            continue
        real_path = os.path.join(root, norm)
        if not os.path.isfile(real_path):
            bad.append('  %s\n    stated sha256 %s; NO SUCH FILE under %s' % (path, stated, root))
            continue
        data = open(real_path, 'rb').read()
        real_sha = hashlib.sha256(data).hexdigest()
        real_n = data.count(b'\n')
        differs = (real_sha != stated) or (stated_n is not None and stated_n != real_n)
        if differs:
            bad.append('  %s\n    sha256 : stated %s\n             real   %s  %s\n    lines  : stated %s, real %d  %s' % (
                path, stated, real_sha, 'DIFFERS' if real_sha != stated else 'equal',
                'none' if stated_n is None else stated_n, real_n,
                'DIFFERS' if (stated_n is not None and stated_n != real_n) else 'equal'))
        elif norm.startswith('planning/exec/') and (norm, real_path) not in checked:
            checked.append((norm, real_path))
    if bad:
        print('REFUSED: FILING GATE (MAINT-69). The line states a figure that differs from the bytes at filing time:')
        print('\n'.join(bad))
        print('         The gate checks and refuses; it never fills in a figure. Re-take the figure by command and refile.')
        return 12
    for norm, real_path in checked:
        cp = subprocess.run([sys.executable, os.path.join(repo, 'tools', 'plan', 'plancites.py'),
                             '--board', board, '--root', root, '--advise', real_path],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        sm = re.search(r'^SUMMARY \d+ cites: (.*)$', cp.stdout, re.M)
        if cp.returncode not in (0, 1) or sm is None:
            print('REFUSED: FILING GATE (MAINT-69). plancites gave no SUMMARY (rc %d) for %s:' % (cp.returncode, norm))
            print(cp.stdout[-800:])
            return 13
        counts = {k: int(v) for k, v in re.findall(r'([A-Z0-9-]+) (\d+)', sm.group(1))}
        refuse = [k for k in REFUSE if counts.get(k, 0) > 0]
        if refuse:
            print('REFUSED: FILING GATE (MAINT-69). %s holds cites that do not resolve (%s):' % (norm, ', '.join(refuse)))
            print(sm.group(0))
            for l in cp.stdout.splitlines():
                if any((' -> %s' % k) in l for k in refuse):
                    print('    ' + l)
            return 13
    return 0


try:
    rc = main()
except Exception as exc:
    print('REFUSED: FILING GATE (MAINT-69). The check could not run (%s: %s). A gate that cannot check does not file.' % (type(exc).__name__, exc))
    rc = 14
sys.exit(rc)
PY
}

# THE PRE-FLIGHT GATE (AWIG-PF1; plan planning/exec/AWIG-PF1-THE-PRE-FLIGHT-GATE-*.md).
# The owner, 8 Nov 2026, at the mentor's window: "How can we max carve into your shit
# brain so that you do that all the time? Apparently you drop it as compacting".
# mtr's standing rule, board :9755: no plan is AUTHORED before its premise questions are
# answered by a read-only check. A rule the seat can break by accident is not a control
# (rules/comms principles P8), so the rule is enforced here, not kept in memory.
#   WHEN  verb AUTHORED (a '(...)' suffix removed, as the verb switch below does) and the
#         unit field (field 3) begins with AWIG-.
#   WHAT  the line must name planning/exec/preflight/<unit>-PREFLIGHT.md, <unit> being
#         the line's OWN unit field, followed (before the next planning/exec|method path)
#         by a 64-hex token. Otherwise: REFUSED, exit 15, nothing appended.
#   HASH  this check demands the NAME and a 64-hex token only. Whether the token is the
#         file's sha256 is decided by filing_gate_figures below (MAINT-69, exit 12): no
#         second hash code lives here. The path and hex patterns are the figure check's own.
#   ORDER it runs BEFORE the figure check and before the lock, so a refusal leaves the log
#         byte-equal. The verb and unit are read again here from "$BODY" (the later read
#         under the lock at LINE=/VERB= is untouched): the lock sits above that read, so
#         "after the verb is read and before the lock" needs its own early read.
#   Every other verb, every other unit, the fold over a copy and the void guard are
#   unchanged: this function returns 0 for them before it reads anything else.
pf1_gate() {
  local pf1_line pf1_verb pf1_unit
  pf1_line=$(cat "$BODY")
  pf1_verb=$(echo "$pf1_line" | awk -F' \\| ' '{print $4}' | sed 's/(.*//')
  pf1_unit=$(echo "$pf1_line" | awk -F' \\| ' '{print $3}')
  [ "$pf1_verb" = "AUTHORED" ] || return 0
  case "$pf1_unit" in AWIG-*) ;; *) return 0 ;; esac
  python3 - "$BODY" "$pf1_unit" <<'PF1PY'
import re, sys

PATH_RE = re.compile(r'(?<![A-Za-z0-9_.\-])(planning/(?:exec|method)/[A-Za-z0-9_.\-/]+?\.md)(?![A-Za-z0-9_\-])')
HEX_RE = re.compile(r'(?<![0-9A-Fa-f])[0-9A-Fa-f]{64}(?![0-9A-Fa-f])')
try:
    body, unit = sys.argv[1], sys.argv[2]
    line = open(body, encoding='utf-8', errors='replace').read()
    want = 'planning/exec/preflight/%s-PREFLIGHT.md' % unit
    ms = list(PATH_RE.finditer(line))
    named = False
    for i, m in enumerate(ms):
        if m.group(1) != want:
            continue
        bound = ms[i + 1].start() if i + 1 < len(ms) else len(line)
        if HEX_RE.search(line[m.end():bound]):
            named = True
            break
    if not named:
        print('REFUSED: PRE-FLIGHT GATE (PF1): an AUTHORED plan line names no pre-flight file for %s' % unit)
        print('         The line must hold %s followed by its 64-hex sha256 (the premise answers, taken before the plan).' % want)
        print('         Nothing was appended. The hash is checked by the MAINT-69 figure check; this gate demands the name.')
        sys.exit(15)
except SystemExit:
    raise
except Exception as exc:
    print('REFUSED: PRE-FLIGHT GATE (PF1). The check could not run (%s: %s). A gate that cannot check does not file.' % (type(exc).__name__, exc))
    sys.exit(14)
PF1PY
}

pf1_gate || exit $?

filing_gate_figures "$BODY" || exit $?

# THE LOCK (C9-MAINT-72; archi's order, board :8328 point 2). ONE exclusive flock on the
# log, taken here and held to exit (fd 9 stays open until this process ends), so two
# gate runs cannot interleave: every read of the log below (the fold, the range check,
# the byte size, the copy, the append) is made while no other gate run is between its own
# read and its own write. Taken BEFORE the first fold and before the self-heal, not just
# before the append: a pre-fold that read the real log while another run was mid-append
# was the 'second filing meets the fold mid-write' half of the :8328 loss. The log is
# opened READ-ONLY for the lock (flock needs no write access), so a missing log is not
# created by this line; a missing log falls through to the pre-fold, which refuses as before.
if [ -f "$LOG" ]; then
  exec 9< "$LOG" && flock -x 9 \
    || { echo "REFUSED: could not take the exclusive lock on the log. A gate that cannot lock does not file."; exit 14; }
fi

# THE AUTOSYNC WINDOW (mtr, 11 Dec 2026, after two lines were lost at 12:12 and 22:14, board :13499).
# The autosync job (~/.local/bin/claude-git-autosync.sh, every even minute, NEVER touched) runs
# 'git add -A; git commit; git pull --rebase --autostash'. A line appended while that pull runs is
# stashed by --autostash; when the rebase fails the stash is not put back, and the line leaves the
# file: the 22:14 line stands in 'git stash list' as stash@{0} (autostash, 22:14:20, BOARD-EVENTS.log
# +1). So on the LIVE board the gate appends only in the quiet part of the two-minute cycle: from
# second 50 to second 110 after an even minute, and while no git pull, rebase or index lock of this
# repository is in progress; else it waits (at most 150 seconds, then it files as before). A test's
# temporary board (BOARD_LOG set elsewhere) is not touched by the autosync and does not wait.
if [ "$LOG" = "$R/planning/build/BOARD-EVENTS.log" ]; then
  waited=0
  while [ "$waited" -lt 150 ]; do
    s=$(( ( $(date +%-M) % 2 ) * 60 + $(date +%-S) ))
    busy=0
    { [ -e "$R/.git/index.lock" ] || [ -d "$R/.git/rebase-merge" ] || [ -d "$R/.git/rebase-apply" ] \
      || pgrep -ax git | grep -qE " (pull|rebase)( |$)"; } && busy=1          # only processes NAMED git: a shell whose text holds the words (a board line about this guard) is no git process
    if [ "$s" -ge 50 ] && [ "$s" -lt 110 ] && [ "$busy" = 0 ]; then break; fi
    [ "$waited" = 0 ] && echo "WAIT     : the autosync's two-minute cycle is at second $s (busy $busy); the gate files from second 50 to 110."
    sleep 2; waited=$((waited + 2))
  done
fi

python3 tools/board/board.py --events "$LOG" --board >/dev/null 2>&1 || { echo "REFUSED: board does not fold BEFORE the append — not writing onto a broken record"; exit 2; }

# :1577 — RESOLVE BEFORE ACTING. A lifecycle verb changes an item's STATE, and a
# state written on an envelope's word is a verb on evidence that may never land.
# "The file is truth, chat is the doorbell" — founding law, never a step until now.
LINE=$(cat "$BODY")
VERB=$(echo "$LINE" | awk -F' \\| ' '{print $4}' | sed 's/(.*//')
case "$VERB" in
  DISPATCHED|CLOSED|STOPPED|RELEASED|ACCEPTED|RESUMED|HELD|OWED)
    ITEM=$(echo "$LINE" | awk -F' \\| ' '{print $3}')
    REF=$(echo "$LINE" | grep -oE 'AUTHORISED-BY: :[0-9]+' | head -1 | grep -oE '[0-9]+')
    if [ -z "$REF" ]; then
      echo "REFUSED: verb '$VERB' changes STATE and names no AUTHORISED-BY: :N."
      echo "         A state written on an envelope's word is a verb on evidence that may never land."
      exit 4
    fi
    RN=$(wc -l < "$LOG")
    if [ "$REF" -lt 1 ] || [ "$REF" -gt "$RN" ]; then
      echo "REFUSED: AUTHORISED-BY: :$REF is out of range (board is $RN lines)"; exit 5; fi
    RITEM=$(sed -n "${REF}p" "$LOG" | awk -F' \\| ' '{print $3}')
    echo "AUTHORISED-BY :$REF -> $RITEM"

    # GAP 1, paid 2026-08-26. Bitten TWICE before this: :2189 cited :2176 naming a
    # different item and filed anyway; :2281 cited :2261 (EP-30-K2) from a line on
    # EP-30-K1R. The gate EXTRACTED the item and PRINTED it and never COMPARED it —
    # a check that computes the right value and then declines to use it.
    #
    # It does NOT refuse outright, because :2281 was SUBSTANTIVELY CORRECT: mtr's
    # ruling ON K2 is what authorised a K1R dispatch. Cross-item authority is real.
    # What must be impossible is cross-item authority ARRIVING BY ACCIDENT. So the
    # mismatch is lawful only when the line SAYS SO in its own body.
    if [ "$RITEM" != "$ITEM" ]; then
      if echo "$LINE" | grep -q 'CROSS-ITEM AUTHORITY:'; then
        echo "         cross-item, DECLARED in the body — allowed ($RITEM -> $ITEM)"
      else
        echo "REFUSED: AUTHORISED-BY :$REF names item '$RITEM' but this line is on '$ITEM'."
        echo "         Cross-item authority is LAWFUL and must never be ACCIDENTAL."
        echo "         If deliberate, say so in the body: CROSS-ITEM AUTHORITY: <why>."
        exit 10
      fi
    fi

    # GAP 2, paid the same turn. The gate never asked whether the cited line still
    # STANDS. :2113 cited :2102, which the fold marks VOID. Citing a voided act is
    # citing something the record has already withdrawn.
    #
    # HONEST CAP, filed at :2340: this resolves :N BY POSITION, and BOARD-GRAMMAR
    # holds that a line number is a ROLE and the event's identity is its CONTENT.
    # A surgical removal re-aims every :N above it. Driven 2026-08-26: no citation
    # filed below the one removal point pointed above it, so nothing has shifted —
    # but the exposure is structural and complete, and the correct form binds by
    # content digest. Owed by mgr.
    # THE VOID STATE IS A STRUCTURED FIELD OF THE FOLD (board.py `voided_by`, line 549),
    # printed by --ep as the mark `<- VOID, superseded by line N` in the cited line's OWN
    # column — the FIRST suffix mark, so it always sits immediately after the `<- ` mark
    # separator. This read it as the bare substring `VOID` over the WHOLE display row,
    # CLAUSE included. So a LIVE line whose clause merely says the word "void" (describing
    # some OTHER, superseded line) read as void ITSELF, and a lawful cite of it was refused
    # — that is how the live countersign :4257 (clause: "the :4243 freeze ... VOID")
    # turned a lawful DISPATCHED into a NOTED (:4266). A prose substring is not a fold
    # state. Anchor to the mark's column: `<- VOID, superseded by line <n>` is the token
    # the fold COMPUTES from voided_by and cannot be a clause substring; a truly-voided
    # line always carries it, so the guard STILL refuses a real void (it narrows the FALSE
    # positive, never the true one).
    if python3 tools/board/board.py --events "$LOG" --ep "$RITEM" 2>/dev/null \
       | grep -E "^  :$REF " | grep -qE '<- VOID, superseded by line [0-9]'; then
      echo "REFUSED: AUTHORISED-BY :$REF is marked VOID by the fold on item '$RITEM'."
      echo "         A voided act cannot authorise anything. Cite the line that stands."
      exit 11
    fi
    ;;
esac

# THE OUTWARD GATE — archi's :2253 ruling, built rather than written down.
# §5's concurrency clause guards INWARD: it protects this unit's arm from other
# seats' work. Nothing protects other seats' in-flight work from THIS unit's
# edits. The outward hazard is an INTERVAL OVERLAP and the only seat that sees
# both intervals is the one holding the conjunction. That is this seat.
#
# :2250 was this ruling's first performance and it was performed BY HAND, on a
# ground that turned out to be false. A hold placed on a condition that cannot
# occur discharges on nothing. THAT is why this is code.
#
# HONEST CAP, filed at :2335 and converging with the :848 OWED against mgr: this
# keys on a BOARD VERB as a proxy for live work. A board verb is a claim another
# seat can overwrite — it is the one signal in this estate a third party can
# change. A unit can fold DISPATCHED with its builder finished (refuses a safe
# dispatch), and a unit can have a LIVE builder while its slot says something
# else (allows an unsafe one). The correct form asks `ps` for a live arm and
# `git status` for a dirty fence, using the verb only as a third signal.
if [ "$VERB" = "DISPATCHED" ]; then
  DITEM=$(echo "$LINE" | awk -F' \\| ' '{print $3}')
  PLAN="planning/exec/${DITEM}.md"
  if [ -f "$PLAN" ]; then
    # §5 fence members under tests/ are the shared surface a suite run reads.
    SHARED=$(awk '/^# 5 —/,/^# 6 —/' "$PLAN" | grep -oE '(^|[[:space:]])tests/[A-Za-z0-9_./-]+\.py' | tr -d ' ' | sort -u)
    if [ -n "$SHARED" ]; then
      OTHERS=$(python3 tools/board/board.py --events "$LOG" --board 2>/dev/null \
               | awk '$2=="DISPATCHED"{print $1}' | grep -vx "$DITEM" || true)
      if [ -n "$OTHERS" ]; then
        echo "REFUSED: OUTWARD GATE (archi :2253). '$DITEM' fences shared test files:"
        echo "$SHARED" | sed 's/^/           /'
        echo "         and these items are DISPATCHED and may have work in the tree:"
        echo "$OTHERS" | sed 's/^/           /'
        echo "         §5 protects THIS unit's arm from them. Nothing protects THEM from this"
        echo "         unit's edits. Land or hold the others, or file a HELD naming a condition"
        echo "         that CAN occur — :2250's could not, and that is why this is a check."
        exit 8
      fi
    fi
  fi
fi

# THE FOLD RUNS OVER A COPY, BEFORE ANY BYTE TOUCHES THE LOG (C9-MAINT-72; archi's order,
# board :8328 point 1). The old gate appended first, folded the REAL log, and on a refusal
# rewrote the file truncated to a LINE COUNT taken before the append. Under a concurrent
# filing from another seat that count was stale and the truncation removed the other seat's
# line along with its own: archi's T2B countersign, filed at the then line 8319 and printed
# FILED, was gone from the file (:8328, :8329), and a second filing meeting the fold
# mid-write was refused. Now: copy the log, put the candidate (with the self-heal newline,
# if one is owed) on the COPY, fold the COPY. A refusal prints the fold's first lines and
# exits 3 with the real log UNTOUCHED, so there is nothing to restore and no removal path
# that counts lines. The lock above is held throughout, so the copy is the log's exact
# state at the moment of the append below.
TMPC=$(mktemp "${TMPDIR:-/tmp}/file-event-copy.XXXXXX") \
  || { echo "REFUSED: could not make the temporary copy of the log. A gate that cannot check does not file."; exit 14; }
trap 'rm -f "$TMPC"' EXIT

# SELF-HEAL A MISSING LINE TERMINATOR, before anything counts the log. If a prior
# append landed without its trailing newline, this append would GLUE its event onto
# that last physical line — two events on one line, the second invisible to the fold
# (:963, :4236, :4248, :4256 and later ones were made exactly this way). The gate
# never checked the LOG's own last byte before. So: if the log is non-empty and its
# last byte is NOT a newline, ONE newline is appended FIRST. This is a lawful APPEND (one
# byte added; no existing byte read-for-edit, rewritten, split or removed — the
# record's append-only property holds), and it terminates the prior line so the new
# event lands on its own physical line. Command substitution strips only trailing
# NEWLINES, so `$(tail -c1 "$LOG")` is empty exactly when the last byte is a newline
# and non-empty otherwise — the precise test we need. MAINT-72: the need is decided here,
# applied to the COPY for the check, and applied to the real log only at the append of a
# fold-clean candidate, so a REFUSED filing leaves the log byte-equal (the old gate
# healed first and so could leave a refused filing one byte longer).
HEAL=0
if [ -s "$LOG" ] && [ -n "$(tail -c1 "$LOG")" ]; then HEAL=1; fi

cp -- "$LOG" "$TMPC" || { echo "REFUSED: could not copy the log. A gate that cannot check does not file."; exit 14; }
[ "$HEAL" -eq 1 ] && printf '\n' >> "$TMPC"
cat "$BODY" >> "$TMPC"

if ! python3 tools/board/board.py --events "$TMPC" --board >/dev/null 2>&1; then
  echo "REFUSED: the candidate line BREAKS the fold. It was folded over a COPY of the log; the log itself was not touched."
  python3 tools/board/board.py --events "$TMPC" --board 2>&1 | head -2 | sed "s|$TMPC|$LOG|g" | sed 's/^/    /'
  exit 3
fi

# THE APPEND, under the lock. The byte size is read here, once, after the self-heal; the
# body is appended; the REGION just written (bytes SIZE0 to SIZE0+BSZ) is compared with
# the body by sha256. The line number printed is the count of newlines BEFORE that byte
# offset plus one — this run's own line, found by where its own bytes are, not by
# subtracting two reads of a counter other seats move (GAP 3, and the :8342 datum, where
# the old '(AFTER != BEFORE+1)' guard fired when no line of the filer's had landed).
if [ "$HEAL" -eq 1 ]; then
  printf '\n' >> "$LOG"
  echo "SELF-HEAL : log's last byte was not a newline; appended one before the event"
  echo "            (a lawful append — the record is never rewritten, the prior line is"
  echo "            terminated so this event cannot glue onto it)."
fi
SIZE0=$(stat -c %s "$LOG")
BSZ=$(stat -c %s "$BODY")
BODY_SHA=$(sha256sum < "$BODY" | cut -d' ' -f1)
WAS=$(head -c "$SIZE0" "$LOG" | wc -l)

cat "$BODY" >> "$LOG"

SIZE1=$(stat -c %s "$LOG")
REGION_SHA=$(tail -c +$((SIZE0 + 1)) "$LOG" | head -c "$BSZ" | sha256sum | cut -d' ' -f1)

if [ "$REGION_SHA" != "$BODY_SHA" ]; then
  echo "REFUSED: the $BSZ bytes at offset $SIZE0 of the log are not this run's body (sha256 $REGION_SHA, body $BODY_SHA)."
  echo "         This is the guard that would have caught GAP 3 at the write instead of the read. It now"
  echo "         compares by CONTENT DIGEST, so it fires only when this run's own bytes are not where"
  echo "         they were written, and never merely because another seat's line also landed."
  echo "         NOTHING WAS REMOVED: with the bytes not identified, no removal is lawful. Read the log."
  exit 7
fi

# THE ONLY REMOVAL THAT REMAINS, and it is of this run's own bytes. The copy check above
# should make a post-append refusal impossible; if the real log nonetheless fails to fold,
# the tail is removed ONLY IF the log ends exactly SIZE0 + BSZ bytes in and those last BSZ
# bytes equal the body by sha256 (above); it truncates to the recorded byte size. If another
# byte has landed after ours the tail is not ours alone, and the script STOPS and removes nothing.
if ! python3 tools/board/board.py --events "$LOG" --board >/dev/null 2>&1; then
  echo "REFUSED: the real log does not fold after the append, although the copy did."
  python3 tools/board/board.py --events "$LOG" --board 2>&1 | head -2 | sed 's/^/    /'
  TAIL_SHA=$(tail -c "$BSZ" "$LOG" | sha256sum | cut -d' ' -f1)
  CUR=$(stat -c %s "$LOG")
  if [ "$CUR" -eq $((SIZE0 + BSZ)) ] && [ "$TAIL_SHA" = "$BODY_SHA" ]; then
    truncate -s "$SIZE0" "$LOG"
    echo "    REMOVED this run's own tail ($BSZ bytes, sha256 equal to the body), truncated to byte $SIZE0."
    python3 tools/board/board.py --events "$LOG" --board >/dev/null 2>&1 \
      && echo "    log folds again, rc 0 at $(wc -l < "$LOG") lines" || echo "    log STILL does not fold — STOP"
  else
    echo "    STOP: the log ends at byte $CUR, not at $((SIZE0 + BSZ)), or its tail is not this run's body. NOTHING WAS REMOVED."
  fi
  exit 3
fi

echo "FILED    : line $((WAS + 1)) (was $WAS)"
# GAP 4, found 2026-08-26 by a concurrent append from another seat. `tail -1`
# reports whatever is LAST AT READ TIME, not the line this call appended — so
# under concurrency it echoed ANOTHER SEAT'S line as confirmation of mine. The
# +1 count check was right and only the DISPLAY lied, which is the same family
# as GAP 3: a confirmation that reads as proof and is not. MAINT-72: the IDENTITY
# is read from the BODY FILE, the thing this run wrote, never from the log.
echo "IDENTITY : $(head -n 1 "$BODY" | cut -c1-60)"
echo "FOLD     : rc 0 before AND after (the candidate was folded over a copy first)"
