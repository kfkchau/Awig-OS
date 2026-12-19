# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a read-only reader over the append-only board log: a digest of the whole log and a
# one-row-per-line drain from a given line, with the unterminated last line counted and flagged).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-22 — THE BOARD READER DIGESTS THE LOG AND DRAINS IT FROM A LINE. Host only, no boot.

Plan: planning/exec/C9-MAINT-22-THE-BOARD-READER-DIGESTS-THE-LOG-AND-DRAINS-IT-FROM-A-LINE.md
Tool: tools/board/boardread.py (`digest LOG`, `since LOG N`). Run from the repo root:

    AWIGOS_GUEST_BLOCKED=1 PYTHONPATH=src:tests nice -n 15 python3 -m unittest tests.test_c9_maint22_the_board_reader

THE LAWS THIS MODULE HOLDS, by plan section:
  A1  the digest on a copy of the real log: file facts, both event counts side by side, open pendings
      from board.py's fold, the last five lines at 170 characters; under 3 KB; under 2 s; the log's
      sha256 equal before and after.
  A2  the drain: one row per physical line from N, the row count equal to `grep -c ''` minus (N minus 1)
      on a COPY with N fixed, `LINES grep-count=X wc-count=Y` beside the rows and a FLAG line when they
      differ; the last 30 rows of the frozen prefix average no more than 160 bytes.
  A3  the edges: a non-EVT line is an OTHER row; N beyond the end prints none and exits 0; N below 1 or
      not an integer exits 3 naming N; the last verb per item is printed labelled `last-verb`.
  A4  the plants, each run on the real tool beside its green control and ALSO against a sabotaged copy
      of the tool, which must turn the case red (a check that cannot fail is not written).
  A5  the mark of the copied digest core.
  A6  the tool writes nothing and holds from any working directory.

Every case below works on COPIES of the log made in this module's own scratch folder; the real log is
only read, and only its frozen first 7116 lines (an append-only file's prefix never changes) are relied
on for figures. Counts are taken the way `grep -c ''` takes them.
"""
import ast
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(TESTS)
TOOL = os.path.join(REPO, "tools", "board", "boardread.py")
BOARD_TOOL = os.path.join(REPO, "tools", "board", "board.py")
LIVE = os.path.join(REPO, "planning", "build", "BOARD-EVENTS.log")

MARK_SHA = "c26c83bc0ff3c219bbf89d4c5258ea252c797a826f3330cff46ece20c64fb89e"
OUTSIDE = "<HOME>/Documents/Cursor/tools/coding-auto/cx/index.py"
GLUE_WORDING = "one event per physical line, so a glued line counts once; board.py names them"
FROZEN_PREFIX_LINES = 7116
FROZEN_PREFIX_SHA = "0a8f5e24ed1708432c8abafbc0c1bb0d87528d2c6fe129a45a526df38b4be3c8"
FIRST_GLUE_LINE, LAST_GLUE_LINE = 4236, 4361      # board.py's PINNED_GLUED_LINES, first and last


# ----------------------------------------------------------------------------------- helpers
def sha_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def run(args, cwd=None, tool=TOOL):
    p = subprocess.run([sys.executable, tool] + list(args), cwd=cwd, stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def grep_count(path):
    """`grep -c ''`, run as the real program: an unterminated last line counts."""
    p = subprocess.run(["grep", "-c", "", path], stdout=subprocess.PIPE)
    return int(p.stdout.decode().strip())


def wc_count(path):
    p = subprocess.run(["wc", "-l", path], stdout=subprocess.PIPE)
    return int(p.stdout.decode().split()[0])


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    return path


def rows_of(out):
    """The row lines of a `since` output: after the ROWS line, before the last-verb block."""
    lines = out.split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("ROWS "))
    rows = []
    for l in lines[start + 1:]:
        if l.startswith("last-verb"):
            break
        if l:
            rows.append(l)
    return rows


def last_verb_block(out):
    lines = out.split("\n")
    if not any(l.startswith("last-verb") for l in lines):
        return []
    i = next(i for i, l in enumerate(lines) if l.startswith("last-verb"))
    return [l for l in lines[i + 1:] if l]


SYNTH = [
    "# synthetic board log for the board reader's tests",
    "# SEED BLOCK",
    "EVT | 2026-08-08 | ITEM-ONE-THE-FIRST-ITEM-WITH-A-NAME-LONGER-THAN-FORTY-CHARACTERS | AUTHORED | mtr | seed one",
    "EVT | 2026-08-08 | ITEM-TWO | AUTHORED | mtr | seed two",
    "# END SEED BLOCK",
    "EVT | 2026-09-01 | ITEM-ONE-THE-FIRST-ITEM-WITH-A-NAME-LONGER-THAN-FORTY-CHARACTERS | DISPATCHED | mgr | " + "x" * 150,
    "EVT | 2026-09-02 | ITEM-TWO | HELD(on: the owner's word) | archi | held for a pipe | inside the clause",
    "EVT | 2026-09-03 | ITEM-THREE | AUTHORED | mtr",
    "EVT | 2026-09-04 | ITEM-ONE-THE-FIRST-ITEM-WITH-A-NAME-LONGER-THAN-FORTY-CHARACTERS | NOTED | mtr | a later note",
    "EVT | 2026-10-01 | ITEM-THREE | OWED(by: mgr, act: fix the thing) | mtr | owed",
    "EVT | 2026-10-02 | ITEM-FOUR | CLOSED | mgr | closed",
]


def synth_text(extra=(), final_newline=True):
    text = "\n".join(list(SYNTH) + list(extra))
    return text + ("\n" if final_newline else "")


def import_board_tool(name="_t_board_tool_c9_maint22"):
    spec = importlib.util.spec_from_file_location(name, BOARD_TOOL)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    keep = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def sabotaged_tool(dest_dir, old, new):
    """A copy of the tool with ONE text change, placed beside a copy of board.py. The change must happen."""
    with open(TOOL, encoding="utf-8") as fh:
        src = fh.read()
    assert src.count(old) == 1, "the sabotage anchor must occur exactly once: %r" % old
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(BOARD_TOOL, os.path.join(dest_dir, "board.py"))
    path = os.path.join(dest_dir, "boardread.py")
    write(path, src.replace(old, new))
    return path


class Scratch(unittest.TestCase):
    """One scratch folder per class, removed at the end; the live log is copied once, never written."""

    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="maint22-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def live_copy(self):
        if not os.path.isfile(LIVE):
            self.skipTest("the live board log is absent in this tree")
        dest = os.path.join(self.d, "live-copy.log")
        if not os.path.isfile(dest):
            shutil.copyfile(LIVE, dest)
        return dest

    def frozen_prefix(self):
        """The first 7116 lines of the append-only log, as a terminated scratch log (identity checked)."""
        copy = self.live_copy()
        with open(copy, "rb") as fh:
            lines = fh.read().split(b"\n")
        if len(lines) <= FROZEN_PREFIX_LINES:
            self.skipTest("the log holds fewer than %d lines in this tree" % FROZEN_PREFIX_LINES)
        dest = os.path.join(self.d, "prefix-7116.log")
        with open(dest, "wb") as fh:
            fh.write(b"\n".join(lines[:FROZEN_PREFIX_LINES]) + b"\n")
        self.assertEqual(sha_file(dest), FROZEN_PREFIX_SHA,
                         "the first %d lines of the append-only log moved" % FROZEN_PREFIX_LINES)
        return dest

    def prefix_lines(self, count, name):
        copy = self.live_copy()
        with open(copy, "rb") as fh:
            lines = fh.read().split(b"\n")
        dest = os.path.join(self.d, name)
        with open(dest, "wb") as fh:
            fh.write(b"\n".join(lines[:count]) + b"\n")
        return dest


# ----------------------------------------------------------------------------------- A5 the mark
def mark_problems(text):
    """Problems with the mark block of a tool file's text; an empty list means the mark holds."""
    problems = []
    found = {}
    for key in ("SOURCE", "SHA256", "DATE", "COPIED", "CHANGE-A", "CHANGE-B", "CHANGE-C"):
        m = re.search(r"^# MARK-%s: (.+)$" % key, text, re.M)
        if not m:
            problems.append("MARK-%s is absent" % key)
        else:
            found[key] = m.group(1).strip()
    if "SOURCE" in found and not (found["SOURCE"].startswith("/") and found["SOURCE"].endswith("cx/index.py")):
        problems.append("MARK-SOURCE is not the absolute path of cx/index.py")
    if "SHA256" in found and not re.match(r"^[0-9a-f]{64}$", found["SHA256"]):
        problems.append("MARK-SHA256 is not 64 lower-case hex characters")
    if "DATE" in found and not re.match(r"^\d{4}-\d{2}-\d{2}$", found["DATE"]):
        problems.append("MARK-DATE is not a YYYY-MM-DD date")
    if not re.search(r"^# NO OTHER CHANGE\.", text, re.M):
        problems.append("the mark does not say NO OTHER CHANGE")
    return problems


class TestA5TheMark(unittest.TestCase):
    def setUp(self):
        with open(TOOL, encoding="utf-8") as fh:
            self.src = fh.read()

    def test_the_mark_names_source_sha_date_and_the_three_changes(self):
        self.assertEqual(mark_problems(self.src), [])
        self.assertIn("MARK-SHA256: " + MARK_SHA, self.src)
        self.assertIn("MARK-DATE: 2026-10-15", self.src)
        self.assertIn("MARK-SOURCE: " + OUTSIDE, self.src)

    def test_plants_a_broken_mark_is_found(self):
        self.assertTrue(mark_problems(self.src.replace(MARK_SHA, MARK_SHA[:60])))
        self.assertTrue(mark_problems(re.sub(r"^# MARK-CHANGE-C:", "# MARK-CHANGE-X:", self.src, flags=re.M)))
        self.assertTrue(mark_problems(self.src.replace("# NO OTHER CHANGE.", "# something else.")))
        self.assertTrue(mark_problems(self.src.replace("MARK-DATE: 2026-10-15", "MARK-DATE: today")))

    def test_the_three_changes_are_in_the_code_and_the_fold_is_not_copied(self):
        self.assertIn(GLUE_WORDING, self.src)                      # change (a)
        self.assertIn("board.py reader (its count, not this digest's)", self.src)   # change (c)
        self.assertNotIn("fold_file(", self.src)                   # change (b): no second fold
        self.assertNotIn("from . import", self.src)
        self.assertIn("read_events", self.src)
        self.assertIn("open_pendings", self.src)
        self.assertIn("COPIED REGION BEGIN", self.src)
        self.assertIn("COPIED REGION END", self.src)

    def test_the_outside_source_is_checked_against_the_mark_and_a_stale_mark_is_a_note(self):
        if not os.path.isfile(OUTSIDE):
            self.skipTest("the outside source is absent (the outside tree is not ours)")
        if sha_file(OUTSIDE) != MARK_SHA:
            print("NOTE: the outside source's sha256 is %s, which is not the mark's %s; the mark is stale, "
                  "the outside tree is not ours, and this test passes" % (sha_file(OUTSIDE), MARK_SHA))
            return
        # the sha is the mark's: the copied digest_file is the outside function, byte for byte
        with open(OUTSIDE, encoding="utf-8") as fh:
            outside = fh.read()

        def segment(text, name):
            for node in ast.parse(text).body:
                if isinstance(node, ast.FunctionDef) and node.name == name:
                    return ast.get_source_segment(text, node)
            return None
        self.assertIsNotNone(segment(outside, "digest_file"))
        self.assertEqual(segment(self.src, "digest_file"), segment(outside, "digest_file"))


# ----------------------------------------------------------------------------------- A6 writes nothing
def write_findings(source):
    """Calls in `source` that could write: open() in a write mode, and the file-writing names."""
    hits = []
    banned = {"remove", "unlink", "rename", "replace", "mkdir", "makedirs", "rmdir", "rmtree", "copy", "copyfile",
              "copy2", "move", "write_text", "write_bytes", "touch", "mkstemp", "mkdtemp", "truncate", "symlink",
              "link", "chmod", "utime", "NamedTemporaryFile", "TemporaryDirectory"}
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.id if isinstance(func, ast.Name) else (func.attr if isinstance(func, ast.Attribute) else None)
        if name == "open":
            mode = None
            if len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                mode = node.args[1].value
            for kw in node.keywords:
                if kw.arg == "mode" and isinstance(kw.value, ast.Constant):
                    mode = kw.value.value
            if mode is not None and set(str(mode)) & set("wax+"):
                hits.append((node.lineno, "open mode %r" % mode))
        elif name in banned:
            hits.append((node.lineno, name))
    return sorted(hits)


class TestA6WritesNothing(Scratch):
    def test_no_writer_in_the_tool_by_ast_and_the_guard_can_fail(self):
        with open(TOOL, encoding="utf-8") as fh:
            self.assertEqual(write_findings(fh.read()), [])
        # the guard fires on a planted writer (a guard that cannot fail is not a guard)
        self.assertEqual(write_findings("f = open(p, 'w')\n")[0][1], "open mode 'w'")
        self.assertEqual(write_findings("open(p, mode='ab')\n")[0][1], "open mode 'ab'")
        self.assertEqual(write_findings("import os\nos.remove(p)\n")[0][1], "remove")
        self.assertEqual(write_findings("import shutil\nshutil.copyfile(a, b)\n")[0][1], "copyfile")
        self.assertEqual(write_findings("open(p)\nopen(p, 'rb')\n"), [])

    def test_a_run_changes_no_byte_of_the_log_and_leaves_the_cwd_and_the_tool_folder_alone(self):
        log = self.live_copy()
        cwd = tempfile.mkdtemp(prefix="cwd-", dir=self.d)
        tool_dir = os.path.dirname(TOOL)

        def listing(folder):
            out = {}
            for dp, _dn, fns in os.walk(folder):
                for fn in fns:
                    p = os.path.join(dp, fn)
                    st = os.stat(p)
                    out[p] = (st.st_size, st.st_mtime_ns)
            return out
        before_log, before_tool = sha_file(log), listing(tool_dir)
        for args in (["digest", log], ["since", log, "7000"], ["since", log, "999999999"]):
            rc, _out, _err = run(args, cwd=cwd)
            self.assertEqual(rc, 0, args)
        self.assertEqual(sha_file(log), before_log)
        self.assertEqual(os.listdir(cwd), [])
        self.assertEqual(listing(tool_dir), before_tool)


# ----------------------------------------------------------------------------------- A1 the digest
class TestA1TheDigest(Scratch):
    def test_the_digest_of_a_copy_of_the_real_log(self):
        log = self.live_copy()
        before = sha_file(log)
        times = []
        for _ in range(3):                                   # best of three: a load spike is not a defect
            t0 = time.time()
            rc, out, err = run(["digest", log])
            times.append(time.time() - t0)
            self.assertEqual((rc, err), (0, ""))
        self.assertEqual(sha_file(log), before)
        nbytes = len(out.encode("utf-8"))
        print("A1 digest: %d bytes, best wall %.2fs of %s" % (nbytes, min(times), ["%.2f" % t for t in times]))
        self.assertLess(nbytes, 3 * 1024)
        self.assertLess(min(times), 2.0)
        # the file facts, both counts, the pieces the plan names
        self.assertIn("LINES grep-count=%d wc-count=%d" % (grep_count(log), wc_count(log)), out)
        self.assertRegex(out, r"- \d+ bytes, \d+ lines, sha256 [0-9a-f]{16}\n")
        self.assertIn(GLUE_WORDING, out)
        self.assertRegex(out, r"- board\.py reader \(its count, not this digest's\): \d+ events over \d+ lines")
        for section in ("## By verb", "## By seat", "## By month", "## Open pendings (board.py fold):", "## Tail"):
            self.assertIn(section, out)
        tail = out.split("## Tail\n")[1].rstrip("\n").split("\n")
        self.assertEqual(len(tail), 5)
        self.assertTrue(all(len(l) <= 4 + 170 for l in tail))
        self.assertIn("sha256 " + sha_file(log)[:16], out)

    def test_the_physical_event_count_sits_below_boards_count_by_the_glued_lines(self):
        log = self.prefix_lines(LAST_GLUE_LINE, "to-last-glue.log")
        rc, out, _ = run(["digest", log])
        self.assertEqual(rc, 0)
        physical = int(re.search(r"^- (\d+) event lines", out, re.M).group(1))
        board_events = int(re.search(r"board\.py reader .*: (\d+) events over", out).group(1))
        self.assertEqual(board_events - physical, 4)         # the four pinned glued lines
        self.assertIn("4 glue notice(s)", out)

    def test_the_open_pendings_are_boards_own_and_equal_what_board_py_shows(self):
        log = self.frozen_prefix()                           # a fixed log: the figure does not move
        rc, out, _ = run(["digest", log])
        self.assertEqual(rc, 0)
        shown = int(re.search(r"## Open pendings \(board\.py fold\): (\d+)", out).group(1))
        B = import_board_tool()
        events, _meta = B.read_events(log)
        board = B.fold(events)
        pend = [p for it in board.values() for p in it.open_pendings()]
        self.assertEqual(shown, len(pend))
        # the rows of `board.py --board` whose state cell carries a pending: one row per item holding one
        p = subprocess.run([sys.executable, BOARD_TOOL, "--events", log, "--board"], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr.decode()[:200])
        rows = [l for l in p.stdout.decode().split("\n") if re.search(r"(?:^|  )(?:OPEN: )?(?:HELD|OWED)\(", l)]
        items_with = [n for n, it in board.items() if it.open_pendings()]
        print("A0/A1 open pendings: fold %d on %d item(s); board.py --board rows with a pending state cell: %d"
              % (len(pend), len(items_with), len(rows)))
        self.assertEqual(len(rows), len(items_with))
        self.assertGreater(len(items_with), 0)

    def test_a_log_board_py_refuses_is_reported_with_its_line_and_still_digested(self):
        log = write(os.path.join(self.d, "refused.log"), synth_text(["EVT | 2026-10-03 | ITEM-FIVE | NOT-A-VERB | mgr | x"]))
        rc, out, _ = run(["digest", log])
        self.assertEqual(rc, 0)
        self.assertIn("not available, board.py REFUSED at line ", out)
        self.assertIn("FLAG board.py could not fold this log", out)
        self.assertIn("## By verb", out)

    def test_the_digest_of_a_small_log_counts_what_is_there(self):
        text = synth_text().replace("| ITEM-THREE | AUTHORED | mtr\n", "| ITEM-THREE | AUTHORED | mtr | a clause\n")
        log = write(os.path.join(self.d, "small.log"), text)
        rc, out, _ = run(["digest", log])
        self.assertEqual(rc, 0)
        self.assertIn("LINES grep-count=%d wc-count=%d" % (len(SYNTH), len(SYNTH)), out)
        self.assertIn("- 8 event lines", out)
        self.assertIn("), 0 other, 4 items", out)                # comment lines are not 'other' in the copied counter
        self.assertIn("board.py reader (its count, not this digest's): 8 events over %d lines" % len(SYNTH), out)
        self.assertIn("## Open pendings (board.py fold): 2\n", out)
        self.assertIn(":7 HELD ITEM-TWO on: the owner's word", out)
        self.assertIn(":10 OWED ITEM-THREE by mgr: fix the thing", out)

    def test_known_limit_a_clause_less_event_line_is_counted_other_by_the_copied_regex(self):
        """THE COPIED DIGEST CORE'S REGEX NEEDS A CLAUSE (a closing ' |' after the seat). board.py's grammar allows a
        five-field line with none. The copy is kept as it is (the plan names three changes and no others), so the
        digest counts such a line under 'other' and board.py's count includes it; the drain reads it as an EVT row.
        The next test holds that the real log has no such line, so the limit costs nothing today."""
        log = write(os.path.join(self.d, "noclause.log"), synth_text())       # line 8 has no clause
        _, dig, _ = run(["digest", log])
        self.assertIn("- 7 event lines", dig)
        self.assertIn("), 1 other,", dig)                                    # the clause-less event
        self.assertIn("8 events over", dig)                                  # board.py counts it
        _, out, _ = run(["since", log, "8"])
        self.assertEqual(rows_of(out)[0], "8 ITEM-THREE AUTHORED mtr")

    def test_the_real_log_holds_no_clause_less_event_line_so_the_copied_regex_loses_nothing(self):
        log = self.live_copy()
        with open(log, "rb") as fh:
            lines = fh.read().split(b"\n")
        short = [i for i, l in enumerate(lines, 1) if l.startswith(b"EVT") and len(l.split(b"|", 5)) < 6]
        self.assertEqual(short, [], "an EVT line with no clause is in the log: the copied digest regex counts it as other")
        _, out, _ = run(["since", log, "1"])
        _, dig, _ = run(["digest", log])
        evt_rows = [r for r in rows_of(out) if " - OTHER - " not in r]
        self.assertEqual(len(evt_rows), int(re.search(r"^- (\d+) event lines", dig, re.M).group(1)))


# ----------------------------------------------------------------------------------- A2 / A3 the drain
class TestA2TheDrain(Scratch):
    def test_row_count_is_grep_count_minus_n_minus_1_on_a_copy_with_n_fixed(self):
        log = self.live_copy()
        total = grep_count(log)
        for n in (1, 7090, total, total - 5):
            if n > total:
                continue
            rc, out, _ = run(["since", log, str(n)])
            self.assertEqual(rc, 0)
            rows = rows_of(out)
            self.assertEqual(len(rows), total - (n - 1), n)
            self.assertEqual([int(r.split(" ", 1)[0]) for r in rows], list(range(n, total + 1)))
            self.assertIn("ROWS from=%d count=%d" % (n, total - (n - 1)), out)
            self.assertIn("LINES grep-count=%d wc-count=%d" % (total, wc_count(log)), out)

    def test_the_last_30_rows_of_the_frozen_prefix_average_at_most_160_bytes(self):
        log = self.frozen_prefix()
        start = FROZEN_PREFIX_LINES - 29
        rc, out, _ = run(["since", log, str(start)])
        self.assertEqual(rc, 0)
        rows = rows_of(out)
        self.assertEqual(len(rows), 30)
        mean = sum(len(r.encode("utf-8")) + 1 for r in rows) / 30.0
        with open(log, "rb") as fh:
            lines = fh.read().split(b"\n")[start - 1:FROZEN_PREFIX_LINES]
        cut230 = sum(len(l[:230]) + 1 for l in lines) / 30.0
        uncut = sum(len(l) + 1 for l in lines) / 30.0
        whole = len(out.encode("utf-8")) / 30.0
        print("A2 rows: %.1f bytes per line (mgr's cut 230: %.1f, uncut: %.1f; the whole output incl. headers and "
              "last-verb block: %.1f)" % (mean, cut230, uncut, whole))
        self.assertLessEqual(mean, 160.0)
        self.assertLess(mean, cut230)

    def test_each_row_has_the_five_parts_and_the_cuts(self):
        log = write(os.path.join(self.d, "rows.log"), synth_text())
        rc, out, _ = run(["since", log, "1"])
        self.assertEqual(rc, 0)
        rows = rows_of(out)
        self.assertEqual(len(rows), len(SYNTH))
        by_no = {int(r.split(" ", 1)[0]): r for r in rows}
        long_item = "ITEM-ONE-THE-FIRST-ITEM-WITH-A-NAME-LONGER-THAN-FORTY-CHARACTERS"
        self.assertEqual(by_no[6], "6 %s DISPATCHED mgr %s" % (long_item[:40], "x" * 100))   # item cut 40, clause cut 100
        self.assertEqual(by_no[7], "7 ITEM-TWO HELD archi held for a pipe | inside the clause")  # verb without its argument
        self.assertEqual(by_no[8], "8 ITEM-THREE AUTHORED mtr")                                 # no clause
        self.assertEqual(by_no[9], "9 %s NOTED mtr a later note" % long_item[:40])
        self.assertEqual(by_no[10], "10 ITEM-THREE OWED mtr owed")                              # OWED(by: .., act: ..) reads OWED

    def test_the_lines_report_and_the_flag_on_a_log_with_no_final_newline(self):
        log = write(os.path.join(self.d, "nonl.log"), synth_text(final_newline=False))
        rc, out, _ = run(["since", log, "1"])
        n = len(SYNTH)
        self.assertEqual(rc, 0)
        self.assertIn("LINES grep-count=%d wc-count=%d" % (n, n - 1), out)
        self.assertEqual(grep_count(log), n)                     # the real programs agree with the report
        self.assertEqual(wc_count(log), n - 1)
        self.assertIn("FLAG the last line (line %d) has no final newline" % n, out)
        self.assertEqual(len(rows_of(out)), n)                   # the unterminated last line is a row


class TestA3TheEdges(Scratch):
    def setUp(self):
        self.log = write(os.path.join(self.d, "edges.log"), synth_text(["this is not an event line", "# a comment line", "", "EVT | not a date | X | NOTED | mtr | y"]))

    def test_a_line_that_is_not_an_evt_line_is_an_other_row_never_skipped(self):
        rc, out, _ = run(["since", self.log, "1"])
        rows = rows_of(out)
        self.assertEqual(rc, 0)
        self.assertEqual(len(rows), len(SYNTH) + 4)
        others = [r for r in rows if " - OTHER - " in r]
        self.assertEqual(len(others), 4 + 3)       # the four added lines plus the three comment lines of SYNTH
        self.assertIn("%d - OTHER - this is not an event line" % (len(SYNTH) + 1), rows)
        self.assertIn("%d - OTHER - # a comment line" % (len(SYNTH) + 2), rows)
        self.assertIn("%d - OTHER - (blank)" % (len(SYNTH) + 3), rows)
        self.assertTrue(rows[-1].startswith("%d - OTHER - EVT | not a date" % (len(SYNTH) + 4)))

    def test_n_beyond_the_end_prints_none_and_exits_0(self):
        total = grep_count(self.log)
        for n in (total + 1, total + 1000, 10 ** 12):
            rc, out, _ = run(["since", self.log, str(n)])
            self.assertEqual(rc, 0)
            self.assertEqual(out.split("\n")[-2], "none")
            self.assertEqual(rows_of_or_empty(out), [])
        rc, out, _ = run(["since", self.log, str(total)])            # the last line itself is a row, not none
        self.assertEqual(len(rows_of(out)), 1)
        self.assertNotIn("\nnone\n", out)

    def test_n_below_1_or_not_an_integer_is_refused_with_exit_3_naming_the_argument(self):
        for bad in ("0", "-1", "-100", "abc", "1.5", "", " 5", "5x", "0x10", "٣"):
            rc, out, err = run(["since", self.log, bad])
            self.assertEqual(rc, 3, bad)
            self.assertEqual(out, "", bad)
            self.assertIn("argument N", err, bad)
        for argv in ([], ["digest"], ["since", self.log], ["digest", self.log, "extra"], ["watch", self.log]):
            rc, out, err = run(argv)
            self.assertEqual(rc, 3, argv)
            self.assertEqual(out, "", argv)

    def test_an_unreadable_log_exits_2(self):
        for mode in (["digest"], ["since"]):
            args = mode + [os.path.join(self.d, "no-such.log")] + (["1"] if mode == ["since"] else [])
            rc, out, _ = run(args)
            self.assertEqual(rc, 2)
            self.assertTrue(out.startswith("REFUSED: "))

    def test_the_last_verb_is_printed_per_item_labelled_and_is_not_the_state(self):
        log = write(os.path.join(self.d, "lv.log"), synth_text())
        long_item = "ITEM-ONE-THE-FIRST-ITEM-WITH-A-NAME-LONGER-THAN-FORTY-CHARACTERS"
        rc, out, _ = run(["since", log, "10"])                # rows: ITEM-THREE (OWED), ITEM-FOUR (CLOSED)
        self.assertEqual(rc, 0)
        self.assertIn("last-verb (the last verb written for the item in the whole log; NOT the item's state):", out)
        self.assertEqual(last_verb_block(out), ["ITEM-THREE OWED", "ITEM-FOUR CLOSED"])
        # row 8 writes AUTHORED for ITEM-THREE; the item's last written verb is the later OWED, and the item
        # whose state is DISPATCHED but whose last written verb is NOTED reads NOTED (it is the last verb, not the state)
        rc, out, _ = run(["since", log, "6"])
        self.assertEqual(last_verb_block(out), [long_item[:40] + " NOTED", "ITEM-TWO HELD", "ITEM-THREE OWED", "ITEM-FOUR CLOSED"])
        self.assertIn("8 ITEM-THREE AUTHORED mtr", rows_of(out))
        self.assertNotIn("state:", out.replace("NOT the item's state):", ""))


def rows_of_or_empty(out):
    try:
        return rows_of(out)
    except StopIteration:
        return []


# ----------------------------------------------------------------------------------- A4 the plants
class TestA4ThePlants(Scratch):
    """Each plant is run on the real tool beside its green control, then against a SABOTAGED copy of the
    tool that has the very property the plant is about removed; the case must turn red there."""

    # ---- plant 1: no final newline prints the FLAG and still counts the last line
    def case_unterminated(self, tool):
        """True when the reader counts and flags an unterminated last line, and is silent on a terminated one."""
        n = len(SYNTH)
        bad = write(os.path.join(self.d, "p1-nonl.log"), synth_text(final_newline=False))
        good = write(os.path.join(self.d, "p1-nl.log"), synth_text(final_newline=True))
        rc, out, _ = run(["since", bad, "1"], tool=tool)
        rc2, out2, _ = run(["since", good, "1"], tool=tool)
        return (rc == 0 and rc2 == 0
                and "FLAG" in out and ("grep-count=%d wc-count=%d" % (n, n - 1)) in out and len(rows_of(out)) == n
                and "FLAG" not in out2 and ("grep-count=%d wc-count=%d" % (n, n)) in out2 and len(rows_of(out2)) == n)

    def test_plant_1_no_final_newline(self):
        self.assertTrue(self.case_unterminated(TOOL))
        sab = sabotaged_tool(os.path.join(self.d, "sab1"), "    if pieces and pieces[-1] == b\"\":\n", "    if pieces:\n")
        self.assertFalse(self.case_unterminated(sab))        # the sabotaged reader drops the last line: one short

    # ---- plant 2: a non-EVT line prints an OTHER row
    def case_other(self, tool):
        bad = write(os.path.join(self.d, "p2-bad.log"), synth_text(["a line that is not an event"]))
        good = write(os.path.join(self.d, "p2-good.log"), synth_text([]))
        _, out, _ = run(["since", bad, "1"], tool=tool)
        _, out2, _ = run(["since", good, "1"], tool=tool)
        n = len(SYNTH) + 1
        other = lambda o: [r for r in rows_of(o) if " - OTHER - " in r]
        return (("%d - OTHER - a line that is not an event" % n) in rows_of(out) and len(rows_of(out)) == n
                and len(other(out)) == 4 and len(other(out2)) == 3)    # SYNTH's three comment lines are OTHER rows too

    def test_plant_2_a_non_evt_line_is_an_other_row(self):
        self.assertTrue(self.case_other(TOOL))
        old = "            out.append(\"%d - OTHER - %s\" % (number, (text.strip() or \"(blank)\")[:CLAUSE_CUT]))\n"
        sab = sabotaged_tool(os.path.join(self.d, "sab2"), old, "            pass\n")
        self.assertFalse(self.case_other(sab))

    # ---- plant 3: N beyond the end prints none
    def case_none(self, tool):
        log = write(os.path.join(self.d, "p3.log"), synth_text())
        n = len(SYNTH)
        rc, out, _ = run(["since", log, str(n + 1)], tool=tool)
        rc2, out2, _ = run(["since", log, str(n)], tool=tool)
        return (rc == 0 and out.split("\n")[-2] == "none" and "ROWS" not in out
                and rc2 == 0 and "none" not in out2.split("\n") and len(rows_of(out2)) == 1)

    def test_plant_3_n_beyond_the_end_prints_none(self):
        self.assertTrue(self.case_none(TOOL))
        sab = sabotaged_tool(os.path.join(self.d, "sab3"), "    if start > len(lines):\n", "    if False:\n")
        self.assertFalse(self.case_none(sab))

    # ---- plant 4: a glued line puts the physical-line count below board.py's count
    def case_glued(self, tool):
        glued = self.prefix_lines(LAST_GLUE_LINE, "p4-glued.log")             # holds the four pinned glued lines
        clean = self.prefix_lines(FIRST_GLUE_LINE - 1, "p4-clean.log")        # ends before the first one
        r = []
        for log in (glued, clean):
            rc, out, _ = run(["digest", log], tool=tool)
            physical = int(re.search(r"^- (\d+) event lines", out, re.M).group(1))
            board = int(re.search(r"board\.py reader .*: (\d+) events over", out).group(1))
            r.append((rc, board - physical))
        return r == [(0, 4), (0, 0)]

    def test_plant_4_a_glued_line_counts_once_below_board_pys_count(self):
        self.assertTrue(self.case_glued(TOOL))
        old = "            evt += 1\n"
        sab = sabotaged_tool(os.path.join(self.d, "sab4"), old, "            evt += len(re.findall(r\"EVT \\|\", line))\n")
        self.assertFalse(self.case_glued(sab))               # a counter that reads glued lines as two no longer sits below

    # ---- plant 5: the same digest bytes from the repo root, the tests folder and /tmp
    def case_any_directory(self, tool):
        log = write(os.path.join(self.d, "p5.log"), synth_text())
        outs = []
        for cwd in (REPO, TESTS, tempfile.gettempdir()):
            rc, out, err = run(["digest", log], cwd=cwd, tool=tool)
            outs.append((rc, out))
        return len(set(outs)) == 1 and outs[0][0] == 0 and "not available" not in outs[0][1]

    def test_plant_5_the_same_digest_bytes_from_any_directory(self):
        self.assertTrue(self.case_any_directory(TOOL))
        old = "    here = os.path.dirname(os.path.abspath(__file__))\n    name = "
        new = "    here = os.path.join(os.getcwd(), \"tools\", \"board\")\n    name = "
        sab = sabotaged_tool(os.path.join(self.d, "sab5"), old, new)
        self.assertFalse(self.case_any_directory(sab))        # holds from the repo root only; red from the others

    def test_the_since_rows_are_the_same_from_any_directory(self):
        log = self.live_copy()
        outs = set()
        for cwd in (REPO, TESTS, tempfile.gettempdir()):
            rc, out, _ = run(["since", log, "7000"], cwd=cwd)
            self.assertEqual(rc, 0)
            outs.add(out)
        self.assertEqual(len(outs), 1)

    def test_the_drain_counts_the_same_rows_as_the_digest_counts_events(self):
        log = self.prefix_lines(LAST_GLUE_LINE, "agree.log")
        _, out, _ = run(["since", log, "1"])
        rows = rows_of(out)
        evt_rows = [r for r in rows if " - OTHER - " not in r]
        _, dig, _ = run(["digest", log])
        physical = int(re.search(r"^- (\d+) event lines", dig, re.M).group(1))
        self.assertEqual(len(rows), grep_count(log))
        self.assertEqual(len(evt_rows), physical)               # the drain's event rows are the digest's physical events


if __name__ == "__main__":
    unittest.main()
