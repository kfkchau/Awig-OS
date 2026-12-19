# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the shell hands an act's typed values through the one writer's one function to the one decider; the reader leaves the removing act's slot empty where an instance carries no sub_action; a program's step says the one decider's cite of each act that it wrote).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5N - THE SHELL's ACTS CARRY THEIR VALUES (the first build after the stick; mtr's order, board :13717; archi's ADDENDUM 51; the files: experiment/shell/shell_lines.py, shell.py, shell_ask.py, shell_act.py, shell_programs.py, mr_live.py, tools/constitution/derivation_reader.py, one_writer.py).
THE ACCEPTANCE, each one a check with its plant (a change that the same check must refuse; the unturned tool is green):
(1) THE CLOSED FORM OF A VALUE: the three words, then name=value words (the name once; digits alone are a whole number); any other line is no ask with values; REVOKE and GRANT take none.
(2) ONE FUNCTION HANDS THE VALUES: in the shell the writer's input_details is called in ONE place (handed_details) and that one is called by propose alone; a second function that makes details is refused. An ask at Enter and at '?' hands the values once each, a bare ask never, may never.
(3) THE READING (b): the removing act's slot of the count is empty where the instance carries no sub_action (the three instances INSTALL-PRESS, INSTALL-WRITE and DECIDE-DRAFT read), read by the slot's name as the other optional slot is; an instance that carries it (COMMS-RECV's) reads as before; any other slot's missing parameter stays unread; no third slot is made optional.
(4) AN ASK WITH ITS VALUE IS ANSWERED BY ITS OWN CHECK'S CITE: DECIDE-DRAFT and INSTALL-WRITE without their value stay REFUSED form:check-unread as today; with it they are answered by the check (the law's cite) or allowed by their grant; a value the one function refuses is no ask (the decider is not asked).
(5) A BARE CREATE-OP STAYS AS IT IS: three rows (the birth, the kind link, the place link), no grant row, no cell row, no default cell; the operation it makes is not usable (L4), and A0's facts that stop item (c) of the order are pinned here: the record's CREATE-OP declares no input cell, the grants of every operation open the same four classes (the cell is read into none), and the cell's only rows are the two class rows of structured. A CREATE-OP with a value is decided and NOT written.
(6) A PROGRAM'S STEP PRINTS ITS CITES: after each typed step that wrote rows, one line with the count of the rows and the one decider's cite of each act, equal to what the decider answered for each.
(7) ITEM (e), mtr :13720 and :13722: THE WORD programs LISTS EVERY PROGRAM THAT run TAKES (the data file's, then the other programs of the record's catalogue), none twice, and every program of the record's catalogue runs its own example line through the one entry with no fault line, the step saying its decisions.
The programs' kept scripts (the ten) are run against their kept answers by the plan's acceptance (the driver of sitting 2b), not here.
"""
import ast
import importlib
import os
import re
import sys
import types
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for p in (REPO, os.path.join(REPO, "experiment", "shell"), os.path.join(REPO, "experiment")):
    if p not in sys.path:
        sys.path.insert(0, p)

SHELL_DIR = os.path.join(REPO, "experiment", "shell")
READER = os.path.join(REPO, "tools", "constitution", "derivation_reader.py")          # the binding read of the suite census: tools/constitution/derivation_reader.py


def copy_folder():
    from tools.probe import stick_copy
    try:
        path = stick_copy.copy_path()
    except Exception:
        return None
    return path if path and os.path.isdir(path) and os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(path)), "programs")) else None


COPY = copy_folder()


def red(check, plant):
    """True when the plant turns the check red (the check names at least one problem of the planted thing)."""
    return bool(check(plant))


# ---------------------------------------------------------------- (1) the closed form of a value (no copy needed)
GOOD = [(["a", "b", "c"], {}), (["a", "b", "c", "x=1"], {"x": 1}), (["a", "b", "c", "x=1", "y=sha256:ab"], {"x": 1, "y": "sha256:ab"}),
        (["a", "b", "c", "x=007"], {"x": "007"}), (["a", "b", "c", "x=0"], {"x": 0}), (["a", "b", "c", "x=owner", "y_2=5"], {"x": "owner", "y_2": 5})]
NONE = [["a", "b"], ["a", "b", "c", "d"], ["a", "b", "c", "x="], ["a", "b", "c", "=1"], ["a", "b", "c", "x=1=2"], ["a", "b", "c", "x=1", "x=2"], ["GRANT", "b", "c", "x=1"],
        ["REVOKE", "b", "c", "x=1"], ["a", "b", "c", "x=1", "stray"], ["a", "b", "c", "1x=2"]]


def form_problems(values_of):
    out = []
    for words, want in GOOD:
        got = values_of(words)
        if got != want or list(got or ()) != list(want):
            out.append("%r gives %r, not %r" % (words, got, want))
    for words in NONE:
        if values_of(words) is not None:
            out.append("%r is no ask with values and gives %r" % (words, values_of(words)))
    return out


# ---------------------------------------------------------------- (2) one function hands the values (no copy needed)
def calls_of(sources, name):
    """-> {(file, function): count} of the calls of an attribute `name` (x.name(...)) in the sources {file: text}."""
    out = {}
    for fname, src in sources.items():
        for fn in [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef)]:
            for c in [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == name]:
                out[(fname, fn.name)] = out.get((fname, fn.name), 0) + 1
    return out


def one_function_problems(sources):
    got, hands = calls_of(sources, "input_details"), calls_of(sources, "handed_details")
    out = []
    if got != {("shell_lines.py", "handed_details"): 1}:
        out.append("the writer's input_details is called in %r, not in handed_details alone" % (sorted(got.items()),))
    if hands != {("shell_lines.py", "propose"): 1}:
        out.append("handed_details is called in %r, not in propose alone" % (sorted(hands.items()),))
    return out


def shell_sources():
    out = {}
    for n in sorted(os.listdir(SHELL_DIR)):
        if n.endswith(".py"):
            with open(os.path.join(SHELL_DIR, n), encoding="utf-8") as fh:
                out[n] = fh.read()
    return out


# ---------------------------------------------------------------- (3) the reading: the slot named by its name (no copy needed)
OLD_LINE = 'c.one(d, "slot-removes-action") if rm else None, base(c.one(d, "slot-key-field"))'          # the line of the base: the removing slot read at once, whether or not the instance carries its parameter
NEW_HEAD = 'removes = None if not rm or all(f == FORM_P and x not in c.inst["rows"] for f, x in rm) else c.one(d, "slot-removes-action")'
PLAN = [("CNT", {"slot-adds-action": [("P", "add_action")], "slot-removes-action": [("P", "sub_action")], "slot-key-field": [("P", "key_field")], "slot-scope": [("I", "key_param")], "slot-measure": [("C", "count")]}),
        ("ORD", {"slot-operand": [("C", "the-count")], "slot-operator": [("P", "operator")], "slot-bound": [("P", "threshold")], "slot-polarity": [("C", "refuse-on-no-match")]})]          # the wiring of the kind fold_threshold as the record lays it (the copy class checks it is the record's own)
ROWS = {"add_action": ["COMMS-SEND"], "sub_action": ["COMMS-RECV"], "key_param": ["channel"], "key_field": ["channel"], "operator": [">"], "threshold": ["0"]}


def read_plan(dr, rows, sends=1, receives=1):
    """-> 'passes' | 'fails' of the count over `sends` adds and `receives` removes on the channel c1, the instance holding `rows`; raises dr.Unread where the reading cannot be made."""
    pos, listed = 0, []
    for action, n in (("COMMS-SEND", sends), ("COMMS-RECV", receives)):
        for _ in range(n):
            pos += 1
            listed.append((pos, "owner", action, "c1", None, None))
    src = dr.ListSource(listed, roles={"COMMS-SEND": {"channel": {"object"}}, "COMMS-RECV": {"channel": {"object"}}})
    getin = lambda name: "c1" if name == "channel" else dr.ABSENT
    c = dr._Ctx(src, 100, "COMMS-RECV", {"check": "fold_threshold", "n": 2, "rows": dict(rows)}, getin, "owner", None, "c1")
    return dr.run_plan(PLAN, c)


def reading_problems(dr):
    out = []
    without = dict((k, v) for k, v in ROWS.items() if k != "sub_action")
    try:
        if read_plan(dr, without, 1, 1) != "passes":          # no sub_action: no row removes, so one add is a count of one
            out.append("an instance with no sub_action does not count the adds alone")
    except dr.Unread as e:
        out.append("an instance with no sub_action is unread: %s" % e)
    try:
        if read_plan(dr, ROWS, 1, 1) != "fails":          # sub_action present: the removes are taken off, the count is none, and none is not above none
            out.append("an instance with sub_action does not take the removes off")
        if read_plan(dr, ROWS, 3, 1) != "passes":
            out.append("an instance with sub_action does not count adds less removes")
    except dr.Unread as e:
        out.append("an instance with sub_action is unread: %s" % e)
    for name in ("add_action", "key_field", "operator", "threshold"):          # any other slot's missing parameter stays unread
        try:
            read_plan(dr, dict((k, v) for k, v in ROWS.items() if k != name), 1, 1)
            out.append("the missing parameter %s is read" % name)
        except dr.Unread:
            pass
    return out


def load_reader(src):
    """-> the reader's module made from `src` (a planted text), in the package of the tools."""
    mod = types.ModuleType("tools.constitution._planted_derivation_reader")
    mod.__package__ = "tools.constitution"
    mod.__file__ = READER
    exec(compile(src, READER, "exec"), mod.__dict__)
    return mod


def optional_slots(src):
    """-> the slots that the reader leaves empty where the instance lacks the parameter, by the line's own form (FORM_P and x not in c.inst["rows"]): the lines of the reader that hold it, each with the slot it reads."""
    out = []
    for ln in src.split("\n"):
        if 'FORM_P and x not in c.inst["rows"]' in ln:
            out.append(re.findall(r'"(slot-[a-z-]+)"', ln)[-1])
    return out


def optional_problems(src):
    return [] if optional_slots(src) == ["slot-close-actor-field", "slot-removes-action"] else ["the optional slots are %r, not the two that the wiring form names (lines 23 and 25)" % optional_slots(src)]


class TestTheClosedFormAndTheOneFunction(unittest.TestCase):
    def test_the_closed_form_of_a_value(self):
        import shell_lines
        vo = shell_lines.ShellLines().values_of
        self.assertEqual(form_problems(vo), [])
        lax = lambda words: {} if len(words) == 3 else dict((w.split("=", 1)[0], w) for w in words[3:])          # the plant: any word after the three is a pair
        self.assertTrue(red(form_problems, lax), "plant: a lax form was not caught")
        strict = lambda words: {} if len(words) == 3 else None          # the plant: no value is ever taken
        self.assertTrue(red(form_problems, strict), "plant: a form that takes no value was not caught")

    def test_one_function_hands_the_values(self):
        src = shell_sources()
        self.assertEqual(one_function_problems(src), [])
        second = dict(src)          # the plant: a second function in another part that makes the details by the writer's function
        second["shell_ask.py"] += "\n\nclass Second(object):\n    def values_again(self, op, values):\n        return self.writer.input_details(op, values, 1, None)\n"
        self.assertTrue(red(one_function_problems, second), "plant: a second caller of the writer's input_details was not caught")
        other = dict(src)          # the plant: the shell's ask hands the details from another function than propose
        other["shell_ask.py"] += "\n\nclass Third(object):\n    def again(self):\n        return self.handed_details('X', {'a': 1})\n"
        self.assertTrue(red(one_function_problems, other), "plant: a caller of handed_details other than propose was not caught")


class TestTheReading(unittest.TestCase):
    def test_the_removing_acts_slot_is_empty_where_the_instance_has_no_sub_action(self):
        from tools.constitution import derivation_reader as dr
        self.assertEqual(reading_problems(dr), [])

    def test_a_reader_that_reads_the_removing_slot_at_once_is_refused(self):
        with open(READER, encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn(NEW_HEAD, src)
        head = src.index(NEW_HEAD)
        end = src.index("\n", src.index("removes, base(c.one(d", head))
        old = src[:head] + 'c.count = count_rows(c.source, c.at, c.one(d, "slot-adds-action"), ' + OLD_LINE + ', c.one(d, "slot-scope"))' + src[end:]          # the plant: the base's line, which reads the removing slot whether or not the parameter stands
        planted = load_reader(old)
        self.assertTrue(red(reading_problems, planted), "plant: the base's reading of the removing slot was not caught")

    def test_a_reader_that_leaves_every_missing_parameter_empty_is_refused(self):
        from tools.constitution import derivation_reader as dr
        planted = load_reader(open(READER, encoding="utf-8").read())
        real_one = planted._Ctx.one

        def one(self, d, slot, lenient=False):          # the plant: a slot whose parameter the instance lacks is empty, whatever the slot (every slot optional)
            got = d.get(slot)
            if got and got[0][0] == planted.FORM_P and got[0][1] not in self.inst["rows"]:
                return None
            return real_one(self, d, slot, lenient)
        planted._Ctx.one = one
        self.assertTrue(red(reading_problems, planted), "plant: a reader that leaves every missing parameter empty was not caught")
        self.assertEqual(reading_problems(dr), [])

    def test_no_third_slot_is_made_optional(self):
        with open(READER, encoding="utf-8") as fh:
            src = fh.read()
        self.assertEqual(optional_problems(src), [])
        three = src + '\n        third = None if all(f == FORM_P and x not in c.inst["rows"] for f, x in d.get("slot-key-field")) else c.one(d, "slot-key-field")\n'          # the plant: a third slot read as the two are
        self.assertTrue(red(optional_problems, three), "plant: a third optional slot was not caught")


class TestTheProgramEntryKeepsItsDecisions(unittest.TestCase):
    def entry(self, verdicts):
        from tools.constitution import one_writer as ow

        class Out(object):
            def __init__(self, verdict, n, at):
                self.verdict, self.made, self.at, self.refusal, self.store_refused = verdict, ["l"] * n, at, None, None

        class Writer(object):
            calls = 0

            def write_program_row(self, ask, rows, own, birth=None, now=None, actor=ow.OWNER):
                v = verdicts[self.calls]
                self.calls += 1
                return Out(v, len(rows), self.calls)
        return ow, ow.ProgramEntry(Writer(), None, ow.OWNER, None)

    def test_each_stored_act_is_kept_with_its_cite_and_taken_once(self):
        allow = lambda c: {"verdict": "ALLOW", "cite": c, "by": "membership", "detail": ""}
        ow, e = self.entry([allow("L21/CREATE-INFO"), allow("L21/CREATE-INFO"), allow("GRANT/X/human")])
        e.write([1, 2, 3], [], "n")
        e.write([1], [])
        e.write([1, 2], [])
        self.assertEqual(e.take_decisions(), [(3, "L21/CREATE-INFO"), (1, "L21/CREATE-INFO"), (2, "GRANT/X/human")])
        self.assertEqual(e.take_decisions(), [], "a second take finds none")

    def test_a_refused_row_is_kept_by_nothing(self):
        refuse = {"verdict": "REFUSE", "cite": "L4", "by": "membership", "detail": ""}
        ow, e = self.entry([refuse])
        with self.assertRaises(ow.RowRefused):
            e.write([1], [])
        self.assertEqual(e.take_decisions(), [], "a row that is not stored has no decision line")


def fault_problems(answers):
    """-> [problem] of {program: the lines of its first step}: a line of a fault of the shell, of a refusal by the program, or a Traceback names the program; a step that carries no decision line wrote no row through the one entry."""
    out = []
    for name, lines in answers.items():
        bad = next((ln for ln in lines if ln.startswith("a fault of the shell") or "the program refused this line" in ln or "Traceback" in ln), None)
        if bad is not None:
            out.append("%s: %s" % (name, bad[:140]))
        elif not any(ln.startswith("decided: ") for ln in lines):
            out.append("%s: the step carries no decision line" % name)
    return out


# ---------------------------------------------------------------- over the made copy
def plain_word(v):
    return v.value if hasattr(v, "value") else v


def decided_problems(lines, events, rows_written):
    """-> [problem] of the line of a step's decisions: it stands once, as the last line before the result of a step that ended or as the last line; its count of rows is the rows written; its cites are the decider's cites of the acts, in order of first appearance, each with the count of its acts."""
    got = [ln for ln in lines if ln.startswith("decided: ")]
    if len(got) != 1:
        return ["%d decision lines stand" % len(got)]
    cites = {}
    for cite in events:
        cites[cite] = cites.get(cite, 0) + 1
    want = "decided: %d rows in %d acts by the one decider: %s" % (rows_written, len(events), ", ".join("%s x%d" % (c, k) for c, k in cites.items()))
    return [] if got[0] == want else ["the line is %r, not %r" % (got[0], want)]


@unittest.skipUnless(COPY, "the made copy (AWIG_SHELL_COPY, or the finder's) with its programs folder is not found")
class TestOverTheMadeCopy(unittest.TestCase):
    H = "sha256:" + "ab" * 32

    @classmethod
    def shell(cls):
        import mr_engine as MR
        import shell as sh_mod
        MR.BLOBS = os.path.join(os.path.dirname(os.path.abspath(COPY)), "programs", "blobs")
        return sh_mod.Shell(COPY)

    @classmethod
    def setUpClass(cls):
        from tools.constitution import derivation_reader as dr, one_writer as ow, write_acts as wa
        from tools.refound import line_form
        import shell as sh_mod
        cls.dr, cls.ow, cls.wa, cls.lf, cls.sh_mod = dr, ow, wa, line_form, sh_mod
        cls.sh = cls.shell()
        cls.calls = []
        real = cls.sh.writer.input_details

        def counted(*a, **k):
            cls.calls.append(a[0])
            return real(*a, **k)
        cls.sh.writer.input_details = counted

    def say(self, line, sh=None):
        return self.sh_mod.handled(sh or self.sh, line)

    def cite_of(self, lines):
        return next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("  cite:"))

    def by_of(self, lines):
        return next(ln.split(":", 1)[1].strip() for ln in lines if ln.startswith("  by:"))

    def test_the_wiring_that_the_unit_reads_is_the_records_own(self):
        self.assertEqual([(lv, dict((k, list(v)) for k, v in d.items())) for lv, d in self.dr.plans(self.sh.rec)["fold_threshold"]], [(lv, d) for lv, d in PLAN])

    def test_the_three_instances_read_and_comms_recvs_reads_as_before(self):
        rec, dr, at = self.sh.rec, self.dr, len(self.sh.rec.lines) + 1
        why = {}
        got = dr.read_axes(rec, "INSTALL-PRESS", "owner", at, "owner", None, "owner", None, why)
        self.assertEqual(got.get("sit.INSTALL-PRESS.1-fold-threshold"), "passes")
        self.assertNotIn("sit.INSTALL-PRESS.1-fold-threshold", why)
        why = {}
        details = self.sh.handed_details("INSTALL-WRITE", {"press_seq": 1, "target": "owner"})
        got = dr.read_axes(rec, "INSTALL-WRITE", "owner", at, "owner", details, "owner", None, why)
        self.assertEqual(got.get("sit.INSTALL-WRITE.1-fold-threshold"), "passes")
        why = {}
        details = self.sh.handed_details("DECIDE-DRAFT", {"draft_seq": 1, "result": "yes"})
        got = dr.read_axes(rec, "DECIDE-DRAFT", "record:1", at, "record:1", details, "owner", None, why)
        self.assertIn("sit.DECIDE-DRAFT.2-fold-threshold", got)
        self.assertNotIn("sit.DECIDE-DRAFT.2-fold-threshold", why)
        why = {}
        got = dr.read_axes(rec, "COMMS-RECV", "c1", at, "c1", None, "owner", None, why)
        self.assertEqual(got.get("sit.COMMS-RECV.2-fold-threshold"), "fails", "the instance that carries sub_action reads as before: an empty queue")
        self.assertIn("sit.COMMS-RECV.1-live-present", why, "another check's missing value stays unread")

    def test_an_ask_without_its_value_stays_check_unread_and_with_it_is_answered_by_its_check(self):
        bare = self.say("DECIDE-DRAFT owner owner")
        self.assertEqual(self.cite_of(bare), "form:check-unread")
        self.assertIn("1-value-domain", " ".join(bare), "the check that wants its value is the unread one")
        self.assertNotIn("2-fold-threshold", " ".join(bare), "the fold reads whether or not a value is typed: its removing act is empty")
        valued = self.say("DECIDE-DRAFT owner owner draft_seq=1 result=yes")
        self.assertEqual(self.by_of(valued), "check")
        self.assertEqual(self.cite_of(valued), "CAP-IS-LAW", "the check's own law is cited")
        self.assertNotIn("2-fold-threshold", " ".join(valued), "the fold is no longer unread")
        bare = self.say("INSTALL-WRITE owner owner")
        self.assertEqual(self.cite_of(bare), "form:check-unread")
        for line, first in (("INSTALL-WRITE owner owner press_seq=1 target=owner", "ALLOWED"), ("INSTALL-WRITE owner owner press_seq=1 target=owner ?", "would pass")):
            got = self.say(line)
            self.assertEqual(got[0], first)
            self.assertEqual(self.cite_of(got), "GRANT/INSTALL-WRITE/human")
        self.assertEqual(self.cite_of(self.say("COMMS-RECV owner owner")), "form:check-unread", "COMMS-RECV's other check is unread as it was")

    def test_a_fold_that_a_stored_act_makes_refuses_by_its_check_and_another_key_is_allowed(self):
        sh = self.shell()
        told = {"actor": "SYSTEM", "operation": "INSTALL-WRITE", "object": "owner", "target": "owner", "rows": [], "line": len(sh.writer.rec.lines) + 1, "form": None}
        from tools.refound import lift
        out = sh.writer.write_system(told, self.wa.ask, inputs={"press_seq": 1, "target": "owner"}, chain=lift)
        self.assertEqual(out.verdict["verdict"], "ALLOW")
        sh.rec = sh.writer.rec
        again = self.say("INSTALL-WRITE alice alice press_seq=1 target=owner", sh)
        self.assertEqual((again[0], self.by_of(again), self.cite_of(again)), ("REFUSED", "check", "CAP-IS-LAW"), "a write is already done for this press: the check refuses, citing its law")
        other = self.say("INSTALL-WRITE alice alice press_seq=2 target=owner", sh)
        self.assertEqual((other[0], self.cite_of(other)), ("ALLOWED", "GRANT/INSTALL-WRITE/human"))
        press = self.say("INSTALL-PRESS owner owner", sh)
        self.assertEqual(press[0], "ALLOWED", "INSTALL-PRESS holds one check and reads now; no press stands for this device")

    def test_the_one_function_is_called_once_for_an_ask_and_once_for_a_question_and_never_for_a_bare_ask(self):
        del self.calls[:]
        self.say("INSTALL-WRITE owner owner press_seq=1 target=owner")
        self.assertEqual(self.calls, ["INSTALL-WRITE"])
        self.say("INSTALL-WRITE owner owner press_seq=1 target=owner ?")
        self.assertEqual(self.calls, ["INSTALL-WRITE", "INSTALL-WRITE"])
        self.say("INSTALL-WRITE owner owner")
        self.say("CREATE-INFO owner owner")
        self.say("may")
        self.assertEqual(len(self.calls), 2, "a bare ask and may hand no value")

    def test_a_value_the_one_function_refuses_is_no_ask(self):
        import shell_lines
        kept = (self.sh.last, self.sh.last_ask)
        for line, why in (("INSTALL-WRITE owner owner nothing=1", "form:undeclared-input"), ("INSTALL-WRITE owner owner press_seq=zzz-not-a-thing target=owner", "form:input-value"),
                          ("INSTALL-WRITE owner owner press_seq=1 press_seq=2", None)):
            got = self.say(line)
            if why is None:
                self.assertTrue(got[0].startswith("not an ask: type"), "a name twice is no ask with values")
                continue
            self.assertEqual(got[0], shell_lines.NOT_AN_ASK_VALUE)
            self.assertIn(why, got[1])
        self.assertEqual((self.sh.last, self.sh.last_ask), kept, "no ask was made, so no cite and no act are kept")

    def test_a_bare_create_op_stays_as_it_is_and_a_valued_one_is_decided_and_not_written(self):
        sh = self.shell()
        before = len(sh.writer.rows)
        got = self.say("CREATE-OP ZZ-NEW ZZ-NEW", sh)
        self.assertEqual((got[0], self.cite_of(got)), ("ALLOWED", "L21/CREATE-OP"))
        # RE-CUT ON PURPOSE by SW6E-CO (the created operation opens; mtr's text of 14 Dec, board :13761, :13789): item (c) of this part was not built because the making laid no grant for a created operation; the one writer now lays the operation's own region and its four grants in the write of its birth
        self.assertEqual(len(sh.writer.rows) - before, 3 + 2 + 4 * 13, "the birth, the kind link and the place link; the operation's own region (two rows); four grants of thirteen rows")
        rows = [self.lf.decode_line(ln, sh.rec.table)[0] for ln in sh.writer.rows[before:]]
        self.assertEqual([plain_word(r["action"]) for r in rows[:5]], ["CREATE-OP", "CREATE-RELATIONSHIP", "CREATE-RELATIONSHIP", "region", "holds"])
        self.assertEqual([plain_word(r.get("target")) for r in rows[1:3]], ["class:operation", "space:root"], "no cell, no class of a side")
        self.assertEqual(sum(1 for r in rows if plain_word(r["action"]) == "draft-rule"), 4, "one grant for each of the four classes")
        text = " ".join(sh.writer.rows[before:])
        self.assertFalse("structured" in text)
        used = self.say("ZZ-NEW owner owner", sh)
        self.assertEqual((used[0], self.cite_of(used)), ("ALLOWED", "GRANT/ZZ-NEW/human"), "a created operation is usable by its grant")
        n = len(sh.writer.rows)
        cell = self.say("CREATE-OP ZZ-TWO ZZ-TWO cell=S", sh)
        self.assertTrue(cell[0].startswith("not an ask: a value of the line is refused"))
        self.assertIn("CREATE-OP declares no input cell", cell[1])
        valued = self.say("CREATE-OP ZZ-TWO ZZ-TWO definition=owner", sh)
        self.assertEqual((valued[0], self.cite_of(valued)), ("ALLOWED", "L21/CREATE-OP"))
        self.assertIn("this cut wrote no row: no row of CREATE-OP holds a value", valued)
        self.assertEqual(len(sh.writer.rows), n, "a valued CREATE-OP writes nothing")
        would = self.say("CREATE-OP ZZ-TWO ZZ-TWO definition=owner ?", sh)
        self.assertEqual(would[0], "would pass")

    def test_the_facts_that_stop_item_c_are_the_records(self):
        rec = self.sh.rec
        self.assertNotIn("cell", [x[2] for x in rec.input_rows["CREATE-OP"]], "the record's CREATE-OP declares no input cell")
        classes = {}
        for r in rec.rules:
            if r.startswith("GRANT/"):
                _g, op, cls = r.split("/", 2)
                classes.setdefault(op, set()).add(cls)
        self.assertGreater(len(classes), 100)
        self.assertEqual(sorted(op for op, cs in classes.items() if cs != {"ai", "human", "program", "system"}), ["ACCEPT-SUCCESSION"], "the grants of every operation open the same four classes: no cell is read into any")
        sides = {}
        for ln in rec.lines[:self.sh._texts_first - 1]:
            row = self.lf.decode_line(ln, rec.table)[0]
            o = row.get("object")
            if row.get("action") == "CREATE-RELATIONSHIP" and hasattr(o, "extra") and o.extra in ("input", "output"):
                sides.setdefault(o.extra, set()).add(plain_word(row.get("target")))
        self.assertEqual(sides, {"input": {"structured"}, "output": {"structured"}}, "the cell's only rows: the two class rows of structured, and no decider reads them")

    def test_every_catalogued_program_runs_its_example_through_the_one_entry_with_no_fault_line(self):
        import shell_programs
        sh = self.shell()
        held = sh._mr_programs()
        self.assertGreaterEqual(len(held), 39, "the record's catalogue holds the 39 programs of experiment/shell/mr_specs")
        answers = {}
        for name, entry in held.items():
            answers[name] = self.say("run %s %s" % (name, entry["example"]), sh)
            self.say("run %s q" % name, sh)
        self.assertEqual(fault_problems(answers), [])
        first = next(iter(answers))
        self.assertTrue(red(fault_problems, {first: ["a fault of the shell, not a refusal: ValueError: x"]}), "plant: a fault line was not caught")
        self.assertTrue(red(fault_problems, {first: ["run %s: the program refused this line (x). Type programs for an example line." % first, "decided: 1 rows in 1 acts by the one decider: L21/CREATE-INFO x1"]}), "plant: a refusal by the program was not caught")
        self.assertTrue(red(fault_problems, {first: [ln for ln in answers[first] if not ln.startswith("decided: ")]}), "plant: a step with no decision line was not caught")
        listed = self.say("programs", sh)
        names = [ln.split(":", 1)[0] for ln in listed[3:]]
        self.assertEqual(len(names), len(set(names)), "no program is listed twice")
        self.assertEqual(set(names), set(shell_programs.read_data()[2]) | set(held), "every program that run takes is listed, and no other")
        self.assertEqual(len(listed), 3 + len(names))
        for n in held:
            self.assertIn("%s: %s. Try: run %s %s" % (n, held[n]["what"], n, held[n]["example"]), listed, "a catalogued program is listed with the catalogue's own sentence and example")

    def test_a_program_step_prints_its_cites(self):
        sh = self.shell()
        events, entry = [], sh._program_entry()
        real = entry.ask

        def ask(rec, told, at):
            v = real(rec, told, at)
            events.append(v["cite"])
            return v
        entry.ask = ask
        before = len(sh.writer.rows)
        lines = self.say("run calc plus 3 4", sh)
        self.assertEqual(lines[0], "1: plus 3 4 = 7")
        first_events, first_rows = list(events), len(sh.writer.rows) - before
        self.assertEqual(decided_problems(lines, first_events, first_rows), [])
        self.assertEqual(set(first_events), {"L21/CREATE-INFO"})
        self.assertGreater(first_rows, 10)
        del events[:]
        before = len(sh.writer.rows)
        done = self.say("run calc q", sh)
        self.assertEqual(decided_problems(done, events, len(sh.writer.rows) - before), [])
        self.assertTrue(done[-1].startswith("lines "), "the result line is the last line")
        self.assertTrue(done[-2].startswith("decided: "), "the line of the decisions stands before the result")
        self.assertTrue(red(lambda ls: decided_problems(ls, first_events, first_rows + 1), lines), "plant: a count that is not the rows written was not caught")          # the plant: the line says one row more than the step wrote
        self.assertTrue(red(lambda ls: decided_problems(ls, first_events[:-1] + ["L21/CREATE-OP"], first_rows), lines), "plant: a cite that the decider did not give was not caught")
        silent = [ln for ln in lines if not ln.startswith("decided: ")]          # the plant: a step that says nothing of its decisions
        self.assertTrue(red(lambda ls: decided_problems(ls, first_events, first_rows), silent), "plant: a step with no decision line was not caught")
        doubled = lines + [ln for ln in lines if ln.startswith("decided: ")]          # the plant: a line that stands twice
        self.assertTrue(red(lambda ls: decided_problems(ls, first_events, first_rows), doubled), "plant: a decision line twice was not caught")

if __name__ == "__main__":
    unittest.main()
