# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a host-side and one lab check that the small shell lists the ten small programs with the word programs and hands one typed line to one of them with the word run, over a list held in memory, and that the stick carries them: the data file, the part, the typed Snake, the in-memory list mode and the stick's tree list). NON-GOAL: no offensive capability. It writes no file of the tree; the lab class boots only inside its window. Validated by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""AWIG-SH1-K29-THE-SHELL-LISTS-THE-TEN-SMALL-PROGRAMS-AND-RUNS-ONE-V3 (planning/exec/AWIG-SH1-K29-THE-SHELL-LISTS-THE-TEN-SMALL-PROGRAMS-AND-RUNS-ONE-V3.md).

THE ONE CLAIM: on the stick the shell lists the ten small programs and runs one.

  THE DATA     experiment/kit/PROGRAMS.tsv: the three sentences and one row for each of the ten (word, folder, module, what, one example line); the word 'run' is not in it.
  THE PART     experiment/shell/shell_programs.py: 'programs' prints the sentences and the ten lines; 'run NAME LINE' (one count for each length of a line) hands the line to the program over a list held in memory;
               'run NAME q' ends it; 'run snake' alone is one tick; a wrong name or a line a program cannot take is one usage line, never a Traceback; the part writes no file.
  THE MEMORY   experiment/base/store.py's one mode, Store(path, memory=True): the rows of a list in memory, read back by read_rows(path) with the same checks; the file mode as it was.
  SNAKE TYPED  experiment/snake/typed.py: the nine's contract over the Game of game.py, the board drawn from the Game's view, equal to play.py's at every tick of experiment/runs/SCRIPT-1.txt.
  THE TREE     tools/probe/make-stick.sh's two lists carry the ten, their base and kit, and for Snake only game.py, readings.py, typed.py and MEANINGS.tsv; no carried file imports curses.
  THE LAB      ONE class (window AWIGOS_K29_CLASSES=lab): the stick typed 'programs', each program's example line as 'run NAME LINE', the tested act and 'end' (K23's sender of a list of lines); judged by a pure function that
               is shown able to fail on a fabricated serial.
"""
import importlib
import importlib.util
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
for _p in (os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.append(_p)

EXP = os.path.join(ROOT, "experiment")
SHELLDIR = os.path.join(EXP, "shell")
PART_FILE = os.path.join(SHELLDIR, "shell_programs.py")                     # experiment/shell/shell_programs.py
DATA_FILE = os.path.join(EXP, "kit", "PROGRAMS.tsv")
STICK = os.path.join(ROOT, "tools", "probe", "make-stick.sh")
SENTENCES = ["Where the shell holds the programs' rows, every program in this list but the clock is on Awig OS's record.",
             "The one decider decides each act of their rows before it is written, and each step that you type says its cites.",
             "The clock is not on the record: its list lives in memory and ends when the shell ends."]       # RE-CUT (mtr's line :13720, mgr's item (e), 13 Dec 2026): the three sentences as they are true to the code since sitting 2b, typed here as the test's own input. This is THE ONE PIN that read the former three; its guard is sentence_problems below
KEPT_SENTENCES = ["These ten programs are not on Awig OS's record.",
                  "The gate decides none of their lines, and no row is written for them.",
                  "Their lists live in memory and end when the shell ends."]       # the three that the stick's boot of the lab half printed (archi's words, board :11572 (3)): the kept serial below is a record of that boot, judged against the answers as they stood then
TEN = ("calc", "tower", "bookings", "clock", "notes", "counter", "tasks", "snake", "stones", "layers")
NINE = tuple(n for n in TEN if n != "snake")
ON_ROWS = ("tictactoe", "connect4", "pong", "breakout", "2048", "sokoban", "hangman", "mastermind", "battleship", "memory", "budget", "split", "convert", "checklist", "habits", "dice")          # NR-B4 (30 Nov 2026): the sixteen programs of the next round, on Master Record rows with no driver of their own; the data file lists them after the ten (the owner's new list is the authority)
LISTED = TEN + ON_ROWS
ACT = "CREATE-OP TRY-ME TRY-ME"
WAIT_S = 2400
GUEST_DIR = os.environ.get("AWIGOS_K29_TAG", "k29")          # the name of the stick and of its guest folder; a kept segment is never overwritten, so a second boot names its own tag


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _mod(name):
    return importlib.import_module(name)


def _experiment():
    if EXP not in sys.path:
        sys.path.insert(0, EXP)


for _q in (ROOT, SHELLDIR):             # the paths experiment/shell/shell.py puts first, so that its parts import by their bare names
    if _q not in sys.path:
        sys.path.insert(0, _q)


# ═══════════════════ THE TWO READS OF A PROGRAM: ITS OWN FILE RUN AND THE PART's MEMORY RUN ═══════════════════
def table():
    _experiment()
    from base import store as S
    return S.read_table(DATA_FILE)


def rows_of_data():
    return [dict(zip(("word", "folder", "module", "what", "example"), r)) for r in table()["PROGRAMS"]]


def got_names(lines):
    """-> the program names of the lines of the word programs after its three sentences ('name: what. Try: run name example')."""
    return [ln.split(":", 1)[0] for ln in lines[3:]]


def driver_rows():
    """NR-B4: the rows of the ten, which own a driver (a module of their own); the sixteen of the round run on rows only and name no module ('-')."""
    return [r for r in rows_of_data() if r["word"] in TEN]


def own_run(module, lines):
    """-> (the answers, the result line, the rows of the list file) of the program's own driver over a file list in a scratch folder."""
    _experiment()
    from base import store as S
    typed_line = _mod("kit.typed_line")
    program = _mod(module)
    d = tempfile.mkdtemp(prefix="k29-own-")
    try:
        result = typed_line.run_lines(program, lines, d)
        answers = [x for x in _read(os.path.join(d, "OUT.txt")).split("\n")][:-1]
        return answers, result, S.read_rows(os.path.join(d, program.NAME + ".list"))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def memory_run(module, lines, path="memory:k29-test.list"):
    """-> (the answers, the result line, the rows) of the same driver's steps over a list held in memory."""
    _experiment()
    from base import store as S
    program = _mod(module)
    p = program.make(S.Store(path, memory=True))
    answers = []
    for text in lines:
        if p.over():
            break
        answers += list(p.line(text))
    p.finish()
    rows = S.read_rows(path)
    result = p.result()                    # a program may read its own list by its path: the list is dropped after the result
    S.forget(path)
    return answers, result, rows


def part_class(source_path=None):
    """-> the PART class of experiment/shell/shell_programs.py (the real file) or of a scratch copy at source_path."""
    if source_path is None:
        return _mod("shell_programs").PART
    spec = importlib.util.spec_from_file_location("k29_scratch_part", source_path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PART


def through_the_part(cls, name, lines):
    """-> (the answers of each line, the rows of the memory list as it stood just before it was forgotten): the lines go through run_one one by one, the last of them 'q'."""
    _experiment()
    from base import store as S
    seen = []
    real = S.forget
    before = set(S._MEMORY)
    S.forget = lambda p: (seen.append(S.read_rows(p)), real(p))[1]
    try:
        obj = cls()
        said = [obj.run_one(name, *ln.split()) for ln in lines]
    finally:
        S.forget = real
        for left in set(S._MEMORY) - before:          # a list a plant left standing is dropped, so that the next part's names are free
            real(left)
    return said, (seen[0] if seen else None)


# ═══════════════════ THE LAB JUDGEMENT (pure: a serial and the typed lines) ═══════════════════
def typed_lines():
    return ["programs"] + ["run %s %s" % (r["word"], r["example"]) for r in driver_rows()] + [ACT, "end"]


def sentence_problems(sentences, order, not_on_rows):
    """THE GUARD OF THE RE-CUT PIN (mtr :13720 (e)): -> [problem] where the three sentences of the data do not say what the code does since sitting 2b: every program of the list but the clock is on the record (where the shell holds the programs' rows), the one decider decides each act of their rows before it is written
    and a typed step says its cites, and the clock alone runs in memory with no row. `order` = the programs of the list, `not_on_rows` = those that the shell does not read as rows (the shell's own on_rows)."""
    out = []
    if len(sentences) != 3:
        return ["%d sentences stand, not three" % len(sentences)]
    if not_on_rows != ["clock"]:
        out.append("the programs that the shell reads as no rows are %r, not the clock alone" % (not_on_rows,))
    if "clock" not in order:
        out.append("the list holds no clock")
    first, second, third = sentences
    if "but the clock is on Awig OS's record" not in first:
        out.append("the first sentence does not say that every program but the clock is on the record: %r" % first)
    if "The one decider decides each act" not in second or "its cites" not in second:
        out.append("the second sentence does not say that the one decider decides each act and that a step says its cites: %r" % second)
    if not third.startswith("The clock is not on the record"):
        out.append("the third sentence does not say that the clock is not on the record: %r" % third)
    for x in sentences:
        if "no row is written" in x or "decides none" in x or "are not on Awig OS's record" in x:
            out.append("a sentence says what has not been true since sitting 2b: %r" % x)
    return out


def expected_answers(sentences=None):
    """-> {typed line: the answer lines the part gives on the host for its first line} for 'programs' and each 'run NAME LINE'. `sentences`: the three that the judged serial printed (the kept serial of the lab half: KEPT_SENTENCES), in place of the data's."""
    cls = part_class()
    out = {"programs": cls().programs_list()[:len(SENTENCES) + len(TEN)]}          # NR-B4: the kept serial is of the stick's boot, which listed the three sentences and the ten; the sixteen of the round follow them in the list
    if sentences is not None:
        out["programs"] = list(sentences) + out["programs"][len(SENTENCES):]
    for r in driver_rows():
        obj = cls()
        out["run %s %s" % (r["word"], r["example"])] = obj.run_one(r["word"], *r["example"].split())
        obj.run_one(r["word"], "q")          # the list in memory is dropped: a name made here is never left standing for another part of this process
    return out


def lab_problems(serial, lines, expected):
    k23 = _mod("test_release_lab_reads_of_a_given_image")
    blocks, problems = k23.cut_answers(serial, lines)
    if blocks is None:
        return problems
    for x in serial.replace("\r", "").split("\n"):
        if x.startswith("Traceback") or "Traceback (most recent call last)" in x:
            problems.append("a Traceback: %r" % x)
        if x.startswith("EXC"):
            problems.append("a line that starts EXC: %r" % x)
    for n, ln in enumerate(lines):
        b = blocks[n]
        if b is None:
            continue
        b = [x for x in b if not (x.startswith("  more: ") or x.startswith("Press Enter for the next lines"))]          # the shell pages a long answer: its two page lines are not the program's
        if ln in expected and b[:len(expected[ln])] != expected[ln]:
            problems.append("the answer of '%s' on the stick is not the host's: stick %r, host %r" % (ln, b[:len(expected[ln])], expected[ln]))
        if ln == ACT:
            wrote = [x for x in b if x.startswith("  wrote:") and "at lines 63083 to 63084" in x]
            stored = [x for x in b if k23.STORED.match(x)]
            if not (b and b[0] == "ALLOWED" and wrote and stored):
                problems.append("the tested act is not ALLOWED at line 63083 with its 'stored:' line read back equal: %r" % b[:6])
    if "The rows of this sitting end now." not in blocks[-1]:
        problems.append("the end line 'The rows of this sitting end now.' is not after 'end': %r" % blocks[-1][:3])
    return problems


# ═══════════════════ THE HOST CASES ═══════════════════
class TestThePartThroughTheShell(unittest.TestCase):
    """one Shell over the kept copy (the real start), the lines typed at it as at the keyboard."""
    @classmethod
    def setUpClass(cls):
        cls.shell = _mod("shell")
        cls.sh = cls.shell.Shell()
        blobs = os.path.join(os.path.dirname(os.path.abspath(cls.sh.dir)), "programs", "blobs")
        if os.path.isdir(blobs):          # the held texts of the programs' rows stand beside the copy (on the stick, beside the shell); the engine's default is the stick's place (item (e), mtr :13722: the word programs reads the catalogue, which reads them)
            _mod("mr_engine").BLOBS = blobs

    def setUp(self):
        self.sh.__dict__.pop("_programs_held", None)          # each case starts with no program running

    def say(self, line):
        return self.shell.handled(self.sh, line)

    def test_the_three_sentences_say_what_the_code_does_and_the_former_three_are_refused(self):
        from shell_programs import read_data
        if not getattr(self.sh, "_progs_count", 0):
            self.skipTest("the sitting holds no programs' rows")
        order = read_data()[2]
        import mr_engine
        held, blobs = mr_engine.BLOBS, os.path.join(os.path.dirname(os.path.abspath(self.sh.dir)), "programs", "blobs")
        if os.path.isdir(blobs):
            mr_engine.BLOBS = blobs          # the held texts of the programs' rows stand beside the copy (on the stick, beside the shell); the engine's default is the stick's place
        try:
            not_on_rows = [n for n in order if not self.sh.on_rows(n)]
        finally:
            mr_engine.BLOBS = held
        self.assertEqual(sentence_problems(self.say("programs")[:3], order, not_on_rows), [])
        self.assertTrue(sentence_problems(KEPT_SENTENCES, order, not_on_rows), "plant: the former three, false since sitting 2b, were not caught")
        self.assertTrue(sentence_problems(SENTENCES, order, not_on_rows + ["calc"]), "plant: a list in which a second program is on no rows was not caught")
        self.assertTrue(sentence_problems(SENTENCES, order, []), "plant: a list in which the clock is on rows was not caught")
        self.assertTrue(sentence_problems([SENTENCES[0], SENTENCES[1].replace("decides each act", "decides some acts"), SENTENCES[2]], order, not_on_rows), "plant: a second sentence that does not say each act was not caught")
        self.assertTrue(sentence_problems(SENTENCES[:2], order, not_on_rows), "plant: two sentences were not caught")

    def test_programs_prints_the_three_sentences_then_one_line_for_each_program_that_run_takes_each_with_one_line_to_type_as_it_stands(self):
        """RE-CUT (mtr :13722, item (e2)): the pin named the ten and the sixteen (LISTED); the word now lists every program that run takes: the data file's, then the other programs of the record's catalogue, each with the catalogue's own sentence and example where the sitting holds it."""
        got = self.say("programs")
        self.assertEqual(got[:3], SENTENCES)
        held = self.sh._mr_programs() if getattr(self.sh, "_progs_count", 0) else {}
        rows = rows_of_data()
        names = [r["word"] for r in rows] + [n for n in held if n not in set(r["word"] for r in rows)]
        self.assertEqual(len(got), len(SENTENCES) + len(names))
        self.assertEqual(len(names), len(set(names)), "no program is listed twice")
        for r, ln in zip(rows, got[3:]):
            what, example = (held[r["word"]]["what"], held[r["word"]]["example"]) if r["word"] in held else (r["what"], r["example"])
            self.assertTrue(ln.startswith(r["word"] + ": " + what), ln)
            self.assertTrue(ln.endswith("Try: run %s %s" % (r["word"], example)), ln)
        for n, ln in zip(names[len(rows):], got[3 + len(rows):]):
            self.assertTrue(ln.startswith(n + ": " + held[n]["what"]) and ln.endswith("Try: run %s %s" % (n, held[n]["example"])), ln)
        self.assertEqual([r["word"] for r in rows], list(LISTED), "the data file names the ten and the sixteen, in this order")
        self.assertEqual(set(got_names(got)), set(names), "every name that the list shows is one that run takes, and every one that run takes is shown")

    def test_a_wrong_name_is_one_usage_line_and_the_sitting_goes_on(self):
        for line in ("run nope", "run nope x", "run nope x y z"):
            got = self.say(line)
            self.assertEqual(len(got), 1, got)
            self.assertTrue(got[0].startswith("run: no program of the name nope"), got)
            self.assertNotIn("Traceback", got[0])
        self.assertEqual(self.say("run calc plus 1 1")[0], "1: plus 1 1 = 2")
        self.assertEqual(self.say("run calc q")[-1], "lines 2 calculations 1 refused 0 last 2")

    def test_a_line_that_a_program_refuses_is_the_programs_own_answer_and_the_program_goes_on(self):
        self.assertTrue(self.say("run calc zzz 1")[0].startswith("REFUSED: "))
        self.assertEqual(self.say("run calc plus 2 2")[0], "1: plus 2 2 = 4")          # a refused line makes no calculation: the program's own count goes on from none
        self.say("run calc q")

    def test_a_line_that_ends_in_a_question_mark_is_the_shells_own_preview_and_starts_nothing(self):
        got = self.say("run calc ?")
        self.assertEqual(got, self.sh.preview(["run", "calc"]))
        self.assertTrue(got[0].startswith("the axis "), got[0])
        self.assertNotIn("calc", self.sh.__dict__.get("_programs_held", {}))

    def test_a_line_longer_than_the_longest_count_is_the_shells_not_an_ask_answer(self):
        most = _mod("shell_programs").MOST
        got = self.say("run notes " + " ".join(["w"] * (most - 1)))
        self.assertEqual(got[0], self.sh.NOT_AN_ASK)

    def test_the_sitting_writes_no_file_under_experiment_and_the_part_holds_no_write(self):
        def listing():
            out = []
            for d, dirs, files in os.walk(EXP):
                dirs[:] = sorted(x for x in dirs if x not in ("__pycache__", "tmp", "shell-p2"))
                out += [(os.path.relpath(os.path.join(d, f), EXP), os.path.getsize(os.path.join(d, f))) for f in sorted(files)]
            return out
        before = listing()
        for line in ("programs", "run tower new 3", "run tower move a c", "run tower q", "run snake", "run snake q", "run notes note a b"):
            self.say(line)
        self.say("run notes q")
        self.assertEqual(listing(), before)
        src = _read(PART_FILE)
        self.assertEqual(re.findall(r"\bopen\(|\.write\(|os\.makedirs|os\.mkdir|shutil\.", src), [])


class TestThePartAlone(unittest.TestCase):
    """the part's methods over a bare instance: the same run_one the shell's walk calls."""
    def test_each_of_the_ten_gives_the_answers_its_own_driver_gives_for_its_example_line_and_its_result_on_q(self):
        cls = part_class()
        for r in driver_rows():
            answers, result, _rows = own_run(r["module"], [r["example"], "q"])
            said, _rows2 = through_the_part(cls, r["word"], [r["example"], "q"])
            self.assertEqual(said[0] + said[1][:-1], answers, r["word"])
            self.assertEqual(said[1][-1], result, r["word"])

    def test_the_list_in_memory_gives_the_answers_and_the_rows_the_file_list_gives_on_each_programs_two_scripted_runs(self):
        for name in NINE:
            for n in (1, 2):
                script = [t for t in _read(os.path.join(EXP, name, "runs", "SCRIPT-%d.txt" % n)).split("\n") if t.strip()]
                a_file, r_file, rows_file = own_run("%s.%s" % (name, name), script)
                a_mem, r_mem, rows_mem = memory_run("%s.%s" % (name, name), script)
                self.assertEqual(a_mem, a_file, (name, n))
                self.assertEqual(r_mem, r_file, (name, n))
                self.assertEqual(rows_mem, rows_file, (name, n))

    def test_the_rows_through_the_part_equal_the_rows_of_the_file_list_and_a_part_that_drops_the_last_row_reds_the_compare(self):
        lines = ["new water 8 glass", "add water 3", "show water", "take water 1", "all", "q"]
        _a, _r, rows_file = own_run("counter.counter", lines)
        _said, rows_part = through_the_part(part_class(), "counter", lines)
        self.assertEqual(rows_part, rows_file)
        scratch = tempfile.mkdtemp(prefix="k29-plant-")
        try:
            real = _read(PART_FILE)
            home = "HERE = os.path.dirname(os.path.abspath(__file__))"
            self.assertEqual(real.count(home), 1)
            fixed = real.replace(home, "HERE = %r" % SHELLDIR)
            hook = "            answers = list(made_program.line(text))\n"
            self.assertEqual(fixed.count(hook), 1)
            planted = fixed.replace(hook, hook + "            S._MEMORY[path].pop()\n")          # the plant: the list in memory drops its last row after each line
            open_ = os.path.join(scratch, "planted.py")
            with open(open_, "w", encoding="utf-8") as fh:
                fh.write(planted)
            restored = os.path.join(scratch, "restored.py")
            with open(restored, "w", encoding="utf-8") as fh:
                fh.write(fixed)
            _s1, rows_planted = through_the_part(part_class(open_), "counter", lines)
            self.assertNotEqual(rows_planted, rows_file, "the part that drops a row must red the compare")
            _s2, rows_restored = through_the_part(part_class(restored), "counter", lines)
            self.assertEqual(rows_restored, rows_file)
        finally:
            shutil.rmtree(scratch, ignore_errors=True)

    def test_a_program_started_again_after_q_runs_over_a_new_list(self):
        obj = part_class()()
        self.assertEqual(obj.run_one("calc", "plus", "3", "4"), ["1: plus 3 4 = 7"])
        self.assertEqual(obj.run_one("calc", "q")[-1], "lines 2 calculations 1 refused 0 last 7")
        self.assertEqual(obj.run_one("calc", "plus", "1", "1"), ["1: plus 1 1 = 2"])
        self.assertTrue(obj.run_one("calc", "q")[-1].startswith("lines 2"))
        self.assertTrue(obj.run_one("calc", "q")[0].startswith("run calc: it is not running"))

    def test_a_bare_run_of_a_line_program_says_what_to_type_and_a_bare_run_of_snake_is_one_tick(self):
        obj = part_class()()
        self.assertEqual(obj.run_one("calc"), ["run calc: give it a line, for example: run calc plus 3 4"])
        board = obj.run_one("snake")
        self.assertEqual(len(board), 9)
        self.assertTrue(board[-1].startswith("tick 1 score 0 length 3"), board)
        obj.run_one("snake", "q")

    def test_a_game_that_ends_by_the_wall_ends_the_run_with_its_result_and_a_new_game_starts_after_it(self):
        obj = part_class()()
        last = []
        for _ in range(12):
            last = obj.run_one("snake", "right")
            if last and last[-1].startswith("ended "):
                break
        self.assertTrue(last[-1].startswith("ended tick") and "reason wall" in last[-1], last)
        self.assertTrue(obj.run_one("snake")[-1].startswith("tick 1 score 0"))

    def test_a_fault_inside_a_program_is_one_usage_line_never_a_traceback_and_the_next_call_goes_on(self):
        sp = _mod("shell_programs")
        boom = type(sys)("k29_boom")
        boom.make = lambda store: (_ for _ in ()).throw(ValueError("it cannot be made"))
        sys.modules["k29_boom"] = boom
        real = sp.read_data
        sp.read_data = lambda: (list(SENTENCES), {"boom": ("boom", "k29_boom", "x", "go")}, ["boom"])
        try:
            got = part_class()().run_one("boom", "go")
        finally:
            sp.read_data = real
            del sys.modules["k29_boom"]
        self.assertEqual(len(got), 1)
        self.assertTrue(got[0].startswith("run boom: the program refused this line (it cannot be made)"), got)
        self.assertNotIn("Traceback", got[0])


class TestTheWordsAndTheData(unittest.TestCase):
    def test_the_word_run_has_one_count_for_each_length_from_two_to_the_longest_example_plus_two_and_each_usage_stands_once_in_the_not_an_ask_line(self):
        sp = _mod("shell_programs")
        longest = max(len(r["example"].split()) for r in rows_of_data())
        self.assertEqual(sp.MOST, longest + 2)
        runs = [w for w in sp.WORDS if w["word"] == sp.RUN]
        self.assertEqual([w["count"] for w in runs], list(range(2, sp.MOST + 1)))
        self.assertEqual([w["usage"] for w in runs], ["run NAME"] + ["run NAME" + " WORD" * k for k in range(1, sp.MOST - 1)])
        self.assertEqual(len({w["usage"] for w in runs}), len(runs))
        shell = _mod("shell")
        parts = shell.NOT_AN_ASK.split("  or  ")
        for w in sp.WORDS:       # the last usage is followed by the line's own close ('  or a line ending in ?')
            self.assertEqual(sum(1 for x in parts if x == w["usage"] or x.startswith(w["usage"] + "  or a line")), 1, w["usage"])

    def test_the_word_run_and_the_word_programs_stand_in_one_place_of_the_part_and_in_none_of_the_data_rows(self):
        src = _read(PART_FILE)
        self.assertEqual(len(re.findall(r'"run"|\'run\'', src)), 1)
        self.assertEqual(len(re.findall(r'"programs"|\'programs\'', src)), 1)
        for r in rows_of_data():
            self.assertFalse(r["example"].split()[0] == "run", r)
        self.assertEqual(table()["SENTENCES"], [(s,) for s in SENTENCES])

    def test_the_part_reads_neither_a_program_nor_the_data_file_at_its_own_import(self):
        text = _read(PART_FILE)
        head = text.split("def read_data")[0]
        self.assertNotIn("import calc", head)
        self.assertIsNone(re.search(r"^from base|^import base|^from snake|PROGRAMS\.tsv.*read", head, re.M))
        self.assertEqual(text.count("importlib.import_module(module)"), 1)


class TestTheMemoryAndTheFileMode(unittest.TestCase):
    def test_the_file_mode_is_as_it_was_and_the_memory_mode_gives_the_same_rows_with_the_same_refusals(self):
        _experiment()
        from base import store as S
        d = tempfile.mkdtemp(prefix="k29-store-")
        try:
            path = os.path.join(d, "x.list")
            f = S.Store(path)
            f.append(0, "BORN", None, "x")
            f.append(1, "CELL", "1", "2", "3")
            f.close()
            self.assertEqual(_read(path), "1\t0\tBORN\t-\tx\t-\n2\t1\tCELL\t1\t2\t3\n")
            with self.assertRaises(S.ListError):
                S.Store(path)
            m = S.Store("memory:k29-store.list", memory=True)
            m.append(0, "BORN", None, "x")
            m.append(1, "CELL", "1", "2", "3")
            m.close()
            self.assertEqual(S.read_rows("memory:k29-store.list"), S.read_rows(path))
            with self.assertRaises(S.ListError):
                S.Store("memory:k29-store.list", memory=True)
            with self.assertRaises(S.ListError):
                m.append(2, "NOPE")
            S._MEMORY["memory:k29-bad.list"] = ["1\t0\tBORN\t-\tx\n"]
            with self.assertRaises(S.ListError):
                S.read_rows("memory:k29-bad.list")
            S.forget("memory:k29-bad.list")
            S.forget("memory:k29-store.list")
            S.forget("memory:k29-never.list")
            self.assertEqual(os.listdir(d), ["x.list"])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_only_the_part_chooses_the_memory_mode(self):
        found = []
        for base, dirs, files in os.walk(EXP):
            dirs[:] = [x for x in dirs if x not in ("__pycache__", "runs", "tests", "tmp")]
            for f in files:
                if f.endswith(".py") and "memory=True" in _read(os.path.join(base, f)):
                    found.append(os.path.relpath(os.path.join(base, f), EXP))
        self.assertEqual(sorted(found), ["base/store.py", "shell/shell_programs.py"])


class TestSnakeTyped(unittest.TestCase):
    def test_the_typed_moves_of_script_one_give_the_boards_and_the_result_of_the_scripts_own_mode_at_every_tick(self):
        _experiment()
        from base import store as S
        play = _mod("snake.play")
        typed = _mod("snake.typed")
        script = os.path.join(EXP, "runs", "SCRIPT-1.txt")
        spec, keys, apples, ticks = play.read_script(script)
        d = tempfile.mkdtemp(prefix="k29-snake-")
        try:
            play.play_script(script, d)
            want = _read(os.path.join(d, "BOARDS.txt"))
            want_result = _read(os.path.join(d, "RESULT.txt"))
        finally:
            shutil.rmtree(d, ignore_errors=True)
        queue = iter(apples)
        p = typed.make(S.Store("memory:k29-snake.list", memory=True), spec, lambda: next(queue, None))
        boards = [typed.board_text(p.game.view)]
        for tick in range(1, ticks + 1):
            out = p.line(keys.get(tick, ""))
            if not out:
                break
            boards.append("\n".join(out))
        S.forget("memory:k29-snake.list")
        self.assertEqual("\n\n".join(boards) + "\n", want)
        self.assertEqual(p.result() + "\n", want_result)

    def test_a_line_that_is_no_move_is_refused_and_steps_nothing_and_q_ends_the_game(self):
        _experiment()
        from base import store as S
        typed = _mod("snake.typed")
        p = typed.make(S.Store("memory:k29-snake2.list", memory=True))
        self.assertTrue(p.line("sideways")[0].startswith("REFUSED: sideways is no move"))
        self.assertTrue(p.line("")[-1].startswith("tick 1 "))
        self.assertEqual(p.line("q"), [])
        self.assertTrue(p.over())
        p.finish()
        self.assertTrue(p.result().startswith("ended tick 1 reason quit"))
        S.forget("memory:k29-snake2.list")

    def test_the_apples_come_from_a_fixed_seed(self):
        _experiment()
        from base import store as S
        typed = _mod("snake.typed")
        a = typed.make(S.Store("memory:k29-s3.list", memory=True)).line("")
        b = typed.make(S.Store("memory:k29-s4.list", memory=True)).line("")
        self.assertEqual(a, b)
        S.forget("memory:k29-s3.list")
        S.forget("memory:k29-s4.list")


class TestTheTree(unittest.TestCase):
    @staticmethod
    def listed():
        text = _read(STICK)
        lst = re.search(r'^SHELL_TREE_LIST="(.*?)"\n', text, re.S | re.M).group(1).replace("\\\n", " ").split()
        roots = re.search(r'^SHELL_SEED_ROOTS="(.*?)"\n', text, re.M).group(1).split()
        return lst, roots

    def test_the_two_lists_name_the_ten_their_base_and_kit_and_for_snake_only_four_files(self):
        lst, roots = self.listed()
        for folder in ("base", "kit") + TEN:
            self.assertIn("experiment/" + folder, roots)
        for folder in ("base", "kit") + NINE:
            self.assertIn("experiment/%s/*.py" % folder, lst)
        for folder in ("kit",) + NINE:
            self.assertIn("experiment/%s/*.tsv" % folder, lst)
        snake = sorted(n for n in lst if n.startswith("experiment/snake/"))
        self.assertEqual(snake, ["experiment/snake/MEANINGS.tsv", "experiment/snake/game.py", "experiment/snake/readings.py", "experiment/snake/typed.py"])
        self.assertEqual([n for n in lst if "play.py" in n or "/runs" in n or "/tests" in n], [])

    def test_the_names_of_the_lists_expand_to_files_that_stand_and_no_carried_file_of_the_ten_imports_curses(self):
        import glob
        lst, _roots = self.listed()
        got = []
        for n in lst:
            if n.startswith("experiment/") and not n.startswith("experiment/shell/") and not n.endswith("/"):
                hit = sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, n)))
                self.assertTrue(hit, "the list names nothing: %s" % n)
                got += hit
        self.assertGreaterEqual(len(got), 60)
        for rel in got:
            self.assertEqual(rel.count("/"), 2, rel)
            self.assertNotIn("play.py", rel)
            self.assertIsNone(re.search(r"^\s*(import|from)\s+curses", _read(os.path.join(ROOT, rel)), re.M), rel)


class TestTheLabJudgementIsShownAbleToFail(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = typed_lines()
        cls.expected = expected_answers()

    def serial(self, answers=None, act_first="ALLOWED", more=()):
        exp = dict(self.expected)
        if answers:
            exp.update(answers)
        out = ["BOOT NOISE", "FLOOR3C-HANDOVER: x", "started in 1.0 s"]
        for ln in self.lines:
            out.append("> " + ln)
            if ln == ACT:
                out += [act_first, "  wrote:   2 rows at lines 63083 to 63084", "  stored:  w63083-63084.rows, 2 rows, read back equal"]
            elif ln == "end":
                out += ["The rows of this sitting end now."]
            elif ln == "programs":
                out += exp[ln][:7] + ["  more:     6", "Press Enter for the next lines, or q to end this answer."] + exp[ln][7:]          # a page break, as the stick's shell makes it
            else:
                out += exp[ln]
        out += list(more) + ["SITTING-HELD: end"]
        return "\n".join(out) + "\n"

    def test_a_good_serial_passes_and_each_plant_reds_it(self):
        self.assertEqual(lab_problems(self.serial(), self.lines, self.expected), [])
        self.assertEqual(len(self.lines), 1 + len(TEN) + 2)          # programs, the ten, the act, end
        calc = "run calc plus 3 4"
        self.assertNotEqual(lab_problems(self.serial({calc: ["1: plus 3 4 = 8"]}), self.lines, self.expected), [], "a program's answer that is not the host's")
        self.assertNotEqual(lab_problems(self.serial(more=("Traceback (most recent call last):",)), self.lines, self.expected), [], "a Traceback")
        self.assertNotEqual(lab_problems(self.serial(more=("EXC 14 at 0x1",)), self.lines, self.expected), [], "an EXC line")
        self.assertNotEqual(lab_problems(self.serial(act_first="REFUSED"), self.lines, self.expected), [], "the act not ALLOWED")
        self.assertNotEqual(lab_problems(self.serial().replace("> run tower new 3\n", ""), self.lines, self.expected), [], "a lost echo")


KEPT = os.path.join(ROOT, "planning", "evidence", "AWIG-SH1-K29-THE-SHELL-LISTS-THE-TEN-SMALL-PROGRAMS-AND-RUNS-ONE-V1", "lab-evid", "serial-k29-boot.txt")      # the serial the lab half kept


class TestTheKeptLabSerial(unittest.TestCase):
    """the serial the lab half kept: the pure judgement passes over it, and each plant cut from it reds it."""
    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(KEPT):
            raise unittest.SkipTest("SKIP NO-KEPT-SERIAL")
        cls.serial = _read(KEPT).replace("\r", "")
        cls.lines = typed_lines()
        cls.expected = expected_answers(KEPT_SENTENCES)          # the kept serial is judged against the host's answers with the three sentences that it printed, not the three of today

    def test_the_judgement_passes_over_the_kept_serial(self):
        self.assertEqual(lab_problems(self.serial, self.lines, self.expected), [])

    def test_each_plant_cut_from_the_kept_serial_reds_it(self):
        self.assertNotEqual(lab_problems(self.serial.replace("1: plus 3 4 = 7\n", "1: plus 3 4 = 8\n"), self.lines, self.expected), [], "an answer that is not the host's")
        self.assertNotEqual(lab_problems(self.serial.replace("\nALLOWED\n", "\nREFUSED\n"), self.lines, self.expected), [], "the act not allowed")
        self.assertNotEqual(lab_problems(self.serial.replace("63083", "63099"), self.lines, self.expected), [], "the act at another line")
        self.assertNotEqual(lab_problems(self.serial.replace("> run stones field 4 4\n", ""), self.lines, self.expected), [], "a lost echo")
        self.assertNotEqual(lab_problems(self.serial + "Traceback (most recent call last):\n", self.lines, self.expected), [], "a Traceback")


# ═══════════════════ THE LAB HALF: ONE CLASS, ONE BOOT ═══════════════════
def _lab_window(cls):
    @classmethod
    def setUpClass(c):
        sel = os.environ.get("AWIGOS_K29_CLASSES")
        if sel is None or "lab" not in [x.strip() for x in sel.split(",")]:
            raise unittest.SkipTest("not in this window (AWIGOS_K29_CLASSES=lab)")
        s3b = _mod("test_awigos_sh1_s3b_the_shell_as_the_bodys_one_program_on_the_stick")
        s3b._p2i()._require_guest()
        s3b._mem_wait()
        k23 = _mod("test_release_lab_reads_of_a_given_image")
        res = s3b.make_stick(GUEST_DIR)                       # the stick over HEAD, as every part's lab boot
        lines = typed_lines()
        saved = s3b.SENDER_PY
        s3b.SENDER_PY = k23.sender_text(lines)
        try:
            c.boot = s3b._boot_stick("%s/probe.img" % res["gdir"], GUEST_DIR, WAIT_S, sender_sock=True)
        finally:
            s3b.SENDER_PY = saved
        c.serial = c.boot["serial"]
        k23.keep("serial-k29-boot.txt", "# ended=%s elapsed=%.1f s\n# the sender said: %s\n%s" % (c.boot["ended"], c.boot["elapsed"], (c.boot["sent"] or "").replace("\n", " | "), c.serial))
        blocks, _p = k23.cut_answers(c.serial, lines)
        if blocks is not None:
            k23.keep("answers-k29.txt", "\n".join(("> " + ln + "\n" + "\n".join(blocks[n] if blocks[n] is not None else ["(the echo is not in the serial)"])) for n, ln in enumerate(lines)) + "\n")
    cls.setUpClass = setUpClass
    return cls


@_lab_window
class TestTheStickListsTheTenAndRunsEach(unittest.TestCase):
    def test_the_stick_typed_programs_each_example_line_the_act_and_end_and_every_answer_is_the_hosts(self):
        problems = lab_problems(self.serial, typed_lines(), expected_answers())
        _mod("test_release_lab_reads_of_a_given_image").keep("judgement-k29.txt", "problems: %r\nended=%s elapsed=%.1f s\n" % (problems, self.boot["ended"], self.boot["elapsed"]))
        self.assertEqual(problems, [])


class TestTheSuiteEntry(unittest.TestCase):
    def test_the_module_is_one_line_of_the_census_with_a_read_of_its_own(self):
        import suite_classes
        entry = suite_classes.SUITE_CLASSES["test_awigos_sh1_k29_the_shell_lists_the_ten_and_runs_one"]
        self.assertEqual(entry[0], suite_classes.TREE_BOUND)
        self.assertIn(entry[1], _read(os.path.abspath(__file__)), "the binding read is a literal of this file")


if __name__ == "__main__":
    unittest.main()
