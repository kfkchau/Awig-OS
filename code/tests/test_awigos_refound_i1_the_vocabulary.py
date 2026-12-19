# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (a script that writes the members of the category packs the founding creates, the capabilities by actor class and the
# levels with their operation, syscall, errno and rule, as relationship rows from the pack to the member with parameter rows on the link, and the tunnel's target as a link row, and proves over a scratch copy of the founding
# pack that every old value comes back). HOST ONLY: scratch copies, no guest, no boot, no lock.
# NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-REFOUND-I1 - THE TABLE WRITES THE VOCABULARY PACKS' MEMBERS AND THE TUNNEL TARGET AS RELATIONSHIP ROWS, AND A SCRATCH RUN SHOWS NONE IS LOST: tools/refound/table_gen.py --i1.
(the plan, sha256 7dedcfd7cd28dc8f48dc28a0ae2b4f41bb8aaf975973fbae82ff39df88129654, 44 lines, countersigned at board :8409 on archi's meanings of :8400. The binding read for tests/suite_classes.py is the tool's path:
tools/refound/table_gen.py.)

HOST ONLY. The real pack (src/awigos/founding/founding-pack.json) is only COPIED, once, into a scratch folder this module makes and removes by its explicit path; every run is over the copy.
Every expected value is typed by hand from the unit's A0 census and A2 runs (taken by command before this module was written), never read back from the tool (rule 16).

  V0  static: the tool source carries the provenance header, opens no path of the plans folder, none of the old estate name; this module none; the constants are the rulings; the errno table is the host's; the src sites
      the table cites as readers are there.
  V1  THE CENSUS: the levels (27 rows, 152 entries), the capabilities map, the tunnel target, the references and where they are born, by hand from the raw pack; Appendix A's rows agree; a changed row refuses.
  V2  THE READING: the account of each entry; a prose entry, an unknown key, an errno outside the table, an op born by no row; a list kept whole; the anchor of a row the pack creates twice.
  V3  THE TABLE: 223 lines R1478 to R1700, each preceded by its reasoning comment and its ruling; typed lines by hand; the table's own check is green and red for a missing line, a missing comment, a changed line.
  V4  THE NAMES: the five attribute names born once before first use with their types; a name an earlier part holds refuses.
  V5  THE COMBINED RUN (the first half, parts one to five-b and five-c, then this part): 276 in, 1960 out; the oracle and the inverse; every check green; the keys gone; the lists rebuilt by hand from the rows; two runs byte-equal.
  V6  THE PLANTS: PLANT 1 a member dropped, PLANT 2 two levels swapped, PLANT 3 an errno written as text, PLANT 4 a line without its comment, and five more; each reds its check; the control is green.
  V7  STOP (a): more than ten entries fitting no name refuse; the written form's glyph rule makes that so on the real pack; an op born by no row is listed and not written.
  V8  THE LAW: the tool refuses a pack or an output folder under src/, needs --out, refuses --check, refuses --i1 with another part but --names; the chain with this part in N1's names part is as disclosed; the real pack is byte-equal.
"""
import copy
import errno as errno_mod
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
TOOL = os.path.join(REPO, "tools", "refound", "table_gen.py")
PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SRC = os.path.join(REPO, "src", "awigos")
C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
Q4 = os.path.join(C1, "Q4.txt")
PATHS = os.path.join(C1, "commands", "q4-paths.tsv")
Q3 = os.path.join(C1, "commands", "q3-table.tsv")
OVERRIDES = os.path.join(REPO, "tools", "refound", "papers_overrides.tsv")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A.md")

# typed by hand from the unit's A0 census and A2 runs
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
# sitting 5-1g: the two pack hashes and the inserted-rows count of the old list are retired (see test_rows_and_hashes); the counts below stay as the input rows and as the rows this part adds (1960 - 1741 = 219)
ROWS_IN, EARLIER_ROWS, COMBINED_OUT = 276, 1741, 1960
LINES, FIRST_ID, LAST_ID = 223, 1478, 1700
KIND_LINES = {"NAMEBIRTH": 5, "MEMBER": 133, "PARAM": 72, "CAPMEMBER": 4, "CAPPARAM": 4, "TUNNEL": 1, "DROP": 4}
# the CREATE-INFO rows that carry levels: pack row (1-based) -> (object, entries, written)
LEVELS = [(4, "pack:ontology-terms", 23, True), (69, "pack:actor-classes", 3, False), (70, "pack:venn2-geometry", 5, True), (71, "pack:strength-levels", 5, True), (72, "pack:dual-audit-actions", 12, True),
          (73, "pack:syscall-ops", 8, True), (74, "pack:rule-errno", 7, True), (75, "pack:law-lifecycle-actions", 8, True), (76, "pack:authority-actions", 1, True), (77, "pack:emit-actions", 1, True),
          (78, "pack:structure-actions", 2, True), (79, "pack:syscall-ops", 13, True), (80, "pack:rule-errno", 8, True), (81, "pack:derivations", 9, True), (82, "pack:derivation-compositions", 3, True),
          (194, "pack:actor-classes", 3, True), (195, "pack:class-ceilings", 2, True), (252, "pack:actor-axes", 6, True), (253, "pack:axis-tags", 3, False), (254, "pack:axis-single-or-organisation", 2, True),
          (255, "pack:axis-seen", 2, True), (256, "pack:axis-ruled", 2, True), (257, "pack:axis-hardware", 2, True), (258, "pack:axis-category", 2, True), (259, "pack:familiar-names", 7, True),
          (261, "pack:place-unread-names", 10, False), (262, "pack:device-known-defaults", 3, False)]
FAIL_NO_NAME = ["system — pure S", "human — S and U", "agentic — U only", "S+U", "a system actor, named by the constitution, not established by a row", "witnessed, not established",
                "block.serial=QM00001", "block.serial=QM00002", "network.mac=52:54:00:12:34:56"]
SPACED_WRITTEN = ["human user", "LLM model", "user application"]
SYSCALL_OPS_73 = [("open", "FILE-CREATE"), ("write", "FILE-WRITE"), ("unlink", "FILE-UNLINK"), ("chmod", "FILE-PERM"), ("mmap", "MEM-GRANT"), ("mount", "MOUNT"), ("socket", "COMMS-OPEN"), ("sendmsg", "COMMS-SEND")]
RULE_ERRNO_74 = [("MEM-LAW-BUDGET", "ENOMEM", 12), ("FS-LAW-PERM", "EACCES", 13), ("FS-LAW-NAMESPACE", "EACCES", 13), ("CAP-IS-LAW", "EPERM", 1), ("SIGHT-IS-LAW", "EACCES", 13), ("P3-CLOSURE", "ENOSYS", 38), ("ROOT-NEG-6", "EEXIST", 17)]
CAPS = {"human": ["structured-arm", "unstructured-arm"], "ai": ["unstructured-arm"], "program": ["structured-arm"]}
# the operations the levels name (21 references on pack rows 73 and 79) are created AFTER those rows; the rules (15 references) BEFORE
OPS_AFTER = 21
RULES_BEFORE = 15
N1_RED = ["AMEND-BUDGET", "HALT-WATCHER", "MOUNT", "REGISTER-CAPABILITY", "RESOLVE-WATCHER", "SCHED-HALT", "SCHED-KILL", "VERIFY-ACCOUNT", "VERIFY-SECRET",
          "AMEND-PACK", "CREATE-OBLIGATION", "RETIRE-RULE", "CREATE-SPACE", "CREATE-ROLE"]       # the names the chain with this part in it shows used before they exist (N1's order check), see V8
N1_RED_NAMES = len(N1_RED)

EVIDENCE = "AWIG-REFOUND-I1-THE-TABLE-WRITES-THE-VOCABULARY-PACKS-MEMBERS-AND-THE-TUNNEL-TARGET-AS-RELATIONSHIP-ROWS-AND-A-SCRATCH-RUN-SHOWS-NONE-IS-LOST"
RECHECK = os.path.join(REPO, "planning", "evidence", EVIDENCE, "commands", "recheck.py")

SCRATCH = []
_N = itertools.count(1)


def scratch_dir():
    d = tempfile.mkdtemp(prefix="awigos-i1-test-")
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
    spec = importlib.util.spec_from_file_location("i1_table_gen_under_test_%d" % next(_N), TOOL)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


TG = load_tool()
STATE = {}


def setUpModule():
    d = scratch_dir()
    copy_path = os.path.join(d, "pack-copy.json")
    shutil.copyfile(PACK, copy_path)
    assert sha(copy_path) == PACK_SHA, "the scratch copy is not the founding pack"
    doc = TG.translate.load_pack_bytes(read(copy_path))
    app_rows, app_counts = TG.read_appendix(APPENDIX)
    res = TG.papers.build(Q4, PATHS, Q3, OVERRIDES, 359, 737)
    t2 = TG.make_plan(doc, TG.first_half(res, app_rows, app_counts))
    ctx = TG.i1_o1_context(doc, t2, app_rows, copy_path, PATHS, os.path.join(d, "ctx"))
    early = ctx["early"] + "\n" + ctx["table9"]
    early_path = os.path.join(d, "EARLIER.txt")
    write(early_path, early)
    earlier = TG.run_scratch(copy_path, early_path, PATHS, os.path.join(d, "earlier"))
    plan = TG.i1_plan(doc, app_rows, ctx["plan9"]["last_id"] + 1, ctx["names"], ctx["things"])
    table = TG.render_i1_table(plan, ["x"])
    both_path = os.path.join(d, "BOTH.txt")
    write(both_path, early + "\n" + table)
    STATE.update(dir=d, copy=copy_path, doc=doc, app_rows=app_rows, plan=plan, ctx=ctx, table=table, early=early, t2=t2, earlier=earlier, prev=earlier[2])
    STATE["c1"] = TG.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb1"))
    STATE["c2"] = TG.run_scratch(copy_path, both_path, PATHS, os.path.join(d, "comb2"))
    STATE["cout1"], STATE["cout2"] = os.path.join(d, "comb1"), os.path.join(d, "comb2")


def rows_of(doc):
    return TG.all_rows(doc)


def run_cli(*args):
    r = subprocess.run([sys.executable, "-I", TOOL] + list(args), capture_output=True, text=True, cwd=REPO, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return r.returncode, r.stdout + r.stderr


def cli_args(pack, out=None, *extra):
    a = ["--pack", pack, "--q4", Q4, "--paths", PATHS, "--q3", Q3, "--overrides", OVERRIDES, "--appendix", APPENDIX, "--inventory", PATHS]
    if out:
        a += ["--out", out]
    return a + list(extra)


def run_text(text, early_text=None, pack=None):
    d = scratch_dir()
    p = os.path.join(d, "table.txt")
    pre = STATE["early"] if early_text is None else early_text
    write(p, (pre + "\n" + text) if pre else text)
    return TG.run_scratch(pack or STATE["copy"], p, PATHS, os.path.join(d, "out"))[2]


def checks(text, doc_in=None, pack=None):
    """The three checks a plant aims at: the findings by tag, the born names, the table's own check."""
    out = run_text(text, None, pack)
    _c, _per, items = TG.i1_findings(doc_in or STATE["doc"], STATE["prev"], out)
    _n, names_p = TG.i1_names_findings(doc_in or STATE["doc"], out)
    return items, names_p, TG.check_i1_table_text(text, STATE["plan"], STATE["app_rows"])


def direct(doc_out):
    _c, _per, items = TG.i1_findings(STATE["doc"], STATE["prev"], doc_out)
    _n, names_p = TG.i1_names_findings(STATE["doc"], doc_out)
    return items, names_p


def line_of(kind, pred=None):
    return next(l for l in STATE["plan"]["lines"] if l["kind"] == kind and (pred is None or pred(l)))


def lines_of(kind):
    return [l for l in STATE["plan"]["lines"] if l["kind"] == kind]


def table_lines():
    return STATE["table"].split("\n")


def lid_index(lid):
    return next(k for k, l in enumerate(table_lines()) if l.startswith(lid + " IF "))


def without(lids):
    raw = table_lines()
    skip = set()
    for lid in lids:
        i = lid_index(lid)
        skip.update((i - 1, i))
    return "\n".join(l for k, l in enumerate(raw) if k not in skip)


def edited(lid, fn, raw=None):
    raw = list(raw if raw is not None else table_lines())
    i = lid_index(lid)
    raw[i] = fn(raw[i])
    return "\n".join(raw)


def cdoc():
    return copy.deepcopy(STATE["c1"][2])


def fresh_plan(doc=None, app_rows=None, names=None, things=None):
    return TG.i1_plan(doc or STATE["doc"], app_rows or STATE["app_rows"], FIRST_ID, STATE["ctx"]["names"] if names is None else names, STATE["ctx"]["things"] if things is None else things)


def info_rows(doc):
    return [r for r in rows_of(doc) if r["action"] == "CREATE-INFO"]


def groups_of(doc):
    return TG.i1_split(rows_of(doc))


def mine_after(doc, k):
    """The rows this part put after the k-th original row of the combined output (after the earlier parts' own)."""
    _r, _b, a = groups_of(doc)[k]
    _r2, _b2, ap = groups_of(STATE["prev"])[k]
    return a[len(ap):]


def pack_row(doc, n):
    return rows_of(doc)[n - 1]


class TestV0Static(unittest.TestCase):
    def test_source_carries_the_header_opens_no_plans_path_and_no_old_estate_name(self):
        src = read(TOOL).decode("utf-8")
        self.assertTrue(src.split("\n")[1].startswith("# Awig OS provenance · FRAME: systems-architecture"))
        self.assertNotIn("planning" + "/", src)
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_this_module_carries_no_old_estate_name(self):
        src = read(os.path.abspath(__file__)).decode("utf-8")
        self.assertIsNone(re.search("gov" + "[-_]?" + "os", src, re.I))

    def test_the_inputs_are_the_ones_the_census_was_taken_over(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(len(rows_of(STATE["doc"])), ROWS_IN)

    def test_the_constants_are_the_rulings(self):
        self.assertEqual(TG.I1_RULING, ":8400")
        self.assertEqual((TG.INFO_ACTION, TG.TUNNEL_ACTION, TG.LEVELS_KEY, TG.CAPS_KEY, TG.TARGET_KEY), ("CREATE-INFO", "CREATE-TUNNEL", "levels", "capabilities", "target"))
        self.assertEqual(TG.I1_LEVEL_KEYS, ("op", "syscall", "errno", "rule"))
        self.assertEqual([TG.pname(TG.I1_LEVEL_ATTR[k]) for k in TG.I1_LEVEL_KEYS], ["param:level-op", "param:level-syscall", "param:level-errno", "param:level-rule"])
        self.assertEqual(TG.pname(TG.I1_CAP_ATTR), "param:capability-class")
        self.assertEqual(TG.I1_ATTR_TYPE, {"op": "reference", "syscall": "reference", "rule": "reference", "errno": "whole-number", "class": "reference"})
        self.assertEqual((TG.I1_HELD_MAX, TG.I1_NAME_RULE, TG.GEOMETRY), (10, "chain", "IN"))
        self.assertEqual(TG.I1_AIDS["target"], ("A237", "target"))

    def test_the_founded_names_cannot_meet_an_input_name(self):
        for nm in [TG.pname(TG.I1_LEVEL_ATTR[k]) for k in TG.I1_LEVEL_KEYS] + [TG.pname(TG.I1_CAP_ATTR)]:
            self.assertIn("-", nm[len("param:"):])
        self.assertIn("param:rule", STATE["ctx"]["things"])         # the collision the hyphen avoids: T4 holds param:rule and param:class as input names
        self.assertIn("param:class", STATE["ctx"]["things"])
        for nm in [TG.pname(TG.I1_LEVEL_ATTR[k]) for k in TG.I1_LEVEL_KEYS] + [TG.pname(TG.I1_CAP_ATTR)]:
            self.assertNotIn(nm, STATE["ctx"]["things"])

    def test_the_errno_table_is_the_hosts_and_is_one_to_one(self):
        self.assertEqual(TG.I1_ERRNO, (("EPERM", 1), ("ENOMEM", 12), ("EACCES", 13), ("EEXIST", 17), ("ENOSYS", 38)))
        for sym, num in TG.I1_ERRNO:
            self.assertEqual(getattr(errno_mod, sym), num, sym)
        self.assertEqual(len(set(n for _s, n in TG.I1_ERRNO)), len(TG.I1_ERRNO))
        self.assertEqual(TG.I1_ERRNO_SYM[12], "ENOMEM")
        syms = set(e["errno"] for r in info_rows(STATE["doc"]) if isinstance((r.get("payload") or {}).get("levels"), list) for e in r["payload"]["levels"] if isinstance(e, dict) and "errno" in e)
        self.assertEqual(syms, set(s for s, _n in TG.I1_ERRNO))


    def test_the_part_has_its_own_flag_and_is_not_a_default(self):
        src = read(TOOL).decode("utf-8")
        self.assertIn('ap.add_argument("--i1", action="store_true"', src)
        self.assertIn("def names_earlier_chain(doc, t2_entries, app_rows, with_opkeys=False, o1_ctx=None):", src)        # the earlier chain function is not touched (O1's module pins its signature)
        self.assertIn("def i1_extend_chain(doc, t2_entries, app_rows, early, pack, inventory, scratch):", src)
        self.assertIn("if args.i1 and not args.names:", src)


class TestV1TheCensus(unittest.TestCase):
    def test_the_levels_rows_and_entries_by_hand(self):
        rows = rows_of(STATE["doc"])
        got = [(i + 1, r["object"], len(r["payload"]["levels"])) for i, r in enumerate(rows) if r["action"] == "CREATE-INFO" and "levels" in r["payload"]]
        self.assertEqual(got, [(n, o, k) for n, o, k, _w in LEVELS])
        self.assertEqual(len(got), 27)
        self.assertEqual(sum(k for _n, _o, k in got), 152)
        shapes = [type(e).__name__ for i, r in enumerate(rows) if r["action"] == "CREATE-INFO" and "levels" in r["payload"] for e in r["payload"]["levels"]]
        self.assertEqual((shapes.count("str"), shapes.count("dict")), (116, 8 + 7 + 13 + 8))

    def test_the_two_packs_created_twice_and_the_third(self):
        objs = [r["object"] for r in rows_of(STATE["doc"]) if r["action"] == "CREATE-INFO"]
        self.assertEqual(sorted(o for o in set(objs) if objs.count(o) > 1), ["pack:actor-classes", "pack:rule-errno", "pack:syscall-ops"])

    def test_the_dict_entries_by_hand(self):
        r73 = pack_row(STATE["doc"], 73)["payload"]["levels"]
        self.assertEqual([(e["syscall"], e["op"]) for e in r73], SYSCALL_OPS_73)
        self.assertEqual([list(e) for e in r73], [["syscall", "op"]] * 8)
        r74 = pack_row(STATE["doc"], 74)["payload"]["levels"]
        self.assertEqual([(e["rule"], e["errno"]) for e in r74], [(a, b) for a, b, _n in RULE_ERRNO_74])
        self.assertEqual([list(e) for e in r74], [["rule", "errno"]] * 7)
        self.assertEqual(len(pack_row(STATE["doc"], 79)["payload"]["levels"]), 13)
        self.assertEqual(pack_row(STATE["doc"], 80)["payload"]["levels"][-1], {"rule": "NET-LAW-GRANT", "errno": "EACCES"})
        self.assertEqual([e["op"] for e in pack_row(STATE["doc"], 79)["payload"]["levels"] if e["syscall"] == "socket"], ["SOCKET-OPEN"])

    def test_the_capabilities_map_and_the_tunnel_by_hand(self):
        rows = rows_of(STATE["doc"])
        caps = [(i + 1, r["object"], r["payload"]["capabilities"]) for i, r in enumerate(rows) if r["action"] == "CREATE-INFO" and "capabilities" in r["payload"]]
        self.assertEqual(caps, [(195, "pack:class-ceilings", CAPS)])
        self.assertEqual([list(v) for v in caps[0][2].values()], [list(v) for v in CAPS.values()])
        self.assertEqual(sum(1 for r in rows if r["action"] == "CREATE-INFO" and "capability_vocabulary" in r["payload"]), 0)
        tun = [(i + 1, r["object"], r["payload"]) for i, r in enumerate(rows) if r["action"] == "CREATE-TUNNEL"]
        self.assertEqual(tun, [(6, "owner-tunnel", {"name": "owner-tunnel", "sender": "owner", "target": "SYSTEM", "permitted": "instruction information"})])
        self.assertEqual(rows[1]["object"], "SYSTEM")

    def test_the_entries_that_fit_no_name_by_hand(self):
        bad = [e for r in info_rows(STATE["doc"]) for e in (r["payload"].get("levels") or []) if isinstance(e, str) and not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.:@ -]{0,59}$", e)]
        self.assertEqual(bad, FAIL_NO_NAME)
        self.assertEqual(len(bad), 9)
        spaced = [e for r in info_rows(STATE["doc"]) for e in (r["payload"].get("levels") or []) if isinstance(e, str) and " " in e]
        self.assertEqual(len(spaced), 16)
        self.assertEqual([e for e in spaced if e not in FAIL_NO_NAME][:3], SPACED_WRITTEN)

    def test_the_references_and_where_they_are_born(self):
        rows = rows_of(STATE["doc"])
        born = {}
        for i, r in enumerate(rows):
            born.setdefault(r.get("object"), i)
        ops = [(i, e["op"]) for i in (72, 78) for e in rows[i]["payload"]["levels"]]
        rules = [(i, e["rule"]) for i in (73, 79) for e in rows[i]["payload"]["levels"]]
        self.assertEqual((len(ops), len(rules)), (OPS_AFTER, RULES_BEFORE))
        for i, o in ops:
            self.assertGreater(born["op:" + o], i, o)
        for i, rl in rules:
            self.assertLess(born[rl], i, rl)
        self.assertEqual(len(STATE["plan"]["refs"]), 36)
        self.assertEqual(sum(1 for r_ in STATE["plan"]["refs"] if not r_[3]), 0)
        self.assertEqual(STATE["plan"]["unborn"], [])
        self.assertEqual(len(STATE["plan"]["late"]), OPS_AFTER)

    def test_the_other_keys_of_these_rows_are_not_this_parts(self):
        keys = {}
        for r in info_rows(STATE["doc"]):
            for k in r["payload"]:
                keys[k] = keys.get(k, 0) + 1
        self.assertEqual({k: keys[k] for k in ("definitions", "note", "regions", "text", "relationship", "source", "composed_from", "amends")},
                         {"definitions": 1, "note": 3, "regions": 1, "text": 12, "relationship": 1, "source": 1, "composed_from": 1, "amends": 2})

    def test_the_appendix_rows_agree_with_the_pack(self):
        want = {"A005": ("capabilities", 1), "A006": ("capabilities.<class>", 1), "A007": ("capabilities.<class>[]", 1), "A015": ("levels", 27), "A016": ("levels[]", 27),
                "A017": ("levels[].errno", 2), "A018": ("levels[].op", 2), "A019": ("levels[].rule", 2), "A020": ("levels[].syscall", 2)}
        for aid, (field, n) in want.items():
            a = STATE["app_rows"][aid]
            self.assertEqual((a[2], a[3], int(a[5].split("/")[0])), ("CREATE-INFO", field, n), aid)
        a = STATE["app_rows"]["A237"]
        self.assertEqual((a[2], a[3], a[5]), ("CREATE-TUNNEL", "target", "1/1"))

    def _bad_appendix(self, aid, old, new):
        text = read(APPENDIX).decode("utf-8")
        row = [ln for ln in text.split("\n") if ln.startswith("| %s |" % aid)][0]
        d = scratch_dir()
        p = os.path.join(d, "appendix-bad.md")
        write(p, text.replace(row, row.replace(old, new, 1)))
        rows, _c = TG.read_appendix(p)
        return rows

    def test_a_changed_appendix_field_refuses(self):
        rows = self._bad_appendix("A018", "| levels[].op |", "| levels[].opx |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A018", str(cm.exception))

    def test_a_changed_appendix_count_refuses(self):
        rows = self._bad_appendix("A015", "| 27/31 |", "| 26/31 |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A015", str(cm.exception))

    def test_a_changed_tunnel_count_refuses(self):
        rows = self._bad_appendix("A237", "| 1/1 |", "| 0/1 |")
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(app_rows=rows)
        self.assertIn("A237", str(cm.exception))

    def test_a_pack_that_is_not_the_one_refuses(self):
        d2 = copy.deepcopy(STATE["doc"])
        del rows_of(d2)[3]["payload"]["levels"]
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(doc=d2)
        self.assertIn("26 rows with levels", str(cm.exception))
        d3 = copy.deepcopy(STATE["doc"])
        for r in rows_of(d3):
            if r["action"] == "CREATE-INFO" and r["object"] == "pack:strength-levels":
                r["payload"]["levels"].append({"syscall": "x", "op": "MOUNT"})
        with self.assertRaises(TG.Refusal) as cm3:                   # a third pack with a map entry changes the count of A018, which is the appendix's
            fresh_plan(doc=d3)
        self.assertIn("A018", str(cm3.exception))

    def test_a_pack_that_already_holds_link_rows_refuses(self):
        d = copy.deepcopy(STATE["doc"])
        rows_of(d)[10]["action"] = "CREATE-RELATIONSHIP"
        with self.assertRaises(TG.Refusal):
            fresh_plan(doc=d)


class TestV2TheReading(unittest.TestCase):
    OBJ = {"op:MOUNT": True, "MEM-LAW-BUDGET": True}

    def test_a_string_is_a_member_and_a_spaced_name_is_a_name_by_t3s_test(self):
        self.assertEqual(TG.i1_entry("item", self.OBJ)["kind"], "NAME")
        self.assertEqual(TG.i1_entry("human user", self.OBJ)["handle"], "human user")
        self.assertEqual(TG.i1_entry("S+U", self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry("system — pure S", self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry("", self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry(12, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry("x" * 61, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry("x" * 60, self.OBJ)["kind"], "NAME")

    def test_a_map_entry_is_named_by_its_first_value_and_keeps_its_key_order(self):
        e = TG.i1_entry({"syscall": "mount", "op": "MOUNT"}, self.OBJ)
        self.assertEqual((e["kind"], e["handle"], e["params"]), ("ENTRY", "mount", [("syscall", "mount", "mount"), ("op", "MOUNT", "MOUNT")]))
        e = TG.i1_entry({"rule": "MEM-LAW-BUDGET", "errno": "ENOMEM"}, self.OBJ)
        self.assertEqual((e["kind"], e["handle"], e["params"]), ("ENTRY", "MEM-LAW-BUDGET", [("rule", "MEM-LAW-BUDGET", "MEM-LAW-BUDGET"), ("errno", 12, "ENOMEM")]))
        e = TG.i1_entry({"op": "MOUNT", "syscall": "mount"}, self.OBJ)
        self.assertEqual([k for k, _v, _o in e["params"]], ["op", "syscall"])
        self.assertEqual(e["handle"], "MOUNT")

    def test_the_cases_that_fail(self):
        self.assertEqual(TG.i1_entry({"syscall": "mount", "flavour": "x"}, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry({}, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry(["a"], self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry({"rule": "MEM-LAW-BUDGET", "errno": "EBADF"}, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry({"rule": "MEM-LAW-BUDGET", "errno": 12}, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry({"rule": 7, "errno": "ENOMEM"}, self.OBJ)["kind"], "FAIL")
        self.assertEqual(TG.i1_entry({"syscall": "mount", "op": "a b!"}, self.OBJ)["kind"], "FAIL")

    def test_an_op_or_a_rule_born_by_no_row_is_listed_and_not_written(self):
        e = TG.i1_entry({"syscall": "x", "op": "NOT-AN-OP"}, self.OBJ)
        self.assertEqual((e["kind"], e.get("unborn")), ("FAIL", ("op", "NOT-AN-OP")))
        e = TG.i1_entry({"rule": "NO-SUCH-RULE", "errno": "ENOMEM"}, self.OBJ)
        self.assertEqual((e["kind"], e.get("unborn")), ("FAIL", ("rule", "NO-SUCH-RULE")))
        self.assertEqual(TG.i1_entry({"syscall": "x", "op": "MOUNT"}, self.OBJ)["kind"], "ENTRY")

    def test_a_list_with_one_failing_entry_is_kept_whole(self):
        a = TG.i1_analyse_row({"payload": {"levels": ["ok", "no good!"]}}, self.OBJ)
        self.assertEqual((a["levels"]["state"], a["levels"]["fails"], len(a["levels"]["entries"])), ("HELD", 1, 2))
        a = TG.i1_analyse_row({"payload": {"levels": ["ok", "fine"]}}, self.OBJ)
        self.assertEqual((a["levels"]["state"], a["levels"]["fails"]), ("WRITE", 0))
        for bad in ([], "x", None, {"a": 1}):
            a = TG.i1_analyse_row({"payload": {"levels": bad}}, self.OBJ)
            self.assertEqual(a["levels"]["state"], "HELD", bad)

    def test_a_map_of_capabilities(self):
        a = TG.i1_analyse_row({"payload": {"capabilities": {"human": ["a", "b"], "ai": ["a"]}}}, self.OBJ)
        self.assertEqual((a["caps"]["state"], a["caps"]["members"]), ("WRITE", [("human", "a"), ("human", "b"), ("ai", "a")]))
        for bad in ({}, {"human": []}, {"human": ["bad!"]}, {"bad class!": ["a"]}, {"human": "a"}, [], None):
            a = TG.i1_analyse_row({"payload": {"capabilities": bad}}, self.OBJ)
            self.assertEqual(a["caps"]["state"], "HELD", bad)

    def test_the_anchor_of_a_row_the_pack_creates_twice_tells_the_rows_apart(self):
        rows = STATE["plan"]["rows"]
        for first, second in ((72, 78), (73, 79), (68, 193)):
            c1, c2 = TG.i1_anchor_cond(rows, first), TG.i1_anchor_cond(rows, second)
            self.assertNotEqual(c1, c2)
            for cond, idx in ((c1, first), (c2, second)):
                ln = TG.rule_table.parse_table("R9 %s THEN INSERT AFTER row WITH {}" % cond)[0]
                self.assertEqual([i for i, r in enumerate(rows) if TG.rule_table.condition_holds(ln, r)], [idx])
        self.assertEqual(TG.i1_anchor_cond(rows, 72), 'IF action is CREATE-INFO AND object is "pack:syscall-ops" AND NOT payload has amends')
        self.assertEqual(TG.i1_anchor_cond(rows, 78), 'IF action is CREATE-INFO AND object is "pack:syscall-ops" AND payload has amends')
        self.assertEqual(TG.i1_anchor_cond(rows, 3), 'IF action is CREATE-INFO AND object is "pack:ontology-terms"')

    def test_two_rows_no_key_tells_apart_refuse(self):
        rows = [{"action": "CREATE-INFO", "object": "pack:x", "payload": {"a": 1}}, {"action": "CREATE-INFO", "object": "pack:x", "payload": {"a": 2}}]
        with self.assertRaises(TG.Refusal):
            TG.i1_anchor_cond(rows, 0)

    def test_the_cover_gives_a_written_row_that_shares_its_object_with_a_kept_row_a_line_of_its_own(self):
        rows = STATE["plan"]["rows"]
        carrying = STATE["plan"]["carry"]["levels"]
        written = set(STATE["plan"]["w_levels"])
        got = TG.i1_cover(rows, carrying, written, "levels", "CREATE-INFO")
        self.assertEqual([[j + 1 for j in idxs] for _c, idxs in got][1:], [[194]])
        self.assertEqual(len(got[0][1]), 22)
        self.assertEqual(sorted(j + 1 for _c, idxs in got for j in idxs), sorted(n for n, _o, _k, w in LEVELS if w))
        self.assertEqual(got[0][0], 'IF action is CREATE-INFO AND payload has levels AND NOT object in ["pack:actor-classes";"pack:axis-tags";"pack:place-unread-names";"pack:device-known-defaults"]')


class TestV3TheTable(unittest.TestCase):
    def test_the_lines_by_kind_and_the_ids(self):
        pl = STATE["plan"]
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the id range of an old list (first_id 1478, last_id 1700); the line count stays. The ids are still checked as one run from the plan's own first id, and the first id as the one after o1's last (test_the_first_ids_follow_o1s_last).
        self.assertEqual(len(pl["lines"]), LINES)
        self.assertEqual([l["lid"] for l in pl["lines"]], ["R%d" % n for n in range(pl["first_id"], pl["first_id"] + LINES)])
        self.assertEqual(pl["last_id"], pl["first_id"] + LINES - 1)
        kinds = {}
        for l in pl["lines"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
        self.assertEqual(kinds, KIND_LINES)
        self.assertEqual(sum(1 for l in pl["lines"] if l["kind"] != "DROP"), 219)
        self.assertEqual(sum(1 for l in pl["lines"] if l["kind"] in ("MEMBER", "CAPMEMBER", "TUNNEL")), 138)
        self.assertEqual(sum(1 for l in pl["lines"] if l["kind"] in ("PARAM", "CAPPARAM")), 76)

    def test_the_first_ids_follow_o1s_last(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the old ids (o1's last 1477, this part's first 1478); the property they guarded, that this part's first id is the one after o1's last, stays as the relation.
        self.assertEqual(STATE["plan"]["first_id"], STATE["ctx"]["plan9"]["last_id"] + 1)

    def test_the_lines_by_hand(self):
        tl = {l.split(" ", 1)[0]: l for l in table_lines() if re.match(r"R\d+ ", l)}
        # sitting 5-1g: the lines below were typed by hand at first id 1478. The ids the chain gives them move with the parts before this one, so each typed id is moved by the plan's own first id minus 1478 and the TEXT of the line is the property compared; a moved id is not a pin of an old list here.
        shift = STATE["plan"]["first_id"] - 1478
        moved = lambda s: re.sub(r"^R(\d+)", lambda m: "R%d" % (int(m.group(1)) + shift), s)
        self.assertEqual(tl[moved("R1478")], moved('R1478 IF action is CREATE-INFO AND object is "pack:ontology-terms" THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"item","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}'))
        self.assertEqual(tl[moved("R1523")], moved('R1523 IF action is CREATE-INFO AND object is "pack:syscall-ops" AND NOT payload has amends THEN INSERT BEFORE row WITH {"actor":"@actor","action":"found-name","object":"param:level-op","rule_cited":"@rule_cited","payload":{"type":"reference"}}'))
        self.assertEqual(tl[moved("R1525")], moved('R1525 IF action is CREATE-INFO AND object is "pack:syscall-ops" AND NOT payload has amends THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"open","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}'))
        self.assertEqual(tl[moved("R1526")], moved('R1526 IF action is CREATE-INFO AND object is "pack:syscall-ops" AND NOT payload has amends THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:level-syscall","rule_cited":"@rule_cited","payload":{"on":"open","value":"open"}}'))
        self.assertEqual(tl[moved("R1527")], moved('R1527 IF action is CREATE-INFO AND object is "pack:syscall-ops" AND NOT payload has amends THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:level-op","rule_cited":"@rule_cited","payload":{"on":"open","value":"FILE-CREATE"}}'))
        self.assertEqual(tl[moved("R1553")], moved('R1553 IF action is CREATE-INFO AND object is "pack:rule-errno" AND NOT payload has amends THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:level-errno","rule_cited":"@rule_cited","payload":{"on":"MEM-LAW-BUDGET","value":12}}'))
        self.assertEqual(tl[moved("R1666")], moved('R1666 IF action is CREATE-INFO AND object is "pack:class-ceilings" THEN INSERT AFTER row WITH {"actor":"@actor","action":"parameter","object":"@object","target":"param:capability-class","rule_cited":"@rule_cited","payload":{"on":"structured-arm","value":"human"}}'))
        self.assertEqual(tl[moved("R1696")], moved('R1696 IF action is CREATE-TUNNEL AND object is "owner-tunnel" THEN INSERT AFTER row WITH {"actor":"@actor","action":"CREATE-RELATIONSHIP","object":"@object","target":"@payload.target","rule_cited":"@rule_cited","payload":{"geometry":"IN"}}'))
        self.assertEqual(tl[moved("R1699")], moved('R1699 IF action is CREATE-INFO AND payload has capabilities THEN DROP payload.capabilities'))
        self.assertEqual(tl[moved("R1700")], moved('R1700 IF action is CREATE-TUNNEL AND payload has target THEN DROP payload.target'))
        self.assertEqual(tl[moved("R1698")], moved('R1698 IF action is CREATE-INFO AND object is "pack:actor-classes" AND payload has text AND payload has levels THEN DROP payload.levels'))

    def test_each_line_is_preceded_by_its_comment_with_ids_and_the_ruling(self):
        raw = table_lines()
        n = 0
        for i, l in enumerate(raw):
            if re.match(r"R\d+ ", l):
                n += 1
                lid = l.split(" ", 1)[0]
                m = re.match(r"# (R\d+) \| ids ((?:A\d{3}(?: A\d{3})*)|-) \| (.+?) \| place: (.*?) \| treatment: ([A-Z-]+) \| ruling: (\S+) \| ", raw[i - 1])
                self.assertTrue(m and m.group(1) == lid, lid)
                self.assertEqual(m.group(6), ":8400")
        self.assertEqual(n, LINES)

    def test_the_comments_name_the_ids_of_each_kind(self):
        cm = {}
        for l in STATE["plan"]["lines"]:
            cm.setdefault(l["kind"], set()).add(" ".join(l["aids"]))
        self.assertEqual(cm["CAPMEMBER"], {"A005 A006 A007"})
        self.assertEqual(cm["CAPPARAM"], {"A006"})
        self.assertEqual(cm["TUNNEL"], {"A237"})
        self.assertEqual(cm["NAMEBIRTH"], {""})
        self.assertEqual(set(" ".join(l["aids"]) for l in STATE["plan"]["lines"] if l["kind"] == "PARAM"), {"A017", "A018", "A019", "A020"})
        self.assertIn("A015 A016 A018 A020", cm["MEMBER"])
        self.assertIn("A015 A016 A017 A019", cm["MEMBER"])
        self.assertIn("A015 A016", cm["MEMBER"])

    def test_the_tables_own_check_is_green(self):
        self.assertEqual(TG.check_i1_table_text(STATE["table"], STATE["plan"], STATE["app_rows"]), [])
        self.assertEqual(TG.i1_generation_conservation(STATE["plan"]), [])

    def test_the_tables_own_check_is_red_for_a_missing_line_a_missing_comment_and_a_changed_line(self):
        pl, app = STATE["plan"], STATE["app_rows"]
        m = line_of("MEMBER")
        self.assertTrue(TG.check_i1_table_text(without([m["lid"]]), pl, app))
        raw = table_lines()
        i = lid_index(m["lid"])
        self.assertTrue(TG.check_i1_table_text("\n".join(raw[:i - 1] + raw[i:]), pl, app))
        self.assertTrue(TG.check_i1_table_text(edited(m["lid"], lambda s: s.replace('"IN"', '"OUT"')), pl, app))
        self.assertTrue(TG.check_i1_table_text(STATE["table"].replace("ruling: :8400", "ruling: :8401", 1), pl, app))
        self.assertTrue(TG.check_i1_table_text(STATE["table"].replace("| ids A015 A016 |", "| ids A015 A999 |", 1), pl, app))

    def test_a_line_that_holds_on_a_wrong_row_is_caught_at_generation(self):
        pl = copy.deepcopy(STATE["plan"])
        ln = next(l for l in pl["lines"] if l["kind"] == "MEMBER")
        ln["text"] = ln["text"].replace('object is "pack:ontology-terms"', 'object is "pack:venn2-geometry"')
        self.assertTrue(TG.i1_generation_conservation(pl))

    def test_every_member_line_is_generated_from_the_pack(self):
        got = [l["tmpl"]["target"] for l in STATE["plan"]["lines"] if l["kind"] in ("MEMBER", "CAPMEMBER")]
        want = []
        for i, r in enumerate(rows_of(STATE["doc"])):
            if r["action"] != "CREATE-INFO":
                continue
            p = r["payload"]
            for n, o, k, w in LEVELS:
                if n == i + 1 and w:
                    want += [e if isinstance(e, str) else next(iter(e.values())) for e in p["levels"]]
            if "capabilities" in p:
                want += [m for lst in p["capabilities"].values() for m in lst]
        self.assertEqual(got, want)

    def test_nothing_of_b1_or_the_translator_is_written(self):
        txt = STATE["table"]
        for word in ("definitions", "regions", "\"note\"", "\"text\"", "hash", "blob"):
            self.assertNotIn(word, "\n".join(l for l in txt.split("\n") if l.startswith("R")), word)
        self.assertNotIn("ce" + "ll", txt)                   # the seat word leaves the new record (LX1): this part adds no use of it


class TestV4TheNames(unittest.TestCase):
    def test_the_five_names_by_hand(self):
        got = [(a["name"], a["type"], a["first"] + 1) for a in STATE["plan"]["attr_names"]]
        self.assertEqual(got, [("param:level-op", "reference", 73), ("param:level-syscall", "reference", 73), ("param:level-errno", "whole-number", 74), ("param:level-rule", "reference", 74),
                               ("param:capability-class", "reference", 195)])

    def test_each_is_born_once_before_its_first_use_in_the_run(self):
        nds, problems = TG.i1_names_findings(STATE["doc"], STATE["c1"][2])
        self.assertEqual(problems, [])
        self.assertEqual(nds, ["param:capability-class", "param:level-errno", "param:level-op", "param:level-rule", "param:level-syscall"])
        rows = rows_of(STATE["c1"][2])
        for nm, typ in (("param:level-op", "reference"), ("param:level-errno", "whole-number")):
            at = [i for i, r in enumerate(rows) if r["action"] == "found-name" and r["object"] == nm]
            self.assertEqual(len(at), 1)
            self.assertEqual(rows[at[0]]["payload"], {"type": typ})
            use = next(i for i, r in enumerate(rows) if r["action"] == "parameter" and r["target"] == nm)
            self.assertLess(at[0], use)

    def test_a_name_an_earlier_part_holds_refuses(self):
        for nm in ("param:level-op", "param:capability-class"):
            things = set(STATE["ctx"]["things"]) | set([nm])
            with self.assertRaises(TG.Refusal) as cm:
                fresh_plan(things=things)
            self.assertIn(nm, str(cm.exception))
        names = dict(STATE["ctx"]["names"])
        names["param:level-rule"] = {"status": "BORN", "first": 3}
        with self.assertRaises(TG.Refusal):
            fresh_plan(names=names)

    def test_a_name_the_pack_already_holds_refuses(self):
        d = copy.deepcopy(STATE["doc"])
        rows_of(d)[20]["object"] = "param:level-errno"
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(doc=d)
        self.assertIn("param:level-errno", str(cm.exception))

    def test_the_member_names_the_pack_does_not_create_are_left_to_n1(self):
        names = STATE["plan"]["names"]
        self.assertEqual(len(names), 116)
        self.assertEqual(sum(1 for f in names.values() if f), 23)
        self.assertEqual(sum(1 for f in names.values() if len(f) > 1), 0)
        self.assertEqual(STATE["plan"]["spaced"], SPACED_WRITTEN)
        for h in ("human", "ai", "program", "structured-arm", "yes", "no"):
            self.assertIn(h, names)                          # pack:actor-classes (second row) and the two axes name them as members
        self.assertEqual([h for h, f in names.items() if f][:3], ["AMEND-BUDGET", "HALT-WATCHER", "MOUNT"])


class TestV5TheCombinedRun(unittest.TestCase):
    def test_rows_and_hashes(self):
        c1, c2 = STATE["c1"], STATE["c2"]
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the row counts of the earlier and the combined output (1741, 1960, 1684 inserted) and of the two pack hashes of that old list. The guards: this part adds exactly its own rows to the earlier output (the difference below, 219 = 1960 - 1741), and the combined output is the oracle's (test_the_oracle_and_the_inverse), byte-equal over two runs (test_two_runs_are_byte_equal) and green under the verifier (test_the_verifier_is_green_on_the_run); the figures of the whole output are the comparison's at mgr's close run.
        self.assertEqual((len(rows_of(STATE["doc"])), len(rows_of(c1[2])) - len(rows_of(STATE["prev"]))), (ROWS_IN, COMBINED_OUT - EARLIER_ROWS))
        self.assertEqual(c1[1][0]["rows_inserted"], len(rows_of(c1[2])) - ROWS_IN)
        self.assertEqual((c1[1][0]["rows_cut"], c1[1][0]["rows_folded"], c1[1][0]["steps_left_empty"]), (0, 0, 0))
        self.assertEqual((c1[1][0]["dead_lines"], c1[1][0]["inert_lines"]), ([], []))

    def test_two_runs_are_byte_equal(self):
        for f in ("pack-out.json", "trail.jsonl"):
            self.assertEqual(read(os.path.join(STATE["cout1"], f)), read(os.path.join(STATE["cout2"], f)))

    def test_the_oracle_and_the_inverse(self):
        self.assertEqual(TG.i1_oracle(STATE["prev"], STATE["plan"]), STATE["c1"][2])
        self.assertEqual(TG.restore_before_i1(STATE["c1"][2], STATE["plan"]), STATE["prev"])

    def test_the_verifier_is_green_on_the_run(self):
        eq = (True, "equal")
        extra = len(rows_of(STATE["prev"])) - len(rows_of(STATE["doc"]))
        res, counts, per = TG.verify_i1_run(STATE["doc"], STATE["prev"], STATE["c1"][2], STATE["c1"][1], STATE["plan"], eq, eq, extra)
        red = [n for n, ok, _d in res if not ok]
        self.assertEqual(red, [])
        self.assertEqual(len(res), 17)
        self.assertEqual(counts["rows of this part, each exactly once"], 214)
        self.assertEqual(counts["errno rows (each a whole number)"], 15)
        self.assertEqual((counts["levels keys gone (every entry has its row)"], counts["capabilities keys gone (every entry has its row)"], counts["target keys gone (every entry has its row)"], counts["levels kept whole and listed"]), (23, 1, 1, 4))

    def test_the_earlier_output_still_holds_every_key_this_part_takes(self):
        prev_rows = [r for r in rows_of(STATE["prev"]) if r["action"] == "CREATE-INFO"]
        self.assertEqual(sum(1 for r in prev_rows if "levels" in r["payload"]), 27)
        self.assertEqual(sum(1 for r in prev_rows if "capabilities" in r["payload"]), 1)

    def test_the_keys_are_gone_on_the_written_rows_and_stand_on_the_kept_ones(self):
        out = [r for r in rows_of(STATE["c1"][2]) if r["action"] == "CREATE-INFO"]
        old = info_rows(STATE["doc"])
        self.assertEqual(len(out), 31)
        kept = [r["object"] for r, o in zip(out, old) if "levels" in r["payload"]]
        self.assertEqual(kept, ["pack:actor-classes", "pack:axis-tags", "pack:place-unread-names", "pack:device-known-defaults"])
        for r, o in zip(out, old):
            if "levels" in r["payload"]:
                self.assertEqual(r["payload"]["levels"], o["payload"]["levels"])
        self.assertEqual(sum(1 for r in out if "capabilities" in r["payload"]), 0)
        tun = next(r for r in rows_of(STATE["c1"][2]) if r["action"] == "CREATE-TUNNEL")
        self.assertEqual(tun["payload"], {})

    def test_the_syscall_ops_pack_rebuilds_by_hand_from_the_rows(self):
        c = STATE["c1"][2]
        k = 72                                              # the original row index of pack row 73
        mine = mine_after(c, k)
        got = []
        i = 0
        while i < len(mine):
            self.assertEqual((mine[i]["action"], mine[i]["object"]), ("CREATE-RELATIONSHIP", "pack:syscall-ops"))
            m = mine[i]["target"]
            i += 1
            ps = []
            while i < len(mine) and mine[i]["action"] == "parameter":
                ps.append((mine[i]["target"], mine[i]["payload"]["on"], mine[i]["payload"]["value"]))
                i += 1
            got.append((m, ps))
        self.assertEqual(len(got), 8)
        for (m, ps), (sc, op) in zip(got, SYSCALL_OPS_73):
            self.assertEqual(m, sc)
            self.assertEqual(ps, [("param:level-syscall", sc, sc), ("param:level-op", sc, op)])

    def test_the_rule_errno_pack_rebuilds_by_hand_and_every_errno_is_a_whole_number(self):
        c = STATE["c1"][2]
        mine = mine_after(c, 73)
        self.assertEqual(len(mine), 21)
        for j, (rule, sym, num) in enumerate(RULE_ERRNO_74):
            link, pr, pe = mine[3 * j], mine[3 * j + 1], mine[3 * j + 2]
            self.assertEqual((link["action"], link["target"]), ("CREATE-RELATIONSHIP", rule))
            self.assertEqual((pr["target"], pr["payload"]), ("param:level-rule", {"on": rule, "value": rule}))
            self.assertEqual((pe["target"], pe["payload"]), ("param:level-errno", {"on": rule, "value": num}))
            self.assertIs(type(pe["payload"]["value"]), int)
            self.assertEqual(getattr(errno_mod, sym), num)

    def test_the_capabilities_map_rebuilds_by_hand(self):
        c = STATE["c1"][2]
        mine = mine_after(c, 194)
        links = [m for m in mine if m["action"] == "CREATE-RELATIONSHIP"]
        classes = [m for m in mine if m["action"] == "parameter"]
        self.assertEqual([m["target"] for m in links], ["structured-arm", "unstructured-arm", "structured-arm", "unstructured-arm", "unstructured-arm", "structured-arm"])
        self.assertEqual([(m["payload"]["on"], m["payload"]["value"]) for m in classes], [("structured-arm", "human"), ("unstructured-arm", "human"), ("unstructured-arm", "ai"), ("structured-arm", "program")])
        lv, cp, problems = TG.i1_rebuild(mine)
        self.assertEqual((lv, cp, problems), (["structured-arm", "unstructured-arm"], CAPS, []))
        self.assertEqual(json.dumps(cp), json.dumps(CAPS))

    def test_the_tunnel_target_is_one_link_row_after_the_earlier_two(self):
        c = STATE["c1"][2]
        _r, _b, after = groups_of(c)[5]
        self.assertEqual([(a["action"], a["object"], a["target"]) for a in after],
                         [("CREATE-RELATIONSHIP", "owner-tunnel", "instruction information"), ("CREATE-RELATIONSHIP", "owner", "owner-tunnel"), ("CREATE-RELATIONSHIP", "owner-tunnel", "SYSTEM")])
        self.assertEqual(after[2]["payload"], {"geometry": "IN"})

    def test_the_two_packs_created_twice_keep_each_its_own_list(self):
        c = STATE["c1"][2]
        for k, n in ((72, 8), (78, 13), (73, 7), (79, 8)):
            mine = mine_after(c, k)
            lv, cp, problems = TG.i1_rebuild(mine)
            self.assertEqual((len(lv), cp, problems), (n, None, []), k)
            self.assertEqual(lv, pack_row(STATE["doc"], k + 1)["payload"]["levels"])

    def test_every_string_list_rebuilds_equal_to_the_old_one(self):
        c = STATE["c1"][2]
        for n, o, k, w in LEVELS:
            if not w:
                continue
            mine = mine_after(c, n - 1)
            lv, cp, problems = TG.i1_rebuild(mine)
            self.assertEqual(problems, [], o)
            self.assertEqual(json.dumps(lv), json.dumps(pack_row(STATE["doc"], n)["payload"]["levels"]), o)

    def test_nothing_else_of_any_pack_row_moved(self):
        out, old = info_rows(STATE["c1"][2]), info_rows(STATE["doc"])
        for r, o in zip(out, old):
            for k in o["payload"]:
                if k in ("levels", "capabilities", "kind"):          # kind is T2's (dropped where the object prefix gives it back), levels and capabilities this part's
                    continue
                if k == "name" and "name" not in r["payload"]:       # name is T2's too (dropped where it equals the object after the colon)
                    continue
                self.assertEqual(r["payload"].get(k), o["payload"][k], (o["object"], k))
        keys = {}
        for r in info_rows(STATE["c1"][2]):
            for k in r["payload"]:
                keys[k] = keys.get(k, 0) + 1
        self.assertEqual(keys, {"definitions": 1, "relationship": 1, "source": 1, "space_class": 1, "levels": 4, "amends": 2, "name": 3, "note": 3, "text": 12, "composed_from": 1, "regions": 1})

    def test_the_rows_of_this_part_hold_five_columns_and_no_time(self):
        five = set(["actor", "action", "object", "target", "rule_cited", "payload"])
        n = 0
        for k, r in enumerate(rows_of(STATE["doc"])):
            if r["action"] in ("CREATE-INFO", "CREATE-TUNNEL"):
                for m in mine_after(STATE["c1"][2], k):
                    n += 1
                    self.assertEqual(set(m), five)
                    self.assertFalse(TG.TIMEY.search(json.dumps([m["actor"], m["object"], m["target"], m["rule_cited"]])))
        self.assertEqual(n, 214)

    def test_the_trail_names_each_line(self):
        per = {}
        for t in STATE["c1"][1][1:]:
            per[t["line"]] = per.get(t["line"], 0) + 1
        mine = dict((l["lid"], per.get(l["lid"], 0)) for l in STATE["plan"]["lines"])
        self.assertEqual(sum(mine.values()), 244)
        last = STATE["plan"]["last_id"]          # sitting 5-1g: the four DROP lines are the last four of the plan, at whatever ids the chain gave them (they were R1697 to R1700)
        self.assertEqual([mine["R%d" % n] for n in range(last - 3, last + 1)], [22, 1, 1, 1])
        self.assertTrue(all(mine[l["lid"]] == 1 for l in STATE["plan"]["lines"] if l["kind"] != "DROP"))

    def test_the_cold_recheck_script_rebuilds_every_value_from_the_rows(self):
        r = subprocess.run([sys.executable, "-I", RECHECK, STATE["copy"], os.path.join(STATE["cout1"], "pack-out.json")], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stdout[-400:] + r.stderr[-400:])
        self.assertIn("compared 29 values: 29 equal, 0 different", r.stdout)
        self.assertEqual(r.stdout.count("REBUILT FROM"), 24)
        self.assertEqual(r.stdout.count("KEPT WHOLE IN THE PAYLOAD"), 4)

    def test_the_cold_recheck_script_reds_on_a_changed_output(self):
        d = scratch_dir()
        out = json.loads(read(os.path.join(STATE["cout1"], "pack-out.json")).decode("utf-8"))
        for st in out["steps"]:
            for r in st["records"]:
                if r.get("action") == "parameter" and r.get("target") == "param:level-errno":
                    r["payload"]["value"] = 13
                    break
            else:
                continue
            break
        p = os.path.join(d, "pack-out.json")
        write(p, json.dumps(out))
        r = subprocess.run([sys.executable, "-I", RECHECK, STATE["copy"], p], capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 1)
        self.assertIn("compared 29 values: 28 equal, 1 different", r.stdout)

    def test_the_real_pack_is_byte_equal(self):
        self.assertEqual(sha(PACK), PACK_SHA)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


class TestV6ThePlants(unittest.TestCase):
    def test_the_control_is_green(self):
        c = checks(STATE["table"])
        self.assertEqual(c, ([], [], []))

    def _tags(self, items):
        return sorted(set(p.split("|")[0] for p in items))

    def test_plant_1_a_member_dropped_reds_mece(self):
        m = line_of("MEMBER", lambda l: l["ref"].endswith("level 1 item"))
        items, names_p, table_p = checks(without([m["lid"]]))
        self.assertIn("MECE", self._tags(items))
        self.assertTrue(table_p)

    def test_plant_2_two_levels_swapped_reds_recovery_and_not_mece(self):
        m1 = line_of("MEMBER", lambda l: l["ref"].endswith("level 1 item"))
        m2 = line_of("MEMBER", lambda l: l["ref"].endswith("level 2 time"))
        first = edited(m1["lid"], lambda s: s.replace('"target":"item"', '"target":"time"')).split("\n")
        t = edited(m2["lid"], lambda s: s.replace('"target":"time"', '"target":"item"'), first)
        items, names_p, table_p = checks(t)
        self.assertEqual(self._tags(items), ["REC"])
        self.assertIn('["time", "item", "comparison"', items[0])

    def test_plant_3_an_errno_written_as_text_reds_recovery(self):
        e = line_of("PARAM", lambda l: l["tmpl"]["target"] == TG.pname("level-errno"))
        items, names_p, table_p = checks(edited(e["lid"], lambda s: s.replace('"value":12', '"value":"ENOMEM"')))
        self.assertIn("REC", self._tags(items))
        self.assertTrue(any("whole number" in p or "rebuilt" in p for p in items if p.startswith("REC|")))

    def test_plant_4_a_line_without_its_comment_reds_the_tables_own_check(self):
        m = line_of("MEMBER", lambda l: l["ref"].endswith("level 2 time"))
        raw = table_lines()
        i = lid_index(m["lid"])
        t = "\n".join(raw[:i - 1] + raw[i:])
        items, names_p, table_p = checks(t)
        self.assertTrue(any("no reasoning comment" in p for p in table_p))
        self.assertEqual(items, [])

    def test_plant_5_an_invented_member_reds_mece(self):
        last = [l for l in STATE["plan"]["lines"] if l["kind"] == "MEMBER"][-1]
        ph = last["text"].replace('"target":"%s"' % last["tmpl"]["target"], '"target":"phantom"').replace(last["lid"] + " ", "R9999 ", 1)
        t = STATE["table"] + "# R9999 | ids A015 | phantom | place: x | treatment: LEVEL-MEMBER-LINK | ruling: :8400 | planted\n" + ph + "\n"
        items, _n, _t = checks(t)
        self.assertIn("MECE", self._tags(items))
        self.assertIn("REC", self._tags(items))

    def test_plant_6_the_drop_removed_reds_the_keys(self):
        d = STATE["plan"]["drops"][0]
        items, _n, _t = checks(without([d["lid"]]))
        self.assertEqual(self._tags(items), ["KEYS"])
        self.assertEqual(len(items), 22)

    def test_plant_7_a_capability_class_changed_reds_recovery(self):
        c = line_of("CAPPARAM", lambda l: l["tmpl"]["payload"]["value"] == "program")
        items, _n, _t = checks(edited(c["lid"], lambda s: s.replace('"value":"program"', '"value":"human"')))
        self.assertIn("REC", self._tags(items))

    def test_plant_8_an_errno_number_changed_reds_recovery(self):
        e = line_of("PARAM", lambda l: l["tmpl"]["target"] == TG.pname("level-errno"))
        items, _n, _t = checks(edited(e["lid"], lambda s: s.replace('"value":12', '"value":13')))
        self.assertIn("REC", self._tags(items))

    def test_plant_9_a_birth_removed_reds_the_names_check(self):
        b = line_of("NAMEBIRTH", lambda l: l["tmpl"]["object"] == TG.pname("level-errno"))
        _i, names_p, _t = checks(without([b["lid"]]))
        self.assertTrue(any("param:level-errno is used and has no birth row" in p for p in names_p))

    def test_plant_10_a_birth_after_its_first_use_reds_the_names_check(self):
        d = cdoc()
        birth = None
        for step in d["steps"]:
            for r in step["records"]:
                if r.get("action") == "found-name" and r.get("object") == "param:level-op":
                    birth = r
            if birth is not None:
                step["records"].remove(birth)
                break
        done = False
        for step in d["steps"]:
            for j, r in enumerate(step["records"]):
                if r.get("action") == "parameter" and r.get("target") == "param:level-op":
                    step["records"].insert(j + 1, birth)
                    done = True
                    break
            if done:
                break
        self.assertTrue(done)
        _i, names_p = direct(d)
        self.assertTrue(any("after its first use" in p for p in names_p))

    def test_plant_11_a_row_nothing_owes_beside_an_untouched_row_reds_other(self):
        d = cdoc()
        step = d["steps"][0]
        step["records"].insert(1, {"actor": "PC_RUNTIME", "action": "CREATE-RELATIONSHIP", "object": "SYSTEM", "target": "owner", "rule_cited": "BOOT-INT", "payload": {"geometry": "IN"}})
        items, _n = direct(d)
        self.assertEqual(sorted(set(p.split("|")[0] for p in items)), ["MECE", "OTHER", "REC"])       # the row is owed to nothing, so the set check, the rebuild and the untouched-row check all red
        self.assertTrue(any("does not touch" in p for p in items))

    def test_plant_12_a_levels_key_changed_on_a_kept_row_reds_the_keys(self):
        d = cdoc()
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:axis-tags")
        r["payload"]["levels"] = ["S", "U"]
        items, _n = direct(d)
        self.assertTrue(any(p.startswith("KEYS|") for p in items))

    def test_plant_13_an_extra_payload_key_moved_reds_other(self):
        d = cdoc()
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:strength-levels")
        r["payload"]["text"] = "planted"
        items, _n = direct(d)
        self.assertTrue(any(p.startswith("OTHER|") for p in items))

    def test_plant_14_a_time_in_a_row_reds(self):
        d = cdoc()
        k = next(i for i, r in enumerate(rows_of(d)) if r["action"] == "CREATE-RELATIONSHIP" and r["object"] == "pack:strength-levels")
        for step in d["steps"]:
            for r in step["records"]:
                if r.get("action") == "CREATE-RELATIONSHIP" and r.get("object") == "pack:strength-levels":
                    r["target"] = "2026-10-26"
                    break
            else:
                continue
            break
        items, _n = direct(d)
        self.assertTrue(items)


class TestV7StopA(unittest.TestCase):
    def test_the_real_pack_has_nine_entries_that_fit_no_name_and_four_kept_lists(self):
        pl = STATE["plan"]
        self.assertEqual(pl["n_fail"], 9)
        self.assertEqual([(i + 1, e["why"].split('"')[1]) for i, e in pl["fails"]], [(69, "system — pure S"), (69, "human — S and U"), (69, "agentic — U only"), (253, "S+U"),
                                                                                    (261, "a system actor, named by the constitution, not established by a row"), (261, "witnessed, not established"),
                                                                                    (262, "block.serial=QM00001"), (262, "block.serial=QM00002"), (262, "network.mac=52:54:00:12:34:56")])
        self.assertEqual([(i + 1, len(h["entries"])) for i, h in pl["held"]], [(69, 3), (253, 3), (261, 10), (262, 3)])
        self.assertEqual(sum(len(h["entries"]) for _i, h in pl["held"]), 19)
        self.assertEqual(pl["held_caps"], [])

    def test_the_written_forms_glyph_rule_makes_the_real_pack_stop(self):
        TG.I1_NAME_RULE = "form"
        try:
            with self.assertRaises(TG.Refusal) as cm:
                fresh_plan()
        finally:
            TG.I1_NAME_RULE = "chain"
        self.assertIn("STOP (a): 20 entries fit neither a reference nor a whole number (more than 10), the name rule is 'form'", str(cm.exception))      # the 9 of the chain's test and the 11 more that hold a space
        self.assertEqual(TG.I1_NAME_RULE, "chain")

    def test_the_form_rule_would_list_these_names_and_the_chain_rule_does_not(self):
        for h in SPACED_WRITTEN + ["structured-arm", "open"]:
            self.assertTrue(TG.i1_name_ok(h, "chain"), h)
        self.assertFalse(TG.i1_name_ok("human user", "form"))
        self.assertTrue(TG.i1_name_ok("S+U", "form") is False)         # T3's own test still refuses '+'
        self.assertTrue(TG.i1_name_ok("structured-arm", "form"))

    def test_more_than_ten_failing_entries_stop_and_ten_do_not(self):
        d = copy.deepcopy(STATE["doc"])
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:strength-levels")
        r["payload"]["levels"] = ["bad!%d" % i for i in range(5)]
        with self.assertRaises(TG.Refusal) as cm:
            fresh_plan(doc=d)
        self.assertIn("STOP (a): 14 entries", str(cm.exception))
        r["payload"]["levels"] = ["bad!%d" % i for i in range(1)]
        self.assertEqual(fresh_plan(doc=d)["n_fail"], 10)

    def test_an_op_born_by_no_row_is_listed_and_the_list_is_kept_not_written(self):
        d = copy.deepcopy(STATE["doc"])
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:syscall-ops" and "amends" not in x["payload"])
        r["payload"]["levels"][0]["op"] = "NO-SUCH-OP"
        pl = fresh_plan(doc=d)
        self.assertEqual(pl["unborn"], [(72, ("op", "NO-SUCH-OP"))])
        self.assertEqual(pl["n_fail"], 10)
        self.assertNotIn(72, pl["w_levels"])
        self.assertFalse(any("NO-SUCH-OP" in l["text"] for l in pl["lines"]))
        self.assertIn(72, [i for i, _h in pl["held"]])

    def test_a_capability_class_that_is_not_a_name_keeps_the_map_whole(self):
        d = copy.deepcopy(STATE["doc"])
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:class-ceilings")
        r["payload"]["capabilities"]["bad class!"] = ["a"]
        pl = fresh_plan(doc=d)
        self.assertEqual(pl["w_caps"], [])
        self.assertEqual(len(pl["held_caps"]), 1)
        self.assertFalse(any(l["kind"] in ("CAPMEMBER", "CAPPARAM") for l in pl["lines"]))
        self.assertFalse(any(l["key"] == "capabilities" for l in pl["lines"] if l["kind"] == "DROP"))

    def test_a_tunnel_target_born_by_no_row_is_kept(self):
        d = copy.deepcopy(STATE["doc"])
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-TUNNEL")
        r["payload"]["target"] = "NOBODY"
        pl = fresh_plan(doc=d)
        self.assertFalse(pl["tunnel_written"])
        self.assertFalse(any(l["kind"] == "TUNNEL" for l in pl["lines"]))

    def test_a_kept_list_stays_in_the_payload_after_a_run(self):
        d = copy.deepcopy(STATE["doc"])
        r = next(x for x in rows_of(d) if x["action"] == "CREATE-INFO" and x["object"] == "pack:venn2-geometry")
        r["payload"]["levels"].append("bad!")
        pl = fresh_plan(doc=d)
        table = TG.render_i1_table(pl, ["x"])
        pack = os.path.join(scratch_dir(), "p.json")
        write(pack, TG.translate.dump_pack(d))
        out = run_text(table, early_text="", pack=pack)
        row = next(x for x in rows_of(out) if x["action"] == "CREATE-INFO" and x["object"] == "pack:venn2-geometry")
        self.assertEqual(row["payload"]["levels"], ["UR", "AD", "IN", "NS", "EM", "bad!"])
        self.assertEqual([x["target"] for x in rows_of(out) if x["action"] == "CREATE-RELATIONSHIP" and x["object"] == "pack:venn2-geometry"], [])


class TestV8TheLaw(unittest.TestCase):
    def test_the_tool_refuses_a_pack_or_an_output_under_src(self):
        d = scratch_dir()
        code, out = run_cli(*cli_args(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), d, "--i1"))
        self.assertEqual(code, 2)
        self.assertIn("is under src/", out)
        code, out = run_cli(*cli_args(STATE["copy"], os.path.join(REPO, "src", "i1-out"), "--i1"))
        self.assertEqual(code, 2)
        self.assertIn("is under src/", out)

    def test_the_part_needs_out_and_does_not_go_with_check(self):
        code, out = run_cli(*cli_args(STATE["copy"], None, "--i1"))
        self.assertEqual(code, 2)
        self.assertIn("--out is needed", out)
        code, out = run_cli(*cli_args(STATE["copy"], scratch_dir(), "--i1", "--check"))
        self.assertEqual(code, 2)
        self.assertIn("so it needs --out and does not go with --check", out)

    def test_the_part_goes_alone_or_with_names_only(self):
        for other in ("--links", "--inputs", "--checks", "--blobs", "--templates"):
            code, out = run_cli(*cli_args(STATE["copy"], scratch_dir(), "--i1", other))
            self.assertEqual(code, 2, other)
            self.assertIn("run one at a time", out, other)

    def test_the_cli_runs_the_part_and_writes_its_files(self):
        d = scratch_dir()
        code, out = run_cli(*cli_args(STATE["copy"], d, "--i1", "--run"))
        self.assertEqual(code, 3, out[-600:])                      # green with four lists kept whole
        for f in ("TABLE.txt", "I1-PLAN.txt", "I1-LEDGER.txt", "RUN-REPORT.txt", "COMBINED-TABLE.txt", "run1/pack-out.json", "run2/pack-out.json"):
            self.assertTrue(os.path.isfile(os.path.join(d, f)), f)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the combined pack hash of the old list (4c3a808f...). The guards: the CLI's run is green with 17 PASS and no RED below, and the combined output is the oracle's and byte-equal over two runs (test_the_oracle_and_the_inverse, test_two_runs_are_byte_equal); the figures of the whole output are the comparison's at mgr's close run.
        self.assertEqual(read(os.path.join(d, "TABLE.txt")).decode("utf-8").split("\n")[0], STATE["table"].split("\n")[0])
        text = read(os.path.join(d, "RUN-REPORT.txt")).decode("utf-8")
        self.assertEqual(len(re.findall(r"^PASS ", text, re.M)), 17)
        self.assertEqual(len(re.findall(r"^RED ", text, re.M)), 0)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_table_the_cli_writes_is_the_table_the_plan_renders_apart_from_the_header(self):
        d = scratch_dir()
        run_cli(*cli_args(STATE["copy"], d, "--i1"))
        got = read(os.path.join(d, "TABLE.txt")).decode("utf-8").split("\n")
        want = STATE["table"].split("\n")
        anchor = "# R%d |" % STATE["plan"]["first_id"]          # sitting 5-1g: this part's first line, at the id the chain gave it (it was R1478)
        self.assertEqual(got[got.index(next(l for l in got if l.startswith(anchor))):], want[want.index(next(l for l in want if l.startswith(anchor))):])

    def test_the_chain_with_n1_reads_this_part_and_o1_and_one_check_of_n1_is_red_as_disclosed(self):
        d = scratch_dir()
        code, out = run_cli(*cli_args(STATE["copy"], d, "--names", "--i1", "--run"))
        self.assertEqual(code, 2, out[-400:])
        text = read(os.path.join(d, "RUN-REPORT.txt")).decode("utf-8")
        self.assertEqual(len(re.findall(r"^PASS ", text, re.M)), 13)
        red = re.findall(r"^RED +(.*)$", text, re.M)
        self.assertEqual(len(red), 1)
        self.assertIn("(ii) THE ORDER CHECK", red[0])
        self.assertIn("%d use(s) of %d name(s) before they exist" % (N1_RED_NAMES, N1_RED_NAMES), red[0])
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pin of the output row count of the old list (out 2236); the rows in (276) stay, and the PASS and RED counts above and the order check's violations below are the property.
        self.assertIn("rows in 276, out ", out)
        moved = TG.translate.load_pack_bytes(read(os.path.join(d, "run1", "pack-moved.json")))
        viol = TG.n1_violations(rows_of(moved))[0]
        self.assertEqual([v["name"] for v in viol], N1_RED)
        self.assertTrue(all(v["col"] == "target" for v in viol))
        self.assertEqual(sorted(set(v["pos"] for v in viol)), sorted(v["pos"] for v in viol))
        # the first nine are the members of pack:dual-audit-actions, the last five of two lifecycle packs: each is an operation the pack creates later than the vocabulary row that names it
        for v in viol:
            self.assertLess(v["pos"], v["created"])
        self.assertIn("(269 names no earlier row creates", text)
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the two pack hashes of this run (pack-out f1da4709..., pack-moved aef3d470...), the figures of an old list. The guards: the named violations above (the order check names each name and its position), and the figures of the whole output at mgr's close run (the comparison on the kept recording).
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)

    def test_the_names_part_alone_and_with_o1_are_unchanged_by_this_part(self):
        # RETIRED (sitting 5-1g, owner ruling 2026-12-12 'every test step must be justified by quality', board :13573): the pins of the output row counts (out 1674 and 1928) and of the four pack hashes of the names part alone and with o1, the figures of an old list. The run stays green and reads the 276 rows in. The guards: the names part's own module (test_awigos_refound_n1_the_names) and the figures of the whole output at mgr's close run (the comparison on the kept recording).
        for flags in (("--names",), ("--names", "--o1")):
            d = scratch_dir()
            code, out = run_cli(*cli_args(STATE["copy"], d, *(flags + ("--run",))))
            self.assertEqual(code, 0, flags)
            self.assertIn("rows in 276, out ", out)
        self.assertEqual(sha(STATE["copy"]), PACK_SHA)


if __name__ == "__main__":
    unittest.main()
