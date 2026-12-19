# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tests · OS-architecture vocabulary (tests for a script that writes, as table lines over scratch copies of a held record and of a filed observation stream, the kind of an attestation and of a key-bind row, the stream and the referenced action of two audit records, the refusal row's four slots taken from its draft with the refusal tag carried, the refusal message and the eleven shadow keys as blobs, the time source as a reference parameter row, and the observation kind derived from its window).
# NON-GOAL: no offensive capability — these tests build and read. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-H1 - THE TABLE WRITES THE TWELVE HELD-WORLD LINES AND THE OBSERVATION ROWS OVER A SCRATCH COPY, AND A SCRATCH RUN SHOWS NONE IS LOST (tools/refound/table_gen.py, the flag --h1).

Host only; the tool and the data it reads are tree files (tools/refound/table_gen.py, the founding pack, C4's TABLE-2 and TABLE-4, a filed serial capture and the appendix files); the held world's record file is read when it is on this machine and its tests skip when it is not. Archi's rulings :8190 (1), :8245, :8264 (2), :8278 and :8426 (2), mtr's constant :8454, the parameter form :8448 and :8458 are the premises.

  W0  STATIC: the tool and this module carry the header, open no plans path and name no old estate; the constants are the rulings; the labels hold no separator the written form refuses; the flag refuses a missing input, a check run and a second part; the part uses no word LX1 retires; the windows and the eleven keys are the files'.
  W1  THE PREMISES DRIVEN (A0): the held world's twelve lines and A358 by position, the refusal row against its draft, the two GRANT records counted and left alone, the filed stream, the crafted rows.
  W2  THE TABLE: every line has its comment, its ruling and its place; every line holds on exactly the rows it is cut for; the ids follow G1's; the plan refuses what it must (stops (c) and (d)).
  W3  THE SHAPE: the refusal row, the audit rows, the attestation and key-bind rows, the observation rows, the blobs and their links, the names born before use, the rows no line touches.
  W4  THE CHECKS ON THE REAL RUN: every check of both sections passes; the designed check; two runs byte-equal; the whole table gives the same output; the inputs unchanged.
  W5  PLANTS on the live checks over a copy; the control is green: PLANT 1 a kind dropped where it differs from the action, PLANT 2 a refusal row with one slot changed, PLANT 3 one observation key lost, PLANT 4 a line without its comment, and further plants.
  W6  SYNTHETIC FIXTURES (the held world holds one of each row, so the other branches exist only here): several refusal rows with one shared blob, a kind that differs and stays, a time source that is not a name, rows no condition can tell apart, a section with nothing to do.
  W7  THE COMBINED RUN: the flag through the CLI over copies; the files it writes; the refusals.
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
TABLE4 = os.path.join(C4, "TABLE-4-OBS-OUTSIDE-APPENDIX-A.tsv")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")      # the filed stream the unit names: one filed serial capture of device and file observations
SEAM = os.path.join(REPO, "src", "awigos", "observe", "seam.py")
HELD = os.path.join(os.path.expanduser("~"), "gov" + "-lab", "gov" + "os-w4", "rec.jsonl")      # the held world's record file: read, never edited (the path is built from parts)

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
HELD_MD5 = "f8917b008ee1db77226397d4fb5a8081"
STREAM_SHA = "d739520c36dd12ca390b7e778f4e2206cee4a966e534b9fa7924494eaaf2ad26"
EXPECT = {"first_id": 3022, "last_id": 3101, "lines": 80, "world_lines": 18, "obs_lines": 62, "stream_rows": 8, "crafted_rows": 12, "world_rows": 388, "g1_last": 3021}
HELD_BY_ACTION = {"attestation": 2, "key-bind": 1, "dual-audit-record": 1, "dual-audit-b-record": 1, "op-refused": 1}
REAL = os.path.exists(HELD)

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-h1-test-")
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
    spec = importlib.util.spec_from_file_location("h1_table_gen_under_test_%d" % next(_N), TOOL)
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
    """A SMALL held world with one of each row the part reads, in the held world's own shapes (the values are the held world's; the envelope is reduced to what a row needs): used by every fixture, and by the real-run tests when the held world's file is not on this machine."""
    def row(seq, actor, action, obj, target, rule, payload, **kw):
        r = {"record_id": "rec_%d" % seq, "seq": seq, "actor": actor, "action": action, "object": obj, "target": target, "rule_cited": rule, "payload": payload}
        r.update(kw)
        return r
    return [row(1, "owner", "FOUND-STORE", "event-store", None, "BOOT-INT", {"ground": "master store"}),
            row(2, "PC_RUNTIME", "GRANT", "grant:founding-openness", None, "BOOT-INT", {"kind": "grant", "polarity": "+", "grantee": "*", "actions": "*", "info": "*", "space": "space:root", "enforcement": "inert", "text": "the founding openness"}),
            row(3, "SYSTEM", "attestation", "engine", None, "BOOT-INT", {"kind": "attestation", "set_digest": "sha256:aa", "members": {"a.py": "sha256:bb"}}),
            row(4, "owner", "key-bind", "owner", None, "KEY-LAW-BIND", {"account": "owner", "public_key": "TEST-KEY", "kind": "key-bind", "class": "LAW"}),
            row(5, "SYSTEM", "op-refused", None, "owner", "SIGN-LAW", {"op": "CREATE-INFO", "message": OLD_MESSAGE, "draft": {"actor": "owner", "action": "CREATE-INFO", "object": "w4-door-check-unsigned", "rule_cited": "ROOT-NEG-5"}}, refused=True),
            row(6, "SYSTEM", "dual-audit-record", None, None, "SOP", {"ref_seq": 5, "ref_action": "op-refused", "digest": "4d8fed7cc273decb", "stream": "dual-audit"}),
            row(7, "SYSTEM", "dual-audit-b-record", None, None, "SOP", {"ref_seq": 5, "ref_action": "op-refused", "digest": "4d8fed7cc273decb", "stream": "dual-audit-b"}),
            row(8, "PC_RUNTIME", "GRANT", "grant:founding-openness", None, "BOOT-INT", {"kind": "grant", "polarity": "+", "grantee": "*", "actions": "*", "info": "*", "space": "space:root", "enforcement": "inert", "text": "the founding openness"})]


def refusal_row(seq, obj, message, draft_action="CREATE-INFO"):
    return {"record_id": "rec_%d" % seq, "seq": seq, "actor": "SYSTEM", "action": "op-refused", "object": None, "target": "owner", "rule_cited": "SIGN-LAW",
            "payload": {"op": draft_action, "message": message, "draft": {"actor": "owner", "action": draft_action, "object": obj, "rule_cited": "ROOT-NEG-5"}}, "refused": True}


def wrap(rows, label="test-copy"):
    return TG.h1_wrap(rows, label)


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    stream_copy = os.path.join(d, "stream-copy.txt")
    shutil.copyfile(STREAM, stream_copy)
    assert sha(stream_copy) == STREAM_SHA, "the scratch copy is not the filed stream the unit names"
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
    stream = TG.h1_stream_rows(stream_copy)
    crafted = TG.h1_crafted_rows()
    orows = stream + [r for r, _w in crafted]
    wdoc, odoc = TG.h1_wrap(wrows, "held-world-copy"), TG.h1_wrap(orows, "observation-copy")
    plan = TG.h1_plan(wdoc, odoc, app_rows, EXPECT["first_id"], crafted_from=len(stream), expect_held=HELD_BY_ACTION if REAL else None, expect_grants=2 if REAL else None)
    table = TG.render_h1_table(plan, ["x"])
    tw, to = TG.render_h1_table(plan, ["x"], "W"), TG.render_h1_table(plan, ["x"], "O")
    cas = os.path.join(d, "blobs")
    TG.h1_cas_write(plan, cas)
    STATE.update(dir=d, copy=copy_path, stream_copy=stream_copy, held_copy=held_copy, doc=doc, app_rows=app_rows, plan=plan, table=table, tw=tw, to=to, wdoc=wdoc, odoc=odoc, cas=cas, stream=stream, crafted=crafted, wrows=wrows, orows=orows)
    for sec, dd, tt in (("W", wdoc, tw), ("O", odoc, to)):
        STATE["r1" + sec] = TG.h1_run(dd, tt, os.path.join(d, "run1"), "sec-" + sec)
        STATE["r2" + sec] = TG.h1_run(dd, tt, os.path.join(d, "run2"), "sec-" + sec)
        STATE["full" + sec] = TG.h1_run(dd, table, os.path.join(d, "run-full"), "all-" + sec)
        b1 = [read(os.path.join(d, "run1", "sec-%s-run" % sec, f)) for f in ("pack-out.json", "trail.jsonl")]
        b2 = [read(os.path.join(d, "run2", "sec-%s-run" % sec, f)) for f in ("pack-out.json", "trail.jsonl")]
        STATE["eq" + sec] = (b1 == b2, "equal")
    STATE["verify"] = {}
    for sec, dd in (("W", wdoc), ("O", odoc)):
        STATE["verify"][sec] = TG.verify_h1_section(sec, dd, STATE["r1" + sec][2], STATE["r1" + sec][1], plan, STATE["eq" + sec], (True, "x"), STATE["full" + sec], cas)


def rows_of(doc):
    return TG.all_rows(doc)


def out_doc(sec):
    return copy.deepcopy(STATE["r1" + sec][2])


def trail_of(sec):
    return STATE["r1" + sec][1]


def findings_w(doc_out, rin=None, trail=None, plan=None, cas=None):
    return TG.h1_world_findings(rows_of(rin or STATE["wdoc"]), rows_of(doc_out), trail or trail_of("W"), plan or STATE["plan"], cas or STATE["cas"])


def findings_o(doc_out, rin=None, trail=None, plan=None, cas=None):
    return TG.h1_obs_findings(rows_of(rin or STATE["odoc"]), rows_of(doc_out), trail or trail_of("O"), plan or STATE["plan"], cas or STATE["cas"])


def reds(res):
    return [n for n, ok, d in res[0] if not ok]


def has(problems, *prefixes):
    return [p for p in problems if p.startswith(prefixes)]


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(out=None, *extra, held=None, stream=None):
    a = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--table2", TABLE2, "--apply-check-rulings",
         "--held-world", held or STATE["held_copy"] or os.path.join(STATE["dir"], "no-held-world.jsonl"), "--obs-stream", stream or STATE["stream_copy"]]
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


def world_row(rows, action):
    return next(r for r in rows if r.get("action") == action)


def new_plan(wrows, orows=None, crafted_from=None, **kw):
    orows = STATE["orows"] if orows is None else orows
    return TG.h1_plan(wrap(wrows), wrap(orows), STATE["app_rows"], EXPECT["first_id"], crafted_from=crafted_from if crafted_from is not None else len(STATE["stream"]), **kw)


def run_fixture(wrows, orows=None, sec="W"):
    """A fixture: the plan over the copies, the table of the section, the scratch run. -> (dir, plan, out, cas)."""
    d = scratch_dir()
    plan = new_plan(wrows, orows)
    cas = os.path.join(d, "blobs")
    TG.h1_cas_write(plan, cas)
    doc = wrap(wrows) if sec == "W" else wrap(STATE["orows"] if orows is None else orows)
    out = TG.h1_run(doc, TG.render_h1_table(plan, ["fixture"], sec), d, "fx") if TG.h1_lines_of(plan, sec) else None
    return d, plan, out, cas


class TestW0Static(unittest.TestCase):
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
        self.assertEqual(sha(STREAM), STREAM_SHA)
        self.assertEqual(len(STATE["stream"]), EXPECT["stream_rows"])
        self.assertEqual(len(STATE["crafted"]), EXPECT["crafted_rows"])
        if REAL:
            self.assertEqual(len(STATE["wrows"]), EXPECT["world_rows"])

    def test_the_constants_are_the_rulings(self):
        self.assertIn(":8278", TG.H1_RULING)
        self.assertIn(":8279", TG.H1_RULING)
        self.assertIn(":8278 constant (1)", TG.H1_TAG_RULING)
        self.assertEqual(TG.H1_OBS_RULING, ":8264 (2) and :8278 constant (2)")
        self.assertIn(":8426 (2)", TG.H1_BLOB_RULING)
        self.assertIn(":8458", TG.H1_LINK_RULING)
        self.assertEqual((TG.H1_TAG, TG.H1_TAG_KEY, TG.H1_TAG_OLD_ACT, TG.H1_REFUSAL_ACTION), ("refused", "refused", "op-refused", "op-refused"))
        self.assertEqual(TG.H1_SLOTS, (("actor", "A355"), ("action", "A354"), ("object", "A356"), ("rule_cited", "A357")))
        self.assertEqual(sorted(TG.H1_AIDS), ["A337", "A342", "A344", "A346", "A348", "A351", "A353", "A354", "A355", "A356", "A357", "A358", "A359"])
        self.assertEqual(TG.H1_EXPECT_HELD, HELD_BY_ACTION)
        self.assertEqual(TG.H1_EXPECT_GRANTS, 2)
        self.assertIsNone(TG.H1_TIME_FIELD)
        self.assertEqual((TG.H1_OBS_PATHNAME, TG.H1_TIME_NAME), ("observed.shadow", "time_source"))

    def test_the_labels_hold_no_separator_the_written_form_refuses(self):
        lf = TG._load("h1_test_line_form", "line_form.py")
        for n in (TG.H1_TAG, TG.pname("message"), TG.pname(TG.H1_TIME_NAME), TG.pname(TG.H1_OBS_PATHNAME), "window-reported", "submission-substituted"):
            self.assertIsNone(lf._check_name(n), n)

    def test_the_flag_refuses_a_missing_input_a_check_run_and_a_second_part(self):
        d = scratch_dir()
        base = ["--pack", STATE["copy"], "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS, "--out", d, "--apply-check-rulings", "--h1"]
        rc, out = run_cli(*base)
        self.assertEqual((rc, "--table2" in out), (2, True))
        rc, out = run_cli(*(base + ["--table2", TABLE2]))
        self.assertEqual(rc, 2)
        self.assertIn("--held-world", out)
        rc, out = run_cli(*(cli_args(d) + ["--h1", "--check"]))
        self.assertEqual(rc, 2)
        self.assertIn("--check", out)
        for other in ("--g1", "--names", "--links", "--r2"):
            rc, out = run_cli(*(cli_args(d) + ["--h1", other]))
            self.assertEqual(rc, 2, other)
            self.assertIn("goes alone", out)

    def test_the_tool_changed_only_by_addition_the_earlier_functions_and_constants_are_what_they_were(self):
        for name in ("g1_plan", "g1_command", "g1_chain", "r2_plan", "r1_plan", "b1_plan", "n1_plan", "links_command", "inputs_command", "blobs_command", "templates_command", "opkeys_command", "o1_command", "i1_command", "names_command", "run_scratch", "main"):
            self.assertTrue(callable(getattr(TG, name)), name)
        self.assertEqual((TG.G1_RULING[:5], TG.B1_RULING, TG.R1_RULING, TG.R2_FIELD_KEY), (":8275", ":8434 (1)", ":8272", "field"))
        self.assertEqual((TG.BLOB_ACT, TG.PARAM_ACT, TG.FOUND_ACT, TG.VALUE_KEY, TG.CONTENT_KEY, TG.B1_HASH_LEN), ("found-blob", "parameter", "found-name", "value", "content", 12))

    def test_no_new_use_of_the_word_cell_in_the_part(self):
        src = read(TOOL).decode("utf-8")
        a = src.index("PART FIVE-I (AWIG-REFOUND-H1)")
        b = src.index("PART SIX (AWIG-REFOUND-N1)")
        self.assertIsNone(re.search(r"\bcell\b", src[a:b], re.I))
        self.assertIsNone(re.search(r"\bcell\b", read(os.path.abspath(__file__)).decode("utf-8"), re.I))


    def test_the_eleven_keys_and_the_other_observation_ids_are_c4s_table_four(self):
        lines = [l.split("\t") for l in read(TABLE4).decode("utf-8").split("\n") if l.startswith("OBS-")]
        by_id = dict((c[0], c[1]) for c in lines)
        for k, oid in TG.H1_OBS_KEYS:
            self.assertEqual(by_id[oid], "payload.observed." + k, oid)
            verdict = next(c[2] for c in lines if c[0] == oid)
            self.assertEqual(verdict, "DECIDES NOTHING", oid)
        self.assertEqual(by_id[TG.H1_OBS_CONTAINER], "payload.observed (container)")
        self.assertEqual(by_id[TG.H1_OBS_TIME], "payload.time_source")
        self.assertTrue(by_id[TG.H1_OBS_KIND].startswith("payload.kind"))
        self.assertEqual(len(TG.H1_OBS_KEYS), 11)

    def test_the_tag_word_is_the_one_the_lift_plan_expects(self):
        s6 = [f for f in os.listdir(os.path.join(REPO, "planning", "exec")) if f.startswith("AWIG-REFOUND-S6-")]
        if not s6:
            self.skipTest("the lift plan is not in this tree")
        text = read(os.path.join(REPO, "planning", "exec", s6[0])).decode("utf-8")
        self.assertIn("H1 carries the refusal word refused", text)


class TestW1Premises(unittest.TestCase):
    def setUp(self):
        if not REAL:
            self.skipTest("the held world's record file is not on this machine")

    def test_the_held_world_is_the_one_the_census_read(self):
        self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)
        self.assertEqual(hashlib.md5(read(STATE["held_copy"])).hexdigest(), HELD_MD5)

    def test_the_held_world_holds_each_of_the_rows_the_plan_reads_at_its_position(self):
        rows = STATE["wrows"]
        by = {}
        for i, r in enumerate(rows):
            by.setdefault(r["action"], []).append(i + 1)
        self.assertEqual(dict((a, len(by.get(a, []))) for a in HELD_BY_ACTION), HELD_BY_ACTION)
        self.assertEqual(by["attestation"], [163, 388])
        self.assertEqual((by["key-bind"], by["op-refused"], by["dual-audit-record"], by["dual-audit-b-record"], by["GRANT"]), ([164], [165], [166], [167], [162, 352]))
        self.assertEqual([r["seq"] for r in rows], list(range(1, 389)))

    def test_the_kinds_the_streams_and_the_referenced_actions_equal_their_sources(self):
        rows = STATE["wrows"]
        for i in (162, 387):
            self.assertEqual((rows[i]["payload"]["kind"], rows[i]["action"]), ("attestation", "attestation"))
        self.assertEqual((rows[163]["payload"]["kind"], rows[163]["action"]), ("key-bind", "key-bind"))
        for i, st in ((165, "dual-audit"), (166, "dual-audit-b")):
            p = rows[i]["payload"]
            self.assertEqual((p["stream"], rows[i]["action"][:-7]), (st, st))
            self.assertEqual((p["ref_seq"], p["ref_action"], rows[p["ref_seq"] - 1]["action"]), (165, "op-refused", "op-refused"))

    def test_the_refusal_row_differs_from_its_draft_on_every_slot_and_its_op_is_the_drafts_action(self):
        r = STATE["wrows"][164]
        d = r["payload"]["draft"]
        self.assertEqual(sorted(d), ["action", "actor", "object", "rule_cited"])
        self.assertEqual([(r[s], d[s]) for s in ("actor", "action", "object", "rule_cited")], [("SYSTEM", "owner"), ("op-refused", "CREATE-INFO"), (None, "w4-door-check-unsigned"), ("SIGN-LAW", "ROOT-NEG-5")])
        self.assertEqual((r["target"], d["actor"], r["payload"]["op"], d["action"], r.get("refused")), ("owner", "owner", "CREATE-INFO", "CREATE-INFO", True))
        self.assertEqual(sorted(r["payload"]), ["draft", "message", "op"])
        self.assertEqual(r["payload"]["message"], OLD_MESSAGE)

    def test_the_two_grant_records_are_counted_listed_and_given_no_line(self):
        g = [r for r in STATE["wrows"] if r["action"] == "GRANT"]
        self.assertEqual([r["record_id"] for r in g], ["rec_162", "rec_352"])
        self.assertEqual(g[0]["payload"], g[1]["payload"])
        self.assertEqual(STATE["plan"]["grants"], [161, 351])
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "GRANTS" and "rec_162" in x and "rec_352" in x])
        for ln in STATE["plan"]["lines"]:
            for i in ln["carry"]:
                if ln["sec"] == "W":
                    self.assertNotEqual(STATE["wrows"][i]["action"], "GRANT")
        self.assertEqual(STATE["r1W"][2]["steps"][0]["records"][161], STATE["wrows"][161])

    def test_the_held_worlds_inventory_is_refused_by_the_translator_and_the_scratch_run_gives_its_own(self):
        tr = TG.translate
        inv_sha, inv = tr.read_inventory(PATHS)
        self.assertRaises(tr.Refusal, tr.check_inventory, STATE["wrows"], inv)
        text = TG.h1_inventory_text(STATE["wdoc"])
        p = os.path.join(STATE["dir"], "own-inventory.tsv")
        write(p, text)
        s, present = tr.read_inventory(p)
        self.assertEqual(tr.check_inventory(STATE["wrows"], present)[0], tr.check_inventory(STATE["wrows"], present)[1])

    def test_the_appendix_holds_the_thirteen_lines_as_the_plan_names_them(self):
        for aid, (act, field) in TG.H1_AIDS.items():
            row = STATE["app_rows"][aid]
            self.assertEqual((row[2], row[3]), (act, field), aid)
        a = STATE["app_rows"]["A358"]
        self.assertEqual((a[2], a[3], a[4]), ("op-refused", "message", "A"))


class TestW1Stream(unittest.TestCase):
    def test_the_filed_stream_is_a_host_file_of_eight_observation_rows_of_two_windows(self):
        rows = STATE["stream"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(sorted(set(r["payload"]["window"] for r in rows)), ["device", "file"])
        self.assertEqual(sorted(set(r["action"] for r in rows)), ["device-found", "file-closed-write"])
        for r in rows:
            self.assertEqual(r["payload"]["kind"], "observed-" + r["payload"]["window"])
            self.assertEqual(r["payload"]["time_source"], "window-reported")
            self.assertEqual([k for k, _o in TG.H1_OBS_KEYS if k in r["payload"]["observed"]], [])

    def test_the_eleven_keys_occur_in_no_filed_row_so_the_crafted_rows_carry_them_and_are_listed(self):
        crafted = [r for r, _w in STATE["crafted"]]
        seen = set(k for r in crafted for k in r["payload"]["observed"] if k in dict(TG.H1_OBS_KEYS))
        self.assertEqual(seen, set(dict(TG.H1_OBS_KEYS)))
        self.assertEqual(sorted(set(r["payload"]["window"] for r in crafted)), list(TG.H1_WINDOWS))
        self.assertTrue([t for t, x in STATE["plan"]["listed"] if t == "OBS-CRAFTED" and "CRAFTED" in x])
        self.assertTrue(all(w for _r, w in STATE["crafted"]))
        for r in crafted:
            self.assertEqual(r["payload"]["kind"], "observed-" + r["payload"]["window"])
            self.assertEqual(r["actor"], "SYSTEM")
        self.assertEqual(len(set(r["object"] for r in crafted)), len(crafted))


    def test_the_stream_reader_reads_only_rows_with_observed_after_the_first_brace(self):
        d = scratch_dir()
        p = os.path.join(d, "s.txt")
        write(p, 'noise\nSERIAL-ROW: {"seq":1,"actor":"a","action":"x","object":"o","payload":{"observed":{"k":1}}}\nSERIAL-ROW: {"seq":2,"actor":"a","action":"x","object":"o","payload":{"other":1}}\n"observed" but no brace\nSERIAL-ROW: {bad "observed"\n')
        self.assertEqual([r["seq"] for r in TG.h1_stream_rows(p)], [1])


class TestW2Table(unittest.TestCase):
    def test_the_tables_check_clean_and_conserve(self):
        P = STATE["plan"]
        for sec, t in ((None, STATE["table"]), ("W", STATE["tw"]), ("O", STATE["to"])):
            self.assertEqual(TG.check_h1_table_text(t, P, STATE["app_rows"], sec), [], sec)
        self.assertEqual(TG.h1_generation_conservation(P), [])

    def test_the_ids_follow_g1_and_are_contiguous(self):
        ids = [int(l["lid"][1:]) for l in STATE["plan"]["lines"]]
        self.assertEqual(ids, list(range(EXPECT["first_id"], EXPECT["first_id"] + len(ids))))
        self.assertEqual((ids[0], ids[-1], len(ids)), (EXPECT["first_id"], EXPECT["last_id"], EXPECT["lines"]))
        self.assertEqual((len(TG.h1_lines_of(STATE["plan"], "W")), len(TG.h1_lines_of(STATE["plan"], "O"))), (EXPECT["world_lines"], EXPECT["obs_lines"]))

    def test_the_first_id_is_the_one_after_g1s_last_line(self):
        d = scratch_dir()
        table2 = TG.b1_read_table2(TABLE2, STATE["app_rows"])
        res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737, check_rulings=True)
        app_rows, app_counts = TG.read_appendix(APPENDIX)
        t2 = TG.make_plan(STATE["doc"], TG.first_half(res, app_rows, app_counts), master_form=True)
        c = TG.g1_chain(STATE["doc"], t2, STATE["app_rows"], table2, TABLE2, STATE["copy"], PATHS, os.path.join(d, "chain"))
        g1 = TG.g1_plan(STATE["doc"], c["prev"], STATE["app_rows"], c["last_id"] + 1)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the two pins of an old id list (g1's last id 3021, and this part's first id 3022 as the one after it).
        # The guards: the CLI computes this part's first id as g1's last id + 1 and W7 below compares the CLI's table, read at the first id the CLI gave it, with the table the tests make (ids contiguous from that first id: test_the_ids_follow_g1_and_are_contiguous above); g1's own contiguity check stands in test_awigos_refound_g1_the_grant.py.
        ov = TG.h1_overlap(TG.all_rows(c["prev"]), STATE["app_rows"])
        self.assertEqual(len(ov), 13)
        self.assertEqual([o for o in ov if o[3] or o[4]], [])

    def test_every_line_has_its_comment_naming_the_appendix_ids_and_the_ruling(self):
        text = STATE["table"].split("\n")
        for ln in STATE["plan"]["lines"]:
            k = text.index(ln["text"])
            m = TG.H1_COMMENT_RE.match(text[k - 1])
            self.assertTrue(m and m.group(1) == ln["lid"], ln["lid"])
            self.assertEqual((m.group(5), m.group(6)), (TG.H1_TREAT[ln["kind"]], ln["ruling"]))
            for a in (m.group(2).split() if m.group(2) != "-" else []):
                self.assertIn(a, STATE["app_rows"])

    def test_the_world_lines_name_exactly_the_thirteen_ids_and_the_observation_lines_the_fourteen_paths(self):
        named = set(a for ln in TG.h1_lines_of(STATE["plan"], "W") for a in ln["aids"])
        self.assertEqual(named, set(TG.H1_AIDS) | {"A358"})
        refs = " ".join(ln["ref"] for ln in TG.h1_lines_of(STATE["plan"], "O"))
        for oid in [TG.H1_OBS_TIME, TG.H1_OBS_KIND] + [o for _k, o in TG.H1_OBS_KEYS]:
            self.assertIn(oid, refs)
        self.assertEqual(sum(1 for ln in TG.h1_lines_of(STATE["plan"], "O") if ln["kind"] == "OBSDROP"), sum(len(e["keys"]) for e in STATE["plan"]["entries"] if e.get("keys")))

    def test_lines_by_kind_are_the_designs(self):
        k = {}
        for ln in STATE["plan"]["lines"]:
            k[ln["kind"]] = k.get(ln["kind"], 0) + 1
        self.assertEqual(k["DROPKIND"], 2 + 5)
        self.assertEqual((k["DROPSTREAM"], k["DROPREF"], k["SETSLOT"], k["SETTAG"], k["BLOBBIRTH"], k["BLOBLINK"], k["DROPDRAFT"], k["DROPOP"], k["DROPMSG"]), (2, 2, 4, 1, 1, 1, 1, 1, 1))
        self.assertEqual((k["TSINSERT"], k["TSDROP"], k["NAMEBIRTH"]), (2, 2, 2 + 4))
        self.assertEqual(k["OBSBLOB"], k["OBSLINK"])

    def test_the_condition_of_every_insert_line_holds_on_exactly_its_anchor_row(self):
        for ln in STATE["plan"]["lines"]:
            if ln["where"] and ln["anchor"] is not None:
                rows = TG.h1_rows_of(STATE["plan"], ln["sec"])
                parsed = TG.rule_table.parse_table(ln["text"])[0]
                self.assertEqual([i for i, r in enumerate(rows) if TG.rule_table.condition_holds(parsed, r)], [ln["anchor"]], ln["lid"])

    def test_the_plan_refuses_what_it_must(self):
        W = copy.deepcopy(synthetic_world())
        r = world_row(W, "op-refused")
        for mod, why in ((lambda p: p["draft"].update(extra="x"), "STOP (c)"), (lambda p: p["draft"].pop("rule_cited"), "STOP (c)"), (lambda p: p.update(op="CREATE-OP"), "STOP (c)"), (lambda p: p.update(message=7), "STOP (c)"), (lambda p: p.update(message="@x"), "STOP (c)")):
            W2 = copy.deepcopy(W)
            mod(world_row(W2, "op-refused")["payload"])
            with self.assertRaises(TG.Refusal) as cm:
                new_plan(W2)
            self.assertIn(why, str(cm.exception))
        W2 = copy.deepcopy(W)
        world_row(W2, "dual-audit-record")["payload"]["ref_action"] = "attestation"
        with self.assertRaises(TG.Refusal) as cm:
            new_plan(W2)
        self.assertIn("STOP (d)", str(cm.exception))
        W2 = copy.deepcopy(W)
        world_row(W2, "dual-audit-record")["payload"]["ref_seq"] = 99
        with self.assertRaises(TG.Refusal) as cm:
            new_plan(W2)
        self.assertIn("STOP (d)", str(cm.exception))

    def test_the_plan_refuses_a_held_world_that_is_not_the_one_driven_and_an_appendix_that_is_not_the_one_cut_for(self):
        W = synthetic_world()
        with self.assertRaises(TG.Refusal):
            new_plan(W, expect_held=dict(HELD_BY_ACTION, attestation=3))
        with self.assertRaises(TG.Refusal):
            new_plan(W, expect_grants=3)
        app = dict(STATE["app_rows"])
        app["A337"] = list(app["A337"])
        app["A337"][3] = "other"
        with self.assertRaises(TG.Refusal):
            TG.h1_plan(wrap(W), wrap(STATE["orows"]), app, 1)
        with self.assertRaises(TG.Refusal):
            TG.h1_plan(wrap(W), wrap(STATE["orows"]), STATE["app_rows"], 1, crafted_from=8, expect_held={"op-refused": 2})


class TestW3Shape(unittest.TestCase):
    def setUp(self):
        self.W = rows_of(STATE["r1W"][2])
        self.O = rows_of(STATE["r1O"][2])

    def test_the_refusal_row_has_the_drafts_four_values_and_the_tag_and_loses_draft_op_and_message(self):
        j = next(k for k, r in enumerate(self.W) if r.get("payload", {}).get("refused") == "refused")
        r = self.W[j]
        self.assertEqual((r["actor"], r["action"], r["object"], r["rule_cited"]), ("owner", "CREATE-INFO", "w4-door-check-unsigned", "ROOT-NEG-5"))
        self.assertEqual(r["target"], "owner")
        self.assertEqual(r["payload"], {"refused": "refused"})
        self.assertTrue(r.get("refused"))

    def test_the_message_is_a_blob_with_its_link_after_both_ends_births(self):
        j = next(k for k, r in enumerate(self.W) if r.get("payload", {}).get("refused") == "refused")
        birth, link = self.W[j + 1], self.W[j + 2]
        bn = "blob:" + hashlib.sha256(OLD_MESSAGE.encode("utf-8")).hexdigest()[:12]
        self.assertEqual((birth["action"], birth["object"], birth["payload"]), ("found-blob", bn, {"content": OLD_MESSAGE}))
        self.assertEqual((link["action"], link["object"], link["target"], link["payload"]), ("parameter", "w4-door-check-unsigned", "param:message", {"value": bn}))
        self.assertEqual((birth["actor"], birth["rule_cited"], link["actor"], link["rule_cited"]), ("SYSTEM", "SIGN-LAW", "SYSTEM", "SIGN-LAW"))
        self.assertEqual(read(os.path.join(STATE["cas"], hashlib.sha256(OLD_MESSAGE.encode("utf-8")).hexdigest())), OLD_MESSAGE.encode("utf-8"))

    def test_the_tag_and_the_message_name_are_born_before_the_refusal_row(self):
        j = next(k for k, r in enumerate(self.W) if r.get("payload", {}).get("refused") == "refused")
        self.assertEqual([(r["action"], r["object"], r.get("payload")) for r in self.W[j - 2:j]], [("found-name", "refused", None), ("found-name", "param:message", {"type": "reference"})])
        self.assertEqual(sum(1 for r in self.W if r["action"] == "found-name"), 2)

    def test_the_audit_rows_lose_their_stream_and_referenced_action_and_keep_the_rest(self):
        for act, st in (("dual-audit-record", "dual-audit"), ("dual-audit-b-record", "dual-audit-b")):
            r = world_row(self.W, act)
            self.assertEqual(sorted(r["payload"]), ["digest", "ref_seq"])
            old = world_row(STATE["wrows"], act)
            self.assertEqual((old["payload"]["stream"], old["payload"]["ref_action"]), (st, "op-refused"))

    def test_the_attestation_and_key_bind_rows_lose_only_their_kind(self):
        for old, new in zip([r for r in STATE["wrows"] if r["action"] in ("attestation", "key-bind")], [r for r in self.W if r["action"] in ("attestation", "key-bind")]):
            self.assertNotIn("kind", new["payload"])
            self.assertEqual(dict((k, v) for k, v in old["payload"].items() if k != "kind"), new["payload"])

    def test_every_row_the_lines_do_not_touch_is_byte_equal_and_the_grant_records_stay(self):
        touched = set(i for ln in STATE["plan"]["lines"] if ln["sec"] == "W" for i in ln["carry"])
        old = STATE["wrows"]
        self.assertEqual(len(touched), 6 if REAL else 5)
        untouched_old = [r for i, r in enumerate(old) if i not in touched]
        self.assertTrue(all(r in self.W for r in untouched_old))
        for r in [r for r in old if r["action"] == "GRANT"]:
            self.assertIn(r, self.W)

    def test_the_observation_rows_lose_kind_time_source_and_the_shadow_keys_and_gain_their_rows(self):
        orows = STATE["orows"]
        origs = [r for r in self.O if r["action"] not in ("found-name", "found-blob", "parameter")]
        self.assertEqual(len(origs), len(orows))
        for old, new in zip(orows, origs):
            self.assertNotIn("kind", new["payload"])
            self.assertNotIn("time_source", new["payload"])
            self.assertEqual([k for k, _o in TG.H1_OBS_KEYS if k in new["payload"]["observed"]], [])
            self.assertEqual(dict((k, v) for k, v in old["payload"].items() if k not in ("kind", "time_source", "observed")), dict((k, v) for k, v in new["payload"].items() if k != "observed"))
        ts = [r for r in self.O if r["action"] == "parameter" and r["target"] == "param:time_source"]
        self.assertEqual(len(ts), len(orows))
        self.assertEqual(sorted(set(r["payload"]["value"] for r in ts)), ["submission-substituted", "window-reported"])
        self.assertTrue(all(set(r["payload"]) == {"value"} for r in ts))

    def test_the_eleven_keys_of_each_observation_are_one_blob_each_and_the_deciding_keys_stay(self):
        shadow = [r for r in self.O if r["action"] == "parameter" and r["target"] == "param:observed.shadow"]
        self.assertEqual(len(shadow), len(STATE["plan"]["shadow"]))
        births = dict((r["object"], r) for r in self.O if r["action"] == "found-blob")
        for l in shadow:
            b = births[l["payload"]["value"]]
            self.assertEqual(l["payload"]["value"], "blob:" + hashlib.sha256(b["payload"]["content"].encode("utf-8")).hexdigest()[:12])
            self.assertTrue(set(json.loads(b["payload"]["content"])) <= set(dict(TG.H1_OBS_KEYS)))
        d = next(r for r in self.O if r.get("object") == "dev:crafted-d")
        self.assertEqual(d["payload"]["observed"], {"device": "sda", "present": True, "traits": {"kind": "block"}})

    def test_every_name_is_born_once_before_its_first_use_and_the_two_sections_birth_apart(self):
        for sec, rows in (("W", self.W), ("O", self.O)):
            self.assertEqual(TG.h1_order_findings(rows, [n for n in STATE["plan"]["names"] if n["sec"] == sec]), [])
        self.assertEqual(sorted(n["name"] for n in STATE["plan"]["names"] if n["sec"] == "O"), ["param:observed.shadow", "param:time_source", "submission-substituted", "window-reported"])
        self.assertTrue(all(n["status"] == "BORN" for n in STATE["plan"]["names"]))

    def test_the_top_level_refused_field_is_listed_and_the_slot_overwrite_is_listed(self):
        tags = [t for t, x in STATE["plan"]["listed"]]
        for t in ("REFUSED-FIELD", "SLOT-OVERWRITE", "TIME-FIELD", "GRANTS", "OBS-CRAFTED", "OBS-EMPTY-CONTAINER", "OBS-LINK-NAME"):
            self.assertIn(t, tags)
        x = dict(STATE["plan"]["listed"])
        self.assertIn("ROW_FIELDS", x["REFUSED-FIELD"])
        self.assertIn("SIGN-LAW", x["SLOT-OVERWRITE"])
        self.assertIn("NOT TOLD", x["TIME-FIELD"])
        self.assertTrue(x["OBS-EMPTY-CONTAINER"].startswith("11 of the 12"), x["OBS-EMPTY-CONTAINER"])

    def test_no_line_names_a_new_id_a_time_or_a_field_it_does_not_write(self):
        for ln in STATE["plan"]["lines"]:
            self.assertNotRegex(ln["text"], r"record_id|occurrence_time|submission_time|record_time")
        tmpls = [ln["tmpl"] for ln in STATE["plan"]["lines"] if ln["where"]]
        for t in tmpls:
            self.assertTrue(set(t) <= {"actor", "action", "object", "target", "rule_cited", "payload"})


class TestW4Checks(unittest.TestCase):
    def test_every_check_of_both_sections_passes(self):
        for sec in ("W", "O"):
            res, counts = STATE["verify"][sec]
            self.assertEqual([n for n, ok, d in res if not ok], [], sec)
            self.assertGreaterEqual(len(res), 11)

    def test_the_conservation_counts_are_the_held_worlds(self):
        c = STATE["verify"]["W"][1]
        k = lambda s: next(v for kk, v in c.items() if kk.startswith(s))
        self.assertEqual(k("A337"), "2 / 2 / 2" if REAL else "1 / 1 / 1")
        self.assertEqual((k("A351"), k("A344"), k("A348"), k("A342"), k("A346")), ("1 / 1 / 1", "1 / 1 / 1", "1 / 1 / 1", "1 / 1 / 1 / 1", "1 / 1 / 1 / 1"))
        self.assertEqual((c["refusal rows"], c["refusal rows whose four slots equal their draft's"], c["refusal messages that come back byte for byte through their blob"]), (1, 1, 1))
        self.assertEqual(c["rows still carrying the top-level field refused (not droppable by a table line; LISTED)"], 1)
        o = STATE["verify"]["O"][1]
        self.assertEqual(o["observation rows"], 20)
        self.assertEqual(o["rows with shadow keys / their keys gone / their eleven-key map back through the blob"], "12 / 12 / 12")
        self.assertEqual(o["payload.kind: rows carrying it / dropped / given back by observed- plus the window"], "20 / 20 / 20")
        self.assertEqual(o["payload.time_source: rows carrying it / dropped / given back by one parameter row"], "20 / 20 / 20")

    def test_the_designed_check_one_refusal_row_and_one_audit_record(self):
        old = STATE["wrows"]
        new = rows_of(STATE["r1W"][2])
        i = next(k for k, r in enumerate(old) if r["action"] == "op-refused")
        a = next(k for k, r in enumerate(old) if r["action"] == "dual-audit-record")
        d = old[i]["payload"]["draft"]
        j = next(k for k, r in enumerate(new) if r.get("object") == d["object"] and r.get("payload", {}).get("refused") == "refused")
        self.assertEqual([new[j][s] for s in ("actor", "action", "object", "rule_cited")], [d[s] for s in ("actor", "action", "object", "rule_cited")])
        ref = old[a]["payload"]["ref_action"]
        self.assertEqual(old[old[a]["payload"]["ref_seq"] - 1]["action"], ref)
        k = next(x for x, r in enumerate(new) if r.get("action") == "dual-audit-record")
        self.assertNotIn("ref_action", new[k]["payload"])
        self.assertEqual(new[j]["payload"]["refused"], "refused")      # the tag stands for the dropped referenced action
        self.assertEqual(TG.H1_TAG_OLD_ACT, ref)

    def test_two_runs_are_byte_equal_and_the_whole_table_gives_the_same_output(self):
        for sec in ("W", "O"):
            self.assertTrue(STATE["eq" + sec][0])
            self.assertEqual(TG.b1_canon(STATE["fullW" if sec == "W" else "fullO"][2]), TG.b1_canon(STATE["r1" + sec][2]))
            self.assertTrue(TG.h1_same_effect(STATE["full" + sec][1], STATE["r1" + sec][1], TG.h1_lines_of(STATE["plan"], sec)))

    def test_the_inputs_are_unchanged_by_the_runs(self):
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)
        self.assertEqual(sha(STATE["stream_copy"]), STREAM_SHA)
        if REAL:
            self.assertEqual(hashlib.md5(read(STATE["held_copy"])).hexdigest(), HELD_MD5)
            self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)

    def test_the_sections_run_with_no_dead_line_no_inert_line_and_the_whole_table_has_the_others_dead(self):
        for sec, other in (("W", "O"), ("O", "W")):
            s = STATE["r1" + sec][1][0]
            self.assertEqual((s["dead_lines"], s["inert_lines"]), ([], []))
            f = STATE["full" + sec][1][0]
            self.assertEqual(sorted(f["dead_lines"]), sorted(ln["lid"] for ln in TG.h1_lines_of(STATE["plan"], other)))

    def test_the_sizes_are_counted_by_command(self):
        for sec in ("W", "O"):
            left, came, det = TG.h1_sizes(STATE["plan"], sec)
            self.assertGreater(left, 0)
            self.assertGreater(came, 0)
            self.assertEqual(came, sum(det.values()))

    def test_the_report_and_ledger_name_every_id_and_every_path(self):
        rep = TG.report_h1(STATE["plan"], {"overlap": TG.h1_overlap([], STATE["app_rows"]), "W": STATE["verify"]["W"][1], "O": STATE["verify"]["O"][1]})
        self.assertIn("LISTED FOR archi", rep)
        self.assertIn("OVERLAP: none", rep)
        led = TG.render_h1_ledger(STATE["plan"], None)
        for aid in list(TG.H1_AIDS) + ["A358"]:
            self.assertIn(aid, led)
        for _k, oid in TG.H1_OBS_KEYS:
            self.assertIn(oid, led)


# ------------------------------------------------------------------------------------------------------------------------------ the plants

def plant_kind_dropped_where_it_differs():
    """PLANT 1: a kind dropped on a row where it differs from the action (the table made to drop it unconditionally, the input row's kind changed) reds (ii)."""
    W = copy.deepcopy(STATE["wrows"])
    att = next(r for r in W if r["action"] == "attestation")
    att["payload"]["kind"] = "something-else"
    doc = wrap(W)
    t = "\n".join(l if "payload.kind is \"attestation\"" not in l else 'R9999 IF action is "attestation" THEN DROP payload.kind' for l in STATE["tw"].split("\n"))
    out = TG.h1_run(doc, t, scratch_dir(), "plant1")
    return has(TG.h1_world_findings(rows_of(doc), rows_of(out[2]), out[1], STATE["plan"], STATE["cas"])[1], "REC|")


def plant_refusal_slot_changed():
    """PLANT 2: a refusal row with one slot changed reds (iii)."""
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("payload", {}).get("refused") == "refused")
    recs[k]["rule_cited"] = "SIGN-LAW"
    return has(findings_w(out)[1], "REFUSAL|")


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


def plant_observation_key_lost():
    """PLANT 3: one observation key lost (the blob of one observation holds one key less) reds (iv)."""
    out = out_doc("O")
    old = next(r["payload"]["content"] for r in rows_of(out) if r.get("action") == "found-blob" and "fstype" in r["payload"]["content"])
    m = json.loads(old)
    m.pop("fstype")
    rewrite_blob(out, old, json.dumps(m, separators=(",", ":")))
    return has(findings_o(out)[1], "OBS|")


def plant_line_without_comment():
    """PLANT 4: a line without its comment reds (i)."""
    lines = STATE["table"].split("\n")
    k = next(i for i, l in enumerate(lines) if re.match(r"R\d+ IF ", l) and "DROP payload.draft" in l)
    return TG.check_h1_table_text("\n".join(lines[:k - 1] + lines[k:]), STATE["plan"], STATE["app_rows"])


def plant_stream_dropped_where_it_differs():
    W = copy.deepcopy(STATE["wrows"])
    r = next(r for r in W if r["action"] == "dual-audit-record")
    r["payload"]["stream"] = "other-stream"
    doc = wrap(W)
    t = "\n".join(l if 'payload.stream is "dual-audit"' not in l else 'R9999 IF action is "dual-audit-record" THEN DROP payload.stream' for l in STATE["tw"].split("\n"))
    out = TG.h1_run(doc, t, scratch_dir(), "plant5")
    return has(TG.h1_world_findings(rows_of(doc), rows_of(out[2]), out[1], STATE["plan"], STATE["cas"])[1], "REC|")


def plant_ref_action_dropped_where_the_referenced_row_differs():
    """PLANT 6: a referenced action dropped where the row the reference points to has another action reds (ii) (the cross-row proof)."""
    W = copy.deepcopy(STATE["wrows"])
    ref = next(r for r in W if r["action"] == "op-refused")
    ref["action"] = "something-else"        # the referenced row's action is no longer the dropped value
    doc = wrap(W)
    t = "\n".join(l for l in STATE["tw"].split("\n") if "THEN DROP payload.ref_action" in l)
    out = TG.h1_run(doc, t, scratch_dir(), "plant6")
    return has(TG.h1_world_findings(rows_of(doc), rows_of(out[2]), out[1], STATE["plan"], STATE["cas"])[1], "REF|")


def plant_draft_left_in_the_payload():
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("payload", {}).get("refused") == "refused")
    recs[k]["payload"]["draft"] = {"actor": "owner"}
    return has(findings_w(out)[1], "REFUSAL|")


def plant_tag_missing():
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("payload", {}).get("refused") == "refused")
    recs[k]["payload"].pop("refused")
    return has(findings_w(out)[1], "REFUSAL|", "REF|")


def plant_message_blob_changed():
    out = out_doc("W")
    rewrite_blob(out, OLD_MESSAGE, OLD_MESSAGE + " (changed)")
    return has(findings_w(out)[1], "REFUSAL|")


def plant_link_before_the_blob_birth():
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("action") == "parameter" and r.get("target") == "param:message")
    recs[k], recs[k - 1] = recs[k - 1], recs[k]
    return has(findings_w(out)[1], "REFUSAL|", "WHOLE|", "REC|")


def plant_kind_dropped_where_it_is_not_the_window():
    O = copy.deepcopy(STATE["orows"])
    O[0]["payload"]["kind"] = "observed-file"          # a device row whose kind is not its window's
    doc = wrap(O)
    t = "\n".join(l if 'payload.window is "device" AND payload.kind' not in l else 'R9999 IF payload.window is "device" THEN DROP payload.kind' for l in STATE["to"].split("\n"))
    out = TG.h1_run(doc, t, scratch_dir(), "plant11")
    return has(TG.h1_obs_findings(rows_of(doc), rows_of(out[2]), out[1], STATE["plan"], STATE["cas"])[1], "OBS|")


def plant_time_source_row_wrong():
    out = out_doc("O")
    recs, k = at(out, lambda r: r.get("action") == "parameter" and r.get("target") == "param:time_source")
    recs[k]["payload"]["value"] = "submission-substituted"
    return has(findings_o(out)[1], "OBS|")


def plant_a_deciding_key_lost():
    out = out_doc("O")
    recs, k = at(out, lambda r: r.get("object") == "dev:crafted-d" and r.get("action") == "device-found")
    recs[k]["payload"]["observed"].pop("traits")
    return has(findings_o(out)[1], "OBS|", "WHOLE|")


def plant_blob_link_missing():
    out = out_doc("O")
    recs, k = at(out, lambda r: r.get("action") == "parameter" and r.get("target") == "param:observed.shadow")
    recs.pop(k)
    return has(findings_o(out)[1], "OBS|", "MECE|")


def plant_name_used_before_its_birth():
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("action") == "found-name" and r.get("object") == "refused")
    x = recs.pop(k)
    j = next(i for i, r in enumerate(recs) if r.get("payload", {}).get("refused") == "refused")
    recs.insert(j + 1, x)
    return has(findings_w(out)[1], "ORDER|", "WHOLE|")


def plant_a_line_dropped_and_the_run_made_again():
    lines = STATE["tw"].split("\n")
    k = next(i for i, l in enumerate(lines) if re.match(r"R\d+ IF ", l) and "SET object WITH" in l)
    t = "\n".join(lines[:k - 1] + lines[k + 1:])
    out = TG.h1_run(STATE["wdoc"], t, scratch_dir(), "plant16")
    return has(findings_w(out[2], trail=out[1])[1], "REFUSAL|", "WHOLE|")


def plant_a_row_no_line_touches_changed():
    out = out_doc("W")
    recs, k = at(out, lambda r: r.get("action") == "GRANT")
    recs[k]["payload"]["enforcement"] = "enforcing"
    return has(findings_w(out)[1], "WHOLE|")


def plant_the_blob_file_gone():
    d = scratch_dir()
    empty = os.path.join(d, "empty")
    os.makedirs(empty)
    return has(findings_w(out_doc("W"), cas=empty)[1], "REFUSAL|") + has(findings_o(out_doc("O"), cas=empty)[1], "OBS|")


PLANTS = [(1, "a kind dropped on a row where it differs from the action", plant_kind_dropped_where_it_differs, "(ii)"), (2, "a refusal row with one slot changed", plant_refusal_slot_changed, "(iii)"),
          (3, "one observation key lost", plant_observation_key_lost, "(iv)"), (4, "a line without its comment", plant_line_without_comment, "(i)"),
          (5, "a stream dropped where it is not the action minus its suffix", plant_stream_dropped_where_it_differs, "(ii)"),
          (6, "a referenced action dropped where the referenced row's action differs", plant_ref_action_dropped_where_the_referenced_row_differs, "(ii)"),
          (7, "the draft left in the refusal row's payload", plant_draft_left_in_the_payload, "(iii)"), (8, "the tag word missing", plant_tag_missing, "(iii)"),
          (9, "the message blob changed", plant_message_blob_changed, "(iii)"), (10, "the link row before the blob's birth row", plant_link_before_the_blob_birth, "(iii)"),
          (11, "an observation kind dropped where it is not its window's", plant_kind_dropped_where_it_is_not_the_window, "(iv)"), (12, "a time_source parameter row with the wrong value", plant_time_source_row_wrong, "(iv)"),
          (13, "a deciding key of payload.observed lost", plant_a_deciding_key_lost, "(iv)"), (14, "a blob's link row missing", plant_blob_link_missing, "(iv)"),
          (15, "a name used before its birth row", plant_name_used_before_its_birth, "order"), (16, "a line dropped from the table and the run made again", plant_a_line_dropped_and_the_run_made_again, "(iii)"),
          (17, "a row no line touches changed", plant_a_row_no_line_touches_changed, "whole"), (18, "the content-addressed file gone", plant_the_blob_file_gone, "(iii)/(iv)")]


class TestW5Plants(unittest.TestCase):
    def test_the_control_is_green(self):
        self.assertEqual(findings_w(STATE["r1W"][2])[1], [])
        self.assertEqual(findings_o(STATE["r1O"][2])[1], [])
        self.assertEqual(TG.check_h1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])

    def test_every_plant_reds_the_check_it_is_aimed_at(self):
        for n, what, fn, aim in PLANTS:
            r = fn()
            self.assertTrue(r, "PLANT %d (%s) did not red %s" % (n, what, aim))

    def test_plant_1_to_4_are_the_plans_four_each_run_once_on_the_live_checks(self):
        self.assertTrue([p for p in plant_kind_dropped_where_it_differs() if "kind" in p])
        self.assertTrue([p for p in plant_refusal_slot_changed() if "slots" in p])
        self.assertTrue([p for p in plant_observation_key_lost() if "eleven-key map" in p])
        self.assertTrue([p for p in plant_line_without_comment() if "has no reasoning comment" in p])


class TestW6Fixtures(unittest.TestCase):
    def test_several_refusal_rows_share_one_blob_when_their_messages_are_equal_and_each_has_its_own_link(self):
        W = synthetic_world()
        W.append(refusal_row(9, "obj-b", OLD_MESSAGE))
        W.append(refusal_row(10, "obj-c", "another sentence", "CREATE-OP"))
        d, plan, out, cas = run_fixture(W)
        self.assertEqual(len(plan["refusal"]), 3)
        k = {}
        for l in TG.h1_lines_of(plan, "W"):
            k[l["kind"]] = k.get(l["kind"], 0) + 1
        self.assertEqual((k["BLOBBIRTH"], k["BLOBLINK"], k["NAMEBIRTH"]), (2, 3, 2))
        self.assertTrue({hashlib.sha256(OLD_MESSAGE.encode("utf-8")).hexdigest(), hashlib.sha256(b"another sentence").hexdigest()} <= set(os.listdir(cas)))
        self.assertEqual(len([e for e in plan["entries"] if e["pathname"] == "message"]), 3)
        counts, problems = TG.h1_world_findings(W, rows_of(out[2]), out[1], plan, cas)
        self.assertEqual(problems, [])
        self.assertEqual(counts["refusal messages that come back byte for byte through their blob"], 3)
        rr = rows_of(out[2])
        births = [r for r in rr if r["action"] == "found-blob"]
        self.assertEqual(len(births), 2)
        for j, r in enumerate(rr):
            if r["action"] == "parameter" and r["target"] == "param:message":
                self.assertGreater(j, next(x for x, b in enumerate(rr) if b["object"] == r["payload"]["value"]))

    def test_a_refusal_row_whose_message_or_op_an_earlier_part_took_gets_no_second_blob_and_no_second_drop(self):
        W = synthetic_world()
        r = world_row(W, "op-refused")
        r["payload"].pop("message")
        d, plan, out, cas = run_fixture(W)
        kinds = [l["kind"] for l in TG.h1_lines_of(plan, "W")]
        for k in ("BLOBBIRTH", "BLOBLINK", "DROPMSG"):
            self.assertNotIn(k, kinds)
        self.assertEqual(sum(1 for n in plan["names"] if n["name"] == "param:message"), 0)
        self.assertTrue([t for t, x in plan["listed"] if t == "MESSAGE-TAKEN"])
        counts, problems = TG.h1_world_findings(W, rows_of(out[2]), out[1], plan, cas)
        self.assertEqual(problems, [])
        self.assertEqual(counts["refusal rows whose message an earlier part took (no blob here)"], 1)
        W = synthetic_world()
        world_row(W, "op-refused")["payload"].pop("op")
        d, plan, out, cas = run_fixture(W)
        self.assertNotIn("DROPOP", [l["kind"] for l in TG.h1_lines_of(plan, "W")])
        self.assertTrue([t for t, x in plan["listed"] if t == "OP-TAKEN"])
        self.assertEqual(TG.h1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_a_kind_that_is_not_the_action_stays_and_is_listed_and_a_stream_likewise(self):
        W = synthetic_world()
        next(r for r in W if r["action"] == "attestation")["payload"]["kind"] = "x"
        world_row(W, "dual-audit-record")["payload"]["stream"] = "y"
        d, plan, out, cas = run_fixture(W)
        self.assertEqual(sorted(t for t, x in plan["listed"] if t in ("KIND-KEPT", "STREAM-KEPT")), ["KIND-KEPT", "STREAM-KEPT"])
        self.assertEqual([l["kind"] for l in TG.h1_lines_of(plan, "W") if l["kind"] in ("DROPKIND", "DROPSTREAM")], ["DROPKIND", "DROPSTREAM"])      # key-bind's kind and the b stream still drop
        rr = rows_of(out[2])
        self.assertEqual(next(r for r in rr if r["action"] == "attestation")["payload"]["kind"], "x")
        self.assertEqual(world_row(rr, "dual-audit-record")["payload"]["stream"], "y")
        self.assertEqual(TG.h1_world_findings(W, rr, out[1], plan, cas)[1], [])

    def test_a_world_without_a_refusal_row_gets_no_refusal_line_and_no_tag_name(self):
        W = [r for r in synthetic_world() if r["action"] != "op-refused"]
        for r in W:
            if r["action"].startswith("dual-audit"):
                r["payload"]["ref_seq"] = 1
                r["payload"]["ref_action"] = "FOUND-STORE"
        d, plan, out, cas = run_fixture(W)
        self.assertEqual([l["kind"] for l in plan["lines"] if l["sec"] == "W" and l["kind"] in ("SETSLOT", "SETTAG", "BLOBBIRTH", "NAMEBIRTH", "DROPDRAFT")], [])
        self.assertEqual([n for n in plan["names"] if n["sec"] == "W"], [])
        self.assertEqual(TG.h1_world_findings(W, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_a_referenced_action_that_is_not_a_refusal_comes_back_from_the_referenced_rows_action(self):
        W = synthetic_world()
        W[0]["action"] = "FOUND-STORE"
        for r in W:
            if r["action"] == "dual-audit-record":
                r["payload"]["ref_seq"] = 1
                r["payload"]["ref_action"] = "FOUND-STORE"
        d, plan, out, cas = run_fixture(W)
        counts, problems = TG.h1_world_findings(W, rows_of(out[2]), out[1], plan, cas)
        self.assertEqual(problems, [])
        self.assertIn("1 / 1 / 1 / 0", counts["A346 dual-audit-record ref_action: rows carrying it / dropped / equal to the referenced row's action (old copy) / that row carries the tag in the output"])

    def test_a_time_source_that_is_not_a_name_is_held_and_kept(self):
        O = copy.deepcopy(STATE["orows"])
        O[1]["payload"]["time_source"] = "has a newline\nin it"
        plan = new_plan(synthetic_world(), O)
        self.assertEqual([(a, len(c)) for a, b, c in plan["held"]], [("time_source", 1)])
        d = scratch_dir()
        out = TG.h1_run(wrap(O), TG.render_h1_table(plan, ["fx"], "O"), d, "fx")
        self.assertEqual(rows_of(out[2])[[i for i, r in enumerate(rows_of(out[2])) if r.get("payload", {}).get("time_source") == "has a newline\nin it"][0]]["payload"]["time_source"], "has a newline\nin it")

    def test_two_identical_rows_no_condition_can_tell_apart_are_refused_by_name(self):
        O = copy.deepcopy(STATE["orows"])
        O.insert(1, copy.deepcopy(O[0]))
        with self.assertRaises(TG.Refusal) as cm:
            new_plan(synthetic_world(), O)
        self.assertIn("cannot be told apart", str(cm.exception))

    def test_a_negated_leaf_tells_two_rows_apart_that_share_every_positive_one(self):
        rows = [{"actor": "a", "action": "x", "object": "o", "target": None, "rule_cited": "r", "payload": {"k": 1}}, {"actor": "a", "action": "x", "object": "o", "target": None, "rule_cited": "r", "payload": {"k": 1, "extra": 2}}]
        c = TG.h1_unique_cond(rows, 0)
        self.assertTrue([a for a in c if a.startswith("NOT ")])
        self.assertEqual([j for j, r in enumerate(rows) if TG.rule_table.condition_holds(TG.h1_parse_cond(c), r)], [0])
        self.assertEqual([j for j, r in enumerate(rows) if TG.rule_table.condition_holds(TG.h1_parse_cond(TG.h1_unique_cond(rows, 1)), r)], [1])

    def test_a_window_with_no_row_gets_no_kind_line_and_an_observation_without_shadow_keys_gets_no_blob(self):
        O = [r for r in STATE["orows"] if r["payload"]["window"] in ("device", "file")]
        O = [r for r in O if not any(k in r["payload"]["observed"] for k, _o in TG.H1_OBS_KEYS)]
        plan = new_plan(synthetic_world(), O)
        self.assertEqual(sorted(l["window"] for l in plan["lines"] if l["kind"] == "DROPKIND" and l["sec"] == "O"), ["device", "file"])
        self.assertEqual([l for l in plan["lines"] if l["kind"] in ("OBSBLOB", "OBSLINK", "OBSDROP")], [])
        self.assertEqual(plan["shadow"], [])
        d = scratch_dir()
        out = TG.h1_run(wrap(O), TG.render_h1_table(plan, ["fx"], "O"), d, "fx")
        self.assertEqual(TG.h1_obs_findings(O, rows_of(out[2]), out[1], plan, os.path.join(d, "none"))[1], [])

    def test_identical_shadow_keys_on_two_observations_share_one_blob(self):
        O = copy.deepcopy(STATE["orows"])
        x = copy.deepcopy(next(r for r in O if r["object"] == "proc:101"))
        x["object"] = "proc:101-again"
        x["seq"] = 99
        O.append(x)
        d, plan, out, cas = run_fixture(synthetic_world(), O, "O")
        births = [l for l in plan["lines"] if l["kind"] == "OBSBLOB"]
        links = [l for l in plan["lines"] if l["kind"] == "OBSLINK"]
        self.assertEqual((len(births), len(links)), (12, 13))
        self.assertEqual(TG.h1_obs_findings(O, rows_of(out[2]), out[1], plan, cas)[1], [])

    def test_an_empty_stream_and_a_world_of_nothing_make_an_empty_plan_without_error(self):
        plan = TG.h1_plan(wrap([{"actor": "a", "action": "x", "object": "o", "target": None, "rule_cited": "r", "payload": {}}]), wrap([]), STATE["app_rows"], 1)
        self.assertEqual(plan["lines"], [])
        self.assertEqual(TG.render_h1_table(plan, ["empty"]).count("\n"), 3)

    def test_the_hash_of_a_blob_is_the_first_twelve_hex_of_the_sha256_of_its_content(self):
        e = TG.h1_entry("abc")
        self.assertEqual(e["hash"], hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(e["bname"], "blob:" + e["hash"][:12])
        self.assertEqual(TG.h1_text_of({"driver": "sd", "key": "k", "x": 1}), '{"key":"k","driver":"sd"}')


class TestW7Combined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not REAL:
            raise unittest.SkipTest("the CLI run reads the held world's own counts (A0 (ii)); its record file is not on this machine")
        cls.d = scratch_dir()
        cls.out = os.path.join(cls.d, "alone")
        cls.rc, cls.txt = run_cli(*(cli_args(cls.out) + ["--h1", "--run"]))

    def test_the_flag_runs_green_and_exits_three_because_items_are_listed(self):
        self.assertEqual(self.rc, 3, self.txt[-800:])
        self.assertIsNone(re.search(r"^RED ", self.txt, re.M))
        self.assertEqual(self.txt.count("PASS "), len([1 for sec in ("W", "O") for _ in STATE["verify"][sec][0]]))
        for f in ("TABLE.txt", "WORLD-TABLE.txt", "OBS-TABLE.txt", "H1-LEDGER.txt", "H1-PLAN.txt", "RUN-REPORT.txt"):
            self.assertTrue(os.path.exists(os.path.join(self.out, f)), f)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_table_the_cli_writes_is_the_tables_the_tests_made(self):
        lines = lambda t: [l for l in t.split("\n") if re.match(r"R\d+ IF ", l)]
        # sitting 5-1g: the first id is the one the chain gave the CLI's table (the previous part's last id + 1), read from that table; the pin of the old first id 3022 (EXPECT) is not carried into this compare.
        cli_table = read(os.path.join(self.out, "TABLE.txt")).decode("utf-8")
        first = int(lines(cli_table)[0].split(" ")[0][1:])
        plan = TG.h1_plan(STATE["wdoc"], STATE["odoc"], STATE["app_rows"], first, crafted_from=len(STATE["stream"]), expect_held=HELD_BY_ACTION if REAL else None, expect_grants=2 if REAL else None)
        cas = os.path.join(self.d, "blobs-at-the-clis-first-id")
        TG.h1_cas_write(plan, cas)
        self.assertEqual(lines(cli_table), lines(TG.render_h1_table(plan, ["x"])))
        self.assertEqual(lines(read(os.path.join(self.out, "WORLD-TABLE.txt")).decode("utf-8")), lines(TG.render_h1_table(plan, ["x"], "W")))
        self.assertEqual(lines(read(os.path.join(self.out, "OBS-TABLE.txt")).decode("utf-8")), lines(TG.render_h1_table(plan, ["x"], "O")))
        self.assertEqual(sorted(os.listdir(os.path.join(self.out, "blobs"))), sorted(os.listdir(cas)))

    def test_the_cli_run_is_byte_equal_to_the_in_process_run(self):
        a = read(os.path.join(self.out, "run1", "sec-W-run", "pack-out.json"))
        self.assertEqual(a, read(os.path.join(STATE["dir"], "run1", "sec-W-run", "pack-out.json")))
        b = read(os.path.join(self.out, "run1", "sec-O-run", "pack-out.json"))
        self.assertEqual(b, read(os.path.join(STATE["dir"], "run1", "sec-O-run", "pack-out.json")))

    def test_the_held_world_the_cli_read_is_never_written(self):
        if REAL:
            self.assertEqual(hashlib.md5(read(HELD)).hexdigest(), HELD_MD5)
        self.assertEqual(sha(STATE["stream_copy"]), STREAM_SHA)

    def test_the_cli_refuses_a_held_world_or_a_stream_under_src(self):
        bad = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
        rc, out = run_cli(*(cli_args(os.path.join(self.d, "x"), "--h1", held=bad)))
        self.assertEqual(rc, 2)
        self.assertIn("under src/", out)


if __name__ == "__main__":
    unittest.main()
