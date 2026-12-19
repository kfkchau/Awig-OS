#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library writer that reads the pinned derivation ledger and the nesting table
# of the terms (a delta only where a caller names one), computes the stands-on links of every term from its built_from, takes the tier links from the table, and writes every term as one birth line
# and every link as one nesting-link line in the written form of tools/refound/line_form.py, in memory or into one text file the caller names; it then reads the lines back and checks them for a
# cycle, a root, a term that does not reach the root, a parent that is no row and a word the table never writes; it opens no file of the record, builds no chain, signs nothing and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""vocab_world.py - THE NESTING ROWS OF THE TERMS (AWIG-TN1, re-cut 1; re-pinned by AWIG-TN2 and by AWIG-CC2G): the terms and their nesting as a vocabulary world of link rows.

    python3 tools/foundation/vocab_world.py [--nesting PATH] [--ledger PATH] [--delta PATH] [--write-lines PATH] [--write-cycles PATH]     the checks, printed
    python3 tools/foundation/vocab_world.py --plants [same paths]                                                  the four plants, each made on a copy and each red
    python3 tools/foundation/vocab_world.py --show ID [same paths]                                                 the birth line and every link line of one term, each beside its names

THE STANDING INPUTS (AWIG-TN2, moved by AWIG-CC2G and AWIG-CC2K). By default the writer reads the derivation ledger v0.20 ALONE (273 rows, nine columns, read by their header) and the nesting table v0.5; each is named below with its sha256 and that hash is asserted before either file is
read (a mismatch is refused by name, input-pin-mismatch). A path the caller names in place of a standing file is the caller's own and is not pinned. No delta is read unless the caller names one with
--delta; the ledger v0.20 already holds the rows of TE1B's old delta, so that delta named beside it repeats its ids and is refused by name, duplicate-term, as the region store refuses it.

THE WORLD. Three seed rows come first (the creator, the act 'create', the act 'nest'; the form needs an actor and an action in every row, so these three are the declared bootstrap, the one
place a name is used before the row that births it). Then one BIRTH row per term (actor creator, action create, object the term's id), the ledger's rows in file order (and the rows of a delta, in file
order, only where the caller names one). Then the NESTING-LINK rows: first the STANDS-ON links, COMPUTED on every run by C17's rule from the ledger rows (a term stands on each id its built_from names, in the
order the column names them; the word 'given' of the root names no term), never read from the nesting table; then the TIER links, the table's own tier rows in the table's order. A link row is: actor
creator, action 'nest' carrying ONE detail, object the child, target the parent; the detail is the axis and the word, written '<AXIS>.<WORD>' with the axis STANDS-ON or TIER. A nesting link has exactly TWO words
(C18, settled law, mtr, AWIG-CC2G): EM, a core child (the default), and NS, an edge child where the table declares one (the table v0.5 holds one, W05 bound in W06 line). Every stands-on link is EM (computed); a tier row
of the table is EM or NS, and a tier row with any other word is refused by name, word-not-EM-or-NS, the word listed beside its pair. No row of this world writes separate, touching or overlapping (the engine's reading of extents, never stored).
THE FIELDS WITH NO TIER PARENT are COMPUTED on every run: the field map is the ledger's T-A and T-B rows (each names one old field or label and where it goes), and a field with no tier parent is a
field-map term that is the child of no TIER row of the table; they are listed OPEN and the world adds no row for them beyond the computed stands-on links and the table's own tier rows. No '# UNMAPPED:' line is read.
NO STALE REPORT (AWIG-CC2G): the table stores no stands-on row (TN2 R2; the stands-on links are computed on every run), so there is nothing for the computed links to be stale against; the report and its file are retired.
A STANDS-ON ROW IN A TABLE IS REFUSED BY NAME (AWIG-CC2K, archi :9312 (a), mtr :9274 (b)): a stored stands-on row is the copy that went stale before (TN1, :9092), and the writer computes the links on every run, so a table that holds one is refused, stands-on-row-in-table, the row (its number, child and parent) and the table named, never read past and never ignored.
CYCLES: a cycle of stands-on links wholly within layer 2 is design/79 v0.31 section 2's one block (its laws cite one another in any order) and is lawful and listed; a cycle through a term of any other layer
is a STOP and is listed. A cycle of tier links is refused.
All three times of every line are one fixed constant, so two runs are byte-equal.

THE CHECKS (each can fail; the plants prove it):
  (i)    every term a birth line, every built_from id a stands-on link, every tier row of the table a tier link, each read back from its line by id;
  (ii)   no cycle on TIER; none on STANDS-ON through a term outside layer 2; layer 2's cycles listed;
  (iii)  one root on STANDS-ON (a term with no stands-on parent) and every born term reaches it;
  (iv)   every parent and every child a born term, else refused by name 'parent-not-a-row' or 'child-not-a-row' with the ids listed;
  (v)    the fields with no tier parent, computed from the table's rows and the field map, are listed OPEN and born, and the same set read back from the world's lines;
  (vi)   no line writes separate, touching or overlapping, every stands-on link is EM and every tier row of the table carries the word EM or NS, the NS rows listed;
  (vii)  two builds byte-equal;
  (viii) no term id read twice (the second line of defence behind the reading refusal duplicate-term).
Exit 0 when every check holds; 1 when one fails (listed, never fixed here); 2 when it cannot run; 3 on bad arguments.
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
METHOD = os.path.join(REPO, "planning", "method")
DEFAULT_NESTING = os.path.join(METHOD, "AWIG-TERM-NESTING-v0.5-2026-11-06.tsv")
DEFAULT_LEDGER = os.path.join(METHOD, "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")
NESTING_SHA256 = "72278070401975479fa813b6e3db837a34a14e2be13ead061854dc4ca005dbae"
LEDGER_SHA256 = "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a"
FIELD_MAP_PREFIXES = ("T-A-", "T-B-")      # the field map: the ledger rows that each name one old field or label and where it goes
DEFAULT_DELTA_GLOB_DIR = os.path.join(REPO, "planning", "evidence")
DELTA_FOLDER_PREFIX = "AWIG-TE1B-"
DELTA_NAME = "LEDGER-DELTA-rerun.tsv"

if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from tools.refound import line_form

TIME = "2026-11-02T00:00:00+00:00"
CREATOR = "creator"
CREATE = "create"
NEST = "nest"
SEEDS = (CREATOR, CREATE, NEST)
STANDS_ON = "STANDS-ON"
TIER = "TIER"
AXES = (STANDS_ON, TIER)
EM = "EM"
NS = "NS"
LINK_WORDS = (EM, NS)       # C18: a nesting link has exactly these two words; EM a core child (the default), NS an edge child
ROOT = "W01"
GIVEN = "given"
BLOCK_LAYER = "2"
NOT_WRITTEN = ("separate", "touching", "overlapping")

PARENT_NOT_A_ROW = "parent-not-a-row"
CHILD_NOT_A_ROW = "child-not-a-row"
CYCLE = "cycle"
NOT_ONE_ROOT = "not-one-root"
WORD_NOT_EM_OR_NS = "word-not-EM-or-NS"
DUPLICATE_TERM = "duplicate-term"
PIN_MISMATCH = "input-pin-mismatch"
UNKNOWN_AXIS = "unknown-axis"
STANDS_ON_ROW = "stands-on-row-in-table"
NOT_WRITTEN_FOUND = "separate-touching-or-overlapping-written"


class VocabRefused(ValueError):
    """A refusal; .name is one of the names above; .listing holds what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


# ---------------------------------------------------------------------------------------------------------------------------------- reading

def _read(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    head = None
    rows = []
    comments = []
    for line in text.split("\n"):
        if not line.strip():
            continue
        if line.startswith("#"):
            comments.append(line)
            continue
        cells = line.split("\t")
        if head is None:
            head = cells
        else:
            rows.append(dict(zip(head, cells)))
    return head, rows, comments


def find_delta():
    """The path of TE1B's OLD delta (read only). Nothing here calls it by default: the ledger v0.17 already holds that delta's rows, so naming it beside the ledger is refused by name (duplicate-term)."""
    found = sorted(d for d in os.listdir(DEFAULT_DELTA_GLOB_DIR) if d.startswith(DELTA_FOLDER_PREFIX))
    if len(found) != 1:
        raise VocabRefused("delta-not-found", "the evidence folders named %s* number %d, not 1" % (DELTA_FOLDER_PREFIX, len(found)), found)
    return os.path.join(DEFAULT_DELTA_GLOB_DIR, found[0], DELTA_NAME)


def assert_pinned(path, sha, label):
    """Refuses by name (input-pin-mismatch) a standing input whose bytes are not the pinned file's, before one byte of it is parsed."""
    with open(path, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if got != sha:
        raise VocabRefused(PIN_MISMATCH, "%s %s has the sha256 %s, the pin is %s" % (label, os.path.basename(path), got, sha), [path])


def pin_standing(ledger_path, nesting_path):
    """Asserts the hash of each input that IS a standing file (the default path), both before either is read. An input at another path is the caller's own and is not pinned."""
    for path, standing, sha, label in ((ledger_path, DEFAULT_LEDGER, LEDGER_SHA256, "the ledger"), (nesting_path, DEFAULT_NESTING, NESTING_SHA256, "the nesting table")):
        if os.path.abspath(path) == os.path.abspath(standing):
            assert_pinned(path, sha, label)


def field_map(terms):
    """The ids of the field map in term order: the ledger rows whose id begins T-A- or T-B-."""
    return [t[0] for t in terms if t[0].startswith(FIELD_MAP_PREFIXES)]


def fields_without_tier_parent(terms, nest):
    """The field-map ids that are the child of no TIER row of the table, in term order. Computed from the rows; no UNMAPPED line is read."""
    kids = set(r["child"] for r in nest if r["axis"] == TIER)
    return [i for i in field_map(terms) if i not in kids]


def read_terms(ledger_path, delta_path=None):
    """[(id, term word, layer, built_from text)] the ledger's rows in file order, then the delta's rows in file order where a delta is named. A repeated id is refused by name."""
    out = []
    seen = set()
    for path in (ledger_path,) + ((delta_path,) if delta_path else ()):
        _, rows, _ = _read(path)
        for r in rows:
            i = r["id"]
            if i in seen:
                raise VocabRefused(DUPLICATE_TERM, "the id %s is a row of two files or twice in one" % i, [i])
            seen.add(i)
            out.append((i, r["term"], r["layer"], r["built_from"]))
    return out


def read_nesting(path):
    """-> (rows, unmapped). rows: [{child, word, parent, axis, n}] in the table's order, the axis folded to TIER (a row whose axis is STANDS-ON is REFUSED by name, stands-on-row-in-table, the row, its child and parent and the table named: AWIG-CC2K); unmapped: [(id, why)] from the table's UNMAPPED lines (the tables hold none; no check reads them)."""
    head, rows, comments = _read(path)
    out = []
    for n, r in enumerate(rows, 1):
        raw = r["axis"]
        if raw.startswith(STANDS_ON):
            raise VocabRefused(STANDS_ON_ROW, "row %d of the nesting table %s is a stands-on row (child %s, parent %s): the writer computes the stands-on links on every run and a table stores none" % (
                n, os.path.basename(path), r["child"], r["parent"]), ["%s>%s" % (r["child"], r["parent"])])
        elif raw.startswith(TIER):
            ax = TIER
        else:
            raise VocabRefused(UNKNOWN_AXIS, "row %d of the table has the axis %r" % (n, raw), [raw])
        out.append({"child": r["child"], "word": r["word"], "parent": r["parent"], "axis": ax, "n": n})
    unmapped = []
    for c in comments:
        if c.startswith("# UNMAPPED:"):
            body = c[len("# UNMAPPED:"):].strip()
            i, _, why = body.partition("|")
            unmapped.append((i.strip(), why.strip()))
    return out, unmapped


# ---------------------------------------------------------------------------------------------------------------------------------- the links

def computed_stands_on(terms):
    """The STANDS-ON links, computed by C17's rule from the terms' built_from: [{child, word EM, parent, axis, n 0}] in term order and, inside a term, in the order the column names its parents
    (a repeated id once). The word 'given' names no term. An id that is a row of no file is refused by name (parent-not-a-row), every such id listed."""
    born = set(t[0] for t in terms)
    bad = sorted(set(p for t in terms for p in t[3].split() if p != GIVEN and p not in born))
    if bad:
        raise VocabRefused(PARENT_NOT_A_ROW, "%d built_from id(s) are a row of no file" % len(bad), bad)
    out = []
    for t in terms:
        seen = set()
        for p in t[3].split():
            if p == GIVEN or p in seen:
                continue
            seen.add(p)
            out.append({"child": t[0], "word": EM, "parent": p, "axis": STANDS_ON, "n": 0})
    return out


def tier_links(nest):
    """The table's own TIER rows, in the table's order."""
    return [r for r in nest if r["axis"] == TIER]


def all_links(terms, nest):
    return computed_stands_on(terms) + tier_links(nest)


# ---------------------------------------------------------------------------------------------------------------------------------- the graph checks

def find_cycle(edges):
    """edges: [(child, parent)]. -> a list of ids closing a cycle (first == last), or None. Iterative, no recursion."""
    nxt = {}
    for c, p in edges:
        nxt.setdefault(c, []).append(p)
    state = {}
    for start in sorted(nxt):
        if state.get(start):
            continue
        stack = [(start, iter(nxt.get(start, [])))]
        path = [start]
        state[start] = 1
        while stack:
            node, it = stack[-1]
            for m in it:
                s = state.get(m, 0)
                if s == 1:
                    return path[path.index(m):] + [m]
                if s == 0:
                    state[m] = 1
                    path.append(m)
                    stack.append((m, iter(nxt.get(m, []))))
                    break
            else:
                state[node] = 2
                path.pop()
                stack.pop()
    return None


def cycle_groups(edges):
    """The strongly connected groups of more than one node (or a node on itself) of the graph, each sorted, the groups in the order of their first member. Iterative (Tarjan)."""
    nxt = {}
    nodes = []
    for c, p in edges:
        for x in (c, p):
            if x not in nxt:
                nxt[x] = []
                nodes.append(x)
        nxt[c].append(p)
    index, low, on, stack, out = {}, {}, set(), [], []
    counter = 0
    for root in nodes:
        if root in index:
            continue
        work = [(root, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter
                counter += 1
                stack.append(v)
                on.add(v)
            adv = False
            while i < len(nxt[v]):
                w = nxt[v][i]
                i += 1
                if w not in index:
                    work.append((v, i))
                    work.append((w, 0))
                    adv = True
                    break
                if w in on:
                    low[v] = min(low[v], index[w])
            if adv:
                continue
            if low[v] == index[v]:
                grp = []
                while True:
                    w = stack.pop()
                    on.discard(w)
                    grp.append(w)
                    if w == v:
                        break
                if len(grp) > 1 or v in nxt[v]:
                    out.append(sorted(grp))
            if work:
                u = work[-1][0]
                low[u] = min(low[u], low[v])
    order = dict((n, k) for k, n in enumerate(nodes))
    return sorted(out, key=lambda g: min(order[x] for x in g))


def roots(edges, nodes=None):
    """The nodes (those given, else the ends of the edges) that are the child of no edge, in the order given, else sorted."""
    kids = set(c for c, _ in edges)
    if nodes is None:
        nodes = sorted(set(c for c, _ in edges) | set(p for _, p in edges))
    return [n for n in nodes if n not in kids]


def unreached(edges, nodes, root):
    """The nodes from which the root is not reached by following parents; the root reaches itself. In the order of nodes."""
    kids = {}
    for c, p in edges:
        kids.setdefault(p, []).append(c)
    seen = {root}
    stack = [root]
    while stack:
        x = stack.pop()
        for y in kids.get(x, []):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return [n for n in nodes if n not in seen]


def refuse_unborn(links, term_ids):
    """Refuses by name a parent or a child of a link that is no born term, listing every id. Parents first."""
    born = set(term_ids)
    bad_p = sorted(set(r["parent"] for r in links if r["parent"] not in born))
    if bad_p:
        raise VocabRefused(PARENT_NOT_A_ROW, "%d parent id(s) are a row of no file" % len(bad_p), bad_p)
    bad_c = sorted(set(r["child"] for r in links if r["child"] not in born))
    if bad_c:
        raise VocabRefused(CHILD_NOT_A_ROW, "%d child id(s) are a row of no file" % len(bad_c), bad_c)


def layer2_cycles(terms, edges):
    """-> (lawful, stop): the cycle groups of the stands-on edges wholly within layer 2, and the groups with a term of another layer."""
    layer = dict((t[0], t[2]) for t in terms)
    lawful, stop = [], []
    for g in cycle_groups(edges):
        (lawful if all(layer.get(x) == BLOCK_LAYER for x in g) else stop).append(g)
    return lawful, stop


def cycles_text(terms, edges):
    words = dict((t[0], t[1]) for t in terms)
    lawful, stop = layer2_cycles(terms, edges)
    lines = ["group\tkind\tmembers\tmember_names"]
    for k, (kind, gs) in enumerate((("layer 2 one block (lawful)", lawful), ("STOP: through another layer", stop)), 1):
        for n, g in enumerate(gs, 1):
            lines.append("%s%d\t%s\t%s\t%s" % ("L" if kind.startswith("layer") else "S", n, kind, " ".join(g), " | ".join(words[x] for x in g)))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------------------------------------------- the world

def world_rows(terms, nest):
    """[dict] the rows of the world in order: three seeds, a birth per term, the computed stands-on links, the table's tier links. Refuses unborn parents and children and tier words that are neither EM nor NS, by name."""
    links = all_links(terms, nest)
    refuse_unborn(links, [t[0] for t in terms])
    odd = [("%s>%s (%r)" % (r["child"], r["parent"], r["word"])) for r in tier_links(nest) if r["word"] not in LINK_WORDS]
    if odd:
        raise VocabRefused(WORD_NOT_EM_OR_NS, "%d table row(s) carry a word other than EM or NS (C18: a nesting link has these two words only), the word named beside each pair" % len(odd), odd)
    rows = [{"actor": CREATOR, "action": CREATE, "object": s} for s in SEEDS]
    rows += [{"actor": CREATOR, "action": CREATE, "object": t[0]} for t in terms]
    for r in links:
        rows.append({"actor": CREATOR, "action": line_form.Detailed(NEST, "%s.%s" % (r["axis"], r["word"])), "object": r["child"], "target": r["parent"]})
    return rows


def build(terms, nest):
    """-> (rows, table, lines). lines: one text line per row. Refuses by name (the form's refusals pass through, a LineFormRefused)."""
    rows = world_rows(terms, nest)
    table = line_form.names_to_ids(rows)
    table.require_all_born()
    lines = [line_form.encode_row(r, table, [TIME, TIME, TIME]) for r in rows]
    return rows, table, lines


def read_back(lines, table):
    """-> the rows decoded from the lines, each by its ids."""
    out = []
    for ln in lines:
        row, _, _ = line_form.decode_line(ln, table)
        out.append(row)
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

def run_checks(terms, nest):
    """-> (ok, report lines). The checks on the given inputs; a refusal while building is a failed check named in the report."""
    rep = []
    ok = True

    def verdict(label, good, detail):
        nonlocal ok
        rep.append("%s %s: %s" % (label, "yes" if good else "NO", detail))
        if not good:
            ok = False

    ids = [t[0] for t in terms]
    try:
        links = all_links(terms, nest)
        rows, table, lines = build(terms, nest)
    except (VocabRefused, line_form.LineFormRefused) as e:
        rep.append("BUILD REFUSED %s: %s" % (e.name, e.reason))
        for x in e.listing:
            rep.append("  " + str(x))
        return False, rep
    back = read_back(lines, table)
    births = [r for r in back if r["action"] == CREATE and r["object"] not in SEEDS]
    got_links = [r for r in back if isinstance(r["action"], line_form.Detailed)]
    want = ["%s>%s>%s.%s" % (r["child"], r["parent"], r["axis"], r["word"]) for r in links]
    got = ["%s>%s>%s" % (r["object"], r["target"], r["action"].extra) for r in got_links]
    n_so = sum(1 for r in links if r["axis"] == STANDS_ON)
    n_ti = len(links) - n_so
    verdict("(i) every term a birth, every built_from id a stands-on link, every tier row a tier link, each read back by id",
            [r["object"] for r in births] == ids and got == want and all(r["action"].value == NEST for r in got_links),
            "%d terms born, %d stands-on and %d tier links, %d lines" % (len(births), n_so, n_ti, len(lines)))
    so = [(r["child"], r["parent"]) for r in links if r["axis"] == STANDS_ON]
    ti = [(r["child"], r["parent"]) for r in links if r["axis"] == TIER]
    cyc = find_cycle(ti)
    verdict("(ii) no cycle on TIER", cyc is None, "%d edges%s" % (len(ti), "" if cyc is None else "; the cycle: " + " > ".join(cyc)))
    lawful, stop = layer2_cycles(terms, so)
    named = ""
    if stop:
        named = "; through another layer: " + " | ".join(" ".join(g) for g in stop)
    c1 = find_cycle(so)
    verdict("(ii) no cycle on STANDS-ON through a term outside layer 2", not stop, "%d edges; layer 2 one-block cycle groups listed: %d%s%s" % (
        len(so), len(lawful), named, "" if c1 is None or not stop else "; first cycle: " + " > ".join(c1)))
    rt = roots(so, ids)
    verdict("(iii) one root on STANDS-ON", rt == [ROOT], "roots: %s" % (", ".join(rt) or "none"))
    gone = unreached(so, ids, ROOT)
    verdict("(iii) every born term reaches W01 on stands-on", not gone, "%d of %d reach it%s" % (len(ids) - len(gone), len(ids), "" if not gone else "; not reaching: " + " ".join(gone)))
    born_ids = set(ids)
    words = dict((t[0], t[1]) for t in terms)
    field_ids = field_map(terms)
    open_ids = fields_without_tier_parent(terms, nest)
    tier_kids_back = set(r["object"] for r in got_links if r["action"].extra.startswith(TIER + "."))
    open_back = [i for i in field_ids if i not in tier_kids_back]
    verdict("(v) the fields with no tier parent, computed from the table's rows and the field map, listed OPEN, each born, the same set read back from the world's lines",
            open_ids == open_back and all(i in born_ids for i in open_ids) and len(open_ids) + sum(1 for i in field_ids if i in tier_kids_back) == len(field_ids),
            "%d of %d field-map terms (%s)" % (len(open_ids), len(field_ids), ", ".join("%s %d" % (p.rstrip("-"), sum(1 for i in open_ids if i.startswith(p))) for p in FIELD_MAP_PREFIXES)))
    for i in open_ids:
        mine = [r for r in links if r["child"] == i]
        held = ", ".join("%s %d" % (ax, sum(1 for r in mine if r["axis"] == ax)) for ax in AXES)
        rep.append("    OPEN %s | %s | the world's rows as child: %s" % (i, words[i], held))
    text = ("\n".join(lines) + "\n" + repr(back)).lower()
    written = sorted(w for w in NOT_WRITTEN if w in text)
    ns_links = [r for r in links if r["word"] == NS]
    ns_back = ["%s>%s" % (r["object"], r["target"]) for r in got_links if r["action"].extra.endswith("." + NS)]
    ems = (all(r["word"] == EM for r in links if r["axis"] == STANDS_ON) and all(r["word"] in LINK_WORDS for r in links)
           and all(r["action"].extra.endswith(("." + EM, "." + NS)) for r in got_links)
           and ["%s>%s" % (r["child"], r["parent"]) for r in ns_links] == ns_back)          # the NS rows of the table are exactly the NS lines read back
    verdict("(iv) every parent and every child a born term", True, "%d distinct parents, %d distinct children, all born" % (len(set(r["parent"] for r in links)), len(set(r["child"] for r in links))))
    verdict("(vi) no line writes separate, touching or overlapping; every stands-on link EM, every tier link EM or NS", not written and ems,
            "found: %s; NS links %d%s" % (", ".join(written) or "none", len(ns_links), (" (" + ", ".join("%s>%s" % (r["child"], r["parent"]) for r in ns_links) + ")") if ns_links else ""))
    again = build(terms, nest)[2]
    verdict("(vii) two builds byte-equal", again == lines, "%d bytes" % sum(len(ln) for ln in lines))
    seen_ids, twice = set(), []
    for i in ids:
        if i in seen_ids and i not in twice:
            twice.append(i)
        seen_ids.add(i)
    said = ("%d term ids, each once" % len(seen_ids)) if not twice else ("%d id(s) read twice: %s%s" % (len(twice), " ".join(twice[:8]), " ..." if len(twice) > 8 else ""))
    verdict("(viii) no term id read twice (a delta that repeats the ledger's rows)", not twice, said)
    rep.append("COUNTS terms %d, links %d (STANDS-ON %d, TIER %d), seeds %d, fields without a tier parent %d, root %s, layer 2 cycle groups %d" % (
        len(ids), len(links), n_so, n_ti, len(SEEDS), len(open_ids), ROOT, len(lawful)))
    return ok, rep


def _replace_built_from(terms, term_id, text):
    return [(t[0], t[1], t[2], text if t[0] == term_id else t[3]) for t in terms]


def _plant_cycle(terms, nest):
    """PLANT 1: a stands-on link from W01 to a later term (W02), on a copy: W01's built_from names W02."""
    return _replace_built_from(terms, ROOT, GIVEN + " W02"), nest


def _plant_absent_parent(terms, nest):
    """PLANT 2: a built_from naming an id that is in no file, on a copy (W02's)."""
    return _replace_built_from(terms, "W02", "W01 X-ABSENT-999"), nest


def _plant_emptied(terms, nest):
    """PLANT 3: one term's built_from emptied, on a copy (W03's), so the term stands on nothing."""
    return _replace_built_from(terms, "W03", ""), nest


ODD_WORD = "NSi"          # PLANT 4's word: near to NS and neither of the two words of C18


def _plant_odd_word(terms, nest):
    """PLANT 4: the first TIER row of the table carries a word that is neither EM nor NS (ODD_WORD), on a copy."""
    out, done = [], False
    for r in nest:
        if r["axis"] == TIER and not done:
            r = dict(r, word=ODD_WORD)
            done = True
        out.append(r)
    return terms, out


def show(terms, nest, term_id):
    """-> report lines: the birth line of one term and every link line it is the child or the parent of, each line beside its names."""
    rows, table, lines = build(terms, nest)
    if term_id not in set(t[0] for t in terms):
        raise VocabRefused("unknown-term", "%s is a row of no file" % term_id, [term_id])
    words = dict((t[0], t[1]) for t in terms)
    out = ["%s %s  id %s" % (term_id, words[term_id], line_form.id_text(table.births[term_id]))]
    for ln, r in zip(lines, rows):
        o = r["object"]
        t = r.get("target")
        if isinstance(r["action"], line_form.Detailed):
            if o == term_id or t == term_id:
                out.append("%s  <- %s %s %s (%s) %s %s (%s)" % (ln.rstrip("\n"), "link", o, words[o], "this term is the child" if o == term_id else "this term is the parent", r["action"].extra, t, words[t]))
        elif o == term_id:
            out.append("%s  <- birth of %s" % (ln.rstrip("\n"), term_id))
    return out


def run_plants(terms, nest):
    """-> (ok, report lines). The real inputs are green first; each plant must be red by its own name, else the run fails."""
    rep = []
    green, _ = run_checks(terms, nest)
    rep.append("REAL INPUTS: %s" % ("green" if green else "RED"))
    ok = green
    t1, n1 = _plant_cycle(terms, nest)
    red1, r1 = run_checks(t1, n1)
    named = [x for x in r1 if x.startswith("(ii)") and " NO:" in x]
    rep.append("PLANT 1 (a link from %s to the later term W02): %s" % (ROOT, "red" if (not red1 and named) else "STAYS GREEN OR WRONG RED"))
    rep += ["    " + x for x in named]
    ok = ok and not red1 and bool(named)
    t2, n2 = _plant_absent_parent(terms, nest)
    try:
        build(t2, n2)
        rep.append("PLANT 2 (a parent id absent): STAYS GREEN")
        ok = False
    except VocabRefused as e:
        rep.append("PLANT 2 (a parent id absent): red, refused by name %s, listing %s" % (e.name, e.listing))
        ok = ok and e.name == PARENT_NOT_A_ROW and e.listing == ["X-ABSENT-999"]
    t3, n3 = _plant_emptied(terms, nest)
    red3, r3 = run_checks(t3, n3)
    named3 = [x for x in r3 if x.startswith("(iii)") and " NO:" in x]
    two_roots = any(x.startswith("(iii) one root") and " NO:" in x and "W01, W03" in x for x in named3)
    rep.append("PLANT 3 (W03's built_from emptied): %s" % ("red" if (not red3 and two_roots) else "STAYS GREEN OR WRONG RED"))
    rep += ["    " + x for x in named3]
    ok = ok and not red3 and two_roots
    t4, n4 = _plant_odd_word(terms, nest)
    first = tier_links(n4)[0]
    try:
        build(t4, n4)
        rep.append("PLANT 4 (a tier word that is neither EM nor NS): STAYS GREEN OR WRONG RED")
        ok = False
    except VocabRefused as e:
        rep.append("PLANT 4 (a tier word that is neither EM nor NS): red, refused by name %s, listing %s" % (e.name, e.listing))
        ok = ok and e.name == WORD_NOT_EM_OR_NS and e.listing == ["%s>%s (%r)" % (first["child"], first["parent"], ODD_WORD)]
    return ok, rep


def main(argv):
    args = list(argv)
    paths = {"--nesting": DEFAULT_NESTING, "--ledger": DEFAULT_LEDGER, "--delta": None, "--write-lines": None, "--write-cycles": None, "--show": None}
    plants = False
    while args:
        a = args.pop(0)
        if a == "--plants":
            plants = True
        elif a in paths and args:
            paths[a] = args.pop(0)
        else:
            sys.stderr.write("usage: vocab_world.py [--plants] [--nesting P] [--ledger P] [--delta P] [--write-lines P] [--write-cycles P] [--show ID]\n")
            return 3
    try:
        pin_standing(paths["--ledger"], paths["--nesting"])
        terms = read_terms(paths["--ledger"], paths["--delta"])
        nest, _ = read_nesting(paths["--nesting"])
        if paths["--show"]:
            sys.stdout.write("\n".join(show(terms, nest, paths["--show"])) + "\n")
            return 0
        if plants:
            ok, rep = run_plants(terms, nest)
        else:
            ok, rep = run_checks(terms, nest)
            if ok:
                for key, make in (("--write-lines", lambda: "".join(build(terms, nest)[2])),
                                  ("--write-cycles", lambda: cycles_text(terms, [(r["child"], r["parent"]) for r in computed_stands_on(terms)]))):
                    if paths[key]:
                        with open(paths[key], "w", encoding="utf-8", newline="") as fh:
                            fh.write(make())
    except (OSError, VocabRefused, line_form.LineFormRefused, KeyError) as e:
        sys.stderr.write("cannot run: %s\n" % e)
        return 2
    sys.stdout.write("\n".join(rep) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
