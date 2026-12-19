# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a read-only reader that resolves each board line number, file line and hash a plan names against the
# record, the tree and git; a regression module with plants that make it red). NON-GOAL: no offensive
# capability. Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-9 acceptance A1-A4 — THE CITES OF A PLAN ARE RE-TAKEN BY A TOOL, NOT TYPED
(planning/exec/C9-MAINT-9-THE-CITES-OF-A-PLAN-ARE-RETAKEN-BY-A-TOOL.md, sha256
e11e496a87b55692eaeb9739ea855b7a18015cb94b56e08ca0a0be63aa85cb41; mtr AUTHORED RE-MINT 1 :6497, archi
ORBIT-CLEAR :6501).

tools/plan/plancites.py PLAN.md prints, per cite, what the cite points to NOW. This module drives it on a
SYNTHETIC world (its own plan, its own 150-line board, its own tree with a git repository, all under a temp
directory, passed by --board and --root). Every expected line below is written BY HAND from the plan's
section 3 A1 definitions; none is read back from the tool's output.

  A2  the boundary values, one test each (board 1 / last / last+1 / 0, ranges, file 1 / last / last+1 / 0 /
      reversed / missing path, continuation lists, bare :N as BOARD, zero cites, empty plan, the three hash
      outcomes and the digit-less word).
  A3  two plants through this module's own helper (one edit of the tool's source each, on a COPY): the board
      bound moved by one reds the last-line test; the within-file test made a constant true reds the
      last+1 test. Each plant is shown red with its control green.
  A4  the tool reads and writes nothing: plan, board and tree byte-identical, no new file in the temp tree or
      the working directory, no .pyc into tools/plan.

THE GRAMMAR READING THAT SHAPES THE TESTS: a BOARD cite is 3 to 5 digits (section 1), so board line 1 is
written `:001` and line 0 `:000`; the short shapes `:5-7` / `:7-5` of A2 are driven on FILE cites, where the
grammar admits one digit, and as `:105-107` / `:107-105` on the board.
"""
import hashlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "plan" / "plancites.py"

_GIT_ENV = {
    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_AUTHOR_DATE": "2026-10-01T00:00:00Z",
    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", "GIT_COMMITTER_DATE": "2026-10-01T00:00:00Z",
}

WORLD = {}


def _sum(r=0, m=0, b=0, g=0, f=0, u=0):
    """The summary line, by the A1 definition: the six statuses in a fixed order."""
    return "SUMMARY %d cites: RESOLVES %d MISSING %d BEYOND-EOF %d GIT-OBJECT %d FILE-SHA256 %d UNRESOLVED %d" % (
        r + m + b + g + f + u, r, m, b, g, f, u)


def setUpModule():
    tmp = Path(tempfile.mkdtemp(prefix="maint9-"))
    root = tmp / "root"
    (root / "pkg").mkdir(parents=True)
    (tmp / "cwd").mkdir()
    (tmp / "plans").mkdir()
    # the synthetic board: 150 lines, one event per line (EVT | date | item | VERB | seat | text)
    rows = []
    for i in range(1, 151):
        if i == 1:
            rows.append("EVT | 2026-10-01 | ITEM-001 | AUTHORED | mtr | first")
        elif i == 150:
            rows.append("EVT | 2026-10-02 | ITEM-150 | CLOSED | mgr | last")
        elif i == 140:
            rows.append("EVT | 2026-10-01 | " + "LONGITEM" * 20 + " | NOTED | archi | long")
        else:
            rows.append("EVT | 2026-10-01 | ITEM-%03d | NOTED | archi | middle" % i)
    (tmp / "board.log").write_text("\n".join(rows) + "\n")
    # the synthetic tree: a 9-line file, an empty file, a file whose line 1 is 150 characters
    (root / "pkg" / "mod.py").write_text("".join("row-%d\n" % i for i in range(1, 10)))
    (root / "pkg" / "empty.py").write_text("")
    (root / "pkg" / "long.md").write_text("x" * 150 + "\n")
    env = dict(os.environ, **_GIT_ENV)
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "commit", "-q", "-m", "synthetic"]):
        subprocess.run(cmd, cwd=str(root), env=env, check=True, capture_output=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), env=env, check=True,
                          capture_output=True, text=True).stdout.strip()
    WORLD.update(tmp=tmp, root=root, board=tmp / "board.log", cwd=tmp / "cwd", plans=tmp / "plans",
                 head=head, counter=0)


def tearDownModule():
    shutil.rmtree(str(WORLD["tmp"]), ignore_errors=True)


def make_plan(text):
    WORLD["counter"] += 1
    p = WORLD["plans"] / ("plan%d.md" % WORLD["counter"])
    p.write_bytes(text.encode("utf-8"))
    return p


def run_tool(plan_text, tool=TOOL, board=None, root=None, plan_path=None):
    """Run the tool as a script on a synthetic plan; returns (rc, stdout lines, plan path, stderr)."""
    p = plan_path if plan_path is not None else make_plan(plan_text)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, str(tool), "--board", str(board or WORLD["board"]),
                        "--root", str(root or WORLD["root"]), str(p)],
                       cwd=str(WORLD["cwd"]), env=env, capture_output=True, text=True, timeout=120)
    out = r.stdout.split("\n")
    if out and out[-1] == "":
        out.pop()
    return r.returncode, out, p, r.stderr


def plan_line(path, text, nlines):
    return "PLAN %s sha256 %s lines %d" % (path, hashlib.sha256(text.encode("utf-8")).hexdigest(), nlines)


class Driven(unittest.TestCase):
    def expect(self, text, nlines, cites, summary, rc, tool=TOOL):
        """Run the tool on `text`; the output must be exactly: the PLAN line, `cites`, then `summary`."""
        got_rc, lines, path, err = run_tool(text, tool=tool)
        self.assertEqual(lines, [plan_line(path, text, nlines)] + list(cites) + [summary], err)
        self.assertEqual(got_rc, rc)


# ═══════════════════════════════════════════════════════════════════════════════════ A2 ═══
class TestA2Board(Driven):
    def test_board_line_1(self):
        self.expect("see :001\n", 1, ["1 BOARD :001 -> RESOLVES AUTHORED mtr ITEM-001"], _sum(r=1), 0)

    def test_board_last_line(self):
        self.expect("see :150\n", 1, ["1 BOARD :150 -> RESOLVES CLOSED mgr ITEM-150"], _sum(r=1), 0)

    def test_board_last_plus_one(self):
        self.expect("see :151\n", 1, ["1 BOARD :151 -> MISSING board has 150 lines"], _sum(m=1), 1)

    def test_board_line_0(self):
        self.expect("see :000\n", 1, ["1 BOARD :000 -> MISSING line 0 (lines start at 1)"], _sum(m=1), 1)

    def test_board_range_resolves(self):
        self.expect("see :105-107\n", 1,
                    ["1 BOARD :105-107 -> RESOLVES NOTED archi ITEM-105 .. NOTED archi ITEM-107"],
                    _sum(r=1), 0)

    def test_board_range_colon_form_resolves(self):
        self.expect("see :100-:102\n", 1,
                    ["1 BOARD :100-:102 -> RESOLVES NOTED archi ITEM-100 .. NOTED archi ITEM-102"],
                    _sum(r=1), 0)

    def test_board_range_ending_on_last_line_resolves(self):
        self.expect("see :148-150\n", 1,
                    ["1 BOARD :148-150 -> RESOLVES NOTED archi ITEM-148 .. CLOSED mgr ITEM-150"],
                    _sum(r=1), 0)

    def test_board_range_end_above_count(self):
        self.expect("see :140-155\n", 1, ["1 BOARD :140-155 -> MISSING board has 150 lines"], _sum(m=1), 1)

    def test_board_range_reversed(self):
        self.expect("see :107-105\n", 1, ["1 BOARD :107-105 -> MISSING end below start"], _sum(m=1), 1)

    def test_board_what_is_cut_at_100_characters(self):
        # verb + seat + item = "NOTED archi " (12) + 88 of the item's 160 characters
        self.expect("see :140\n", 1, ["1 BOARD :140 -> RESOLVES NOTED archi " + "LONGITEM" * 11], _sum(r=1), 0)

    def test_bare_colon_n_with_no_path_is_a_board_cite(self):
        self.expect("a note :120 and then words\n", 1,
                    ["1 BOARD :120 -> RESOLVES NOTED archi ITEM-120"], _sum(r=1), 0)

    def test_shapes_that_are_not_cites(self):
        text = ("at 00:25 on 2026-10-10 13:45:59, ratio 1:100, http://localhost:8080/x, :12 and :7,\n"
                "a six-digit :123456 and a hex-like ab12cd34ef.txt and facade and deadbeef\n")
        self.expect(text, 2, [], _sum(), 0)


class TestA2File(Driven):
    def test_file_line_1(self):
        self.expect("pkg/mod.py:1\n", 1, ["1 FILE pkg/mod.py:1 -> RESOLVES row-1"], _sum(r=1), 0)

    def test_file_last_line(self):
        self.expect("pkg/mod.py:9\n", 1, ["1 FILE pkg/mod.py:9 -> RESOLVES row-9"], _sum(r=1), 0)

    def test_file_last_plus_one(self):
        self.expect("pkg/mod.py:10\n", 1, ["1 FILE pkg/mod.py:10 -> BEYOND-EOF file has 9 lines"],
                    _sum(b=1), 1)

    def test_file_line_0(self):
        self.expect("pkg/mod.py:0\n", 1, ["1 FILE pkg/mod.py:0 -> MISSING line 0 (lines start at 1)"],
                    _sum(m=1), 1)

    def test_file_range_resolves_and_prints_its_first_line(self):
        self.expect("pkg/mod.py:5-7\n", 1, ["1 FILE pkg/mod.py:5-7 -> RESOLVES row-5"], _sum(r=1), 0)

    def test_file_range_end_above_count(self):
        self.expect("pkg/mod.py:7-12\n", 1, ["1 FILE pkg/mod.py:7-12 -> BEYOND-EOF file has 9 lines"],
                    _sum(b=1), 1)

    def test_file_range_reversed(self):
        self.expect("pkg/mod.py:7-5\n", 1, ["1 FILE pkg/mod.py:7-5 -> MISSING end below start"],
                    _sum(m=1), 1)

    def test_file_missing_path(self):
        self.expect("pkg/gone.py:3\n", 1, ["1 FILE pkg/gone.py:3 -> MISSING no such file"], _sum(m=1), 1)

    def test_file_empty_file_has_no_line_1(self):
        self.expect("pkg/empty.py:1\n", 1, ["1 FILE pkg/empty.py:1 -> BEYOND-EOF file has 0 lines"],
                    _sum(b=1), 1)

    def test_file_what_is_cut_at_100_characters(self):
        self.expect("pkg/long.md:1\n", 1, ["1 FILE pkg/long.md:1 -> RESOLVES " + "x" * 100], _sum(r=1), 0)

    def test_file_cite_with_a_single_space_before_the_colon(self):
        self.expect("pkg/mod.py :4\n", 1, ["1 FILE pkg/mod.py :4 -> RESOLVES row-4"], _sum(r=1), 0)

    def test_continuation_list_is_three_file_cites_of_that_path(self):
        self.expect("pkg/mod.py :2-3, :5 and :9\n", 1,
                    ["1 FILE pkg/mod.py :2-3 -> RESOLVES row-2",
                     "1 FILE pkg/mod.py :5 -> RESOLVES row-5",
                     "1 FILE pkg/mod.py :9 -> RESOLVES row-9"], _sum(r=3), 0)

    def test_continuation_separators_semicolon_and_comma_and(self):
        self.expect("pkg/mod.py:1; :2, and :3\n", 1,
                    ["1 FILE pkg/mod.py:1 -> RESOLVES row-1",
                     "1 FILE pkg/mod.py :2 -> RESOLVES row-2",
                     "1 FILE pkg/mod.py :3 -> RESOLVES row-3"], _sum(r=3), 0)

    def test_continuation_beyond_eof_is_read_against_the_inherited_path(self):
        self.expect("pkg/mod.py:1, :105\n", 1,
                    ["1 FILE pkg/mod.py:1 -> RESOLVES row-1",
                     "1 FILE pkg/mod.py :105 -> BEYOND-EOF file has 9 lines"], _sum(r=1, b=1), 1)

    def test_text_that_is_not_a_separator_ends_the_continuation(self):
        # ", see " is not a bare separator, so :105 is read as a BOARD cite
        self.expect("pkg/mod.py:1, see :105\n", 1,
                    ["1 FILE pkg/mod.py:1 -> RESOLVES row-1",
                     "1 BOARD :105 -> RESOLVES NOTED archi ITEM-105"], _sum(r=2), 0)

    def test_one_digit_colon_n_without_a_separator_is_no_cite(self):
        self.expect("pkg/mod.py:1 then :2\n", 1, ["1 FILE pkg/mod.py:1 -> RESOLVES row-1"], _sum(r=1), 0)


class TestA2Hash(Driven):
    def test_hash_that_is_a_git_object(self):
        tok = WORLD["head"][:10]
        self.assertTrue(any(c.isdigit() for c in tok), "fixture commit prefix must carry a digit")
        text = "head %s done\n" % tok
        self.expect(text, 1, ["1 HASH %s -> GIT-OBJECT commit" % tok], _sum(g=1), 0)

    def test_hash_that_is_a_file_sha256_prefix(self):
        data = (WORLD["root"] / "pkg" / "mod.py").read_bytes()
        tok = hashlib.sha256(data).hexdigest()[:12]
        self.assertTrue(any(c.isdigit() for c in tok))
        text = "sha %s of pkg/mod.py\n" % tok
        self.expect(text, 1, ["1 HASH %s -> FILE-SHA256 pkg/mod.py" % tok], _sum(f=1), 0)

    def test_hash_that_is_neither_is_unresolved_and_not_a_failure(self):
        text = "x deadbeef00 y\n"
        self.expect(text, 1, ["1 HASH deadbeef00 -> UNRESOLVED no git object, no named file has this sha256 prefix"],
                    _sum(u=1), 0)

    def test_a_facade_shaped_word_is_not_a_cite(self):
        self.expect("a facade and deadbeef and decade\n", 1, [], _sum(), 0)

    def test_hash_of_the_plan_itself_is_resolved_by_the_resolver(self):
        # a plan cannot hold its own sha256, so the branch is driven on the resolver with the plan sha given
        spec = importlib.util.spec_from_file_location("plancites_t", str(TOOL))
        keep = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            sys.dont_write_bytecode = keep
        plan_sha = hashlib.sha256(b"a plan body").hexdigest()
        tok = plan_sha[:10]
        self.assertTrue(any(c.isdigit() for c in tok))
        self.assertEqual(mod.resolve_hash(tok, plan_sha, [], str(WORLD["root"]), {}),
                         ("FILE-SHA256", "(the plan itself)"))
        self.assertEqual(mod.resolve_hash("0f0f0f0f0f", plan_sha, [], str(WORLD["root"]), {})[0], "UNRESOLVED")


class TestA2Plans(Driven):
    def test_plan_with_zero_cites(self):
        text = "words only, 355 modules in 6,644.9 s\n"
        self.expect(text, 1, [], _sum(), 0)
        _rc, lines, _p, _e = run_tool(text)
        self.assertIn("0 cites", lines[-1])

    def test_empty_plan_file(self):
        self.expect("", 0, [], _sum(), 0)

    def test_plan_without_a_final_newline_counts_its_last_line(self):
        self.expect("a\nsee :001", 2, ["2 BOARD :001 -> RESOLVES AUTHORED mtr ITEM-001"], _sum(r=1), 0)

    def test_order_line_numbers_and_summary_over_many_cites(self):
        text = ("head\n"
                "pkg/mod.py:2 then :151 and pkg/gone.py:1\n"
                "\n"
                "x %s y :100\n" % WORLD["head"][:10])
        self.expect(text, 4,
                    ["2 FILE pkg/mod.py:2 -> RESOLVES row-2",
                     "2 BOARD :151 -> MISSING board has 150 lines",
                     "2 FILE pkg/gone.py:1 -> MISSING no such file",
                     "4 HASH %s -> GIT-OBJECT commit" % WORLD["head"][:10],
                     "4 BOARD :100 -> RESOLVES NOTED archi ITEM-100"],
                    _sum(r=2, m=2, g=1), 1)

    def test_a_plan_that_does_not_exist_exits_2(self):
        rc, lines, _p, err = run_tool("", plan_path=WORLD["plans"] / "no-such-plan.md")
        self.assertEqual(rc, 2)
        self.assertEqual(lines, [])
        self.assertIn("no such plan", err)

    def test_an_unreadable_board_with_a_board_cite_exits_2_and_without_one_does_not(self):
        rc, _l, _p, err = run_tool("see :001\n", board=WORLD["tmp"] / "no-board.log")
        self.assertEqual(rc, 2)
        self.assertIn("cannot read board", err)
        rc2, lines2, p2, _e = run_tool("pkg/mod.py:1\n", board=WORLD["tmp"] / "no-board.log")
        self.assertEqual(rc2, 0)
        self.assertEqual(lines2[1], "1 FILE pkg/mod.py:1 -> RESOLVES row-1")

    def test_a_plan_that_changes_between_its_two_reads_prints_unstable(self):
        spec = importlib.util.spec_from_file_location("plancites_u", str(TOOL))
        keep = sys.dont_write_bytecode
        sys.dont_write_bytecode = True
        try:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
        finally:
            sys.dont_write_bytecode = keep
        plan = make_plan("see :001\n")
        real = mod._read_bytes
        calls = {"n": 0}

        def flaky(path):
            if str(path) == str(plan):
                calls["n"] += 1
                return b"see :001\n" if calls["n"] == 1 else b"see :001\nmore\n"
            return real(path)

        mod._read_bytes = flaky
        out = io.StringIO()
        rc = mod.run(plan, str(WORLD["board"]), str(WORLD["root"]), out)
        a = hashlib.sha256(b"see :001\n").hexdigest()
        b = hashlib.sha256(b"see :001\nmore\n").hexdigest()
        self.assertEqual(out.getvalue().split("\n")[0], "PLAN %s UNSTABLE sha256 %s %s lines 1" % (plan, a, b))
        self.assertEqual(rc, 0)


# ═══════════════════════════════════════════════════════════════════════════════════ A3 ═══
def _plant_copy(old, new, name):
    """A COPY of the tool with exactly ONE edit; the original is never touched."""
    src = TOOL.read_text()
    assert src.count(old) == 1, "plant target must occur exactly once: %r" % old
    d = WORLD["tmp"] / "plants" / name
    d.mkdir(parents=True)
    out = d / "plancites.py"
    out.write_text(src.replace(old, new))
    return out


_LAST_BOARD = ("see :150\n", ["1 BOARD :150 -> RESOLVES CLOSED mgr ITEM-150"], _sum(r=1), 0)
_PAST_FILE = ("pkg/mod.py:10\n", ["1 FILE pkg/mod.py:10 -> BEYOND-EOF file has 9 lines"], _sum(b=1), 1)


def _run_matches(tool, case):
    text, cites, summary, rc = case
    got_rc, lines, path, _e = run_tool(text, tool=tool)
    return got_rc == rc and lines == [plan_line(path, text, 1)] + cites + [summary], got_rc, lines


class TestA3Plants(unittest.TestCase):
    def test_plant_1_board_bound_moved_by_one_reds_the_last_line_test(self):
        ok, _rc, _l = _run_matches(TOOL, _LAST_BOARD)
        self.assertTrue(ok, "CONTROL: the unplanted tool resolves the board's last line")
        planted = _plant_copy("n_ok = 1 <= n <= count", "n_ok = 1 <= n < count", "p1")
        ok2, rc2, lines2 = _run_matches(planted, _LAST_BOARD)
        self.assertFalse(ok2, "PLANT 1 must red the last-line test")
        self.assertEqual(rc2, 1)
        self.assertEqual(lines2[1], "1 BOARD :150 -> MISSING board has 150 lines")

    def test_plant_2_within_file_test_made_true_reds_the_last_plus_one_test(self):
        ok, _rc, _l = _run_matches(TOOL, _PAST_FILE)
        self.assertTrue(ok, "CONTROL: the unplanted tool reports a cite beyond the file")
        planted = _plant_copy("within = n <= count and (m is None or m <= count)", "within = True", "p2")
        ok2, rc2, lines2 = _run_matches(planted, _PAST_FILE)
        self.assertFalse(ok2, "PLANT 2 must red the last+1 test")
        self.assertFalse(any("BEYOND-EOF" in x for x in lines2), lines2)

    def test_the_helper_refuses_a_plant_target_that_is_not_unique(self):
        with self.assertRaises(AssertionError):
            _plant_copy("count", "KOUNT", "pbad")


# ═══════════════════════════════════════════════════════════════════════════════════ A4 ═══
def _snapshot(*dirs):
    snap = {}
    for d in dirs:
        for dp, dn, fn in os.walk(str(d)):
            for n in dn:
                snap[os.path.join(dp, n)] = "DIR"
            for n in fn:
                p = os.path.join(dp, n)
                with open(p, "rb") as fh:
                    snap[p] = hashlib.sha256(fh.read()).hexdigest()
    return snap


class TestA4ReadsAndWritesNothing(unittest.TestCase):
    def test_plan_board_tree_cwd_and_tools_plan_unchanged(self):
        text = ("see :001 and :150 and :151, pkg/mod.py :2-3, :9 and pkg/gone.py:1\n"
                "%s and deadbeef00 and sha %s of pkg/mod.py\n" % (
                    WORLD["head"][:10], hashlib.sha256((WORLD["root"] / "pkg" / "mod.py").read_bytes()).hexdigest()[:12]))
        plan = make_plan(text)
        dirs = (WORLD["tmp"], REPO / "tools" / "plan")
        before = _snapshot(*dirs)
        before_names = sorted(os.listdir(str(REPO / "tools" / "plan")))
        rc, lines, _p, _e = run_tool(text, plan_path=plan)
        after = _snapshot(*dirs)
        self.assertEqual(rc, 1)                       # the run did real work (it found MISSING cites)
        self.assertEqual(len(lines), 1 + 9 + 1)       # PLAN + 9 cites + SUMMARY
        self.assertEqual(before, after)               # every file under the temp tree and tools/plan: same sha256
        self.assertEqual(os.listdir(str(WORLD["cwd"])), [])      # nothing written in the working directory
        self.assertEqual(sorted(os.listdir(str(REPO / "tools" / "plan"))), before_names)
        self.assertEqual(hashlib.sha256(plan.read_bytes()).hexdigest(), hashlib.sha256(text.encode()).hexdigest())

    def test_the_run_leaves_the_real_board_and_the_real_plan_byte_identical(self):
        board = REPO / "planning" / "build" / "BOARD-EVENTS.log"
        planfile = REPO / "planning" / "exec" / "C9-MAINT-9-THE-CITES-OF-A-PLAN-ARE-RETAKEN-BY-A-TOOL.md"
        names_before = sorted(os.listdir(str(REPO / "tools" / "plan")))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        data_before = board.read_bytes()          # autosync only APPENDS to the board; guard the prefix
        hb = hashlib.sha256(data_before).hexdigest()
        r = subprocess.run([sys.executable, str(TOOL), str(planfile)], cwd=str(WORLD["cwd"]), env=env,
                           capture_output=True, text=True, timeout=120)
        self.assertIn(r.returncode, (0, 1))
        self.assertTrue(r.stdout.startswith("PLAN "))
        with open(str(board), "rb") as fh:
            head = fh.read(len(data_before))
        self.assertEqual(hashlib.sha256(head).hexdigest(), hb)  # the bytes that were there are the bytes that are
        self.assertEqual(sorted(os.listdir(str(REPO / "tools" / "plan"))), names_before)
        self.assertEqual(os.listdir(str(WORLD["cwd"])), [])


if __name__ == "__main__":
    unittest.main()
