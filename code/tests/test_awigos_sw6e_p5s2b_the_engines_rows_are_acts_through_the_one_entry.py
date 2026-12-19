# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (every row that a program's step writes is an act of the person who runs the program: the one decider decides it once and the one writer writes it; a machine has no road to the record of its own).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5S2B - THE ENGINE's ROWS ARE ACTS THROUGH THE ONE ENTRY (part 5, sitting 2b, item (6) alone; the order mtr :13664; archi's rule RL8, board :13656 and :13657).
experiment/shell/mr_engine.py (the machine), experiment/shell/mr_live.py (the shell hands the machine its entry), tools/constitution/one_writer.py (Writer.write_program_row, ProgramEntry).
THE ACCEPTANCE, each one a check with its plant (a change that the same check must refuse; the unturned tool is green):
(1) THE MACHINE HAS ONE ROAD: the engine's source puts a row into the machine's own list or view in ONE place, the funnel _append_mr, reached only through ONE call of the entry; it imports no module of the decider or the writer; it keeps no counter of lines (next_pos is gone); a machine with no entry writes nothing and says so (EntryMissing).
(2) EVERY ROW IS ASKED ONCE, BEFORE IT IS STORED: the events of a sitting run in the order ask, write, ask, write; no write without the ask before it, no ask without a write (nothing in the run is refused).
(3) THE ACT OF A ROW IS THE DECIDER's OWN: for each stored row, the act that the entry told is the act that loop.py Record.act_of_write tells of that row in the record the writer holds afterwards (the same operation, object, target and hand); a birth and the links that it is born with are one act, every other row is an act of its own, a value row has no own row.
(4) THE LINE IS THE WRITER's: the lines that the machine holds are the lines that the writer holds, byte for byte, at the lines the writer gave them; two machines of one sitting share no line and no name.
(5) THE INVOKER STAYS THE ACTOR: every stored row is the hand of the person who runs the program (the shell's owner), never the program's name.
(6) A ROW THAT THE DECIDER REFUSES IS NOT STORED: the record, the writer's rows, the machine's list and its view are as they were, and the step ends by name (RowRefused).
(7) A PEEK WRITES NOTHING AND ASKS NOTHING.
(8) THE SHELL LOADS NOTHING OF THE OLD PART: after a program ran, no loaded module is a file of src/awigos/kernel.
The programs' kept scripts (the ten) are run against their kept OUT.txt and RESULT.txt by the plan's acceptance (the word run, the machine over the made copy), and the engine's rows are compared with the old road's byte for byte there; this module holds the engine's own facts, over the made copy that AWIG_SHELL_COPY names (or the finder's).
"""
import ast
import copy
import hashlib
import os
import sys
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for p in (REPO, os.path.join(REPO, "experiment", "shell"), os.path.join(REPO, "experiment")):
    if p not in sys.path:
        sys.path.insert(0, p)

ENGINE = os.path.join(REPO, "experiment", "shell", "mr_engine.py")
DECIDER_PACKAGE = ("loop", "write_acts", "one_writer", "region_query", "derivation_reader", "reader", "rules_as_regions")          # the modules of the decider and the writer, by the last word of the import


def copy_folder():
    from tools.probe import stick_copy
    try:
        path = stick_copy.copy_path()
    except Exception:
        return None
    return path if path and os.path.isdir(path) and os.path.isdir(os.path.join(os.path.dirname(os.path.abspath(path)), "programs")) else None


COPY = copy_folder()


# ---------------------------------------------------------------- the source's one road (no copy needed)
def machine_calls(src):
    """-> {function of MRMachine: [(what, line)]}: each call in the machine's methods that puts a row into its own list (sitting_lines.append) or its own view (view.apply_raw), or hands rows to the entry (.write on the result of _entry())."""
    tree = ast.parse(src)
    out = {}
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == "MRMachine"]:
        for fn in [n for n in cls.body if isinstance(n, ast.FunctionDef)]:
            for c in [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]:
                f = c.func
                if f.attr == "append" and isinstance(f.value, ast.Attribute) and f.value.attr == "sitting_lines":
                    out.setdefault(fn.name, []).append(("sitting_lines.append", c.lineno))
                elif f.attr == "apply_raw" and isinstance(f.value, ast.Attribute) and f.value.attr == "view":
                    out.setdefault(fn.name, []).append(("view.apply_raw", c.lineno))
                elif f.attr == "write" and isinstance(f.value, ast.Call) and isinstance(f.value.func, ast.Attribute) and f.value.func.attr == "_entry":
                    out.setdefault(fn.name, []).append(("entry.write", c.lineno))
    return out


def engine_imports(src):
    names = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import):
            names += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            names += [(n.module or "") + "." + a.name for a in n.names] + [n.module or ""]
    return names


def problems_of_the_road(src):
    """-> [problem]: a row put somewhere other than the funnel, more than one call of the entry, a module of the decider or the writer imported by the engine, a counter of lines."""
    out = []
    calls = machine_calls(src)
    for fn, found in sorted(calls.items()):
        for what, line in found:
            if fn != "_append_mr":
                out.append("%s at line %d, in %s: a row reaches the machine's own list or view outside the funnel" % (what, line, fn))
    here = [w for w, _ in calls.get("_append_mr", [])]
    for need in ("sitting_lines.append", "view.apply_raw", "entry.write"):
        if here.count(need) != 1:
            out.append("the funnel holds %d of %s, one is the road" % (here.count(need), need))
    for name in engine_imports(src):
        if name.rsplit(".", 1)[-1] in DECIDER_PACKAGE:
            out.append("the engine imports %s: it names no module of the decider or the writer" % name)
    if "next_pos" in src:
        out.append("a counter of lines (next_pos) stands in the engine: the line of a row is the line that the writer gives it")
    return out


# ---------------------------------------------------------------- the checks of a sitting's events
def asked_before_written(events):
    """-> [problem]: the events of a sitting ([('ask', ...), ('write', ...)]) must run ask, write, ask, write: the one ask of an act before its rows are written, and no ask that no write follows."""
    out = []
    for k in range(0, len(events), 2):
        a = events[k]
        b = events[k + 1] if k + 1 < len(events) else None
        if a[0] != "ask":
            out.append("event %d is a %s with no ask before it" % (k, a[0]))
            break
        if b is None or b[0] != "write":
            out.append("the ask at event %d has no write after it" % k)
    return out


def tell_equals_the_deciders(rec, writes, store_words, listed_words):
    """-> [problem]: for each stored row, the act that the entry told must be the act that the decider's own function (Record.act_of_write) tells of the row in the record that the writer holds. writes = [(told act, first line, count of rows)]."""
    out = []
    for told, first, count in writes:
        for p in range(first, first + count):
            own = rec.act_of_write(p, store_words, listed_words)
            for key in ("operation", "object", "target", "actor"):
                if own[key] != told[key]:
                    out.append("line %d: the entry told %s=%r and the decider's own tell is %r" % (p, key, told[key], own[key]))
    return out


def lines_distinct(machines):
    """-> [problem]: two machines of one sitting share no line and no name."""
    out, seen_lines, seen_names = [], {}, {}
    for label, lines, names in machines:
        for p in lines:
            if p in seen_lines:
                out.append("the line %d is the row of %s and of %s" % (p, seen_lines[p], label))
            seen_lines[p] = label
        for n in names:
            if n in seen_names:
                out.append("the name %s is born by %s and by %s" % (n, seen_names[n], label))
            seen_names[n] = label
    return out


def loaded_kernel_files(modules):
    """-> [file]: loaded modules whose file stands under src/awigos/kernel."""
    out = []
    for m in list(modules.values()):
        f = getattr(m, "__file__", None)
        if isinstance(f, str) and os.sep.join(("src", "awigos", "kernel")) in f.replace("/", os.sep):
            out.append(f)
    return out


def red(check, plant):
    """True when the plant turns the check red (the check names at least one problem of the planted thing)."""
    return bool(check(plant))


class TestTheMachineHasOneRoad(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(ENGINE, encoding="utf-8") as fh:
            cls.src = fh.read()

    def test_the_engine_puts_a_row_in_one_place_through_one_call_of_the_entry(self):
        self.assertEqual(problems_of_the_road(self.src), [])
        calls = machine_calls(self.src)
        self.assertEqual(sorted(calls), ["_append_mr"])
        self.assertEqual(sorted(w for w, _ in calls["_append_mr"]), ["entry.write", "sitting_lines.append", "view.apply_raw"])

    def test_the_plants_each_turn_the_check_red(self):
        plant_append = self.src.replace("    def _mr_value(self, entity_pos, dim_pos, value):\n", "    def _mr_value(self, entity_pos, dim_pos, value):\n        self.sitting_lines.append('x')\n", 1)
        plant_view = self.src.replace("    def _mr_end(self, entity_pos):\n", "    def _mr_end(self, entity_pos):\n        self.view.apply_raw(1, 'x')\n", 1)
        plant_import = self.src.replace("from tools.refound import line_form\n", "from tools.refound import line_form\nfrom tools.constitution import one_writer\n", 1)
        plant_counter = self.src.replace("        self.sitting_lines = []\n", "        self.sitting_lines = []\n        self.next_pos = self.view.rows + 1\n", 1)
        plant_second_call = self.src.replace("        made, at = self._entry().write(rows, own, birth, self.fixed_time)\n", "        made, at = self._entry().write(rows, own, birth, self.fixed_time)\n        self._entry().write(rows, own, birth, self.fixed_time)\n", 1)
        for label, plant in (("a row put into the list outside the funnel", plant_append), ("a row applied to the view outside the funnel", plant_view), ("the engine importing the one writer", plant_import),
                             ("a counter of lines kept in the engine", plant_counter), ("a second call of the entry in the funnel", plant_second_call)):
            self.assertNotEqual(plant, self.src, "the plant did not change the source: %s" % label)
            self.assertTrue(red(problems_of_the_road, plant), "plant: %s was not caught" % label)

    def test_the_other_checks_refuse_what_they_must(self):
        self.assertTrue(red(asked_before_written, [("write", 1), ("ask", 1)]), "a write with no ask before it")
        self.assertTrue(red(asked_before_written, [("ask", 1), ("write", 1), ("ask", 1)]), "an ask that no write follows")
        self.assertEqual(asked_before_written([("ask", 1), ("write", 1), ("ask", 1), ("write", 1)]), [])
        self.assertTrue(red(lines_distinct, [("calc", [5, 6], ["a"]), ("snake", [6], ["b"])]), "two machines on one line")
        self.assertTrue(red(lines_distinct, [("calc", [5], ["a"]), ("snake", [6], ["a"])]), "two machines on one name")
        self.assertEqual(lines_distinct([("calc", [5, 6], ["a"]), ("snake", [7], ["b"])]), [])
        self.assertTrue(red(loaded_kernel_files, {"m": type("M", (), {"__file__": os.path.join("x", "src", "awigos", "kernel", "gate.py")})()}), "a loaded module of the old part")
        self.assertEqual(loaded_kernel_files({"m": type("M", (), {"__file__": os.path.join("x", "tools", "constitution", "loop.py")})()}), [])


@unittest.skipUnless(COPY, "the made copy (AWIG_SHELL_COPY, or the finder's) with its programs folder is not found")
class TestTheEntryOverTheMadeCopy(unittest.TestCase):
    """one shell over the made copy: calc runs two lines (22 rows' worth of acts) and tower one; each act's events are kept"""

    @classmethod
    def setUpClass(cls):
        import mr_engine as MR
        import shell as sh_mod
        import shell_programs as sp_mod
        from tools.constitution import loop, one_writer as ow, write_acts as wa
        from tools.refound import line_form
        cls.MR, cls.sp_mod, cls.loop, cls.ow, cls.wa, cls.lf = MR, sp_mod, loop, ow, wa, line_form
        MR.BLOBS = os.path.join(os.path.dirname(os.path.abspath(COPY)), "programs", "blobs")
        cls.sh = sh_mod.Shell(COPY)
        cls.entry = cls.sh._program_entry()
        cls.events, cls.writes = [], []
        real_ask, real_rows = cls.entry.ask, cls.entry.writer.write_program_rows

        def ask(rec, told, at):
            cls.events.append(("ask", copy.deepcopy(told), at))
            cls.last_told = told
            return real_ask(rec, told, at)

        def write_rows(rows, cite, birth=None, now=None, actor=ow.OWNER):
            at = cls.entry.writer.position()
            cls.events.append(("write", len(rows), at))
            cls.writes.append((copy.deepcopy(cls.last_told), at, len(rows)))
            return real_rows(rows, cite, birth, now, actor)
        cls.entry.ask = ask
        cls.entry.writer.write_program_rows = write_rows
        cls.base_lines = len(cls.sh.rec.lines)
        cls.sh.handle("run calc plus 3 4")
        cls.machine_a = cls.sh.__dict__["_programs_held"]["calc"]
        cls.sh.handle("run calc minus 10 7")
        cls.sh.handle("run tower new 3")
        cls.machine_b = cls.sh.__dict__["_programs_held"]["tower"]
        cls.rec = cls.sh.writer.rec

    def test_the_run_wrote_its_rows_into_the_one_writers_record(self):
        w = self.sh.writer
        self.assertGreater(len(w.rows), 30)
        self.assertIs(self.sh.rec, w.rec, "the shell reads the record that the writer holds")
        self.assertEqual(len(self.sh.rec.lines), self.base_lines + len(w.rows))
        self.assertEqual(len(self.machine_a.sitting_lines) + len(self.machine_b.sitting_lines), len(w.rows))

    def test_each_row_is_asked_once_before_it_is_stored(self):
        self.assertEqual(asked_before_written(self.events), [])
        self.assertEqual(len([e for e in self.events if e[0] == "ask"]), len(self.writes))
        planted = [e for e in self.events if e[0] == "write"]          # the plant: the asks taken out of the sitting's events
        self.assertTrue(red(asked_before_written, planted), "plant: a sitting whose rows were written with no ask was not caught")

    def test_a_row_written_by_the_engine_with_no_ask_reds(self):
        ow = self.ow
        def sitting(entry_class):
            w, ev = ow.Writer(self.sh.writer.rec), []
            real = w.write_program_rows

            def stored(rows, cite, birth=None, now=None, actor=ow.OWNER):
                ev.append(("write", len(rows)))
                return real(rows, cite, birth, now, actor)
            w.write_program_rows = stored
            ask = lambda rec, told, at: (ev.append(("ask", at)), self.wa.ask(rec, told, at))[1]
            m = self.MR.MRMachine(self.sh._mr_view(), "calc", entry=entry_class(w, ask, "owner", None))
            m.line("plus 2 2")
            return ev

        class NoAsk(ow.ProgramEntry):          # the plant: an entry that writes the rows with no ask of the decider
            def write(self, rows, own, birth=None, now=None):
                return self.writer.write_program_rows(rows, "L21/CREATE-INFO", birth, now, self.actor)
        honest, planted = sitting(ow.ProgramEntry), sitting(NoAsk)
        self.assertGreater(len(honest), 10)
        self.assertEqual(asked_before_written(honest), [])
        self.assertTrue(red(asked_before_written, planted), "plant: rows written with no ask of the decider were not caught")

    def test_the_act_of_a_row_is_the_act_that_the_decider_tells(self):
        store_words, listed_words = self.wa.words()
        self.assertEqual(tell_equals_the_deciders(self.rec, self.writes, store_words, listed_words), [])
        ops = sorted(set(t["operation"] for t, _a, _n in self.writes))
        self.assertEqual(ops, ["CREATE-INFO"], "every row of the engine is an act of its creating write: no CREATE-RELATIONSHIP act of its own (so no check of that operation's own is asked of the engine)")
        forged = [(dict(t, operation="CREATE-RELATIONSHIP"), a, n) for t, a, n in self.writes[:3]]          # the plant: the entry tells a link row as an act of its own
        self.assertTrue(red(lambda w: tell_equals_the_deciders(self.rec, w, store_words, listed_words), forged), "plant: a row told as another act than the decider's own was not caught")

    def test_a_birth_and_its_links_are_one_act_every_other_row_is_one_act(self):
        births = [(t, a, n) for t, a, n in self.writes if t["rows"] and plain_action(t["rows"][0]) == "CREATE-INFO"]
        others = [(t, a, n) for t, a, n in self.writes if not (t["rows"] and plain_action(t["rows"][0]) == "CREATE-INFO")]
        self.assertGreater(len(births), 3)
        for t, _a, n in births:
            self.assertEqual(n, len(t["rows"]), "the rows of a birth are the rows that the decision was asked on")
            self.assertTrue(2 <= n <= 4)
        for t, _a, n in others:
            self.assertEqual(n, 1, "an act that is no birth writes one row")
            self.assertLessEqual(len(t["rows"]), 1)
        self.assertEqual(sum(n for _t, _a, n in self.writes), len(self.sh.writer.rows))

    def test_the_lines_are_the_writers_and_two_machines_share_none(self):
        walked = []
        for _told, at, n in self.writes:
            walked += list(range(at, at + n))
        self.assertEqual(walked, list(range(self.base_lines + 1, self.base_lines + 1 + len(walked))), "the writer gives the lines one after the other, from the record's next line")
        held = list(self.machine_a.sitting_lines) + list(self.machine_b.sitting_lines)
        self.assertEqual(held, [self.rec.lines[p - 1] for p in walked], "the machines' lines are the writer's lines, byte for byte, at the lines the writer gave them")
        machines, k = [], 0
        for label, m in (("calc", self.machine_a), ("tower", self.machine_b)):
            machines.append((label, walked[k:k + len(m.sitting_lines)], [n for _z, n in m.sitting_names]))
            k += len(m.sitting_lines)
        self.assertEqual(lines_distinct(machines), [])
        for z, n in self.machine_a.sitting_names:
            self.assertTrue(n.startswith("run:calc:") and int(n.rsplit(":", 1)[1]) > self.base_lines)
            self.assertEqual(z, self.lf.id_text(int(n.rsplit(":", 1)[1])), "a thing's id is the id of the line that the writer gave its birth")

    def test_the_actor_of_every_stored_row_is_the_person_who_runs_the_program(self):
        for ln in self.sh.writer.rows:
            actor = self.lf.decode_line(ln, self.rec.table)[0]["actor"]
            self.assertEqual(actor, "owner")
        self.assertEqual(self.entry.actor, "owner")

    def test_a_peek_writes_nothing_and_asks_nothing(self):
        before = (len(self.events), len(self.sh.writer.rows), len(self.machine_a.sitting_lines))
        shown = self.sp_mod._peek_view(self.machine_a, "tape")
        self.assertTrue(shown)
        self.assertEqual((len(self.events), len(self.sh.writer.rows), len(self.machine_a.sitting_lines)), before)

    def peek_problems(self, name, machine_class):
        """-> [problem]: the live screen's peek (its view word) of a program whose clock ticks, over a FRESH machine of this class (no line yet: the peeked step births nothing, so a link or an end in it names a thing that was never born): it raises nothing, asks nothing and writes nothing. A writer of its own: nothing of the shell's record moves."""
        ow = self.ow
        spec = self.sp_mod.LIVE_SPECS[name]
        asks = []
        entry = ow.ProgramEntry(ow.Writer(self.sh.writer.rec), lambda rec, told, at: asks.append(at) or self.wa.ask(rec, told, at), "owner", None)
        m = machine_class(self.sh._mr_view(), name, entry=entry)
        try:
            self.sp_mod._peek_view(m, spec["view"])
        except Exception as e:
            return ["the peek of %s raised %s: %s" % (name, type(e).__name__, e)]
        return [] if not (asks or entry.writer.rows or m.sitting_lines) else ["the peek of %s asked %d or wrote %d rows" % (name, len(asks), len(entry.writer.rows))]

    def test_the_peek_of_every_live_screen_that_ticks_writes_nothing(self):
        MR = self.MR

        class Eager(MR.MRMachine):          # the plant: the row of a link made BEFORE the funnel runs (a peek, which births nothing, then asks the table about a thing that was never born)
            def _mr_link(self, member_pos, holder_pos, geom="EM"):
                g = geom if geom in ("EM", "NS") else "EM"
                if self.view.rel_geom.get((member_pos, holder_pos)) == g:
                    return member_pos
                entry = self._entry()
                row = {"action": MR.ACT_REL, "object": entry.spell("object", member_pos), "target": self.lf.Detailed(entry.spell("target", holder_pos), g)}
                return self._append_mr(lambda: ([row], [row], None))
        Eager.lf = self.lf
        ticking = ("breakout", "layers", "pong")          # the live screens that tick and that a fresh machine can peek (jump's peek of a machine with no line raises its own TypeError in the base too: its screen sends its start line first)
        self.assertTrue(all(self.sp_mod.LIVE_SPECS[n]["mode"] == "tick" and self.sp_mod.LIVE_SPECS[n].get("view") for n in ticking))
        for name in ticking:
            self.assertEqual(self.peek_problems(name, MR.MRMachine), [], name)
        self.assertTrue(any(self.peek_problems(n, Eager) for n in ticking), "plant: a link made before the funnel ran was not caught by a peek")

    def test_a_machine_with_no_entry_writes_nothing(self):
        m = self.MR.MRMachine(self.sh._mr_view(), "calc")
        before = len(self.sh.writer.rows)
        with self.assertRaises(self.MR.EntryMissing):
            m.line("plus 1 1")
        self.assertEqual((len(self.sh.writer.rows), m.sitting_lines), (before, []))

    def test_a_row_that_the_decider_refuses_is_not_stored(self):
        ow = self.ow
        w = ow.Writer(self.sh.writer.rec)          # a writer of its own over the record as it stands: the plant below stores into it, never into the shell's
        refusing = ow.ProgramEntry(w, self.wa.ask, "nobody-at-all", None)          # the decider's own refusal: the account of this hand is no thing of the record
        m = self.MR.MRMachine(self.sh._mr_view(), "calc", entry=refusing)
        lines_before, rows_before, view_before = len(w.rec.lines), list(w.rows), m.view.snapshot()
        with self.assertRaises(ow.RowRefused) as got:
            m.line("plus 1 1")
        self.assertEqual(got.exception.verdict["verdict"], "REFUSE")
        self.assertEqual((len(w.rec.lines), w.rows, m.sitting_lines, m.view.snapshot()), (lines_before, rows_before, [], view_before))

        def no(rec, told, at):          # an ask that refuses every act (for the plant: the decider's word is no)
            return {"verdict": "REFUSE", "cite": "form:plant", "by": "form", "at": at, "axes": [], "read": [], "detail": "the plant's ask refuses"}

        class Storing(ow.ProgramEntry):          # the plant: an entry that stores the rows whatever the decider says
            def write(self, rows, own, birth=None, now=None):
                out = self.writer.write_program_row(self.ask, rows, own, birth, now, self.actor)
                if out.made is None:
                    return self.writer.write_program_rows(rows, "L21/CREATE-INFO", birth, now, self.actor)
                return out.made, out.at

        def leaves_nothing(entry):
            machine = self.MR.MRMachine(self.sh._mr_view(), "calc", entry=entry)
            before = len(entry.writer.rows)
            try:
                machine.line("plus 1 1")
            except ow.RowRefused:
                pass
            return [] if len(entry.writer.rows) == before and not machine.sitting_lines else ["rows stored: %d" % (len(entry.writer.rows) - before)]
        self.assertEqual(leaves_nothing(ow.ProgramEntry(ow.Writer(self.sh.writer.rec), no, "owner", None)), [])
        self.assertTrue(red(leaves_nothing, Storing(ow.Writer(self.sh.writer.rec), no, "owner", None)), "plant: a row stored although the decider refused it was not caught")

    def test_the_shell_loaded_nothing_of_the_old_part(self):
        self.assertEqual(loaded_kernel_files(sys.modules), [])
        self.assertFalse([n for n in sys.modules if n == "awigos.kernel" or n.startswith("awigos.kernel.")])


def plain_action(row):
    v = row["action"]
    return v.value if hasattr(v, "value") else v


if __name__ == "__main__":
    unittest.main()
