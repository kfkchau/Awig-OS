# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a read-only reader that resolves each board line number, file line and hash a plan names against the
# record, the tree and git; a regression module with plants that make it red). NON-GOAL: no offensive
# capability. Validated by running the module. Full declaration: SCOPE-STATEMENT.md.
"""C9-MAINT-11 acceptance A2-A4 — THE CITE CHECKER READS A RANGE WORD AND ADVISES WHERE A COLON-NUMBER HAS
TWO READINGS (planning/exec/C9-MAINT-11-THE-CITE-CHECKER-READS-A-RANGE-WORD-AND-ADVISES-WHERE-A-COLON-NUMBER-HAS-TWO-READINGS.md,
sha256 a80725275ed658d6a829a6d193f0c0a2dd5c14a910c4a621649dc97f51af74ae; mtr AUTHORED :7013, mtr :7015,
archi COUNTERSIGNED :7014).

tools/plan/plancites.py is driven on a SYNTHETIC world (its own plan, its own 7000-line board, its own tree, all
under a temp directory, passed by --board and --root). Every expected line is written BY HAND from the plan's
section 1 (F1, F2) and section 3 (A2, A3); none is read back from the tool's output.

  A2  F1: after a FILE cite, `:N to :M` and `:N through :M` (and a comma list followed by `to`) read as FILE
      cites of that path; `see`, `then` and `to the board` still end the continuation; a board range written
      `:6963 to :6971` with no file before it is two BOARD cites. Each case sits beside its control.
  A3  F2: `--advise` prints the other reading of a BOARD cite (an earlier path of the same line whose file has
      that line), prints none beyond the file, none with no earlier path, and the BARE-NAME note for a path with
      no directory that exists at the root; it moves no count, status or exit code; WITHOUT it the output is the
      output of the tool as it was before the edit (the two separators removed, which is the whole of the default
      change), except in the range-word cases.
  A4  the flag reads and writes nothing.

FIXTURE SCALE (disclosed): the plan's A3 writes "a file of 9 lines and a bare colon 5". By the grammar (section 1,
BOARD CITE: N is 3 to 5 digits) a bare `:5` is no cite at all, so the in-range / beyond-range pair is driven on a
120-line file with `:105` (a line of it) and `:150` (beyond it); the 9-line file serves the range-word cases,
where a one-digit number is a continuation. The tool is not touched by this adaptation.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "plan" / "plancites.py"

WORLD = {}


def _sum(r=0, m=0, b=0):
    return "SUMMARY %d cites: RESOLVES %d MISSING %d BEYOND-EOF %d GIT-OBJECT 0 FILE-SHA256 0 UNRESOLVED 0" % (
        r + m + b, r, m, b)


def setUpModule():
    tmp = Path(tempfile.mkdtemp(prefix="maint11-"))
    root = tmp / "root"
    (root / "pkg").mkdir(parents=True)
    (tmp / "cwd").mkdir()
    (tmp / "plans").mkdir()
    rows = ["EVT | 2026-10-01 | ITEM-%04d | NOTED | archi | row" % i for i in range(1, 7001)]
    (tmp / "board.log").write_text("\n".join(rows) + "\n")
    (root / "pkg" / "short.py").write_text("".join("row-%d\n" % i for i in range(1, 10)))      # 9 lines
    (root / "pkg" / "mod.py").write_text("".join("row-%d\n" % i for i in range(1, 121)))       # 120 lines
    (root / "bare.py").write_text("bare-1\nbare-2\nbare-3\n")                                  # at the root
    _BEFORE.clear()
    WORLD.update(tmp=tmp, root=root, board=tmp / "board.log", cwd=tmp / "cwd", plans=tmp / "plans", counter=0)


def tearDownModule():
    shutil.rmtree(str(WORLD["tmp"]), ignore_errors=True)


def make_plan(text):
    WORLD["counter"] += 1
    p = WORLD["plans"] / ("plan%d.md" % WORLD["counter"])
    p.write_bytes(text.encode("utf-8"))
    return p


def run_tool(plan_text, advise=False, tool=TOOL):
    """Run the tool as a script on a synthetic plan; returns (rc, stdout lines without the PLAN line, stderr)."""
    p = make_plan(plan_text)
    cmd = [sys.executable, str(tool), "--board", str(WORLD["board"]), "--root", str(WORLD["root"])]
    if advise:
        cmd.append("--advise")
    cmd.append(str(p))
    r = subprocess.run(cmd, cwd=str(WORLD["cwd"]), env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                       capture_output=True, text=True, timeout=120)
    out = r.stdout.split("\n")
    if out and out[-1] == "":
        out.pop()
    assert out and out[0].startswith("PLAN %s sha256 %s" % (
        p, hashlib.sha256(plan_text.encode("utf-8")).hexdigest())), out[:1]
    return r.returncode, out[1:], r.stderr


def _plant_copy(old, new, name):
    """A COPY of the tool with exactly ONE edit; the original is never touched."""
    src = TOOL.read_text()
    assert src.count(old) == 1, "plant target must occur exactly once: %r" % old
    d = WORLD["tmp"] / "plants" / name
    d.mkdir(parents=True)
    out = d / "plancites.py"
    out.write_text(src.replace(old, new))
    return out


# the two separators F1 adds, as they stand in RE_CONT
_SEP_TO = r"|\s+to\s+"
_SEP_THROUGH = r"|\s+through\s+"
_RE_CONT_LINE = r'RE_CONT = re.compile(r"(?:\s*,\s+and\s+|\s*[,;]\s*|\s+and\s+|\s+to\s+|\s+through\s+)"'
_RE_CONT_BEFORE = r'RE_CONT = re.compile(r"(?:\s*,\s+and\s+|\s*[,;]\s*|\s+and\s+)"'


_BEFORE = {}


def _before_tool():
    """The tool as it read a continuation BEFORE C9-MAINT-11: RE_CONT without the two range words. Every other
    edit of the unit is behind `--advise`, so this is the default-output reference."""
    if "tool" not in _BEFORE:
        _BEFORE["tool"] = _plant_copy(_RE_CONT_LINE, _RE_CONT_BEFORE, "before")
    return _BEFORE["tool"]


# ═══════════════════════════════════════════════════════════════════════════════════ A2 ═══
_RANGE_CASES = {
    "to": ("pkg/short.py :2 to :4\n",
           ["1 FILE pkg/short.py :2 -> RESOLVES row-2", "1 FILE pkg/short.py :4 -> RESOLVES row-4"], _sum(r=2)),
    "through": ("pkg/short.py :2 through :4\n",
                ["1 FILE pkg/short.py :2 -> RESOLVES row-2", "1 FILE pkg/short.py :4 -> RESOLVES row-4"],
                _sum(r=2)),
    "comma-list-then-to": ("pkg/short.py :1, :2 to :4\n",
                           ["1 FILE pkg/short.py :1 -> RESOLVES row-1",
                            "1 FILE pkg/short.py :2 -> RESOLVES row-2",
                            "1 FILE pkg/short.py :4 -> RESOLVES row-4"], _sum(r=3)),
    "glued-path-to": ("pkg/short.py:2 to :4\n",
                      ["1 FILE pkg/short.py:2 -> RESOLVES row-2", "1 FILE pkg/short.py :4 -> RESOLVES row-4"],
                      _sum(r=2)),
    "to-beyond-the-file-is-read-against-the-file": (
        "pkg/short.py :2 to :105\n",
        ["1 FILE pkg/short.py :2 -> RESOLVES row-2", "1 FILE pkg/short.py :105 -> BEYOND-EOF file has 9 lines"],
        _sum(r=1, b=1)),
}


class TestA2RangeWords(unittest.TestCase):
    def _expect(self, text, cites, summary, rc=0, advise=False, tool=TOOL):
        got_rc, lines, err = run_tool(text, advise=advise, tool=tool)
        self.assertEqual(lines, list(cites) + [summary], err)
        self.assertEqual(got_rc, rc)

    def test_to_after_a_file_cite_continues_the_file(self):
        text, cites, summary = _RANGE_CASES["to"]
        self._expect(text, cites, summary)

    def test_through_after_a_file_cite_continues_the_file(self):
        text, cites, summary = _RANGE_CASES["through"]
        self._expect(text, cites, summary)

    def test_a_comma_list_followed_by_to_continues_the_file(self):
        text, cites, summary = _RANGE_CASES["comma-list-then-to"]
        self._expect(text, cites, summary)

    def test_a_glued_cite_followed_by_to_continues_the_file(self):
        text, cites, summary = _RANGE_CASES["glued-path-to"]
        self._expect(text, cites, summary)

    def test_the_continued_number_is_read_against_the_inherited_file(self):
        text, cites, summary = _RANGE_CASES["to-beyond-the-file-is-read-against-the-file"]
        self._expect(text, cites, summary, rc=1)

    def test_see_does_not_continue_the_cite(self):
        self._expect("pkg/short.py :2 see :105\n",
                     ["1 FILE pkg/short.py :2 -> RESOLVES row-2",
                      "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105"], _sum(r=2))

    def test_then_does_not_continue_the_cite(self):
        self._expect("pkg/short.py :2 then :105\n",
                     ["1 FILE pkg/short.py :2 -> RESOLVES row-2",
                      "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105"], _sum(r=2))

    def test_to_the_board_does_not_continue_the_cite(self):
        self._expect("pkg/short.py :2 to the board :105\n",
                     ["1 FILE pkg/short.py :2 -> RESOLVES row-2",
                      "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105"], _sum(r=2))

    def test_a_word_that_merely_contains_to_does_not_continue_the_cite(self):
        # `into` and `tomorrow` are not the word `to`; the bare numbers are board cites
        self._expect("pkg/short.py :2 into :105 and tomorrow :106\n",
                     ["1 FILE pkg/short.py :2 -> RESOLVES row-2",
                      "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105",
                      "1 BOARD :106 -> RESOLVES NOTED archi ITEM-0106"], _sum(r=3))

    def test_a_board_range_with_no_file_before_it_is_two_board_cites(self):
        self._expect("see :6963 to :6971\n",
                     ["1 BOARD :6963 -> RESOLVES NOTED archi ITEM-6963",
                      "1 BOARD :6971 -> RESOLVES NOTED archi ITEM-6971"], _sum(r=2))

    def test_controls_the_reference_tool_without_the_separators_reads_the_range_as_board_cites(self):
        # the control beside the cases above: with the two separators removed the second number is a BOARD cite
        # of a 1-digit number, which is no cite at all, and the 3-digit one resolves as a board line (the misread)
        before = _before_tool()
        _rc, lines, _e = run_tool("pkg/short.py :2 to :4\n", tool=before)
        self.assertEqual(lines, ["1 FILE pkg/short.py :2 -> RESOLVES row-2", _sum(r=1)])
        _rc, lines, _e = run_tool("pkg/mod.py :2 to :105\n", tool=before)
        self.assertEqual(lines, ["1 FILE pkg/mod.py :2 -> RESOLVES row-2",
                                 "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105", _sum(r=2)])
        _rc, lines, _e = run_tool("pkg/mod.py :2 to :105\n")
        self.assertEqual(lines, ["1 FILE pkg/mod.py :2 -> RESOLVES row-2",
                                 "1 FILE pkg/mod.py :105 -> RESOLVES row-105", _sum(r=2)])

    def test_plant_removing_to_reds_the_to_cases_and_leaves_through_green(self):
        text, cites, summary = _RANGE_CASES["to"]
        planted = _plant_copy(_SEP_TO, "", "no-to")
        _rc, lines, _e = run_tool(text, tool=planted)
        self.assertNotEqual(lines, cites + [summary], "PLANT: without `to` the range must not read as file cites")
        self.assertEqual(lines, ["1 FILE pkg/short.py :2 -> RESOLVES row-2", _sum(r=1)])
        t2, c2, s2 = _RANGE_CASES["through"]
        _rc, lines2, _e = run_tool(t2, tool=planted)
        self.assertEqual(lines2, c2 + [s2], "the plant is exact: `through` still continues")

    def test_plant_removing_through_reds_the_through_case_and_leaves_to_green(self):
        text, cites, summary = _RANGE_CASES["through"]
        planted = _plant_copy(_SEP_THROUGH, "", "no-through")
        _rc, lines, _e = run_tool(text, tool=planted)
        self.assertNotEqual(lines, cites + [summary], "PLANT: without `through` the range must not read as file cites")
        self.assertEqual(lines, ["1 FILE pkg/short.py :2 -> RESOLVES row-2", _sum(r=1)])
        t2, c2, s2 = _RANGE_CASES["to"]
        _rc, lines2, _e = run_tool(t2, tool=planted)
        self.assertEqual(lines2, c2 + [s2], "the plant is exact: `to` still continues")

    def test_the_helper_refuses_a_plant_target_that_is_not_unique(self):
        with self.assertRaises(AssertionError):
            _plant_copy(r"\s+", "", "pbad")


# ═══════════════════════════════════════════════════════════════════════════════════ A3 ═══
class TestA3Advisory(unittest.TestCase):
    def test_a_bare_number_that_is_a_line_of_the_earlier_path_is_advised(self):
        text = "pkg/mod.py is long; see :105\n"
        rc, lines, err = run_tool(text, advise=True)
        self.assertEqual(lines, ["1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105", _sum(r=1),
                                 "ADVISE 1 BOARD :105 ALSO-READS pkg/mod.py :105 -> row-105"], err)
        self.assertEqual(rc, 0)

    def test_a_number_beyond_the_earlier_file_is_not_advised(self):
        rc, lines, err = run_tool("pkg/mod.py is long; see :150\n", advise=True)
        self.assertEqual(lines, ["1 BOARD :150 -> RESOLVES NOTED archi ITEM-0150", _sum(r=1)], err)
        self.assertEqual(rc, 0)

    def test_a_number_on_the_files_last_line_is_advised_and_the_next_is_not(self):
        _rc, lines, _e = run_tool("pkg/mod.py ends; see :120 and :121\n", advise=True)
        self.assertEqual(lines[-1:], ["ADVISE 1 BOARD :120 ALSO-READS pkg/mod.py :120 -> row-120"])
        self.assertEqual(sum(1 for x in lines if x.startswith("ADVISE")), 1)

    def test_a_line_with_no_earlier_path_is_not_advised(self):
        _rc, lines, _e = run_tool("see :105 and then pkg/mod.py is long\n", advise=True)
        self.assertEqual(lines, ["1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105", _sum(r=1)])

    def test_a_path_on_another_line_does_not_count(self):
        _rc, lines, _e = run_tool("pkg/mod.py is long\nsee :105\n", advise=True)
        self.assertEqual(lines, ["2 BOARD :105 -> RESOLVES NOTED archi ITEM-0105", _sum(r=1)])

    def test_the_nearest_earlier_path_that_holds_the_line_is_named(self):
        # pkg/short.py (9 lines) is nearer but has no line 105; pkg/mod.py (120 lines) is named
        _rc, lines, _e = run_tool("pkg/mod.py then pkg/short.py and the note :105\n", advise=True)
        self.assertEqual(lines[-1], "ADVISE 1 BOARD :105 ALSO-READS pkg/mod.py :105 -> row-105")

    def test_a_path_that_does_not_exist_is_not_advised(self):
        _rc, lines, _e = run_tool("pkg/gone.py is long; see :105\n", advise=True)
        self.assertEqual(lines, ["1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105", _sum(r=1)])

    def test_a_board_cite_ten_words_after_a_path_is_still_advised_the_tool_does_not_judge(self):
        _rc, lines, _e = run_tool("pkg/mod.py is named once and then a ruling follows at :110\n", advise=True)
        self.assertEqual(lines[-1], "ADVISE 1 BOARD :110 ALSO-READS pkg/mod.py :110 -> row-110")

    def test_a_bare_name_that_exists_at_the_root_is_advised(self):
        rc, lines, err = run_tool("bare.py:2\n", advise=True)
        self.assertEqual(lines, ["1 FILE bare.py:2 -> RESOLVES bare-2", _sum(r=1),
                                 "ADVISE 1 FILE bare.py BARE-NAME resolved at the repository root as written"], err)
        self.assertEqual(rc, 0)

    def test_every_cite_of_a_bare_name_is_advised_including_a_continuation(self):
        _rc, lines, _e = run_tool("bare.py:1 and :3\n", advise=True)
        self.assertEqual(lines[-2:], ["ADVISE 1 FILE bare.py BARE-NAME resolved at the repository root as written"] * 2)

    def test_a_bare_name_that_does_not_exist_is_missing_as_before_and_not_advised(self):
        rc, lines, _e = run_tool("nobare.py:2\n", advise=True)
        self.assertEqual(lines, ["1 FILE nobare.py:2 -> MISSING no such file", _sum(m=1)])
        self.assertEqual(rc, 1)

    def test_a_path_with_a_directory_is_not_a_bare_name(self):
        _rc, lines, _e = run_tool("pkg/short.py:2\n", advise=True)
        self.assertEqual(lines, ["1 FILE pkg/short.py:2 -> RESOLVES row-2", _sum(r=1)])


_MIXED = ("pkg/mod.py is long; see :105 and :150, then :6970 and :9999\n"
          "bare.py:2 and pkg/short.py :2 to :4 and pkg/gone.py:1\n"
          "pkg/short.py:1, see :105\n")
_NON_RANGE_CASES = (
    "pkg/mod.py is long; see :105\n",
    "pkg/mod.py is long; see :150 and :9999\n",
    "bare.py:2 and nobare.py:1\n",
    "pkg/short.py :2 see :105 then :106\n",
    "see :6963 to :6971\n",
    "pkg/short.py:1, :2 and :9; pkg/mod.py:121\n",
    "words only, 5 modules in 3.5 s\n",
)


class TestA3TheFlagMovesNothing(unittest.TestCase):
    def test_the_flag_changes_no_count_no_status_and_no_exit_code(self):
        for text in _NON_RANGE_CASES + (_MIXED,):
            rc0, base, _e0 = run_tool(text)
            rc1, adv, _e1 = run_tool(text, advise=True)
            self.assertEqual(rc0, rc1, text)
            self.assertEqual([x for x in adv if not x.startswith("ADVISE ")], base, text)
            # the ADVISE lines come last, after the SUMMARY, and only there
            summary_at = max(i for i, x in enumerate(adv) if x.startswith("SUMMARY "))
            self.assertTrue(all(x.startswith("ADVISE ") for x in adv[summary_at + 1:]), text)
            self.assertEqual(summary_at, len(base) - 1, text)

    def test_the_mixed_plan_is_read_exactly_as_written_by_hand(self):
        rc, lines, _e = run_tool(_MIXED, advise=True)
        self.assertEqual(lines, [
            "1 BOARD :105 -> RESOLVES NOTED archi ITEM-0105",
            "1 BOARD :150 -> RESOLVES NOTED archi ITEM-0150",
            "1 BOARD :6970 -> RESOLVES NOTED archi ITEM-6970",
            "1 BOARD :9999 -> MISSING board has 7000 lines",
            "2 FILE bare.py:2 -> RESOLVES bare-2",
            "2 FILE pkg/short.py :2 -> RESOLVES row-2",
            "2 FILE pkg/short.py :4 -> RESOLVES row-4",
            "2 FILE pkg/gone.py:1 -> MISSING no such file",
            "3 FILE pkg/short.py:1 -> RESOLVES row-1",
            "3 BOARD :105 -> RESOLVES NOTED archi ITEM-0105",
            _sum(r=8, m=2),
            "ADVISE 1 BOARD :105 ALSO-READS pkg/mod.py :105 -> row-105",
            "ADVISE 2 FILE bare.py BARE-NAME resolved at the repository root as written"])
        self.assertEqual(rc, 1)

    def test_without_the_flag_the_output_is_the_tool_as_it_was_before_the_edit(self):
        before = _before_tool()
        for text in _NON_RANGE_CASES + (_MIXED.replace(" to :4", ""),):
            self.assertEqual(run_tool(text), run_tool(text, tool=before), text)

    def test_without_the_flag_only_the_range_word_cases_differ_from_the_tool_as_it_was(self):
        before = _before_tool()
        for key, (text, _cites, _summary) in _RANGE_CASES.items():
            self.assertNotEqual(run_tool(text), run_tool(text, tool=before), key)

    def test_plant_the_advisory_printed_without_the_flag_reds_the_byte_equality(self):
        text = "pkg/mod.py is long; see :105\n"
        before = _before_tool()
        self.assertEqual(run_tool(text), run_tool(text, tool=before), "CONTROL: green on the unplanted tool")
        planted = _plant_copy("    if advise:\n        for a_line", "    if True:\n        for a_line", "advise-on")
        self.assertNotEqual(run_tool(text, tool=planted), run_tool(text, tool=before),
                            "PLANT: advisory on by default must red the byte-equality")
        self.assertEqual(run_tool(text, tool=planted)[1][-1], "ADVISE 1 BOARD :105 ALSO-READS pkg/mod.py :105 -> row-105")

    def test_plant_the_bound_of_the_file_made_true_reds_the_beyond_case(self):
        # without the bound the printer reads a line the file does not have: the run dies, where the control
        # prints no ADVISE line and exits as the run without the flag does
        text = "pkg/mod.py is long; see :150\n"
        rc, lines, _e = run_tool(text, advise=True)
        self.assertEqual((rc, sum(1 for x in lines if x.startswith("ADVISE"))), (0, 0), "CONTROL: none beyond the file")
        planted = _plant_copy('1 <= g["n"] <= len(flines)', "True", "no-bound")
        rc2, lines2, err2 = run_tool(text, advise=True, tool=planted)
        self.assertNotEqual((rc2, lines2), (rc, lines), "PLANT: without the bound the beyond case must red")
        self.assertIn("IndexError", err2)

    def test_plant_a_count_moved_by_the_advisory_is_seen_by_the_equality(self):
        # a planted advisory that also counts itself as a cite: the SUMMARY of the flagged run must differ
        text = "pkg/mod.py is long; see :105\n"
        _rc, base, _e = run_tool(text)
        planted = _plant_copy('"%s %d" % (s, counts[s]) for s in STATUSES)), file=out)\n    if advise:',
                              '"%s %d" % (s, counts[s] + (1 if s == "RESOLVES" and advise else 0)) '
                              'for s in STATUSES)), file=out)\n    if advise:', "count-moved")
        _rc, adv, _e = run_tool(text, advise=True, tool=planted)
        self.assertNotEqual([x for x in adv if not x.startswith("ADVISE ")], base,
                            "PLANT: a count moved by the flag must be visible to the comparison")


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


class TestA4TheFlagReadsAndWritesNothing(unittest.TestCase):
    def test_plan_board_tree_cwd_and_tools_plan_unchanged_under_the_flag(self):
        plan = make_plan(_MIXED)
        dirs = (WORLD["tmp"], REPO / "tools" / "plan")
        before = _snapshot(*dirs)
        names = sorted(os.listdir(str(REPO / "tools" / "plan")))
        r = subprocess.run([sys.executable, str(TOOL), "--advise", "--board", str(WORLD["board"]),
                            "--root", str(WORLD["root"]), str(plan)], cwd=str(WORLD["cwd"]),
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ADVISE ", r.stdout)
        self.assertEqual(before, _snapshot(*dirs))
        self.assertEqual(os.listdir(str(WORLD["cwd"])), [])
        self.assertEqual(sorted(os.listdir(str(REPO / "tools" / "plan"))), names)

    def test_a_missing_plan_exits_2_with_or_without_the_flag(self):
        for extra in ([], ["--advise"]):
            r = subprocess.run([sys.executable, str(TOOL)] + extra + [str(WORLD["plans"] / "none.md")],
                               cwd=str(WORLD["cwd"]), env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                               capture_output=True, text=True, timeout=120)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, "")


if __name__ == "__main__":
    unittest.main()
