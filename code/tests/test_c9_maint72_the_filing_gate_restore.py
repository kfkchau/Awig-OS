# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-planning ·
# Vocabulary is OS-architecture (a board append-gate that folds a COPY of the log with the candidate appended under one
# exclusive file lock, appends only a fold-clean candidate, and removes nothing by a line count; its tests run concurrent
# filings against a temporary board). NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-72 — the filing gate folds a copy before it touches the log, appends under a lock and never removes a
line by count, so a concurrent filing cannot lose another seat's line.

THE DEFECT (archi, board :8328 and :8329). tools/board/file-event.sh took BEFORE as a line count, appended, folded
the REAL log and, on a refusal, rewrote the file truncated to BEFORE lines. A concurrent filing from another seat
whose line landed after BEFORE was taken lost its line to that truncation, and a second filing met the fold mid-write.
mtr's datum (:8342): the line-count guard (exit 7) fired when no line of the filer's had landed.

THE BEHAVIOR PINNED HERE. EVERY CHECK RUNS THE REAL SCRIPT against a TEMP board (BOARD_LOG), never the record.
  (i)   a filing whose candidate breaks the fold is refused with exit 3 and the log is byte-equal, also while another
        filing is held mid-run and also when the log lacks its last newline (a refusal does not heal);
  (ii)  two filings started together both land exactly once, in some order, the log folds clean, and each printed
        line number is the physical line of its own body; repeated 20 times;
  (iii) a refused third filing, run while two good ones run, removes nothing of theirs;
  (iv)  the script holds no truncation by line count; a forced post-append failure removes only a tail equal to the
        body by digest, and STOPS removing nothing when another seat's bytes follow; a foreign line landing at this
        run's offset gives exit 7 with nothing removed;
  (v)   IDENTITY is the first 60 characters of the BODY FILE and the FILED line number is this run's own line, while
        another seat's line is last in the log.

HOW A RACE IS MADE REPEATABLE. The script is run with a PATH shim folder in front: `python3` (delegates, except that it
holds a fold of the copy, injects a foreign line after this run's body is in the log, or fails a fold whose log holds
the marker FORCE-POST-FAIL), `wc` (holds after its first -l) and `sha256sum` (holds at its first call). Each shim
does nothing unless its own variable is set, and the premise test files a line through all three with none set.

PLANTS (each is the real script's text with one mutation, written to a temp file and run; each must turn its scenario
wrong, so the scenario can fail):
  PLANT 1  the old count-based restore put back (BEFORE / AFTER / truncate to BEFORE lines, no lock) -> (iii) reds
  PLANT 2  the lock removed                                                                       -> (ii) reds
  PLANT 3  the digest comparisons removed                                                         -> (iv) reds
  PLANT 4  the IDENTITY echo read from the log's last line                                        -> (v) reds
"""
import os
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir))
GATE = os.path.join(REPO, 'tools', 'board', 'file-event.sh')
BOARD_PY = os.path.join(REPO, 'tools', 'board', 'board.py')
BOARD_ARG = '/'.join(('tools', 'board', 'board.py'))     # the relative form the script passes to python3
REAL_PY = shutil.which('python3')
REAL_WC = shutil.which('wc')
REAL_SHA = shutil.which('sha256sum')

SEED_OPEN = '# ==================== SEED BLOCK ===================='
SEED_SHUT = '# ================== END SEED BLOCK =================='
BOARD_LINES = [
    SEED_OPEN,
    'EVT | 2026-01-01 | LIVE-PROSE | AUTHORED | seat | the seed',
    'EVT | 2026-01-01 | TRUE-VOID | AUTHORED | seat | the seed',
    SEED_SHUT,
    'EVT | 2026-01-02 | LIVE-PROSE | RULED | archi | a standing ruling',
    'EVT | 2026-01-03 | LIVE-PROSE | NOTED | archi | a note',
]
PRE = 'EVT | 2026-01-07 | LIVE-PROSE | NOTED | mgr | '
BROKEN = 'EVT | 2026-01-07 | LIVE-PROSE | NOTAVERB(x | mgr | BROKEN-LINE'     # a verb outside the closed set: the fold refuses it
FOREIGN = 'EVT | 2026-01-07 | LIVE-PROSE | NOTED | other | FOREIGN-LINE another seat filed this'

# The script's text from the copy-fold block to its end, as it stood before this unit (the count-based restore):
OLD_TAIL = r'''if [ -s "$LOG" ] && [ -n "$(tail -c1 "$LOG")" ]; then
  printf '\n' >> "$LOG"
  echo "SELF-HEAL : log's last byte was not a newline; appended one before the event"
fi

BEFORE=$(wc -l < "$LOG")

cat "$BODY" >> "$LOG"
AFTER=$(wc -l < "$LOG")

if ! python3 @BOARDPY@ --events "$LOG" --board >/dev/null 2>&1; then
  echo "REFUSED: the line just appended BREAKS the fold. Removing it and restoring."
  python3 @BOARDPY@ --events "$LOG" --board 2>&1 | head -2 | sed 's/^/    /'
  python3 - "$LOG" "$BEFORE" <<'PY'
import sys
p,keep=sys.argv[1],int(sys.argv[2])
ls=open(p,encoding='utf-8').read().split('\n')
open(p,'w',encoding='utf-8').write('\n'.join(ls[:keep])+'\n')
PY
  python3 @BOARDPY@ --events "$LOG" --board >/dev/null 2>&1 && echo "    RESTORED, fold rc 0 at $(wc -l < "$LOG") lines" || echo "    RESTORE FAILED — STOP"
  exit 3
fi
if [ "$AFTER" -ne $((BEFORE + 1)) ]; then
  echo "REFUSED: the board went $BEFORE -> $AFTER. Exactly one line must land."
  exit 7
fi
echo "FILED    : line $AFTER (was $BEFORE)"
echo "IDENTITY : $(sed -n "${AFTER}p" "$LOG" | cut -c1-60)"
echo "FOLD     : rc 0 before AND after"
'''

SHIM_PY = r'''#!/bin/bash
REAL="@REAL@"
if [ "${1:-}" = "@BOARDARG@" ] && [ "${2:-}" = "--events" ] && [ "${4:-}" = "--board" ]; then
  X="${3:-}"
  case "$X" in
    */file-event-copy.*)
      if [ -n "${SHIM_COPYFOLD_HOLD:-}" ]; then sleep "$SHIM_COPYFOLD_HOLD"; fi ;;
    *)
      if [ -n "${SHIM_INJECT_LINE:-}" ] && [ ! -e "${SHIM_INJECT_LINE}.done" ] && grep -qF -- "${SHIM_INJECT_WHEN:-@@none@@}" "$X" 2>/dev/null; then
        cat "$SHIM_INJECT_LINE" >> "$X"; : > "${SHIM_INJECT_LINE}.done"
      fi
      if grep -qF 'FORCE-POST-FAIL' "$X" 2>/dev/null; then exit 1; fi ;;
  esac
fi
exec "$REAL" "$@"
'''
SHIM_WC = r'''#!/bin/bash
REAL="@REAL@"
if [ -n "${SHIM_WC_HOLD:-}" ] && [ "${1:-}" = "-l" ] && [ ! -e "${SHIM_WC_FLAG:-/nonexistent-flag}" ]; then
  out=$("$REAL" "$@"); : > "$SHIM_WC_FLAG"; sleep "$SHIM_WC_HOLD"; echo "$out"; exit 0
fi
exec "$REAL" "$@"
'''
SHIM_SHA = r'''#!/bin/bash
REAL="@REAL@"
if [ -n "${SHIM_SHA_HOLD:-}" ] && [ ! -e "${SHIM_SHA_FLAG:-/nonexistent-flag}" ]; then
  : > "$SHIM_SHA_FLAG"; sleep "$SHIM_SHA_HOLD"
fi
exec "$REAL" "$@"
'''


def fold_rc(board):
    return subprocess.run([REAL_PY, BOARD_PY, '--events', board, '--board'], cwd=REPO,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


class Rig(object):
    """One temp board, one shim folder, one TMPDIR for the gate's copies; runs the gate (or a planted copy of it)."""

    def __init__(self, tmp, gate=GATE):
        self.tmp, self.gate, self.n = tmp, gate, 0
        self.board = os.path.join(tmp, 'temp-board.events')
        self.gatetmp = os.path.join(tmp, 'gatetmp')
        self.shims = os.path.join(tmp, 'shims')
        os.makedirs(self.gatetmp)
        os.makedirs(self.shims)
        for name, text, real in (('python3', SHIM_PY, REAL_PY), ('wc', SHIM_WC, REAL_WC), ('sha256sum', SHIM_SHA, REAL_SHA)):
            p = os.path.join(self.shims, name)
            with open(p, 'w') as fh:
                fh.write(text.replace('@REAL@', real).replace('@BOARDARG@', BOARD_ARG))
            os.chmod(p, stat.S_IRWXU)
        self.write_board(BOARD_LINES)

    def write_board(self, lines, final_newline=True):
        with open(self.board, 'w', encoding='utf-8', newline='') as fh:
            fh.write('\n'.join(lines) + ('\n' if final_newline else ''))

    def bytes(self):
        with open(self.board, 'rb') as fh:
            return fh.read()

    def lines(self):
        return self.bytes().decode('utf-8').split('\n')[:-1] if self.bytes().endswith(b'\n') else self.bytes().decode('utf-8').split('\n')

    def append_raw(self, text):
        with open(self.board, 'ab') as fh:
            fh.write(text.encode('utf-8'))

    def body(self, text):
        self.n += 1
        p = os.path.join(self.tmp, 'body-%d.evt' % self.n)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(text + '\n')
        return p

    def env(self, extra):
        self.n += 1
        e = {k: v for k, v in os.environ.items() if not k.startswith('SHIM_')}
        e.update(BOARD_LOG=self.board, TMPDIR=self.gatetmp, PATH=self.shims + os.pathsep + os.environ['PATH'],
                 SHIM_WC_FLAG=os.path.join(self.tmp, 'wcflag-%d' % self.n),
                 SHIM_SHA_FLAG=os.path.join(self.tmp, 'shaflag-%d' % self.n))
        e.update(extra or {})
        return e

    def run(self, text, extra=None, delay=0.0):
        """Run the gate once on a body of `text`. -> (rc, output). `extra` is the shim environment."""
        if delay:
            time.sleep(delay)
        proc = subprocess.run(['bash', self.gate, self.body(text)], env=self.env(extra),
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        return proc.returncode, proc.stdout

    def run_many(self, jobs):
        """jobs: [(text, extra, delay)] started on threads. -> [(rc, output)] in the same order."""
        out = [None] * len(jobs)

        def work(i, text, extra, delay):
            out[i] = self.run(text, extra, delay)
        ts = [threading.Thread(target=work, args=(i,) + tuple(j)) for i, j in enumerate(jobs)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        return out

    def leftovers(self):
        return sorted(os.listdir(self.gatetmp))


def filed_line(out):
    m = re.search(r'^FILED\s+: line (\d+) \(was (\d+)\)$', out, re.M)
    return (int(m.group(1)), int(m.group(2))) if m else None


# ---- the scenarios: each returns the list of things that are WRONG; a test asserts it is empty, a plant asserts it is not ----

def s_refused_is_byte_equal(rig):
    before = rig.bytes()
    rc, out = rig.run(BROKEN)
    bad = []
    if rc != 3:
        bad.append('exit %s, not 3' % rc)
    if 'REFUSED' not in out or 'BREAKS the fold' not in out:
        bad.append('no refusal text')
    if rig.bytes() != before:
        bad.append('the log changed on a refusal')
    if rig.leftovers():
        bad.append('the gate left its copy behind: %s' % rig.leftovers())
    return bad


def s_refused_while_another_filing_is_held(rig):
    before = rig.bytes()
    good = PRE + 'HELD-GOOD one good filing held inside its lock'
    (grc, gout), (rrc, rout) = rig.run_many([(good, {'SHIM_SHA_HOLD': '1.5'}, 0.0), (BROKEN, None, 0.5)])
    bad = []
    if grc != 0:
        bad.append('the held good filing exited %s' % grc)
    if rrc != 3:
        bad.append('the refused filing exited %s, not 3' % rrc)
    if rig.bytes() != before + (good + '\n').encode('utf-8'):
        bad.append('the log is not exactly the old bytes plus the one good line')
    if fold_rc(rig.board) != 0:
        bad.append('the log does not fold')
    return bad


def s_refusal_does_not_heal(rig):
    rig.write_board(BOARD_LINES, final_newline=False)
    before = rig.bytes()
    rc, out = rig.run(BROKEN)
    bad = []
    if rc != 3:
        bad.append('exit %s, not 3' % rc)
    if rig.bytes() != before:
        bad.append('a refused filing changed the log (the self-heal newline was applied)')
    return bad


def s_two_together(rig, hold='0.8', stagger=0.12):
    """one repetition of (ii): two good filings started together; with hold set the first is held inside its lock by a
    sha256sum hold and the second starts the stagger (0.12 s) later, with hold None both start at once and race freely."""
    before = rig.bytes()
    a, b = PRE + 'TOGETHER-A first of two', PRE + 'TOGETHER-B second of two'
    (arc, aout), (brc, bout) = rig.run_many([(a, {'SHIM_SHA_HOLD': hold} if hold else None, 0.0), (b, None, stagger if hold else 0.0)])
    bad = []
    if arc != 0 or brc != 0:
        bad.append('exits %s and %s, not 0 and 0: %s | %s' % (arc, brc, aout.strip()[-200:], bout.strip()[-200:]))
    ls = rig.lines()
    if len(ls) != len(BOARD_LINES) + 2:
        bad.append('the log has %d lines, not %d' % (len(ls), len(BOARD_LINES) + 2))
    if ls.count(a) != 1 or ls.count(b) != 1:
        bad.append('a line is missing or doubled: A x%d, B x%d' % (ls.count(a), ls.count(b)))
    if not rig.bytes().startswith(before):
        bad.append('the old bytes are not a prefix of the log')
    if fold_rc(rig.board) != 0:
        bad.append('the log does not fold')
    for text, out in ((a, aout), (b, bout)):
        f = filed_line(out)
        if f is None or f[0] > len(ls) or ls[f[0] - 1] != text:
            bad.append('the printed FILED line number is not the physical line of its own body (%r)' % (f,))
    return bad


def s_two_together_repeated(make_rig, reps, hold='0.8'):
    for i in range(reps):
        bad = s_two_together(make_rig(), hold)
        if bad:
            return ['repetition %d: %s' % (i + 1, '; '.join(bad))]
    return []


def s_refused_third(rig):
    """(iii): a broken line is filed while two good ones run. The refused filing is held at the points where the OLD script
    holds a stale count (after its first wc -l) and where the NEW one holds its lock (the fold of the copy)."""
    before = rig.bytes()
    g1, g2 = PRE + 'THIRD-GOOD-1 first good', PRE + 'THIRD-GOOD-2 second good'
    refused_env = {'SHIM_WC_HOLD': '3.0', 'SHIM_COPYFOLD_HOLD': '1.5'}
    (rrc, rout), (arc, aout), (brc, bout) = rig.run_many([(BROKEN, refused_env, 0.0), (g1, None, 0.3), (g2, None, 0.35)])
    bad = []
    if rrc != 3:
        bad.append('the refused filing exited %s, not 3' % rrc)
    ls = rig.lines()
    if ls.count(g1) != 1 or ls.count(g2) != 1:
        bad.append('a good line was lost or doubled: 1 x%d, 2 x%d (the log has %d lines, expected %d)' % (ls.count(g1), ls.count(g2), len(ls), len(BOARD_LINES) + 2))
    if 'BROKEN-LINE' in rig.bytes().decode('utf-8'):
        bad.append('the broken line is in the log')
    if len(ls) != len(BOARD_LINES) + 2:
        bad.append('the log has %d lines, not %d' % (len(ls), len(BOARD_LINES) + 2))
    if not rig.bytes().startswith(before):
        bad.append('the old bytes are not a prefix of the log')
    if fold_rc(rig.board) != 0:
        bad.append('the log does not fold')
    return bad


def s_forced_failure_removes_only_its_own_tail(rig):
    before = rig.bytes()
    rc, out = rig.run(PRE + 'FORCE-POST-FAIL the real log refuses after the append')
    bad = []
    if rc != 3:
        bad.append('exit %s, not 3' % rc)
    if rig.bytes() != before:
        bad.append('the log is not byte-equal to before: this run\'s own tail was not removed exactly')
    if "REMOVED this run's own tail" not in out:
        bad.append('the removal of the own tail is not reported')
    return bad


def s_forced_failure_with_foreign_bytes_stops(rig):
    """the real log refuses after the append AND another seat's line sits after this run's: the tail is not this run's alone."""
    inj = os.path.join(rig.tmp, 'inject-stop.txt')
    with open(inj, 'w') as fh:
        fh.write(FOREIGN + '\n')
    mine = PRE + 'FORCE-POST-FAIL with a foreign line after it'
    before = rig.bytes()
    rc, out = rig.run(mine, {'SHIM_INJECT_LINE': inj, 'SHIM_INJECT_WHEN': 'FORCE-POST-FAIL'})
    bad = []
    if rc != 3:
        bad.append('exit %s, not 3' % rc)
    if rig.bytes() != before + (mine + '\n' + FOREIGN + '\n').encode('utf-8'):
        bad.append('the log is not the old bytes plus this run\'s line plus the foreign line (something was removed)')
    if 'NOTHING WAS REMOVED' not in out:
        bad.append('the stop is not reported')
    return bad


def s_foreign_line_at_this_offset_is_exit_7_and_removes_nothing(rig):
    """an unlocked writer lands a line between this run's byte-size read and its append: the region at the recorded
    offset is not the body (digest), so exit 7, and nothing is removed."""
    before = rig.bytes()
    mine = PRE + 'REGION-MINE appended after a foreign line took its offset'
    env = rig.env({'SHIM_SHA_HOLD': '1.0'})
    flag = env['SHIM_SHA_FLAG']
    res = []

    def go():
        p = subprocess.run(['bash', rig.gate, rig.body(mine)], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        res.append((p.returncode, p.stdout))
    t = threading.Thread(target=go)
    t.start()
    for _ in range(2000):
        if os.path.exists(flag):
            break
        time.sleep(0.005)
    rig.append_raw(FOREIGN + '\n')
    t.join()
    rc, out = res[0]
    bad = []
    if rc != 7:
        bad.append('exit %s, not 7' % rc)
    if rig.bytes() != before + (FOREIGN + '\n' + mine + '\n').encode('utf-8'):
        bad.append('the log is not the old bytes, the foreign line, then this run\'s line')
    if 'NOTHING WAS REMOVED' not in out:
        bad.append('the refusal does not say nothing was removed')
    return bad


def s_identity_and_line_number_while_another_line_is_last(rig):
    inj = os.path.join(rig.tmp, 'inject-ident.txt')
    with open(inj, 'w') as fh:
        fh.write(FOREIGN + '\n')
    mine = PRE + 'IDENT-MARK the first sixty characters of this line are the identity'
    rc, out = rig.run(mine, {'SHIM_INJECT_LINE': inj, 'SHIM_INJECT_WHEN': 'IDENT-MARK'})
    bad = []
    if rc != 0:
        bad.append('exit %s, not 0 (another seat\'s line landing after this one is not a failure of this one)' % rc)
    ls = rig.lines()
    if ls[-1] != FOREIGN:
        bad.append('the premise failed: the foreign line is not last in the log')
    idl = [l for l in out.splitlines() if l.startswith('IDENTITY')]
    if idl != ['IDENTITY : ' + mine[:60]]:
        bad.append('IDENTITY is %r, not the first 60 characters of the body file' % idl)
    f = filed_line(out)
    if f is None or f[0] > len(ls) or ls[f[0] - 1] != mine:
        bad.append('the FILED line number is not this run\'s own line (%r)' % (f,))
    return bad


def s_missing_final_newline_is_healed_on_a_filing(rig):
    rig.write_board(BOARD_LINES, final_newline=False)
    mine = PRE + 'HEAL-MINE lands on its own physical line'
    rc, out = rig.run(mine)
    bad = []
    if rc != 0:
        bad.append('exit %s, not 0' % rc)
    if 'SELF-HEAL' not in out:
        bad.append('no SELF-HEAL report')
    ls = rig.lines()
    if ls != BOARD_LINES + [mine]:
        bad.append('the log is not the old lines plus this run\'s line on its own line')
    f = filed_line(out)
    if f != (len(BOARD_LINES) + 1, len(BOARD_LINES)):
        bad.append('FILED is %r' % (f,))
    if fold_rc(rig.board) != 0:
        bad.append('the log does not fold')
    return bad


# ---- plants: the real script's text with ONE change ----

def plant_text(which):
    with open(GATE, encoding='utf-8') as fh:
        t = fh.read()

    def sub(old, new):
        assert t.count(old) == 1, 'the plant pattern is not in the script exactly once: %r' % old
        return t.replace(old, new)
    if which == 1:
        cut = t.index('# THE FOLD RUNS OVER A COPY')
        t = t[:cut] + OLD_TAIL.replace('@BOARDPY@', BOARD_ARG)
        return sub('flock -x 9', ':') if t.count('flock -x 9') == 1 else t
    if which == 2:
        return sub('flock -x 9', ':')
    if which == 3:
        t = sub('if [ "$REGION_SHA" != "$BODY_SHA" ]; then', 'if false; then')
        return sub('if [ "$CUR" -eq $((SIZE0 + BSZ)) ] && [ "$TAIL_SHA" = "$BODY_SHA" ]; then', 'if true; then')
    if which == 4:
        return sub('head -n 1 "$BODY" | cut -c1-60', 'tail -n 1 "$LOG" | cut -c1-60')
    raise ValueError(which)


@unittest.skipUnless(os.path.exists(GATE), "SKIP PRIVATE-SOURCE: needs tools/board/file-event.sh (absent in the render)")
class TFilingGateFoldsACopyUnderALock(unittest.TestCase):

    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.tmp = self._td.name
        self._n = 0

    def tearDown(self):
        self._td.cleanup()

    def rig(self, gate=GATE):
        self._n += 1
        d = os.path.join(self.tmp, 'r%d' % self._n)
        os.makedirs(d)
        return Rig(d, gate)

    def plant(self, which):
        p = os.path.join(self.tmp, 'plant%d.sh' % which)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(plant_text(which))
        return p

    def assertClean(self, bad):
        self.assertEqual(bad, [], '\n'.join(bad))

    def assertWrong(self, bad, why):
        self.assertTrue(bad, 'THE PLANT DID NOT TURN THE SCENARIO WRONG: ' + why)

    # ---- premises ----
    def test_the_temp_board_folds_and_a_good_line_files_through_the_shims_with_none_set(self):
        """The refusals below are the gate's and not the board's or the shims': the temp board folds, a good line files through
        python3, wc and sha256sum shims with no shim variable set, the line lands once and the gate's copy is gone."""
        r = self.rig()
        self.assertEqual(fold_rc(r.board), 0)
        mine = PRE + 'PREMISE a good line'
        rc, out = r.run(mine)
        self.assertEqual(rc, 0, out)
        self.assertEqual(r.lines(), BOARD_LINES + [mine])
        self.assertEqual(filed_line(out), (len(BOARD_LINES) + 1, len(BOARD_LINES)))
        self.assertEqual(r.leftovers(), [])

    # ---- (i) the fold runs on a copy ----
    def test_i_a_refused_filing_leaves_the_log_byte_equal(self):
        self.assertClean(s_refused_is_byte_equal(self.rig()))

    def test_i_a_refusal_while_another_filing_is_held_mid_run_leaves_that_filings_line_and_changes_nothing_else(self):
        self.assertClean(s_refused_while_another_filing_is_held(self.rig()))

    def test_i_a_refusal_does_not_apply_the_self_heal_newline(self):
        self.assertClean(s_refusal_does_not_heal(self.rig()))

    # ---- (ii) concurrency, 20 times ----
    def test_ii_two_filings_started_together_both_land_exactly_once_20_times(self):
        self.assertClean(s_two_together_repeated(self.rig, 20))

    def test_ii_two_filings_started_at_once_with_no_hold_both_land_exactly_once_20_times(self):
        self.assertClean(s_two_together_repeated(self.rig, 20, hold=None))

    # ---- (iii) the refused third ----
    def test_iii_a_broken_line_filed_while_two_good_ones_run_removes_nothing_of_theirs(self):
        self.assertClean(s_refused_third(self.rig()))

    # ---- (iv) no removal by count ----
    def test_iv_the_script_holds_no_truncation_by_line_count_and_its_one_truncation_is_digest_guarded(self):
        with open(GATE, encoding='utf-8') as fh:
            text = fh.read()
        for banned in ('[:keep', 'ls[:', "open(p,'w'", 'BEFORE=', 'AFTER=', 'RESTORED', 'Removing it and restoring'):
            self.assertNotIn(banned, text, 'the old count-based restore is back: %r' % banned)
        self.assertNotRegex(text, r'\$\{?(BEFORE|AFTER)\b')
        lines = text.splitlines()
        trunc = [i for i, l in enumerate(lines) if re.match(r'\s*truncate\b', l)]
        self.assertEqual(len(trunc), 1, 'the script must hold exactly one truncation')
        guard = '\n'.join(lines[max(0, trunc[0] - 3):trunc[0]])
        self.assertIn('TAIL_SHA', guard)
        self.assertIn('BODY_SHA', guard)
        self.assertRegex(lines[trunc[0]], r'truncate -s "\$SIZE0" "\$LOG"')
        self.assertNotRegex(text, r'truncate -s "\$\(')       # never to a size computed from a count

    def test_iv_a_forced_post_append_failure_removes_only_a_tail_equal_to_the_body(self):
        self.assertClean(s_forced_failure_removes_only_its_own_tail(self.rig()))

    def test_iv_a_forced_failure_with_another_seats_bytes_after_this_runs_stops_and_removes_nothing(self):
        self.assertClean(s_forced_failure_with_foreign_bytes_stops(self.rig()))

    def test_iv_a_foreign_line_at_this_runs_offset_is_exit_7_and_removes_nothing(self):
        self.assertClean(s_foreign_line_at_this_offset_is_exit_7_and_removes_nothing(self.rig()))

    # ---- (v) identity ----
    def test_v_identity_is_the_body_and_the_line_number_is_its_own_while_another_line_is_last(self):
        self.assertClean(s_identity_and_line_number_while_another_line_is_last(self.rig()))

    def test_a_log_without_its_last_newline_is_healed_once_on_a_filing(self):
        self.assertClean(s_missing_final_newline_is_healed_on_a_filing(self.rig()))

    # ---- the lock is taken read-only and a failure to take it refuses ----
    def test_a_missing_log_is_refused_as_before_and_is_not_created_by_the_lock(self):
        r = self.rig()
        os.remove(r.board)
        rc, out = r.run(PRE + 'NO-LOG a filing onto a log that does not exist')
        self.assertEqual(rc, 2, out)
        self.assertFalse(os.path.exists(r.board), 'the lock must not create the log')

    @unittest.skipIf(os.geteuid() == 0, 'a file mode does not stop root from opening the log')
    def test_a_log_that_cannot_be_opened_for_the_lock_is_refused_with_14_and_unchanged(self):
        r = self.rig()
        before = r.bytes()
        os.chmod(r.board, 0)
        try:
            rc, out = r.run(PRE + 'NO-LOCK a filing onto a log that cannot be locked')
        finally:
            os.chmod(r.board, stat.S_IRUSR | stat.S_IWUSR)
        self.assertEqual(rc, 14, out)
        self.assertIn('could not take the exclusive lock', out)
        self.assertEqual(r.bytes(), before)

    # ---- the plants ----
    def test_plant_1_the_old_count_based_restore_put_back_reds_the_refused_third(self):
        bad = s_refused_third(self.rig(self.plant(1)))
        self.assertWrong(bad, 'a good line should have been lost by the count-based restore')

    def test_plant_2_the_lock_removed_reds_the_concurrency_run(self):
        bad = s_two_together_repeated(lambda: self.rig(self.plant(2)), 20)
        self.assertWrong(bad, 'two filings should have collided without the lock')

    def test_plant_3_the_digest_comparisons_removed_reds_the_digest_scenarios(self):
        p = self.plant(3)
        stop = s_forced_failure_with_foreign_bytes_stops(self.rig(p))
        region = s_foreign_line_at_this_offset_is_exit_7_and_removes_nothing(self.rig(p))
        self.assertWrong(stop, 'a foreign line should have been removed with the tail')
        self.assertWrong(region, 'exit 7 should not have fired without the region digest')

    def test_plant_4_the_identity_read_from_the_logs_last_line_reds_identity(self):
        bad = s_identity_and_line_number_while_another_line_is_last(self.rig(self.plant(4)))
        self.assertWrong(bad, 'the echo should have shown the foreign line')


if __name__ == '__main__':
    unittest.main()
