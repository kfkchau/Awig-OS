#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library post-step that reads a driver run's candidate copy (its row lines and names table), writes a REORDERED COPY in the
# seven steps of the genesis order of design/79 section 4 (the sealing row first, the constitution's rows, the install-time rows, then the law in its own input order), renumbers every id by one map (a thing's id is the position of its birth row) and
# changes no other byte of any row; it opens no file of the record, edits no driver and no checker, builds no chain and signs nothing). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""genesis_order.py - THE GENESIS ORDER ON SCRATCH (AWIG-CC4 re-cut 1; design/79 v0.35 section 4; archi's four readings, board :9556, taken by mtr :9557).

    python3 -I tools/refound/genesis_order.py DIR --out OUT [--pack PATH] [--ledger PATH] [--rowcheck] [--plants] [--law-births-y]

DIR holds a candidate: candidate-founding.lines, candidate-names.tsv and blobs/ (the RG1 copy of a driver run's definitions/ folder). OUT gets a REORDERED COPY (candidate-founding.lines, candidate-names.tsv, blobs/) and ORDER.txt, MAP.tsv, STEP-KEY.tsv,
STEP-COUNTS.tsv, PULLED.tsv, FORCED.tsv, DECISIONS-MOVED.tsv, Y-CITES-LATER.tsv, BOOTSTRAP-AFTER-SEAL.tsv, COUNT.txt, CHECKS.txt, INPUTS.txt. The input is never touched; the pack and the ledger are read, never written.

THE ORDER (design/79 section 4 and archi :9556; a row's step is READ from the row, from the pack's root flag and tier field and from the ledger's layer column, never placed by hand):
  step 1  the sealing row: the first row whose object is the thing named event-store (row_check SEAL_NAME). It moves first. Its own words (the actor, the operation, the rule it cites) are born after it: the founder row's words, E1, listed.
  step 2  the creator's assertions of layer 1: the rows (citing the sealing row's form) of a ledger term whose layer is 1.
  step 3  the kinds and the classes: the creator's other assertions (the actor distinctions A01 to A10, the region rows of classes and things, the definitions, the field words).
  step 4  layer 2 and the 26 constitutional rules: the ledger's layer 2 terms and every row of a rule the pack marks root true (26; the tier field 'constitutional' is read beside it).
  step 5  the root, the body and the record asserted: the rows of the governed space (the pack's mother space), of the OS's body (SYSTEM, BODY) and of the record.
  (z)     the install-time z rows (archi's reading 4, since design/79 names no step for them): the bootstrap rows, the boot actors, the tunnels and the boot-time things, in their INPUT order, never reordered among themselves.
  THE CUT  after the last z row and before the first y row. No oath row stands in the input (the translator writes none; table_gen.py lists 'any oath row' under NOT WRITTEN); this tool births none (a birth is content). The cut is written in ORDER.txt.
  step 7  the law: the y rows, in their INPUT order, never reordered among themselves. A y row that cites a rule decided LATER, or uses a thing born later, is LISTED (Y-CITES-LATER.tsv), never moved.
A z row is placed by its rank (0 seal, 1 to 4 the steps, 5 install-time); a row a z row needs (the birth row of every id it uses; the decision row of the rule it cites) is pulled up to at least the user's rank and listed in PULLED.tsv when it was a y row (L24: every
name used in any z row is defined in a z row before it). Inside a rank the rows stand in input order, except where a need forces one earlier. Where the needs form a cycle, the lowest (rank, input position) row of the stuck set goes first and its unmet need
is a line of FORCED.tsv (E1, E2, E5, E6 of the declared exceptions, named in the file; no new exemption is added).

THE MAP. A thing's id is the position of its birth row (z. then base62), so a new order renumbers every id. ONE map, old id to new id, written whole to MAP.tsv; every id in pieces 1 to 5 of every row is replaced by it and nothing else in any row changes (the three times,
the tab and the payload hash stay byte for byte). The names table is re-keyed by the same map.

THE CHECKS (each can fail; the plants prove it; exit 0 when (i) to (iv) hold, 1 when one fails or a row-checker refusal is unlisted, 2 when it cannot run, 3 bad arguments):
  (i)   THE ORDER: the first row is the sealing row; every z row stands before the first y row; the y rows keep their input order; the install-time rows keep theirs; every z row's needs stand before it except the FORCED lines;
  (ii)  THE SAME ROWS: under the inverse of the map the copy's rows equal the input's rows one for one, the map is a bijection and the names equal under it;
  (iii) THE CHECKER (with --rowcheck): tools/foundation/row_check.py is RUN over the copy; every refusal is one of the classes listed here or a line of Y-CITES-LATER.tsv (REFUSALS-CLASSED.tsv); a refusal in no class is red;
  (iv)  THE INPUT UNCHANGED: sha256 of the input rows and names before and after.
  (vi)  THE DECISION ROWS (mtr :9724 (2); L3, L10): in the copy, every decided rule's last decision row (act approve-rule) follows every region row of its own rule (the shapes REGION_ACTS, scope/outcome/cite with the rule as object; see the note at REGION_ACTS for the
        broad reading, which closes three undeclared cycles); read from the copy's text; red by rule name. A decision row that stood before a region row of its rule in the input is placed after it (a z row by a need, a y row by y_order) and listed in DECISIONS-MOVED.tsv.
  PLANTS (with --plants, each on a copy in memory): 1 a z row moved after a row that cites it; 2 one reference left un-remapped; 3 a y row moved before a z row (the cut moved earlier than a z row); 4 one decision row moved before its rule's region rows. Each must be named red.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import heapq
import importlib.util
import json
import os
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


LF = _load("awigos_cc4_line_form", os.path.join(HERE, "line_form.py"))
if REPO not in sys.path:                    # loaded by its path under the isolated switch: the repository root on the path (as tools/refound/df1_value_check.py does)
    sys.path.insert(0, REPO)
from tools.constitution import births as BR          # AWIG-SW6E PART M1A: the births of a record and their place are the one module's (design/88 [L2], [L4])

PACK_DEFAULT = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
PACK_SHA = "312a351f98c2177935b7d5a97282a0e925d8da5db147d00c47f1eafe5fa7e8a3"
LEDGER_DEFAULT = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
LEDGER_SHA = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
ROWCHECK_PATH = os.path.join(REPO, "tools", "constitution", "row_check.py")

ID_RE = re.compile(LF.ID_PATTERN)
SEAL_NAME = "event-store"          # NOTE[CC4] archi :9556 (2): the sealing row is the event-store row (row_check.py SEAL_NAME)
DECIDE_NAME = "approve-rule"
RULE_BIRTH_ACTS = ("draft-rule",)
# NOTE[CC4] the family of a row is read from the BIRTH ACT of the thing it is about: an operation, a view, a drafted law rule, an intake or window declaration is the law (y); an actor, a tunnel, the founding act is install-time (z)
LAW_ACTS = ("CREATE-OP", "CREATE-VIEW", "draft-rule", "op:DECLARE-INTAKE", "op:DECLARE-IO-WINDOW")
INSTALL_ACTS = ("CREATE-ACTOR", "CREATE-TUNNEL", "FOUND-STORE")
BODY_NAMES = ("SYSTEM", "BODY", "record")          # NOTE[CC4] step 5: the OS's body (the pack's SYSTEM, one thing by mtr :9539 (2)) and the record R; the governed space is the pack's mother_space
FALLBACK_INSTALL_CITES = ("_", "BOOT-INT")
KIND_LINK_ACT, KIND_MARK = "op:CREATE-RELATIONSHIP", "class:kind"          # NOTE[FR1B] mtr :10346: the relationship act and the class named for kinds, as the copy's names table holds them; the kind classes themselves are READ from the rows (the objects of the rows whose target is that class), never typed
STEPS = {0: "1 the sealing row and the creator's birth row", 1: "2 layer 1: the 24 words and the constructions", 2: "3 the kinds and the classes", 3: "4 layer 2 and the 26 constitutional rules", 4: "5 the root, the body and the record",
         5: "z install-time rows (after step 5, before the cut)", 6: "7 the law (y rows, after the cut)"}
Z_MAX, Y = 5, 6
# NOTE[CC4] mtr :9724 (2): the region rows of a rule, read from RG1's added shapes by command. NARROW reading (the one GL1's loop reads, the rule's own region run): the scope, outcome and cite rows that carry the rule as OBJECT. The BROAD reading (the brief's list) adds the
# 'holds' rows (object) and the 'region' birth rows RGN.* (REGION_BIRTH_ACT = "region", the rule as TARGET): measured on RG1 runC it moves 95 decision rows (26 z, 69 y) and closes THREE cycles no declared exception covers (BOOT-INT, CAP-IS-LAW, ROOT-NEG-6: a region birth needs the
# word rows 'region' and 'object', whose old cite is CAP-IS-LAW, whose decision needs the birth): STOP (d), raised for mtr's word; the narrow reading is built.
REGION_ACTS = ("scope", "outcome", "cite")
REGION_BIRTH_ACT = None
HOLES_LISTED =("C01b", "C06b", "C07b")          # NOTE[CC4] the checker lists these three as holes for mtr (a refusal of the old that no region carries), not red


class Refused(ValueError):
    """The tool cannot place or cannot run: the reason is the message."""


def base(piece):
    return piece.partition(":")[0]


def sha_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_of_bytes(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- reading
class Cand:
    """The rows (pieces and slot, in line order) and the names (id -> name, in file order) of one candidate."""

    def __init__(self, heads, slots, names):
        self.heads, self.slots, self.names = heads, slots, names
        self.n = len(heads)

    def nm(self, i):
        return self.names.get(i, i)


def read_candidate(d):
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8") as fh:
        text = fh.read()
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    heads, slots = [], []
    for n, ln in enumerate(lines, 1):
        head, tab, slot = ln.partition("\t")
        p = head.split(" ")
        if len(p) not in (8, 12):
            raise Refused("line %d holds %d pieces, not 8 or 12" % (n, len(p)))
        heads.append(p)
        slots.append(slot if tab else None)
    names = {}
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            if ln:
                i, _, nm = ln.partition("\t")
                names[i] = nm
    return Cand(heads, slots, names)


def pack_roots(pack):
    """The pack's constitutional rules, read from the records (archi :9556 (3)): payload.root true (26 by command), the tier field 'constitutional' read beside it.
    -> (root names, tier-constitutional names, names of records marked by the tier field alone)"""
    root, tier = [], []
    for st in pack["steps"]:
        for r in st["records"]:
            pl = r.get("payload")
            if r.get("action") == "CREATE-RULE" and isinstance(pl, dict):
                if pl.get("root") is True:
                    root.append(r["object"])
                if pl.get("tier") == "constitutional":
                    tier.append(r["object"])
    return root, tier, [t for t in tier if t not in root]


def read_ledger_layers(path):
    """id -> the first word of the layer cell (1, 2, 3 or E)."""
    out = {}
    with open(path, encoding="utf-8") as fh:
        for k, ln in enumerate(fh.read().split("\n")):
            if k == 0 or not ln:
                continue
            c = ln.split("\t")
            if len(c) > 2 and c[2].split():
                out[c[0]] = c[2].split()[0]
    return out


# ---------------------------------------------------------------- the analysis
class Plan:
    """Everything read from the rows: births, needs, ranks and the order."""


def analyse(cand, root_names, tier_only, ledger_layers, mother_space, body_names=BODY_NAMES, law_births_y=False, move_clusters=True, _clusters=None):
    """-> Plan. Pure: nothing is written. With law_births_y (the variant, NOTE[CC4] RAISE-7) the birth row of a drafted law rule (a draft-rule row of the law, seed rank y) is NOT pulled into z by a z row that names it: the z row is then a listed
    refusal of the checker (Z-NAMES-LAW-BIRTH) and the law's first acts all stand after the cut."""
    if _clusters is None and move_clusters:
        # NOTE[CC4] mtr :9671 (2), :9672 (1): THE LAW-RULE CLUSTERS. A first reading finds the drafts of law rules that the closure holds in z (named by creator rows); those drafts are the LAW, and the rows that name them (their holds, region
        # rows, operation declarations: rows OF the law, whatever era the pack gave them) are the law's with them. A second reading places those rows in y; what is still named from z afterwards is a forward name (L24), listed as a STOP line.
        held = frozenset()
        for _round in range(8):          # NOTE[CC4] the cluster is closed: a rule's draft, then the operation declarations that name it, then whatever else the law's own rows name, until nothing new is held in z
            P1 = analyse(cand, root_names, tier_only, ledger_layers, mother_space, body_names, law_births_y, move_clusters, _clusters=held)
            if _round == 0:
                base_rank = P1.rank          # the reading before any cluster moves: the rows that left z are the rows whose rank fell out of z against it
            P1.cluster_rows = [k for k in range(cand.n) if base_rank[k] <= Z_MAX and P1.rank[k] > Z_MAX]
            grow = set(held)
            for k, (r0, _h) in P1.pulled.items():
                if r0 == Y and P1.rank[k] <= Z_MAX and k in P1.cand_ids:
                    if P1.act_name(k) in RULE_BIRTH_ACTS or (P1.act_name(k) == "CREATE-OP" and any(i in held for i in P1.name_ids[k])):
                        grow.add(P1.cand_ids[k])
            if grow == set(held):
                return P1
            held = frozenset(grow)
        return P1
    P = Plan()
    rows, names, N = cand.heads, cand.names, cand.n
    P.cand = cand
    P.clusters = _clusters or frozenset()
    ids_named = {}
    for i, nm in names.items():
        ids_named.setdefault(nm, []).append(i)
    P.seal_id = (ids_named.get(SEAL_NAME) or [None])[0]
    P.decide_ids = set(ids_named.get(DECIDE_NAME, []))
    BRN = BR.Births([BR.object_of(p[2]) for p in rows])          # the one module's reading of the births (design/88 B3)
    born = BRN.born          # id -> first line index (0-based) whose object (before its detail) is the id
    user_ids = [[i for piece in p[0:5] for i in ID_RE.findall(piece)] for p in rows]
    P.born = born
    P.cand_ids = BRN.of_row          # birth row index -> its id
    P.seal_row = born.get(P.seal_id) if P.seal_id else None
    if P.seal_row is None:
        raise Refused("no row has the thing named %s as object: the sealing row cannot be read" % SEAL_NAME)
    # NOTE[CC4] mtr :9667 (1), archi :9630 (1), L6, L24: the creator is defined by the first row. The sealing row's actor is the creator; its own CREATE-ACTOR (birth) row stands SECOND, right after the sealing row. The sealing row's naming of it
    # stays E1 (its own words); the birth row's own words (its actor, operation and cite) are born after it and are the same E1 class. No new exemption.
    seal_actor = ID_RE.findall(rows[P.seal_row][0])
    cr = born.get(seal_actor[0]) if len(seal_actor) == 1 else None
    P.creator_row = cr if (cr is not None and cr != P.seal_row) else None
    dec, decs = {}, {}
    for k, p in enumerate(rows):
        if p[1].partition(":")[0] in P.decide_ids and base(p[2]) != "_":
            dec.setdefault(base(p[2]), k)
            decs.setdefault(base(p[2]), []).append(k)
    P.dec = dec
    P.decs = decs
    # NOTE[CC4] mtr :9724 (2), L3, L10: a region row after a rule's only decision row is not in force, so a rule's LAST decision row has a need on every region row of its own (any other decision row of the rule, a re-decision after a narrowing, on the region rows that
    # stood before it in the input). The region rows are read from RG1's added shapes (REGION_ACTS), never by hand.
    region_rows, dec_needs = {}, {}
    if decs:
        for k, p in enumerate(rows):
            a = names.get(base(p[1]), base(p[1]))
            r = base(p[2]) if a in REGION_ACTS else (base(p[3]) if a == REGION_BIRTH_ACT else None)
            if r in decs and k not in decs[r]:
                region_rows.setdefault(r, []).append(k)
        for r, ds in decs.items():
            rr = region_rows.get(r, [])
            for j, dk in enumerate(ds):
                need = set(x for x in rr if (j == len(ds) - 1 or x < dk))
                if need:
                    dec_needs[dk] = need
    P.region_rows, P.dec_needs = region_rows, dec_needs
    P.dec_moved = set(dk for dk, need in dec_needs.items() if any(x > dk for x in need))          # the decision rows that stand after a region row of their own in the input: the fault, moved
    act_name = lambda k: names.get(base(rows[k][1]), base(rows[k][1]))
    P.act_name = act_name
    # ---- the needs of each row: the birth row of every id it uses, and the decision row of the rule it cites (L3, L24)
    # NOTE[CC4] mtr :9694 (L3, archi :9671 (3)(b)): a row before the cut cites the sealing row's form, so a z row's OLD CITE of a moved law rule is never a naming that holds that rule in z: a cluster id found ONLY in a row's cite field is no need and no name (OR1's cite map rewrites the cite)
    name_ids = []
    for p, ids in zip(rows, user_ids):
        only_cite = set(ID_RE.findall(p[4])) - set(i for piece in p[0:4] for i in ID_RE.findall(piece))
        name_ids.append([i for i in ids if not (i in P.clusters and i in only_cite)])
    P.name_ids = name_ids
    deps = []
    for k, p in enumerate(rows):
        d = set()
        if k != P.seal_row and k != P.creator_row:          # the sealing row is first by decree and the creator's birth row second: their own words are born after them (E1)
            for i in name_ids[k]:
                b = born.get(i)
                if b is not None and b != k:
                    d.add(b)
            for ru in ID_RE.findall(p[4]):
                if ru != P.seal_id and ru not in P.clusters and dec.get(ru) is not None and dec[ru] != k:
                    d.add(dec[ru])
            d |= dec_needs.get(k, set()) - {k}          # NOTE[CC4] mtr :9724 (2): the decision row follows the region rows of its own rule
        deps.append(d)
    P.deps = deps
    # ---- the ids a rule row is about
    root_ids = set()
    for nm in root_names:
        for i in ids_named.get(nm, []):
            b = born.get(i)
            if b is not None and act_name(b) in RULE_BIRTH_ACTS:
                root_ids.add(i)
    P.root_ids = root_ids
    P.root_missing = [nm for nm in root_names if not any(i in root_ids for i in ids_named.get(nm, []))]
    step5_ids = set()
    for nm in (mother_space,) + tuple(body_names):
        for i in ids_named.get(nm, []):
            if i in born:
                step5_ids.add(i)
    P.step5_ids = step5_ids
    tier_ids = set()          # NOTE[CC4] archi :9556 (3): a rule the tier field marks constitutional and root does not mark goes to STEP-KEY.tsv for mtr's word (none today)
    for nm in tier_only:
        for i in ids_named.get(nm, []):
            if i in born and act_name(born[i]) in RULE_BIRTH_ACTS:
                tier_ids.add(i)
    P.tier_ids = tier_ids

    def anchor(p):
        o = base(p[2])
        if o != "_":
            return o
        det = p[1].partition(":")[2]
        ids = ID_RE.findall(det)
        return ids[0] if ids else None

    P.anchors = [anchor(p) for p in rows]
    rank, how = [None] * N, [""] * N
    is_birth = [BRN.is_birth(k) for k in range(N)]

    def cite_name(p):
        ids = ID_RE.findall(p[4])
        return names.get(ids[0], ids[0]) if ids else p[4]

    # ---- seeds: the rank READ from the row (its cite, the birth act of the thing it is about, the pack's root flag, the ledger's layer)
    for k, p in enumerate(rows):
        a = P.anchors[k]
        aname = names.get(a, a) if a else None
        cite_seal = P.seal_id is not None and ID_RE.findall(p[4]) == [P.seal_id]
        ba = act_name(born[a]) if a in born else None
        if k == P.seal_row:
            rank[k], how[k] = 0, "seal row: the first row whose object is %s" % SEAL_NAME
        elif k == P.creator_row:
            rank[k], how[k] = 0, "creator's birth row: the birth of the sealing row's actor, second (L6, L24)"
        elif a in step5_ids:
            rank[k], how[k] = 4, "step 5: about %s (the mother space, the body or the record)" % aname
        elif P.clusters and a not in root_ids and any(i in P.clusters for i in name_ids[k]) and ledger_layers.get((aname or "").split(".")[0]) is None:
            rank[k], how[k] = Y, "law cluster: names a law rule's draft that stood in z (mtr :9671 (2)): a row of the law"
        elif cite_seal:
            led = (aname or "").split(".")[0]
            layer = ledger_layers.get(led)
            if layer == "1":
                rank[k], how[k] = 1, "step 2: cites the sealing row's form; ledger %s is layer 1" % led
            elif layer == "2" and led[:1] == "A" and led[1:].isdigit():
                rank[k], how[k] = 2, "step 3: cites the sealing row's form; ledger %s is an actor distinction" % led
            elif layer == "2":
                rank[k], how[k] = 3, "step 4: cites the sealing row's form; ledger %s is layer 2" % led
            elif layer == "3":
                rank[k], how[k] = 3, "step 4: cites the sealing row's form; ledger %s is layer 3 (the view and the terms of the view loop stand with the block of layer 2)" % led
            elif a in root_ids or ba in RULE_BIRTH_ACTS:
                rank[k], how[k] = 3, "step 4: cites the sealing row's form; a rule"
            else:
                rank[k], how[k] = 2, "step 3: cites the sealing row's form; not a layer-1 term"
        elif a in root_ids:
            rank[k], how[k] = 3, "step 4: a row of a constitutional rule (pack: root true) %s" % aname
        elif cite_name(p) == "_":
            rank[k], how[k] = 5, "install-time: the bootstrap block (cites no rule)"
        elif ba in LAW_ACTS:
            rank[k], how[k] = Y, "law: about a thing born by the act %s" % ba
        elif ba in INSTALL_ACTS:
            rank[k], how[k] = 5, "install-time: about a thing born by the act %s" % ba
    P.seed_rank = list(rank)
    P.tier_rows = [k for k in range(N) if P.anchors[k] in tier_ids]
    # ---- the rest from the rows that USE the thing; a row about a thing takes the thing's birth row's rank
    users = {}
    for k, ids in enumerate(user_ids):
        for i in set(ids):
            if P.anchors[k] != i and born.get(i) != k:
                users.setdefault(i, []).append(k)
    changed = True
    while changed:
        changed = False
        for k in range(N):
            if rank[k] is not None:
                continue
            o = base(rows[k][2])
            if is_birth[k]:
                cand_r = [rank[u] for u in users.get(o, ()) if rank[u] is not None]
                if cand_r:
                    rank[k], how[k] = min(cand_r), "derived: the lowest rank of the rows that use it"
                    changed = True
            else:
                a = P.anchors[k]
                b = born.get(a) if a else None
                if b is not None and rank[b] is not None:
                    rank[k], how[k] = rank[b], "derived: a row about a thing takes its birth row's rank"
                    changed = True
    P.fallback = []
    for k in range(N):          # NOTE[CC4] the fallback by cite places a row no family and no user reads; every such row is a line of STEP-KEY.tsv, and more than a tenth of the z rows is STOP (b)
        if rank[k] is None:
            cn = cite_name(rows[k])
            if P.seal_id is not None and ID_RE.findall(rows[k][4]) == [P.seal_id]:
                rank[k], how[k] = 2, "FALLBACK: cites the sealing row's form, no user"
            elif cn in FALLBACK_INSTALL_CITES:
                rank[k], how[k] = 5, "FALLBACK: cites %s, no user" % cn
            else:
                rank[k], how[k] = Y, "FALLBACK: cites %s, no user" % cn
            P.fallback.append(k)
    # a row about a thing takes its birth row's rank also after the fallback (the attributes follow the thing)
    for k in range(N):
        if not is_birth[k] and how[k].startswith("derived: a row about"):
            b = born.get(P.anchors[k])
            if b is not None:
                rank[k] = rank[b]
    # NOTE[FR1B] mtr :10346: the kind link of a thing whose birth stands in z stands with its birth. A kind link is a row of the relationship act whose target is a KIND CLASS; the kind classes are the objects of the rows of that act whose target is the class named for kinds.
    # A link of a thing born after the cut is a link of a birth that stands in y and is not taken here. RANK ONLY: the link is never a dependency of anything (the closure pulls the link's own needs).
    rel_ids = set(i for i, nm in names.items() if nm == KIND_LINK_ACT)
    mark_ids = set(i for i, nm in names.items() if nm == KIND_MARK)
    kind_links = {}
    if rel_ids and mark_ids:
        kind_ids = set(base(p[2]) for p in rows if base(p[1]) in rel_ids and base(p[3]) in mark_ids)
        for k, p in enumerate(rows):
            o = base(p[2])
            if base(p[1]) in rel_ids and base(p[3]) in kind_ids and o in born and born[o] != k:
                kind_links.setdefault(born[o], []).append(k)
    P.kind_links = kind_links
    # ---- the closure: what a z row needs stands in a z rank at least as early as the user (L24)          NOTE[CC4] a row a z row needs is pulled up, never the z row down; every pull is a line of PULLED.tsv
    pulled, late = {}, set()
    kind_rows = set(l for ls in kind_links.values() for l in ls)

    def close(work, lifted=None):
        while work:
            u = work.pop()
            for l in kind_links.get(u, ()):          # NOTE[FR1B] a z birth's kind links take its rank and join the work list: the closure then pulls each link's own needs
                if rank[l] > rank[u]:
                    if l not in pulled:
                        pulled[l] = (rank[l], how[l])
                    rank[l] = rank[u]
                    work.append(l)
            for d in deps[u]:
                if rank[d] > rank[u]:
                    if law_births_y and P.seed_rank[d] == Y and act_name(d) in RULE_BIRTH_ACTS:
                        late.add((u, d))          # NOTE[CC4] variant: the z row names a law rule whose birth is a law act; the birth stays y, the use is listed
                        continue
                    if lifted is not None and rank[d] > Z_MAX and d not in lifted and d not in kind_rows:
                        raise Refused("THE GUARD (FR1F): the founder's row at input line %d needs the row at input line %d, a row of a y rank that is no founder's row; the closure would pull it before the cut" % (u + 1, d + 1))
                    if d not in pulled:
                        pulled[d] = (rank[d], how[d])
                    rank[d] = rank[u]
                    work.append(d)

    close([k for k in range(N) if rank[k] <= Z_MAX])
    # NOTE[FR1F] T10 write (i) (archi :10570, :10613): a row of a y rank that is NO ACT ROW (a link or value row of the relationship act, or a holds row: its object the member) and whose object is a FOUNDER's THING takes its thing's birth rank, rank only, and the closure runs again
    # from it until no row moves. The founder's thing is READ on the final ranks, never typed: its birth row stands in z and no row of a y rank is a creating act on it (CREATE-*, op:CREATE-* but the relationship act, draft-rule). A row that is its object's own
    # birth, a creating act, a row of a law cluster and a member row into a set born after the cut are never lifted. A need of a lifted row that is a y row and no founder's row stops the build (the guard).
    creating = lambda k: (act_name(k).startswith(("CREATE-", "op:CREATE-")) or act_name(k) in RULE_BIRTH_ACTS) and act_name(k) != KIND_LINK_ACT
    lifted_all = set()
    for _pass in range(11):
        created_y = set(base(rows[k][2]) for k in range(N) if rank[k] > Z_MAX and creating(k))
        founder_births = set(o for o, b in born.items() if rank[b] <= Z_MAX and o not in created_y)
        moving = [k for k in range(N) if rank[k] > Z_MAX and act_name(k) in (KIND_LINK_ACT, "holds") and not creating(k) and not how[k].startswith("law cluster")
                  and base(rows[k][2]) in founder_births and born[base(rows[k][2])] != k
                  and (act_name(k) != "holds" or (base(rows[k][3]) in born and rank[born[base(rows[k][3])]] <= Z_MAX))]          # a member row is lifted only when its set was born before the cut: a set born after it bears its member rows in its own creating write (archi :10662)
        if not moving:
            break
        if _pass == 10:
            raise Refused("the founder's rows do not settle in ten passes (FR1F)")
        for k in moving:
            lifted_all.add(k)
            if k not in pulled:
                pulled[k] = (rank[k], how[k])
            rank[k] = rank[born[base(rows[k][2])]]
        close(list(moving), lifted_all)
    P.founder_rows = sorted(lifted_all)
    P.pulled = pulled
    P.late = late
    P.forward_names = sorted((k, i) for k in range(N) if rank[k] <= Z_MAX for i in set(name_ids[k]) if i in P.clusters and born.get(i) != k)          # NOTE[CC4] a z row naming one of the moved law rules: a STOP line (L24)
    P.cluster_rows = [k for k in range(N) if how[k].startswith("law cluster") and rank[k] > Z_MAX]
    P.rank, P.how = rank, how
    P.is_birth = is_birth
    P.user_ids = user_ids
    return P


def _sccs(nodes, adj):
    """The strongly connected components of size above one (iterative Tarjan): each a sorted list of nodes."""
    index, low, on, stack, out, counter = {}, {}, set(), [], [], [0]
    for root in nodes:
        if root in index:
            continue
        work = [(root, iter(adj.get(root, ())))]
        index[root] = low[root] = counter[0]
        counter[0] += 1
        stack.append(root)
        on.add(root)
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter[0]
                    counter[0] += 1
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(adj.get(w, ()))))
                    advanced = True
                    break
                elif w in on:
                    low[v] = min(low[v], index[w])
            if advanced:
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1:
                    out.append(sorted(comp))
    return out


def order_rows(P):
    """-> (order: old indexes in the new order, forced: [(old index, [need indexes dropped])]).
    The z rows: a need that closes a CYCLE of needs cannot be met by any order (the declared exceptions E1, E2, E3, E5, E6 are such cycles); in each cycle the row with the lowest (rank, input position) goes first and its needs inside the cycle are
    dropped and listed (forced). The rest is Kahn's order with the priority (rank, input position). Then the y rows in input order."""
    N, rank, deps = P.cand.n, P.rank, P.deps
    z = [k for k in range(N) if rank[k] <= Z_MAX]
    zset = set(z)
    adj = dict((k, set(d for d in deps[k] if d in zset)) for k in z)
    forced = []
    while True:
        comps = _sccs(z, adj)
        if not comps:
            break
        for comp in comps:
            cs = set(comp)
            entry = min(comp, key=lambda k: (rank[k], k))          # NOTE[CC4] a cycle of needs is broken at its lowest (rank, input position) row; the dropped need is a line of FORCED.tsv with the declared exception it is
            dropped = sorted(d for d in adj[entry] if d in cs)
            if not dropped:          # the entry has no need inside the cycle: take the next row that has one
                for k in sorted(comp, key=lambda k: (rank[k], k)):
                    dropped = sorted(d for d in adj[k] if d in cs)
                    if dropped:
                        entry = k
                        break
            adj[entry] -= set(dropped)
            forced.append((entry, dropped))
    indeg, users = {}, {}
    for k in z:
        indeg[k] = len(adj[k])
        for d in adj[k]:
            users.setdefault(d, []).append(k)
    ready = [(rank[k], k) for k in z if indeg[k] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        _, k = heapq.heappop(ready)
        order.append(k)
        for u in users.get(k, ()):
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, (rank[u], u))
    if len(order) != len(z):
        raise Refused("the needs of the z rows still hold a cycle after the breaks: %d of %d rows placed" % (len(order), len(z)))
    head = [P.seal_row] + ([P.creator_row] if P.creator_row is not None else [])          # NOTE[CC4] the sealing row first, the creator's birth row second; both have no needs, so moving them up breaks no other row's need
    order = head + [k for k in order if k not in head]
    order += y_order(P)
    return order, forced


def y_order(P):
    """The y rows in their input order, except a decision row that stands before a region row of its own rule: it is held back and placed right after the last of them (NOTE[CC4] mtr :9724 (2): the law's order is the draft's birth, its holds, its region rows,
    then its decision row). No other y row is moved. With the narrow shapes no y row moves on the real input (the checker of the decision rows says so); the code stands so that a copy with such a row is made right, not left red. -> old indexes."""
    N, rank = P.cand.n, P.rank
    held = {}          # decision row -> the region rows of its rule that it still waits for
    for dk in P.dec_moved:
        if rank[dk] > Z_MAX:
            need = set(x for x in P.dec_needs[dk] if rank[x] > Z_MAX and x > dk)
            if need:
                held[dk] = need
    waits = {}
    for dk, need in held.items():
        for x in need:
            waits.setdefault(x, []).append(dk)
    out = []
    for k in range(N):
        if rank[k] <= Z_MAX or k in held:
            continue
        out.append(k)
        for dk in sorted(waits.get(k, ())):
            held[dk].discard(k)
            if not held[dk]:
                out.append(dk)
    return out


# ---------------------------------------------------------------- the map and the copy
def make_map(P, order):
    """-> (newpos {old index: 1-based position}, idmap {old id: new id}). A thing's id is the position of its birth row."""
    newpos = {k: j for j, k in enumerate(order, 1)}
    idmap = {}
    for i, b in P.born.items():
        idmap[i] = LF.id_text(newpos[b], LF.parse_family(i)[0] if ID_RE.fullmatch(i) else LF.ID_FAMILY)
    return newpos, idmap


def remap_piece(piece, idmap):
    def sub(m):
        t = m.group(0)
        if t not in idmap:
            raise Refused("the id %s has no birth row: it cannot be renumbered" % t)
        return idmap[t]
    return ID_RE.sub(sub, piece)


def build_copy(cand, order, idmap):
    """-> (lines of the copy as text, names lines)."""
    out = []
    for k in order:
        p = list(cand.heads[k])
        for c in range(5):
            p[c] = remap_piece(p[c], idmap)
        out.append(" ".join(p) + ("\t" + cand.slots[k] if cand.slots[k] is not None else "") + "\n")
    named = []
    for i, nm in cand.names.items():
        if i not in idmap:
            raise Refused("the name %s (%s) has no birth row: it cannot be renumbered" % (i, nm))
        named.append((idmap[i], nm))
    return out, named


def pos_of_id(i):
    return LF.parse_id(i)


def invert(idmap):
    inv = {}
    for o, n in idmap.items():
        if n in inv:
            raise Refused("the map is not injective: %s and %s both become %s" % (inv[n], o, n))
        inv[n] = o
    return inv


# ---------------------------------------------------------------- the checks
def check_order(P, order, forced):
    """(i). -> (ok, problems). The first row is the sealing row; the z rows precede the y rows; y and install-time rows keep their input order; a z row's needs precede it except the forced."""
    rank, deps = P.rank, P.deps
    problems = []
    if order[0] != P.seal_row:
        problems.append("the first row is the old line %d, not the sealing row (old line %d)" % (order[0] + 1, P.seal_row + 1))
    if P.creator_row is not None and order[1] != P.creator_row:
        problems.append("the second row is the old line %d, not the creator's birth row (old line %d)" % (order[1] + 1, P.creator_row + 1))
    newpos = {k: j for j, k in enumerate(order)}
    first_y = next((j for j, k in enumerate(order) if rank[k] > Z_MAX), len(order))
    for j, k in enumerate(order):
        if rank[k] <= Z_MAX and j > first_y:
            problems.append("the z row old line %d stands after the first y row" % (k + 1))
    ys = [k for k in order if rank[k] > Z_MAX and k not in P.dec_moved]          # NOTE[CC4] mtr :9724 (2): a y decision row that stood before a region row of its own rule is placed after it (checked apart, by check_decisions); every other y row keeps its input order
    if ys != sorted(ys):
        problems.append("the y rows are not in their input order")
    inst = [k for k in order if rank[k] == 5 and k not in P.pulled and P.seed_rank[k] == 5 and k not in P.dec_moved]
    if inst != sorted(inst):
        bad = next(x for x, y in zip(inst, inst[1:]) if x > y)
        problems.append("the install-time rows are not in their input order (old line %d before a lower line)" % (bad + 1))
    forced_set = set(k for k, _ in forced)
    for k in order:
        if rank[k] > Z_MAX or k in forced_set or k == P.seal_row or k == P.creator_row:
            continue
        for d in deps[k]:
            if newpos[d] > newpos[k] and (k, d) not in getattr(P, "late", ()):
                problems.append("the z row old line %d (new %d) needs old line %d (new %d), which stands after it" % (k + 1, newpos[k] + 1, d + 1, newpos[d] + 1))
    return (not problems), problems


def check_same_rows(cand, order, idmap, lines, named):
    """(ii). The copy under the inverse of the map equals the input row for row; the map is a bijection; the names equal under it."""
    problems = []
    try:
        inv = invert(idmap)
    except Refused as e:
        return False, [str(e)]
    if len(lines) != cand.n:
        problems.append("the copy holds %d rows and the input %d" % (len(lines), cand.n))
    for j, k in enumerate(order):
        head, tab, slot = lines[j].rstrip("\n").partition("\t")
        p = head.split(" ")
        for c in range(5):
            try:
                p[c] = ID_RE.sub(lambda m: inv[m.group(0)], p[c])
            except KeyError as e:
                problems.append("new line %d: a reference %s is no id of the map" % (j + 1, e))
        want = cand.heads[k]
        if p != want:
            problems.append("new line %d (old %d): the row under the inverse map is %s, not %s" % (j + 1, k + 1, " ".join(p), " ".join(want)))
        if (slot if tab else None) != cand.slots[k]:
            problems.append("new line %d (old %d): the payload slot changed" % (j + 1, k + 1))
    if sorted(cand.names.items(), key=lambda kv: kv[0]) != sorted(((inv[i], nm) for i, nm in named), key=lambda kv: kv[0]):
        problems.append("the names table under the inverse map is not the input's")
    return (not problems), problems[:50]


def check_births(lines):
    """A birth row's id is its own line position (check 7 of the row checker, read here on the copy)."""
    problems = []
    first = BR.first_births((BR.object_of(ln.split(" ", 3)[2]) for ln in lines), start=1)          # AWIG-SW6E PART M1A: the one module's births, the position counted from 1
    for o, j in first.items():
        if ID_RE.fullmatch(o) and BR.alias_position(o) != j:
            problems.append("line %d: the birth of %s says position %s" % (j, o, BR.alias_position(o)))
    return (not problems), problems[:50]


def decision_view(lines, named):
    """The copy read as text, apart from the plan: -> (decisions {rule id: [line positions, 1-based]}, region rows {rule id: [(line position, act name)]}, names {id: name}). The decision rows are the rows of the act approve-rule on a rule; the region rows
    are the rows of the shapes REGION_ACTS (the rule as object), and of REGION_BIRTH_ACT (the rule as target) when that is set (NOTE[CC4] mtr :9724 (2))."""
    nm = dict(named)
    decs, regs = {}, {}
    for j, ln in enumerate(lines, 1):
        p = ln.rstrip("\n").partition("\t")[0].split(" ")
        act = nm.get(p[1].partition(":")[0], p[1].partition(":")[0])
        obj, tgt = p[2].partition(":")[0], p[3].partition(":")[0]
        if act == DECIDE_NAME and obj != "_":
            decs.setdefault(obj, []).append(j)
    for j, ln in enumerate(lines, 1):
        p = ln.rstrip("\n").partition("\t")[0].split(" ")
        act = nm.get(p[1].partition(":")[0], p[1].partition(":")[0])
        r = p[2].partition(":")[0] if act in REGION_ACTS else (p[3].partition(":")[0] if act == REGION_BIRTH_ACT else None)
        if r in decs and j not in decs[r]:
            regs.setdefault(r, []).append((j, act))
    return decs, regs, nm


def check_decisions(lines, named):
    """(vi) A DECIDED RULE'S LAST DECISION ROW FOLLOWS EVERY REGION ROW OF ITS OWN (mtr :9724 (2); L3, L10: a region row after a rule's only decision row is not in force). Read from the copy's own text, not from the plan. -> (ok, problems, rules checked)."""
    decs, regs, nm = decision_view(lines, named)
    problems = []
    for r in sorted(decs, key=lambda r: decs[r][-1]):
        last = decs[r][-1]
        late = [(j, a) for j, a in regs.get(r, []) if j > last]
        if late:
            problems.append("the rule %s: its decision row at line %d stands before its region rows at lines %s" % (nm.get(r, r), last, ", ".join("%d (%s)" % x for x in late[:4])))
    return (not problems), problems[:50], len(decs)


def y_lists(P, order):
    """Y-CITES-LATER: a y row that cites a rule decided later or created later; Y-USES-LATER: a y row that uses a thing born later. Positions are the copy's (1-based)."""
    newpos = {k: j for j, k in enumerate(order, 1)}
    cites, uses = [], []
    names = P.cand.names
    for k in order:
        if P.rank[k] <= Z_MAX:
            continue
        p = P.cand.heads[k]
        for ru in ID_RE.findall(p[4]):
            if ru == P.seal_id:
                continue
            b, d = P.born.get(ru), P.dec.get(ru)
            if d is not None and d != k and newpos[d] > newpos[k]:
                cites.append((newpos[k], k + 1, names.get(ru, ru), "decided", newpos[d], d + 1))
            elif b is not None and b != k and newpos[b] > newpos[k]:
                cites.append((newpos[k], k + 1, names.get(ru, ru), "created", newpos[b], b + 1))
        for i in set(P.user_ids[k]):
            b = P.born.get(i)
            if b is not None and b != k and newpos[b] > newpos[k] and i not in ID_RE.findall(p[4]):
                uses.append((newpos[k], k + 1, names.get(i, i), "born", newpos[b], b + 1))
    return cites, uses


# ---------------------------------------------------------------- the row checker, run only
def red_line(cell):
    """The ONE reading of a red's line cell of the checker's REDS.tsv (PART G-1's, moved here whole by PART G-2 so that every reader calls it and none copies it). -> the row's number, or the cell's own text when it is a label.
    NOTE[G-1] a red whose line cell is a label ('case C40c', 'region rows': row_check.write_report) is read by its label, never as a number (V-F stop 1, PART VIII chain b)."""
    try:
        return int(cell)
    except ValueError:
        return cell


def run_rowcheck(out_dir):
    """Runs tools/foundation/row_check.py over the copy (a subprocess; it writes only into OUT/row-check). -> (exit code, REDS rows [(line, check, object, reason)], its output).
    NOTE[CC4] the checker's worked region cases (C15b, C16b, C03b, C12b among them) read the region rows BY ACT (DF1's resume, mtr :9578 (5b)), so they run on a reordered copy. The first build of this tool ran with --no-cases because the checker then
    read one block from the first region row to the end of the file. REGION-CASES.tsv is read back into CHECKS.txt by run()."""
    chk = os.path.join(out_dir, "row-check")
    cp = subprocess.run([sys.executable, "-I", ROWCHECK_PATH, out_dir, "--out", chk], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    reds = []
    path = os.path.join(chk, "REDS.tsv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for k, ln in enumerate(fh.read().split("\n")):
                if k and ln:
                    c = ln.split("\t")
                    reds.append((red_line(c[0]), c[1], c[2], c[3]))          # NOTE[G-2] the one reading of a red's line cell, shared with tools/refound/oath_row.py and newly_refused
    return cp.returncode, reds, cp.stdout


def classify_refusals(P, order, forced, reds):
    """Every refusal of the checker over the copy is in a class listed here or a line of Y-CITES-LATER; a refusal in no class is UNLISTED (red). -> rows (line, check, object, reason, class)."""
    newpos = {k: j for j, k in enumerate(order, 1)}
    forced_new = {newpos[k] for k, _ in forced}
    seal_new = newpos[P.seal_row]
    ycites, yuses = y_lists(P, order)
    y_lines = {c[0] for c in ycites} | {c[0] for c in yuses}
    out = []
    for line, check, obj, reason in reds:
        if not isinstance(line, int):          # NOTE[G-1] a labelled red holds no row of the copy: no class lists it, so it is UNLISTED and the step refuses it by name
            out.append((line, check, obj, reason, "UNLISTED"))
            continue
        k = order[line - 1]
        p = P.cand.heads[k]
        under = P.cand.names.get(ID_RE.findall(p[4])[0], p[4]) if ID_RE.findall(p[4]) else p[4]
        if line == seal_new or (P.creator_row is not None and line == newpos[P.creator_row]):
            cls = "E1 the founder row's words (the sealing row first and the creator's birth row second: their actor, operation and cite are born after them)"
        elif check == "c5cite" and p[4] == "_" and line > seal_new:
            cls = "BOOTSTRAP-AFTER-SEAL (the old's fact: the row cites no rule; archi :9556 (2); the checker's exemption by name is build (b2)'s later row)"
        elif line in forced_new:
            cls = "FORCED (a cycle of needs, %s; FORCED.tsv)" % exception_label(P, k)
        elif P.rank[k] <= Z_MAX and any(u == k for u, _d in getattr(P, "late", ())):
            cls = "Z-NAMES-LAW-BIRTH (a creator's row names a law rule whose birth is the owner's first act, after the cut; the variant, RAISE-7)"
        elif check == "c5cite" and P.rank[k] <= Z_MAX and any(i in P.clusters for i in ID_RE.findall(p[4])):          # NOTE[CC4] mtr :9694: a z row's old cite of a moved law rule is the sealing row's form (L3), not a need
            cls = "C5CITE-Z-OLD-CITE-LAW-RULE (an install-time z row's old cite of a law rule that stands in y: read as the sealing row's form, L3; the cite map of OR1 rewrites it, mtr :9694; listed, not reordered)"
        elif check == "c5region" and P.rank[k] <= Z_MAX and P.seal_id is not None and ID_RE.findall(p[4]) not in ([P.seal_id], []) and p[4] != "_":
            cls = "C5REGION-Z-OLD-CITE (an install-time z row still citing an old rule is read by the checker as a gate act; the cite map of OR1 makes it a creator's assertion, mtr :9666 (2); listed, not reordered)"
        elif check == "c5region" and P.rank[k] > Z_MAX:
            cls = "C5REGION-LAW-ACT (a row of the law read as a gate act against the regions in force at its line: the allowed regions are RG1's and DF1's; listed for mtr's word, never reordered here)"
        elif P.rank[k] > Z_MAX and line in y_lines:
            cls = "Y-CITES-LATER (a y row that cites or uses a later one: listed, never moved)"
        else:
            cls = "UNLISTED"
        out.append((line, check, obj, reason, cls))
    return out


# ---------------------------------------------------------------- the plants (each on a copy in memory)
def newly_refused(reds_plant, plant_order, reds_base, base_order):
    """THE JUDGE OF A PLANTED COPY BY THE ROW CHECKER (design/79 section 5.0 leaves a creator row that cites no decision): the copy is REFUSED when at least one cell of any check is refused at a row where the same cell of the unplanted
    copy is not. A row is known by its old index (the planted copy and the unplanted copy number their lines by their own order). -> the refusals of the planted copy that are new, in the checker's order."""
    key = lambda line, order: order[line - 1] if isinstance(line, int) else line          # NOTE[G-2] a labelled red holds no row of either copy: it is known by its label, and a label the unplanted copy lacks is new
    have = set((key(line, base_order), check) for line, check, _o, _r in reds_base)
    return [r for r in reds_plant if (key(r[0], plant_order), r[1]) not in have]


def plants(P, order, forced, idmap, lines, named):
    """-> list of (plant, red?, how it was named). Each plant must be refused by name; a plant that is not refused is a failed check."""
    res = []
    rank, deps = P.rank, P.deps
    # plant 1: a z row moved after a row that cites it (the first z row, not forced, with a z user)
    newpos = {k: j for j, k in enumerate(order)}
    fset = set(k for k, _ in forced)
    pick = None
    for u in order:          # first choice (mtr's designed plant): a decision row moved after the z row that cites its rule
        if rank[u] <= Z_MAX and u != P.seal_row:
            for ru in ID_RE.findall(P.cand.heads[u][4]):
                d = P.dec.get(ru)
                if d is not None and d != u and rank[d] <= Z_MAX and d not in fset and newpos[d] < newpos[u]:
                    pick = (d, u)
                    break
        if pick:
            break
    pick_first = pick is not None
    for k in ([] if pick else order):
        if rank[k] <= Z_MAX and k != P.seal_row and k not in fset:
            for u in order[newpos[k] + 1:]:
                if rank[u] <= Z_MAX and k in deps[u]:
                    pick = (k, u)
                    break
        if pick:
            break
    if pick:
        k, u = pick
        o2 = [x for x in order if x != k]
        o2.insert(o2.index(u) + 1, k)
        P.plant1 = (o2, k, u)
        P.plant1_kind = "decision" if (pick_first) else "dependency"
        ok, probs = check_order(P, o2, forced)
        res.append(("PLANT 1 the z row old line %d moved after old line %d that needs it" % (k + 1, u + 1), not ok, probs[0] if probs else "NOT REFUSED"))
    else:
        res.append(("PLANT 1", False, "no z row with a z user found"))
    # plant 2: one reference left un-remapped
    bad = list(lines)
    j = next(j for j, ln in enumerate(bad) if ID_RE.search(ln.split(" ", 5)[0]))
    head, tab, slot = bad[j].rstrip("\n").partition("\t")
    pieces = head.split(" ")
    old_ids = {v: o for o, v in idmap.items()}
    found = ID_RE.search(pieces[0]).group(0)
    pieces[0] = pieces[0].replace(found, old_ids[found], 1) if old_ids[found] != found else pieces[0].replace(found, LF.id_text(LF.parse_id(found) + 9999, LF.parse_family(found)[0]), 1)
    bad[j] = " ".join(pieces) + (tab + slot if tab else "") + "\n"
    ok, probs = check_same_rows(P.cand, order, idmap, bad, named)
    res.append(("PLANT 2 one reference left un-remapped (new line %d)" % (j + 1), not ok, probs[0] if probs else "NOT REFUSED"))
    # plant 3: the cut moved before a z row (a y row moved before the last z row)
    ys = [k for k in order if rank[k] > Z_MAX]
    if ys:
        o3 = list(order)
        yk = ys[0]
        o3.remove(yk)
        o3.insert(1, yk)
        ok, probs = check_order(P, o3, forced)
        res.append(("PLANT 3 the first y row (old line %d) moved before a z row: the cut moved earlier than a z row" % (yk + 1), not ok, probs[0] if probs else "NOT REFUSED"))
    else:
        res.append(("PLANT 3", False, "no y row"))
    # plant 4 (NOTE[CC4] mtr :9724 (2)): one decision row moved before its rule's region rows, on a copy of the lines; the check of the decision rows must name the rule
    decs, regs, nm = decision_view(lines, named)
    pick4 = next((r for r in sorted(decs, key=lambda r: decs[r][-1]) if len(decs[r]) == 1 and regs.get(r) and min(j for j, _a in regs[r]) < decs[r][0]), None)
    if pick4 is None:
        res.append(("PLANT 4", False, "no decided rule with region rows found"))
    else:
        dj, first = decs[pick4][0], min(j for j, _a in regs[pick4])
        moved = list(lines)
        row = moved.pop(dj - 1)
        moved.insert(first - 1, row)
        ok, probs, _n = check_decisions(moved, named)
        hit = [x for x in probs if x.startswith("the rule %s:" % nm.get(pick4, pick4))]
        res.append(("PLANT 4 the decision row of %s (line %d) moved to line %d, before its region rows" % (nm.get(pick4, pick4), dj, first), (not ok) and bool(hit), hit[0] if hit else "NOT REFUSED BY NAME"))
    return res


# ---------------------------------------------------------------- writing
def tsv(path, header, rows):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\t".join(header) + "\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")


def exception_label(P, k):
    """The declared exception (design/79 section 4: E1 the founder row's words, E2 CREATE-OP's reference to itself, E3 op:CREATE-RULE's cite of CAP-IS-LAW, E5 BOOT-INT's creation cites its own object, E6 ROOT-NEG-6) a forced row is, read from its words; else 'NO DECLARED EXCEPTION'."""
    cand = P.cand
    p = cand.heads[k]
    act, obj = cand.nm(base(p[1])), cand.nm(base(p[2]))
    cite = cand.nm(p[4]) if ID_RE.fullmatch(p[4]) else p[4]
    if act == "FOUND-STORE":
        return "E1 the founder row's words"
    if act == "CREATE-OP" and obj == "CREATE-OP":
        return "E2 CREATE-OP's reference to itself"
    if act == "CREATE-OP" and cite == "CAP-IS-LAW":
        return "E3 an operation's creation cites CAP-IS-LAW"
    if act in RULE_BIRTH_ACTS and obj == "BOOT-INT":
        return "E5 BOOT-INT's creation cites its own object"
    if act in RULE_BIRTH_ACTS and obj == "ROOT-NEG-6":
        return "E6 ROOT-NEG-6 (default off, no law names it)"
    return "NO DECLARED EXCEPTION"


def describe(cand, k, idmap=None):
    p = cand.heads[k]
    g = lambda x: ":".join(cand.nm(t) for t in x.split(":"))
    return "%s | %s | %s | %s | %s" % (g(p[0]), g(p[1]), g(p[2]), g(p[3]), g(p[4]))


def write_outputs(P, order, forced, idmap, lines, named, out, in_dir, extra):
    cand = P.cand
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.writelines(lines)
    named_sorted = sorted(named, key=lambda t: LF.parse_id(t[0]))
    with open(os.path.join(out, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        for i, nm in named_sorted:
            fh.write("%s\t%s\n" % (i, nm))
    src_blobs = os.path.join(in_dir, "blobs")
    dst_blobs = os.path.join(out, "blobs")
    if os.path.isdir(dst_blobs):
        shutil.rmtree(dst_blobs)
    if os.path.isdir(src_blobs):
        shutil.copytree(src_blobs, dst_blobs)
    else:
        os.makedirs(dst_blobs)
    newpos = {k: j for j, k in enumerate(order, 1)}
    rank = P.rank
    # MAP.tsv: old id, new id, name, old line, new line
    maprows = []
    for o, b in sorted(P.born.items(), key=lambda kv: kv[1]):
        maprows.append((o, idmap[o], cand.names.get(o, ""), b + 1, newpos[b]))
    tsv(os.path.join(out, "MAP.tsv"), ("old_id", "new_id", "name", "old_line", "new_line"), maprows)
    # STEP-KEY.tsv: the rows whose rank came from the fallback (no row, no pack, no ledger, no user places them): for mtr's word
    key_rows = sorted(set(P.fallback) | set(P.tier_rows), key=lambda k: newpos[k])
    tsv(os.path.join(out, "STEP-KEY.tsv"), ("new_line", "old_line", "rank", "why", "row"),
        [(newpos[k], k + 1, rank[k], P.how[k] if k in P.fallback else "TIER-ONLY: the pack's tier field says constitutional, root is not true; placed as " + P.how[k], describe(cand, k)) for k in key_rows])
    counts = {}
    for k in range(cand.n):
        method = P.how[k].split(":")[0]
        counts.setdefault((rank[k], method), 0)
        counts[(rank[k], method)] += 1
    tsv(os.path.join(out, "STEP-COUNTS.tsv"), ("rank", "step", "how", "rows"), [(r, STEPS[r], m, c) for (r, m), c in sorted(counts.items())])
    # PULLED.tsv: a row a z row needs that stood in a later step or in the law
    tsv(os.path.join(out, "PULLED.tsv"), ("new_line", "old_line", "from_rank", "to_rank", "row"),
        [(newpos[k], k + 1, P.pulled[k][0], rank[k], describe(cand, k)) for k in sorted(P.pulled, key=lambda k: newpos[k]) if P.pulled[k][0] > rank[k]])
    tsv(os.path.join(out, "FORCED.tsv"), ("new_line", "old_line", "rank", "unmet_needs_old_lines", "declared_exception", "row"),
        [(newpos[k], k + 1, rank[k], ",".join(str(d + 1) for d in unmet), exception_label(P, k), describe(cand, k)) for k, unmet in forced])
    ycites, yuses = extra["ycites"], extra["yuses"]
    tsv(os.path.join(out, "Y-CITES-LATER.tsv"), ("new_line", "old_line", "rule", "later", "its_new_line", "its_old_line"), ycites)
    tsv(os.path.join(out, "Y-USES-LATER.tsv"), ("new_line", "old_line", "thing", "later", "its_new_line", "its_old_line"), yuses)
    tsv(os.path.join(out, "CLUSTERS.tsv"), ("new_line", "old_line", "rank", "kind", "row"), [(newpos[k], k + 1, rank[k], P.act_name(k), describe(cand, k)) for k in sorted(P.cluster_rows, key=lambda k: newpos[k])])
    tsv(os.path.join(out, "FORWARD-NAMES.tsv"), ("new_line", "old_line", "names_rule", "row"), [(newpos[k], k + 1, cand.nm(i), describe(cand, k)) for k, i in P.forward_names])
    moved = []          # NOTE[CC4] mtr :9724 (2): the decision rows that stood before a region row of their own rule in the input, with where they stand now
    for dk in sorted(P.dec_moved, key=lambda k: newpos[k]):
        last_need = max(P.dec_needs[dk])
        moved.append((cand.nm(base(cand.heads[dk][2])), "z" if rank[dk] <= Z_MAX else "y", dk + 1, newpos[dk], last_need + 1, newpos[last_need]))
    tsv(os.path.join(out, "DECISIONS-MOVED.tsv"), ("rule", "era", "old_decision_line", "new_decision_line", "last_region_row_old_line", "last_region_row_new_line"), moved)
    extra["moved"] = moved
    boot = [(newpos[k], k + 1) for k in range(cand.n) if cand.heads[k][4] == "_" and newpos[k] > newpos[P.seal_row]]
    tsv(os.path.join(out, "BOOTSTRAP-AFTER-SEAL.tsv"), ("new_line", "old_line"), boot)
    extra["boot_after_seal"] = len(boot)
    with open(os.path.join(out, "ORDER.txt"), "w", encoding="utf-8") as fh:
        fh.write(order_text(P, order, forced, idmap, extra))


def order_text(P, order, forced, idmap, extra):
    cand, rank = P.cand, P.rank
    newpos = {k: j for j, k in enumerate(order, 1)}
    z = sum(1 for k in order if rank[k] <= Z_MAX)
    n = cand.n
    L = []
    L.append("THE GENESIS ORDER OF THE COPY (AWIG-CC4 re-cut 1; design/79 v0.35 section 4). Read by eye: the first row is the sealing row; BOOT-INT and the 26 constitutional rules stand before the cut; the root, the body and the record stand before it;")
    L.append("the cut stands before the first y row; a z row that cited BOOT-INT now stands after BOOT-INT's row; rows in equal rows out under the map.")
    L.append("")
    L.append("rows in %d, rows out %d, z rows %d (lines 1 to %d), y rows %d (lines %d to %d), ids renumbered %d, forced %d, pulled to an earlier step %d (from the law %d), fallback %d" % (n, n, z, z, n - z, z + 1, n, len(idmap), len(forced), sum(1 for k, v in P.pulled.items() if v[0] > rank[k]), sum(1 for k, v in P.pulled.items() if v[0] == Y and rank[k] <= Z_MAX), len(P.fallback)))
    L.append("")
    for r in range(0, 6):
        ks = [k for k in order if rank[k] == r]
        if not ks:
            L.append("%s: no rows" % STEPS[r])
            continue
        L.append("%s: new lines %d to %d, %d rows" % (STEPS[r], newpos[ks[0]], newpos[ks[-1]], len(ks)))
        shown = ks if len(ks) <= 6 else ks[:3] + [None] + ks[-3:]
        for k in shown:
            L.append("    ..." if k is None else "    %d  (old %d)  %s" % (newpos[k], k + 1, describe(cand, k)))
    L.append("")
    L.append("THE SEALING ROW: new line %d (old line %d): %s" % (newpos[P.seal_row], P.seal_row + 1, describe(cand, P.seal_row)))
    if P.creator_row is not None:
        L.append("THE CREATOR'S BIRTH ROW (the sealing row's actor, second): new line %d (old line %d): %s" % (newpos[P.creator_row], P.creator_row + 1, describe(cand, P.creator_row)))
    names_by = {}
    for i, nm in cand.names.items():
        names_by.setdefault(nm, []).append(i)
    L.append("")
    L.append("THE 26 CONSTITUTIONAL RULES (pack: root true), each with its birth row and its decision row in the copy:")
    roots = sorted(P.root_ids, key=lambda i: newpos[P.born[i]])
    for i in roots:
        b, d = P.born[i], P.dec.get(i)
        L.append("    %-40s birth line %-6d decision line %s" % (cand.nm(i), newpos[b], newpos[d] if d is not None else "none"))
    L.append("    count %d; missing from the candidate: %s" % (len(roots), P.root_missing or "none"))
    bi = next((i for i in names_by.get("BOOT-INT", []) if i in P.born), None)
    if bi:
        L.append("BOOT-INT: birth line %d, decision line %s" % (newpos[P.born[bi]], newpos[P.dec[bi]] if bi in P.dec else "none"))
    L.append("")
    for nm in ("space:root", "SYSTEM", "BODY", "record"):
        for i in names_by.get(nm, []):
            if i in P.born:
                L.append("%s: birth line %d (old %d)" % (nm, newpos[P.born[i]], P.born[i] + 1))
    L.append("")
    L.append("THE CUT: after new line %d (the last z row) and before new line %d (the first y row). no oath row in the input (this tool births none; the oath row's birth is its own row-birth unit, OR1)." % (z, z + 1))
    if z < n:
        k = order[z]
        L.append("the first y row: new line %d (old line %d): %s" % (z + 1, k + 1, describe(cand, k)))
    L.append("")
    cl = P.cluster_rows
    kinds = {}
    for k in cl:
        kinds[P.act_name(k).split(":")[0]] = kinds.get(P.act_name(k).split(":")[0], 0) + 1
    L.append("THE LAW-RULE CLUSTERS MOVED INTO THE LAW (mtr :9671 (2)): %d law-rule drafts and %d operation declarations that stood in z (%d of the drafts moved), %d rows of the law left z with them, by kind %s (CLUSTERS.tsv); z rows still naming one of them: %d (STOP lines, FORWARD-NAMES.tsv)" % (
        sum(1 for i in P.clusters if P.act_name(P.born[i]) in RULE_BIRTH_ACTS), sum(1 for i in P.clusters if P.act_name(P.born[i]) == "CREATE-OP"), sum(1 for i in P.clusters if P.act_name(P.born[i]) in RULE_BIRTH_ACTS and P.rank[P.born[i]] > Z_MAX), len(cl), dict(sorted(kinds.items())), len(P.forward_names)))
    L.append("")
    owner_ids = set(i for i, nm in cand.names.items() if nm == "owner")
    oa = [k for k in range(n) if cand.heads[k][0] in owner_ids and P.act_name(k) in ("approve-rule", "draft-rule")]
    if oa:
        dec_y = [k for k in oa if P.act_name(k) == "approve-rule" and rank[k] > Z_MAX]
        dr = [k for k in oa if P.act_name(k) == "draft-rule"]
        L.append("THE LAW'S FIRST ACTS (the owner's draft and decision rows, RG1 step 2): %d decision rows, %d in the law (y), first at new line %s, last at new line %s; %d draft rows, %d in the law and %d in z. The held world's acts are not in this candidate (they follow in the held-world candidate)." % (
            sum(1 for k in oa if P.act_name(k) == "approve-rule"), len(dec_y), newpos[min(dec_y, key=lambda k: newpos[k])] if dec_y else "none", newpos[max(dec_y, key=lambda k: newpos[k])] if dec_y else "none",
            len(dr), sum(1 for k in dr if rank[k] > Z_MAX), sum(1 for k in dr if rank[k] <= Z_MAX)))
        if dec_y:
            first = min(dec_y, key=lambda k: newpos[k])
            L.append("the first owner decision row: new line %d (old %d): %s; the first y row is new line %d" % (newpos[first], first + 1, describe(cand, first), z + 1))
        L.append("")
    ex = extra.get("former")
    if ex:
        L.append("ONE FORMER REFUSAL (a z row citing BOOT-INT, cited before BOOT-INT's decision row in the input): old line %d, new line %d: %s; BOOT-INT's decision row: old line %d, new line %d" % ex)
    L.append("")
    mv = extra.get("moved", [])
    L.append("THE DECISION ROWS MOVED AFTER THEIR RULE'S REGION ROWS (mtr :9724 (2); DECISIONS-MOVED.tsv): %d rows: %s" % (len(mv), "; ".join("%s decision new line %d after its last region row at %d" % (m[0], m[3], m[5]) for m in mv)))
    L.append("THE ROWS IN EQUAL THE ROWS OUT UNDER THE MAP: %s" % extra.get("same", "not run"))
    L.append("THE LISTED CLASSES: BOOTSTRAP-AFTER-SEAL %d rows (BOOTSTRAP-AFTER-SEAL.tsv); Y-CITES-LATER %d; Y-USES-LATER %d; FORCED %d (FORCED.tsv)" % (extra.get("boot_after_seal", 0), len(extra["ycites"]), len(extra["yuses"]), len(forced)))
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- the whole run
def run(in_dir, out_dir, pack_path=PACK_DEFAULT, ledger_path=LEDGER_DEFAULT, rowcheck=False, do_plants=False, say=print, law_births_y=False):
    """-> (exit code, report lines). The input is read twice (before and after) and never written."""
    report = []
    emit = lambda s: (report.append(s), say(s))
    for path, want, label in ((pack_path, PACK_SHA, "pack"), (ledger_path, LEDGER_SHA, "ledger")):
        if not os.path.isfile(path):
            emit("cannot run: %s %s does not exist" % (label, path))
            return 2, report
        if path in (PACK_DEFAULT, LEDGER_DEFAULT) and sha_of(path) != want:
            emit("cannot run: the %s %s is not the one asserted (sha256 %s, want %s)" % (label, path, sha_of(path), want))
            return 2, report
    in_before = (sha_of(os.path.join(in_dir, "candidate-founding.lines")), sha_of(os.path.join(in_dir, "candidate-names.tsv")))
    pack_before = sha_of(pack_path)
    with open(pack_path, encoding="utf-8") as fh:
        pack = json.load(fh)
    root, tier, tier_only = pack_roots(pack)
    layers = read_ledger_layers(ledger_path)
    cand = read_candidate(in_dir)
    emit("input candidate: %d rows, %d names (sha256 %s)" % (cand.n, len(cand.names), in_before[0]))
    emit("pack: %d constitutional rules (payload.root true), %d with the tier field 'constitutional', tier alone without root: %s; ledger layers read: %d terms" % (len(root), len(tier), tier_only or "none", len(layers)))
    try:
        P = analyse(cand, root, tier_only, layers, pack.get("mother_space", "space:root"), law_births_y=law_births_y)
        order, forced = order_rows(P)
        newpos, idmap = make_map(P, order)
        lines, named = build_copy(cand, order, idmap)
    except Refused as e:
        emit("cannot run: %s" % e)
        return 2, report
    z = sum(1 for k in range(cand.n) if P.rank[k] <= Z_MAX)
    pulled_n = sum(1 for k, v in P.pulled.items() if v[0] > P.rank[k])
    pulled_law = sum(1 for k, v in P.pulled.items() if v[0] == Y and P.rank[k] <= Z_MAX)
    emit("placed: z rows %d, y rows %d, pulled to an earlier step %d (from the law into z %d), forced %d, fallback %d (z %d; STEP-KEY.tsv), root rules found %d of %d" % (z, cand.n - z, pulled_n, pulled_law, len(forced), len(P.fallback), sum(1 for k in P.fallback if P.rank[k] <= Z_MAX), len(P.root_ids), len(root)))
    code = 0
    if P.root_missing:
        emit("RED: constitutional rules of the pack with no draft row in the candidate: %s" % P.root_missing)
        code = 1
    if tier_only:
        emit("LISTED: rules the tier field marks constitutional without root true: %s (STEP-KEY for mtr's word)" % tier_only)
    zfall = sum(1 for k in P.fallback if P.rank[k] <= Z_MAX)
    if z and zfall * 10 > z:
        emit("STOP (b): more than a tenth of the z rows (%d of %d) are placed by the fallback (STEP-KEY.tsv)" % (zfall, z))
        code = 1
    ycites, yuses = y_lists(P, order)
    extra = {"ycites": ycites, "yuses": yuses}
    for k, i in P.forward_names:
        emit("STOP (L24): the z row at old line %d (%s) still names the law rule %s, whose draft stands in z: a forward name, for mtr's word" % (k + 1, describe(cand, k), cand.nm(i)))
        code = 1
    for k, unmet in forced:
        if exception_label(P, k) == "NO DECLARED EXCEPTION":
            emit("STOP (d): a cycle of needs at old line %d (%s) is no declared exception E1 to E6: a new exemption would be needed" % (k + 1, describe(cand, k)))
            code = 1
    ok1, p1 = check_order(P, order, forced)
    ok2, p2 = check_same_rows(cand, order, idmap, lines, named)
    ok7, p7 = check_births(lines)
    ok6, p6, n6 = check_decisions(lines, named)
    names_ok = len(named) == len(cand.names)
    extra["same"] = "yes: %d rows, %d ids under one injective map, %d names" % (cand.n, len(idmap), len(named)) if ok2 else "NO"
    # the one former refusal: a z row that cited BOOT-INT before BOOT-INT's decision row in the input
    bi = next((i for i, nm in cand.names.items() if nm == "BOOT-INT" and i in P.born), None)
    if bi and bi in P.dec:
        for k in range(cand.n):
            if P.rank[k] <= Z_MAX and k < P.dec[bi] and ID_RE.findall(cand.heads[k][4]) == [bi] and k not in set(f for f, _ in forced) and k != P.seal_row:
                extra["former"] = (k + 1, newpos[k], describe(cand, k), P.dec[bi] + 1, newpos[P.dec[bi]])
                break
    write_outputs(P, order, forced, idmap, lines, named, out_dir, in_dir, extra)
    emit("(i) THE ORDER %s" % ("yes: the sealing row first, %d z rows then %d y rows, the y rows and the install-time rows in their input order" % (z, cand.n - z) if ok1 else "NO: " + "; ".join(p1[:5])))
    emit("(ii) THE SAME ROWS %s" % ("yes: the copy under the inverse of one map equals the input row for row; %d ids, %d names" % (len(idmap), len(named)) if ok2 else "NO: " + "; ".join(p2[:5])))
    emit("     BIRTH IDS %s" % ("yes: every birth row's id is its own line position" if ok7 else "NO: " + "; ".join(p7[:5])))
    emit("(vi) THE DECISION ROWS %s" % ("yes: %d decided rules checked, each one's last decision row follows every region row of its own (the shapes %s); 0 violations; %d decision rows moved after a region row of their own" % (n6, "/".join(REGION_ACTS) + ("/" + REGION_BIRTH_ACT + " (target)" if REGION_BIRTH_ACT else ""), len(P.dec_moved)) if ok6 else "NO: %d decided rules checked: %s" % (n6, "; ".join(p6[:5]))))
    code = code or (0 if (ok1 and ok2 and ok7 and ok6 and names_ok) else 1)
    # (iii) the checker, run only
    classed = []
    if rowcheck:
        rc, reds, _ = run_rowcheck(out_dir)
        classed = classify_refusals(P, order, forced, reds)
        tsv(os.path.join(out_dir, "REFUSALS-CLASSED.tsv"), ("new_line", "check", "object", "refusal", "class"), classed)
        unl = [c for c in classed if c[4] == "UNLISTED"]
        by = {}
        for c in classed:
            by[c[4].split(" (")[0]] = by.get(c[4].split(" (")[0], 0) + 1
        emit("(iii) THE CHECKER over the copy: %d refusals, by class %s; UNLISTED %d" % (len(classed), dict(sorted(by.items())), len(unl)))
        for c in unl[:10]:
            emit("     UNLISTED line %s %s %s: %s" % (c[0], c[1], c[2], c[3]))
        if unl:
            code = 1
        cases = os.path.join(out_dir, "row-check", "REGION-CASES.tsv")
        if os.path.exists(cases):
            with open(cases, encoding="utf-8") as fh:
                crow = [ln.split("\t") for ln in fh.read().split("\n")[1:] if ln]
            red = [c[0] for c in crow if c[5] != "yes" and c[0] not in HOLES_LISTED]
            emit("     THE WORKED REGION CASES read over the copy: %d cases, %d red; %s" % (len(crow), len(red), "; ".join("%s answer %s, candidate rows %s, cite %s, agrees %s" % (c[0], c[1], c[3], c[4], c[5]) for c in crow if c[0] in ("C15b", "C16b", "C03b", "C12b"))))
            if red:
                code = 1
    # (iv) the input unchanged
    in_after = (sha_of(os.path.join(in_dir, "candidate-founding.lines")), sha_of(os.path.join(in_dir, "candidate-names.tsv")))
    ok4 = in_before == in_after and pack_before == sha_of(pack_path)
    emit("(iv) THE INPUT UNCHANGED %s (rows %s, names %s, pack %s)" % ("yes" if ok4 else "NO", in_after[0][:8], in_after[1][:8], pack_before[:8]))
    if not ok4:
        code = 1
    res = []
    if do_plants:
        res = plants(P, order, forced, idmap, lines, named)
        for name, red, how in res:
            emit("%s: %s (%s)" % (name, "RED as it must be" if red else "NOT REFUSED: the check cannot fail", how))
            if not red:
                code = 1
    if do_plants and rowcheck and getattr(P, "plant1", None):
        # plant 1 again, judged by the row checker itself and not by this tool: the plant copy is renumbered by its own map and the checker is run over it
        o2, pk, pu = P.plant1
        np2, id2 = make_map(P, o2)
        l2, n2 = build_copy(cand, o2, id2)
        pdir = os.path.join(out_dir, "plant1-copy")
        os.makedirs(os.path.join(pdir, "blobs"), exist_ok=True)
        with open(os.path.join(pdir, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
            fh.writelines(l2)
        with open(os.path.join(pdir, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
            for i, nm in sorted(n2, key=lambda t: LF.parse_id(t[0])):
                fh.write("%s\t%s\n" % (i, nm))
        rc2, reds2, _ = run_rowcheck(pdir)
        want = np2[pu]
        new_reds = newly_refused(reds2, o2, reds, order)          # the cell refused here and not in the unplanted copy, whatever the check
        hit = [r for r in new_reds if r[0] == want and r[1] == "c5cite"] or new_reds
        kind = getattr(P, "plant1_kind", "decision")
        what = "" if kind == "decision" else " (the creator's birth row moved after a row that needs it: judged by the cell newly refused, whatever the check)"
        emit("PLANT 1 by the row checker: the copy with old line %d after old line %d%s: %s" % (pk + 1, pu + 1, what, ("RED as it must be, new line %s %s: %s" % (hit[0][0], hit[0][1], hit[0][3])) if hit else "NOT REFUSED by the checker: the check cannot fail"))
        if not hit:
            code = 1
        shutil.rmtree(pdir, ignore_errors=True)
    with open(os.path.join(out_dir, "CHECKS.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    with open(os.path.join(out_dir, "COUNT.txt"), "w", encoding="utf-8") as fh:
        fh.write("rows in %d, rows out %d; z %d, y %d; ids renumbered %d; names %d\nforced %d; pulled to an earlier step %d (from the law into z %d); fallback %d; y cites later %d; y uses later %d; bootstrap rows after the seal %d\n" % (
            cand.n, len(lines), z, cand.n - z, len(idmap), len(named), len(forced), pulled_n, pulled_law, len(P.fallback), len(ycites), len(yuses), extra.get("boot_after_seal", 0)))
    with open(os.path.join(out_dir, "INPUTS.txt"), "w", encoding="utf-8") as fh:
        fh.write("%s  candidate-founding.lines (input)\n%s  candidate-names.tsv (input)\n%s  pack %s\n%s  ledger %s\n%s  genesis_order.py\n" % (
            in_after[0], in_after[1], pack_before, os.path.relpath(pack_path, REPO) if pack_path.startswith(REPO) else pack_path, sha_of(ledger_path),
            os.path.relpath(ledger_path, REPO) if ledger_path.startswith(REPO) else ledger_path, sha_of(os.path.abspath(__file__))))
    return code, report


def main(argv):
    args = list(argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 3
    in_dir, out, pack, ledger, rc, pl, lby = None, None, PACK_DEFAULT, LEDGER_DEFAULT, False, False, False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--out" and i + 1 < len(args):
            out = args[i + 1]
            i += 2
        elif a == "--pack" and i + 1 < len(args):
            pack = args[i + 1]
            i += 2
        elif a == "--ledger" and i + 1 < len(args):
            ledger = args[i + 1]
            i += 2
        elif a == "--rowcheck":
            rc = True
            i += 1
        elif a == "--plants":
            pl = True
            i += 1
        elif a == "--law-births-y":
            lby = True
            i += 1
        elif not a.startswith("--") and in_dir is None:
            in_dir = a
            i += 1
        else:
            print("bad argument: %s" % a)
            return 3
    if not in_dir or not out:
        print("usage: genesis_order.py DIR --out OUT [--pack PATH] [--ledger PATH] [--rowcheck] [--plants] [--law-births-y]")
        return 3
    if os.path.abspath(out) == os.path.abspath(in_dir):
        print("the output folder is the input folder: the input is never written")
        return 3
    code, _ = run(in_dir, out, pack, ledger, rc, pl, law_births_y=lby)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
