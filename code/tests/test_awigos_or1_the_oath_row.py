# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only post-step that inserts ONE row, the oath row, at the cut between the creator's rows and the writer's in a reordered copy of a candidate, renumbers every later id by one map
# and changes no other byte of a row; every check is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-OR1: tests/test_awigos_or1_the_oath_row.py - tools/refound/oath_row.py (the end seal: the creator's one act, carrying the hash of the whole creator's block).

Crafted candidates are written by the helper below: a script of rows in NAMES, the id of a name the position of the row that first has it as object (the candidate's rule), the names file, the blobs folder and the ORDER.txt that states the cut.
Every check has a base copy that passes and a plant that is refused by name: a check that cannot refuse is not a check.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import tempfile
import unicodedata
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OR_PATH = os.path.join(REPO, "tools", "refound", "oath_row.py")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


OR = load("awigos_test_oath_row", OR_PATH)
LF = OR.LF
T = "1A72Ui0000000"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")


def seal_payload():
    """The start seal's payload as the real pack writes it (the hash scheme with its known answer), as the compact JSON bytes a blob file holds."""
    with open(PACK_PATH, encoding="utf-8") as fh:
        pack = json.load(fh)
    for st in pack["steps"]:
        for r in st["records"]:
            if r.get("action") == "FOUND-STORE" and r.get("object") == "event-store":
                return json.dumps(r["payload"], separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    raise AssertionError("the pack holds no sealing row")


SEAL_BYTES = seal_payload()
SEAL_HASH = hashlib.sha256(SEAL_BYTES).hexdigest()


def indep_encode(v):
    """THE INDEPENDENT RECOMPUTATION: the pack's own text of the scheme, written again here and sharing no line with src/awigos/kernel/canonical.py: null n; true b1, false b0; integer i<decimal>;; float f<repr>;; string s<byte length>:<NFC UTF-8>; bytes y<len>:<raw>; list l<count>:<items>; mapping d<count>:<pairs ordered by the key's encoded bytes>."""
    if v is None:
        return b"n"
    if v is True:
        return b"b1"
    if v is False:
        return b"b0"
    if isinstance(v, int):
        return b"i%d;" % v
    if isinstance(v, float):
        return b"f" + repr(0.0 if v == 0.0 else v).encode() + b";"
    if isinstance(v, str):
        raw = unicodedata.normalize("NFC", v).encode("utf-8")
        return b"s%d:" % len(raw) + raw
    if isinstance(v, (list, tuple)):
        return b"l%d:" % len(v) + b"".join(indep_encode(x) for x in v)
    if isinstance(v, dict):
        pairs = sorted((indep_encode(k), indep_encode(x)) for k, x in v.items())
        return b"d%d:" % len(pairs) + b"".join(a + b for a, b in pairs)
    raise AssertionError(type(v))


def indep_hash(v):
    return "sha256:" + hashlib.sha256(indep_encode(v)).hexdigest()

# the script of the crafted candidate: (actor, action, object, target, cite). Positions are 1-based.
BASE = [
    ("PC", "CREATE-INFO", "PC", "_", "_"),                       # 1  the founder
    ("PC", "CREATE-INFO", "CREATE-INFO", "_", "_"),              # 2  the operation of a creator's assertion
    ("PC", "CREATE-INFO", "event-store", "_", "_"),              # 3  the sealing row's thing
    ("PC", "CREATE-INFO", "SYSTEM", "_", "event-store"),         # 4  the body
    ("PC", "CREATE-INFO", "record", "_", "event-store"),         # 5  the record R
    ("PC", "CREATE-INFO", "RULE-A", "_", "event-store"),         # 6  a rule (decided in z for the crafted copy)
    ("PC", "CREATE-INFO", "Z1", "record", "event-store"),        # 7  the last z row (the cut stands after it)
    ("PC", "CREATE-INFO", "Y1", "Z1", "RULE-A"),                 # 8  the first y row: a thing born after the cut
    ("PC", "CREATE-INFO", "Y2", "Y1", "RULE-A"),                 # 9  uses Y1 (born after the cut): the id moves
    ("PC", "CREATE-INFO", "Y3", "Y2;Y1", "RULE-A"),              # 10 uses both, in a list piece
]
CUT = 7
ORDER = ("THE ORDER\nrows in 10\n\nTHE CUT: after new line %d (the last z row) and before new line %d (the first y row). "
         "no oath row in the input (this tool births none; the oath row's birth is its own row-birth unit, OR1).\n" % (CUT, CUT + 1))
IS_Z = [True] * CUT + [False] * (len(BASE) - CUT)


def craft(script=BASE, cut=CUT, order=None, payload_at=None):
    """-> (names {id: name}, lines [text], order text). The id of a name is the position of the first row whose object is it."""
    pos = {}
    for k, r in enumerate(script, 1):
        pos.setdefault(r[2].partition(":")[0], k)
    names = {LF.id_text(p): n for n, p in pos.items()}
    ident = lambda piece: ";".join(LF.id_text(pos[x.partition(":")[0]]) + (":" + LF.id_text(pos[x.partition(":")[2]]) if ":" in x else "") if x != "_" else "_" for x in piece.split(";"))
    lines = []
    for k, r in enumerate(script, 1):
        row = " ".join([ident(r[0]), ident(r[1]), ident(r[2]), ident(r[3]), ident(r[4]), T, T, T])
        if r[2] == "event-store":
            row += "\tsha256:" + SEAL_HASH                       # the start seal carries the hash scheme in its payload
        elif payload_at == k:
            row += "\tsha256:" + "0" * 64
        lines.append(row + "\n")
    return names, lines, (ORDER if order is None else order)


def write(d, names, lines, order, seal_bytes=None):
    os.makedirs(os.path.join(d, "blobs"), exist_ok=True)
    sb = SEAL_BYTES if seal_bytes is None else seal_bytes
    with open(os.path.join(d, "blobs", SEAL_HASH), "wb") as fh:
        fh.write(sb)
    with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.writelines(lines)
    with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        for i, nm in sorted(names.items(), key=lambda kv: LF.parse_id(kv[0])):
            fh.write("%s\t%s\n" % (i, nm))
    with open(os.path.join(d, "ORDER.txt"), "w", encoding="utf-8") as fh:
        fh.write(order)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="or1test")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.inp = os.path.join(self.tmp, "in")
        names, lines, order = craft()
        write(self.inp, names, lines, order)
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)
        self.canon = OR.load_canonical()
        self.h = OR.block_hash(OR.block_lines(self.cand, CUT), self.canon)

    def spec(self, **kw):
        return OR.read_spec(self.cand, self.born, CUT, **kw)

    def built(self, at=CUT, **kw):
        S = self.spec(**kw)
        idmap = OR.make_map(self.cand, self.born, at)
        lines, named, oid = OR.build_copy(self.cand, S, at, idmap, self.h)
        return S, idmap, lines, named, oid

    def run_tool(self, out=None, **kw):
        out = out or os.path.join(self.tmp, "out")
        quiet = []
        kw.setdefault("is_z", IS_Z)
        code, report = OR.run(self.inp, out, say=quiet.append, **kw)
        return code, report, out


class T1TheOneRow(Base):
    def test_the_base_run_is_green_and_inserts_exactly_one_row(self):
        code, report, out = self.run_tool(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            rows = fh.read().split("\n")[:-1]
        self.assertEqual(len(rows), len(BASE) + 1)

    def test_the_oath_row_is_at_the_cut_with_the_creator_the_hash_the_body_and_the_cite(self):
        S, idmap, lines, named, oid = self.built()
        self.assertEqual(oid, LF.id_text(CUT + 1))
        p = lines[CUT].rstrip("\n").split(" ")
        pos = {n: i for i, n in self.cand.names.items()}
        self.assertEqual(p, [pos["PC"], pos["CREATE-INFO"], oid + ":" + self.h, pos["SYSTEM"], pos["event-store"], T, T, T])
        self.assertEqual(len(p), 8)
        self.assertNotIn("\t", lines[CUT])

    def test_the_office_is_a_new_name_born_by_the_oath_row(self):
        S, idmap, lines, named, oid = self.built()
        self.assertIn((oid, "recording-office"), named)
        self.assertEqual(len(named), len(self.cand.names) + 1)
        ok, pr = OR.check_births(lines)
        self.assertTrue(ok, pr)

    def test_check_one_row_passes_on_the_base(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertTrue(ok, pr)

    def test_the_times_are_those_of_the_row_before_the_cut(self):
        names, lines, order = craft()
        lines[CUT - 1] = lines[CUT - 1].replace(T, "1A72Ui0000001", 1)
        write(self.inp, names, lines, order)
        self.cand = OR.read_candidate(self.inp)
        S = OR.read_spec(self.cand, OR.births(self.cand), CUT)
        self.assertEqual(list(S.times), ["1A72Ui0000001", T, T])

    def test_plant_actor_not_the_creator_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT].split(" ")
        p[0] = S.body
        lines[CUT] = " ".join(p)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("not the creator", pr[0])

    def test_plant_cite_not_the_sealing_form_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT].split(" ")
        p[4] = "_"
        lines[CUT] = " ".join(p)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("sealing row's form", " ".join(pr))

    def test_plant_target_not_the_body_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT].split(" ")
        p[3] = "_"
        lines[CUT] = " ".join(p)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("not the body", " ".join(pr))

    def test_plant_a_wrong_hash_detail_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT].split(" ")
        p[2] = oid + ":sha256:" + "0" * 64
        lines[CUT] = " ".join(p)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("not the block's hash", " ".join(pr))

    def test_plant_no_hash_detail_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT].split(" ")
        p[2] = oid
        lines[CUT] = " ".join(p)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("not the block's hash", " ".join(pr))

    def test_plant_a_payload_on_the_oath_row_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        lines[CUT] = lines[CUT].rstrip("\n") + "\tsha256:" + "0" * 64 + "\n"
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("payload", " ".join(pr))

    def test_plant_1_the_oath_row_one_row_early_is_refused_by_the_position_check(self):
        S, idmap, lines, named, oid = self.built(at=CUT - 1)
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("not at the cut", " ".join(pr))
        ok, pr = OR.check_cut(IS_Z, CUT - 1)
        self.assertFalse(ok)
        self.assertIn("z row at input line %d stands after the oath row" % CUT, pr[0])

    def test_plant_1_late_the_oath_row_one_row_late_is_refused(self):
        ok, pr = OR.check_cut(IS_Z, CUT + 1)
        self.assertFalse(ok)
        self.assertIn("y row at input line %d stands before the oath row" % (CUT + 1), pr[0])

    def test_plant_a_second_oath_row_is_refused_by_name(self):
        S, idmap, lines, named, oid = self.built()
        names2 = dict(named)
        out2 = os.path.join(self.tmp, "second")
        write(out2, names2, lines, ORDER.replace("after new line 7", "after new line 8").replace("before new line 8", "before new line 9"))
        cand2 = OR.read_candidate(out2)
        with self.assertRaises(OR.Refused) as cm:
            OR.read_spec(cand2, OR.births(cand2), CUT + 1)
        self.assertEqual(cm.exception.name, "oath-row-stands-already")

    def test_two_rows_of_the_oath_thing_are_refused_by_check_one_row(self):
        S, idmap, lines, named, oid = self.built()
        lines.insert(CUT + 1, lines[CUT])
        ok, pr = OR.check_one_row(lines, named, S, oid, CUT, self.h)
        self.assertFalse(ok)
        self.assertIn("2 rows have the oath thing", pr[0])

    def test_the_second_run_over_the_output_is_refused_end_to_end(self):
        code, report, out = self.run_tool()
        self.assertEqual(code, 0)
        shutil.copy(os.path.join(self.inp, "ORDER.txt"), os.path.join(out, "ORDER.txt"))
        with open(os.path.join(out, "ORDER.txt"), "w", encoding="utf-8") as fh:
            fh.write(ORDER.replace("after new line 7", "after new line 8").replace("before new line 8", "before new line 9"))
        code2, report2 = OR.run(out, os.path.join(self.tmp, "out2"), say=lambda s: None, is_z=[True] * 8 + [False] * 3)
        self.assertEqual(code2, 2)
        self.assertIn("oath-row-stands-already", report2[0])


class T2TheMap(Base):
    def test_ids_born_at_or_after_the_cut_move_by_one_and_earlier_ones_stay(self):
        S, idmap, lines, named, oid = self.built()
        for i, b in self.born.items():
            self.assertEqual(idmap[i], LF.id_text(b + 1 + (1 if b >= CUT else 0)))
        self.assertEqual(sum(1 for o, n in idmap.items() if o != n), 3)

    def test_the_copy_equals_the_input_under_the_inverse_of_the_map(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_same_rows(self.cand, lines, named, idmap, oid, CUT)
        self.assertTrue(ok, pr)

    def test_a_later_row_that_uses_a_moved_id_follows_the_map(self):
        S, idmap, lines, named, oid = self.built()
        pos = {n: i for i, n in self.cand.names.items()}
        y3 = lines[CUT + 3].split(" ")
        self.assertEqual(y3[3], idmap[pos["Y2"]] + ";" + idmap[pos["Y1"]])
        self.assertNotEqual(idmap[pos["Y1"]], pos["Y1"])

    def test_the_rows_before_the_cut_are_byte_for_byte_the_inputs(self):
        S, idmap, lines, named, oid = self.built()
        for k in range(CUT):
            self.assertEqual(lines[k].rstrip("\n"), " ".join(self.cand.heads[k]) + ("\t" + self.cand.slots[k] if self.cand.slots[k] is not None else ""))

    def test_plant_3_one_reference_left_un_remapped_is_refused(self):
        S = self.spec()
        idmap = OR.make_map(self.cand, self.born, CUT)
        lines, named, oid = OR.build_copy(self.cand, S, CUT, idmap, self.h, skip_remap=(CUT + 1, 3))
        ok, pr = OR.check_same_rows(self.cand, lines, named, idmap, oid, CUT)
        self.assertFalse(ok)
        self.assertIn("is no id of the map", pr[0])

    def test_plants_function_names_all_four_red(self):
        S = self.spec()
        idmap = OR.make_map(self.cand, self.born, CUT)
        res = OR.plants(self.cand, S, CUT, idmap, IS_Z, ORDER, self.h, self.canon)
        self.assertEqual(len(res), 4)
        for name, red, how in res:
            self.assertTrue(red, "%s: %s" % (name, how))

    def test_a_row_changed_in_the_copy_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT + 2].split(" ")
        p[1] = p[0]
        lines[CUT + 2] = " ".join(p)
        ok, pr = OR.check_same_rows(self.cand, lines, named, idmap, oid, CUT)
        self.assertFalse(ok)

    def test_a_payload_slot_changed_in_the_copy_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        lines[0] = lines[0].rstrip("\n") + "\tsha256:" + "1" * 64 + "\n"
        ok, pr = OR.check_same_rows(self.cand, lines, named, idmap, oid, CUT)
        self.assertFalse(ok)
        self.assertIn("payload slot", " ".join(pr))

    def test_a_missing_name_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_same_rows(self.cand, lines, named[:-2] + [named[-1]], idmap, oid, CUT)
        self.assertFalse(ok)
        self.assertIn("names table", " ".join(pr))

    def test_a_row_count_that_is_not_plus_one_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_same_rows(self.cand, lines + [lines[-1]], named, idmap, oid, CUT)
        self.assertFalse(ok)
        self.assertIn("rows in plus one", pr[0])

    def test_a_map_that_is_not_injective_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        keys = sorted(idmap)
        idmap[keys[0]] = idmap[keys[1]]
        with self.assertRaises(OR.Refused) as cm:
            OR.invert(idmap)
        self.assertEqual(cm.exception.name, "map-not-injective")

    def test_a_birth_id_that_is_not_its_position_is_refused(self):
        names, lines, order = craft()
        p = lines[2].split(" ")
        p[2] = LF.id_text(9)
        lines[2] = " ".join(p)
        write(self.inp, names, lines, order)
        cand = OR.read_candidate(self.inp)
        with self.assertRaises(OR.Refused) as cm:
            OR.make_map(cand, OR.births(cand), CUT)
        self.assertEqual(cm.exception.name, "birth-id-not-position")

    def test_birth_ids_check_refuses_a_birth_that_says_another_position(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT + 1].split(" ")
        p[2] = LF.id_text(CUT + 5)
        lines[CUT + 1] = " ".join(p)
        ok, pr = OR.check_births(lines)
        self.assertFalse(ok)

    def test_the_map_file_holds_every_id_and_the_one_new_id(self):
        code, report, out = self.run_tool()
        with open(os.path.join(out, "MAP.tsv"), encoding="utf-8") as fh:
            rows = [l.split("\t") for l in fh.read().split("\n")[1:] if l]
        self.assertEqual(len(rows), len(self.cand.names) + 1)
        new = [r for r in rows if r[0] == "-"]
        self.assertEqual(len(new), 1)
        self.assertEqual(new[0][1:], [LF.id_text(CUT + 1), "recording-office", "-", str(CUT + 1)])
        self.assertEqual([int(r[4]) for r in rows], sorted(int(r[4]) for r in rows))

    def test_the_names_file_is_in_line_order_with_the_office_in_place(self):
        code, report, out = self.run_tool()
        with open(os.path.join(out, "candidate-names.tsv"), encoding="utf-8") as fh:
            ids = [l.split("\t")[0] for l in fh.read().split("\n") if l]
        pos = [LF.parse_id(i) for i in ids]
        self.assertEqual(pos, sorted(pos))
        self.assertIn(LF.id_text(CUT + 1), ids)


class T3TheCutRead(Base):
    def test_check_cut_passes_on_the_base_reading(self):
        ok, pr = OR.check_cut(IS_Z, CUT)
        self.assertTrue(ok, pr)

    def test_a_reading_that_disagrees_with_the_cut_is_refused_by_name(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.agree_cut([True] * (CUT - 1) + [False] * (len(BASE) - CUT + 1), CUT)
        self.assertEqual(cm.exception.name, "zy-disagree")

    def test_run_refuses_when_the_reading_disagrees_with_the_cut(self):
        code, report, out = self.run_tool(is_z=[True] * (CUT + 1) + [False] * (len(BASE) - CUT - 1))
        self.assertEqual(code, 2)
        self.assertIn("zy-disagree", report[0])

    def test_run_refuses_when_the_reading_has_the_wrong_row_count(self):
        code, report, out = self.run_tool(is_z=[True] * CUT)
        self.assertEqual(code, 2)
        self.assertIn("zy-unreadable", report[0])

    def test_the_independent_reading_that_cannot_run_is_refused_by_name(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.zy_reading(self.inp, self.cand, CUT, pack_path=os.path.join(self.tmp, "no-such-pack.json"))
        self.assertEqual(cm.exception.name, "zy-unreadable")

    def test_a_writer_row_that_cites_the_sealing_form_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT + 1].split(" ")
        p[4] = S.seal
        lines[CUT + 1] = " ".join(p)
        ok, pr = OR.check_writer_rows(lines, CUT, S)
        self.assertFalse(ok)
        self.assertIn("sealing form", pr[0])

    def test_a_writer_row_that_cites_no_rule_is_refused(self):
        S, idmap, lines, named, oid = self.built()
        p = lines[CUT + 2].split(" ")
        p[4] = "_"
        lines[CUT + 2] = " ".join(p)
        ok, pr = OR.check_writer_rows(lines, CUT, S)
        self.assertFalse(ok)
        self.assertIn("no rule", pr[0])

    def test_writer_rows_pass_on_the_base(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_writer_rows(lines, CUT, S)
        self.assertTrue(ok, pr)

    def test_the_cut_is_read_from_order_txt_never_a_literal(self):
        for n in (3, 5, 9):
            self.assertEqual(OR.read_cut(ORDER.replace("after new line 7", "after new line %d" % n).replace("before new line 8", "before new line %d" % (n + 1))), n)

    def test_an_order_without_the_cut_is_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.read_cut("THE ORDER\nno cut here\n")
        self.assertEqual(cm.exception.name, "cut-unreadable")

    def test_an_order_that_says_an_oath_row_stands_is_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.read_cut(ORDER.replace("no oath row in the input", "an oath row stands"))
        self.assertEqual(cm.exception.name, "cut-unreadable")

    def test_two_lines_that_are_not_next_to_each_other_are_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.read_cut(ORDER.replace("before new line 8", "before new line 9"))
        self.assertEqual(cm.exception.name, "cut-unreadable")

    def test_a_cut_beyond_the_rows_is_refused_end_to_end(self):
        names, lines, order = craft()
        write(self.inp, names, lines, ORDER.replace("after new line 7", "after new line 40").replace("before new line 8", "before new line 41"))
        code, report, out = self.run_tool()
        self.assertEqual(code, 2)
        self.assertIn("cut-unreadable", report[0])


class T4TheNames(Base):
    def test_a_missing_body_is_refused_by_name(self):
        with self.assertRaises(OR.Refused) as cm:
            self.spec(body="NO-SUCH-BODY")
        self.assertEqual(cm.exception.name, "name-unresolved")

    def test_an_ambiguous_name_is_refused_by_name(self):
        names, lines, order = craft()
        names[LF.id_text(5)] = "SYSTEM"
        write(self.inp, names, lines, order)
        cand = OR.read_candidate(self.inp)
        with self.assertRaises(OR.Refused) as cm:
            OR.read_spec(cand, OR.births(cand), CUT)
        self.assertEqual(cm.exception.name, "name-ambiguous")

    def test_a_name_born_after_the_cut_is_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            self.spec(body="Y1")
        self.assertEqual(cm.exception.name, "name-unborn")

    def test_a_name_with_no_birth_row_is_refused(self):
        names, lines, order = craft()
        names["z.9Z"] = "GHOST"
        write(self.inp, names, lines, order)
        cand = OR.read_candidate(self.inp)
        with self.assertRaises(OR.Refused) as cm:
            OR.read_spec(cand, OR.births(cand), CUT, body="GHOST")
        self.assertEqual(cm.exception.name, "name-unborn")

    def test_a_twelve_piece_row_is_refused_by_name(self):
        names, lines, order = craft()
        lines[1] = lines[1].rstrip("\n") + " " + " ".join(["0"] * 4) + "\n"
        write(self.inp, names, lines, order)
        with self.assertRaises(OR.Refused) as cm:
            OR.read_candidate(self.inp)
        self.assertEqual(cm.exception.name, "form-not-8-pieces")

    def test_another_operation_and_office_name_change_no_code(self):
        S, idmap, lines, named, oid = self.built(op="PC", office="writer-office")
        self.assertIn((oid, "writer-office"), named)
        pos = {n: i for i, n in self.cand.names.items()}
        self.assertEqual(lines[CUT].split(" ")[1], pos["PC"])


class T5TheChecker(unittest.TestCase):
    def test_equal_refusals_moved_by_the_cut_are_green(self):
        a = [(3, "c5cite", "X", "r"), (9, "c4", "Y", "r")]
        b = [(3, "c5cite", "X", "r"), (10, "c4", "Y", "r")]
        ok, pr, cells, diff = OR.compare_checker(a, b, {}, {}, 7)
        self.assertTrue(ok, pr)

    def test_a_refusal_over_the_copy_only_is_red(self):
        ok, pr, cells, diff = OR.compare_checker([], [(12, "c3", "Z", "late")], {}, {}, 7)
        self.assertFalse(ok)
        self.assertIn("refused over the copy, not over the input", pr[0])

    def test_a_refusal_over_the_input_only_is_red(self):
        ok, pr, cells, diff = OR.compare_checker([(12, "c3", "Z", "late")], [], {}, {}, 7)
        self.assertFalse(ok)
        self.assertIn("refused over the input, not over the copy", pr[0])

    def test_the_oath_row_refused_is_red(self):
        ok, pr, cells, diff = OR.compare_checker([], [(8, "c2", "recording-office", "no op")], {}, {}, 7)
        self.assertFalse(ok)
        self.assertIn("the oath row (line 8) is refused", " ".join(pr))

    def test_cells_that_differ_under_the_cut_are_counted(self):
        ci = {1: ("a", "b", "c", "P"), 9: ("a", "b", "c", "P")}
        co = {1: ("a", "b", "c", "P"), 10: ("a", "b", "c", "R")}
        ok, pr, cells, diff = OR.compare_checker([], [], ci, co, 7)
        self.assertEqual(diff, 1)


class T6TheWholeRun(Base):
    def test_the_input_is_never_written(self):
        files = [os.path.join(self.inp, f) for f in ("candidate-founding.lines", "candidate-names.tsv", "ORDER.txt")]
        before = [sha(f) for f in files]
        code, report, out = self.run_tool(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        self.assertEqual(before, [sha(f) for f in files])
        self.assertIn("(iv) THE INPUT UNCHANGED yes", "\n".join(report))

    def test_two_runs_are_byte_equal(self):
        code, report, o1 = self.run_tool(out=os.path.join(self.tmp, "o1"), do_plants=True)
        code, report, o2 = self.run_tool(out=os.path.join(self.tmp, "o2"), do_plants=True)
        for f in ("candidate-founding.lines", "candidate-names.tsv", "OATH.txt", "MAP.tsv", "COUNT.txt", "CHECKS.txt"):
            self.assertEqual(sha(os.path.join(o1, f)), sha(os.path.join(o2, f)), f)

    def test_the_blobs_folder_is_copied_whole(self):
        os.makedirs(os.path.join(self.inp, "blobs"), exist_ok=True)
        with open(os.path.join(self.inp, "blobs", "b1"), "w") as fh:
            fh.write("blob")
        code, report, out = self.run_tool()
        with open(os.path.join(out, "blobs", "b1")) as fh:
            self.assertEqual(fh.read(), "blob")

    def test_oath_txt_names_the_row_the_last_z_row_and_the_first_y_row(self):
        code, report, out = self.run_tool()
        with open(os.path.join(out, "OATH.txt"), encoding="utf-8") as fh:
            txt = fh.read()
        self.assertIn("THE OATH ROW: new line %d" % (CUT + 1), txt)
        self.assertIn("by names: PC | CREATE-INFO | recording-office:%s | SYSTEM | event-store" % self.h, txt)
        self.assertIn("THE LAST z ROW (new line %d): PC | CREATE-INFO | Z1 | record | event-store" % CUT, txt)
        self.assertIn("THE FIRST y ROW (new line %d): PC | CREATE-INFO | Y1 | Z1 | RULE-A" % (CUT + 2), txt)
        self.assertIn("rows in %d, rows out %d" % (len(BASE), len(BASE) + 1), txt)

    def test_the_row_checker_is_run_over_the_input_and_the_copy_and_a_refused_oath_row_is_named_red(self):
        # the crafted copy declares no CREATE-OP row for CREATE-INFO, so the checker (run only) refuses the operation of the oath row: the tool must name that, which shows the checker comparison can fail
        code, report, out = self.run_tool(rowcheck=True)
        text = "\n".join(report)
        self.assertEqual(code, 1, text)
        self.assertIn("(iii) THE CHECKER over the input", text)
        self.assertIn("the oath row (line %d) is refused: c2" % (CUT + 1), text)
        self.assertTrue(os.path.isfile(os.path.join(out, "row-check", "REDS.tsv")))
        self.assertTrue(os.path.isfile(os.path.join(out, "row-check-input", "REDS.tsv")))

    def test_the_output_folder_equal_to_the_input_is_refused(self):
        self.assertEqual(OR.main([self.inp, "--out", self.inp]), 3)

    def test_bad_arguments_are_refused(self):
        self.assertEqual(OR.main(["--bogus"]), 3)
        self.assertEqual(OR.main([self.inp]), 3)
        self.assertEqual(OR.main([]), 3)

    def test_a_missing_input_file_cannot_run(self):
        os.remove(os.path.join(self.inp, "ORDER.txt"))
        code, report, out = self.run_tool()
        self.assertEqual(code, 2)

    def test_the_tool_edits_no_other_tool(self):
        with open(OR_PATH, encoding="utf-8") as fh:
            src = fh.read()
        for banned in ("new_founding", "table_gen", "lift.py"):
            self.assertNotIn("os.path.join(HERE, \"%s" % banned, src)
        self.assertNotIn("open(GENESIS_PATH, \"w", src)
        self.assertNotIn("open(ROWCHECK_PATH, \"w", src)


class T7TheBlockHash(Base):
    """The end seal's hash is the hash of the whole creator's block under the start seal's scheme; the recomputation below shares no line with the tool or with the estate's serializer."""

    def block_as_written(self, rows):
        """Lines 1 to CUT of a written copy, as a list of strings with no new line."""
        return [l.rstrip("\n") for l in rows[:CUT]]

    def test_the_independent_encoder_gives_the_packs_known_answer(self):
        ka = json.loads(SEAL_BYTES.decode("utf-8"))["hash_scheme"]["known_answer"]
        self.assertEqual(indep_hash(ka["value"]), ka["hash"])
        self.assertEqual(self.canon.canonical_hash(ka["value"]), ka["hash"])

    def test_the_hash_in_the_written_oath_row_is_recomputed_independently_from_the_block(self):
        code, report, out = self.run_tool()
        self.assertEqual(code, 0, "\n".join(report))
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            rows = fh.read().split("\n")[:-1]
        want = indep_hash(self.block_as_written(rows))
        detail = rows[CUT].split(" ")[2].partition(":")[2]
        self.assertEqual(detail, want)
        self.assertEqual(detail, self.h)
        self.assertTrue(detail.startswith("sha256:") and len(detail) == len("sha256:") + 64)

    def test_the_block_is_the_start_seal_to_the_row_before_the_end_seal(self):
        S, idmap, lines, named, oid = self.built()
        block = self.block_as_written(lines)
        self.assertEqual(len(block), CUT)
        self.assertIn(SEAL_HASH, block[2])                         # the start seal (with its payload slot) stands in the block
        self.assertEqual(self.h, indep_hash(block))
        self.assertNotEqual(self.h, indep_hash(block + [lines[CUT].rstrip("\n")]))       # the end seal itself is not in its own hash
        self.assertNotEqual(self.h, indep_hash(block[1:]))                                  # the start seal is in it

    def test_the_hash_is_the_same_over_the_input_and_over_the_copy(self):
        S, idmap, lines, named, oid = self.built()
        self.assertEqual(OR.block_hash(OR.block_lines(self.cand, CUT), self.canon), OR.block_hash(self.block_as_written(lines), self.canon))

    def test_a_changed_row_of_the_block_changes_the_hash(self):
        S, idmap, lines, named, oid = self.built()
        block = self.block_as_written(lines)
        block[3] = block[3].replace(T, "1A72Ui0000001", 1)
        self.assertNotEqual(indep_hash(block), self.h)

    def test_a_reordered_block_changes_the_hash(self):
        block = OR.block_lines(self.cand, CUT)
        self.assertNotEqual(indep_hash(block[:3] + [block[4], block[3]] + block[5:]), self.h)

    def test_a_payload_slot_in_a_block_row_is_part_of_the_hash(self):
        a = OR.block_lines(self.cand, CUT)
        b = list(a)
        b[0] = b[0] + "\tsha256:" + "1" * 64
        self.assertNotEqual(indep_hash(a), indep_hash(b))

    def test_check_block_hash_is_green_on_the_base_and_red_on_a_changed_row(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_block_hash(lines, CUT, self.h, self.canon)
        self.assertTrue(ok, pr)
        q = lines[CUT - 1].split(" ")
        q[6] = "1A72Ui0000009"
        lines[CUT - 1] = " ".join(q)
        ok, pr = OR.check_block_hash(lines, CUT, self.h, self.canon)
        self.assertFalse(ok)
        self.assertIn("recomputation over the copy", pr[0])

    def test_plant_4_is_named_red_by_the_plants_function(self):
        S = self.spec()
        idmap = OR.make_map(self.cand, self.born, CUT)
        res = OR.plants(self.cand, S, CUT, idmap, IS_Z, ORDER, self.h, self.canon)
        name, red, how = res[3]
        self.assertIn("PLANT 4", name)
        self.assertTrue(red, how)

    def test_the_scheme_is_read_from_the_start_seals_payload(self):
        scheme = OR.read_scheme(self.cand, self.born, self.inp, CUT, self.canon)
        self.assertEqual((scheme["digest"], scheme["encoding"], scheme["form"]), ("sha256", "canonical-bytes-v1", "sha256:<hex>"))

    def tamper(self, mutate):
        """Rewrite the seal's payload file (and its slot) with a mutated scheme; -> the candidate."""
        pl = json.loads(SEAL_BYTES.decode("utf-8"))
        mutate(pl)
        raw = json.dumps(pl, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        h = hashlib.sha256(raw).hexdigest()
        with open(os.path.join(self.inp, "blobs", h), "wb") as fh:
            fh.write(raw)
        lines = open(os.path.join(self.inp, "candidate-founding.lines"), encoding="utf-8").read().split("\n")
        lines[2] = lines[2].split("\t")[0] + "\tsha256:" + h
        with open(os.path.join(self.inp, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
            fh.write("\n".join(lines))
        return OR.read_candidate(self.inp)

    def test_a_scheme_with_another_digest_is_refused_by_name(self):
        cand = self.tamper(lambda pl: pl["hash_scheme"].__setitem__("digest", "md5"))
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(cand, OR.births(cand), self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-unreadable")

    def test_a_scheme_with_another_encoding_is_refused_by_name(self):
        cand = self.tamper(lambda pl: pl["hash_scheme"].__setitem__("encoding", "json"))
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(cand, OR.births(cand), self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-unreadable")

    def test_a_wrong_known_answer_is_refused_by_name(self):
        cand = self.tamper(lambda pl: pl["hash_scheme"]["known_answer"].__setitem__("hash", "sha256:" + "0" * 64))
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(cand, OR.births(cand), self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-known-answer-failed")

    def test_a_seal_with_no_scheme_is_refused_by_name(self):
        cand = self.tamper(lambda pl: pl.pop("hash_scheme"))
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(cand, OR.births(cand), self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-unreadable")

    def test_a_seal_with_no_payload_slot_is_refused_by_name(self):
        self.cand.slots[2] = None
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(self.cand, self.born, self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-unreadable")

    def test_a_payload_file_that_is_not_its_hash_is_refused_by_name(self):
        with open(os.path.join(self.inp, "blobs", SEAL_HASH), "wb") as fh:
            fh.write(b"{}")
        with self.assertRaises(OR.Refused) as cm:
            OR.read_scheme(self.cand, self.born, self.inp, CUT, self.canon)
        self.assertEqual(cm.exception.name, "scheme-unreadable")

    def test_a_payload_file_in_a_named_blobs_folder_is_read(self):
        extra = os.path.join(self.tmp, "driver-blobs")
        os.makedirs(extra)
        shutil.move(os.path.join(self.inp, "blobs", SEAL_HASH), os.path.join(extra, SEAL_HASH))
        with self.assertRaises(OR.Refused):
            OR.read_scheme(self.cand, self.born, self.inp, CUT, self.canon)
        scheme = OR.read_scheme(self.cand, self.born, self.inp, CUT, self.canon, [extra])
        self.assertEqual(scheme["digest"], "sha256")
        code, report, out = self.run_tool(blobs=[extra])
        self.assertEqual(code, 0, "\n".join(report))

    def test_a_missing_payload_file_is_refused_end_to_end(self):
        os.remove(os.path.join(self.inp, "blobs", SEAL_HASH))
        code, report, out = self.run_tool()
        self.assertEqual(code, 2)
        self.assertIn("scheme-unreadable", report[0])


class T8TheCreator(Base):
    def test_the_creator_is_the_actor_of_most_of_the_z_rows(self):
        S = self.spec()
        pos = {n: i for i, n in self.cand.names.items()}
        self.assertEqual(S.creator, pos["PC"])
        self.assertEqual(S.creatorname, "PC")
        self.assertEqual(S.census[0], (pos["PC"], CUT))

    def test_the_creator_is_read_by_count_not_by_first_row(self):
        names, lines, order = craft()
        p = lines[0].split(" ")
        p[0] = self.cand.heads[3][2]               # the first row's actor is SYSTEM; PC still holds six of seven z rows
        lines[0] = " ".join(p)
        write(self.inp, names, lines, order)
        cand = OR.read_candidate(self.inp)
        S = OR.read_spec(cand, OR.births(cand), CUT)
        self.assertEqual(S.creatorname, "PC")

    def test_two_actors_with_equal_counts_are_refused_by_name(self):
        # seven z rows cannot tie, so craft eight and give SYSTEM four of them: PC holds four
        script = list(BASE)
        script.insert(CUT, ("PC", "CREATE-INFO", "Z2", "record", "event-store"))
        names, lines, order = craft(script, order=ORDER.replace("after new line 7", "after new line 8").replace("before new line 8", "before new line 9"))
        sysid = [i for i, n in names.items() if n == "SYSTEM"][0]
        for k in range(4):
            p = lines[k].rstrip("\n").partition("\t")
            q = p[0].split(" ")
            q[0] = sysid
            lines[k] = " ".join(q) + (p[1] + p[2] if p[1] else "") + "\n"
        write(self.inp, names, lines, order)
        cand = OR.read_candidate(self.inp)
        with self.assertRaises(OR.Refused) as cm:
            OR.read_spec(cand, OR.births(cand), 8)
        self.assertEqual(cm.exception.name, "creator-ambiguous")

    def test_a_named_creator_overrides_the_count(self):
        S = self.spec(creator="SYSTEM")
        self.assertEqual(S.creatorname, "SYSTEM")

    def test_a_creator_named_but_unborn_is_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            self.spec(creator="Y1")
        self.assertEqual(cm.exception.name, "name-unborn")

    def test_the_actor_of_the_written_row_is_the_creator_and_the_target_is_the_body(self):
        code, report, out = self.run_tool()
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            rows = fh.read().split("\n")[:-1]
        p = rows[CUT].split(" ")
        pos = {n: i for i, n in self.cand.names.items()}
        self.assertEqual(p[0], pos["PC"])
        self.assertEqual(p[3], pos["SYSTEM"])
        self.assertNotEqual(p[0], p[3])

    def test_the_census_is_written_to_oath_txt(self):
        code, report, out = self.run_tool()
        with open(os.path.join(out, "OATH.txt"), encoding="utf-8") as fh:
            txt = fh.read()
        self.assertIn("census (actor: rows) PC: %d" % CUT, txt)
        self.assertIn("the hash: over the %d rows of lines 1 to %d" % (CUT, CUT), txt)


# THE ACTOR MAP crafted candidate: the sealing row's actor is the owner; PC is the installer program; SYSTEM acts once in the law.
ACT = [
    ("PC", "CREATE-INFO", "PC", "_", "_"),                         # 1  the installer program is born
    ("PC", "CREATE-INFO", "owner", "_", "_"),                      # 2  the owner
    ("PC", "CREATE-INFO", "CREATE-INFO", "_", "_"),                # 3
    ("owner", "CREATE-INFO", "event-store", "_", "_"),             # 4  THE START SEAL: its actor names the owner
    ("PC", "CREATE-INFO", "SYSTEM", "_", "event-store"),           # 5
    ("PC", "CREATE-INFO", "record", "_", "event-store"),           # 6
    ("PC", "CREATE-INFO", "draft-rule", "_", "event-store"),       # 7  the operation of a draft
    ("PC", "CREATE-INFO", "holds", "_", "event-store"),            # 8
    ("PC", "draft-rule", "D1", "_", "event-store"),                # 9  a draft of the old pack that stays in z (not a constitutional rule)
    ("PC", "CREATE-INFO", "Z1", "record", "event-store"),          # 10
    ("PC", "holds", "Z1", "D1", "event-store"),                    # 11 a z row that names D1: the last z row
    ("PC", "CREATE-INFO", "Y1", "Z1", "RULE-A"),                   # 12 first y row: PC's act of law
    ("owner", "CREATE-INFO", "Y2", "Y1", "RULE-A"),                # 13 the owner's own act
    ("SYSTEM", "CREATE-INFO", "Y3", "Y2;Y1", "RULE-A"),            # 14 another actor: listed, never mapped
]
ACUT = 11
AORDER = ORDER.replace("after new line 7", "after new line %d" % ACUT).replace("before new line 8", "before new line %d" % (ACUT + 1))
AIS_Z = [True] * ACUT + [False] * (len(ACT) - ACUT)


class ActBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="or1act")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.inp = os.path.join(self.tmp, "in")
        script = [r for r in ACT]
        # RULE-A is cited in y rows: born as a z row 10b would move the cut, so it is born by the draft row's sibling: add it as a plain z row before the cut
        script.insert(9, ("PC", "CREATE-INFO", "RULE-A", "_", "event-store"))
        self.script = script
        self.cut = ACUT + 1
        self.order = ORDER.replace("after new line 7", "after new line %d" % self.cut).replace("before new line 8", "before new line %d" % (self.cut + 1))
        self.is_z = [True] * self.cut + [False] * (len(script) - self.cut)
        names, lines, order = craft(script, order=self.order)
        write(self.inp, names, lines, order)
        self.names, self.lines = names, lines
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)
        self.pos = {n: i for i, n in names.items()}

    def go(self, out="out", **kw):
        quiet = []
        kw.setdefault("is_z", self.is_z)
        kw.setdefault("actor_map", "PC")
        code, report = OR.run(self.inp, os.path.join(self.tmp, out), say=quiet.append, **kw)
        return code, report, os.path.join(self.tmp, out)

    def rows(self, out):
        with open(os.path.join(out, "candidate-founding.lines"), encoding="utf-8") as fh:
            return fh.read().split("\n")[:-1]

    def tsv(self, out, name):
        with open(os.path.join(out, name), encoding="utf-8") as fh:
            return [l.split("\t") for l in fh.read().split("\n")[1:] if l]


class T9TheActorMap(ActBase):
    def test_the_owner_is_the_actor_of_the_sealing_row(self):
        self.assertEqual(OR.read_owner(self.cand, self.born, self.cut), self.pos["owner"])

    def test_a_sealing_actor_not_named_owner_is_refused_by_name(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.read_owner(self.cand, self.born, self.cut, owner_name="somebody")
        self.assertEqual(cm.exception.name, "owner-unreadable")

    def test_the_map_changes_only_the_actor_column_of_the_old_actors_rows(self):
        old, new = self.pos["PC"], self.pos["owner"]
        mapped, changed = OR.apply_actor_map(self.cand, old, new)
        want = [k for k, p in enumerate(self.cand.heads) if p[0] == old]
        self.assertEqual(changed, want)
        for k, (a, b) in enumerate(zip(self.cand.heads, mapped.heads)):
            self.assertEqual(a[1:], b[1:])
            self.assertEqual(b[0], new if k in want else a[0])
        ok, pr = OR.check_actor_map(self.cand, mapped, old, new, changed)
        self.assertTrue(ok, pr)

    def test_the_old_actor_and_the_owner_as_one_thing_is_refused(self):
        with self.assertRaises(OR.Refused) as cm:
            OR.apply_actor_map(self.cand, self.pos["owner"], self.pos["owner"])
        self.assertEqual(cm.exception.name, "actor-map-identity")

    def test_a_run_with_the_map_is_green_and_the_old_actor_acts_on_no_row(self):
        code, report, out = self.go(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        self.assertEqual(sum(1 for r in rows if r.split(" ")[0] == self.pos["PC"]), 0)
        self.assertIn("(vi) THE ACTOR MAP yes", "\n".join(report))

    def test_the_end_seals_actor_is_the_owner_and_the_hash_is_over_the_mapped_block(self):
        code, report, out = self.go()
        rows = self.rows(out)
        p = rows[self.cut].split(" ")
        self.assertEqual(p[0], self.pos["owner"])
        self.assertEqual(p[3], self.pos["SYSTEM"])
        self.assertEqual(p[2].partition(":")[2], indep_hash(rows[: self.cut]))
        self.assertEqual(sum(1 for r in rows[: self.cut] if r.split(" ")[0] == self.pos["PC"]), 0)

    def test_the_hash_differs_from_the_hash_without_the_map(self):
        c1, r1, o1 = self.go(out="o1")
        c2, r2, o2 = self.go(out="o2", actor_map=None)
        h1 = self.rows(o1)[self.cut].split(" ")[2].partition(":")[2]
        h2 = self.rows(o2)[self.cut].split(" ")[2].partition(":")[2]
        self.assertNotEqual(h1, h2)

    def test_departure_holds_every_mapped_row_with_its_era_by_position(self):
        code, report, out = self.go()
        dep = self.tsv(out, "DEPARTURE.tsv")
        want = [k for k, p in enumerate(self.cand.heads) if p[0] == self.pos["PC"]]
        self.assertEqual(len(dep), len(want))
        for r, k in zip(dep, want):
            line = k + 1 if k < self.cut else k + 2
            self.assertEqual(int(r[0]), line)
            self.assertEqual(r[1], "creator-assertion" if k < self.cut else "law-act")
            self.assertEqual((r[2], r[3]), ("PC", "owner"))
        self.assertIn("law-act", [r[1] for r in dep])
        self.assertIn("creator-assertion", [r[1] for r in dep])

    def test_a_row_of_another_actor_is_listed_and_never_mapped(self):
        code, report, out = self.go()
        nm = self.tsv(out, "NOT-MAPPED-ACTORS.tsv")
        self.assertEqual([r[3] for r in nm], ["SYSTEM"])
        self.assertEqual(nm[0][1], "law-act")
        self.assertEqual(self.rows(out)[len(self.script)].split(" ")[0], self.pos["SYSTEM"])

    def test_the_mentions_of_the_old_actor_outside_the_actor_column_are_listed_and_left(self):
        code, report, out = self.go()
        mm = self.tsv(out, "OLD-ACTOR-MENTIONS-LEFT.tsv")
        self.assertEqual([m[0] for m in mm], ["1"])               # the old actor's own birth row names it as object
        self.assertEqual(self.rows(out)[0].split(" ")[2], self.pos["PC"])

    def test_z_held_pack_drafts_lists_the_draft_and_the_row_that_names_it(self):
        code, report, out = self.go()
        zh = self.tsv(out, "Z-HELD-PACK-DRAFTS.tsv")
        self.assertEqual([(r[0], r[2]) for r in zh], [("DRAFT", "D1"), ("NAMING", "D1")])
        self.assertEqual(zh[1][3], "holds")
        self.assertEqual(zh[1][5], "owner")                      # the naming row's actor is the owner after the map

    def test_a_constitutional_rule_draft_is_not_in_the_held_list(self):
        script = list(self.script)
        script[8] = ("PC", "draft-rule", "BOOT-INT", "_", "event-store")        # a root rule of the real pack: stays out
        script[11] = ("PC", "holds", "Z1", "BOOT-INT", "event-store")
        names, lines, order = craft(script, order=self.order)
        write(self.inp, names, lines, order)
        code, report, out = self.go()
        zh = self.tsv(out, "Z-HELD-PACK-DRAFTS.tsv")
        self.assertEqual(zh, [])

    def test_default_off_writes_none_of_the_map_files_and_keeps_the_census_creator(self):
        code, report, out = self.go(actor_map=None)
        for f in ("DEPARTURE.tsv", "NOT-MAPPED-ACTORS.tsv", "OLD-ACTOR-MENTIONS-LEFT.tsv", "Z-HELD-PACK-DRAFTS.tsv"):
            self.assertFalse(os.path.exists(os.path.join(out, f)), f)
        self.assertEqual(self.rows(out)[self.cut].split(" ")[0], self.pos["PC"])
        self.assertNotIn("(vi)", "\n".join(report))

    def test_with_the_map_on_and_off_every_piece_but_the_actor_and_the_hash_is_the_same(self):
        c1, r1, o1 = self.go(out="o1")
        c2, r2, o2 = self.go(out="o2", actor_map=None)
        a, b = self.rows(o1), self.rows(o2)
        self.assertEqual(len(a), len(b))
        for k, (x, y) in enumerate(zip(a, b)):
            x, y = x.split(" "), y.split(" ")
            if k == self.cut:
                x[2], y[2] = x[2].partition(":")[0], y[2].partition(":")[0]          # the hash detail differs by the map
            self.assertEqual(x[1:], y[1:], "line %d" % (k + 1))

    def test_an_installer_name_with_no_thing_is_refused_end_to_end(self):
        code, report, out = self.go(actor_map="NOBODY")
        self.assertEqual(code, 2)
        self.assertIn("name-unresolved", report[0])

    def test_plant_5_and_6_are_named_red(self):
        S = OR.read_spec(OR.apply_actor_map(self.cand, self.pos["PC"], self.pos["owner"])[0], self.born, self.cut, creator_id=self.pos["owner"])
        mapped, changed = OR.apply_actor_map(self.cand, self.pos["PC"], self.pos["owner"])
        idmap = OR.make_map(mapped, self.born, self.cut)
        canon = OR.load_canonical()
        h = OR.block_hash(OR.block_lines(mapped, self.cut), canon)
        res = OR.plants(mapped, S, self.cut, idmap, self.is_z, self.order, h, canon, (self.cand, self.pos["PC"], self.pos["owner"], changed, [], self.pos["event-store"], False))
        self.assertEqual(len(res), 6)
        for name, red, how in res[4:]:
            self.assertTrue(red, "%s: %s" % (name, how))

    def test_check_actor_map_is_red_on_a_row_left_a_row_changed_and_a_slot_changed(self):
        old, new = self.pos["PC"], self.pos["owner"]
        mapped, changed = OR.apply_actor_map(self.cand, old, new)
        a = [list(p) for p in mapped.heads]
        a[changed[0]][0] = old
        self.assertFalse(OR.check_actor_map(self.cand, OR.Cand(a, mapped.slots, mapped.names), old, new, changed)[0])
        b = [list(p) for p in mapped.heads]
        b[len(self.script) - 1][0] = new
        ok, pr = OR.check_actor_map(self.cand, OR.Cand(b, mapped.slots, mapped.names), old, new, changed)
        self.assertFalse(ok)
        self.assertIn("another actor changed", " ".join(pr))
        sl = list(mapped.slots)
        sl[0] = "sha256:" + "2" * 64
        self.assertFalse(OR.check_actor_map(self.cand, OR.Cand(mapped.heads, sl, mapped.names), old, new, changed)[0])
        c = [list(p) for p in mapped.heads]
        c[changed[0]][1] = c[changed[0]][2]
        self.assertFalse(OR.check_actor_map(self.cand, OR.Cand(c, mapped.slots, mapped.names), old, new, changed)[0])

    def test_two_runs_with_the_map_are_byte_equal(self):
        c1, r1, o1 = self.go(out="o1", do_plants=True)
        c2, r2, o2 = self.go(out="o2", do_plants=True)
        for f in ("candidate-founding.lines", "candidate-names.tsv", "OATH.txt", "MAP.tsv", "DEPARTURE.tsv", "NOT-MAPPED-ACTORS.tsv", "Z-HELD-PACK-DRAFTS.tsv", "CHECKS.txt"):
            self.assertEqual(sha(os.path.join(o1, f)), sha(os.path.join(o2, f)), f)

    def test_the_input_is_never_written_with_the_map(self):
        files = [os.path.join(self.inp, f) for f in ("candidate-founding.lines", "candidate-names.tsv", "ORDER.txt")]
        before = [sha(f) for f in files]
        self.go(do_plants=True)
        self.assertEqual(before, [sha(f) for f in files])

    def test_the_main_option_runs_the_map(self):
        out = os.path.join(self.tmp, "cli")
        keep = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            code = OR.main([self.inp, "--out", out, "--actor-map", "PC", "--owner-name", "owner"])
        finally:
            sys.stdout.close()
            sys.stdout = keep
        self.assertIn(code, (0, 2))          # the crafted copy has no tab-free zy reading outside the tool: it may refuse the real reading, but the option is parsed
        self.assertNotEqual(code, 3)

    def test_the_checker_under_the_map_lists_every_refusal_and_names_the_end_seal_if_refused(self):
        code, report, out = self.go(rowcheck=True)
        text = "\n".join(report)
        self.assertIn("(iii) THE CHECKER over the copy UNDER THE MAP", text)
        self.assertIn("UNLISTED 0", text)
        lst = self.tsv(out, "LISTED-REFUSALS.tsv")
        self.assertTrue(all(r[5].startswith(("DECLARED", "NEW UNDER THE MAP", "REGION")) for r in lst))
        reds = [r for r in self.tsv(out, os.path.join("row-check", "REDS.tsv")) if r[0].isdigit()]
        self.assertEqual(len(lst), len(reds))
        self.assertEqual(code, 1)            # the crafted copy declares no CREATE-OP row, so the end seal is refused at c2 and the tool names that

    def test_compare_cases_not_strict_ignores_row_differences_but_not_red(self):
        ok, pr = OR.compare_cases((3, 0, (("C1",),)), (3, 0, (("C2",),)), same=False)
        self.assertTrue(ok, pr)
        ok, pr = OR.compare_cases((3, 0, (("C1",),)), (3, 1, (("C1",),)), same=False)
        self.assertFalse(ok)
        ok, pr = OR.compare_cases((3, 0, (("C1",),)), (3, 0, (("C2",),)), same=True)
        self.assertFalse(ok)


class T10TheZActorsAndTheCiteMap(ActBase):
    """--z-actors and --cite-map (default OFF, each needs --actor-map): mtr :9667 (2), :9672 (4)."""

    def setUp(self):
        ActBase.setUp(self)
        script = list(self.script)
        script[5] = ("SYSTEM", "CREATE-INFO", "record", "_", "event-store")          # a z row by SYSTEM
        script[6] = ("PC", "CREATE-INFO", "draft-rule", "_", "BOOT-X")             # a z row whose cite is not the sealing form
        script.insert(4, ("PC", "CREATE-INFO", "BOOT-X", "_", "_"))                # a thing to cite, and a bootstrap row that cites no rule
        self.script = script
        self.cut = ACUT + 2
        self.order = ORDER.replace("after new line 7", "after new line %d" % self.cut).replace("before new line 8", "before new line %d" % (self.cut + 1))
        self.is_z = [True] * self.cut + [False] * (len(script) - self.cut)
        names, lines, order = craft(script, order=self.order)
        write(self.inp, names, lines, order)
        self.names, self.lines = names, lines
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)
        self.pos = {n: i for i, n in names.items()}

    def both(self, **kw):
        return self.go(z_actors=["SYSTEM"], cite_map=True, **kw)

    def test_the_z_actor_map_changes_only_the_rows_before_the_cut(self):
        mapped, ch = OR.apply_actor_map(self.cand, self.pos["PC"], self.pos["owner"])
        final = OR.apply_extra_maps(mapped, self.pos["owner"], [self.pos["SYSTEM"]], self.pos["event-store"], self.cut, False)
        for k, (a, b) in enumerate(zip(mapped.heads, final.heads)):
            if k < self.cut and a[0] == self.pos["SYSTEM"]:
                self.assertEqual(b[0], self.pos["owner"])
            else:
                self.assertEqual(a, b)
        self.assertEqual(final.heads[len(self.script) - 1][0], self.pos["SYSTEM"])          # the law's SYSTEM row stays

    def test_the_cite_map_sets_every_cite_before_the_cut_and_none_after(self):
        mapped, ch = OR.apply_actor_map(self.cand, self.pos["PC"], self.pos["owner"])
        final = OR.apply_extra_maps(mapped, self.pos["owner"], [], self.pos["event-store"], self.cut, True)
        for k, (a, b) in enumerate(zip(mapped.heads, final.heads)):
            self.assertEqual(b[4], self.pos["event-store"] if k < self.cut else a[4])
            self.assertEqual(a[:4], b[:4])

    def test_check_maps_is_green_on_the_final_and_red_on_four_plants(self):
        o, n, sy, se = self.pos["PC"], self.pos["owner"], self.pos["SYSTEM"], self.pos["event-store"]
        mapped, ch = OR.apply_actor_map(self.cand, o, n)
        final = OR.apply_extra_maps(mapped, n, [sy], se, self.cut, True)
        self.assertTrue(OR.check_maps(self.cand, final, o, n, [sy], se, self.cut, True)[0])
        def tamper(fn):
            h = [list(p) for p in final.heads]
            fn(h)
            return OR.check_maps(self.cand, OR.Cand(h, final.slots, final.names), o, n, [sy], se, self.cut, True)
        def a(h): h[1][4] = self.cand.heads[1][4] if self.cand.heads[1][4] != se else "_"
        def b(h):
            k = next(k for k in range(self.cut) if self.cand.heads[k][0] == sy); h[k][0] = sy
        def c(h): h[len(self.script) - 1][4] = se
        def d(h): h[0][0] = o
        for fn in (a, b, c, d):
            ok, pr = tamper(fn)
            self.assertFalse(ok, fn.__name__)

    def test_the_run_with_both_maps_is_green_and_every_z_row_cites_the_sealing_form(self):
        code, report, out = self.both(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        se = self.pos["event-store"]
        self.assertTrue(all(r.split(" ")[4] == se for r in rows[: self.cut + 1]))             # the z rows and the end seal
        self.assertEqual(rows[self.cut + 1].split(" ")[4], "RULE-A" if False else self.cand.heads[self.cut][4])      # the first y row keeps its cite
        self.assertEqual(sum(1 for r in rows[: self.cut] if r.split(" ")[0] == self.pos["SYSTEM"]), 0)
        self.assertEqual(rows[-1].split(" ")[0], self.pos["SYSTEM"])

    def test_the_hash_is_over_the_block_after_both_maps_and_recomputed_independently(self):
        code, report, out = self.both()
        rows = self.rows(out)
        self.assertEqual(rows[self.cut].split(" ")[2].partition(":")[2], indep_hash(rows[: self.cut]))

    def test_departure_gains_the_cite_columns_and_lists_every_changed_row(self):
        code, report, out = self.both()
        with open(os.path.join(out, "DEPARTURE.tsv"), encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        self.assertEqual(lines[0].split("\t"), ["new_line", "era", "kind", "old_actor", "new_actor", "old_cite", "new_cite", "action", "object", "old_actor_id"])
        dep = [l.split("\t") for l in lines[1:] if l]
        changed = [k for k in range(len(self.script)) if k < self.cut or self.cand.heads[k][0] == self.pos["PC"]]
        want = [k for k in changed if self.cand.heads[k][0] in (self.pos["PC"], self.pos["SYSTEM"]) and (k < self.cut or self.cand.heads[k][0] == self.pos["PC"]) or (k < self.cut and self.cand.heads[k][4] != self.pos["event-store"])]
        self.assertEqual(len(dep), len(set(want)))
        kinds = {r[2] for r in dep}
        self.assertTrue(kinds <= {"actor", "cite", "actor+cite"})
        self.assertIn("cite", kinds)
        self.assertIn("actor+cite", kinds)
        row_boot = next(r for r in dep if r[8] == "BOOT-X" or r[8] == "draft-rule")
        self.assertIn(row_boot[5], ("_", "BOOT-X", "event-store"))

    def test_the_old_cite_of_a_bootstrap_row_is_listed(self):
        code, report, out = self.both()
        with open(os.path.join(out, "DEPARTURE.tsv"), encoding="utf-8") as fh:
            dep = [l.split("\t") for l in fh.read().split("\n")[1:] if l]
        self.assertTrue(any(r[5] == "_" and r[6] == "event-store" for r in dep))
        self.assertTrue(any(r[5] == "BOOT-X" and r[6] == "event-store" for r in dep))

    def test_the_law_rows_of_other_actors_after_the_cut_are_listed_not_mapped(self):
        code, report, out = self.both()
        with open(os.path.join(out, "NOT-MAPPED-ACTORS.tsv"), encoding="utf-8") as fh:
            nm = [l.split("\t") for l in fh.read().split("\n")[1:] if l]
        self.assertEqual([(r[1], r[3]) for r in nm], [("law-act", "SYSTEM")])

    def test_the_cite_map_alone_without_the_actor_map_is_refused_by_name(self):
        code, report, out = self.go(actor_map=None, cite_map=True)
        self.assertEqual(code, 2)
        self.assertIn("map-needs-actor-map", report[0])
        code, report, out = self.go(actor_map=None, z_actors=["SYSTEM"])
        self.assertEqual(code, 2)

    def test_an_unknown_z_actor_is_refused_by_name(self):
        code, report, out = self.go(z_actors=["NOBODY"])
        self.assertEqual(code, 2)
        self.assertIn("name-unresolved", report[0])

    def test_both_maps_off_keep_the_six_column_departure(self):
        code, report, out = self.go()
        with open(os.path.join(out, "DEPARTURE.tsv"), encoding="utf-8") as fh:
            self.assertEqual(fh.readline().rstrip("\n").split("\t"), ["new_line", "era", "old_actor", "new_actor", "action", "object"])

    def test_with_the_maps_off_the_cites_after_the_actor_map_are_the_inputs(self):
        code, report, out = self.go()
        rows = self.rows(out)
        for k in range(len(self.script)):
            self.assertEqual(rows[k if k < self.cut else k + 1].split(" ")[4], self.cand.heads[k][4])

    def test_two_runs_with_both_maps_are_byte_equal(self):
        c1, r1, o1 = self.both(out="o1", do_plants=True)
        c2, r2, o2 = self.both(out="o2", do_plants=True)
        for f in ("candidate-founding.lines", "OATH.txt", "MAP.tsv", "DEPARTURE.tsv", "NOT-MAPPED-ACTORS.tsv", "CHECKS.txt"):
            self.assertEqual(sha(os.path.join(o1, f)), sha(os.path.join(o2, f)), f)

    def test_the_main_options_are_parsed(self):
        out = os.path.join(self.tmp, "cli")
        keep = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            code = OR.main([self.inp, "--out", out, "--actor-map", "PC", "--z-actors", "SYSTEM", "--cite-map"])
        finally:
            sys.stdout.close()
            sys.stdout = keep
        self.assertNotEqual(code, 3)

    def test_cases_not_read_are_not_a_pass(self):
        ok, pr = OR.compare_cases((3, 0, (("C1", "a", "b", "c", "d", "not read"),)), (3, 0, (("C1", "a", "b", "c", "d", "not read"),), "REFUSED axis-unnamed"), same=False)
        self.assertFalse(ok)
        self.assertIn("NOT READ", pr[0])
        self.assertIn("axis-unnamed", pr[0])
        ok, pr = OR.compare_cases((3, 0, (("C1", "a", "b", "c", "d", "yes"),)), (3, 0, (("C1", "a", "b", "c", "d", "yes"),)))
        self.assertTrue(ok, pr)


class T11TheZActorsAll(ActBase):
    """--z-actors ALL (mtr :9687; archi :9630 (2); L6): every row before the cut gets the creator, keyed on POSITION and never on an actor's name; SECOND-OWNER.tsv lists the other things that carry the owner's name."""

    def setUp(self):
        ActBase.setUp(self)
        script = list(self.script)
        script.insert(4, ("PC", "CREATE-INFO", "OWN2", "_", "_"))                 # a second thing that will carry the name owner
        script.insert(5, ("PC", "CREATE-INFO", "ANY", "_", "_"))                  # an actor named any-actor
        script.insert(6, ("OWN2", "CREATE-INFO", "T-X", "_", "BOOT-X"))           # a z row by the second 'owner'
        script.insert(7, ("ANY", "CREATE-INFO", "T-Y", "_", "_"))                 # a z row by the any-actor
        script.insert(8, ("PC", "CREATE-INFO", "BOOT-X", "_", "_"))
        script[10] = ("SYSTEM", "CREATE-INFO", "record", "_", "event-store")      # a z row by SYSTEM
        self.script = script
        self.cut = ACUT + 6
        self.order = ORDER.replace("after new line 7", "after new line %d" % self.cut).replace("before new line 8", "before new line %d" % (self.cut + 1))
        self.is_z = [True] * self.cut + [False] * (len(script) - self.cut)
        names, lines, order = craft(script, order=self.order)
        self.pos = {n: i for i, n in names.items()}
        names[self.pos["OWN2"]] = "owner"                                         # two things now carry the name owner
        write(self.inp, names, lines, order)
        self.names, self.lines = names, lines
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)

    def both(self, **kw):
        return self.go(z_actors=["ALL"], cite_map=True, **kw)

    def test_every_row_before_the_cut_acts_as_the_owner_whatever_its_old_actor(self):
        code, report, out = self.both(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        rows = self.rows(out)
        self.assertTrue(all(r.split(" ")[0] == self.pos["owner"] for r in rows[: self.cut + 1]))        # the z rows and the end seal
        after = [self.cand.heads[k][0] for k in range(self.cut, len(self.script))]
        got = [r.split(" ")[0] for r in rows[self.cut + 1:]]
        self.assertEqual(got, [self.pos["owner"] if a == self.pos["PC"] else a for a in after])         # nothing after the cut but the PC map moved

    def test_the_departure_lists_the_old_actor_id_of_each_row_the_z_map_moved(self):
        code, report, out = self.both()
        dep = self.tsv(out, "DEPARTURE.tsv")
        own2 = [r for r in dep if r[9] == self.pos["OWN2"]]
        self.assertEqual(len(own2), 1)
        self.assertEqual((own2[0][1], own2[0][3], own2[0][4]), ("creator-assertion", "owner", "owner"))       # the name alone cannot tell the two apart; the id does
        self.assertEqual(len([r for r in dep if r[9] == self.pos["ANY"]]), 1)
        self.assertEqual(len([r for r in dep if r[9] == self.pos["SYSTEM"] and r[1] == "creator-assertion"]), 1)
        self.assertEqual({r[9] for r in dep if r[1] == "law-act"}, {self.pos["PC"]})

    def test_a_z_map_by_name_would_miss_what_all_reaches(self):
        code, report, out = self.go(z_actors=["SYSTEM"], cite_map=True)
        rows = self.rows(out)
        left = {r.split(" ")[0] for r in rows[: self.cut]}
        self.assertEqual(left, {self.pos["owner"], self.pos["ANY"]})          # NOTE[OR1] mtr :9700: the family rule resolves the information thing named owner whatever the z names; the any-actor is reached by ALL only
        code, report, out = self.both()
        self.assertEqual({r.split(" ")[0] for r in self.rows(out)[: self.cut]}, {self.pos["owner"]})

    def test_all_stands_alone_and_a_name_beside_it_is_refused(self):
        code, report, out = self.go(z_actors=["ALL", "SYSTEM"])
        self.assertEqual(code, 2)
        self.assertIn("z-actors-all-alone", report[0])

    def test_all_needs_the_actor_map(self):
        code, report, out = self.go(actor_map=None, z_actors=["ALL"])
        self.assertEqual(code, 2)
        self.assertIn("map-needs-actor-map", report[0])

    def test_check_maps_is_red_when_a_z_row_of_another_actor_is_left_and_green_otherwise(self):
        o, n, se = self.pos["PC"], self.pos["owner"], self.pos["event-store"]
        mapped, ch = OR.apply_actor_map(self.cand, o, n)
        z_ids = sorted({self.cand.heads[k][0] for k in range(self.cut)})
        final = OR.apply_extra_maps(mapped, n, z_ids, se, self.cut, True)
        self.assertTrue(OR.check_maps(self.cand, final, o, n, z_ids, se, self.cut, True)[0])
        k = next(k for k in range(self.cut) if self.cand.heads[k][0] == self.pos["OWN2"])
        h = [list(p) for p in final.heads]
        h[k][0] = self.pos["OWN2"]
        self.assertFalse(OR.check_maps(self.cand, OR.Cand(h, final.slots, final.names), o, n, z_ids, se, self.cut, True)[0])

    def test_the_plant_for_a_z_row_left_with_its_own_actor_is_red(self):
        code, report, out = self.both(do_plants=True)
        plant = [l for l in report if l.startswith("PLANT 7")]
        self.assertEqual(len(plant), 1, report)
        self.assertIn("RED as it must be", plant[0])

    def test_second_owner_lists_every_other_thing_named_owner_by_id_and_birth_row(self):
        code, report, out = self.both()
        rows = self.tsv(out, "SECOND-OWNER.tsv")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1], self.pos["owner"])
        self.assertIn("the owner", rows[0][0])
        self.assertEqual(rows[0][7], "not an actor: a thing born by CREATE-INFO")                  # the fixture births its owner by CREATE-INFO; the real copy by CREATE-ACTOR
        o2 = rows[1]
        self.assertEqual(o2[0], "second thing named owner")
        self.assertEqual(o2[1], self.pos["OWN2"])
        self.assertEqual(int(o2[3]), OR.LF.parse_id(self.pos["OWN2"]))                           # its old line is its id by position
        self.assertEqual(o2[4], o2[3])                                                           # born before the cut: the new line is the old
        self.assertEqual(o2[7], "not an actor: a thing born by CREATE-INFO")
        self.assertEqual((o2[8], o2[9]), ("1", "0"))

    def test_second_owner_is_written_only_with_the_actor_map(self):
        code, report, out = self.go(actor_map=None)
        self.assertFalse(os.path.exists(os.path.join(out, "SECOND-OWNER.tsv")))

    def test_the_hash_is_over_the_block_after_all(self):
        code, report, out = self.both()
        rows = self.rows(out)
        self.assertEqual(rows[self.cut].split(" ")[2].partition(":")[2], indep_hash(rows[: self.cut]))

    def test_two_runs_with_all_are_byte_equal(self):
        c1, r1, o1 = self.both(out="o1", do_plants=True)
        c2, r2, o2 = self.both(out="o2", do_plants=True)
        for f in ("candidate-founding.lines", "OATH.txt", "MAP.tsv", "DEPARTURE.tsv", "NOT-MAPPED-ACTORS.tsv", "SECOND-OWNER.tsv", "CHECKS.txt"):
            self.assertEqual(sha(os.path.join(o1, f)), sha(os.path.join(o2, f)), f)

    def test_main_parses_all(self):
        out = os.path.join(self.tmp, "cli")
        keep = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            code = OR.main([self.inp, "--out", out, "--actor-map", "PC", "--z-actors", "ALL", "--cite-map"])
        finally:
            sys.stdout.close()
            sys.stdout = keep
        self.assertNotEqual(code, 3)


class T12TheLawCiteAndTheFamilyResolve(ActBase):
    """mtr :9700 (RAISE-12 and the second 'owner'): after the cut a drafting row cites CAP-IS-LAW (the era read by position; the sealing form on a y row breaks L3); an actor field resolves in the ACTOR family only, so an information thing named owner as an actor resolves to the owner actor, before and after the cut, each row listed."""

    def setUp(self):
        ActBase.setUp(self)
        script = list(self.script)
        script.insert(4, ("PC", "CREATE-INFO", "OWN2", "_", "_"))                 # an INFORMATION thing that will carry the name owner
        script.insert(5, ("PC", "CREATE-INFO", "CAP-IS-LAW", "_", "event-store"))  # the decided rule in force over drafting
        script.insert(6, ("PC", "CREATE-INFO", "CREATE-ACTOR", "_", "event-store"))
        script.insert(7, ("PC", "CREATE-ACTOR", "OWN3", "_", "event-store"))      # an ACTOR that will carry the name owner: not folded
        script.insert(8, ("OWN2", "CREATE-INFO", "T-X", "_", "event-store"))      # a z row that uses the information thing as its actor
        script += [
            ("PC", "CREATE-INFO", "W1", "_", "event-store"),                      # a drafting row after the cut, still citing the sealing form
            ("owner", "CREATE-INFO", "W2", "W1", "event-store"),                  # the owner's own row, same
            ("OWN2", "CREATE-INFO", "W3", "_", "event-store"),                    # the information thing as actor AND the sealing cite
            ("OWN2", "CREATE-INFO", "W4", "_", "RULE-A"),                         # the information thing as actor, a decided cite
        ]
        self.script = script
        self.cut = ACUT + 1 + 5
        self.order = ORDER.replace("after new line 7", "after new line %d" % self.cut).replace("before new line 8", "before new line %d" % (self.cut + 1))
        self.is_z = [True] * self.cut + [False] * (len(script) - self.cut)
        names, lines, order = craft(script, order=self.order)
        self.pos = {n: i for i, n in names.items()}
        names[self.pos["OWN2"]] = "owner"
        names[self.pos["OWN3"]] = "owner"
        write(self.inp, names, lines, order)
        self.names, self.lines = names, lines
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)

    def both(self, **kw):
        return self.go(z_actors=["ALL"], cite_map=True, **kw)

    def after(self, out):
        return [r.split(" ") for r in self.rows(out)[self.cut + 1:]]

    def test_the_family_is_the_non_actor_things_named_like_the_owner_only(self):
        self.assertEqual(OR.family_ids(self.cand, self.born, self.pos["owner"]), [self.pos["OWN2"]])          # OWN3 is an actor (CREATE-ACTOR), the owner is the owner

    def test_no_row_after_the_cut_cites_the_sealing_form_and_the_drafting_rows_cite_the_law(self):
        code, report, out = self.both(do_plants=True)
        self.assertEqual(code, 0, "\n".join(report))
        se, law = self.pos["event-store"], self.pos["CAP-IS-LAW"]
        rows = self.after(out)
        self.assertFalse([r for r in rows if r[4] == se])
        want = [law if self.cand.heads[k][4] == se else self.cand.heads[k][4] for k in range(self.cut, len(self.script))]
        self.assertEqual([r[4] for r in rows], want)
        self.assertEqual(sum(1 for w in want if w == law), 3)
        self.assertEqual(self.rows(out)[self.cut].split(" ")[4], se)            # the end seal itself cites the sealing form

    def test_a_cite_other_than_the_sealing_form_after_the_cut_is_kept(self):
        code, report, out = self.both()
        rows = self.after(out)
        k = next(i for i, p in enumerate(self.cand.heads[self.cut:]) if self.cand.heads[self.cut + i][4] == self.pos["RULE-A"])
        self.assertEqual(rows[k][4], self.pos["RULE-A"])

    def test_the_rows_of_the_information_thing_act_as_the_owner_before_and_after_the_cut(self):
        code, report, out = self.both()
        allrows = [r.split(" ") for r in self.rows(out)]
        self.assertFalse([r for r in allrows if r[0] == self.pos["OWN2"]])
        d3 = next(r for r in self.after(out) if r[2] == self.pos["W3"])
        self.assertEqual(d3[0], self.pos["owner"])

    def test_an_actor_named_owner_is_not_folded(self):
        code, report, out = self.both()
        self.assertEqual(sum(1 for r in self.rows(out) if r.split(" ")[2] == self.pos["OWN3"]), 1)          # its CREATE-ACTOR birth row stays; the thing is listed as a second owner, nothing more
        so = self.tsv(out, "SECOND-OWNER.tsv")
        self.assertIn(self.pos["OWN3"], [r[1] for r in so])

    def test_the_departure_lists_each_row_with_the_two_new_kinds_and_the_old_actor_id(self):
        code, report, out = self.both()
        dep = self.tsv(out, "DEPARTURE.tsv")
        kinds = {}
        for r in dep:
            kinds[r[2]] = kinds.get(r[2], 0) + 1
        fam = [r for r in dep if r[9] == self.pos["OWN2"]]
        self.assertEqual(len(fam), 3)                                                              # T-X before the cut, W3 and W4 after it
        self.assertEqual({r[2] for r in fam if r[1] == "law-act"}, {"family-resolve+cite-law", "family-resolve"})
        self.assertEqual([r[2] for r in fam if r[1] == "creator-assertion"], ["family-resolve"])
        self.assertIn("cite-law", kinds)
        self.assertIn("actor+cite-law", kinds)
        d1 = next(r for r in dep if r[8] == "W1")
        self.assertEqual((d1[2], d1[5], d1[6]), ("actor+cite-law", "event-store", "CAP-IS-LAW"))
        d2 = next(r for r in dep if r[8] == "W2")
        self.assertEqual((d2[2], d2[3], d2[4]), ("cite-law", "owner", "owner"))

    def test_the_writer_rows_check_passes_after_the_map_and_is_red_on_a_drafting_row_left_citing_the_seal(self):
        code, report, out = self.both()
        self.assertEqual(code, 0, "\n".join(report))
        self.assertIn("(iii) THE CUT READ yes", "\n".join(report))
        S = OR.read_spec(OR.read_candidate(self.inp), self.born, self.cut, creator_id=self.pos["owner"])
        lines = self.rows(out)
        self.assertTrue(OR.check_writer_rows(lines, self.cut, S)[0])
        q = lines[-1].split(" ")
        q[4] = self.pos["event-store"]
        lines[-1] = " ".join(q)
        self.assertFalse(OR.check_writer_rows(lines, self.cut, S)[0])

    def test_plants_8_and_9_are_named_red_and_the_checker_of_the_maps_refuses_them(self):
        code, report, out = self.both(do_plants=True)
        for tag in ("PLANT 8", "PLANT 9"):
            pl = [l for l in report if l.startswith(tag)]
            self.assertEqual(len(pl), 1, tag)
            self.assertIn("RED as it must be", pl[0])

    def test_check_maps_is_red_on_a_seal_cite_left_after_the_cut_and_on_a_family_row_left(self):
        o, n, se, law = self.pos["PC"], self.pos["owner"], self.pos["event-store"], self.pos["CAP-IS-LAW"]
        mapped, ch = OR.apply_actor_map(self.cand, o, n)
        z_ids = sorted({self.cand.heads[k][0] for k in range(self.cut)})
        fam = OR.family_ids(self.cand, self.born, n)
        final = OR.apply_extra_maps(mapped, n, z_ids, se, self.cut, True, fam, law)
        self.assertTrue(OR.check_maps(self.cand, final, o, n, z_ids, se, self.cut, True, fam, law)[0])
        h = [list(p) for p in final.heads]
        k = next(k for k in range(self.cut, len(h)) if self.cand.heads[k][4] == se)
        h[k][4] = se
        self.assertFalse(OR.check_maps(self.cand, OR.Cand(h, final.slots, final.names), o, n, z_ids, se, self.cut, True, fam, law)[0])
        h = [list(p) for p in final.heads]
        k = next(k for k in range(self.cut, len(h)) if self.cand.heads[k][0] in fam)
        h[k][0] = self.pos["OWN2"]
        self.assertFalse(OR.check_maps(self.cand, OR.Cand(h, final.slots, final.names), o, n, z_ids, se, self.cut, True, fam, law)[0])

    def test_with_the_options_off_the_cites_and_actors_after_the_cut_are_the_inputs_but_the_plain_map(self):
        code, report, out = self.go()
        rows = self.rows(out)
        for k in range(self.cut, len(self.script)):
            p = rows[k + 1].split(" ")
            self.assertEqual(p[4], self.cand.heads[k][4])
            self.assertEqual(p[0], self.cand.heads[k][0] if self.cand.heads[k][0] != self.pos["PC"] else self.pos["owner"])

    def test_the_law_name_is_needed_only_when_a_row_after_the_cut_cites_the_sealing_form(self):
        with open(os.path.join(self.inp, "candidate-names.tsv"), encoding="utf-8") as fh:
            txt = fh.read()
        with open(os.path.join(self.inp, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
            fh.write(txt.replace("\tCAP-IS-LAW\n", "\tOTHER-LAW\n"))
        code, report, out = self.both()
        self.assertEqual(code, 2)
        self.assertIn("name-unresolved", report[0])
        self.assertIn("CAP-IS-LAW", report[0])

    def test_the_hash_is_over_the_block_after_the_maps_and_two_runs_are_byte_equal(self):
        c1, r1, o1 = self.both(out="o1", do_plants=True)
        c2, r2, o2 = self.both(out="o2", do_plants=True)
        rows = self.rows(o1)
        self.assertEqual(rows[self.cut].split(" ")[2].partition(":")[2], indep_hash(rows[: self.cut]))
        for f in ("candidate-founding.lines", "OATH.txt", "MAP.tsv", "DEPARTURE.tsv", "NOT-MAPPED-ACTORS.tsv", "SECOND-OWNER.tsv", "CHECKS.txt"):
            self.assertEqual(sha(os.path.join(o1, f)), sha(os.path.join(o2, f)), f)



class TF1A2TheReadersTakeBothFamilies(unittest.TestCase):
    """AWIG-TF1 part A2: the oath row reads an id of the families z. and t. (the written form's one definition); a stranger family is no id."""

    def test_the_id_reader_finds_a_t_id_as_it_finds_a_z_id(self):
        self.assertEqual(OR.ID_RE.findall("z.5 a t.7 b;t.Q"), ["z.5", "t.7", "t.Q"])
        self.assertIsNotNone(OR.ID_RE.fullmatch("t.5"))

    def test_a_stranger_family_is_no_id(self):
        self.assertEqual(OR.ID_RE.findall("q.5 y.3 a.z.5"), [])
        self.assertIsNone(OR.ID_RE.fullmatch("q.5"))

    def test_the_named_row_text_names_a_t_id_and_leaves_a_stranger(self):
        names = {"z.2": "alpha", "t.5": "beta", "q.5": "gamma"}
        self.assertEqual(OR.row_text_named("z.2 ACT t.5 _ q.5\tpayload", names), "alpha | ACT | beta | _ | q.5")


class TF1B1TheMapKeepsTheFamilyOfAnId(Base):
    """AWIG-TF1 part B1: the map of step 4 writes each moved id in the family of the old id; the oath row's own id is a new real row and stays z."""

    TNAMES = ("record", "Y1", "Y2")

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="or1testb1")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.inp = os.path.join(self.tmp, "in")
        names, lines, order = craft()
        self.swap = dict((i, "t." + i[2:]) for i, nm in names.items() if nm in self.TNAMES)
        pat = re.compile(LF.ID_PATTERN)
        lines = [pat.sub(lambda m: self.swap.get(m.group(0), m.group(0)), ln) for ln in lines]
        names = dict((self.swap.get(i, i), nm) for i, nm in names.items())
        write(self.inp, names, lines, order)
        self.cand = OR.read_candidate(self.inp)
        self.born = OR.births(self.cand)
        self.canon = OR.load_canonical()
        self.h = OR.block_hash(OR.block_lines(self.cand, CUT), self.canon)

    def test_a_moved_t_id_stays_t_at_its_new_position_and_a_z_id_stays_z(self):
        S, idmap, lines, named, oid = self.built()
        self.assertEqual(sorted(i for i in idmap if i.startswith("t.")), sorted(self.swap.values()))
        for i, b in self.born.items():
            self.assertEqual(idmap[i], i[:2] + LF.id_text(b + 1 + (1 if b >= CUT else 0))[2:], i)
        self.assertEqual((idmap["t.5"], idmap["t.8"], idmap["t.9"]), ("t.5", "t.9", "t.A"))
        self.assertEqual(idmap["z.6"], "z.6")
        self.assertEqual(idmap["z.A"], "z.B")

    def test_the_oath_rows_own_id_is_a_new_real_row_and_is_z(self):
        S, idmap, lines, named, oid = self.built()
        self.assertEqual(oid, "z." + LF.id_text(CUT + 1)[2:])

    def test_the_copy_with_t_ids_equals_the_input_under_the_inverse_of_the_map(self):
        S, idmap, lines, named, oid = self.built()
        ok, pr = OR.check_same_rows(self.cand, lines, named, idmap, oid, CUT)
        self.assertTrue(ok, pr)
        self.assertTrue(any(" t." in " " + ln for ln in lines))


if __name__ == "__main__":
    unittest.main()
