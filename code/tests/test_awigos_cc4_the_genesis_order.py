# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture vocabulary (tests of a host-only post-step that writes a reordered copy of a candidate in the seven steps of the genesis order, renumbers every id by one
# map and changes no other byte of a row; every check is shown to refuse its plant on a crafted copy). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""AWIG-CC4 re-cut 1: tests/test_awigos_cc4_the_genesis_order.py - tools/refound/genesis_order.py.

Crafted candidates are written by the helper below: a script of rows in NAMES, the id of a name the position of the row that first has it as object (the candidate's rule), the names file, the blobs folder.
Every check has a base copy that passes and a plant that is refused by name: a check that cannot refuse is not a check.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
GO_PATH = os.path.join(REPO, "tools", "refound", "genesis_order.py")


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


GO = load("awigos_test_genesis_order", GO_PATH)
LF = GO.LF
T = "1A72Ui0000000"
S = "event-store"

# the script of the crafted candidate: (actor, action, object, target, cite). Positions are 1-based; the comments name what each row is for.
BASE = [
    ("PC_RUNTIME", "FOUND-STORE", "PC_RUNTIME", "_", "_"),                  # 1  the founder row: its action FOUND-STORE is born at 4 (E1, a cycle with row 4)
    ("PC_RUNTIME", "CREATE-OP", "CREATE-OP", "_", "_"),                     # 2
    ("PC_RUNTIME", "CREATE-OP", "CREATE-INFO", "_", "_"),                   # 3
    ("PC_RUNTIME", "CREATE-OP", "FOUND-STORE", "_", "_"),                   # 4
    ("PC_RUNTIME", "CREATE-OP", "draft-rule", "_", "_"),                    # 5
    ("PC_RUNTIME", "CREATE-OP", "approve-rule", "_", "_"),                  # 6
    ("PC_RUNTIME", "CREATE-OP", "op:CREATE-RELATIONSHIP", "_", "_"),        # 7
    ("PC_RUNTIME", "CREATE-INFO", "owner", "_", "_"),                       # 8
    ("owner", "FOUND-STORE", S, "_", "BOOT-INT"),                           # 9  THE SEALING ROW (the first row whose object is event-store); its cite BOOT-INT is born at 11
    ("PC_RUNTIME", "draft-rule", "BOOT-INT", "_", "BOOT-INT"),              # 10 E5: BOOT-INT's creation cites its own object
    ("PC_RUNTIME", "approve-rule", "BOOT-INT", "_", "BOOT-INT"),            # 11
    ("PC_RUNTIME", "CREATE-INFO", "note", "_", "_"),                        # 12 an install-time z row (cites no rule): the bootstrap block
    ("PC_RUNTIME", "draft-rule", "LAW-A", "_", "BOOT-INT"),                 # 13 a law rule (y), but a z row below names it
    ("PC_RUNTIME", "CREATE-INFO", "Z1", "_", "ROOT-A"),                     # 14 a z row (derived) that cites ROOT-A before ROOT-A's decision row (the former refusal)
    ("PC_RUNTIME", "draft-rule", "ROOT-A", "_", "BOOT-INT"),                # 15 a constitutional rule (root true in the crafted pack)
    ("PC_RUNTIME", "CREATE-INFO", "thing-x", "_", "ROOT-A"),                # 16 cites ROOT-A, no user: derived y or install by its cite
    ("PC_RUNTIME", "approve-rule", "ROOT-A", "_", "BOOT-INT"),              # 17 ROOT-A's decision row
    ("PC_RUNTIME", "CREATE-INFO", "W01", "_", S),                           # 18 a layer-1 term (ledger layer 1): step 2
    ("PC_RUNTIME", "CREATE-INFO", "A01", "_", S),                           # 19 an actor distinction (ledger layer 2, id A..): step 3
    ("PC_RUNTIME", "CREATE-INFO", "L01", "_", S),                           # 20 a layer-2 law (ledger layer 2): step 4
    ("PC_RUNTIME", "CREATE-INFO", "root-space", "_", "BOOT-INT"),           # 21 the governed space: step 5
    ("PC_RUNTIME", "op:CREATE-RELATIONSHIP", "W01", "LAW-A:NS", S),         # 22 a z row that uses LAW-A: LAW-A's birth row is PULLED up (L24)
    ("PC_RUNTIME", "draft-rule", "LAW-B", "_", "BOOT-INT"),                 # 23 a law rule (y)
    ("PC_RUNTIME", "CREATE-INFO", "Y1", "_", "LAW-B"),                      # 24 a y row that cites LAW-B before LAW-B's decision (Y-CITES-LATER, never moved)
    ("PC_RUNTIME", "approve-rule", "LAW-B", "_", "BOOT-INT"),               # 25
    ("PC_RUNTIME", "approve-rule", "LAW-A", "_", "BOOT-INT"),               # 26
    ("PC_RUNTIME", "op:CREATE-RELATIONSHIP", "W01", "Z1:NS", S),            # 27 a z row that uses Z1: Z1 is a z row, so its cite of ROOT-A needs ROOT-A's decision row first
]
# NOTE[CC4] mtr :9724 (2): the region rows of a rule that stand AFTER its decision row in the input. ROOT-A (z, decided at row 17) gets its scope, outcome and cite rows at 31 to 33; LAW-D (y) is decided at 35 before its scope row 36; LAW-E (y) is decided at 39,
# narrowed at 40 and decided again at 41 (a re-decision after a narrowing: no fault); LAW-B and LAW-A (rows 23 to 26) have no region row at all (a law with no scope row stays as it is).
DEC_EXTRA = [
    ("PC_RUNTIME", "CREATE-INFO", "scope", "_", "_"),                       # 28 the act word of a scope row
    ("PC_RUNTIME", "CREATE-INFO", "outcome", "_", "_"),                     # 29
    ("PC_RUNTIME", "CREATE-INFO", "cite", "_", "_"),                        # 30
    ("PC_RUNTIME", "scope:actor", "ROOT-A", "note", S),                     # 31 a region row of ROOT-A, after ROOT-A's decision row (17)
    ("PC_RUNTIME", "outcome", "ROOT-A", "note", S),                      # 32
    ("PC_RUNTIME", "cite", "ROOT-A", "ROOT-A", S),                          # 33
]
DEC_EXTRA_Y = [
    ("PC_RUNTIME", "draft-rule", "LAW-D", "_", "BOOT-INT"),                 # 34 a law rule (y)
    ("PC_RUNTIME", "approve-rule", "LAW-D", "_", "BOOT-INT"),               # 35 its decision row, before its scope row
    ("PC_RUNTIME", "scope:actor", "LAW-D", "note", "BOOT-INT"),          # 36
    ("PC_RUNTIME", "draft-rule", "LAW-E", "_", "BOOT-INT"),                 # 37
    ("PC_RUNTIME", "scope:actor", "LAW-E", "note", "BOOT-INT"),          # 38
    ("PC_RUNTIME", "approve-rule", "LAW-E", "_", "BOOT-INT"),               # 39 the first decision
    ("PC_RUNTIME", "scope:operation", "LAW-E", "note", "BOOT-INT"),      # 40 a narrowing
    ("PC_RUNTIME", "approve-rule", "LAW-E", "_", "BOOT-INT"),               # 41 the second decision
]
DEC_ROWS = BASE + DEC_EXTRA + DEC_EXTRA_Y
LAYERS = {"W01": "1", "A01": "2", "L01": "2"}
# the whole-run tests read a candidate where no ledger-term row names a law rule: a z row that still names a moved law rule is a STOP line (mtr :9671 (2)), which BASE row 22 plants on purpose for the order tests above
RUN_ROWS = [r if r[3] != "LAW-A:NS" else (r[0], r[1], r[2], "root-space:NS", r[4]) for r in BASE]
ROOTS = ["BOOT-INT", "ROOT-A"]


class Script:
    """A crafted candidate: rows in names; ids follow the candidate's rule (the position of the row that first has the name as object)."""

    def __init__(self, rows):
        self.rows = [tuple(r) for r in rows]
        self.pos = {}
        for n, r in enumerate(self.rows, 1):
            nm = r[2].partition(":")[0]
            if nm != "_" and nm not in self.pos:
                self.pos[nm] = n

    def idf(self, piece):
        if piece == "_":
            return "_"
        nm, c, det = piece.partition(":")
        return LF.id_text(self.pos[nm]) + (c + det if (c and det in ("NS", "EM")) else (c + det if c else ""))

    def lines(self, tamper=None):
        out = []
        for n, r in enumerate(self.rows, 1):
            p = [self.idf(r[0]), self.idf(r[1]), self.idf(r[2]), self.idf(r[3]) if r[3] != "_" else "_", self.idf(r[4]), T, T, T]
            out.append(p)
        return out

    def write(self, d, extra_blob=True):
        os.makedirs(os.path.join(d, "blobs"), exist_ok=True)
        with open(os.path.join(d, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
            for p in self.lines():
                fh.write(" ".join(p) + "\n")
        with open(os.path.join(d, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
            for nm, n in sorted(self.pos.items(), key=lambda kv: kv[1]):
                fh.write("%s\t%s\n" % (LF.id_text(n), nm))
        if extra_blob:
            with open(os.path.join(d, "blobs", "keep"), "w") as fh:
                fh.write("x")


def cand_of(rows=BASE):
    s = Script(rows)
    return GO.Cand(s.lines(), [None] * len(s.rows), dict((LF.id_text(n), nm) for nm, n in s.pos.items())), s


def plan(rows=BASE, roots=ROOTS, tier_only=(), layers=LAYERS):
    cand, s = cand_of(rows)
    P = GO.analyse(cand, roots, list(tier_only), layers, "root-space")
    order, forced = GO.order_rows(P)
    return P, order, forced, s


def sha(path):
    return GO.sha_of(path)


def put(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def get(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


class T0Reads(unittest.TestCase):
    def test_header_and_stdlib(self):
        src = get(GO_PATH)
        self.assertTrue(src.startswith("#!/usr/bin/env python3\n# Awig OS provenance"))
        for banned in ("subprocess.Popen(", "os.system("):
            self.assertNotIn(banned, src)

    def test_the_real_pack_gives_26_root_rules_and_11_by_tier(self):
        pack_path = GO.PACK_DEFAULT
        self.assertEqual(sha(pack_path), GO.PACK_SHA)
        pack = json.loads(get(pack_path))
        root, tier, tier_only = GO.pack_roots(pack)
        self.assertEqual(len(root), 26)          # archi :9556 (3): payload.root true, 26 by command
        self.assertEqual(len(tier), 11)          # the tier field 'constitutional' marks 11 of them
        self.assertEqual(tier_only, [])          # and no row outside them
        self.assertIn("BOOT-INT", root)

    def test_the_ledger_layers_read(self):
        self.assertEqual(sha(GO.LEDGER_DEFAULT), GO.LEDGER_SHA)
        lay = GO.read_ledger_layers(GO.LEDGER_DEFAULT)
        self.assertEqual(lay["W01"], "1")
        self.assertEqual(lay["L01"], "2")
        self.assertEqual(lay["A01"], "2")


class T1TheOrder(unittest.TestCase):
    def test_the_sealing_row_is_first_and_the_cut_holds(self):
        P, order, forced, s = plan()
        self.assertEqual(order[0], P.seal_row)
        self.assertEqual(P.seal_row + 1, 9)
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)
        ranks = [P.rank[k] for k in order]
        first_y = next(i for i, r in enumerate(ranks) if r > GO.Z_MAX)
        self.assertTrue(all(r > GO.Z_MAX for r in ranks[first_y:]))          # every y row after the cut
        self.assertTrue(all(r <= GO.Z_MAX for r in ranks[:first_y]))

    def test_the_steps_run_in_order_in_z(self):
        P, order, forced, s = plan()
        name_of = lambda k: P.cand.heads[k][2]
        at = lambda nm: order.index(s.pos[nm] - 1)
        # step 2 (W01) before step 3 (A01) before step 4 (L01 and the rule's decision) before step 5 (space:root)
        self.assertLess(at("W01"), at("A01"))
        self.assertLess(at("A01"), at("L01"))
        self.assertLess(at("L01"), at("root-space"))
        # the install-time row (note) stands after step 5 and before the cut
        self.assertLess(at("root-space"), at("note"))
        first_y = min(order.index(k) for k in order if P.rank[k] > GO.Z_MAX)
        self.assertLess(at("note"), first_y)

    def test_the_creators_birth_row_stands_second_right_after_the_sealing_row(self):
        P, order, forced, s = plan()
        owner_birth = s.pos["owner"] - 1          # the sealing row's actor is owner; its own birth row is old line 8
        self.assertEqual(P.creator_row, owner_birth)
        self.assertEqual(order[0], P.seal_row)
        self.assertEqual(order[1], owner_birth)          # L6, L24: the creator is defined by the first row
        self.assertEqual(P.rank[owner_birth], 0)
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)
        # plant: the creator's birth row moved off second is red by name
        o2 = [k for k in order if k != owner_birth]
        o2.insert(5, owner_birth)
        ok, probs = GO.check_order(P, o2, forced)
        self.assertFalse(ok)
        self.assertTrue(any("not the creator's birth row" in x for x in probs), probs)

    def test_the_creators_birth_rows_own_words_are_the_e1_class_and_no_other_refusal_appears(self):
        P, order, forced, s = plan()
        newpos = {k: j + 1 for j, k in enumerate(order)}
        reds = [(newpos[P.creator_row], "c2", "owner", "the action CREATE-INFO is created at line 3, after this line")]
        got = GO.classify_refusals(P, order, forced, reds)
        self.assertTrue(got[0][4].startswith("E1 the founder row's words"), got)

    def test_no_creator_row_when_the_sealing_rows_actor_has_no_birth_row(self):
        cand, s = cand_of()
        cand.heads[s.pos[S] - 1][0] = "z.ZZZ"          # an actor id no row births
        P = GO.analyse(cand, ROOTS, [], LAYERS, "root-space")
        order, forced = GO.order_rows(P)
        self.assertIsNone(P.creator_row)
        self.assertEqual(order[0], P.seal_row)

    def test_the_law_rule_clusters_move_into_the_law_and_a_z_name_left_is_a_stop_line(self):
        rows = list(BASE) + [("PC_RUNTIME", "CREATE-INFO", "holdsX", "_", S), ("PC_RUNTIME", "op:CREATE-RELATIONSHIP", "holdsX", "LAW-B:NS", S)]
        P, order, forced, s = plan(rows)
        law_b, rel = s.pos["LAW-B"] - 1, 29 - 1
        self.assertEqual(P.cand.nm(P.cand_ids[law_b]), "LAW-B")
        self.assertIn(P.cand_ids[law_b], P.clusters)          # the draft stood in z, named by a creator's row, so it is a cluster
        self.assertGreater(P.rank[law_b], GO.Z_MAX)          # and now it is the law
        self.assertGreater(P.rank[rel], GO.Z_MAX)          # the row that names it moved with it
        self.assertIn(rel, P.cluster_rows)
        self.assertEqual([k for k, _i in P.forward_names if P.cand.nm(_i) == "LAW-B"], [])
        # LAW-A is named by a row of a ledger term (layer 1): that is the constitution's own row, it stays z and the name is a STOP line
        self.assertEqual(P.rank[s.pos["LAW-A"] - 1] <= GO.Z_MAX, True)
        self.assertIn(P.cand_ids[s.pos["LAW-A"] - 1], P.clusters)
        self.assertTrue(any(P.cand.nm(i) == "LAW-A" for _k, i in P.forward_names), P.forward_names)
        # without the cluster move the draft is pulled into z as before
        cand, _s = cand_of(rows)
        P0 = GO.analyse(cand, ROOTS, [], LAYERS, "root-space", move_clusters=False)
        self.assertLessEqual(P0.rank[law_b], GO.Z_MAX)

    # NOTE[CC4] mtr :9694: a z row's OLD CITE of a law rule is the sealing row's form (L3), never a naming that holds the rule in z
    CITE_ROWS = list(RUN_ROWS) + [("PC_RUNTIME", "draft-rule", "LAW-C", "_", "BOOT-INT"),          # 28 a law rule (y)
                                  ("PC_RUNTIME", "CREATE-INFO", "clo", "_", "LAW-C"),                  # 29 a thing a z row below uses; its OLD CITE is LAW-C (the only place LAW-C is named in z)
                                  ("PC_RUNTIME", "op:CREATE-RELATIONSHIP", "W01", "clo:NS", S),       # 30 a z row (layer 1) that uses clo: clo stays z
                                  ("PC_RUNTIME", "approve-rule", "LAW-C", "_", "BOOT-INT")]            # 31 LAW-C's own decision row

    def test_a_z_rows_old_cite_of_a_law_rule_is_the_sealing_form_not_a_naming(self):
        P, order, forced, s = plan(self.CITE_ROWS)
        law_c, clo, dec = s.pos["LAW-C"] - 1, s.pos["clo"] - 1, 31 - 1
        self.assertGreater(P.rank[law_c], GO.Z_MAX)          # the draft is the law, in y
        self.assertGreater(P.rank[dec], GO.Z_MAX)          # and so is its own decision row
        self.assertLessEqual(P.rank[clo], GO.Z_MAX)          # the z row that cites it stays z: its birth is named by the constitution's rows
        self.assertEqual(P.forward_names, [])          # the old cite is no forward name
        self.assertIn(P.cand_ids[law_c], P.clusters)
        self.assertIn(dec, P.cluster_rows)
        newpos = {k: j for j, k in enumerate(order)}
        self.assertLess(newpos[clo], newpos[law_c])          # z before the cut, the draft after it
        self.assertLess(newpos[law_c], newpos[dec])          # the draft before its decision row (the law's order)

    def test_a_z_row_that_names_a_law_rule_outside_its_cite_still_holds_it_in_z(self):
        # the plant: the same candidate with the z row naming LAW-C in its target, not its cite: a forward name is listed (the check can fail)
        rows = list(self.CITE_ROWS)
        rows[29 - 1] = ("PC_RUNTIME", "CREATE-INFO", "clo", "LAW-C:NS", "LAW-C")
        P, order, forced, s = plan(rows)
        self.assertTrue(any(P.cand.nm(i) == "LAW-C" for _k, i in P.forward_names), P.forward_names)

    def test_a_z_rows_old_cite_of_a_moved_law_rule_is_a_listed_class_and_a_cite_of_another_rule_is_not(self):
        P, order, forced, s = plan(self.CITE_ROWS)
        newpos = {k: j + 1 for j, k in enumerate(order)}
        clo = s.pos["clo"] - 1
        got = GO.classify_refusals(P, order, forced, [(newpos[clo], "c5cite", "clo", "the rule LAW-C is decided only at line 99, after this line")])
        self.assertTrue(got[0][4].startswith("C5CITE-Z-OLD-CITE-LAW-RULE"), got)
        z_row = next(k for k in order if P.rank[k] <= GO.Z_MAX and P.cand.nm(P.cand.heads[k][4]) == "BOOT-INT" and k not in (P.seal_row, P.creator_row) and k not in set(f for f, _ in forced))
        got = GO.classify_refusals(P, order, forced, [(newpos[z_row], "c5cite", "x", "the rule ROOT-A is decided only at line 99, after this line")])
        self.assertEqual(got[0][4], "UNLISTED")          # the class is the moved law rule only, no other z cite is excused

    def test_a_z_row_with_an_old_cite_that_the_checker_reads_as_a_gate_act_is_a_listed_class(self):
        P, order, forced, s = plan()
        newpos = {k: j + 1 for j, k in enumerate(order)}
        k = s.pos["thing-x"] - 1
        z_row = next(k for k in order if P.rank[k] <= GO.Z_MAX and P.cand.nm(P.cand.heads[k][4]) == "BOOT-INT" and k not in (P.seal_row, P.creator_row) and k not in set(f for f, _ in forced))
        got = GO.classify_refusals(P, order, forced, [(newpos[z_row], "c5region", "x", "the act is refused by the regions")])
        self.assertTrue(got[0][4].startswith("C5REGION-Z-OLD-CITE"), got)
        y_row = next(k for k in order if P.rank[k] > GO.Z_MAX)
        got = GO.classify_refusals(P, order, forced, [(newpos[y_row], "c5region", "x", "the act is refused by the regions")])
        self.assertTrue(got[0][4].startswith("C5REGION-LAW-ACT"), got)
        got = GO.classify_refusals(P, order, forced, [(newpos[z_row], "c3", "x", "the object x was created at line 99, after this line")])
        self.assertEqual(got[0][4], "UNLISTED")

    def test_the_seal_is_the_event_store_row(self):
        P, order, forced, s = plan()
        self.assertEqual(P.cand.nm(P.seal_id), S)
        self.assertEqual(P.born[P.seal_id], 8)

    def test_a_z_row_that_cited_a_rule_before_its_decision_now_stands_after_it(self):
        P, order, forced, s = plan()
        newpos = {k: j for j, k in enumerate(order)}
        z1, root_a_decision = s.pos["Z1"] - 1, 17 - 1
        self.assertLess(z1, root_a_decision)          # in the input the cite stands first
        self.assertGreater(newpos[z1], newpos[root_a_decision])          # in the copy it does not

    def test_the_y_rows_keep_their_input_order_and_a_y_cite_of_a_later_rule_is_listed_never_moved(self):
        P, order, forced, s = plan()
        ys = [k for k in order if P.rank[k] > GO.Z_MAX]
        self.assertEqual(ys, sorted(ys))
        y1 = s.pos["Y1"] - 1
        self.assertGreater(P.rank[y1], GO.Z_MAX)
        newpos = {k: j for j, k in enumerate(order)}
        cites, uses = GO.y_lists(P, order)
        self.assertEqual([(c[1], c[2], c[3]) for c in cites], [(s.pos["Y1"], "LAW-B", "decided")])
        self.assertLess(newpos[y1], newpos[24])          # LAW-B's decision row (old 25) stands after, not moved ahead

    def test_the_install_time_rows_keep_their_input_order(self):
        rows = list(BASE) + [("PC_RUNTIME", "CREATE-INFO", "note2", "_", "_"), ("PC_RUNTIME", "CREATE-INFO", "note3", "_", "_")]
        P, order, forced, s = plan(rows)
        inst = [k for k in order if P.rank[k] == 5 and P.seed_rank[k] == 5 and k not in P.pulled]
        self.assertGreaterEqual(len(inst), 3)
        self.assertEqual(inst, sorted(inst))

    def test_the_variant_keeps_the_law_births_after_the_cut_and_lists_the_z_rows_that_name_them(self):
        cand, s = cand_of()
        P = GO.analyse(cand, ROOTS, [], LAYERS, "root-space", law_births_y=True)
        order, forced = GO.order_rows(P)
        law_a, user = s.pos["LAW-A"] - 1, 22 - 1
        self.assertEqual(P.rank[law_a], GO.Y)          # the birth stays in the law
        self.assertIn((user, law_a), P.late)          # the z row that names it is listed
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)
        newpos = {k: j for j, k in enumerate(order)}
        self.assertGreater(newpos[law_a], newpos[user])
        # the default pulls the birth up instead
        P0, _o, _f, _s = plan()
        self.assertLessEqual(P0.rank[law_a], GO.Z_MAX)
        self.assertEqual(P0.late, set())

    def test_a_row_a_z_row_uses_is_pulled_up_and_listed(self):
        P, order, forced, s = plan()
        law_a = s.pos["LAW-A"] - 1
        self.assertEqual(P.seed_rank[law_a], GO.Y)
        self.assertLessEqual(P.rank[law_a], GO.Z_MAX)
        self.assertIn(law_a, P.pulled)
        self.assertEqual(P.pulled[law_a][0], GO.Y)

    def test_the_cycles_are_the_declared_exceptions_and_nothing_else(self):
        P, order, forced, s = plan()
        labels = sorted(GO.exception_label(P, k) for k, _ in forced)
        self.assertEqual([x.split(" ")[0] for x in labels], ["E1", "E5"])
        for k, unmet in forced:
            self.assertTrue(unmet)

    def test_the_constitutional_rules_are_read_from_the_pack_not_placed_by_hand(self):
        P, order, forced, s = plan()
        self.assertEqual(sorted(P.cand.nm(i) for i in P.root_ids), ["BOOT-INT", "ROOT-A"])
        self.assertEqual(P.root_missing, [])
        P2, _o, _f, _s = plan(roots=["BOOT-INT", "ROOT-A", "NOT-IN-THE-CANDIDATE"])
        self.assertEqual(P2.root_missing, ["NOT-IN-THE-CANDIDATE"])

    def test_a_rule_the_tier_field_marks_and_root_does_not_goes_to_step_key(self):
        P, order, forced, s = plan(tier_only=["LAW-B"])
        self.assertTrue(P.tier_rows)
        d = tempfile.mkdtemp()
        try:
            src, out = os.path.join(d, "in"), os.path.join(d, "out")
            s.write(src)
            pack = os.path.join(d, "pack.json")
            put(pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True}},
                                                                                       {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}},
                                                                                       {"action": "CREATE-RULE", "object": "LAW-B", "payload": {"tier": "constitutional"}}]}]}))
            led = os.path.join(d, "ledger.tsv")
            put(led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")
            code, rep = GO.run(src, out, pack, led, say=lambda x: None)
            self.assertTrue(any("tier alone without root: ['LAW-B']" in r for r in rep), rep)
            key = get(os.path.join(out, "STEP-KEY.tsv"))
            self.assertIn("TIER-ONLY", key)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class T1bTheRankOfALedgerThing(unittest.TestCase):
    """AWIG-LG1 part 1, design point (5): the branch that ranks a row citing the sealing row's form reads the ledger layer of the thing by its name. Layer 1 rank 1; layer 2 with an id of the letter A and digits rank 2; any other
    layer 2 rank 3; and now a ledger thing of LAYER 3 rank 3, the rank of the block of layer 2, so that the view and the two terms of the view loop stand with the laws' block and not before it. A name that is no ledger id is ranked as before."""
    NEW = [("PC_RUNTIME", "CREATE-INFO", "R05", "_", S),                 # a ledger thing of layer 3 (the view)
           ("PC_RUNTIME", "CREATE-INFO", "T-B-028", "_", S),             # layer 3 (a view's stamp)
           ("PC_RUNTIME", "CREATE-INFO", "T-B-029", "_", S),             # layer 3 (required stamps)
           ("PC_RUNTIME", "CREATE-INFO", "R02", "_", S),                 # a layer-2 thing whose id is not the letter A and digits
           ("PC_RUNTIME", "CREATE-INFO", "plain-thing", "_", S)]         # a name that is no ledger id
    ROWS = BASE + NEW
    LAYS = dict(LAYERS, **{"R05": "3", "T-B-028": "3", "T-B-029": "3", "R02": "2"})

    def ranked(self):
        P, order, forced, s = plan(self.ROWS, layers=self.LAYS)
        return P, order, forced, s

    def test_a_ledger_thing_of_layer_3_takes_rank_3_the_rank_of_the_block_of_layer_2(self):
        P, order, forced, s = self.ranked()
        for nm in ("R05", "T-B-028", "T-B-029"):
            k = s.pos[nm] - 1
            self.assertEqual(P.rank[k], 3, nm)
            self.assertIn("layer 3", P.how[k], nm)

    def test_the_other_branches_keep_their_ranks(self):
        P, order, forced, s = self.ranked()
        self.assertEqual(P.rank[s.pos["W01"] - 1], 1)                          # layer 1
        self.assertEqual(P.rank[s.pos["A01"] - 1], 2)                          # layer 2 with an id of the letter A and digits
        self.assertEqual(P.rank[s.pos["L01"] - 1], 3)                          # layer 2, other
        self.assertEqual(P.rank[s.pos["R02"] - 1], 3)                          # layer 2, an R id
        self.assertEqual(P.rank[s.pos["plain-thing"] - 1], 2)                  # no ledger id: the last branch, as before
        self.assertIn("not a layer-1 term", P.how[s.pos["plain-thing"] - 1])

    def test_the_layer_3_things_stand_in_the_block_of_layer_2_after_the_actor_distinction_and_the_order_is_green(self):
        P, order, forced, s = self.ranked()
        at = lambda nm: order.index(s.pos[nm] - 1)
        self.assertLess(at("A01"), at("R05"))
        self.assertLess(at("A01"), at("T-B-028"))
        self.assertLess(at("R05"), at("root-space"))                           # the block of layer 2 is step 4, before the mother space (step 5)
        self.assertLess(at("T-B-029"), at("root-space"))
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)

    def test_with_no_layer_cell_a_name_is_ranked_as_before_whatever_its_letters(self):
        P, order, forced, s = plan(self.ROWS, layers=LAYERS)                   # the ledger layers of the base cases: R05 and T-B-028 have no cell
        for nm in ("R05", "T-B-028", "T-B-029", "R02"):
            self.assertEqual(P.rank[s.pos[nm] - 1], 2, nm)


class T2TheMap(unittest.TestCase):
    def test_one_injective_map_and_a_birth_id_is_its_position(self):
        P, order, forced, s = plan()
        newpos, idmap = GO.make_map(P, order)
        self.assertEqual(len(set(idmap.values())), len(idmap))
        lines, named = GO.build_copy(P.cand, order, idmap)
        ok, probs = GO.check_births(lines)
        self.assertTrue(ok, probs)
        ok, probs = GO.check_same_rows(P.cand, order, idmap, lines, named)
        self.assertTrue(ok, probs)

    def test_nothing_but_the_ids_changes(self):
        P, order, forced, s = plan()
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        for j, k in enumerate(order):
            got, want = lines[j].rstrip("\n").split(" "), P.cand.heads[k]
            self.assertEqual(got[5:], want[5:])          # the three times byte for byte
            self.assertEqual(len(got), len(want))
        names_in = sorted(P.cand.names.values())
        self.assertEqual(sorted(nm for _i, nm in named), names_in)

    def test_the_payload_slot_and_the_tab_stay_with_their_row(self):
        cand, s = cand_of()
        slots = [None] * cand.n
        slots[11] = "sha256:" + "ab" * 32
        cand2 = GO.Cand(cand.heads, slots, cand.names)
        P = GO.analyse(cand2, ROOTS, [], LAYERS, "root-space")
        order, forced = GO.order_rows(P)
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(cand2, order, idmap)
        j = order.index(11)
        self.assertTrue(lines[j].rstrip("\n").endswith("\tsha256:" + "ab" * 32))
        self.assertEqual(sum(1 for ln in lines if "\t" in ln), 1)

    def test_plant_2_one_reference_left_unremapped_is_red(self):
        P, order, forced, s = plan()
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        bad = list(lines)
        inv = dict((n, o) for o, n in idmap.items())
        j = next(j for j, ln in enumerate(bad) if inv[ln.split(" ")[2]] != ln.split(" ")[2])          # a row whose object the map renumbered
        row = bad[j].rstrip("\n").split(" ")
        row[2] = inv[row[2]]          # the OLD id put back
        bad[j] = " ".join(row) + "\n"
        ok, probs = GO.check_same_rows(P.cand, order, idmap, bad, named)
        self.assertFalse(ok)
        self.assertIn("new line %d" % (j + 1), probs[0])

    def test_plant_2_in_the_tools_own_plants(self):
        P, order, forced, s = plan(DEC_ROWS)
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        res = GO.plants(P, order, forced, idmap, lines, named)
        self.assertEqual(len(res), 4)          # NOTE[CC4] mtr :9724 (2): plant 4 added (a decision row moved before its rule's region rows)
        for name, red, how in res:
            self.assertTrue(red, "%s was not refused: %s" % (name, how))

    def test_plant_1_a_z_row_moved_after_a_row_that_cites_it_is_red_by_name(self):
        P, order, forced, s = plan()
        newpos = {k: j for j, k in enumerate(order)}
        # ROOT-A's decision row moved after Z1, which cites ROOT-A
        z1, dec = s.pos["Z1"] - 1, 17 - 1
        o2 = [k for k in order if k != dec]
        o2.insert(o2.index(z1) + 1, dec)
        ok, probs = GO.check_order(P, o2, forced)
        self.assertFalse(ok)
        self.assertTrue(any("old line %d" % (z1 + 1) in x and "old line %d" % (dec + 1) in x for x in probs), probs)

    def test_plant_3_the_cut_moved_before_a_z_row_is_red_by_name(self):
        P, order, forced, s = plan()
        ys = [k for k in order if P.rank[k] > GO.Z_MAX]
        o3 = list(order)
        o3.remove(ys[0])
        o3.insert(3, ys[0])
        ok, probs = GO.check_order(P, o3, forced)
        self.assertFalse(ok)
        self.assertTrue(any("stands after the first y row" in x for x in probs), probs)

    def test_the_seal_not_first_is_red(self):
        P, order, forced, s = plan()
        o4 = list(order)
        o4[0], o4[1] = o4[1], o4[0]
        ok, probs = GO.check_order(P, o4, forced)
        self.assertFalse(ok)
        self.assertIn("not the sealing row", probs[0])

    def test_y_rows_in_a_different_order_are_red(self):
        P, order, forced, s = plan()
        ys = [k for k in order if P.rank[k] > GO.Z_MAX]
        i, j = order.index(ys[0]), order.index(ys[1])
        o5 = list(order)
        o5[i], o5[j] = o5[j], o5[i]
        ok, probs = GO.check_order(P, o5, forced)
        self.assertFalse(ok)
        self.assertTrue(any("input order" in x for x in probs), probs)

    def test_a_wrong_birth_id_is_red(self):
        P, order, forced, s = plan()
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        bad = list(lines)
        row = bad[3].split(" ")
        row[2] = LF.id_text(LF.parse_id(row[2]) + 1)
        bad[3] = " ".join(row)
        ok, probs = GO.check_births(bad)
        self.assertFalse(ok)


class T3TheRun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.src = os.path.join(self.d, "in")
        Script(RUN_ROWS + DEC_EXTRA).write(self.src)          # NOTE[CC4] mtr :9724 (2): the whole-run candidate holds ROOT-A's scope rows after its decision row (plant 4 needs a rule with region rows)
        self.pack = os.path.join(self.d, "pack.json")
        put(self.pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True, "tier": "constitutional"}},
                                                                                   {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}}]}]}))
        self.led = os.path.join(self.d, "ledger.tsv")
        put(self.led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")

    def tearDown(self):
        shutil.rmtree(self.d, ignore_errors=True)

    def run_it(self, out, **kw):
        return GO.run(self.src, os.path.join(self.d, out), self.pack, self.led, say=lambda x: None, **kw)

    def test_the_run_is_green_and_writes_its_files(self):
        code, rep = self.run_it("o1", rowcheck=True, do_plants=True)
        self.assertEqual(code, 0, "\n".join(rep))
        for f in ("candidate-founding.lines", "candidate-names.tsv", "ORDER.txt", "MAP.tsv", "STEP-KEY.tsv", "STEP-COUNTS.tsv", "PULLED.tsv", "FORCED.tsv", "Y-CITES-LATER.tsv", "BOOTSTRAP-AFTER-SEAL.tsv",
                  "COUNT.txt", "CHECKS.txt", "INPUTS.txt", "REFUSALS-CLASSED.tsv"):
            self.assertTrue(os.path.exists(os.path.join(self.d, "o1", f)), f)
        self.assertTrue(os.path.isdir(os.path.join(self.d, "o1", "blobs")))
        checks = get(os.path.join(self.d, "o1", "CHECKS.txt"))
        for plant in ("PLANT 1 the z row", "PLANT 2 one reference", "PLANT 3 the first y row", "PLANT 4 the decision row of ROOT-A"):
            self.assertIn(plant, checks)
        self.assertEqual(checks.count("RED as it must be"), 5)          # the four plants and plant 1 again, judged by the row checker itself
        self.assertIn("PLANT 1 by the row checker", checks)
        self.assertFalse(os.path.exists(os.path.join(self.d, "o1", "plant1-copy")))

    def test_two_runs_are_byte_equal_and_the_input_is_unchanged(self):
        before = (sha(os.path.join(self.src, "candidate-founding.lines")), sha(os.path.join(self.src, "candidate-names.tsv")))
        pack_before = sha(self.pack)
        self.run_it("o1", rowcheck=True)
        self.run_it("o2", rowcheck=True)
        for f in ("candidate-founding.lines", "candidate-names.tsv", "ORDER.txt", "MAP.tsv", "STEP-KEY.tsv", "FORCED.tsv", "PULLED.tsv", "Y-CITES-LATER.tsv", "REFUSALS-CLASSED.tsv", "COUNT.txt"):
            self.assertEqual(sha(os.path.join(self.d, "o1", f)), sha(os.path.join(self.d, "o2", f)), f)
        after = (sha(os.path.join(self.src, "candidate-founding.lines")), sha(os.path.join(self.src, "candidate-names.tsv")))
        self.assertEqual(before, after)
        self.assertEqual(pack_before, sha(self.pack))

    def test_the_checker_over_the_copy_refuses_no_z_row_cited_or_used_before_its_row(self):
        code, rep = self.run_it("o1", rowcheck=True)
        self.assertEqual(code, 0, "\n".join(rep))
        classed = get(os.path.join(self.d, "o1", "REFUSALS-CLASSED.tsv")).split("\n")[1:]
        classes = sorted(set(c.split("\t")[4].split(" ")[0] for c in classed if c))
        self.assertNotIn("UNLISTED", classes)
        # the sealing row's own words, the two forced cycles, the bootstrap rows after the seal and the y row's cite are the whole of it
        self.assertEqual(set(classes) - {"E1", "BOOTSTRAP-AFTER-SEAL", "FORCED", "Y-CITES-LATER"}, set())

    def test_the_input_checker_refuses_what_the_copy_clears(self):
        rc, reds, _out = GO.run_rowcheck(self.src)          # the input as the driver wrote it
        order_reds = [r for r in reds if "after this line" in r[3]]
        self.assertTrue(any("ROOT-A" in r[3] for r in order_reds), order_reds)
        code, rep = self.run_it("o1", rowcheck=True)
        rc2, reds2, _o = GO.run_rowcheck(os.path.join(self.d, "o1"))
        self.assertFalse(any("ROOT-A" in r[3] for r in reds2), reds2)

    def test_an_unlisted_refusal_is_red(self):
        P, order, forced, s = plan()
        reds = [(5, "c3", "x", "the object x was created at line 99, after this line")]
        got = GO.classify_refusals(P, order, forced, reds)
        self.assertEqual(got[0][4], "UNLISTED")

    def test_no_sealing_row_cannot_run(self):
        rows = [r for r in RUN_ROWS if r[2] != S]
        rows = [r if r[4] != S else (r[0], r[1], r[2], r[3], "BOOT-INT") for r in rows]
        d = os.path.join(self.d, "noseal")
        Script(rows).write(d)
        code, rep = GO.run(d, os.path.join(self.d, "o9"), self.pack, self.led, say=lambda x: None)
        self.assertEqual(code, 2)
        self.assertTrue(any("sealing row cannot be read" in r for r in rep), rep)

    def test_an_id_with_no_birth_row_cannot_run(self):
        s = Script(RUN_ROWS)
        lines = s.lines()
        lines[4][0] = "z.YYY"          # an actor id that no row has as its object: it has no birth row
        d = os.path.join(self.d, "unborn")
        os.makedirs(os.path.join(d, "blobs"))
        with open(os.path.join(d, "candidate-founding.lines"), "w") as fh:
            for p in lines:
                fh.write(" ".join(p) + "\n")
        with open(os.path.join(d, "candidate-names.tsv"), "w") as fh:
            for nm, n in sorted(s.pos.items(), key=lambda kv: kv[1]):
                fh.write("%s\t%s\n" % (LF.id_text(n), nm))
            fh.write("z.QQQ\tghost\n")
        code, rep = GO.run(d, os.path.join(self.d, "o8"), self.pack, self.led, say=lambda x: None)
        self.assertEqual(code, 2)
        self.assertTrue(any("no birth row" in r for r in rep), rep)

    def test_main_refuses_the_input_folder_as_output_and_bad_arguments(self):
        self.assertEqual(GO.main([self.src, "--out", self.src]), 3)
        self.assertEqual(GO.main([self.src]), 3)
        self.assertEqual(GO.main([self.src, "--out", os.path.join(self.d, "x"), "--bogus"]), 3)

    def test_main_runs_with_the_asserted_defaults_refused_when_the_pack_differs(self):
        # a path equal to the default pack is hash-asserted; a pack of another path is read without the assertion (the crafted files above)
        code, rep = GO.run(self.src, os.path.join(self.d, "o7"), os.path.join(self.d, "missing.json"), self.led, say=lambda x: None)
        self.assertEqual(code, 2)

    def test_a_fallback_above_a_tenth_of_the_z_rows_stops(self):
        # rows that cite a rule and have no user and no family: the install fallback is z; a candidate of mostly such rows is STOP (b)
        rows = list(RUN_ROWS) + [("PC_RUNTIME", "CREATE-INFO", "orphan%d" % i, "_", "BOOT-INT") for i in range(40)]
        d = os.path.join(self.d, "many")
        Script(rows).write(d)
        code, rep = GO.run(d, os.path.join(self.d, "o6"), self.pack, self.led, say=lambda x: None)
        self.assertEqual(code, 1)
        self.assertTrue(any("STOP (b)" in r for r in rep), rep)


class T4TheDecisionRows(unittest.TestCase):
    """NOTE[CC4] mtr :9724 (2), L3, L10: a rule's last decision row follows every region row of its own; a rule with none is unchanged; a re-decision after a narrowing is no fault."""

    def setUp(self):
        self.P, self.order, self.forced, self.s = plan(DEC_ROWS)
        self.newpos = {k: j for j, k in enumerate(self.order)}

    def test_a_z_rules_decision_row_follows_its_scope_outcome_and_cite_rows(self):
        dec = 17 - 1
        self.assertIn(dec, self.P.dec_moved)
        self.assertTrue(all(x > dec for x in (31 - 1, 32 - 1, 33 - 1)))          # in the input they stand after
        for x in (31 - 1, 32 - 1, 33 - 1):
            self.assertLess(self.newpos[x], self.newpos[dec])
        self.assertEqual([self.s.pos["ROOT-A"]], [15])          # the rule's draft row is still its birth
        self.assertLess(self.newpos[15 - 1], self.newpos[dec])

    def test_the_declared_exceptions_stay_the_forced_list(self):
        self.assertEqual(sorted(GO.exception_label(self.P, k)[:2] for k, _ in self.forced), ["E1", "E5"])

    def test_a_y_rules_decision_row_is_placed_right_after_its_last_region_row_and_no_other_y_row_moves(self):
        dec, reg = 35 - 1, 36 - 1
        self.assertIn(dec, self.P.dec_moved)
        self.assertGreater(self.P.rank[dec], GO.Z_MAX)
        self.assertEqual(self.newpos[dec], self.newpos[reg] + 1)
        ys = [k for k in self.order if self.P.rank[k] > GO.Z_MAX and k not in self.P.dec_moved]
        self.assertEqual(ys, sorted(ys))

    def test_a_re_decision_after_a_narrowing_is_no_fault(self):
        self.assertNotIn(39 - 1, self.P.dec_moved)
        self.assertNotIn(41 - 1, self.P.dec_moved)
        self.assertEqual([self.newpos[k] for k in (37 - 1, 38 - 1, 39 - 1, 40 - 1, 41 - 1)], sorted(self.newpos[k] for k in (37 - 1, 38 - 1, 39 - 1, 40 - 1, 41 - 1)))

    def test_a_law_with_no_region_row_is_unchanged(self):
        for row in (25, 26):          # LAW-B and LAW-A: decided, no scope row
            self.assertNotIn(row - 1, self.P.dec_moved)
            self.assertNotIn(row - 1, self.P.dec_needs)

    def test_the_check_is_green_on_the_copy_and_counts_the_decided_rules(self):
        newpos, idmap = GO.make_map(self.P, self.order)
        lines, named = GO.build_copy(self.P.cand, self.order, idmap)
        ok, probs, n = GO.check_decisions(lines, named)
        self.assertTrue(ok, probs)
        self.assertEqual(n, 6)          # BOOT-INT, ROOT-A, LAW-B, LAW-A, LAW-D, LAW-E

    def test_the_check_is_red_by_rule_name_on_the_input_order(self):
        ident = list(range(self.P.cand.n))
        newpos, idmap = GO.make_map(self.P, ident)
        lines, named = GO.build_copy(self.P.cand, ident, idmap)
        ok, probs, n = GO.check_decisions(lines, named)
        self.assertFalse(ok)
        self.assertEqual(sorted(x.split(":")[0] for x in probs), ["the rule LAW-D", "the rule ROOT-A"])

    def test_plant_4_one_decision_row_moved_before_its_region_rows_is_red_by_name(self):
        newpos, idmap = GO.make_map(self.P, self.order)
        lines, named = GO.build_copy(self.P.cand, self.order, idmap)
        res = GO.plants(self.P, self.order, self.forced, idmap, lines, named)
        name, red, how = res[3]
        self.assertTrue(red, how)
        self.assertIn("PLANT 4", name)
        self.assertTrue(how.startswith("the rule "), how)

    def test_plant_4_a_check_that_cannot_fail_is_named(self):
        P, order, forced, s = plan()          # BASE: no decided rule has a region row
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        name, red, how = GO.plants(P, order, forced, idmap, lines, named)[3]
        self.assertFalse(red)

    def test_the_run_writes_the_moved_rows_and_a_y_row_left_unmoved_would_be_red(self):
        d = tempfile.mkdtemp()
        try:
            Script(RUN_ROWS + DEC_EXTRA).write(os.path.join(d, "in"))
            pack = os.path.join(d, "pack.json")
            put(pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True, "tier": "constitutional"}},
                                                                                       {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}}]}]}))
            led = os.path.join(d, "ledger.tsv")
            put(led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")
            code, rep = GO.run(os.path.join(d, "in"), os.path.join(d, "o"), pack, led, say=lambda x: None)
            self.assertTrue(any(r.startswith("(vi) THE DECISION ROWS yes") for r in rep), rep)
            moved = get(os.path.join(d, "o", "DECISIONS-MOVED.tsv")).split("\n")
            self.assertEqual(moved[1].split("\t")[0], "ROOT-A")
        finally:
            shutil.rmtree(d, ignore_errors=True)


class T5TheJudgeOfAPlantedCopy(unittest.TestCase):
    """AWIG-RH1 (mtr :9891): the row checker judges the first planted copy by the cell newly refused, whatever the check. A planted copy is REFUSED when at least one cell of any of its checks is refused at a row where
    the same cell of the unplanted copy is not; a row is known by its old index, because the two copies number their lines by their own order."""

    def test_a_cell_refused_in_the_planted_copy_and_not_in_the_unplanted_one_counts(self):
        base_order, plant_order = [0, 1, 2, 3], [0, 2, 1, 3]
        base_reds = [(3, "c5cite", "X", "refused here already")]
        plant_reds = [(2, "c5cite", "X", "refused here already"), (3, "c3", "Y", "needs an earlier row")]          # line 2 of the planted copy is old row 2, line 3 is old row 1
        got = GO.newly_refused(plant_reds, plant_order, base_reds, base_order)
        self.assertEqual(got, [(3, "c3", "Y", "needs an earlier row")])

    def test_a_cell_refused_only_where_the_unplanted_copy_is_already_refused_does_not_count(self):
        base_order, plant_order = [5, 6, 7], [6, 5, 7]
        base_reds = [(1, "c5cite", "A", "r"), (3, "c2", "B", "r")]
        plant_reds = [(2, "c5cite", "A", "r2"), (3, "c2", "B", "r3")]          # the same old rows 5 and 7 under the planted copy's own line numbers
        self.assertEqual(GO.newly_refused(plant_reds, plant_order, base_reds, base_order), [])

    def test_the_same_row_refused_by_another_check_counts(self):
        got = GO.newly_refused([(1, "c3", "A", "r")], [5, 6], [(1, "c5cite", "A", "r")], [5, 6])
        self.assertEqual(len(got), 1)

    def run_rows(self, rows):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, True)
        src = os.path.join(d, "in")
        Script(rows).write(src)
        pack = os.path.join(d, "pack.json")
        put(pack, json.dumps({"mother_space": "root-space", "steps": [{"records": [{"action": "CREATE-RULE", "object": "BOOT-INT", "payload": {"root": True, "tier": "constitutional"}},
                                                                               {"action": "CREATE-RULE", "object": "ROOT-A", "payload": {"root": True}}]}]}))
        led = os.path.join(d, "ledger.tsv")
        put(led, "id\tterm\tlayer\nW01\tx\t1\nA01\tx\t2\nL01\tx\t2\n")
        return GO.run(src, os.path.join(d, "o"), pack, led, say=lambda x: None, rowcheck=True, do_plants=True)

    def test_with_a_decision_row_cited_by_a_creator_row_the_line_is_the_one_it_always_was(self):
        code, rep = self.run_rows(RUN_ROWS + DEC_EXTRA)
        self.assertEqual(code, 0, "\n".join(rep))
        line = [x for x in rep if x.startswith("PLANT 1 by the row checker")][0]
        self.assertRegex(line, r"^PLANT 1 by the row checker: the copy with old line \d+ after old line \d+: RED as it must be, new line \d+ c5cite: the rule [A-Z-]+ is decided only at line \d+, after this line$")

    def test_with_no_decision_row_a_creator_row_cites_the_plant_is_the_birth_row_and_the_checker_refuses_it_by_another_check(self):
        rows = [r for r in RUN_ROWS + DEC_EXTRA if not (r[1] == "approve-rule" and r[2] in ("BOOT-INT", "ROOT-A"))]
        code, rep = self.run_rows(rows)
        line = [x for x in rep if x.startswith("PLANT 1 by the row checker")][0]
        self.assertIn("(the creator's birth row moved after a row that needs it", line)
        self.assertRegex(line, r"RED as it must be, new line \d+ c[0-9a-z]+: ")
        self.assertNotIn("c5cite", line.split("RED as it must be")[1].split(":")[0])
        self.assertNotIn("NOT REFUSED", line)

    def test_a_planted_copy_the_checker_refuses_nowhere_new_is_not_refused_and_the_run_is_red(self):
        keep = GO.run_rowcheck
        def stub(out_dir):
            return (0, [], "") if os.path.basename(out_dir.rstrip("/")) == "plant1-copy" else keep(out_dir)
        GO.run_rowcheck = stub
        try:
            code, rep = self.run_rows(RUN_ROWS + DEC_EXTRA)
        finally:
            GO.run_rowcheck = keep
        self.assertEqual(code, 1)
        self.assertIn("NOT REFUSED by the checker: the check cannot fail", [x for x in rep if x.startswith("PLANT 1 by the row checker")][0])



class TF1A2TheReadersTakeBothFamilies(unittest.TestCase):
    """AWIG-TF1 part A2: the genesis order reads an id of the families z. and t. (the written form's one definition); a stranger family is no id."""

    def test_the_id_reader_finds_a_t_id_as_it_finds_a_z_id(self):
        self.assertEqual(GO.ID_RE.findall("z.5 a t.7 b;t.Q"), ["z.5", "t.7", "t.Q"])
        self.assertIsNotNone(GO.ID_RE.fullmatch("t.5"))

    def test_a_stranger_family_is_no_id(self):
        self.assertEqual(GO.ID_RE.findall("q.5 y.3 a.z.5"), [])
        self.assertIsNone(GO.ID_RE.fullmatch("q.5"))

    def test_the_birth_check_reads_a_t_id_by_its_position_and_not_a_stranger(self):
        ok = ["a b alpha _", "a b beta _", "a b t.3 _"]
        self.assertEqual(GO.check_births(ok)[0], True)
        bad = ["a b alpha _", "a b beta _", "a b t.9 _"]
        ok2, problems = GO.check_births(bad)
        self.assertFalse(ok2)
        self.assertIn("the birth of t.9 says position 9", problems[0])
        self.assertEqual(GO.check_births(["a b alpha _", "a b beta _", "a b q.9 _"])[0], True)


class TF1B1TheMapKeepsTheFamilyOfAnId(unittest.TestCase):
    """AWIG-TF1 part B1: the map of step 3 writes each new id in the family of the old id, its number the position of its birth row in the whole new order."""

    TNAMES = ("thing-x", "Z1", "note")

    def t_plan(self):
        s = Script(BASE)
        swap = dict((LF.id_text(s.pos[n]), "t." + LF.id_text(s.pos[n])[2:]) for n in self.TNAMES)
        lines = [[GO.ID_RE.sub(lambda m: swap.get(m.group(0), m.group(0)), x) for x in p] for p in s.lines()]
        names = dict((swap.get(LF.id_text(n), LF.id_text(n)), nm) for nm, n in s.pos.items())
        cand = GO.Cand(lines, [None] * len(s.rows), names)
        P = GO.analyse(cand, ROOTS, [], LAYERS, "root-space")
        order, forced = GO.order_rows(P)
        return P, order, swap

    def test_a_t_id_comes_out_t_at_its_new_position_and_a_z_id_stays_z(self):
        P, order, swap = self.t_plan()
        newpos, idmap = GO.make_map(P, order)
        moved = 0
        for old, b in P.born.items():
            fam = old[:2]
            self.assertEqual(idmap[old], fam + LF.id_text(newpos[b])[2:], old)
            moved += (fam == "t." and newpos[b] != b + 1)
        self.assertEqual(sorted(i for i in idmap if i.startswith("t.")), sorted(swap.values()))
        self.assertTrue(moved, "no t id changed its number: the case would not show a renumbering")
        self.assertEqual(len(set(idmap.values())), len(idmap))

    def test_the_copy_with_a_t_id_passes_the_birth_and_same_rows_checks(self):
        P, order, swap = self.t_plan()
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        ok, probs = GO.check_births(lines)
        self.assertTrue(ok, probs)
        ok, probs = GO.check_same_rows(P.cand, order, idmap, lines, named)
        self.assertTrue(ok, probs)
        self.assertTrue(any(" t." in " " + ln.split("\t")[0] for ln in lines))


class TFR1BTheKindLinkStandsWithItsBirth(unittest.TestCase):
    """AWIG-FR1 part 1B: the kind link of a thing whose birth stands before the cut takes its birth's rank and stands before the cut (rank only, in the closure); the kind classes are read from the
    rows (the objects of the rows whose target is the class named for kinds), never typed; a link of a thing born after the cut stays after it; a link into a class that is no kind class stays."""

    KIND_ROWS = [
        ("PC_RUNTIME", "CREATE-OP", "LINK", "_", "_"),                          # 28 the relationship act (named op:CREATE-RELATIONSHIP in the names table)
        ("PC_RUNTIME", "CREATE-INFO", "KMARK", "_", "_"),                       # 29 the class named for kinds (named class:kind in the names table); born in z (install-time) as the frame's classes are, so the member line below can stand with it (FR1 part 1F)
        ("PC_RUNTIME", "CREATE-INFO", "KOP", "_", "BOOT-INT"),                  # 30 a kind class (named class:operation)
        ("PC_RUNTIME", "LINK", "KOP", "KMARK:NS", "BOOT-INT"),                  # 31 its member line into the class named for kinds: the line that makes it a kind class
        ("PC_RUNTIME", "CREATE-OP", "OPZ", "_", "BOOT-INT"),                    # 32 an operation (law act: seed y) that a z row below uses: its birth is pulled into z
        ("PC_RUNTIME", "LINK", "OPZ", "KOP:NS", "BOOT-INT"),                    # 33 ITS KIND LINK, after its birth
        ("PC_RUNTIME", "LINK", "OPZ", "W01:NS", "BOOT-INT"),                    # 34 a link of the same thing into a class that is no kind class: stays
        ("PC_RUNTIME", "CREATE-OP", "OPY", "_", "BOOT-INT"),                    # 35 an operation no z row uses: born after the cut
        ("PC_RUNTIME", "LINK", "OPY", "KOP:NS", "BOOT-INT"),                    # 36 its kind link: stays after the cut, in its own write
        ("PC_RUNTIME", "LINK", "W01", "OPZ:NS", S),                             # 37 a z row (layer 1, rank 1) that uses OPZ
    ]
    RENAME = {"LINK": "op:CREATE-RELATIONSHIP", "KMARK": "class:kind", "KOP": "class:operation"}

    def plan_k(self, rows, rename=None):
        s = Script(rows)
        names = dict((LF.id_text(n), nm) for nm, n in s.pos.items())
        for old, new in (self.RENAME if rename is None else rename).items():
            if old in s.pos:
                names[LF.id_text(s.pos[old])] = new
        cand = GO.Cand(s.lines(), [None] * len(s.rows), names)
        P = GO.analyse(cand, ROOTS, [], LAYERS, "root-space")
        order, forced = GO.order_rows(P)
        return P, order, forced, s

    def test_the_kind_link_of_a_thing_pulled_into_z_takes_its_births_rank_and_stands_before_the_cut(self):
        P, order, forced, s = self.plan_k(BASE + self.KIND_ROWS)
        birth, link = s.pos["OPZ"] - 1, 32          # the link is row 33 (index 32)
        self.assertEqual(P.seed_rank[birth], GO.Y)
        self.assertLessEqual(P.rank[birth], GO.Z_MAX)
        self.assertEqual(P.seed_rank[link], GO.Y)
        self.assertEqual(P.rank[link], P.rank[birth])
        self.assertIn(link, P.pulled)
        self.assertEqual(P.pulled[link][0], GO.Y)
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)
        self.assertLess(order.index(birth), order.index(link))
        cut = next(i for i, k in enumerate(order) if P.rank[k] > GO.Z_MAX)
        self.assertLess(order.index(link), cut)

    def test_a_link_into_a_class_that_is_no_kind_class_follows_its_founders_thing_and_a_link_of_a_thing_born_after_the_cut_stays_after_it(self):
        P, order, forced, s = self.plan_k(BASE + self.KIND_ROWS)
        self.assertEqual(P.rank[33], P.rank[s.pos["OPZ"] - 1])          # row 34: OPZ into W01, a row of a founder's thing (FR1 part 1F): it takes its thing's birth rank
        self.assertLessEqual(P.rank[33], GO.Z_MAX)
        self.assertEqual(P.rank[s.pos["OPY"] - 1], GO.Y)
        self.assertEqual(P.rank[35], GO.Y)          # row 36: the kind link of OPY, a thing born after the cut

    def test_the_kind_classes_are_read_from_the_rows_not_typed(self):
        without_member = [r for n, r in enumerate(BASE + self.KIND_ROWS, 1) if n != 31]
        with self.assertRaises(GO.Refused) as cm:
            self.plan_k(without_member)
        self.assertIn("THE GUARD", str(cm.exception), "with no member line into the class named for kinds, the class is no kind class: the link is no kind link, it is a founder's row that needs KOP's birth, a y row: the guard stops (FR1 part 1F)")
        with self.assertRaises(GO.Refused) as cm2:
            self.plan_k(BASE + self.KIND_ROWS, rename={"LINK": "op:CREATE-RELATIONSHIP", "KOP": "class:operation"})
        self.assertIn("THE GUARD", str(cm2.exception), "with no class named for kinds in the copy there is no kind class: the same stop")
        P, order, forced, s = self.plan_k(BASE + self.KIND_ROWS)
        self.assertLessEqual(P.rank[s.pos["KOP"] - 1], GO.Z_MAX, "with the member line the class is a kind class and its birth is pulled with the kind link")

    def test_the_closure_pulls_the_needs_of_the_moved_link_and_the_run_of_the_order_is_green(self):
        P, order, forced, s = self.plan_k(BASE + self.KIND_ROWS)
        kop = s.pos["KOP"] - 1
        self.assertLessEqual(P.rank[32], GO.Z_MAX)
        self.assertLessEqual(P.rank[kop], P.rank[32])
        self.assertLess(order.index(kop), order.index(32))
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)


class TFR1FTheFoundersRowsStandWithTheirThing(unittest.TestCase):
    """AWIG-FR1 part 1F (T10 write (i), archi :10570): a row of a y rank that is no act row (a link or value row of the relationship act, a holds row) and whose object is a FOUNDER's THING (its birth row stands in z on the final ranks
    and no row of a y rank is a creating act on it) takes its thing's birth rank, rank only, until no row moves. The founder's thing is read from the rows, never typed. A creating act, a row that is its object's own birth, a row of a thing born
    after the cut and a row of a law cluster stay. A need of a lifted row that is a y row and no founder's row stops the build (the guard)."""

    EXTRA = [
        ("PC_RUNTIME", "CREATE-OP", "holds", "_", "_"),                         # 38 the member act (z by its cite: the install-time block)
        ("PC_RUNTIME", "CREATE-OP", "GRANT", "_", "_"),                         # 39 an act that is no creating act and no row of a link or member
        ("PC_RUNTIME", "CREATE-INFO", "RGN-Q", "_", "_"),                       # 40 a set (z)
        ("PC_RUNTIME", "CREATE-INFO", "alice", "_", "_"),                       # 41 another actor (z)
        ("PC_RUNTIME", "CREATE-OP", "T2", "_", "_"),                            # 42 a thing born before the cut, on which a y creating act stands (row 46)
        ("PC_RUNTIME", "holds", "OPZ", "RGN-Q", "BOOT-INT"),                    # 43 a holds row of the founder's thing OPZ
        ("PC_RUNTIME", "LINK", "OPZ", "RGN-Q:NS", "BOOT-INT"),  # 44 a value or link row of OPZ
        ("owner", "GRANT", "OPZ", "_", "BOOT-INT"),                             # 45 an act row on OPZ: never moves
        ("owner", "CREATE-OP", "T2", "_", "BOOT-INT"),                          # 46 a creating act of a y rank on T2: T2 is no founder's thing
        ("PC_RUNTIME", "LINK", "T2", "W01:NS", "BOOT-INT"),   # 47 a link of T2: stays
        ("PC_RUNTIME", "LINK", "OPY", "W01:NS", "BOOT-INT"),  # 48 a link of OPY, a thing born after the cut: stays
        ("alice", "LINK", "OPZ", "W01:NS", "BOOT-INT"),       # 49 the row of another actor on a founder's thing (plant 6): moves with its object
        ("PC_RUNTIME", "LINK", "OPZ", "W01:NS", "BOOT-INT"),  # 50 equal in act, object and target to row 34 (plant 4): both kept, none written twice
    ]

    def plan_f(self, rows):
        return TFR1BTheKindLinkStandsWithItsBirth("test_the_kind_classes_are_read_from_the_rows_not_typed").plan_k(rows)

    def test_a_link_a_value_row_and_a_holds_row_of_a_founders_thing_take_its_birth_rank(self):
        P, order, forced, s = self.plan_f(BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA)
        birth = s.pos["OPZ"] - 1
        self.assertLessEqual(P.rank[birth], GO.Z_MAX)
        for row in (34, 43, 44, 49, 50):
            k = row - 1
            self.assertEqual(P.seed_rank[k], GO.Y, "row %d is a y row by its seed" % row)
            self.assertEqual(P.rank[k], P.rank[birth], "row %d takes its thing's birth rank" % row)
            self.assertIn(k, P.pulled)
            self.assertIn(k, P.founder_rows)
        ok, probs = GO.check_order(P, order, forced)
        self.assertTrue(ok, probs)
        cut = next(i for i, k in enumerate(order) if P.rank[k] > GO.Z_MAX)
        for row in (34, 43, 44, 49, 50):
            self.assertLess(order.index(birth), order.index(row - 1))
            self.assertLess(order.index(row - 1), cut)

    def test_an_act_row_a_row_of_a_thing_with_a_creating_act_after_the_cut_and_a_row_of_a_thing_born_after_it_stay_after_the_cut(self):
        P, order, forced, s = self.plan_f(BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA)
        self.assertEqual(P.rank[44], GO.Y)          # row 45: the act row GRANT on OPZ never moves
        self.assertEqual(P.rank[45], GO.Y)          # row 46: the creating act on T2
        self.assertEqual(P.rank[46], GO.Y)          # row 47: T2 has a creating act of a y rank: no founder's thing, its link stays
        self.assertEqual(P.rank[47], GO.Y)          # row 48: OPY is born after the cut
        for row in (45, 46, 47, 48):
            self.assertNotIn(row - 1, P.founder_rows)

    def test_the_founders_thing_is_read_from_the_rows_a_creating_act_by_the_names_table_makes_it_none(self):
        base_rows = BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA
        P, order, forced, s = self.plan_f(base_rows)
        self.assertIn(33, P.founder_rows)
        # the same copy with one more creating act of a y rank on OPZ (op:CREATE-VIEW is no name in the table, a draft-rule row is): its rows stay after the cut
        plant = base_rows + [("owner", "draft-rule", "OPZ", "_", "BOOT-INT")]
        P2, _o, _f, s2 = self.plan_f(plant)
        for row in (34, 43, 44, 49, 50):
            self.assertEqual(P2.rank[row - 1], GO.Y, "a creating act of a y rank on its thing: row %d stays" % row)
        for row in (34, 43, 44, 49, 50):
            self.assertNotIn(row - 1, P2.founder_rows)

    def test_two_equal_rows_are_both_kept_once_and_the_copy_has_the_rows_of_the_input(self):
        P, order, forced, s = self.plan_f(BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA)
        self.assertEqual(P.rank[33], P.rank[49], "rows 34 and 50 are equal in act, object and target: both move")
        self.assertLessEqual(P.rank[33], GO.Z_MAX)
        newpos, idmap = GO.make_map(P, order)
        lines, named = GO.build_copy(P.cand, order, idmap)
        self.assertEqual(len(lines), P.cand.n, "no row written twice and none lost")
        ok, probs = GO.check_same_rows(P.cand, order, idmap, lines, named)
        self.assertTrue(ok, probs)

    def test_the_row_of_another_actor_on_a_founders_thing_moves_with_its_object(self):
        P, order, forced, s = self.plan_f(BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA)
        self.assertEqual(P.rank[48], P.rank[s.pos["OPZ"] - 1])          # row 49: alice's link; the rule reads no actor (its reason is step 3's)
        self.assertIn(48, P.pulled)

    def test_the_guard_a_founders_row_that_needs_a_y_row_that_is_no_founders_row_stops_the_build(self):
        rows = BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA + [("PC_RUNTIME", "LINK", "OPZ", "OPY:NS", "BOOT-INT")]          # 51: OPZ into OPY, a thing born after the cut
        with self.assertRaises(GO.Refused) as cm:
            self.plan_f(rows)
        self.assertIn("THE GUARD", str(cm.exception))
        self.plan_f(BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA)          # the copy without the plant builds

    def test_a_row_of_a_law_cluster_is_never_lifted(self):
        # the cluster fixture of this module with its relationship rows named as the relationship act: row 29 names LAW-B, a law rule's draft that stood in z, so it is a row of the law (a cluster row, y); its object holdsX is born in z and
        # has no creating act after the cut, but the lift skips a cluster row, so it stays after the cut with its rule
        rows = list(BASE) + [("PC_RUNTIME", "CREATE-INFO", "holdsX", "_", S), ("PC_RUNTIME", "op:CREATE-RELATIONSHIP", "holdsX", "LAW-B:NS", S)]
        P, order, forced, s = TFR1BTheKindLinkStandsWithItsBirth("test_the_kind_classes_are_read_from_the_rows_not_typed").plan_k(rows, rename={"op": "op:CREATE-RELATIONSHIP"})
        rel = 29 - 1
        self.assertEqual(P.cand.nm(P.cand.heads[rel][1].partition(":")[0]), "op:CREATE-RELATIONSHIP")
        self.assertIn(rel, P.cluster_rows)
        self.assertGreater(P.rank[rel], GO.Z_MAX)
        self.assertNotIn(rel, P.founder_rows)

    def test_a_member_row_into_a_set_born_after_the_cut_stays_with_its_sets_creating_write(self):
        # archi :10662: a row that names two things is borne by the write of the one born later. OPZ is a founder's thing; SETY is born after the cut (no z user): the holds row stays, no guard stop, no list of names
        rows = BASE + TFR1BTheKindLinkStandsWithItsBirth.KIND_ROWS + self.EXTRA + [("PC_RUNTIME", "CREATE-OP", "SETY", "_", "BOOT-INT"), ("PC_RUNTIME", "holds", "OPZ", "SETY", "BOOT-INT")]          # 51, 52
        P, order, forced, s = self.plan_f(rows)
        self.assertEqual(P.rank[51], GO.Y)
        self.assertNotIn(51, P.founder_rows)
        self.assertEqual(P.rank[s.pos["SETY"] - 1], GO.Y)
        self.assertIn(42, P.founder_rows, "the holds row into a set born before the cut (row 43) still moves")


if __name__ == "__main__":
    unittest.main()
