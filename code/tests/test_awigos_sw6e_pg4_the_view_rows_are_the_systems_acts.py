# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the oath step of the founding chain tells the founding's view rows as the SYSTEM's acts: the operations the law VIEWS-ARE-THE-SYSTEMS gives to the SYSTEM alone are read from the law's text, never from a list; the plants show each check can fail).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PG4 - THE FOUNDING's VIEW ROWS ARE THE SYSTEM's ACTS: tools/refound/oath_row.py, its actor map only (board :12213 (3), :12224; plan AWIG-SW6E-PART-G-4).
The oath step writes the thing SYSTEM as the actor of a row after the cut whose operation the law gives to the SYSTEM alone and whose actor the other maps made the owner; every other row is as without it.
The operations are READ from the law text (the pack's rule VIEWS-ARE-THE-SYSTEMS), so a law that names another operation gives another set: the tests change the law and the result changes (a typed list would not).
Plants (A2): a typed list of operations in the map, a view row left the owner's, a row of another operation mapped to the SYSTEM. Each is shown red, and the typed list is shown by a mutant of the tool's own source."""
import copy
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OR_PATH = os.path.join(REPO, "tools", "refound", "oath_row.py")
OT_PATH = os.path.join(HERE, "test_awigos_or1_the_oath_row.py")
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")


def load(name, path, src=None):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        if src is None:
            spec.loader.exec_module(mod)
        else:
            mod.__file__ = path
            exec(compile(src, path, "exec"), mod.__dict__)
    finally:
        sys.dont_write_bytecode = keep
    return mod


OR = load("awigos_pg4_oath_row", OR_PATH)
OT = load("awigos_pg4_or1_helpers", OT_PATH)          # its crafted candidate (craft, write, ORDER) is the one whole-run input
with open(OR_PATH, encoding="utf-8") as _fh:
    OR_SRC = _fh.read()
with open(PACK_PATH, encoding="utf-8") as _fh:
    REAL_PACK = json.load(_fh)

# the crafted candidate: the installer program PC, the owner (the sealing row's actor), the SYSTEM, the operation CREATE-VIEW (and another, OTHER-OP), a human; the cut after line 13
SCRIPT = [
    ("PC", "CREATE-INFO", "PC", "_", "_"),                         # 1
    ("PC", "CREATE-INFO", "owner", "_", "_"),                      # 2
    ("PC", "CREATE-INFO", "CREATE-INFO", "_", "_"),                # 3
    ("owner", "CREATE-INFO", "event-store", "_", "_"),             # 4  THE START SEAL
    ("PC", "CREATE-INFO", "SYSTEM", "_", "event-store"),           # 5
    ("PC", "CREATE-INFO", "record", "_", "event-store"),           # 6
    ("PC", "CREATE-INFO", "draft-rule", "_", "event-store"),       # 7
    ("PC", "CREATE-INFO", "holds", "_", "event-store"),            # 8
    ("PC", "CREATE-INFO", "CREATE-VIEW", "_", "event-store"),      # 9  the operation of a view write is born
    ("PC", "CREATE-INFO", "OTHER-OP", "_", "event-store"),         # 10 another operation
    ("PC", "CREATE-INFO", "human", "_", "event-store"),            # 11
    ("PC", "CREATE-INFO", "RULE-A", "_", "event-store"),           # 12
    ("PC", "CREATE-VIEW", "VZ", "_", "event-store"),               # 13 a view row BEFORE the cut: the creator's assertion, left as the maps made it; the last z row
    ("PC", "CREATE-VIEW", "V1", "_", "RULE-A"),                    # 14 the installer's view row: the SYSTEM's act
    ("owner", "CREATE-VIEW", "V2", "_", "RULE-A"),                 # 15 the owner's view row: the SYSTEM's act
    ("SYSTEM", "CREATE-VIEW", "V3", "_", "RULE-A"),                # 16 already the SYSTEM's
    ("human", "CREATE-VIEW", "V4", "_", "RULE-A"),                 # 17 another actor: never mapped, LISTED
    ("PC", "OTHER-OP", "W1", "_", "RULE-A"),                       # 18 another operation: the owner's
    ("PC", "CREATE-INFO", "Y1", "VZ", "RULE-A"),                   # 19 an ordinary row
]
CUT = 13
SYS_ROWS = (14, 15)          # input lines


def law_pack(edit=None, drop=False):
    """A copy of the real pack whose law text is edited (edit(text) -> text) or whose law is dropped."""
    pk = copy.deepcopy(REAL_PACK)
    for st in pk["steps"]:
        for rec in list(st["records"]):
            pl = rec.get("payload")
            if rec.get("action") == "CREATE-RULE" and isinstance(pl, dict) and pl.get("rule_id") == OR.SYSTEM_ACTS_LAW:
                if drop:
                    st["records"].remove(rec)
                elif edit:
                    pl["text"] = edit(pl["text"])
    return pk


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="pg4")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.inp = os.path.join(self.tmp, "in")
        order = OT.ORDER.replace("after new line 7", "after new line %d" % CUT).replace("before new line 8", "before new line %d" % (CUT + 1))
        names, lines, order = OT.craft(SCRIPT, order=order)
        OT.write(self.inp, names, lines, order)
        self.names = names
        self.pos = {n: i for i, n in names.items()}
        self.is_z = [True] * CUT + [False] * (len(SCRIPT) - CUT)
        self.cand = OR.read_candidate(self.inp)
        self.n = 0

    def pack_file(self, pk):
        self.n += 1
        p = os.path.join(self.tmp, "pack%d.json" % self.n)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(pk, fh)
        return p

    def go(self, tool=None, out=None, pk=None, **kw):
        tool = tool or OR
        out = out or os.path.join(self.tmp, "out%d" % (self.n + 1))
        self.n += 1
        quiet = []
        kw.setdefault("is_z", self.is_z)
        kw.setdefault("actor_map", "PC")
        if pk is not None:
            kw["pack_path"] = self.pack_file(pk)
        code, report = tool.run(self.inp, out, say=quiet.append, **kw)
        return code, report, out

    def rows(self, out):
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            return [l.split("\t")[0].split(" ") for l in fh.read().split("\n")[:-1]]

    def tsv(self, out, name):
        with open(os.path.join(out, name), encoding="utf-8") as fh:
            return [l.split("\t") for l in fh.read().split("\n")[1:] if l]

    def actor_of(self, rows, input_line):
        """The actor id of the copy's row for an input line (the oath row is inserted at the cut)."""
        return rows[input_line - 1 if input_line <= CUT else input_line][0]


class T1TheViewRowsAreTheSystemsActs(Base):
    def check(self, **kw):
        code, report, out = self.go(**kw)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        sysid, owner, human = self.pos["SYSTEM"], self.pos["owner"], self.pos["human"]
        for ln in SYS_ROWS:
            self.assertEqual(self.actor_of(rows, ln), sysid, "input line %d" % ln)
        self.assertEqual(self.actor_of(rows, 16), sysid)                      # already the SYSTEM's
        self.assertEqual(self.actor_of(rows, 17), human)                      # another actor: never mapped
        self.assertEqual(self.actor_of(rows, 18), owner)                      # another operation: the owner's
        self.assertEqual(self.actor_of(rows, 13), owner)                      # before the cut: the creator's assertion
        return rows, out, report

    def test_the_installers_and_the_owners_view_rows_after_the_cut_act_as_the_system(self):
        self.check()

    def test_the_same_with_the_z_map_and_the_cite_map(self):
        self.check(z_actors=["ALL"], cite_map=True)

    def test_no_view_row_after_the_cut_is_left_the_owners(self):
        rows, out, _ = self.check()
        view = self.pos["CREATE-VIEW"]
        left = [k + 1 for k in range(CUT + 1, len(rows)) if rows[k][1] == view and rows[k][0] == self.pos["owner"]]
        self.assertEqual(left, [])

    def test_every_other_row_is_as_without_the_step(self):
        """The baseline: the same run on a pack whose law names no operation. Only the actor column of the view rows differs; everything else is byte-equal."""
        rows, out, _ = self.check()
        pk = law_pack(lambda t: t.replace("CREATE-VIEW", "the view write"))
        code, report, base_out = self.go(pk=pk)
        self.assertEqual(code, 0, "\n".join(report))
        base = self.rows(base_out)
        self.assertEqual(len(base), len(rows))
        diff = [k for k in range(len(rows)) if rows[k] != base[k]]
        self.assertEqual([k + 1 for k in diff], [15, 16])          # copy lines of input lines 14 and 15
        for k in diff:
            self.assertEqual(rows[k][1:], base[k][1:])
            self.assertEqual(rows[k][0], self.pos["SYSTEM"])
            self.assertEqual(base[k][0], self.pos["owner"])
        for f in ("candidate-names.tsv", "MAP.tsv", "COUNT.txt", "OLD-ACTOR-MENTIONS-LEFT.tsv", "SECOND-OWNER.tsv", "Z-HELD-PACK-DRAFTS.tsv"):
            with open(os.path.join(out, f), "rb") as a, open(os.path.join(base_out, f), "rb") as b:
                self.assertEqual(a.read(), b.read(), f)

    def test_the_block_hash_is_unchanged(self):
        rows, out, _ = self.check()
        code, report, base_out = self.go(pk=law_pack(lambda t: t.replace("CREATE-VIEW", "the view write")))
        self.assertEqual(self.rows(out)[CUT], self.rows(base_out)[CUT])          # the oath row, which carries the hash

    def test_departure_lists_the_system_acts_by_kind(self):
        rows, out, _ = self.check(z_actors=["ALL"], cite_map=True)
        dep = [r for r in self.tsv(out, "DEPARTURE.tsv") if r[2] == "system-act"]
        self.assertEqual([r[0] for r in dep], ["15", "16"])
        self.assertEqual([r[4] for r in dep], ["SYSTEM", "SYSTEM"])
        self.assertEqual({r[7] for r in dep}, {"CREATE-VIEW"})

    def test_departure_of_the_plain_actor_map_lists_them_too(self):
        rows, out, _ = self.check()
        dep = [r for r in self.tsv(out, "DEPARTURE.tsv") if r[3] == "SYSTEM"]
        self.assertEqual([r[0] for r in dep], ["15", "16"])

    def test_the_system_rows_are_not_left_alone_and_the_other_actors_are_listed(self):
        rows, out, _ = self.check()
        listed = {r[0]: r[3] for r in self.tsv(out, "NOT-MAPPED-ACTORS.tsv")}
        self.assertEqual(listed, {"17": "SYSTEM", "18": "human"})          # the SYSTEM's own row 16 and the human's row 17 (copy lines 17, 18); copy lines 15 and 16 are mapped

    def test_the_report_names_the_operations_and_the_count(self):
        rows, out, report = self.check()
        line = next(l for l in report if "THE SYSTEM's ACTS" in l)
        self.assertIn("2 rows after the cut", line)
        self.assertIn("(CREATE-VIEW, read from the law's text, no list)", line)
        self.assertIn("1 rows of such an operation stand before the cut", line)

    def test_off_without_the_actor_map_nothing_changes(self):
        code, report, out = self.go(actor_map=None)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        self.assertEqual(self.actor_of(rows, 14), self.pos["PC"])
        self.assertFalse([l for l in report if "THE SYSTEM's ACTS" in l])


class T2TheOperationsAreReadFromTheLaw(Base):
    """A typed list would give the same set whatever the law says. These tests change the law and the set follows."""

    def test_a_law_that_names_another_operation_gives_another_set(self):
        pk = law_pack(lambda t: t + " Also OTHER-OP.")
        code, report, out = self.go(pk=pk)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        self.assertEqual(self.actor_of(rows, 18), self.pos["SYSTEM"])
        self.assertEqual(self.actor_of(rows, 14), self.pos["SYSTEM"])

    def test_a_law_that_names_no_operation_gives_none(self):
        pk = law_pack(lambda t: t.replace("CREATE-VIEW", "the view write"))
        code, report, out = self.go(pk=pk)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        self.assertEqual(self.actor_of(rows, 14), self.pos["owner"])
        self.assertEqual(self.actor_of(rows, 15), self.pos["owner"])

    def test_the_set_is_read_by_the_function_from_the_pack_and_the_copy(self):
        ops = OR.read_system_only_ops(REAL_PACK, self.cand)
        self.assertEqual(sorted(ops.values()), ["CREATE-VIEW"])
        self.assertEqual(list(ops), [self.pos["CREATE-VIEW"]])
        ops2 = OR.read_system_only_ops(law_pack(lambda t: t + " Also OTHER-OP."), self.cand)
        self.assertEqual(sorted(ops2.values()), ["CREATE-VIEW", "OTHER-OP"])

    def test_a_name_in_the_law_that_no_row_carries_as_its_operation_gives_nothing(self):
        ops = OR.read_system_only_ops(law_pack(lambda t: t + " Also NO-SUCH-OP."), self.cand)
        self.assertEqual(sorted(ops.values()), ["CREATE-VIEW"])

    def test_a_pack_with_no_such_law_is_refused_by_name(self):
        code, report, out = self.go(pk=law_pack(drop=True))
        self.assertEqual(code, 2)
        self.assertIn("system-law-unreadable", report[0])
        with self.assertRaises(OR.Refused) as cm:
            OR.law_text(law_pack(drop=True))
        self.assertEqual(cm.exception.name, "system-law-unreadable")

    def test_a_law_that_gives_no_power_to_the_system_alone_is_refused_by_name(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.law_text(law_pack(lambda t: t.replace("ONLY", "also").replace("SYSTEM", "someone")))
        self.assertEqual(cm.exception.name, "system-law-unreadable")

    def test_an_unreadable_pack_is_refused_by_name(self):
        code, report, out = self.go(pack_path=os.path.join(self.tmp, "no-such-pack.json"))
        self.assertEqual(code, 2)
        self.assertIn("system-law-unreadable", report[0] if code == 2 else "")


class T3TheRealLaw(unittest.TestCase):
    """The probes of the A0 census, as tests: the law of the real pack and what it names."""

    def test_the_real_law_is_found_and_gives_a_power_to_the_system_alone(self):
        txt = OR.law_text(REAL_PACK)
        self.assertIn("SYSTEM", txt)
        self.assertIn("ONLY", txt)
        self.assertIn("CREATE-VIEW", txt)

    def test_the_only_operation_the_real_pack_carries_that_the_law_names_is_create_view(self):
        named = set(OR.OP_TOKEN_RE.findall(OR.law_text(REAL_PACK)))
        acts = {rec["action"] for st in REAL_PACK["steps"] for rec in st["records"]}
        opnames = {rec["payload"].get("name") for st in REAL_PACK["steps"] for rec in st["records"]
                   if rec["action"] == "CREATE-OP" and isinstance(rec.get("payload"), dict)}
        self.assertEqual(named & (acts | opnames), {"CREATE-VIEW"})

    def test_every_view_definition_the_pack_writes_is_an_operation_the_law_names(self):
        """The law's own words: a view_definition write is the SYSTEM's alone. The pack's records of that kind are all of one operation, and the reading names it."""
        named = set(OR.OP_TOKEN_RE.findall(OR.law_text(REAL_PACK)))
        kinds = {rec["action"] for st in REAL_PACK["steps"] for rec in st["records"]
                 if isinstance(rec.get("payload"), dict) and rec["payload"].get("kind") == "view_definition"}
        self.assertTrue(kinds)
        self.assertTrue(kinds <= named, kinds - named)


class T4ThePlants(Base):
    """A2: each check is shown to fail."""

    def setUp(self):
        Base.setUp(self)
        self.code, self.report, self.out = self.go(z_actors=["ALL"], cite_map=True)
        self.assertEqual(self.code, 0, "\n".join(self.report))
        self.orig = OR.read_candidate(self.inp)
        self.born = OR.births(self.orig)
        self.final = self.cand_final()
        self.ops = OR.read_system_only_ops(REAL_PACK, self.orig)
        self.sysact = (self.ops, self.pos["SYSTEM"])
        self.zs = sorted({self.orig.heads[k][0] for k in range(CUT)})
        self.seal = self.pos["event-store"]

    def cand_final(self):
        """The candidate after the maps and the system step, before the oath row: the copy less its oath row, its ids read back through the map."""
        cp = OR.read_candidate(self.out)
        keep = [k for k in range(cp.n) if k != CUT]
        idmap = {r[0]: r[1] for r in self.tsv(self.out, "MAP.tsv")}
        inv = {n: o for o, n in idmap.items()}
        back = lambda piece: ";".join(OR.ID_RE.sub(lambda m: inv.get(m.group(0), m.group(0)), x) for x in piece.split(";"))
        return OR.Cand([[back(x) for x in cp.heads[k][:5]] + cp.heads[k][5:] for k in keep], [cp.slots[k] for k in keep], dict(self.orig.names))

    def maps_check(self, final, sysact):
        return OR.check_maps(self.orig, final, self.pos["PC"], self.pos["owner"], self.zs, self.seal, CUT, True, (), None, sysact)

    def test_the_honest_candidate_passes(self):
        ok, pr = self.maps_check(self.final, self.sysact)
        self.assertTrue(ok, pr)

    def test_plant_a_view_row_left_the_owners_is_red(self):
        heads = [list(p) for p in self.final.heads]
        heads[SYS_ROWS[0] - 1][0] = self.pos["owner"]
        ok, pr = self.maps_check(OR.Cand(heads, self.final.slots, self.final.names), self.sysact)
        self.assertFalse(ok)
        self.assertIn("line %d" % SYS_ROWS[0], pr[0])

    def test_plant_a_row_of_another_operation_mapped_to_the_system_is_red(self):
        heads = [list(p) for p in self.final.heads]
        heads[17][0] = self.pos["SYSTEM"]          # input line 18, OTHER-OP
        ok, pr = self.maps_check(OR.Cand(heads, self.final.slots, self.final.names), self.sysact)
        self.assertFalse(ok)
        self.assertIn("line 18", pr[0])

    def test_plant_a_view_row_of_another_actor_mapped_to_the_system_is_red(self):
        heads = [list(p) for p in self.final.heads]
        heads[16][0] = self.pos["SYSTEM"]          # input line 17, the human's row
        ok, pr = self.maps_check(OR.Cand(heads, self.final.slots, self.final.names), self.sysact)
        self.assertFalse(ok)

    def test_plant_a_view_row_before_the_cut_mapped_to_the_system_is_red(self):
        heads = [list(p) for p in self.final.heads]
        heads[CUT - 1][0] = self.pos["SYSTEM"]
        ok, pr = self.maps_check(OR.Cand(heads, self.final.slots, self.final.names), self.sysact)
        self.assertFalse(ok)

    def test_plant_a_typed_list_of_operations_is_red(self):
        typed = dict(self.ops)
        ok, pr = OR.check_system_ops(typed, law_pack(lambda t: t + " Also OTHER-OP."), self.orig)
        self.assertFalse(ok)
        self.assertIn("OTHER-OP", pr[0])
        ok, pr = OR.check_system_ops(typed, law_pack(lambda t: t.replace("CREATE-VIEW", "the view write")), self.orig)
        self.assertFalse(ok)
        ok, pr = OR.check_system_ops(typed, REAL_PACK, self.orig)
        self.assertTrue(ok, pr)

    def test_the_plain_actor_map_check_is_red_on_the_same_plants(self):
        orig, old, new = self.orig, self.pos["PC"], self.pos["owner"]
        mapped, changed = OR.apply_actor_map(orig, old, new)
        done, idx = OR.apply_system_acts(mapped, self.ops, new, self.pos["SYSTEM"], CUT)
        self.assertEqual([k + 1 for k in idx], list(SYS_ROWS))
        ok, pr = OR.check_actor_map(orig, done, old, new, changed, self.sysact, CUT)
        self.assertTrue(ok, pr)
        ok, pr = OR.check_actor_map(orig, mapped, old, new, changed, self.sysact, CUT)          # the system step not applied: the view rows left the owner's
        self.assertFalse(ok)
        heads = [list(p) for p in done.heads]
        heads[17][0] = self.pos["SYSTEM"]
        ok, pr = OR.check_actor_map(orig, OR.Cand(heads, done.slots, done.names), old, new, changed, self.sysact, CUT)
        self.assertFalse(ok)

    def test_the_run_with_plants_shows_the_three_plants_red(self):
        code, report, out = self.go(z_actors=["ALL"], cite_map=True, do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        p = {l.split(" ")[1]: l for l in report if l.startswith("PLANT 1")}
        for k in ("10", "11", "12"):
            self.assertIn("RED as it must be", p[k], p.get(k))


class T5ATypedListMutantIsCaught(Base):
    """A mutant of the tool's own source that types the list: it gives the real law's answer and a wrong one for a law that names another operation. The tests above (T2) fail on it."""

    def mutant(self):
        old = "    named = set(OP_TOKEN_RE.findall(law_text(pack)))\n"
        self.assertIn(old, OR_SRC)
        src = OR_SRC.replace(old, "    law_text(pack)\n    named = {\"CREATE-VIEW\"}\n")
        return load("awigos_pg4_mutant_typed", OR_PATH, src)

    def test_the_mutant_agrees_on_the_real_law_and_differs_on_another(self):
        M = self.mutant()
        self.assertEqual(M.read_system_only_ops(REAL_PACK, self.cand), OR.read_system_only_ops(REAL_PACK, self.cand))
        pk = law_pack(lambda t: t + " Also OTHER-OP.")
        self.assertNotEqual(M.read_system_only_ops(pk, self.cand), OR.read_system_only_ops(pk, self.cand))

    def test_the_mutants_run_on_another_law_leaves_the_other_operations_row_the_owners(self):
        M = self.mutant()
        pk = law_pack(lambda t: t + " Also OTHER-OP.")
        code, report, out = self.go(tool=M, pk=pk)
        rows = self.rows(out)
        self.assertEqual(self.actor_of(rows, 18), self.pos["owner"])          # the real tool gives SYSTEM here (T2)
        code2, report2, out2 = self.go(pk=pk)
        self.assertEqual(self.actor_of(self.rows(out2), 18), self.pos["SYSTEM"])


class T6TheMapStaysDefaultOff(Base):
    def test_a_run_without_the_actor_map_does_not_read_the_pack_for_the_law(self):
        code, report, out = self.go(actor_map=None, pack_path=os.path.join(self.tmp, "no-such-pack.json"), is_z=self.is_z)
        self.assertNotIn("system-law", "\n".join(report))


if __name__ == "__main__":
    unittest.main()
