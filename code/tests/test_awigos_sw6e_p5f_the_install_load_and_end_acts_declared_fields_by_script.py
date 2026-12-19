# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the fields of the three acts that start and end a program, read by script from the founding pack's own declarations: the install's two, the load's seven and the parent, the end's one, each with its pack record and the digest of that record).
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P5F - THE DECLARED FIELDS OF THE INSTALL, LOAD AND END ACTS, BY SCRIPT FROM THE FOUNDING PACK (PART 5, SITTING 2, A0; mtr's order, board :13607; design/89 section 12 (3), (4); the architect's rows owed, plan marked line [A2]).

The first step of the sitting reads, for each of the three acts, the fields that the pack itself declares, and for each field its pack record (path in the pack) and the sha256 of that record (design/89's own method: the record as sorted-key JSON, no ASCII escape). A field that the pack does not declare is
NAMED, never typed: the reading returns it in `undeclared`. `python3 tests/<this file> --tsv` prints the table.

  INSTALL   no record of its own: its two fields (declaration_fields) and its row kind (declaration_row_kind) stand inside the LOAD act's record
  LOAD      the record whose payload names the act LOAD: row_fields (required), optional_fields (optional)
  END       the record whose payload names the act END: row_fields (required)
  what a record would declare to make an act's input a row of the copy (`params`, `payload_from`, `payload_derive`, in the form of an operation's definition) is listed apart: absent from all three records today.

THE CHECKS: the reading equals the other text that names the same inputs, the operations side file's two rows for the load and end acts (its words 'taken from the old definition', each input required or optional): two independent texts of one law.
THE WORLD: the declared-input rows that the reading gives (one relationship row from the act to each input, the landing word payload, the optional input marked, an input name with no birth born first) are laid in RAM over the kept copy, and the ONE WRITER's SYSTEM entry (tools/constitution/one_writer.py write_system) writes the load act and the end act with their fields as rows;
an input that no row declares is refused by the writer by name. (The copy as it stands holds no declared input of the two acts: where it does, the world lays none of its own.) THE PLANTS (each is a change to a copy of the pack that the same
comparison must refuse): a field taken out of the load record; a field added to the end record; the record's digest of a changed record; a pack that holds no end record (the reading stops by name); a record that DOES declare `payload_from` (the reading says so, never 'undeclared').
The binding read for tests/suite_classes.py is the operations side file's path."""
import copy
import hashlib
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.dont_write_bytecode = True

sys.path.insert(0, REPO)
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SIDE_REL = "planning/method/AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv"
KIND = "incarnation_act_definition"
INSTALL, LOAD, END = "INSTALL", "LOAD", "END"
ACTS = (INSTALL, LOAD, END)
OPERATION_FORM = ("params", "payload_from", "payload_derive")          # what an operation's definition gives each input its landing by (T4's reading); an act kind defined as a row of law may carry none of them


class Undeclared(Exception):
    """the pack holds no record that declares the act: the reading stops by name, no field is made up"""


def record_sha(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def read_pack(path=PACK):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def act_records(doc):
    """-> {act word: (path in the pack, the record)} of the records whose payload kind is the act-kind definition: read by the payload's own key `act`"""
    found = {}
    for i, step in enumerate(doc["steps"]):
        for j, rec in enumerate(step["records"]):
            p = rec.get("payload") or {}
            if p.get("kind") == KIND and isinstance(p.get("act"), str):
                found.setdefault(p["act"], ("steps[%d].records[%d]" % (i, j), rec))
    return found


def declared(doc):
    """-> (rows, undeclared): rows [{act, field, requirement, source, record, record_sha}] in the pack's own order; undeclared [(act, what the pack does not declare)].
    LOAD and END: the record's row_fields are required, its optional_fields optional. INSTALL: the LOAD record's declaration_fields (required), the install having no record of its own unless one names the act INSTALL."""
    recs = act_records(doc)
    rows, undeclared = [], []

    def lay(act, path, rec, key, requirement):
        for n, f in enumerate((rec.get("payload") or {}).get(key) or []):
            rows.append({"act": act, "field": f, "requirement": requirement, "source": "%s[%d]" % (key, n), "record": path, "record_sha": record_sha(rec)})

    for act in (LOAD, END):
        if act not in recs:
            raise Undeclared("the pack holds no record whose payload names the act %s" % act)
    if INSTALL in recs:
        path, rec = recs[INSTALL]
        lay(INSTALL, path, rec, "row_fields", "required")
        lay(INSTALL, path, rec, "optional_fields", "optional")
    else:
        path, rec = recs[LOAD]
        if not (rec.get("payload") or {}).get("declaration_fields"):
            raise Undeclared("the pack's load record names no declaration_fields: the install's fields are not declared")
        lay(INSTALL, path, rec, "declaration_fields", "required")
        undeclared.append((INSTALL, "no record of its own: its row kind (%s) and its fields stand inside the %s record" % ((rec.get("payload") or {}).get("declaration_row_kind"), LOAD)))
    for act in (LOAD, END):
        path, rec = recs[act]
        lay(act, path, rec, "row_fields", "required")
        lay(act, path, rec, "optional_fields", "optional")
    for act in ACTS:
        path, rec = recs[INSTALL] if INSTALL in recs and act == INSTALL else (recs[LOAD] if act == INSTALL else recs[act])
        for k in OPERATION_FORM:
            if k not in (rec.get("payload") or {}):
                undeclared.append((act, "no %s: no landing and no value kind of its fields" % k))
    return rows, undeclared


def tsv(rows):
    head = "act\tfield\trequirement\tsource\tpack record\tsha256 of the record"
    return "\n".join([head] + ["\t".join((r["act"], r["field"], r["requirement"], r["source"], r["record"], r["record_sha"])) for r in rows])


# ---------------------------------------------------------------- the other text: the operations side file's rows for the load and end acts
def side_inputs(name, path=None):
    """-> [(input, required)] of the side file's row whose operation is `name`: the words after 'taken from the old definition:' up to '; its checks rows', each 'input (required)' or 'input (optional)'"""
    with open(path or os.path.join(REPO, *SIDE_REL.split("/")), encoding="utf-8") as fh:
        for line in fh:
            f = line.rstrip("\n").split("\t")
            if len(f) > 4 and f[1] == name:
                m = re.search(r"taken from the old definition: (.*?); its checks rows", f[4])
                if not m:
                    raise AssertionError("the side file's row of %s names no inputs" % name)
                return [(w.group(1), w.group(2) == "required") for w in re.finditer(r"([A-Za-z_]+) \((required|optional)\)", m.group(1))]
    raise AssertionError("the side file holds no row of %s" % name)


def of(rows, act):
    return [(r["field"], r["requirement"] == "required") for r in rows if r["act"] == act]


class TestDeclaredFields(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = read_pack()
        cls.rows, cls.undeclared = declared(cls.doc)

    def test_the_load_and_end_fields_equal_the_side_files_two_rows(self):
        self.assertEqual(of(self.rows, LOAD), side_inputs("INCARNATION-LOAD"))
        self.assertEqual(of(self.rows, END), side_inputs("INCARNATION-END"))

    def test_the_install_fields_are_the_load_records_declaration_fields(self):
        recs = act_records(self.doc)
        want = (recs[LOAD][1]["payload"]).get("declaration_fields")
        self.assertEqual([f for f, _r in of(self.rows, INSTALL)], want)
        self.assertTrue(all(r["record"] == recs[LOAD][0] for r in self.rows if r["act"] == INSTALL))

    def test_each_field_carries_its_pack_record_and_its_digest(self):
        recs = act_records(self.doc)
        for r in self.rows:
            path, rec = recs[LOAD] if r["act"] == INSTALL else recs[r["act"]]
            self.assertEqual((r["record"], r["record_sha"]), (path, record_sha(rec)))
            self.assertRegex(r["record_sha"], r"^[0-9a-f]+$")

    def test_what_the_pack_does_not_declare_is_named(self):
        said = set((a, w.split(":")[0]) for a, w in self.undeclared)
        for act in ACTS:
            for k in OPERATION_FORM:
                self.assertIn((act, "no " + k), said, "the reading names %s of %s as undeclared" % (k, act))

    # ------------------------------------------------------------ the plants: a change to a copy of the pack that the same comparison refuses
    def test_plant_a_field_taken_out_of_the_load_record(self):
        doc = copy.deepcopy(self.doc)
        path, rec = act_records(doc)[LOAD]
        rec["payload"]["row_fields"].pop(0)
        rows, _u = declared(doc)
        self.assertNotEqual(of(rows, LOAD), side_inputs("INCARNATION-LOAD"), "a load record with a field short must differ from the side file's text")

    def test_plant_a_field_added_to_the_end_record(self):
        doc = copy.deepcopy(self.doc)
        path, rec = act_records(doc)[END]
        rec["payload"]["row_fields"].append("invoker")
        rows, _u = declared(doc)
        self.assertNotEqual(of(rows, END), side_inputs("INCARNATION-END"))

    def test_plant_the_digest_of_a_changed_record_differs(self):
        doc = copy.deepcopy(self.doc)
        path, rec = act_records(doc)[END]
        rec["payload"]["row_fields"] = ["handle", "handle"]
        rows, _u = declared(doc)
        self.assertNotEqual([r["record_sha"] for r in rows if r["act"] == END], [r["record_sha"] for r in self.rows if r["act"] == END])

    def test_plant_a_pack_with_no_end_record_stops_by_name(self):
        doc = copy.deepcopy(self.doc)
        path, rec = act_records(doc)[END]
        rec["payload"]["act"] = "SHED"
        with self.assertRaises(Undeclared):
            declared(doc)

    def test_plant_a_record_that_declares_payload_from_is_read_as_declared(self):
        doc = copy.deepcopy(self.doc)
        path, rec = act_records(doc)[LOAD]
        rec["payload"]["payload_from"] = list(rec["payload"]["row_fields"])
        _rows, undeclared = declared(doc)
        self.assertNotIn((LOAD, "no payload_from: no landing and no value kind of its fields"), undeclared)
        self.assertIn((END, "no payload_from: no landing and no value kind of its fields"), undeclared)


# ---------------------------------------------------------------- the world: the rows by script, laid in RAM over the kept copy, asked of the one writer
OPERATION_OF = {LOAD: "INCARNATION-LOAD", END: "INCARNATION-END"}          # the names of the two acts as the copy's own region rows give them (RGN.operation.INCARNATION-LOAD)
LANDING = "payload"                                                         # the pack's own words: the row's payload carries the fields (the payload kind incarnation-load, incarnation-end)


def copy_dir():
    from tools.probe import stick_copy
    try:
        return stick_copy.copy_path()
    except Exception:
        return None


def world(folder, rows, lay=True):
    """-> (the decider's Record over the copy and the by-script rows, lines): the births of the input names that the copy does not hold, then one declare-input row for each field of the load and end acts (the optional ones marked as the copy marks one); lay False: the copy as it stands"""
    from tools.constitution import write_acts as wa, loop, one_writer as ow
    from tools.refound import line_form as lf
    rec = wa.load(folder)
    if not lay:
        return rec, list(rec.lines)
    table, lines = rec.table, list(rec.lines)
    want = [(OPERATION_OF[r["act"]], r["field"], r["requirement"] == "required") for r in rows if r["act"] in OPERATION_OF and rec.input_rows.get(OPERATION_OF[r["act"]]) is None]
    names = list(dict.fromkeys(f for _o, f, _r in want if f not in table.births))
    table = table.supplemented(dict((n, len(lines) + 1 + i) for i, n in enumerate(names)))
    stamp = [ow.clock()] * 3
    lines += ow.encode_rows([{"action": "CREATE-INFO", "object": n} for n in names], table, "event-store", stamp)
    drows = []
    for op, f, required in want:
        drows.append({"action": "CREATE-RELATIONSHIP", "object": op, "target": lf.Detailed(f, LANDING)})
        if not required:
            drows.append({"action": "CREATE-RELATIONSHIP", "object": op, "target": lf.Detailed(f, "%s-%s" % (table.id_of("optional"), table.id_of("yes")))})
    lines += ow.encode_rows(drows, table, "event-store", stamp)
    return loop.Record(lines, table, axis_ids=True), lines


def write(rec, op, obj, inputs):
    from tools.constitution import write_acts as wa, loop, one_writer as ow
    from tools.refound import lift
    w = ow.Writer(rec)
    told = {"actor": ow.SYSTEM, "operation": op, "object": obj, "target": obj, "rows": [], "line": len(rec.lines) + 1, "form": None}
    return w.write_system(told, wa.ask, inputs=inputs, chain=lift), w


class TestTheOneWriterWritesTheActsOnceTheirInputsAreDeclared(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = copy_dir()
        if cls.folder is None:
            raise unittest.SkipTest("no kept copy of this tree is made (the finder refuses by name): the world is not built")
        cls.rows = declared(read_pack())[0]
        cls.rec, cls.lines = world(cls.folder, cls.rows)
        cls.seal = "sha256:" + hashlib.sha256(b"seal").hexdigest()

    def values(self, act, **over):
        fields = [r["field"] for r in self.rows if r["act"] == act and r["requirement"] == "required"]
        known = {"class": "CAT.program", "seal": self.seal, "rule_set_digest": "sha256:" + hashlib.sha256(b"rules").hexdigest(), "openings": "system-facing", "view_digest": "sha256:" + hashlib.sha256(b"view").hexdigest(), "handle": "inc9", "invoker": "owner"}
        out = dict((f, known[f]) for f in fields)
        out.update(over)
        return out

    def test_the_load_act_is_written_with_every_declared_field_as_a_row(self):
        got, w = write(self.rec, OPERATION_OF[LOAD], "owner", self.values(LOAD))
        self.assertEqual(got.verdict["verdict"], "ALLOW", got.verdict)
        self.assertIsNone(got.refusal)
        said = set()
        for ln in got.made:
            row = __import__("tools.refound.line_form", fromlist=["x"]).decode_line(ln, w.rec.table)[0]
            act = row["action"]
            if hasattr(act, "extra"):
                said.add((w.rec.id_name(act.extra.split("-", 1)[0]) or "").split("#")[0])
        self.assertEqual(said, set(f for f, _r in of(self.rows, LOAD) if _r))

    def test_the_end_act_is_written_with_its_handle_as_a_row(self):
        got, _w = write(self.rec, OPERATION_OF[END], "owner", self.values(END))
        self.assertEqual(got.verdict["verdict"], "ALLOW", got.verdict)
        self.assertTrue(got.made)

    def test_a_field_that_no_row_declares_is_refused_by_the_writer(self):
        from tools.constitution import one_writer as ow
        with self.assertRaises(ow.WriteRefused) as ctx:
            write(self.rec, OPERATION_OF[END], "owner", dict(self.values(END), kind="program"))
        self.assertEqual(ctx.exception.check, "form:undeclared-input")

    def test_plant_a_world_with_one_declare_row_short_refuses_that_field(self):
        from tools.constitution import one_writer as ow
        if self.rec_has_rows_of_its_own():
            self.skipTest("the copy declares the inputs already: no world short of one row can be made by leaving a row out")
        short = [r for r in self.rows if not (r["act"] == LOAD and r["field"] == "seal")]
        rec, _l = world(self.folder, short)
        with self.assertRaises(ow.WriteRefused) as ctx:
            write(rec, OPERATION_OF[LOAD], "owner", self.values(LOAD))
        self.assertEqual(ctx.exception.check, "form:undeclared-input")

    def rec_has_rows_of_its_own(self):
        from tools.constitution import write_acts as wa
        return wa.load(self.folder).input_rows.get(OPERATION_OF[LOAD]) is not None


if __name__ == "__main__":
    if "--tsv" in sys.argv:
        print(tsv(declared(read_pack())[0]))
        sys.exit(0)
    unittest.main()
