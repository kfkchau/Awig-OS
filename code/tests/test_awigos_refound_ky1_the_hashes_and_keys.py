# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a script that writes, as table lines over a scratch copy of a held record, each member of an attestation and its hash as rows, the set digest and the two audit digests as the row's one detail, and a key-bind's account and public key as a target slot and a blob with its link, with a checker that every old value comes back).
# NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-KY1 - THE TABLE WRITES THE ATTESTATION MEMBERS AND DIGESTS AND THE KEY-BIND'S ACCOUNT AND PUBLIC KEY AS ROWS, AND A SCRATCH RUN SHOWS NONE IS LOST (tools/refound/table_gen.py, the flag --ky1).

Host only; the tool and the data it reads are tree files (tools/refound/table_gen.py, the founding pack, C4's TABLE-2 and the appendix files); the held world's record file is read when it is on this machine and its tests skip when it is not (the synthetic fixtures below run either way).

  K0  STATIC: the tool and this module carry the header, open no plans path and name no old estate; the constants are the rulings; the labels hold no separator the written form refuses; the flag refuses a missing input, a check run and a second part; the part holds no new use of the word the lexicon retires.
  K1  THE PREMISES DRIVEN (A0): the four row kinds of the held world by position, their members and hashes, the digests, the account, the key; none of them in the pack; no name already born.
  K2  THE TABLE: every line has its comment, its ruling and its place; every line holds on exactly the rows it is cut for; the ids follow V1's; the plan refuses what it must.
  K3  THE SHAPE: the attestation, audit and key-bind rows, the member rows and their hash rows, the names born before use, the blob and its link, the rows no line touches.
  K4  THE CHECKS ON THE REAL RUN: every check passes; the designed check; two runs byte-equal; the premise run; the inputs unchanged.
  K5  PLANTS on the live checks over a copy; the control is green: PLANT 1 one member dropped, PLANT 2 one byte of the key changed, PLANT 3 a digest written as text, PLANT 4 a line without its comment, and further plants.
  K6  SYNTHETIC FIXTURES (the held world holds one key-bind row and two attestations, so the other branches exist only here).
  K7  THE COMBINED RUN: the flag through the CLI over copies; the files it writes; the refusals.
"""
import copy
import hashlib
import importlib.util
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")      # tools/refound/table_gen.py
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
C4 = [os.path.join(REPO, "planning", "evidence", d) for d in os.listdir(os.path.join(REPO, "planning", "evidence")) if d.startswith("AWIG-REFOUND-C4-")][0]
TABLE2 = os.path.join(C4, "TABLE-2-DECIDES-NOTHING.tsv")
HELD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")      # the held world's record file: read, never edited (the path is built from parts)

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
EXPECT = {"first_id": 3156, "last_id": 3435, "lines": 280, "world_rows": 388, "inserted": 268, "members": (48, 54), "members_total": 102, "distinct_names": 54, "names_born": 58, "g1_last": 3021, "v1_last": 3155, "h1_first": 3022}
KINDS = {"NAMEBIRTH": 58, "MEMBERREL": 102, "MEMBERHASH": 102, "DROPMEMBERS": 1, "SETHASH": 3, "DROPDIGEST": 3, "SETACCT": 1, "DROPACCT": 1, "KEYBLOB": 1, "KEYLINK": 1, "DROPKEY": 1,
         "EXCLBLOB": 1, "EXCLLINK": 2, "DROPEXCL": 1, "CLASSREL": 1, "DROPCLASS": 1}      # PN1: the excluded map (A335, A336) a blob and a link per row, the class (A350) a class-membership row
HELD_BY_ACTION = {"attestation": 2, "key-bind": 1, "dual-audit-record": 1, "dual-audit-b-record": 1}
KEY_TEXT = "TEST-MASTER-KEY 2026-09-07 3ab5b42af26340d6ab5c2784a5f9de7469b6683649a96b3ca9af74b57c752f97"
REAL = os.path.exists(HELD)

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-ky1-test-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def load_tool():
    spec = importlib.util.spec_from_file_location("ky1_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
STATE = {}
OLD_MESSAGE = "owner is key-bound: the gate accepts no act without a valid signature from its bound key, verified live as of the act's deciding time"


def synthetic_world():
    """A SMALL held world with one of each row the part reads and a second attestation that shares file names with the first, in the held world's own shapes (the values are the held world's; the envelope is reduced to what a row needs): used by every fixture, and by the
    real-run tests when the held world's file is not on this machine."""
    def row(seq, actor, action, obj, target, rule, payload, **kw):
        r = {"record_id": "rec_%d" % seq, "seq": seq, "actor": actor, "action": action, "object": obj, "target": target, "rule_cited": rule, "payload": payload}
        r.update(kw)
        return r
    excl = {"planning/vm/" + "gov" + "osfs/": "the guest kernel module"}
    return [row(1, "owner", "FOUND-STORE", "event-store", None, "BOOT-INT", {"ground": "master store"}),
            row(2, "PC_RUNTIME", "GRANT", "grant:founding-openness", None, "BOOT-INT", {"kind": "grant", "polarity": "+", "grantee": "*", "actions": "*", "info": "*", "space": "space:root", "enforcement": "inert", "text": "the founding openness"}),
            row(3, "SYSTEM", "attestation", "engine", None, "BOOT-INT", {"kind": "attestation", "set_digest": "sha256:aa", "members": {"bridge/a.py": "sha256:b1", "bridge/b.py": "sha256:b2", "kernel/c.py": "sha256:b3"}, "excluded": dict(excl)}),
            row(4, "owner", "key-bind", "owner", None, "KEY-LAW-BIND", {"account": "owner", "public_key": KEY_TEXT, "kind": "key-bind", "class": "LAW"}),
            row(5, "SYSTEM", "op-refused", None, "owner", "SIGN-LAW", {"op": "CREATE-INFO", "message": OLD_MESSAGE, "draft": {"actor": "owner", "action": "CREATE-INFO", "object": "w4-door-check-unsigned", "rule_cited": "ROOT-NEG-5"}}, refused=True),
            row(6, "SYSTEM", "dual-audit-record", None, None, "SOP", {"ref_seq": 5, "ref_action": "op-refused", "digest": "4d8fed7cc273decb", "stream": "dual-audit"}),
            row(7, "SYSTEM", "dual-audit-b-record", None, None, "SOP", {"ref_seq": 5, "ref_action": "op-refused", "digest": "4d8fed7cc273decb", "stream": "dual-audit-b"}),
            row(8, "PC_RUNTIME", "GRANT", "grant:founding-openness", None, "BOOT-INT", {"kind": "grant", "polarity": "+", "grantee": "*", "actions": "*", "info": "*", "space": "space:root", "enforcement": "inert", "text": "the founding openness"}),
            row(9, "SYSTEM", "attestation", "engine", None, "BOOT-INT", {"kind": "attestation", "set_digest": "sha256:cc", "members": {"bridge/a.py": "sha256:b1", "bridge/b.py": "sha256:b9", "kernel/d.py": "sha256:b4"}, "excluded": dict(excl)})]


def wrap(rows, label="test-copy"):
    return TG.h1_wrap(rows, label)


def new_plan(wrows, **kw):
    return TG.ky1_plan(wrap(wrows), STATE["app_rows"], EXPECT["first_id"], **kw)


def ky1_run(wrows, plan=None, tag="fx"):
    """A fixture: the plan over the copy, the table, the scratch run. -> (dir, plan, out (text, trail, doc), cas)."""
    d = scratch_dir()
    plan = plan or new_plan(wrows)
    cas = os.path.join(d, "blobs")
    TG.ky1_cas_write(plan, cas)
    out = TG.h1_run(wrap(wrows), TG.render_ky1_table(plan, ["fixture"]), d, tag) if plan["lines"] else None
    return d, plan, out, cas


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    if REAL:
        held_copy = os.path.join(d, "held-copy.jsonl")
        shutil.copyfile(HELD, held_copy)
        assert hashlib.md5(read(held_copy)).hexdigest() == HELD_MD5, "the scratch copy is not the held world"
        wrows = TG.h1_read_world(held_copy)
    else:
        held_copy = None
        wrows = synthetic_world()
    doc = TG.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = TG.read_appendix(APPENDIX)
    wdoc = wrap(wrows, "held-world-copy")
    plan = TG.ky1_plan(wdoc, app_rows, EXPECT["first_id"], expect_held=HELD_BY_ACTION if REAL else None, pack_rows=TG.all_rows(doc))
    h1p = TG.h1_plan(wdoc, wrap([]), app_rows, EXPECT["h1_first"], expect_held=TG.H1_EXPECT_HELD if REAL else None, expect_grants=2 if REAL else None)
    table = TG.render_ky1_table(plan, ["x"])
    premise_text = TG.render_h1_table(h1p, ["x"], "W")
    cas = os.path.join(d, "blobs")
    TG.ky1_cas_write(plan, cas)
    STATE.update(dir=d, copy=copy_path, held_copy=held_copy, doc=doc, app_rows=app_rows, plan=plan, h1p=h1p, table=table, premise_text=premise_text, wdoc=wdoc, cas=cas, wrows=wrows)
    STATE["r1"] = TG.h1_run(wdoc, table, os.path.join(d, "run1"), "ky1")
    STATE["r2"] = TG.h1_run(wdoc, table, os.path.join(d, "run2"), "ky1")
    STATE["prem"] = TG.h1_run(wdoc, premise_text + "\n" + table, os.path.join(d, "run-premise"), "premise")
    b1 = [read(os.path.join(d, "run1", "ky1-run", f)) for f in ("pack-out.json", "trail.jsonl")]
    b2 = [read(os.path.join(d, "run2", "ky1-run", f)) for f in ("pack-out.json", "trail.jsonl")]
    STATE["eq"] = (b1 == b2, "equal")
    STATE["verify"] = TG.verify_ky1_run(wdoc, STATE["r1"][2], STATE["r1"][1], plan, STATE["eq"], (True, "x"), STATE["prem"], cas, h1p)


def rows_of(doc):
    return TG.all_rows(doc)


def out_doc():
    return copy.deepcopy(STATE["r1"][2])


def trail_of():
    return STATE["r1"][1]


def findings(doc_out, rin=None, trail=None, plan=None, cas=None, h1=None):
    return TG.ky1_world_findings(rows_of(rin or STATE["wdoc"]), rows_of(doc_out), trail or trail_of(), plan or STATE["plan"], cas or STATE["cas"], h1)


def has(problems, *prefixes):
    return [p for p in problems if p.startswith(prefixes)]


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(out=None, *extra, held=None):
    a = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--table2", TABLE2, "--apply-check-rulings",
         "--held-world", held or STATE["held_copy"] or os.path.join(STATE["dir"], "no-held-world.jsonl")]
    if out:
        a += ["--out", out]
    return a + list(extra)


def at(doc, pred):
    """(the records list of the step, the index) of the first row satisfying pred."""
    for st in doc["steps"]:
        for k, r in enumerate(st["records"]):
            if pred(r):
                return st["records"], k
    raise StopIteration("no such row")


def world_row(rows, action, n=0):
    return [r for r in rows if r.get("action") == action][n]


class TestK0Static(unittest.TestCase):
    def test_source_carries_the_header_opens_no_plans_path_and_no_old_estate_name(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"))
        self.assertNotIn("planning" + "/", src)
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_this_module_carries_no_old_estate_name_outside_the_built_paths(self):
        src = read(os.path.abspath(__file__)).decode("utf-8")
        body = src.replace('"gov" + "-lab", "gov" + "os-w4"', "")
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", body, re.I))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        if REAL:
            self.assertEqual(len(STATE["wrows"]), EXPECT["world_rows"])

    def test_the_constants_are_the_rulings(self):
        for r in (":8400", ":8410", ":8415"):
            self.assertIn(r, TG.KY1_RULING)
        self.assertIn(":8458", TG.KY1_LINK_RULING)
        self.assertEqual(TG.KY1_FORM, TG.H1_FORM)
        self.assertEqual(sorted(TG.KY1_AIDS), ["A335", "A336", "A338", "A339", "A340", "A341", "A345", "A349", "A350", "A352"])      # PN1: A335, A336 and A350 moved in from the stays
        self.assertEqual(sorted(TG.KY1_POINTER_AIDS), ["A343", "A347"])
        self.assertEqual(sorted(TG.KY1_STAY_AIDS), [])      # PN1: nothing stays in the payload any more
        self.assertEqual((TG.KY1_HASH_KEY, TG.KY1_MEMBERS_PARAM, TG.KY1_KEY_PATHNAME, TG.KY1_MEMBER_FIELD), ("hash", "members", "public_key", "target"))
        self.assertEqual((TG.KY1_AFTER_V1, TG.V1_AFTER_H1 + 52), (EXPECT["v1_last"], EXPECT["v1_last"]))
        self.assertEqual(TG.KY1_EXPECT_HELD, HELD_BY_ACTION)
        self.assertGreater(TG.KY1_BLOB_HOLD, len(KEY_TEXT))
        self.assertEqual(TG.TYPE_HASH, "hash")

    def test_the_labels_hold_no_separator_the_written_form_refuses(self):
        lf = TG._load("ky1_test_line_form", "line_form.py")
        for n in (TG.pname(TG.KY1_MEMBERS_PARAM), TG.pname(TG.KY1_KEY_PATHNAME)):
            self.assertIsNone(lf._check_name(n), n)
        for ln in STATE["plan"]["lines"]:
            if ln["kind"] == "NAMEBIRTH":
                self.assertIsNone(lf._check_name(ln["ref"]), ln["ref"])
        for e in STATE["plan"]["entries"]:
            self.assertIsNone(lf._check_name(e["bname"]))

    def test_the_flag_refuses_a_missing_input_a_check_run_and_a_second_part(self):
        d = scratch_dir()
        base = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--out", d, "--apply-check-rulings", "--ky1"]
        rc, out = run_cli(*base)
        self.assertEqual((rc, "--table2" in out), (2, True))
        rc, out = run_cli(*(base + ["--table2", TABLE2]))
        self.assertEqual(rc, 2)
        self.assertIn("--held-world", out)
        rc, out = run_cli(*(cli_args(d) + ["--ky1", "--check"]))
        self.assertEqual(rc, 2)
        self.assertIn("--check", out)
        for other in ("--g1", "--h1", "--v1", "--names", "--links", "--r2"):
            rc, out = run_cli(*(cli_args(d) + ["--ky1", other]))
            self.assertEqual(rc, 2, other)
            self.assertIn("goes alone", out)

    def test_the_tool_changed_only_by_addition_the_earlier_functions_and_constants_are_what_they_were(self):
        for name in ("g1_plan", "g1_command", "g1_chain", "h1_plan", "h1_command", "h1_run", "v1_plan", "v1_command", "v1_chain", "r2_plan", "r1_plan", "b1_plan", "n1_plan", "links_command", "inputs_command", "blobs_command", "templates_command",
                     "opkeys_command", "o1_command", "i1_command", "names_command", "run_scratch", "main"):
            self.assertTrue(callable(getattr(TG, name)), name)
        self.assertEqual((TG.G1_RULING[:5], TG.B1_RULING, TG.R1_RULING, TG.R2_FIELD_KEY, TG.H1_RULING[:5], TG.V1_RULING[:5]), (":8275", ":8434 (1)", ":8272", "field", ":8278", ":8403"))
        self.assertEqual((TG.BLOB_ACT, TG.PARAM_ACT, TG.FOUND_ACT, TG.REL_ACTION, TG.VALUE_KEY, TG.ON_KEY, TG.CONTENT_KEY, TG.B1_HASH_LEN, TG.GEOMETRY), ("found-blob", "parameter", "found-name", "CREATE-RELATIONSHIP", "value", "on", "content", 12, "IN"))

    def test_no_new_use_of_the_word_cell_in_the_part(self):
        src = read(TOOL).decode("utf-8")
        a = src.index("PART FIVE-K (AWIG-REFOUND-KY1)")
        b = src.index("PART SIX (AWIG-REFOUND-N1)")
        self.assertIsNone(re.search(r"\bcell\b", src[a:b], re.I))
        self.assertIsNone(re.search(r"\bcell\b", read(os.path.abspath(__file__)).decode("utf-8"), re.I))

    def test_the_hash_word_is_the_one_the_lift_plan_lists_among_the_interim_words(self):
        s6 = [f for f in os.listdir(os.path.join(REPO, "planning", "exec")) if f.startswith("AWIG-REFOUND-S6-")]
        if not s6:
            self.skipTest("the lift plan is not in this tree")
        text = read(os.path.join(REPO, "planning", "exec", s6[0])).decode("utf-8")
        self.assertIn("geometry, order, refused, hash, value", text)

    def test_the_appendix_holds_the_seven_lines_the_two_pointers_and_the_two_stays_as_the_plan_names_them(self):
        for table in (TG.KY1_AIDS, TG.KY1_POINTER_AIDS, TG.KY1_STAY_AIDS):
            for aid, (act, field) in table.items():
                row = STATE["app_rows"][aid]
                self.assertEqual((row[2], row[3]), (act, field), aid)
        self.assertEqual(STATE["app_rows"]["A349"][7], "becomes a row linking two things")
        self.assertEqual(STATE["app_rows"]["A352"][7], "stays in the payload")
        self.assertEqual(STATE["app_rows"]["A343"][7], "my ruling: stays")


class TestK1Premises(unittest.TestCase):
    def setUp(self):
        if not REAL:
            self.skipTest("the held world's record file is not on this machine")

    def test_the_held_world_is_the_one_the_census_read(self):
        self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)
        self.assertEqual(hashlib.md5(read(STATE["held_copy"])).hexdigest(), HELD_MD5)

    def test_the_four_row_kinds_stand_at_their_positions_with_their_keys(self):
        rows = STATE["wrows"]
        by = {}
        for i, r in enumerate(rows):
            by.setdefault(r["action"], []).append(i + 1)
        self.assertEqual(dict((a, len(by.get(a, []))) for a in HELD_BY_ACTION), HELD_BY_ACTION)
        self.assertEqual((by["attestation"], by["key-bind"], by["dual-audit-record"], by["dual-audit-b-record"]), ([163, 388], [164], [166], [167]))
        for i in (162, 387):
            self.assertEqual(sorted(rows[i]["payload"]), ["excluded", "kind", "members", "set_digest"])
        self.assertEqual(sorted(rows[163]["payload"]), ["account", "class", "kind", "public_key"])
        for i in (165, 166):
            self.assertEqual(sorted(rows[i]["payload"]), ["digest", "ref_action", "ref_seq", "stream"])

    def test_the_members_are_forty_eight_and_fifty_four_with_a_hash_each_and_twenty_one_equal_pairs(self):
        a, b = STATE["wrows"][162]["payload"]["members"], STATE["wrows"][387]["payload"]["members"]
        self.assertEqual((len(a), len(b)), EXPECT["members"])
        self.assertEqual((len(set(a) | set(b)), len(set(a) & set(b)), sum(1 for k in a if k in b and a[k] == b[k])), (EXPECT["distinct_names"], 48, 21))
        for h in list(a.values()) + list(b.values()):
            self.assertRegex(h, r"^sha256:[0-9a-f]{64}$")
        self.assertNotEqual(STATE["wrows"][162]["payload"]["set_digest"], STATE["wrows"][387]["payload"]["set_digest"])

    def test_the_digests_the_account_and_the_key_are_as_the_plan_reads_them(self):
        rows = STATE["wrows"]
        self.assertEqual((rows[165]["payload"]["digest"], rows[166]["payload"]["digest"]), ("4d8fed7cc273decb", "4d8fed7cc273decb"))
        self.assertEqual((rows[165]["payload"]["ref_seq"], rows[166]["payload"]["ref_seq"]), (165, 165))
        k = rows[163]
        self.assertEqual((k["object"], k["target"], k["payload"]["account"], k["payload"]["public_key"], k["payload"]["class"]), ("owner", None, "owner", KEY_TEXT, "LAW"))
        self.assertEqual((len(KEY_TEXT), len(KEY_TEXT.encode("utf-8"))), (91, 91))

    def test_none_of_the_four_row_kinds_is_in_the_pack_and_no_member_name_is_born_or_used_in_the_copy(self):
        acts = set(r["action"] for r in TG.all_rows(STATE["doc"]))
        for a in HELD_BY_ACTION:
            self.assertNotIn(a, acts)
        self.assertEqual(STATE["plan"]["pack_hits"], dict((a, 0) for a in HELD_BY_ACTION))
        born, used = TG.h1_names_of(STATE["wrows"])
        names = set(STATE["wrows"][162]["payload"]["members"]) | set(STATE["wrows"][387]["payload"]["members"])
        self.assertEqual((names & born, names & used), (set(), set()))
        self.assertNotIn("IN-PACK", [t for t, x in STATE["plan"]["listed"]])

    def test_every_member_name_and_hash_is_a_name_and_a_detail_of_the_written_form_and_the_slash_is_what_t3s_test_refuses(self):
        names = set(STATE["wrows"][162]["payload"]["members"]) | set(STATE["wrows"][387]["payload"]["members"])
        for n in names:
            self.assertTrue(TG.ky1_name_ok(n), n)
            self.assertFalse(TG.NAME_RE.match(n), n)
        for i in (162, 387):
            for h in STATE["wrows"][i]["payload"]["members"].values():
                self.assertTrue(TG.ky1_detail_ok(h))
        self.assertFalse(TG.ky1_name_ok("a b"))
        self.assertFalse(TG.ky1_name_ok("@x"))
        self.assertFalse(TG.ky1_detail_ok("a_b"))

    def test_the_excluded_map_and_the_class_are_in_c4s_table_two_and_are_written_now_not_left_in_the_payload(self):
        """PN1 (archi :8512 (7)): A336 (with its container A335) and A350 were listed as values that decide nothing and left in the payload; they are now a blob and a class-membership row, and every line that names them is a line of the plan."""
        t2 = [l.split("\t") for l in read(TABLE2).decode("utf-8").split("\n") if l.startswith("A") and "\t" in l]
        by = dict((c[0], (c[1], c[2], c[9])) for c in t2)
        self.assertEqual(by["A336"][:2], ("attestation", "excluded.<file>"))
        self.assertEqual(by["A350"][:2], ("key-bind", "class"))
        self.assertEqual((by["A336"][2], by["A350"][2]), ("DECIDES NOTHING", "DECIDES NOTHING"))
        for aid in (set(TG.KY1_AIDS) | set(TG.KY1_POINTER_AIDS)) - {"A335", "A336", "A350"}:
            self.assertNotIn(aid, by, aid)
        self.assertEqual(TG.KY1_STAY_AIDS, {})
        self.assertFalse([t for t, x in STATE["plan"]["listed"] if t == "TABLE2-STAYS"])
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "EXCLUDED" and "A336" in x and "BLOB" in x])
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "CLASS" and "A350" in x and "class:LAW" in x])
        named = set(a for ln in STATE["plan"]["lines"] for a in ln["aids"])
        self.assertTrue({"A335", "A336", "A350"} <= named)

    def test_the_appendix_ids_and_the_object_the_attestations_share(self):
        self.assertEqual(set(r["object"] for r in (STATE["wrows"][162], STATE["wrows"][387])), {"engine"})
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "ATT-IDENTITY"])


class TestK2Table(unittest.TestCase):
    def test_the_table_checks_clean_and_conserves(self):
        P = STATE["plan"]
        self.assertEqual(TG.check_ky1_table_text(STATE["table"], P, STATE["app_rows"]), [])
        self.assertEqual(TG.ky1_generation_conservation(P), [])

    def test_the_ids_follow_v1s_and_are_contiguous(self):
        ids = [int(l["lid"][1:]) for l in STATE["plan"]["lines"]]
        self.assertEqual(ids, list(range(EXPECT["first_id"], EXPECT["first_id"] + len(ids))))
        if REAL:
            self.assertEqual((ids[0], ids[-1], len(ids)), (EXPECT["first_id"], EXPECT["last_id"], EXPECT["lines"]))
        h = [int(l["lid"][1:]) for l in STATE["h1p"]["lines"]]
        self.assertTrue(max(h) < min(ids))

    def test_the_first_id_is_the_one_after_v1s_last_line_and_the_chain_ends_at_g1s_last(self):
        d = scratch_dir()
        table2 = TG.b1_read_table2(TABLE2, STATE["app_rows"])
        res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True)
        app_rows, app_counts = TG.read_appendix(APPENDIX)
        t2 = TG.make_plan(STATE["doc"], TG.first_half(res, app_rows, app_counts), master_form=True)
        c = TG.v1_chain(STATE["doc"], t2, STATE["app_rows"], table2, TABLE2, STATE["copy"], PATHS, os.path.join(d, "chain"))
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the old last id of the chain (g1's last, 3021). The guard: the line below takes this part's first id from the chain's own last id (or v1's last, whichever is later) and holds it at EXPECT first_id; g1's own contiguity check stands in test_awigos_refound_g1_the_grant.py.
        self.assertEqual(max(c["last_id"], TG.KY1_AFTER_V1) + 1, EXPECT["first_id"])
        ov = TG.ky1_overlap(TG.all_rows(c["prev"]), STATE["app_rows"], STATE["h1p"])
        self.assertEqual(len(ov), 10)
        self.assertEqual([o for o in ov if o[3] or o[4] or o[5]], [])

    def test_every_line_has_its_comment_naming_the_appendix_ids_and_the_ruling(self):
        text = STATE["table"].split("\n")
        for ln in STATE["plan"]["lines"]:
            k = text.index(ln["text"])
            m = TG.H1_COMMENT_RE.match(text[k - 1])
            self.assertTrue(m and m.group(1) == ln["lid"], ln["lid"])
            self.assertEqual((m.group(5), m.group(6)), (TG.KY1_TREAT[ln["kind"]], ln["ruling"]))
            for a in (m.group(2).split() if m.group(2) != "-" else []):
                self.assertIn(a, STATE["app_rows"])

    def test_the_lines_name_exactly_the_ten_ids_and_none_of_the_pointers(self):
        named = set(a for ln in STATE["plan"]["lines"] for a in ln["aids"])
        self.assertEqual(named, set(TG.KY1_AIDS))
        self.assertEqual(named & (set(TG.KY1_POINTER_AIDS) | set(TG.KY1_STAY_AIDS)), set())
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "REF-SEQ" and "A343" in x and "A347" in x])

    def test_lines_by_kind_are_the_designs(self):
        k = {}
        for ln in STATE["plan"]["lines"]:
            k[ln["kind"]] = k.get(ln["kind"], 0) + 1
        if REAL:
            self.assertEqual(k, KINDS)
        self.assertEqual(k["MEMBERREL"], k["MEMBERHASH"])
        self.assertEqual(sum(1 for ln in STATE["plan"]["lines"] if ln["kind"] == "MEMBERREL"), sum(len(STATE["wrows"][i]["payload"]["members"]) for i in STATE["plan"]["att"]))

    def test_the_condition_of_every_insert_line_holds_on_exactly_its_anchor_row(self):
        for ln in STATE["plan"]["lines"]:
            if ln["where"] and ln["anchor"] is not None:
                parsed = TG.rule_table.parse_table(ln["text"])[0]
                self.assertEqual([i for i, r in enumerate(STATE["wrows"]) if TG.rule_table.condition_holds(parsed, r)], [ln["anchor"]], ln["lid"])

    def test_no_condition_reads_a_key_an_earlier_part_drops(self):
        for ln in STATE["plan"]["lines"]:
            for key in ("payload.kind", "payload.stream", "payload.ref_action"):
                self.assertNotIn(key, ln["text"].split(" THEN ")[0], ln["lid"])

    def test_the_plan_refuses_what_it_must(self):
        W = copy.deepcopy(synthetic_world())
        cases = (
            ("members name with a copy mark", lambda w: world_row(w, "attestation")["payload"]["members"].update({"@x.py": "sha256:z1"}), "written form"),
            ("members name with a space", lambda w: world_row(w, "attestation")["payload"]["members"].update({"a b.py": "sha256:z1"}), "written form"),
            ("a hash with an underscore", lambda w: world_row(w, "attestation")["payload"]["members"].update({"q.py": "sha256_z1"}), "not a detail"),
            ("a payload holding the interim key", lambda w: world_row(w, "attestation")["payload"].update(hash="x"), "interim key"),
            ("an audit digest with a separator", lambda w: world_row(w, "dual-audit-record")["payload"].update(digest="a b"), "not a detail"),
            ("an account that is not a name", lambda w: world_row(w, "key-bind")["payload"].update(account="a;b"), "not a name"),
            ("a target that is not the account", lambda w: world_row(w, "key-bind").update(target="someone"), "overwrite"),
            ("a key that is not text", lambda w: world_row(w, "key-bind")["payload"].update(public_key=12), "STOP (c)"),
            ("a key that begins with @", lambda w: world_row(w, "key-bind")["payload"].update(public_key="@key"), "STOP (c)"),
            ("a payload that is not a dict", lambda w: world_row(w, "dual-audit-record").update(payload=[1]), "no payload dict"),
        )
        for what, mod, why in cases:
            W2 = copy.deepcopy(W)
            mod(W2)
            with self.assertRaises(TG.Refusal, msg=what) as cm:
                new_plan(W2)
            self.assertIn(why, str(cm.exception), what)
        with self.assertRaises(TG.Refusal) as cm:
            new_plan(W, blob_hold=10)
        self.assertIn("STOP (c)", str(cm.exception))
        self.assertIn("longer than a scratch blob row holds", str(cm.exception))

    def test_the_plan_refuses_a_held_world_that_is_not_the_one_driven_and_an_appendix_that_is_not_the_one_cut_for(self):
        W = synthetic_world()
        with self.assertRaises(TG.Refusal):
            new_plan(W, expect_held=dict(HELD_BY_ACTION, attestation=3))
        for aid in ("A339", "A343", "A350"):
            app = dict(STATE["app_rows"])
            app[aid] = list(app[aid])
            app[aid][3] = "other"
            with self.assertRaises(TG.Refusal, msg=aid):
                TG.ky1_plan(wrap(W), app, 1)

    def test_two_attestation_rows_no_condition_can_tell_apart_are_refused_by_name(self):
        W = synthetic_world()
        W.append(copy.deepcopy(W[8]))
        with self.assertRaises(TG.Refusal) as cm:
            new_plan(W)
        self.assertIn("cannot be told apart", str(cm.exception))


class TestK3Shape(unittest.TestCase):
    def setUp(self):
        self.old = STATE["wrows"]
        self.out = rows_of(STATE["r1"][2])
        self.o2n, self.ins = TG.h1_align(len(self.old), trail_of())

    def test_the_attestation_rows_lose_members_and_set_digest_and_carry_the_hash_and_keep_the_rest(self):
        for i in STATE["plan"]["att"]:
            old, new = self.old[i]["payload"], self.out[self.o2n[i]]["payload"]
            self.assertNotIn("members", new)
            self.assertNotIn("set_digest", new)
            self.assertEqual(new["hash"], old["set_digest"])
            self.assertNotIn("excluded", new)      # PN1: the excluded map is a blob and a link now
            self.assertEqual(new["kind"], old["kind"])
            self.assertEqual(sorted(new), ["hash", "kind"])

    def test_each_member_is_one_link_row_and_one_hash_row_after_its_attestation_in_the_files_own_order(self):
        for i in STATE["plan"]["att"]:
            pos = self.o2n[i]
            aft = sorted(x[0] for x in TG.h1_inserted_after(self.ins, pos))
            mem = self.old[i]["payload"]["members"]
            self.assertEqual(len(aft), 2 * len(mem) + (2 if i == STATE["plan"]["excl_rows"][0] else 1))      # PN1: after the members, the excluded map's blob (the first row only) and its link
            for n, (f, h) in enumerate(mem.items()):
                rel, par = self.out[aft[2 * n]], self.out[aft[2 * n + 1]]
                self.assertEqual((rel["action"], rel["object"], rel["target"], rel["payload"]), ("CREATE-RELATIONSHIP", "engine", f, {"geometry": "IN"}))
                self.assertEqual((par["action"], par["object"], par["target"], par["payload"]), ("parameter", "engine", "param:members", {"on": f, "value": h, "field": "target"}))
            self.assertEqual(aft, list(range(pos + 1, pos + 1 + len(aft))))

    def test_the_hash_parameter_name_is_born_once_typed_hash_and_the_key_name_typed_reference(self):
        births = [r for r in self.out if r["action"] == "found-name" and r["object"] in ("param:members", "param:public_key")]
        self.assertEqual(sorted((r["object"], r["payload"]["type"]) for r in births), [("param:members", "hash"), ("param:public_key", "reference")])

    def test_every_member_file_name_is_born_once_untyped_before_its_first_use(self):
        names = set()
        for i in STATE["plan"]["att"]:
            names |= set(self.old[i]["payload"]["members"])
        for n in names:
            b = [j for j, r in enumerate(self.out) if r["action"] == "found-name" and r["object"] == n]
            self.assertEqual(len(b), 1, n)
            self.assertNotIn("payload", self.out[b[0]])
            use = [j for j, r in enumerate(self.out) if r["action"] == "CREATE-RELATIONSHIP" and r["target"] == n]
            self.assertTrue(use and min(use) > b[0], n)

    def test_names_shared_by_both_attestations_are_born_before_the_first_and_not_again_before_the_second(self):
        a, b = STATE["plan"]["att"][0], STATE["plan"]["att"][1]
        shared = set(self.old[a]["payload"]["members"]) & set(self.old[b]["payload"]["members"])
        self.assertTrue(shared)
        pos_b = self.o2n[b]
        before_b = [self.out[x[0]]["object"] for x in TG.h1_inserted_before(self.ins, pos_b)]
        self.assertEqual(set(before_b) & shared, set())
        self.assertEqual(set(before_b), (set(self.old[b]["payload"]["members"]) - set(self.old[a]["payload"]["members"])))

    def test_the_audit_rows_carry_the_digest_as_the_hash_and_keep_the_pointer(self):
        for act in ("dual-audit-record", "dual-audit-b-record"):
            i = next(k for k, r in enumerate(self.old) if r["action"] == act)
            new = self.out[self.o2n[i]]["payload"]
            self.assertEqual(new["hash"], self.old[i]["payload"]["digest"])
            self.assertNotIn("digest", new)
            self.assertEqual(new["ref_seq"], self.old[i]["payload"]["ref_seq"])
            self.assertEqual(sorted(new), ["hash", "ref_action", "ref_seq", "stream"])

    def test_the_key_bind_row_takes_the_account_as_its_target_and_loses_account_and_key(self):
        i = STATE["plan"]["key_rows"][0]
        new = self.out[self.o2n[i]]
        self.assertEqual((new["target"], new["object"], new["actor"]), ("owner", "owner", "owner"))
        self.assertEqual(sorted(new["payload"]), ["kind"])      # PN1: the class left the payload for a class-membership row
        self.assertNotIn("class", new["payload"])

    def test_the_key_is_one_blob_with_one_link_row_after_both_births(self):
        i = STATE["plan"]["key_rows"][0]
        pos = self.o2n[i]
        aft = sorted(x[0] for x in TG.h1_inserted_after(self.ins, pos))
        self.assertEqual(len(aft), 3)      # the blob, its link and (PN1) the class-membership row
        blob, link = self.out[aft[0]], self.out[aft[1]]
        bn = "blob:" + hashlib.sha256(KEY_TEXT.encode("utf-8")).hexdigest()[:12]
        self.assertEqual((blob["action"], blob["object"], blob["payload"]), ("found-blob", bn, {"content": KEY_TEXT}))
        self.assertEqual((link["action"], link["object"], link["target"], link["payload"]), ("parameter", "owner", "param:public_key", {"value": bn}))
        self.assertTrue(pos < aft[1] and aft[0] < aft[1])
        cls = self.out[aft[2]]
        self.assertEqual((cls["action"], cls["object"], cls["target"], cls["payload"]), ("CREATE-RELATIONSHIP", "owner", "class:LAW", {"geometry": "IN"}))      # PN1: A350 as T4's class-membership form
        self.assertEqual(sorted(os.listdir(STATE["cas"])), sorted([hashlib.sha256(KEY_TEXT.encode("utf-8")).hexdigest(), excluded_hash()]))      # the key's file and (PN1) the excluded map's

    def test_every_row_the_lines_do_not_touch_is_byte_equal_and_the_grant_records_stay(self):
        touched = set(i for ln in STATE["plan"]["lines"] for i in ln["carry"])
        for i, r in enumerate(self.old):
            if i not in touched:
                self.assertEqual(self.out[self.o2n[i]], r)
        for r in self.old:
            if r["action"] == "GRANT":
                self.assertIn(r, self.out)

    def test_nothing_of_the_old_values_is_left_in_any_payload_and_no_row_holds_two_details(self):
        for r in self.out:
            p = r.get("payload") or {}
            for k in ("members", "set_digest", "digest", "account", "public_key"):
                self.assertNotIn(k, p)
            if r.get("action") in ("attestation", "dual-audit-record", "dual-audit-b-record"):
                self.assertEqual(sum(1 for k in ("hash",) if k in p), 1)

    def test_the_part_writes_no_id_no_time_and_no_row_for_the_pointer(self):
        for ln in STATE["plan"]["lines"]:
            self.assertNotIn("ref_seq", ln["text"])
            self.assertNotIn("record_time", ln["text"])
            self.assertNotIn("occurrence_time", ln["text"])
            self.assertNotIn("record_id", ln["text"])
        for r in self.out:
            if r.get("action") in ("dual-audit-record", "dual-audit-b-record"):
                self.assertIn("ref_seq", r["payload"])


class TestK4Checks(unittest.TestCase):
    def test_every_check_passes(self):
        res, counts = STATE["verify"]
        self.assertEqual([n for n, ok, d in res if not ok], [])
        self.assertGreaterEqual(len(res), 11)

    def test_the_counts_are_the_held_worlds(self):
        c = STATE["verify"][1]
        k = lambda s: next(v for kk, v in c.items() if kk.startswith(s))
        if REAL:
            self.assertEqual(k("attestation members"), "102 / 102 / 102 / 102")
            self.assertEqual(c["set digests carried"], 2)
            self.assertEqual((k("A341"), k("A345")), ("1 / 1", "1 / 1"))
            self.assertEqual(k("key-bind rows"), "1 / 1 / 1 / 1 / 1")
            self.assertEqual(k("payload keys of the four"), "H1 7, KY1 11, S6 2")      # PN1: excluded (2) and class (1) are KY1's now; nothing STAYS
            self.assertEqual(k("attestation excluded maps"), "2 / 2 / 2")
            self.assertEqual(k("key-bind class"), "1 / 1")
        self.assertEqual((k("inserted rows of this part"), k("payload keys no one places")), (0, 0))

    def test_the_designed_check_the_old_members_with_their_hashes_and_the_old_key_against_their_rows_and_the_blob(self):
        old, new = STATE["wrows"], rows_of(STATE["r1"][2])
        for i in STATE["plan"]["att"]:
            j = next(k for k, r in enumerate(new) if r["action"] == "attestation" and r["payload"].get("hash") == old[i]["payload"]["set_digest"])
            members = {}
            k = j + 1
            while k < len(new) and new[k]["action"] in ("CREATE-RELATIONSHIP", "parameter", "found-blob"):
                if new[k]["action"] == "parameter" and new[k]["target"] == "param:members":
                    members[new[k]["payload"]["on"]] = new[k]["payload"]["value"]
                k += 1
            self.assertEqual(members, old[i]["payload"]["members"])
        i = STATE["plan"]["key_rows"][0]
        j = next(k for k, r in enumerate(new) if r["action"] == "key-bind")
        self.assertEqual(new[j]["target"], old[i]["payload"]["account"])
        bn = new[j + 2]["payload"]["value"]
        blob = next(r for r in new if r["action"] == "found-blob" and r["object"] == bn)
        self.assertEqual(blob["payload"]["content"].encode("utf-8"), old[i]["payload"]["public_key"].encode("utf-8"))
        self.assertEqual(bn, "blob:" + hashlib.sha256(old[i]["payload"]["public_key"].encode("utf-8")).hexdigest()[:12])

    def test_two_runs_are_byte_equal(self):
        self.assertTrue(STATE["eq"][0])

    def test_the_premise_run_gives_the_design_with_h1s_lines_and_this_parts_in_one_run(self):
        prem = STATE["prem"]
        self.assertEqual(prem[1][0]["dead_lines"], [])
        self.assertEqual(findings(prem[2], trail=prem[1], h1=STATE["h1p"])[1], [])
        n_h1 = sum(len(ln["carry"]) for ln in STATE["h1p"]["lines"] if ln["where"] is not None)
        n_ky = sum(len(ln["carry"]) for ln in STATE["plan"]["lines"] if ln["where"] is not None)
        self.assertEqual(prem[1][0]["rows_out"], len(STATE["wrows"]) + n_h1 + n_ky)
        self.assertTrue(TG.ky1_same_effect(prem[1], trail_of(), STATE["plan"]["lines"]))
        att = next(r for r in rows_of(prem[2]) if r["action"] == "attestation")
        self.assertEqual(sorted(att["payload"]), ["hash"])      # PN1: the excluded map left the payload

    def test_the_inputs_are_unchanged_by_the_runs(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        if REAL:
            self.assertEqual(hashlib.md5(read(STATE["held_copy"])).hexdigest(), HELD_MD5)
            self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)

    def test_the_run_has_no_dead_line_no_inert_line(self):
        s = STATE["r1"][1][0]
        self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))
        self.assertEqual((s["rows_cut"], s["rows_folded"], s["steps_left_empty"]), (0, 0, 0))

    def test_the_paths_that_left_and_that_came_are_the_designs(self):
        rin, rout = STATE["wrows"], rows_of(STATE["r1"][2])
        gone = TG.translate.payload_paths(rin) - TG.translate.payload_paths(rout)
        self.assertEqual(gone, TG.ky1_expected_gone(rin))
        self.assertTrue((TG.translate.payload_paths(rout) - TG.translate.payload_paths(rin)) <= TG.ky1_allowed_new())
        self.assertIn(("key-bind", "payload.public_key"), gone)
        self.assertIn(("attestation", "payload.set_digest"), gone)

    def test_the_sizes_are_counted_by_command(self):
        left, came, det = TG.ky1_sizes(STATE["plan"])
        self.assertGreater(left, 0)
        self.assertGreater(came, 0)
        self.assertEqual(came, sum(det.values()))

    def test_the_report_and_ledger_name_every_id(self):
        rep = TG.report_ky1(STATE["plan"], {"overlap": TG.ky1_overlap([], STATE["app_rows"], STATE["h1p"]), "counts": STATE["verify"][1]})
        self.assertIn("LISTED FOR archi", rep)
        self.assertIn("OVERLAP: none", rep)
        led = TG.render_ky1_ledger(STATE["plan"], None)
        for aid in list(TG.KY1_AIDS) + list(TG.KY1_POINTER_AIDS) + list(TG.KY1_STAY_AIDS):
            self.assertIn(aid, led)
        self.assertIn("S6's pointer re-map", led)


# ------------------------------------------------------------------------------------------------------------------------------ the plants

def rewrite_blob(out, old_text, new_text):
    """The blob of old_text in an output document becomes new_text, its name, its birth row and every link following from the content."""
    ob = "blob:" + hashlib.sha256(old_text.encode("utf-8")).hexdigest()[:12]
    nb = "blob:" + hashlib.sha256(new_text.encode("utf-8")).hexdigest()[:12]
    for r in rows_of(out):
        if r.get("action") == "found-blob" and r.get("object") == ob:
            r["object"] = nb
            r["payload"]["content"] = new_text
        if r.get("action") == "parameter" and r.get("payload", {}).get("value") == ob:
            r["payload"]["value"] = nb
    return nb


def excluded_hash():
    """The sha256 (the content-addressed file's name) of the compact JSON text of the first attestation row's excluded map in the world under test (PN1, A336)."""
    return hashlib.sha256(TG.b1_text(rows_of(STATE["wdoc"])[STATE["plan"]["excl_rows"][0]]["payload"]["excluded"]).encode("utf-8")).hexdigest()


def table_without(lids):
    """The table text without the given lines and their comments."""
    lines = STATE["table"].split("\n")
    out, skip = [], False
    for k, l in enumerate(lines):
        nxt = lines[k + 1] if k + 1 < len(lines) else ""
        if l.startswith("# ") and any(nxt.startswith(x + " ") for x in lids):
            continue
        if any(l.startswith(x + " ") for x in lids):
            continue
        out.append(l)
    return "\n".join(out)


def plant_one_member_dropped():
    """PLANT 1: one member dropped (its link line and its hash line cut from the table and the run made again) reds (i)."""
    ls = [l for l in STATE["plan"]["lines"] if l["kind"] == "MEMBERREL"]
    ln = ls[2]
    hl = next(l for l in STATE["plan"]["lines"] if l["kind"] == "MEMBERHASH" and l["member"] == ln["member"] and l["anchor"] == ln["anchor"])
    out = TG.h1_run(STATE["wdoc"], table_without([ln["lid"], hl["lid"]]), scratch_dir(), "plant1")
    return has(findings(out[2], trail=out[1])[1], "MECE|")


def plant_one_byte_of_the_key_changed():
    """PLANT 2: one byte of the key changed (the blob holds the key with its last character changed, the name following from the new content) reds (ii)."""
    out = out_doc()
    rewrite_blob(out, KEY_TEXT, KEY_TEXT[:-1] + ("0" if KEY_TEXT[-1] != "0" else "1"))
    return has(findings(out)[1], "REC|", "CAS|")


def plant_pn1_one_byte_of_the_excluded_blob_changed():
    """PN1 PLANT 1 (A2 (v)): one byte of the A336 blob changed (the blob holds the excluded map's text with its last character changed, the name following from the new content) reds the recovery (i): the map does not come back."""
    out = out_doc()
    t = TG.b1_text(rows_of(STATE["wdoc"])[STATE["plan"]["excl_rows"][0]]["payload"]["excluded"])
    rewrite_blob(out, t, t[:-1] + ("0" if t[-1] != "0" else "1"))
    return has(findings(out)[1], "REC|", "CAS|", "MECE|")


def plant_pn1_a_wrong_class_in_the_class_row():
    """PN1 PLANT 2 (A2 (v)): a wrong class in the A350 row (the class-membership row names another class) reds the recovery (i): the class does not come back."""
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "CREATE-RELATIONSHIP" and str(r.get("target")) == "class:LAW")
    recs[k]["target"] = "class:OTHER"
    return has(findings(out)[1], "REC|", "INVENT|", "WHOLE|", "ORDER|")


def plant_pn1_the_excluded_map_left_in_the_payload_and_the_class_left_in_the_payload():
    """PN1 PLANT (beside the plan's two): the excluded map and the class left in the payload beside their rows red the recovery."""
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "attestation")
    recs[k]["payload"]["excluded"] = {"x": "y"}
    r1 = has(findings(out)[1], "REC|", "MECE|", "WHOLE|")
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "key-bind")
    recs[k]["payload"]["class"] = "LAW"
    return r1 and has(findings(out)[1], "REC|", "MECE|", "WHOLE|")


def plant_a_digest_written_as_text():
    """PLANT 3: a digest written as text (the audit record's hash is the sentence 'digest ' and the old value, not the value) reds (ii)."""
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "dual-audit-record")
    recs[k]["payload"]["hash"] = "digest " + recs[k]["payload"]["hash"]
    return has(findings(out)[1], "REC|")


def plant_line_without_comment():
    """PLANT 4: a line without its comment reds (i)."""
    lines = STATE["table"].split("\n")
    k = next(i for i, l in enumerate(lines) if re.match(r"R\d+ IF ", l) and "DROP payload.public_key" in l)
    return TG.check_ky1_table_text("\n".join(lines[:k - 1] + lines[k:]), STATE["plan"], STATE["app_rows"])


def plant_member_hash_changed():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "parameter" and r.get("target") == "param:members")
    h = recs[k]["payload"]["value"]
    recs[k]["payload"]["value"] = h[:-1] + ("0" if h[-1] != "0" else "1")
    return has(findings(out)[1], "REC|", "MECE|")


def plant_two_members_hashes_swapped():
    out = out_doc()
    pars = [r for r in rows_of(out) if r.get("action") == "parameter" and r.get("target") == "param:members"]
    a, b = pars[0]["payload"], pars[1]["payload"]
    a["value"], b["value"] = b["value"], a["value"]
    return has(findings(out)[1], "REC|", "MECE|")


def plant_account_changed():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "key-bind")
    recs[k]["target"] = "someone-else"
    return has(findings(out)[1], "REC|")


def plant_public_key_left_in_the_payload():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "key-bind")
    recs[k]["payload"]["public_key"] = KEY_TEXT
    return has(findings(out)[1], "REC|", "MECE|", "WHOLE|")


def plant_members_left_in_the_payload():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "attestation")
    recs[k]["payload"]["members"] = {}
    return has(findings(out)[1], "REC|", "MECE|", "WHOLE|")


def plant_set_digest_recomputed():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "attestation")
    recs[k]["payload"]["hash"] = "sha256:" + hashlib.sha256(recs[k]["payload"]["hash"].encode("utf-8")).hexdigest()
    return has(findings(out)[1], "REC|")


def plant_old_digest_left_beside_the_hash():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "dual-audit-b-record")
    recs[k]["payload"]["digest"] = recs[k]["payload"]["hash"]
    return has(findings(out)[1], "REC|", "MECE|", "WHOLE|")


def plant_name_used_before_its_birth():
    out = out_doc()
    rows = rows_of(out)
    j = next(k for k, r in enumerate(rows) if r.get("action") == "found-name" and r.get("object") not in ("param:members", "param:public_key"))
    use = next(k for k, r in enumerate(rows) if r.get("target") == rows[j]["object"])
    rows[j], rows[use] = rows[use], rows[j]
    st = out["steps"][0]["records"]
    st[:] = rows
    return has(findings(out)[1], "ORDER|", "WHOLE|")


def plant_link_before_the_blob_birth():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "found-blob")
    recs[k], recs[k + 1] = recs[k + 1], recs[k]
    return has(findings(out)[1], "REC|", "WHOLE|")


def plant_a_row_no_line_touches_changed():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "GRANT")
    recs[k]["payload"]["enforcement"] = "enforcing"
    return has(findings(out)[1], "WHOLE|")


def plant_the_blob_file_gone():
    d = scratch_dir()
    empty = os.path.join(d, "empty")
    os.makedirs(empty)
    return has(findings(out_doc(), cas=empty)[1], "CAS|")


def plant_an_invented_member_row():
    """a line added to the table that writes one member the old copy never held: the run is made again."""
    extra = 'R9999 IF action is "attestation" AND payload.set_digest is %s THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"invented.py","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}' % json.dumps(STATE["wrows"][STATE["plan"]["att"][0]]["payload"]["set_digest"])
    out = TG.h1_run(STATE["wdoc"], STATE["table"] + extra + "\n", scratch_dir(), "plant-invent")
    return has(findings(out[2], trail=out[1])[1], "WHOLE|", "MECE|", "INVENT|")


def plant_a_link_with_the_wrong_geometry():
    out = out_doc()
    recs, k = at(out, lambda r: r.get("action") == "CREATE-RELATIONSHIP")
    recs[k]["payload"]["geometry"] = "AD"
    return has(findings(out)[1], "INVENT|", "WHOLE|")


def plant_a_value_left_unplaced():
    """a payload key the plan, an earlier part, a ruling and S6 all leave without a place: the old copy's row gains it."""
    W = copy.deepcopy(STATE["wrows"])
    world_row(W, "key-bind")["payload"]["note"] = "an unplaced value"
    plan = TG.ky1_plan(wrap(W), STATE["app_rows"], EXPECT["first_id"])
    out = TG.h1_run(wrap(W), TG.render_ky1_table(plan, ["x"]), scratch_dir(), "plant-unplaced")
    return has(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, STATE["cas"])[1], "MECE|")


PLANTS = [(1, "one member dropped from the table", plant_one_member_dropped, "(i)"), (2, "one byte of the key changed", plant_one_byte_of_the_key_changed, "(ii)"),
          (3, "a digest written as text", plant_a_digest_written_as_text, "(ii)"), (4, "a line without its comment", plant_line_without_comment, "(i)"),
          (5, "a member's hash changed", plant_member_hash_changed, "(ii)"), (6, "two members' hashes swapped", plant_two_members_hashes_swapped, "(ii)"),
          (7, "the account changed", plant_account_changed, "(ii)"), (8, "the public key left in the payload", plant_public_key_left_in_the_payload, "(ii)"),
          (9, "the members container left in the payload", plant_members_left_in_the_payload, "(ii)"), (10, "a set digest recomputed", plant_set_digest_recomputed, "(ii)"),
          (11, "the old digest left beside the hash", plant_old_digest_left_beside_the_hash, "(ii)"), (12, "a name used before its birth row", plant_name_used_before_its_birth, "order"),
          (13, "the link row before the blob's birth row", plant_link_before_the_blob_birth, "(ii)"), (14, "a row no line touches changed", plant_a_row_no_line_touches_changed, "whole"),
          (15, "the content-addressed file gone", plant_the_blob_file_gone, "(ii)"), (16, "an invented member row", plant_an_invented_member_row, "(i)"),
          (17, "a link row with the wrong geometry", plant_a_link_with_the_wrong_geometry, "(i)"), (18, "a payload value no one places", plant_a_value_left_unplaced, "(i)"),
          (19, "PN1 plant 1: one byte of the excluded map's blob changed", plant_pn1_one_byte_of_the_excluded_blob_changed, "(ii)"), (20, "PN1 plant 2: a wrong class in the class-membership row", plant_pn1_a_wrong_class_in_the_class_row, "(ii)"),
          (21, "PN1: the excluded map and the class left in the payload", plant_pn1_the_excluded_map_left_in_the_payload_and_the_class_left_in_the_payload, "(ii)")]


class TestK5Plants(unittest.TestCase):
    def test_the_control_is_green(self):
        self.assertEqual(findings(STATE["r1"][2])[1], [])
        self.assertEqual(TG.check_ky1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])

    def test_every_plant_reds_the_check_it_is_aimed_at(self):
        for n, what, fn, aim in PLANTS:
            r = fn()
            self.assertTrue(r, "PLANT %d (%s) did not red %s" % (n, what, aim))

    def test_plant_1_to_4_are_the_plans_four_each_run_once_on_the_live_checks(self):
        self.assertTrue([p for p in plant_one_member_dropped() if "is the target of 0 relationship rows" in p or "is in 0 parameter rows" in p])
        self.assertTrue([p for p in plant_one_byte_of_the_key_changed() if "differ from the old key" in p or "content-addressed" in p])
        self.assertTrue([p for p in plant_a_digest_written_as_text() if "does not come back" in p])
        self.assertTrue([p for p in plant_line_without_comment() if "has no reasoning comment" in p])


# ------------------------------------------------------------------------------------------------------------------------------ synthetic fixtures

class TestK6Fixtures(unittest.TestCase):
    def test_the_synthetic_world_runs_green_through_the_whole_part(self):
        W = synthetic_world()
        d, plan, out, cas = ky1_run(W)
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])
        self.assertEqual(len(plan["att"]), 2)
        names = sorted(n["name"] for n in plan["names"])
        self.assertEqual(names, ["bridge/a.py", "bridge/b.py", "class:LAW", "kernel/c.py", "kernel/d.py", "param:excluded", "param:members", "param:public_key"])      # PN1: the class label and the excluded map's link name

    def test_two_key_bind_rows_with_one_key_share_one_blob_and_each_has_its_own_link(self):
        W = synthetic_world()
        k2 = copy.deepcopy(world_row(W, "key-bind"))
        k2["record_id"], k2["seq"] = "rec_10", 10
        k2["object"] = "second"
        k2["payload"]["account"] = "second"
        W.append(k2)
        d, plan, out, cas = ky1_run(W)
        kinds = {}
        for l in plan["lines"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
        self.assertEqual((kinds["KEYBLOB"], kinds["KEYLINK"], kinds["SETACCT"]), (1, 2, 1))
        counts, problems = TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)
        self.assertEqual(problems, [])
        self.assertEqual(sorted(os.listdir(cas)), sorted([hashlib.sha256(KEY_TEXT.encode("utf-8")).hexdigest(), hashlib.sha256(TG.b1_text(world_row(W, "attestation")["payload"]["excluded"]).encode("utf-8")).hexdigest()]))

    def test_two_different_keys_are_two_blobs(self):
        W = synthetic_world()
        k2 = copy.deepcopy(world_row(W, "key-bind"))
        k2["record_id"], k2["seq"] = "rec_10", 10
        k2["object"] = "second"
        k2["payload"]["account"] = "second"
        k2["payload"]["public_key"] = "ANOTHER KEY 1"
        W.append(k2)
        d, plan, out, cas = ky1_run(W)
        self.assertEqual(len(os.listdir(cas)), 3)      # two keys and (PN1) the excluded map
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_a_world_without_a_key_bind_row_gets_no_key_line_and_no_key_name(self):
        W = [r for r in synthetic_world() if r["action"] != "key-bind"]
        d, plan, out, cas = ky1_run(W)
        self.assertEqual([l["kind"] for l in plan["lines"] if l["kind"] in ("KEYBLOB", "KEYLINK", "SETACCT", "DROPACCT", "DROPKEY")], [])
        self.assertNotIn("param:public_key", [n["name"] for n in plan["names"]])
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_a_world_without_an_attestation_gets_no_member_line_and_no_hash_name(self):
        W = [r for r in synthetic_world() if r["action"] != "attestation"]
        d, plan, out, cas = ky1_run(W)
        self.assertEqual([l["kind"] for l in plan["lines"] if l["kind"] in ("MEMBERREL", "MEMBERHASH", "DROPMEMBERS", "NAMEBIRTH") and l["ref"] == "param:members"], [])
        self.assertNotIn("param:members", [n["name"] for n in plan["names"]])
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_an_attestation_with_no_members_and_a_world_of_nothing_make_a_small_plan_without_error(self):
        W = synthetic_world()
        world_row(W, "attestation")["payload"]["members"] = {}
        d, plan, out, cas = ky1_run(W)
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])
        plan = TG.ky1_plan(wrap([{"actor": "a", "action": "x", "object": "o", "target": None, "rule_cited": "r", "payload": {}}]), STATE["app_rows"], 1)
        self.assertEqual(plan["lines"], [])
        self.assertEqual(TG.render_ky1_table(plan, ["empty"]).count("\n"), 3)

    def test_a_name_the_copy_already_holds_is_not_born_again(self):
        W = synthetic_world()
        W.insert(2, {"record_id": "rec_x", "seq": 99, "actor": "SYSTEM", "action": "found-name", "object": "bridge/a.py", "target": None, "rule_cited": "BOOT-INT", "payload": {}})
        plan = new_plan(W)
        st = dict((n["name"], n["status"]) for n in plan["names"])
        self.assertEqual(st["bridge/a.py"], "EARLIER")
        self.assertEqual(st["bridge/b.py"], "BORN")
        W2 = synthetic_world()
        W2.append({"record_id": "rec_y", "seq": 98, "actor": "SYSTEM", "action": "x", "object": "kernel/c.py", "target": None, "rule_cited": "BOOT-INT", "payload": {}})
        self.assertEqual(dict((n["name"], n["status"]) for n in new_plan(W2)["names"])["kernel/c.py"], "SHARED")

    def test_the_hash_field_constant_switches_the_member_row_between_told_and_unfielded(self):
        keep = TG.KY1_MEMBER_FIELD
        try:
            TG.KY1_MEMBER_FIELD = None
            t = TG.ky1_param_template("a.py", "sha256:11")
            self.assertEqual(t["payload"], {"on": "a.py", "value": "sha256:11"})
            W = synthetic_world()
            d, plan, out, cas = ky1_run(W)
            self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])
        finally:
            TG.KY1_MEMBER_FIELD = keep
        self.assertEqual(TG.ky1_param_template("a.py", "sha256:11")["payload"], {"on": "a.py", "value": "sha256:11", "field": "target"})

    def test_a_key_bind_row_whose_target_already_equals_the_account_is_accepted(self):
        W = synthetic_world()
        world_row(W, "key-bind")["target"] = "owner"
        d, plan, out, cas = ky1_run(W)
        self.assertEqual(TG.ky1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])
        self.assertEqual(world_row(rows_of(out[2]), "key-bind")["target"], "owner")

    def test_a_pack_that_holds_one_of_the_row_kinds_is_listed_and_the_plan_goes_on(self):
        rows = [{"action": "attestation"}, {"action": "x"}]
        plan = new_plan(synthetic_world(), pack_rows=rows)
        self.assertEqual(plan["pack_hits"]["attestation"], 1)
        self.assertTrue([t for t, x in plan["listed"] if t == "IN-PACK"])

    def test_the_premise_run_over_the_synthetic_world_gives_the_design(self):
        W = synthetic_world()
        d = scratch_dir()
        h1p = TG.h1_plan(wrap(W), wrap([]), STATE["app_rows"], EXPECT["h1_first"])
        plan = new_plan(W)
        prem = TG.h1_run(wrap(W), TG.render_h1_table(h1p, ["x"], "W") + "\n" + TG.render_ky1_table(plan, ["x"]), d, "prem")
        cas = os.path.join(d, "blobs")
        TG.ky1_cas_write(plan, cas)
        self.assertEqual(TG.ky1_world_findings(W, rows_of(prem[2]), prem[1], plan, cas, h1p)[1], [])
        self.assertEqual(prem[1][0]["dead_lines"], [])

    def test_the_hash_of_a_blob_is_the_first_twelve_hex_of_the_sha256_of_its_content(self):
        e = TG.h1_entry(KEY_TEXT)
        self.assertEqual(e["hash"], hashlib.sha256(KEY_TEXT.encode("utf-8")).hexdigest())
        self.assertEqual(e["bname"], "blob:" + e["hash"][:12])

    def test_the_comment_regex_reads_what_the_comment_writer_writes(self):
        for ln in STATE["plan"]["lines"][:5] + STATE["plan"]["lines"][-5:]:
            m = TG.H1_COMMENT_RE.match(TG.ky1_comment(ln))
            self.assertTrue(m and m.group(1) == ln["lid"])


class TestK7Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not REAL:
            raise unittest.SkipTest("the CLI run reads the held world's own counts (A0); its record file is not on this machine")
        cls.d = scratch_dir()
        cls.out = os.path.join(cls.d, "alone")
        cls.rc, cls.txt = run_cli(*(cli_args(cls.out) + ["--ky1", "--run"]))

    def test_the_flag_runs_green_and_exits_three_because_items_are_listed(self):
        self.assertEqual(self.rc, 3, self.txt[-800:])
        self.assertIsNone(re.search(r"^RED ", self.txt, re.M))
        self.assertEqual(self.txt.count("\nPASS "), len(STATE["verify"][0]))
        for f in ("TABLE.txt", "PREMISE-TABLE.txt", "KY1-LEDGER.txt", "KY1-PLAN.txt", "RUN-REPORT.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.out, f)), f)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_table_the_cli_writes_is_the_table_the_tests_made(self):
        lines = lambda t: [l for l in t.split("\n") if re.match(r"R\d+ IF ", l)]
        self.assertEqual(lines(read(os.path.join(self.out, "TABLE.txt")).decode("utf-8")), lines(STATE["table"]))
        # sitting 5-1g: the premise table (h1's lines) stands at the first id the chain gave the CLI (g1's last id + 1), read from the CLI's own premise table; the pin of the old first id 3022 (EXPECT h1_first) is not carried into this compare.
        cli_premise = read(os.path.join(self.out, "PREMISE-TABLE.txt")).decode("utf-8")
        first = int(lines(cli_premise)[0].split(" ")[0][1:])
        h1p = TG.h1_plan(STATE["wdoc"], wrap([]), STATE["app_rows"], first, expect_held=TG.H1_EXPECT_HELD if REAL else None, expect_grants=2 if REAL else None)
        self.assertEqual(lines(cli_premise), lines(TG.render_h1_table(h1p, ["x"], "W")))
        self.assertEqual(sorted(os.listdir(os.path.join(self.out, "blobs"))), sorted(os.listdir(STATE["cas"])))

    def test_the_cli_run_is_byte_equal_to_the_in_process_run(self):
        a = read(os.path.join(self.out, "run1", "ky1-run", "pack-out.json"))
        self.assertEqual(a, read(os.path.join(STATE["dir"], "run1", "ky1-run", "pack-out.json")))
        b = read(os.path.join(self.out, "run-premise", "premise-run", "pack-out.json"))
        self.assertEqual(b, read(os.path.join(STATE["dir"], "run-premise", "premise-run", "pack-out.json")))

    def test_the_held_world_the_cli_read_is_never_written(self):
        self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)

    def test_the_cli_refuses_a_held_world_under_src(self):
        bad = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
        rc, out = run_cli(*(cli_args(os.path.join(self.d, "x"), "--ky1", held=bad)))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)


if __name__ == "__main__":
    unittest.main()
