# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (the tool that lifts the translated scratch output of the rule table to the new written form: here the
# rows that carry every key of every check of the founding pack's definitions, read back from the copy BY KEY against the pack). HOST ONLY: scratch copies, no guest, no boot, no lock; the real pack and the held
# world are only read. NON-GOAL: no offensive capability. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-SW6E-PLF-1 STEP 1 - EVERY 'STAYS' CHECK KEY OF THE PACK's 99 DEFINITIONS STANDS AS ROWS OF THE COPY: tools/refound/lift.py (plan planning/exec/AWIG-SW6E-PART-LF-1-THE-LIFT-WRITES-EVERY-DECLARATION-AS-ROWS-TOLD-OR-MADE.md,
sha256 10a6600d, [A1] of board :12683; the owner's appendix rows A053 to A110 rule every key of a check 'my ruling: stays'). The binding read for tests/suite_classes.py is the tool's path: tools/refound/lift.py.

THE DROP (A0, by command): table_gen.check_entries gives all 316 entries of the 72 checks and no problem. The lift held a check parameter row whose value is a plain WORD with no birth row (92 rows) or a name
born at a later row (7 rows), and the definitions step then listed the held row as an observation. The mend writes the row: a word is a NAME and a name is born ONCE (word 24), by its spelling.

THE MATH WHERE A RANDOM RECORD REACHES. (1) Random interim records (seeded): the checks of random operations, each key with a value of every kind a pack value takes (a number, a word nothing spells, a word one thing
spells, a word two things spell, a name born earlier, a name born LATER). The function the lift is held to is made again here from the input alone (the spelling of each birth, the births' order) and tells each row:
WRITTEN, or HELD for a named cause. The rows read back BY KEY from the lifted rows equal the rows the function tells, key by key; each word no thing spells is born by exactly ONE row; no name stands before its birth.
(2) The REAL input: the driver runs once over COPIES of the pack and the held world with the chain's step-1 flags; every key of every check of the pack is read back BY KEY from the copy's lines and counted against the
pack's own count (made from the pack's JSON apart from table_gen): equal, but the keys named below as held for archi.
THE PLANTS (A2): a pack check key dropped from the copy reds by key; a name born twice reds; the lift with the mend off (the old way) reds by key; each unplanted control is green.
"""
import collections
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOOLS = os.path.join(REPO, "tools", "refound")
TOOL = os.path.join(TOOLS, "lift.py")          # tools/refound/lift.py
sys.dont_write_bytecode = True
sys.path.insert(0, REPO)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


L = _load("awigos_sw6e_plf1_lift", TOOL)
TG = _load("awigos_sw6e_plf1_table_gen", os.path.join(TOOLS, "table_gen.py"))
NA = _load("awigos_sw6e_plf1_names_audit", os.path.join(TOOLS, "names_audit.py"))
lf = L.lf

PACK = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
HELD = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")
STREAM = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
APPENDIX = os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md")
FLAGS = ["--round", "--by-reference", "--held-world-candidate", "--skip-own-checks", "--ledger-rows", "--definitions", "--actor-classes"]
FIRST_WORDS = ("unbound", "bound", "container", "dir")          # the four names the plan names: each born once
FRESH_WORDS = ("$actor", "<", ">", "accepted", "admit", "bound", "budget:", "container", "decisions_on_draft", "dir", "empty", "guest-netfilter", "inet", "inet6", "link", "presses_for_device",
               "queue_depth", "refused", "system-facing", "unbound", "unix", "user-facing", "writes_for_press")          # A0, by command: the words that a check of the pack holds and no thing spelled; the mend births each ONCE
PACK_OWN_DOUBLES = ("actor-classes", "rule-errno", "syscall-ops")          # names the chain's copy already births twice without this part (A0: the driver's own list, "the pack's own doubles"): listed, not mended here
SCRATCH = []


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def scratch():
    d = tempfile.mkdtemp(prefix="awigos-sw6e-plf1-")
    SCRATCH.append(d)
    return d


def tearDownModule():
    for d in SCRATCH:
        shutil.rmtree(d, ignore_errors=True)


# ---- the pack's own count of check keys, from its JSON (not from table_gen) -----------------------------------------------------------------------------------------------------------------------
def pack_key_counts(path=PACK):
    """-> Counter {(operation, check kind, key path): count}: every key of every check of every operation definition, a list one key per member, a nested key one per part."""
    with open(path, "rb") as fh:
        doc = json.loads(fh.read().decode("utf-8"))
    out = collections.Counter()
    for s in doc["steps"]:
        for r in s["records"]:
            if r.get("action") != "CREATE-OP":
                continue
            op = r["object"][3:] if r["object"].startswith("op:") else r["object"]
            for ch in (((r.get("payload") or {}).get("definition") or {}).get("checks") or []):
                for k, v in ch.items():
                    if k in ("check", "cite"):
                        continue
                    if isinstance(v, list):
                        parts = [k for _m in v]
                    elif isinstance(v, dict):
                        parts = [k + "." + s2 for s2 in v]
                    else:
                        parts = [k]
                    for n in parts:
                        out[(op, ch.get("check"), n)] += 1
    return out


def key_universe(counts):
    return set(n for (_o, _k, n) in counts)


# ---- the copy's rows read back BY KEY ----------------------------------------------------------------------------------------------------------------------------------------------------------
from tools.constitution import scenarios as scn          # the load the readers run on: scenarios.read_copy, scenarios.copy_table (as tools/constitution/write_acts.py load makes it)


def read_copy(d):
    """-> (the table, the decoded rows, the lines) of a copy folder."""
    lines, names = scn.read_copy(d)
    table = scn.copy_table(names, lines)
    return table, [lf.decode_line(ln, table)[0] for ln in lines], lines


def nm(table, x):
    """the name a piece of a row stands for (an id is read through the table; a text is itself)."""
    if isinstance(x, str):
        try:
            return table.names[lf.parse_id(x)]
        except Exception:
            return x
    return x


def keys_from_rows_decoded(table, rows, kinds, universe):
    """-> Counter {(operation, check kind, key): count} read from the CREATE-RELATIONSHIP rows of the copy whose target is <check kind>:<key id>-<value> and whose key is a key of a check."""
    out = collections.Counter()
    for r in rows:
        if nm(table, r.get("action")) != "CREATE-RELATIONSHIP":
            continue
        t, o = r.get("target"), r.get("object")
        if not isinstance(t, lf.Detailed) or not isinstance(o, str) or not isinstance(t.value, str) or not isinstance(t.extra, str):
            continue
        kind = nm(table, t.value.split("#")[0]).split("#")[0]          # a spelling that two things share is told apart by a suffix of the copy's table (name#id)
        if kind not in kinds or "-" not in t.extra:
            continue
        key = nm(table, t.extra.split("-", 1)[0].split("#")[0]).split("#")[0]
        on = nm(table, o).split("#")[0]
        if key in universe and isinstance(on, str):
            out[(on[3:] if on.startswith("op:") else on, kind, key)] += 1
    return out


def births_of(table, rows):
    """-> Counter {name: the number of CREATE-INFO rows whose object is the name}: a name is born once (word 24)."""
    out = collections.Counter()
    for r in rows:
        if nm(table, r.get("action")) == "CREATE-INFO" and isinstance(r.get("object"), str):
            out[nm(table, r["object"])] += 1
    return out


def keys_from_rows(rows, kinds_prefix="check:", key_prefix="check-key:"):
    """-> Counter {(operation, kind, key): count} read from the LIFTED rows (the crafted records): a row whose target is a PD whose first piece names a check key."""
    out = collections.Counter()
    for r in rows:
        t = r.get("target")
        if isinstance(t, L.PD) and t.extra and isinstance(t.extra[0], L.Ref) and t.extra[0].name.startswith(key_prefix):
            out[(L.plain(r["object"]), L.plain(t), t.extra[0].name[len(key_prefix):])] += 1
    return out


# ---- the crafted random record and the function it is held to ---------------------------------------------------------------------------------------------------------------------------------
A = "PC_RUNTIME"


def R(action, obj=None, target=None, rule=None, payload=None):
    r = {"actor": A, "action": action}
    if obj is not None:
        r["object"] = obj
    if target is not None:
        r["target"] = target
    if rule is not None:
        r["rule_cited"] = rule
    if payload is not None:
        r["payload"] = payload
    return r


def org(n):
    return [{"out": i + 1, "old": i + 1, "line": None, "changed": []} for i in range(n)]


BASE_NAMES = ("PC_RUNTIME", "CREATE-OP", "CREATE-INFO", "CREATE-RELATIONSHIP", "CAP-IS-LAW", "FS-LAW")          # the names a crafted record uses: born first, as the chain's bootstrap births its own
KINDS = ("binding", "kind", "contains", "require_prior")
KEYS = ("require", "field", "forbid", "key_of", "effect", "operator")


def spelled_of(name):
    """the spelling of a name once its role prefix is cut, written here apart from the tool (names_audit's own rule: a label:<field>:<value> keeps the value)."""
    for p in ("label:", "param:", "class:", "verdict:", "check-key:", "check:", "out:", "cnd:"):
        if name.startswith(p):
            rest = name[len(p):]
            return rest.split(":", 1)[1] if p == "label:" and ":" in rest else rest
    return name


def random_record(seed):
    """-> (rows, plan) : the interim rows of random operations with random checks, and for each parameter row its (operation, kind, key, value)."""
    rnd = random.Random(seed)
    n_ops = rnd.randint(3, 6)
    ops = ["Q%d" % k for k in range(n_ops)]
    one = ["one%d" % k for k in range(3)]            # a word one thing spells (param:oneK)
    two = ["two%d" % k for k in range(2)]            # a word two things spell, neither an input (label:grade:twoK and class:twoK): held
    inp = ["inp%d" % k for k in range(2)]            # a word two things spell, one an INPUT (param:inpK and label:grade:inpK): the input (archi's word, board :12705)
    free = ["free%d" % k for k in range(6)]          # a word that nothing spells
    rows = [R("found-name", n) for n in BASE_NAMES] + [R("found-name", "LAW-%d" % k) for k in range(3)]
    rows += [R("found-name", "check:" + k) for k in KINDS] + [R("found-name", "check-key:" + k) for k in KEYS]
    rows += [R("found-name", "param:" + w) for w in one] + [R("found-name", "class:" + w) for w in two] + [R("found-name", "label:grade:" + w) for w in two + inp] + [R("found-name", "param:" + w) for w in inp]
    want = []
    for oi, op in enumerate(ops):
        rows.append(R("CREATE-OP", "op:" + op, rule="CAP-IS-LAW", payload={"definition": {}}))
        for ci in range(rnd.randint(1, 3)):
            kind, inst = rnd.choice(KINDS), "chk:op:%s:%d" % (op, ci)
            rows.append(R("declare-check", "op:" + op, "check:" + kind, "LAW-%d" % ci, {"instance": inst}))
            for key in rnd.sample(KEYS, rnd.randint(1, 4)):
                pool = [rnd.randint(0, 9)] + free + one + two + inp + [o for o in ops[:oi]] + [o for o in ops[oi + 1:]]
                v = rnd.choice(pool)
                rows.append(R("parameter", inst, "check-key:" + key, "LAW-%d" % ci, {"value": v}))
                want.append((op, kind, key, v))
    return rows, want


def function_of(rows, ops):
    """THE FUNCTION made again from the input alone -> {(operation, kind, key, value, ordinal): 'WRITTEN' | 'HELD'} told for each parameter row; and the set of words the function births."""
    births = {}
    for i, r in enumerate(rows):
        o = r.get("object")
        if isinstance(o, str) and o not in births:
            births[o] = i
    told, fresh, seen = {}, [], collections.Counter()
    for i, r in enumerate(rows):
        if r["action"] != "parameter":
            continue
        inst = r["object"]
        _chk, _op, op, ci = inst.split(":")
        kind = [x for x in rows if x["action"] == "declare-check" and (x.get("payload") or {}).get("instance") == inst][0]["target"][len("check:"):]
        key, v = r["target"][len("check-key:"):], r["payload"]["value"]
        seen[(op, kind, key, v)] += 1
        k = (op, kind, key, v, seen[(op, kind, key, v)])
        if isinstance(v, int):
            told[k] = "WRITTEN"
            continue
        direct = [n for n in [v] + [p + v for p in lf.KIND_PREFIXES] if n in births]
        if len(direct) == 1:
            told[k] = "WRITTEN"
            continue
        alts = [n for n in births if n not in direct and spelled_of(n) == v]
        if (direct or len(alts) > 1) and len([n for n in direct + alts if n.startswith("param:")]) == 1:
            told[k] = "WRITTEN"
        elif direct or len(alts) > 1:
            told[k] = "HELD"
        elif alts:
            told[k] = "WRITTEN"
        else:
            told[k] = "WRITTEN"
            if v not in fresh:
                fresh.append(v)
                births[v] = i          # born by the first row that uses it
    return told, fresh


def lift_crafted(rows, mod=None, label="NF1"):
    """the lift of crafted rows under the label of the chain's copy (the gate of the part: the held world's lift and the measure's take none)."""
    mod = mod or L
    return mod.lift_rows(rows, org(len(rows)), (), None, label)


def finish(res, mod=None):
    """the names table and the lines of the rows that STAND (the rows the lift holds as interim parameter rows leave, as new_founding.lift_candidate leaves them)."""
    mod = mod or L
    rows = [r for r, m in zip(res.rows, res.meta) if m["tag"] != "HELD-PARAM"]
    table, unborn = mod.build_names(rows)
    fin = mod.finalize(rows, table)
    lines, bad = mod.encode_all(fin, table)
    return table, unborn, lines, bad, rows


def problems(res):
    """-> (the names used and born nowhere but the declared exceptions, the rows the form refused, the names used before their birth)."""
    table, unborn, lines, bad, rows = finish(res)
    return unborn, bad, [u for u in L.forward_uses(rows, table) if u[0] > len(BASE_NAMES)]          # the first rows are the bootstrap: they use each other


def birth_count(res, name):
    """the number of rows of the lifted rows that BIRTH the name: a CREATE-INFO row whose object is the name."""
    return sum(1 for r in res.rows if r["action"] == "CREATE-INFO" and L.plain(r.get("object")) == name)


class TestTheMathOverRandomRecords(unittest.TestCase):
    def test_each_random_record_is_written_as_the_function_tells_key_by_key_and_each_fresh_word_is_born_once(self):
        total = written = held = fresh_n = deferred = 0
        for seed in range(160):
            rows, want = random_record(seed)
            told, fresh = function_of(rows, None)
            res = lift_crafted(rows)
            got = keys_from_rows(res.rows)
            expect = collections.Counter(("op:" + op, "check:" + kind, key) for (op, kind, key, _v, _o), what in told.items() if what == "WRITTEN")
            self.assertEqual(+(got - expect), collections.Counter(), "seed %d: a row written that the function does not tell" % seed)
            self.assertEqual(+(expect - got), collections.Counter(), "seed %d: a row the function tells is not written, by key" % seed)
            for w in fresh:
                self.assertEqual(birth_count(res, w), 1, "seed %d: the word %s must be born by exactly one row" % (seed, w))
            self.assertEqual(sorted(w for w in set(w for _i, w in res.books["check-word-birth"])), sorted(fresh), "seed %d: the words born are the words the function tells" % seed)
            held_rows = [i for i, _w in res.books["held-param"]]
            self.assertEqual(len(held_rows), sum(1 for v in told.values() if v == "HELD"), "seed %d: the held rows are the rows the function tells" % seed)
            self.assertEqual(problems(res), ([], [], []), "seed %d: a name stands before its birth, or no row births it, or a row is refused" % seed)
            total += len(told)
            written += sum(1 for v in told.values() if v == "WRITTEN")
            held += sum(1 for v in told.values() if v == "HELD")
            fresh_n += len(fresh)
            deferred += len(res.books["check-row-deferred"])
        # the record must reach every case: a number, a fresh word, a same-spelling word, a two-thing word held, a later name deferred
        self.assertGreater(written, 400)
        self.assertGreater(held, 20)
        self.assertGreater(fresh_n, 100)
        self.assertGreater(deferred, 50)

    def test_the_old_way_is_red_over_the_same_records(self):
        """The plant of the property: the lift with the mend off holds the rows that the function tells WRITTEN, so the by-key comparison reds on a record that holds a word or a later name."""
        mod = _load("awigos_sw6e_plf1_lift_off2", TOOL)
        mod.CHECK_WORD_ROWS = False
        reds = 0
        for seed in range(20):
            rows, _w = random_record(seed)
            told, _fresh = function_of(rows, None)
            expect = collections.Counter(("op:" + op, "check:" + kind, key) for (op, kind, key, _v, _o), what in told.items() if what == "WRITTEN")
            if keys_from_rows(lift_crafted(rows, mod).rows) != expect:
                reds += 1
        self.assertEqual(reds, 20)

    def test_a_second_lift_of_the_same_record_is_byte_equal(self):
        rows, _w = random_record(7)
        a, b = lift_crafted(rows), lift_crafted(rows)
        self.assertEqual([repr(sorted(r.items(), key=lambda kv: kv[0])) for r in a.rows], [repr(sorted(r.items(), key=lambda kv: kv[0])) for r in b.rows])


class TestTheCraftedCases(unittest.TestCase):
    def rows(self, values, extra=()):
        rows = [R("found-name", n) for n in BASE_NAMES] + list(extra) + [R("found-name", "check:binding"), R("found-name", "check-key:require"), R("found-name", "check-key:field"), R("found-name", "param:entity"), R("found-name", "param:window"),
                R("found-name", "label:grade:window"), R("CREATE-OP", "op:A", rule="CAP-IS-LAW", payload={"definition": {}}), R("declare-check", "op:A", "check:binding", "FS-LAW", {"instance": "chk:op:A:0"})]
        for key, v in values:
            rows.append(R("parameter", "chk:op:A:0", "check-key:" + key, "FS-LAW", {"value": v}))
        rows.append(R("CREATE-OP", "op:B", rule="CAP-IS-LAW", payload={"definition": {}}))
        return rows

    def test_a_word_no_thing_spells_is_born_once_by_the_hosts_actor_and_rule_before_its_first_use(self):
        res = lift_crafted(self.rows([("require", "unbound"), ("field", "unbound")]))
        self.assertEqual(birth_count(res, "unbound"), 1)
        births = [k for k, r in enumerate(res.rows) if r["action"] == "CREATE-INFO" and r["object"] == "unbound"]
        first_use = [k for k, r in enumerate(res.rows) if isinstance(r.get("target"), L.PD) and any(isinstance(x, L.Ref) and x.name == "unbound" for x in r["target"].extra)][0]
        self.assertLess(births[0], first_use)
        self.assertEqual((res.rows[births[0]]["actor"], res.rows[births[0]].get("rule_cited")), ("PC_RUNTIME", "FS-LAW"))
        self.assertEqual(sum(1 for r in res.rows if isinstance(r.get("target"), L.PD)), 2)

    def test_a_word_that_one_thing_spells_is_that_thing_and_no_row_births_it(self):
        res = lift_crafted(self.rows([("field", "entity")]))
        self.assertEqual(birth_count(res, "entity"), 0)
        self.assertEqual([(w, n) for _i, w, n in res.books["check-word-same-spelling"]], [("entity", "param:entity")])
        self.assertEqual(keys_from_rows(res.rows), collections.Counter({("op:A", "check:binding", "field"): 1}))

    def test_a_word_that_two_things_spell_one_of_them_an_input_is_the_input(self):
        res = lift_crafted(self.rows([("field", "window")]))
        self.assertEqual(keys_from_rows(res.rows), collections.Counter({("op:A", "check:binding", "field"): 1}))
        self.assertEqual([(w, n) for _i, w, n in res.books["check-word-same-spelling"]], [("window", "param:window")])

    def test_a_word_that_two_things_spell_neither_an_input_stays_held_and_is_named(self):
        res = lift_crafted(self.rows([("field", "gone")], extra=[R("found-name", "class:gone"), R("found-name", "label:grade:gone")]))
        self.assertEqual(keys_from_rows(res.rows), collections.Counter())
        self.assertEqual(len(res.books["check-word-ambiguous"]), 1)
        self.assertIn("names more than one thing", res.books["held-param"][0][1])

    def test_a_name_born_later_is_written_after_its_birth(self):
        res = lift_crafted(self.rows([("field", "B")]))
        k_b = [k for k, r in enumerate(res.rows) if r["action"] == "CREATE-OP" and r["object"] == "op:B"][0]
        k_row = [k for k, r in enumerate(res.rows) if isinstance(r.get("target"), L.PD)][0]
        self.assertGreater(k_row, k_b)
        self.assertEqual(problems(res), ([], [], []))

    def test_the_held_worlds_lift_and_the_measures_lift_take_no_row_of_the_part(self):
        for label in ("SW6E-CMP", "H1"):
            res = lift_crafted(self.rows([("require", "unbound"), ("field", "B")]), label=label)
            self.assertEqual(keys_from_rows(res.rows), collections.Counter())
            self.assertEqual(len(res.books["held-param"]), 2)
        self.assertEqual(len(lift_crafted(self.rows([("require", "unbound"), ("field", "B")])).books["held-param"]), 0)

    def test_the_mend_off_is_the_old_way_and_holds_the_rows(self):
        mod = _load("awigos_sw6e_plf1_lift_off", TOOL)
        mod.CHECK_WORD_ROWS = False
        res = lift_crafted(self.rows([("require", "unbound"), ("field", "B")]), mod)
        self.assertEqual(keys_from_rows(res.rows), collections.Counter())
        self.assertEqual(len(res.books["held-param"]), 2)


class TestTheTool(unittest.TestCase):
    def test_the_tool_types_no_word_and_names_no_check_key_of_the_pack(self):
        src = read(TOOL).decode("utf-8")
        for w in FIRST_WORDS:
            self.assertNotRegex(src, r"[\"']%s[\"']" % w, "the tool holds the word %r as a literal: no table of names is typed" % w)

    def test_the_two_prefixes_the_lift_reads_are_the_tables_and_the_audits(self):
        self.assertEqual(L.CHECK_KEY_PREFIX, TG.CKEY_PREFIX)
        self.assertEqual(L.spelling_of()("check-key:require"), NA.stripped("check-key:require"))
        self.assertEqual(L.spelling_of()("label:grade:window"), NA.stripped("label:grade:window"))

    def test_the_old_drop_is_not_in_the_table_tool(self):
        """A0: table_gen.check_entries writes every key of the pack's 72 checks (316 entries) and names no problem; the keys were lost in the lift."""
        ar, _c = TG.read_appendix(APPENDIX)
        abf = TG.app_by_field_of(ar)
        doc = json.loads(read(PACK).decode("utf-8"))
        n_entries = n_problems = 0
        for r in TG.all_rows(doc):
            if r.get("action") == "CREATE-OP":
                a = TG.analyse_checks(r, abf)
                n_problems += len(a["problems"])
                n_entries += sum(len(c["entries"]) for c in a["checks"])
        self.assertEqual((n_entries, n_problems), (316, 0))
        self.assertEqual(sum(pack_key_counts().values()), 316)


_REAL = {}


class TestTheRealCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _REAL:
            for k_, v_ in _REAL.items():
                setattr(cls, k_, v_)
            return
        cls.tmp = scratch()
        cls.d = os.path.join(cls.tmp, "in")
        os.makedirs(cls.d)
        shutil.copy(PACK, os.path.join(cls.d, "pack-copy.json"))
        shutil.copy(HELD, os.path.join(cls.d, "held-copy.jsonl"))
        shutil.copy(STREAM, os.path.join(cls.d, "stream-copy.txt"))
        cls.run1 = os.path.join(cls.tmp, "run")
        args = ["--pack", cls.d + "/pack-copy.json", "--held-world", cls.d + "/held-copy.jsonl", "--obs-stream", cls.d + "/stream-copy.txt", "--out", cls.run1] + FLAGS
        p = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "new_founding.py")] + args, cwd=REPO, capture_output=True, text=True)
        assert p.returncode in (0, 3), p.stderr[-2000:]
        cls.out = os.path.join(cls.run1, "actor-classes")
        cls.table, cls.rows, cls.lines = read_copy(cls.out)
        cls.pack = pack_key_counts()
        cls.universe = key_universe(cls.pack)
        cls.kinds = set(TG.CLOSED_KINDS) | {"UNFOUNDED"}
        _REAL.update(dict((k_, getattr(cls, k_)) for k_ in ("tmp", "d", "run1", "out", "table", "rows", "lines", "pack", "universe", "kinds")))

    def differences(self, rows):
        got = keys_from_rows_decoded(self.table, rows, self.kinds, self.universe)
        return [(k, self.pack[k], got[k]) for k in sorted(set(self.pack) | set(got)) if self.pack[k] != got[k]]

    def test_every_check_key_of_the_pack_is_read_back_by_key_from_the_copy_but_the_three_named(self):
        self.assertEqual(self.differences(self.rows), [])
        got = keys_from_rows_decoded(self.table, self.rows, self.kinds, self.universe)
        self.assertEqual((sum(self.pack.values()), sum(got.values())), (316, 316))

    def test_the_four_words_are_each_born_once_and_no_name_is_born_twice(self):
        births = births_of(self.table, self.rows)
        spelled = collections.Counter(self.table.names.values())
        for w in FRESH_WORDS:
            self.assertEqual(births[w], 1, "the name %s must be born by exactly one row" % w)
            self.assertEqual(spelled[w], 1, "the spelling %s stands for one thing" % w)
        for w in FIRST_WORDS:
            self.assertIn(w, FRESH_WORDS)
        self.assertEqual(sorted(k for k, v in births.items() if v > 1), sorted(PACK_OWN_DOUBLES), "a name born twice that the copy did not birth twice before this part")

    def test_the_held_rows_of_the_check_keys_are_the_three_named(self):
        held = [ln for ln in read(os.path.join(self.run1, "HELD-INTERIM.tsv")).decode("utf-8").split("\n") if "check-key:" in ln]
        self.assertEqual(held, [])          # archi's word (board :12705): 'window' is the input, so no check key stays held

    def test_the_key_space_root_stands_as_rows_of_the_rule_and_the_pack_states_it(self):
        """archi's ruling (board :12710): FS-LAW-NAMESPACE's root and root_kind, read from the pack's own record, stand as details of the rule's rows under the names key_space.root and key_space.root_kind: read back BY KEY, each value the thing the pack's value spells, born once; no row of the rule's key space is held."""
        doc = json.loads(read(PACK).decode("utf-8"))
        want = [r["payload"]["key_space"] for s_ in doc["steps"] for r in s_["records"] if r.get("object") == "FS-LAW-NAMESPACE" and isinstance((r.get("payload") or {}).get("key_space"), dict)]
        self.assertEqual(len(want), 1)
        got = {}
        for r in self.rows:
            o = r.get("object")
            if isinstance(o, lf.Detailed) and o.value == "FS-LAW-NAMESPACE" and isinstance(o.extra, str) and "-" in o.extra:
                k, v = o.extra.split("-", 1)
                k = nm(self.table, k).split("#")[0]
                if k.startswith("key_space."):
                    got.setdefault(k, []).append(nm(self.table, v).split("#")[0])
        self.assertEqual(sorted(got), ["key_space.root", "key_space.root_kind"])
        self.assertEqual((got["key_space.root"], got["key_space.root_kind"]), ([want[0]["root"]], [want[0]["root_kind"]]))
        births = births_of(self.table, self.rows)
        self.assertEqual((births[want[0]["root"]], births[want[0]["root_kind"]]), (1, 1))

    def test_plant_a_pack_check_key_dropped_from_the_copy_reds_by_key(self):
        k = [k for k, r in enumerate(self.rows) if nm(self.table, r.get("object")) == "FILE-CREATE" and isinstance(r.get("target"), lf.Detailed) and nm(self.table, str(r["target"].extra).split("-", 1)[0]).split("#")[0] == "require"]
        self.assertTrue(k, "the copy holds FILE-CREATE's require key")
        planted = self.rows[:k[0]] + self.rows[k[0] + 1:]
        d = self.differences(planted)
        self.assertIn((("FILE-CREATE", "binding", "require"), 2, 1), d)
        self.assertEqual(len(d), 1)

    def test_plant_a_name_born_twice_reds(self):
        ident = [k for k, v in self.table.names.items() if v == "dir"][0]
        birth = [r for r in self.rows if nm(self.table, r.get("action")) == "CREATE-INFO" and nm(self.table, r.get("object")) == "dir"]
        self.assertEqual(len(birth), 1)
        doubled = self.rows + birth
        self.assertEqual(births_of(self.table, doubled)["dir"], 2)
        self.assertEqual(sorted(k for k, v in births_of(self.table, doubled).items() if v > 1), sorted(PACK_OWN_DOUBLES + ("dir",)))

    def test_plant_the_old_way_reds_by_key(self):
        """The lift with the mend off loses the key (held); the by-key count reds. The unplanted lift writes it."""
        mod = _load("awigos_sw6e_plf1_lift_old", TOOL)
        mod.CHECK_WORD_ROWS = False
        rows = [R("found-name", n) for n in BASE_NAMES] + [R("found-name", "check:binding"), R("found-name", "check-key:require"), R("CREATE-OP", "op:A", rule="CAP-IS-LAW", payload={"definition": {}}),
                R("declare-check", "op:A", "check:binding", "FS-LAW", {"instance": "chk:op:A:0"}), R("parameter", "chk:op:A:0", "check-key:require", "FS-LAW", {"value": "unbound"})]
        self.assertEqual(keys_from_rows(lift_crafted(rows, mod).rows), collections.Counter())
        self.assertEqual(keys_from_rows(lift_crafted(rows).rows), collections.Counter({("op:A", "check:binding", "require"): 1}))


# ======================================================================================================================================================================================================
# STEPS 2 TO 5: THE DECLARATIONS OF THE 20 OPERATIONS THAT THE CODE REGISTERS, TOLD OR MADE (design/87 ADDENDUM 5)
# ======================================================================================================================================================================================================
CR = _load("awigos_sw6e_plf1_codereg", os.path.join(REPO, "tools", "constitution", "code_registrations.py"))
SIDE = os.path.join(REPO, "planning", "method", "AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv")
SIX = ("CREATE-OP", "CREATE-VIEW", "CREATE-INFO", "CREATE-ACTOR", "WRITE-ACTIVITY", "attestation")          # the six rows of the operations side file that name an operation that the code registers
CHAIN_COPY = os.environ.get("LF1_CHAIN_COPY")          # the chain's own copy (candidate-founding.lines and candidate-names.tsv): the proof copy of A1 (v), read by the shell's own load


def random_source(seed):
    """-> (the text of one module that registers random operations, {operation: (told, made)}): the handler of each reads its names in every form the parser follows and returns a payload of echoes and made names."""
    rnd = random.Random(seed)
    lines, want = ["def _help(p):", "    return p.get(\"%s\")" % "h0", ""], {}
    lines.append("def reg(gate):")
    body, defs = [], []
    for k in range(rnd.randint(2, 5)):
        op = "OP%d_%d" % (seed, k)
        declared = ["d%d_%d" % (k, j) for j in range(rnd.randint(0, 3))]
        reads = ["r%d_%d" % (k, j) for j in range(rnd.randint(0, 3))]
        echoes = ["e%d_%d" % (k, j) for j in range(rnd.randint(0, 2))]
        mades = ["m%d_%d" % (k, j) for j in range(rnd.randint(0, 3))]
        h = ["def h%d_%d(actor, params):" % (seed, k)]
        for j, r in enumerate(reads):
            form = rnd.choice(("sub", "get", "orget", "help"))
            h.append("    v%d = %s" % (j, {"sub": "params[\"%s\"]" % r, "get": "params.get(\"%s\")" % r, "orget": "(params or {}).get(\"%s\")" % r, "help": "_rd%d_%d(params)" % (seed, k) if False else "params.get(\"%s\")" % r}[form]))
        pay = ["\"%s\": %s" % (e, rnd.choice(("params[\"%s\"]" % e, "str(params.get(\"%s\"))" % e))) for e in echoes] + ["\"%s\": %s" % (m, rnd.choice(("\"const\"", "len(actor)", "compute(actor)"))) for m in mades]
        h.append("    return {\"action\": \"%s\", \"object\": \"thing\", \"rule_cited\": \"R\", \"payload\": {%s}}" % (op, ", ".join(pay)))
        defs += h + [""]
        meta = "{\"params\": {%s}, \"rules\": [\"R\"]}" % ", ".join("\"%s\": \"required\"" % d for d in declared)
        body.append("    gate.register(\"%s\", %s, h%d_%d)" % (op, meta, seed, k))
        want[op] = (sorted(declared + reads + echoes), sorted(mades))
    return "\n".join(defs + lines + body) + "\n", want


class TestTheReaderOfTheCodesRegistrations(unittest.TestCase):
    def test_random_handlers_are_read_name_by_name_with_their_source(self):
        for seed in range(60):
            text, want = random_source(seed)
            d = scratch()
            os.makedirs(os.path.join(d, "kernel"))
            with open(os.path.join(d, "kernel", "m.py"), "w") as fh:
                fh.write(text)
            got = dict((r["op"], r) for r in CR.read(d))
            self.assertEqual(sorted(got), sorted(want), "seed %d" % seed)
            for op, (told, made) in want.items():
                r = got[op]
                self.assertEqual((sorted(r["told"]), sorted(r["made"])), (told, made), "seed %d %s" % (seed, op))
                src = dict((n, s_) for n, s_, _w in r["names"])
                self.assertTrue(all(src[n] == "declared" for n in r["params"]) and all(src[n] == "returned" for n in made if n not in r["told"]), "seed %d %s: each name carries its source" % (seed, op))

    def test_a_params_handed_whole_to_a_function_is_followed_and_one_that_cannot_be_followed_is_unread(self):
        d = scratch()
        with open(os.path.join(d, "m.py"), "w") as fh:
            fh.write("def inner(p):\n    return p.get(\"deep\")\n\ndef h(actor, params):\n    inner(params)\n    outside(params)\n    return {\"action\": \"X\", \"object\": \"o\", \"payload\": {}}\n\ndef reg(gate):\n    gate.register(\"X\", {\"params\": {}}, h)\n")
        r = CR.read(d)[0]
        self.assertEqual((r["told"], r["unread_names"]), (["deep"], ["params handed to outside(): not followed"]))

    # RETIRED 15 Dec 2026 with board :13802 (mtr's word, by mgr's hand): test_the_real_source_lists_the_attestation_by_source_and_the_seam_apart; its own setup read a file that left with the old part (commit 1601195e6); its property is guarded elsewhere: the attestation is the start's own 4 rows, read back equal at every start

    def test_every_name_of_every_registration_has_one_source(self):
        for r in CR.read():
            for n, src, _w in r["names"]:
                self.assertIn(src, ("declared", "read", "returned"))
            self.assertEqual(len(set((n, s_) for n, s_, _w in r["names"])), len(r["names"]))


class TestTheDeclarationsInTheCopy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real = TestTheRealCopy
        cls.real.setUpClass()
        from tools.constitution import loop as LOOP
        cls.loop = LOOP
        cls.rec = LOOP.Record(cls.real.lines, cls.real.table, axis_ids=True)
        cls.decls = L.code_op_declarations()

    def told_of(self, op):
        inputs, _s = self.rec.inputs_at(op, 10 ** 9)
        return dict((n, [w for w in i["landings"] if w != "made"]) for n, i in inputs.items() if "made" not in i["landings"]), sorted(n for n, i in inputs.items() if "made" in i["landings"])

    def test_inputs_at_of_each_operation_is_its_told_names_and_its_made_names_stand_as_made_rows(self):
        for word, d in self.decls.items():
            told, made = self.told_of(word)
            self.assertEqual(sorted(told), sorted(d["told"]), word)
            self.assertEqual(made, sorted(d["made"]), word)
            for n, land in d["told"].items():
                self.assertEqual(told[n], [land], "%s %s" % (word, n))

    def test_an_operation_is_declared_once_under_the_name_of_its_act_and_the_attest_engine_has_no_second_declaration(self):
        self.assertNotIn("ATTEST-ENGINE", self.decls)
        self.assertEqual(self.rec.inputs_at("ATTEST-ENGINE", 10 ** 9), ({}, frozenset()))
        self.assertEqual(sorted(self.told_of("attestation")[1]), sorted(("kind", "set_digest", "members", "excluded")))
        for word in self.decls:
            declared = [r for r in self.real.rows if nm(self.real.table, r.get("action")) == "CREATE-RELATIONSHIP" and nm(self.real.table, r.get("object")) == word and isinstance(r.get("target"), lf.Detailed) and str(r["target"].extra) in ("object", "target", "content", "made")]
            self.assertEqual(len(declared), len(set((nm(self.real.table, r["target"].value), r["target"].extra) for r in declared)), "%s: a name declared twice" % word)

    def test_the_input_that_makes_the_object_or_the_target_lands_there_and_the_optional_rows_follow_the_handlers_form(self):
        self.assertEqual(self.told_of("CREATE-OP")[0]["name"], ["object"])          # the object is made from it (op:{name}): K1
        self.assertEqual(self.told_of("CREATE-VIEW")[0]["name"], ["object"])
        inputs, _s = self.rec.inputs_at("CREATE-OP", 10 ** 9)
        self.assertFalse(inputs["name"]["optional"])
        self.assertTrue(inputs["definition"]["optional"])          # read by a get
        for word, d in self.decls.items():
            inputs, _s = self.rec.inputs_at(word, 10 ** 9)
            for n, i in inputs.items():
                if "made" not in i["landings"]:
                    self.assertEqual(i["optional"], n in d["optional"], "%s %s" % (word, n))

    def test_each_code_operation_carries_the_kind_link_into_class_operation_once(self):
        for word in self.decls:
            links = [r for r in self.real.rows if nm(self.real.table, r.get("action")) == "CREATE-RELATIONSHIP" and nm(self.real.table, r.get("object")) == word
                     and isinstance(r.get("target"), lf.Detailed) and nm(self.real.table, r["target"].value) == "class:operation" and r["target"].extra == "NS"]
            self.assertEqual(len(links), 1, word)

    def test_the_seam_is_laid_nowhere(self):
        for word in ("ATTEST-ENGINE", "attestation"):
            inputs, _s = self.rec.inputs_at(word, 10 ** 9)
            self.assertNotIn("src_dir", inputs)
        self.assertFalse(any(nm.split("#")[0] == "src_dir" for nm in self.rec.table.births))

    def test_the_six_rows_of_the_side_file_against_the_three_lists_equal_or_named(self):
        with open(SIDE, "rb") as fh:
            rows = [ln.split("\t") for ln in fh.read().decode("utf-8").split("\n")[1:] if ln.count("\t") >= 7]
        by = dict((r[1], r) for r in rows)
        listing = {}
        for op in SIX:
            m = re.search(r"taken from the old definition: (.*?); its checks rows", by[op][4])
            side = set(re.findall(r"(\w+) \((?:required|optional)\)", m.group(1))) if m else set()
            d = self.decls[op]
            code = set(d["told"]) | set(d["made"])
            listing[op] = "EQUAL" if side == code else {"side only": sorted(side - code), "code only": sorted(code - side)}
        self.assertEqual(sorted(listing), sorted(SIX))
        self.assertEqual(listing["attestation"], "EQUAL")          # the law's four inputs are the code's four made names
        self.assertTrue(all(v == "EQUAL" or v["side only"] or v["code only"] for v in listing.values()))
        self.__class__.listing = listing

    def test_the_decider_refuses_a_told_value_under_a_made_name_by_form_at_every_line_asked_and_the_formula_agrees(self):
        rnd = random.Random(5)
        L_ = self.loop
        made_rows = self.made_rows()
        self.assertTrue(made_rows)
        mismatches, refused, allowed = self.property(self.rec, made_rows, rnd)
        self.assertEqual(mismatches, 0)
        self.assertTrue(refused > 20 and allowed > 20)

    def made_rows(self):
        return [(op, name, pos) for op in self.decls for pos, kind, name, extra in self.rec.input_rows.get(op, ()) if kind == "declare" and extra == "made"]

    def property(self, rec, made_rows, rnd):
        """-> (the acts on which the decider and the formula differ, the acts the formula refuses, the acts it allows). The formula: a detail that names an input declared MADE below the line asked is refused by form as made-input-told."""
        mismatches = refused = allowed = 0
        for _ in range(300):
            op, name, pos = rnd.choice(made_rows)
            at = rnd.choice((pos - 1, pos, pos + 1, pos + 5000))
            idn = [i for i, nm in rec.table.names.items() if nm.split("#")[0] == name]
            text = "%s-%s" % (lf.id_text(idn[0]), rnd.choice(("sha256:ab", "x", "1")))
            act = {"actor": "SYSTEM", "operation": op, "object": "engine", "target": "engine", "at": at, "details": [(rnd.choice(("action", "object", "target")), text)]}
            got = self.loop.read_details(act, rec, at)
            below = any(o == op and n == name and p < at for o, n, p in made_rows)
            mismatches += (got is not None and got["cite"] == "form:made-input-told") != below
            refused += below
            allowed += not below
        return mismatches, refused, allowed

    def test_plant_the_decider_that_does_not_read_the_made_word_allows_where_the_formula_refuses(self):
        keep = self.loop.INPUT_LANDINGS
        self.loop.INPUT_LANDINGS = tuple(w for w in keep if w != "made")
        try:
            rec = self.loop.Record(self.real.lines, self.real.table, axis_ids=True)
            mism, _r, _a = self.property(rec, self.made_rows(), random.Random(5))
        finally:
            self.loop.INPUT_LANDINGS = keep
        self.assertTrue(mism > 0)          # red: the made rows are read as nothing, and the told value is refused as undeclared, never as made


class TestTheStartRecordsItsFourMadeDetails(unittest.TestCase):
    @unittest.skipUnless(CHAIN_COPY, "LF1_CHAIN_COPY names no proof copy")
    def test_the_start_over_the_chains_copy_writes_the_attestation_with_its_four_made_details_read_back_equal(self):
        sys.path.insert(0, os.path.join(REPO, "experiment", "shell"))
        import start
        from tools.constitution import write_acts as wa, one_writer as ow
        d = scratch()
        rec = wa.load(CHAIN_COPY)

        class Sh(object):
            def __init__(self):
                self.writer = ow.Writer(rec, ow.Store(d))
                self.rec = rec

            def answer(self, v):
                return ["REFUSED %s" % v["cite"]]

            def after_lines(self, v):
                return []
        sh = Sh()
        n0 = len(rec.lines)
        line, digest, items = start.run(sh)
        rows = [lf.decode_line(x, sh.rec.table)[0] for x in sh.rec.lines[n0:]]
        self.assertEqual(len(rows), 4)
        got = {}
        for r in rows:
            self.assertEqual((r["actor"], r["object"], r["rule_cited"]), ("SYSTEM", "engine", "GRANT/attestation/system"))
            a = r["action"]
            self.assertEqual(a.value, "attestation")
            idn, val = a.extra.split("-", 1)
            got[sh.rec.table.names[lf.parse_id(idn)].split("#")[0]] = val
        want = dict(start.made_details(items))
        want["kind"] = lf.id_text(sh.rec.table.births["attestation"]) if "attestation" in sh.rec.table.births else want["kind"]
        self.assertEqual(sorted(got), sorted(start.MADE_NAMES))
        self.assertEqual(got["set_digest"], digest)
        self.assertEqual((got["members"], got["excluded"]), (want["members"], want["excluded"]))
        self.assertIn("THIS DIGEST IS RECORDED", line)
        self.assertEqual(sorted(os.listdir(d)), ["w%d-%d.rows" % (n0 + 1, n0 + 4)])

    @unittest.skipUnless(CHAIN_COPY, "LF1_CHAIN_COPY names no proof copy")
    def test_plants_a_made_value_by_another_entry_a_missing_or_an_undeclared_made_name_are_refused(self):
        from tools.constitution import write_acts as wa, one_writer as ow
        rec = wa.load(CHAIN_COPY)
        w = ow.Writer(rec)
        at = w.position()
        full = [("kind", "attestation"), ("members", "sha256:aa"), ("set_digest", "sha256:bb"), ("excluded", "sha256:cc")]
        w.made_details("attestation", at, full)          # the control: the four declared names are accepted
        for bad in (full[:3], full + [("extra", "sha256:dd")], [("kind", "attestation")] * 4, [(n, "x y") if n == "members" else (n, v) for n, v in full]):
            with self.assertRaises(ow.WriteRefused):
                w.made_details("attestation", at, bad)
        self.assertFalse("made" in ow.Writer.write_create.__code__.co_varnames)          # no other entry takes a made value
        self.assertEqual(sorted(k for k in ow.Writer.__dict__ if "made" in k), ["made_details"])


if __name__ == "__main__":
    unittest.main()
