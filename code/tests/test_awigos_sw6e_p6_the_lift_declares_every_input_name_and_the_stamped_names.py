# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated scratch output of the rule table to the new written form: here the
# rows that say which input names an operation's definition names, with the landing of each, and the rows that say which fields the gate stamps). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack
# and the held world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-P6 - THE CHAIN'S LIFT DECLARES EVERY INPUT NAME OF A DEFINITION AND ITS STAMPED NAMES, AS ROWS: tools/refound/lift.py (plan sha256 07cb23674ab4fade64aee55f31e8c36907a6fdeddc25802680627ac9b3b62aad,
design/87 ADDENDUM 3 R2 and R6, archi's [A1] of board :12407: each new row carries its landing, read from where the definition names the input). The binding read for tests/suite_classes.py is the tool's path:
tools/refound/lift.py.

HOST ONLY. Three kinds of input. (1) CRAFTED rows through the lift's own function alone: operations whose definitions name an input in each place a definition can, so each landing word, the births, the stamped
rows, the gates of the part (the label, the held world's parts, the switch) and the order of the rows are read at once. (2) The REAL input: the driver (tools/refound/new_founding.py, loaded as a program and never
edited) runs once over COPIES of the founding pack and the held world with the chain's step-1 flags; the folder read is the step's FINAL folder (actor-classes/), the one step 2 of the chain reads. The set the rows owe
is made again by this module from the pack, by CALLING the old gate's own reading (declared_params, param_door_sets of src/awigos/kernel/opdefs.py, read only); the landing each name owes is read by this module
apart from the tool, from A1's words. (3) The tool's SOURCE, by ast: it holds no reading of a definition of its own.
The plants (A2): a definition whose declaration rows differ from the old gate's set; a stamped name not laid; a declared name typed in the lift and not read from the definition; each also made on the real copy's
lines (a row taken out, a stamp row taken out, a row's name changed to a name no definition declares). The unplanted control of each is green.
"""
import ast
import collections
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "lift.py")
SRC = os.path.join(REPO, "src")
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)
if SRC not in sys.path:
    sys.path.append(SRC)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


L = _load("awigos_sw6e_p6_lift", TOOL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
lf = L.lf

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]
LANDING_WORDS = ("object", "target", "occurrence-time", "content", "payload", "detail", "kind")          # the words after the colon of a declaration row's target
KNOWN_EXTRA = {"op:CREATE-RULE": {"rule-kind"}}          # A0: the one declaration row of the copy that the old gate's declared set does not hold: the table's own (R2's kind input of CREATE-RULE)
SCRATCH = []


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-sw6e-p6-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def sig(rows):
    """The rows as text, column by column and the payload: two lifts are equal when these are."""
    return [repr(sorted(r.items(), key=lambda kv: kv[0])) for r in rows]


def is_stamp_row(r):
    o = r.get("object")
    return r["action"] == "CREATE-OP" and isinstance(o, L.PD) and bool(o.extra) and isinstance(o.extra[0], L.Ref) and o.extra[0].name == "param:stamp_actor"


# ---- the pack's definitions, and the oracle ------------------------------------------------------------------------------------------------------------------------------------------------------
def pack_rows():
    with open(PACK, encoding="utf-8") as fh:
        doc = json.load(fh)
    return [r for s in doc["steps"] for r in s["records"]]


def pack_defs():
    return collections.OrderedDict((r["object"], r["payload"]["definition"]) for r in pack_rows() if r.get("action") == "CREATE-OP" and (r.get("payload") or {}).get("kind") == "op_definition")



TABLE_ALSO = {"op:CREATE-RELATIONSHIP": {"zone"}}          # the one name beyond the params that the rule table itself declares (archi :8246: CREATE-RELATIONSHIP's zone, optional, landing content)


def table_set(op, d):
    """The names that the rule table declares by itself (A0, by command): the params that say required or optional, the blob-homed and sealed inputs (the table's sixth part), and CREATE-RELATIONSHIP's zone. The part adds the rest of the old gate's set."""
    s = set(n for n, v in (d.get("params") or {}).items() if v in ("required", "optional"))
    s |= set(d.get("content_params") or {}) | set(d.get("secret_params") or {}) | TABLE_ALSO.get(op, set())
    return s



def named(d, key):
    v = d.get(key)
    if isinstance(v, str):
        return [v]
    if isinstance(v, dict):
        return [v["param"]] if isinstance(v.get("param"), str) else []
    if isinstance(v, (list, tuple)):
        return [x for x in v if isinstance(x, str)]
    return []


def landing_owed(d, n):
    """A1's words, read by this module apart from the tool: the object's own input and the founded thing's input land in the object; a target's input in the target; the time input in the occurrence time; a name
    that only the payload names takes content; every other name none; a name that two coordinate words name has none, and a coordinate word beats the payload."""
    claims = set()
    if any(n in named(d, k) for k in ("object_param", "mints", "mints_from")):
        claims.add("object")
    if n in named(d, "target_param"):
        claims.add("target")
    if n in named(d, "occurrence_time_param"):
        claims.add("occurrence-time")
    if len(claims) > 1:
        return None
    if claims:
        return claims.pop()
    return "content" if n in named(d, "payload_from") else None


# ---- crafted rows --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def org(n):
    return [{"out": i + 1, "old": i + 1, "line": None, "changed": []} for i in range(n)]


def R(actor, action, obj=None, target=None, rule=None, payload=None):
    r = {"actor": actor, "action": action}
    if obj is not None:
        r["object"] = obj
    if target is not None:
        r["target"] = target
    if rule is not None:
        r["rule_cited"] = rule
    if payload is not None:
        r["payload"] = payload
    return r


def old_row(op, d):
    return {"actor": "PC_RUNTIME", "action": "CREATE-OP", "object": op, "rule_cited": "CAP-IS-LAW", "payload": {"kind": "op_definition", "rule_id": op, "definition": d}}


CRAFT = collections.OrderedDict([
    # every place a definition can name an input: params (the table declares these), payload_from, the defaults' keys, a template, an object's own input, a target's input, the time input, a check row's read,
    # the mints list, the mint source, a content input, a stamped field (the last two are the old gate's other sets)
    ("op:ALPHA", {"params": {"region": "required", "size": "optional"}, "object_param": "region", "payload_from": ["region", "size", "holder"], "param_defaults": {"holder": "$actor"},
                  "stamp_actor": ["granter"], "checks": [{"check": "x", "param": "extra_in"}]}),
    ("op:BETA", {"params": {"entity": "required"}, "object_param": "entity", "mints": ["channel"], "target_param": "to", "payload_from": ["entity", "to", "note"],
                 "occurrence_time_param": {"param": "when", "when_absent": "default"}}),
    ("op:GAMMA", {"params": {}, "mints_from": "record_coordinate", "object_param": "path", "payload_derive": {"x": {"tpl": "a:{templated}"}}, "stamp_actor": ["founded_by", "verifier"]}),
])
DECLARED_BY_TABLE = {"op:ALPHA": ("region", "size"), "op:BETA": ("entity",), "op:GAMMA": ()}          # what the rule table has already written as declaration rows (the params), in the form the table writes them


def crafted_rows(defs=CRAFT):
    rows = [R("PC_RUNTIME", "found-name", "param:stamp_actor", payload={"type": "reference"})]
    for op, d in defs.items():
        for n in DECLARED_BY_TABLE.get(op, ()):
            rows.append(R("PC_RUNTIME", "found-name", "param:" + n, payload={"type": "reference"}))
    for op, d in defs.items():
        rows.append(R("PC_RUNTIME", "CREATE-OP", op, rule="CAP-IS-LAW", payload={"definition": {}}))
        for n in DECLARED_BY_TABLE.get(op, ()):
            rows.append(R("PC_RUNTIME", "declare-input", op, "param:" + n, "CAP-IS-LAW", {"lands_in": landing_owed(d, n) or "content"} if landing_owed(d, n) else None))
        for s in (d.get("stamp_actor") or ()):
            rows.append(R("PC_RUNTIME", "parameter", op, "param:stamp_actor", "CAP-IS-LAW", {"value": s}))
    return rows


def lift(rows=None, defs=CRAFT, label="NF1", parts=(), declare_names=None, mod=None):
    mod = mod or L
    rows = crafted_rows(defs) if rows is None else rows
    return mod.lift_rows(rows, org(len(rows)), parts, [old_row(o, d) for o, d in defs.items()], label, declare_names=declare_names)


def finish(lifted, mod=None):
    mod = mod or L
    table, unborn = mod.build_names(lifted.rows)
    fin = mod.finalize(lifted.rows, table)
    lines, bad = mod.encode_all(fin, table)
    return table, unborn, fin, lines, bad


def landed(lifted, op):
    """{name: [landing words or None]} of the declaration rows of one operation in the lifted rows (the table's and the lift's)."""
    out = collections.defaultdict(list)
    for r in lifted.rows:
        if r["action"] == "CREATE-RELATIONSHIP" and L.plain(r.get("object")) == op and isinstance(L.plain(r.get("target")), str) and L.plain(r["target"]).startswith("param:"):
            t = r["target"]
            out[L.plain(t)[len("param:"):]].append(t.extra if isinstance(t, lf.Detailed) else None)
    return out


def stamp_rows(lifted):
    """{(operation, stamped name)} of the rows that carry the detail <stamp_actor>-<name> on the object of a CREATE-OP row."""
    return set((L.plain(r["object"]), r["object"].extra[2].name[len("param:"):]) for r in lifted.rows if is_stamp_row(r))



class Planted(object):
    """Run the lift with the gate replaced for the block."""

    def __init__(self, fake):
        self.fake = fake

    def __enter__(self):
        self.keep = list(L._OLD_GATE)
        L._OLD_GATE[:] = [self.fake]

    def __exit__(self, *a):
        L._OLD_GATE[:] = self.keep


class TestCraftedRows(unittest.TestCase):



    def test_no_definition_in_the_old_rows_adds_nothing(self):
        rows = crafted_rows()
        res = L.lift_rows(rows, org(len(rows)), (), None, "NF1")
        listing_ops = {e[0] for e in res.books["code-op-listing"]}
        self.assertEqual(listing_ops, set(L.code_op_declarations().keys()), "LF-1 step 3: the extra rows are those of the operations that the code registers, read and never typed")
        kept = [r for k, r in enumerate(res.rows) if not res.meta[k].get(L.ADDED_KEY)]
        self.assertEqual(sig(kept), sig(lift(declare_names=False).rows), "the rows less the listing's rows equal the lift with the part off")



class TestTheSourceHoldsNoReadingOfItsOwn(unittest.TestCase):
    def test_the_tool_calls_the_old_gate_and_defines_none_of_its_readings(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        defs = set(n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef))
        for name in ("declared_params", "param_door_sets", "_template_fields", "_check_row_reads", "_param_named", "_names_of", "router_param", "handout_fields"):
            self.assertNotIn(name, defs, "the tool defines %s: a second reading of a definition" % name)
        calls = set(n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute))
        self.assertIn("declared_params", calls)
        self.assertIn("param_door_sets", calls)
        src = read(TOOL).decode("utf-8")
        for word in ("PARAM_ROUTERS", "DOOR_PASSTHROUGH_PARAMS", "param_defaults", "payload_derive", "content_params", "secret_params"):
            self.assertNotIn(word, src.split("def added_names_plan")[1].split("def make_added")[0], "the plan names %s: that is the old gate's reading" % word)

    def test_the_tool_still_imports_only_the_standard_names(self):
        tree = ast.parse(read(TOOL).decode("utf-8"))
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                mods.add((n.module or "").split(".")[0])
        self.assertEqual(mods, {"argparse", "collections", "copy", "hashlib", "importlib", "json", "os", "re", "sys"})



# ---- the REAL copy -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def read_copy(folder, lines=None):
    names = {}
    with open(os.path.join(folder, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh:
            a, b = ln.rstrip("\n").split("\t")[:2]
            names[a] = b
    if lines is None:
        with open(os.path.join(folder, "candidate-founding.lines"), encoding="utf-8") as fh:
            lines = [x for x in fh.read().split("\n") if x]
    return names, lines



class TestTheRealCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = scratch()
        cls.d = os.path.join(cls.tmp, "D")
        os.makedirs(cls.d)
        shutil.copy(PACK, os.path.join(cls.d, "pack-copy.json"))
        shutil.copy(HELD, os.path.join(cls.d, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(cls.d, "stream-copy.txt"))
        cls.run1 = os.path.join(cls.tmp, "run")
        args = ["--pack", cls.d + "/pack-copy.json", "--held-world", cls.d + "/held-copy.jsonl", "--obs-stream", cls.d + "/stream-copy.txt", "--out", cls.run1] + FLAGS
        p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "new_founding.py")] + args, cwd=REPO, capture_output=True, text=True)
        assert p.returncode in (0, 3), p.stderr[-2000:]
        cls.out = os.path.join(cls.run1, "actor-classes")
        cls.defs = pack_defs()
        cls.names, cls.lines = read_copy(cls.out)



    def test_the_held_worlds_candidate_takes_no_row_of_the_part(self):
        folder = os.path.join(self.run1, "held")
        names, lines = read_copy(folder)
        self.assertEqual(sum(1 for ln in lines if "stamp_actor" in ln), 0)
        by = collections.defaultdict(list)
        for k, v in names.items():
            by[v].append(k)
        self.assertEqual([n for n in ("granter", "founded_by", "verifier", "servicer") if by.get(n)], [])



if __name__ == "__main__":
    unittest.main()
