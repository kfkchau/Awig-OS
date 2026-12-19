#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a driver that applies every built table of the refounding chain in order to a scratch copy of the founding
# pack, runs the labelled clearing and moving passes, lifts the result to the new written form through tools/refound/lift.py, and writes the candidate new-form founding file with the names table as a second file beside it,
# with checks that the chain is whole and the written form is well formed; it runs over a scratch copy of the pack and of the held world and never over the real record). NON-GOAL: no offensive capability. Validate by reading
# and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""new_founding.py - THE NEW FOUNDING IN FULL, STEP ONE (AWIG-REFOUND-NF1). One command; standard library plus the repo's own refound tools (table_gen.py, lift.py, line_form.py, names_audit.py), all read in place.

    python3 -I tools/refound/new_founding.py --pack PACK-COPY.json --held-world HELD-COPY.jsonl --obs-stream STREAM-COPY.txt --out DIR [--skip-own-checks] [--by-reference]
            [--q4 ..] [--paths ..] [--q3 ..] [--overrides ..] [--appendix ..] [--inventory ..] [--table2 ..]

THE BY-REFERENCE FLAG (AWIG-NF1B1, default OFF; off, every byte of every file is NF1's). The written form keeps its EIGHT pieces and its one tab before a payload; with the flag the slot after the tab holds ONE HASH, never text:
sha256:<64 hex>. A blob row's slot is the hash of its content (its object's detail). Every other payload is a JSON OBJECT, so it is a STRUCTURE whatever its leaf count (board :8780: the key path is information the slot cannot
hold): it goes WHOLE, as the payload's compact JSON, into blobs/<sha256>, the slot holds the hash, and it is LISTED in STRUCTURES.tsv for the lift (this flag converts none). No payload is a bare string or a bare value, so none is
kept in the slot as a value or moved as free text; a payload that is not a JSON object is REFUSED.
THE LEDGER FLAG (AWIG-CC1B, --ledger-rows, default OFF; off, every byte of every file is as without it; needs --by-reference). It reads the ledger v0.20, the clause table v4 (TE1E) and the operations side file (planning/method/AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv,
ONE ROW PER OPERATION NAME: the operation list), each asserted by sha256 before it is read, and writes DIR/ledger/: a COPY of the by-reference candidate with rows ADDED AT ITS END (a thing's id is the position of its birth row, so the candidate less these
rows is the candidate byte for byte). THE THINGS (the clause table's 78 and the ledger rows of the table with no clause line, AWIG-LG1 part 1) are creator's assertions citing the sealing row's form and no rule: nested in the foundation world, their table rows as rows, their English a blob by hash, one relationship row per built-from id. EACH OPERATION
(mtr :9458 (2) (5) (8): never a z row, design/82 check 4, NB1's form) is ONE ROW OF THE LAW per operation name: the act CREATE-OP by the actor of its old declaring row citing that row's rule, its rows (nest, built-from, declaration rows with their defaults, check
rows) citing the same rule; a group row of the ledger is one operation row per name, each citing its T row in its blob. No text in any row. Also written: COUNT.txt (every needed thing present as rows, read from the added rows alone), KEY-TERMS.tsv, OUTSIDE-REFS.tsv,
AMBIGUOUS-CALLS.tsv, LAW-ROWS.tsv, LAW-FALLBACKS.tsv, THEATRE.tsv, blobs. The candidate files of DIR are not touched.
THE DEFINITIONS FLAG (AWIG-DF1, --definitions, default OFF; off, every byte of every file is as without it; needs --by-reference and --ledger-rows). It reads the held parameter rows the lift lists (HELD-INTERIM.tsv of the run) and writes DIR/definitions/: a COPY of the
ledger flag's copy with ROWS ADDED AT ITS END (the same reason: a thing's id is the position of its birth row). Each held parameter (a target of the held rows) is BORN with its definition: a kind row (word 10's injective values, a named-choices dimension), a shape row
(one dot, or a tuple when a host holds two or more rows of it) and a range row whose value is the declared dot 'not stated' (mtr :9459: observed values are observations and never the range; no old row names a unit, an origin, a measure or a range for them). A dimension with no
range stated is NOT ATTACHED and holds no value, so the held values stay observations. FATES.tsv gives every held row exactly one fate: BORN-WITH-DEFINITION, or LISTED with its reason when it has no host or no value; DEFINITIONS.tsv reads each definition back with what the old rows
name; NOT-STATED.tsv lists the ranges the owner names. The module constant DF_OBSERVED_CHOICES (default False) writes the observed values as choices nested in the definition and places the held values: run once for information. No text in any row.
THE ACTOR-CLASSES FLAG (AWIG-CC5, --actor-classes, default OFF; off, every byte of every file is as without it; needs --by-reference and --ledger-rows). It reads the pack copy's actor classes (pack:actor-classes, the system class of CONST-ACTOR-CATEGORY, pack:axis-category's counterparty, the seven familiar names of pack:familiar-names with their regions), the ledger v0.20 and the term expressions v0.3 (each asserted by sha256), and writes DIR/actor-classes/: a COPY of the definitions copy (with --definitions) or of the ledger flag's copy with ROWS ADDED AT ITS END. The class things are the word things the candidate already holds (found by their NS link into their pack, never by name); each distinction A01 to A10 gets a dimension thing (kind row, dots nested in it; A02 a line of numbers, a point on the gradient, never a two-choice) and each class a declaration row (class, dot : dimension) for every reading the old region states (tags = A02, single-or-organisation = A04) or the owner's word states (A01 by placement, inside = observed, outside = asserted); every other reading is OPEN, listed with what the record holds (OPEN.tsv), and a pair of classes with no stated difference is listed for archi (EQUAL-PAIRS.tsv). No text in any row.
THE HELD-WORLD FLAG (AWIG-NF1B2, --held-world-candidate, default OFF; off, every byte of every file is as without it, and the pack's candidate is unchanged with it on). The held world copy is ONE SEQUENCE of 388 rows: it goes through
the whole table (the pack chain's combined table with H1's world lines and KY1's lines, sorted by line id), the translator, the five moves of N1 and the clears, and the lift on the SIX-KEY VIEW (actor, action, object, target, rule cited, payload:
the envelope is P2's) and is written BY REFERENCE (the form of --by-reference, always) into DIR/held/: candidate-founding.lines, candidate-names.tsv, blobs/, PAYLOAD-MOVED.tsv, PAYLOAD-MOVED-BY-KIND.tsv, STRUCTURES.tsv, HELD-INTERIM.tsv (the lift's
held parameter rows), HELD-WORLD-TRANSLATED.tsv (each of the 388 rows with the lines of its own row and of the rows cut over it), HELD-WORLD-LISTED.tsv (each row whose own row the form refuses, with the reason: translated plus listed is 388, none in
both) and HELD-UNBORN.tsv (each name with no birth and every row that uses it). No unborn name is born to make a row pass; no table is edited.
Also written with the flag: PAYLOAD-MOVED.tsv (one line per payload slot, bytes out and the blob), PAYLOAD-MOVED-BY-KIND.tsv (bytes out against bytes of the blobs written, per kind of row, with the class counts).
The candidate-founding.lines is then the by-reference file; every other file is as without the flag.
THE ROUND FLAG (AWIG-RR1A, --round, default OFF; off, every byte of every file is as without it). It turns on, for the one run, the seven switches of AWIG-TH1, TH1_BY_VALUE (the by-value constant AWIG-TH1B's rows ride on) and NB1_BIRTHS (AWIG-NB1), reads the four
line-id floors of V1, KY1, IW1 and LX1 through tg.th1_floors(last_g1), and gives the held world's candidate the held rows' own three times (L.held_times, then row_times= to L.encode_all, held lines only; the pack's lines keep the stand-in). The own checks run with the
switches on. The switches are restored when the run ends.
THE LITERAL STEP (AWIG-RR1G, --literal-step, default OFF; off, every byte of every file is as without it; --round passes it with the other switches). It acts on the HELD WORLD'S candidate only (the pack's candidates are unchanged, byte for byte): the driver calls
tg.th1_lit over the pack copy, the pack's table text as the driver builds it (without N1) and the held rows; the two lines of the pack's table that wrote a pack twin's blob and its link take th1_lit's guard (the twin's own value) in the held world's table (tg.th1_lit_guard over the
text the held world's table is made from), and its landing lines (R9000 and up, the band of G-LIT) are added to the held world's table: a held row whose value differs from the pack twin's is written with its own value. th1_lit's own checks run beside the driver's (G-LIT i to iv), its
ledger is written to held/LIT-LEDGER.txt, and the divergences it does not handle (its unhandled list) are never built here.
RE-CUT 3: the lift reads which part wrote a line by line-id ranges, and the switches grow the parts R1, R2, G1, H1 and KY1 past lift.py's constant ranges; with the flag, each of those five ranges is the first to the last line id of the part's own table in this
run (the way V1, IW1, LX1 and N1 are passed), R1, R2 and G1 to the lift in `parts` and H1 and KY1 as the held world's parts; the constants of lift.py stay as the switch-off ranges and lift.py is not edited.
THE ROUND'S FALSE FACTS REMOVED (AWIG-RR1K): --round passes OK_OWN_KINDS (T4B's value-kind lines hold only on a row whose own definition.param_kinds holds that kind for that input, so a held row with none gets none; the pack's rows always hold it) and NO LONGER passes TH1_SLOT
(G-SLOT: the founded name old-target with the detail empty on a key-bind's row, a fact the old record never held; the old empty target is an expression rule of the sort table, the target being the object itself). G-SLOT's code stays in table_gen.py; its own flag --th1-slot is unchanged.
THE HELD ENVELOPE WRITTEN (AWIG-RR1E): --round passes RR1E_ENVELOPE, ONE default-off switch of table_gen.py with two writes, each in a BAND OF ITS OWN (R9810 up for the levels, R9900 up for the envelope; never inside a part's constant range): (a) the held world's origin, source and the one signature
as rows of the held candidate (births before the sealing row, a link from each held row to its observer, its window and its source, the signed row's device report), (a2) the order of a category pack's levels where the link rows no longer stand in the list's order (the pack's candidates and the held
candidate): each such member's link carries its level, its place in the old list, as one parameter row. Every line the round wrote before stays; the pack's candidates change only by the added level rows. Off, not one byte differs. The own checks run with the switch OFF (their oracles are the earlier parts').
THE RE-HOMING FLAG (AWIG-RH1, --rehome-list FILE, default OFF; off, every byte of every file is as without it; needs --by-reference and --ledger-rows). Design/79 section 5.0: a rule with no region is a statement, refused at its decision row. It runs one pass over the last copy the run wrote (actor-classes, else definitions, else ledger) and writes DIR/rehome/: that copy with (1) the decision row of each of the 93 things of the list (tools/refound/REHOME-LIST.tsv) not written, its draft row and every other row of it staying, (2) for each statement, ONE row for each law thing its list row names and the copy holds (the draft row's actor, act and cite; the object the statement with the detail law-cited, a dash and the law thing), directly after the latest of the statement's last own row of step 1, the law's birth row and the birth row of the word law-cited, a law that is no thing of the copy listed in NO-THING.tsv, and (3) the act CREATE-OP on every row of an act kind that had the act draft-rule; every id is renumbered by the new positions. Also written: RETIRED-DECISIONS.tsv, LAW-ROWS.tsv, NO-THING.tsv, ACT-KINDS.tsv, POSITIONS.tsv and INPUTS.txt. The pass's own check (five clauses) runs with it; the other files of DIR are not touched.
"""
import argparse
import collections
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


tg = _load("awigos_refound_nf1_table_gen", "table_gen.py")
L = _load("awigos_refound_nf1_lift", "lift.py")
NA = _load("awigos_refound_nf1_names_audit", "names_audit.py")
DV = _load("awigos_refound_nf1_df1_value_check", "df1_value_check.py")          # NOTE[DF1] the value check of the definition rows: the words module's answers for a definition at its creation
keep_bytecode, sys.dont_write_bytecode = sys.dont_write_bytecode, True
try:
    from tools.constitution import row_check as RCK          # NOTE[PD1] the checker's own counting function for the dots of a value (value_dots) and its id pattern (ID_RE): imported, never written again
finally:
    sys.dont_write_bytecode = keep_bytecode
lf = L.lf

C1 = os.path.join(REPO, "planning", "evidence", "AWIG-REFOUND-C1-THE-CALL-CENSUS-THE-PAYLOAD-FIELD-CENSUS-AND-THE-PILOT-FIT-SPIKE")
DEFAULTS = {
    "q4": os.path.join(C1, "Q4.txt"),
    "paths": os.path.join(C1, "commands", "q4-paths.tsv"),
    "q3": os.path.join(C1, "commands", "q3-table.tsv"),
    "overrides": os.path.join(REPO, "tools", "refound", "papers_overrides.tsv"),
    "inventory": os.path.join(C1, "commands", "q4-paths.tsv"),
    "appendix": os.path.join(REPO, "planning", "method", "AWIG-REFOUND-PAPER-ONE-APPENDIX-A-VERSION-2.md"),
}

# (label, the flag words of its own run, True when its lines are cut over the pack, False when over the held world)
CHAIN = (
    ("T2", (), True), ("T3", ("--links",), True), ("T4", ("--inputs",), True), ("T5", ("--checks",), True), ("T6", ("--blobs",), True), ("T6B", ("--templates",), True),
    ("T4B", ("--opkeys",), True), ("O1", ("--o1",), True), ("I1", ("--i1",), True), ("B1", ("--b1",), True), ("R1", ("--r1",), True), ("R2", ("--r2",), True), ("G1", ("--g1",), True),
    ("H1", ("--h1",), False), ("V1", ("--v1",), True), ("KY1", ("--ky1",), False), ("IW1", ("--iw1",), True), ("LX1", ("--lx1",), True),
    ("N1", ("--opkeys", "--o1", "--i1", "--b1", "--r1", "--r2", "--g1", "--names"), True),
)
CHAIN_LABELS = tuple(c[0] for c in CHAIN)
SWITCHES = (("R4_ORDER", True), ("N1_E5_AS_DRAFTED", True), ("N1_E6_ON", True))
INTERIM_ACTS = tuple(L.INTERIM_ACTS)
INTERIM_KEYS = tuple(L.LIFTED_KEYS)
SCRATCH_PREFIXES = ("label:", "param:", "class:", "verdict:", "check-key:")
STRIP_PREFIXES = tuple(NA.ROLE_PREFIXES)
HELD_TAG = "HELD-PARAM"
DECLARED_FORWARD = ("PC_RUNTIME", "FOUND-STORE", "CREATE-OP", "CAP-IS-LAW", "BOOT-INT", "ROOT-NEG-6")      # the names the declared exceptions E1, E2, E3, E5 and E6 use before they exist


class Refused(Exception):
    pass


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def write_text(path, text):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_bytes(path, data):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)


def mask(s):
    return L.mask(s) if isinstance(s, str) else s


def read_bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


LINE_ID = re.compile(r"^R(\d+) ")


def table_ids(text):
    return [int(m.group(1)) for ln in text.split("\n") for m in [LINE_ID.match(ln)] if m]


@contextlib.contextmanager
def switches(on):
    """The three default-off constants of table_gen.py set to `on` for the block and restored after."""
    saved = dict((k, getattr(tg, k)) for k, _v in SWITCHES)
    try:
        for k, v in SWITCHES:
            setattr(tg, k, v if on else False)
        yield
    finally:
        for k, v in saved.items():
            setattr(tg, k, v)


ROUND_SWITCHES = tuple(k for k in tg.TH1_SWITCHES if k != "TH1_SLOT") + ("NB1_BIRTHS", "OK_OWN_KINDS", "RR1E_ENVELOPE", "RR1M_CHECKS")         # AWIG-RR1A: the constants of table_gen.py the round flag sets (TH1's switches, TH1_BY_VALUE, NB1_BIRTHS); AWIG-RR1K: TH1_SLOT (G-SLOT) is no longer one of them (its code stays in table_gen.py; the old empty target is an expression rule, never a fact row) and OK_OWN_KINDS is (T4B's value-kind lines keyed on the held row's own definition); ten with AWIG-RR1E's RR1E_ENVELOPE (the held envelope written and the levels' order, two writes of one switch)


@contextlib.contextmanager
def round_on(on):
    """AWIG-RR1A: the ten round constants of table_gen.py set True for the block when `on`, and restored as they stood after it (an exception included). Off, nothing is touched."""
    saved = dict((k, getattr(tg, k)) for k in ROUND_SWITCHES)
    try:
        if on:
            for k in ROUND_SWITCHES:
                setattr(tg, k, True)
        yield
    finally:
        for k, v in saved.items():
            setattr(tg, k, v)


RR1E_BANDS = {}          # AWIG-RR1E: the line-id spans (first id, last id) of the levels' lines and the envelope's lines of this run, recorded by capture_rr1e_bands() from the two plans; empty when the switch is off


@contextlib.contextmanager
def capture_rr1e_bands():
    """AWIG-RR1E: for the block (only with the switch on), the first and last line id each of tg.i1_plan (the levels' lines) and tg.rr1e_plan (the envelope's lines) returns is recorded in RR1E_BANDS, for the check that they stand in their own bands. Restored after."""
    RR1E_BANDS.clear()
    orig = {}
    if tg.RR1E_ENVELOPE:
        orig = {"i1_plan": tg.i1_plan, "rr1e_plan": tg.rr1e_plan}

        def wrap_i1(*a, **k):
            p = orig["i1_plan"](*a, **k)
            if p.get("band_first"):
                RR1E_BANDS["levels"] = (p["band_first"], p["band_last"])
            return p

        def wrap_rr(*a, **k):
            p = orig["rr1e_plan"](*a, **k)
            RR1E_BANDS["envelope"] = (p["first_id"], p["last_id"])
            return p
        tg.i1_plan, tg.rr1e_plan = wrap_i1, wrap_rr
    try:
        yield RR1E_BANDS
    finally:
        for k, v in orig.items():
            setattr(tg, k, v)


ROUND_CHAIN_PARTS = ("R1", "R2", "G1")          # AWIG-RR1A re-cut 3: the chain parts whose constant ranges (lift.py CHAIN_PARTS) the round's tables outgrow
BASE_CHAIN_PARTS = L.CHAIN_PARTS                # the constants as lift.py holds them (lift.part_of reads the ranges a caller passes before them: AWIG-LF1)


@contextlib.contextmanager
def capture_part_tables():
    """AWIG-RR1A re-cut 3: for the block, the table text each of tg.render_r1_table, render_r2_table and render_g1_table returns is read for its line ids. -> a dict label -> [first id, last id, count of ids, calls].
    The chain renders each of the three once; the caller checks that."""
    got, orig = {}, {}
    for label, fn in (("R1", "render_r1_table"), ("R2", "render_r2_table"), ("G1", "render_g1_table")):
        orig[fn] = getattr(tg, fn)

        def make(label, f):
            def wrapped(*args, **kw):
                text = f(*args, **kw)
                ids = table_ids(text)
                prev = got.get(label)
                got[label] = [min(ids), max(ids), len(set(ids)), (prev[3] if prev else 0) + 1] if ids else [0, 0, 0, (prev[3] if prev else 0) + 1]
                return text
            return wrapped
        setattr(tg, fn, make(label, orig[fn]))
    try:
        yield got
    finally:
        for fn, f in orig.items():
            setattr(tg, fn, f)


def round_chain_parts(ranges):
    """AWIG-RR1A re-cut 3: R1, R2 and G1 as (first id, last id, name), the form lift_rows takes a part, from the line ids of each part's own table in this run."""
    return tuple((ranges[n][0], ranges[n][1], n) for n in ROUND_CHAIN_PARTS)


def held_parts(ctx, a):
    """AWIG-RR1A re-cut 3: the held world's parts H1 and KY1. Off: the constants (HELD_PARTS). With the flag: the first to last line id of each part's own table in this run (held_world_table keeps them on the context)."""
    if getattr(a, "round", False):
        hr = ctx.held_ranges
        return tuple((hr[n][0], hr[n][1], n) for n in ("H1", "KY1"))
    return HELD_PARTS


def part_ranges_check(rows):
    """AWIG-RR1A re-cut 3, stop (i): rows [(label, first id, last id, count of ids)] taken from the run's own tables. Each part's ids form ONE run (last - first + 1 = count), the parts stand disjoint and in order of their first id,
    and no id of a part stands in a band of its own (TH1's G-LIT from 9000, TH1B's from 9400, NB1's from 9800; the lift reads none of them as a part). The constants are printed beside each range for the five parts the round moves. -> (ok, [lines])."""
    consts = dict((n, (a_, b_)) for a_, b_, n in BASE_CHAIN_PARTS)
    for a_, b_, n in HELD_PARTS:
        consts[n] = (a_, b_)
    probs, lines, prev = [], [], None
    for label, lo, hi, n in sorted(rows, key=lambda r: r[1]):
        one_run = (hi - lo + 1 == n)
        c = consts.get(label)
        lines.append("%s  %-4s R%d to R%d (%d ids)%s%s" % ("PASS" if one_run and hi < tg.TH1_LIT_FIRST else "RED ", label, lo, hi, n, "" if one_run else "  NOT ONE RUN (%d ids in a span of %d)" % (n, hi - lo + 1),
                                                          ("  constant R%d to R%d%s" % (c[0], c[1], " (equal)" if c == (lo, hi) else " (the round's range differs)")) if c else ""))
        if not one_run:
            probs.append("%s: its ids do not form one run" % label)
        if hi >= tg.TH1_LIT_FIRST:
            probs.append("%s: R%d stands in a band (from R%d)" % (label, hi, tg.TH1_LIT_FIRST))
        if prev is not None and lo <= prev[2]:
            probs.append("%s R%d..R%d shares ids with or stands before %s R%d..R%d" % (label, lo, hi, prev[0], prev[1], prev[2]))
        prev = (label, lo, hi)
    return (not probs), lines + ["RED  " + p for p in probs]


# ------------------------------------------------------------------------------------------------------------------------------------- the clause of archi :8542
def ranges_check(ranges):
    """ranges: [(label, first id, last id, count)] in chain order. -> (problems, lines). The line-id ranges are DISJOINT and IN ORDER, every gap is PRINTED, a gap is not red."""
    problems, lines = [], []
    prev = None
    for label, lo, hi, n in ranges:
        lines.append("  %-4s R%d to R%d (%d ids)" % (label, lo, hi, n))
        if prev is not None:
            if lo <= prev[2]:
                problems.append("%s R%d..R%d shares ids with or stands before %s R%d..R%d" % (label, lo, hi, prev[0], prev[1], prev[2]))
            elif lo > prev[2] + 1:
                lines.append("  GAP after %s (R%d) before %s (R%d): R%d to R%d free (%d ids), not red" % (prev[0], prev[2], label, lo, prev[2] + 1, lo - 1, lo - prev[2] - 1))
        prev = (label, lo, hi)
    return problems, lines


def chain_whole_check(ran, ranges):
    """(i) THE CHAIN IS WHOLE, first part: every flag of the chain ran once in this run and its own checker was green; the ranges are disjoint and in order. -> (ok, [lines])."""
    probs, lines = [], []
    missing = [c for c in CHAIN_LABELS if c not in ran]
    if missing:
        probs.append("the table(s) %s did not run in this run" % ", ".join(missing))
    for label in CHAIN_LABELS:
        if label in ran and ran[label]["code"] not in (0, 3):
            probs.append("%s: its own checker is red (exit %d, %d RED lines)" % (label, ran[label]["code"], ran[label]["red"]))
        elif label in ran and ran[label]["red"]:
            probs.append("%s: %d RED line(s) in its report" % (label, ran[label]["red"]))
    rp, rl = ranges_check(ranges)
    probs += rp
    lines += ["RED  " + p for p in probs] if probs else ["PASS  all %d tables ran once in this run (%s), each own checker green; line-id ranges disjoint and in order" % (len(ran), " ".join(CHAIN_LABELS))]
    lines += rl
    return (not probs), lines


# ------------------------------------------------------------------------------------------------------------------------------------- the context and the combined table
class Context(object):
    def __init__(self, args):
        self.a = args
        self.pack = args.pack
        self.pack_sha = tg.sha256_of(self.pack)
        with open(self.pack, "rb") as fh:
            self.doc = tg.translate.load_pack_bytes(fh.read())
        res = tg.papers.build(args.q4, args.paths, args.q3, args.overrides, 359, 737, check_rulings=True)
        self.app_rows, app_counts = tg.read_appendix(args.appendix)
        lines = tg.first_half(res, self.app_rows, app_counts)
        self.t2_entries = tg.make_plan(self.doc, lines, master_form=True)
        self.table2 = tg.b1_read_table2(args.table2, self.app_rows)

    def common_argv(self):
        a = self.a
        return ["--pack", a.pack, "--q4", a.q4, "--paths", a.paths, "--q3", a.q3, "--overrides", a.overrides, "--appendix", a.appendix, "--inventory", a.inventory, "--table2", a.table2, "--apply-check-rulings"]


@contextlib.contextmanager
def capture_b1_plan():
    """B1's plan alone, a thin call of the table tool's one capture (kl1_capture_plans). -> {'plan', 'calls'}."""
    with tg.kl1_capture_plans(("B1",)) as got:
        yield got["B1"]


def build_pack_table(ctx, scratch):
    """The combined table of the pack, without N1. -> dict(text, early, pieces, plans, last_g1, prev_g1, b1_plan, problems)."""
    with tg.kl1_capture_plans() as bp, capture_part_tables() as tabs:
        c = tg.v1_chain(ctx.doc, ctx.t2_entries, ctx.app_rows, ctx.table2, ctx.a.table2, ctx.pack, ctx.a.inventory, os.path.join(scratch, "g1-prev"))
    if sorted(tabs) != sorted(ROUND_CHAIN_PARTS) or any(v[3] != 1 for v in tabs.values()):
        raise Refused("the chain rendered the tables of R1, R2 and G1 %s times, it owes each exactly once" % dict((k, v[3]) for k, v in tabs.items()))
    early, last_g1, prev = c["early"], c["last_id"], c["prev"]
    problems = []
    fl = tg.th1_floors(last_g1) if getattr(ctx.a, "round", False) else {"V1": tg.V1_AFTER_H1, "IW1": tg.IW1_AFTER_KY1, "LX1": tg.LX1_AFTER_IW1}          # AWIG-RR1A: the floors move by the growth the switches add before them
    vp = tg.v1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["V1"]) + 1)
    ip = tg.iw1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["IW1"]) + 1)
    try:
        blobs = tg.kl1_captured_blobs(ctx.doc, bp, ip)
    except tg.Refusal as e:
        raise Refused(str(e))
    lp = tg.lx1_plan(ctx.doc, prev, ctx.app_rows, max(last_g1, fl["LX1"]) + 1, blobs)
    comp = tg.compose_pack_table(ctx.doc, ctx.app_rows, early, vp, ip, lp)          # the one function that composes this table; th1_pack_table calls it too (board :12030)
    text, pieces, plans = comp["text"], comp["pieces"], comp["plans"]
    problems += tg.check_v1_table_text(pieces["V1"], vp, ctx.app_rows) + tg.v1_generation_conservation(vp)
    problems += tg.check_iw1_table_text(pieces["IW1"], ip, ctx.app_rows) + tg.iw1_generation_conservation(ip)
    problems += tg.check_lx1_table_text(pieces["LX1"], lp, ctx.app_rows) + tg.lx1_generation_conservation(lp)
    if "VW1" in pieces:
        problems += tg.check_vw1_table_text(pieces["VW1"], plans["VW1"], ctx.app_rows) + tg.vw1_generation_conservation(plans["VW1"])
    if "PL1" in pieces:          # AWIG-SW6E-PIV-B: the place rows of the definitions that give their founded thing a place from an input
        problems += tg.check_pl1_table_text(pieces["PL1"], plans["PL1"], ctx.app_rows) + tg.pl1_generation_conservation(plans["PL1"])
    return {"text": text, "early": early, "pieces": pieces, "plans": plans, "last_g1": last_g1, "prev_g1": prev, "b1_plan": bp["B1"]["plan"], "problems": problems, "ranges": dict((k, tuple(v[:3])) for k, v in tabs.items())}


def own_checks(ctx, out_dir, skip):
    """The own checker of each of the nineteen tables, by its own flag with --run, in this process: -> ({label: {code, pass, red, ids}}, report text). Every flag with the three switches OFF, the names flag with them ON."""
    ran, rep = {}, []
    if skip:
        return ran, "OWN CHECKS SKIPPED (--skip-own-checks)\n"
    a = ctx.a
    for label, flags, _pack in CHAIN:
        d = os.path.join(out_dir, "own", label)
        argv = ctx.common_argv() + ["--out", d] + list(flags)
        if label == "H1":
            argv += ["--held-world", a.held_world, "--obs-stream", a.obs_stream]
        if label == "KY1":
            argv += ["--held-world", a.held_world]
        argv += ["--run"]
        buf = io.StringIO()
        with switches(label == "N1"), contextlib.redirect_stdout(buf):
            code = tg.main(argv)
        rp = os.path.join(d, "RUN-REPORT.txt")
        text = read_text(rp) if os.path.isfile(rp) else ""
        npass = len(re.findall(r"^PASS ", text, flags=re.M))
        reds = re.findall(r"^RED .*$", text, flags=re.M)
        tp = os.path.join(d, "TABLE.txt")
        ids = table_ids(read_text(tp)) if os.path.isfile(tp) else []
        ran[label] = {"code": code, "pass": npass, "red": len(reds), "ids": (min(ids), max(ids), len(set(ids))) if ids else None}
        rep.append("%-4s %-60s exit %d  PASS %3d  RED %d  ids %s" % (label, " ".join(flags) or "(the first half)", code, npass, len(reds), ("R%d to R%d (%d)" % ran[label]["ids"]) if ids else "-"))
        for r in reds:
            rep.append("       " + mask(r)[:240])
    return ran, "\n".join(rep) + "\n"


# ------------------------------------------------------------------------------------------------------------------------------------- the passes after the translator
def apply_clears(doc_out, build):
    """The clearing passes of B1, V1 and IW1 (each removes a container its own drops emptied). -> (the cleared copy, [{part, row, object, dropped}])."""
    recs, cur = [], doc_out
    for part, fn, plan in (("B1", tg.b1_clears, build["b1_plan"]), ("V1", tg.v1_clears, build["plans"]["V1"]), ("IW1", tg.iw1_clears, build["plans"]["IW1"])):
        cur, r = fn(cur, plan)
        for x in r:
            x = dict(x)
            x["part"] = part
            recs.append(x)
    return cur, recs


# ------------------------------------------------------------------------------------------------------------------------------------- the lift and the candidate
def strip_name(name):
    if name in INTERIM_ACTS:
        return name
    return NA.stripped(name)


KIND_PART = "LX1"          # the part of the table whose found-name lines are the kind function's births (KL1): the table tool's one function of the kind rows writes every found-name line of that part


def kept_names(table, meta, origin, parts):
    """The names the finished copy keeps with their prefix (AWIG-KL1 version 3 part 1): each class that the table tool's kind function bears, told by the PART of the table that wrote its birth line (KIND_PART) and by the class: prefix the function
    gives its names, never by a list of names. -> a set of names."""
    out = set()
    for name, p in table.births.items():
        pre = meta[p - 1].get("pre") if 0 < p <= len(meta) else None
        line = origin[pre]["line"] if pre is not None and origin[pre] else None
        if line and L.part_of(line, parts) == KIND_PART and isinstance(name, str) and name.startswith(tg.CLASS_PREFIX):
            out.add(name)
    return out


def lift_candidate(rows_in, trail, moves, old_rows, parts, held_rows=None):
    """The lift of S6 over the moved output, then the exclusion of the rows it HOLDS as interim parameter rows; ids by position in the rows that stand. held_rows: None, or the held world's rows as the file holds them (the round flag):
    each line then carries its held row's own three times. -> dict."""
    origin = L.origins_from_trail(trail, len(rows_in), moves)
    lifted = L.lift_rows(rows_in, origin, parts, old_rows, "NF1")
    keep = [k for k, m in enumerate(lifted.meta) if m["tag"] != HELD_TAG]
    held = [(k, lifted.meta[k], lifted.rows[k]) for k, m in enumerate(lifted.meta) if m["tag"] == HELD_TAG]
    why = dict(lifted.books["held-param"])
    rows = [lifted.rows[k] for k in keep]
    meta = [lifted.meta[k] for k in keep]
    table, unborn = L.build_names(rows)
    for r in rows:
        for f in L.FIELDS:
            v = r.get(f)
            if isinstance(v, L.PD):
                for x in v.extra:
                    if isinstance(x, L.Ref) and not table._candidates(x.name) and x.name not in unborn:
                        unborn.append(x.name)
    fin = L.finalize(rows, table)
    rt = L.held_times(meta, origin, held_rows) if held_rows is not None else None          # AWIG-RR1A (AWIG-TH3's note): each held line takes its held row's own three times; None keeps the stand-in
    lines, failures = L.encode_all(fin, table, row_times=rt)
    return {"origin": origin, "lifted": lifted, "keep": keep, "held": held, "held_why": why, "rows": rows, "meta": meta, "table": table, "unborn": unborn, "final": fin, "lines": lines, "failures": failures,
            "kept": kept_names(table, meta, origin, parts)}


def names_file(cand):
    """-> (text of candidate-names.tsv, groups {stripped name: [(id, full name)]} for the names that fall to one). One line for every thing a row births, in id order; NO id is merged."""
    table = cand["table"]
    pos = sorted(table.births.items(), key=lambda kv: kv[1])
    out, by = [], collections.OrderedDict()
    kept = cand.get("kept", ())
    for name, p in pos:
        s = name if name in kept else strip_name(name)          # a class the kind function bears keeps its prefix (KL1); every other name is stripped as before
        out.append("%s\t%s\n" % (table.id_of(name), s))
        by.setdefault(s, []).append((table.id_of(name), name))
    groups = collections.OrderedDict((s, v) for s, v in by.items() if len(v) > 1)
    return "".join(out), groups


def groups_text(groups):
    out = ["name_after_the_cut\tids\tfull_names (a thing in two roles or two things sharing a word: not decided here; no id is merged)\n"]
    for s, v in groups.items():
        out.append("%s\t%s\t%s\n" % (mask(s), " ".join(i for i, _n in v), " | ".join(mask(n) for _i, n in v)))
    return "".join(out)


def held_text(cand, parts, trail):
    """HELD-INTERIM.tsv: every interim parameter row the lift holds, class HELD, with its writing line, the part, the source row (the old position of the row the line is cut over, from the trail), the row and the reason."""
    ins = dict((r["new_row"], r) for r in trail[1:] if r["kind"] == "insert")
    out = ["class\ttranslated_position\twriting_line\tpart\tsource_old_row\trow\tpayload\treason\n"]
    for k, meta, row in cand["held"]:
        o = cand["origin"][meta["pre"]]
        rec = ins.get(o["out"])
        src = rec["old_row"] if rec else "-"
        r = dict((c, L.plain(row.get(c)) if row.get(c) is not None else None) for c in L.COLUMNS)
        out.append("HELD\t%d\t%s\t%s\t%s\t%s\t%s\t%s\n" % (o["out"], o["line"] or "-", L.part_of(o["line"], tuple(parts)) or "?", src, mask(json.dumps(r, ensure_ascii=False)),
                                                           mask(json.dumps(row.get("payload"), ensure_ascii=False)), mask(cand["held_why"].get(meta["pre"], ""))))
    return "".join(out)


def positions_text(cand):
    out = ["final\toutput\told\tkind\tline\tchanged_by\n"]
    for k, m in enumerate(cand["meta"], 1):
        o = cand["origin"][m["pre"]] if m["pre"] is not None else None
        out.append("%d\t%s\t%s\t%s\t%s\t%s\n" % (k, o["out"] if o else "-", (o["old"] if o and o["old"] is not None else "-"), m["tag"], (o["line"] if o and o["line"] else "-"),
                                                  ",".join(o["changed"]) if o and o["changed"] else "-"))
    return "".join(out)


def blob_files(cand):
    """{sha256 hex: content bytes} for every blob row that stands: the object's one detail is sha256:<hex> and the payload holds the content."""
    out = {}
    for r in cand["rows"]:
        o = r.get("object")
        if isinstance(o, lf.Detailed) and isinstance(o.extra, str) and o.extra.startswith(L.HASH_PREFIX):
            c = (r.get("payload") or {}).get(L.K_CONTENT)
            if isinstance(c, str):
                out[o.extra[len(L.HASH_PREFIX):]] = c.encode("utf-8")
    return out


# ------------------------------------------------------------------------------------------------------------------------------------- the checks of the candidate (each written apart from the lift)
def split_line(ln):
    head, tab, pay = ln.rstrip("\n").partition("\t")
    return head.split(" "), (pay if tab else None)


def scan_payload(payload):
    """Every string key and value of a payload, a blob's `content` text left out."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                out.append(k)
                if k == L.K_CONTENT and isinstance(v, str):
                    continue
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str):
            out.append(x)
    walk(payload)
    return out


def check_ii_lift(row_lines, names_lines, decoded, kept=()):
    """(ii) THE LIFT RAN. -> (ok, [lines]). No interim act, no interim word in a payload, no scratch prefix in a payload, in a name or beside a parameter name, no parameter row; every id z. and base62."""
    probs = []
    acts = collections.Counter(r["action"] for r in decoded if r.get("action") in INTERIM_ACTS)
    if acts:
        probs.append("interim acts left: %s" % dict(acts))
    keys, prefixed = collections.Counter(), []
    for i, ln in enumerate(row_lines, 1):
        _head, pay = split_line(ln)
        if pay is not None:
            obj = json.loads(pay)
            if isinstance(obj, dict):
                act = L.plain(decoded[i - 1].get("action")) if decoded[i - 1].get("action") is not None else None
                if act is not None and not isinstance(act, str) and hasattr(act, "value"):
                    act = act.value
                for k in obj:
                    if k in INTERIM_KEYS and isinstance(act, str) and L.interim_here(act, k):
                        keys[k] += 1
            for s in scan_payload(obj):
                if any(s.startswith(p) for p in SCRATCH_PREFIXES):
                    prefixed.append((i, s[:40]))
    if keys:
        probs.append("interim payload words left: %s" % dict(keys))
    if prefixed:
        probs.append("scratch prefix in a payload at %d place(s), first %s" % (len(prefixed), prefixed[:2]))
    pre = [ln.split("\t", 1)[1].rstrip("\n") for ln in names_lines if any(ln.split("\t", 1)[1].startswith(p) for p in STRIP_PREFIXES) and ln.split("\t", 1)[1].rstrip("\n") not in kept]          # a name in `kept` is a class the kind function bears (KL1)
    if pre:
        probs.append("role prefix in %d name(s) of the names file, first %s" % (len(pre), pre[:2]))
    par = [r for r in decoded if r.get("action") == L.PARAMETER or (isinstance(r.get("target"), str) and r["target"].startswith(tg.PARAM_PREFIX) and r.get("action") in INTERIM_ACTS)]
    if par:
        probs.append("%d interim parameter row(s) or row(s) with an interim act on a parameter name" % len(par))
    bad = [ln.split("\t", 1)[0] for ln in names_lines if not re.match("^(?:%s)$" % lf.ID_PATTERN, ln.split("\t", 1)[0])]
    if bad:
        probs.append("ids that are not z. and base62: %s" % bad[:3])
    return (not probs), (["RED  " + p for p in probs] if probs else ["PASS  %d row lines: no interim act, no interim word in a payload, no scratch prefix in a payload or in the %d names, no parameter row, every id z. and base62" % (len(row_lines), len(names_lines))])


def check_ids_by_position(cand, names_lines):
    """Every id is z. and the base62 of the one-based position of the FIRST row that births the name (oracle_base62 of the lift; the first row is read from the rows that stand); the bootstrap is z.1 to z.7."""
    first = {}
    for i, r in enumerate(cand["rows"], 1):
        o = L.creating_object(r)
        if isinstance(o, str):
            first.setdefault(o, i)
    table = cand["table"]
    probs = []
    for name, p in table.births.items():
        if first.get(name) != p:
            probs.append("%s is born at %s, the first row is %s" % (mask(name), p, first.get(name)))
        elif not any(table.id_of(name) == f + L.oracle_base62(p) for f in lf.ID_FAMILIES):
            probs.append("%s: id %s is not the base62 of %d" % (mask(name), table.id_of(name), p))
    got = [cand["table"].names.get(p) for p in range(1, 8)]
    if got != list(L.BOOTSTRAP):
        probs.append("the bootstrap z.1 to z.7 is %s" % got)
    if len(names_lines) != len(table.births):
        probs.append("the names file holds %d lines for %d births" % (len(names_lines), len(table.births)))
    return (not probs), (["RED  " + p for p in probs[:8]] if probs else ["PASS  %d ids are z. and base62 by position in the final order (the first row that births each name); z.1 to z.7 are the bootstrap" % len(table.births)])


def check_iii_wellformed(row_lines, names_lines, table, n_expected):
    """(iii) WELL FORMED. -> (ok, [lines], decoded rows)."""
    probs, decoded, used = [], [], set()
    for i, ln in enumerate(row_lines, 1):
        try:
            row, times, chain = lf.decode_line(ln, table)
        except lf.LineFormRefused as e:
            probs.append("line %d does not decode: %s" % (i, e.name))
            decoded.append({"action": None})
            continue
        decoded.append(row)
        head, _pay = split_line(ln)
        if chain is not None or len(times) != 3 or len(head) != 8:
            probs.append("line %d: %d pieces, %d times, chain %s" % (i, len(head), len(times), chain))
        for f in ("actor", "action"):
            if row.get(f) is None:
                probs.append("line %d has no %s" % (i, f))
        for piece in head[:5]:
            for m in re.finditer(lf.ID_PATTERN, piece):
                used.add(m.group(0))
        _p = split_line(ln)[1]
        if "\t" in ln.rstrip("\n").partition("\t")[2]:
            probs.append("line %d holds a second tab" % i)
    if len(row_lines) != n_expected:
        probs.append("%d row lines, %d expected" % (len(row_lines), n_expected))
    ids = [ln.split("\t", 1)[0] for ln in names_lines]
    if len(set(ids)) != len(ids):
        probs.append("an id stands twice in the names file")
    missing = sorted(used - set(ids))
    if missing:
        probs.append("%d id(s) a row uses are not in the names file: %s" % (len(missing), missing[:4]))
    return (not probs), (["RED  " + p for p in probs[:12]] if probs else ["PASS  %d row lines decode through lf.decode_line, each of 8 pieces, three times, no chain piece, no text but payload; the names file (%d lines) holds all %d ids the rows use" % (len(row_lines), len(names_lines), len(used))]), decoded


def check_blobs(cand, blobs):
    """Every blob row's one detail is the sha256 of its content, and the folder holds one file per hash."""
    probs = []
    n = 0
    for r in cand["rows"]:
        o = r.get("object")
        if isinstance(o, lf.Detailed) and isinstance(o.extra, str) and o.extra.startswith(L.HASH_PREFIX):
            n += 1
            c = (r.get("payload") or {}).get(L.K_CONTENT)
            if not isinstance(c, str) or hashlib.sha256(c.encode("utf-8")).hexdigest() != o.extra[len(L.HASH_PREFIX):]:
                probs.append("a blob row whose detail is not the sha256 of its content")
    return (not probs), (["RED  " + p for p in probs[:4]] if probs else ["PASS  %d blob rows, each detail the sha256 of its content; %d distinct files in the blob folder" % (n, len(blobs))])


def order_check(rows):
    """The names order check (N1's) over the moved output with the three switches as the caller has them. -> (violations, used)."""
    return tg.n1_violations(rows)


def e6_against_r1(rout_unmoved, r1_early_rows_fn=None):
    """E6 against R1's declared early-cited set. R1's own order check (table_gen.r1_order_findings, bootstrap empty so nothing is declared) finds, in the translator's output, every rule cited before its decision row; the cites by an approve-rule row
    are compared with E6's triples, and E6's rule with R1_BOOTSTRAP. -> (problems, found {(rule, object)})."""
    viol, early, _dec = tg.r1_order_findings(rout_unmoved, None, bootstrap=())
    found = set()
    for rule, js in early.items():
        for j in js:
            r = rout_unmoved[j]
            if r.get("action") == tg.APPROVE_ACT:
                found.add((rule, r.get("object")))
    want = set((tg.N1_E6[0], o) for o in tg.N1_E6[2])
    probs = []
    if found != want:
        probs.append("R1 finds the approve-rule early cites %s, E6 holds %s" % (sorted(found), sorted(want)))
    if tg.N1_E6[0] not in tg.R1_BOOTSTRAP:
        probs.append("E6's rule %s is not in R1_BOOTSTRAP" % tg.N1_E6[0])
    if tg.N1_E6[1] != tg.APPROVE_ACT:
        probs.append("E6's action %s is not R1's approval act %s" % (tg.N1_E6[1], tg.APPROVE_ACT))
    return probs, found


def size_figures(cand, rows_in, pack_path, held_path, blobs, trail_rows_in, old_rows):
    """The size report: bytes of the candidate (with the stand-in times and without), with the blob content and with the blobs by reference, against the pack file and the held world file, and the payload share by kind of row."""
    lines = [x for x in cand["lines"] if x]
    time_bytes = 3 * (1 + L.time_codec.LEFT_WIDTH + L.time_codec.RIGHT_WIDTH)
    total = sum(len(x.encode("utf-8")) for x in lines)
    without_times = total - len(lines) * time_bytes
    by_tag = collections.OrderedDict()
    blob_payload = 0
    for ln, m in zip(cand["lines"], cand["meta"]):
        if ln is None:
            continue
        b = len(ln.encode("utf-8")) - time_bytes
        head, tab, pay = ln.rstrip("\n").partition("\t")
        e = by_tag.setdefault(m["tag"], [0, 0, 0, 0])
        e[0] += 1
        e[1] += b
        e[2] += len(pay.encode("utf-8")) + (1 if tab else 0)
        if m["tag"] == "BLOB" and tab:
            c = (json.loads(pay) or {}).get(L.K_CONTENT)
            if isinstance(c, str):
                blob_payload += len(pay.encode("utf-8")) + 1
                e[3] += len(pay.encode("utf-8")) + 1
    by_ref = without_times - blob_payload
    # the payload of the translated rows before the lift, by the kind of row they became (the rows that stand)
    old_pay = collections.Counter()
    for m in cand["meta"]:
        if m["pre"] is not None:
            p = rows_in[m["pre"]].get("payload")
            if p:
                old_pay[m["tag"]] += len(json.dumps(p, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    new_pay = dict((t, v[2]) for t, v in by_tag.items())
    removed = collections.OrderedDict()
    tot_old = sum(old_pay.values())
    for t in sorted(old_pay, key=lambda t: -old_pay[t]):
        removed[t] = (old_pay[t], new_pay.get(t, 0))
    out = ["SIZE REPORT of the candidate (%s)" % L.STAND_IN_NOTE]
    out.append("  row lines %d ; bytes %d ; without the stand-in times %d ; the blob content in the payloads %d bytes" % (len(lines), total, without_times, blob_payload))
    out.append("  BOTH FIGURES (board :8549 (8)): WITH the blob content %d bytes ; WITH THE BLOBS BY REFERENCE (the content only in the blob folder, the row keeps its hash) %d bytes" % (without_times, by_ref))
    pk, hw = os.path.getsize(pack_path), os.path.getsize(held_path)
    out.append("  against the pack file %d bytes: with the content %.2f%%, by reference %.2f%% ; against the held world file %d bytes: with the content %.2f%%, by reference %.2f%%" % (
        pk, 100.0 * without_times / pk, 100.0 * by_ref / pk, hw, 100.0 * without_times / hw, 100.0 * by_ref / hw))
    out.append("  the translated rows of the candidate as compact JSON: %d bytes ; the old pack's rows as compact JSON: %d bytes" % (
        sum(len(json.dumps(rows_in[m["pre"]], separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for m in cand["meta"] if m["pre"] is not None),
        sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in old_rows)))
    out.append("  S1's figure beside it (board, AWIG-REFOUND-S1 close): dropping the stored position saves 5.3% of a declared world's bytes (1362 of 25919)")
    out.append("  the share each kind of row takes (rows, bytes without times, share, payload bytes):")
    for t, (rn, b, pb, _bp) in sorted(by_tag.items(), key=lambda kv: -kv[1][1]):
        out.append("    %-14s %6d rows %10d bytes %6.2f%%  payload %9d" % (t, rn, b, 100.0 * b / max(1, without_times), pb))
    out.append("  THE SHARE OF THE PAYLOAD REMOVED BY KIND OF ROW (the translated row's payload as compact JSON against the line's payload; rows that stand; %d bytes of payload before):" % tot_old)
    for t, (ob, nb) in removed.items():
        out.append("    %-14s before %9d after %9d removed %9d  = %6.2f%% of the payload before" % (t, ob, nb, ob - nb, 100.0 * (ob - nb) / max(1, tot_old)))
    return "\n".join(out) + "\n", {"with_content": without_times, "by_reference": by_ref, "total": total, "rows": len(lines)}


# ------------------------------------------------------------------------------------------------------------------------------------- the by-reference form (AWIG-NF1B1)
BR_HASH = re.compile(r"^sha256:[0-9a-f]{64}$")
BR_ID = re.compile("^(?:%s)$" % lf.ID_PATTERN)
BR_KINDS = ("BLOB-CONTENT", "STRUCTURE")


def blob_births(rows, lines):
    """AWIG-BL1 (iv): {the id of a blob: [the index of each of its birth rows]} over the blob rows (is_blob_row) that have a written line; the id is the one before the hash detail in the object piece of the line."""
    out = {}
    for k, r in enumerate(rows):
        if k < len(lines) and lines[k] and is_blob_row(r):
            out.setdefault(split_line(lines[k])[0][2].split(":")[0], []).append(k)
    return out


def unnamed_blobs(births, lines):
    """AWIG-BL1 (iv): [(blob id, index of its first birth)] of the blobs that no written line but a birth of them names. A blob is named when its whole id stands in one of the first five pieces of a line
    (actor, action, object, target, rule), a detail of the object or the target included."""
    named = set()
    for k, ln in enumerate(lines):
        if not ln:
            continue
        for piece in split_line(ln)[0][:5]:
            for m in re.finditer(lf.ID_PATTERN, piece):
                if m.group(0) in births and k not in births[m.group(0)]:
                    named.add(m.group(0))
    return sorted(((b, ks[0]) for b, ks in births.items() if b not in named), key=lambda x: x[1])


def check_blobs_named(cand):
    """(iv) EVERY BLOB BIRTH IS NAMED BY A WRITTEN LINE OTHER THAN ITS BIRTH. -> (ok, [lines]); a RED line lists the blob (its name, its id, the row of its birth)."""
    births = blob_births(cand["rows"], cand["lines"])
    bad = unnamed_blobs(births, cand["lines"])
    if bad:
        return False, ["RED  %s (id %s, birth at row %d) is named by no written line but its birth" % (mask(L.plain(cand["rows"][k]["object"])), b, k + 1) for b, k in bad]
    return True, ["PASS  %d blob rows, %d distinct blobs, each named by a written line other than its birth" % (sum(len(v) for v in births.values()), len(births))]


def payload_text(p):
    return json.dumps(p, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def is_blob_row(r):
    """A blob row for this flag: its object carries a sha256 detail AND its payload is exactly the one key 'content' holding a string (the one-key guard of board :8792)."""
    o, p = r.get("object"), r.get("payload")
    return (isinstance(o, lf.Detailed) and isinstance(o.extra, str) and o.extra.startswith(L.HASH_PREFIX)
            and isinstance(p, dict) and set(p) == {L.K_CONTENT} and isinstance(p[L.K_CONTENT], str))


def guard_count(rows):
    """The rows that hold a payload and whose object carries a sha256 detail (blob rows) and break the one-key guard (a row with no payload, an attestation, has no slot): they are structures and are listed. Expected 0."""
    return sum(1 for r in rows if r.get("payload") is not None and isinstance(r.get("object"), lf.Detailed) and isinstance(r["object"].extra, str) and r["object"].extra.startswith(L.HASH_PREFIX) and not is_blob_row(r))


def leaf_count(x):
    if isinstance(x, dict):
        return sum(leaf_count(v) for v in x.values())
    if isinstance(x, list):
        return sum(leaf_count(v) for v in x)
    return 1


def by_reference_plan(cand, blobs):
    """One entry for every row that holds a payload, in the order of the row file. -> {"entries": [...], "new_blobs": {hex: bytes}}. A blob row is BLOB-CONTENT; every other payload is a JSON object and a STRUCTURE
    (board :8780), whatever its leaf count. Refuses a payload that is not a JSON object."""
    entries, new_blobs, k = [], {}, 0
    for r, m, ln in zip(cand["rows"], cand["meta"], cand["lines"]):
        if not ln:
            continue
        k += 1
        p = r.get("payload")
        if p is None:
            continue
        head, tab, text = ln.rstrip("\n").partition("\t")
        if not tab or text != payload_text(p) or not isinstance(p, dict) or not p:
            raise Refused("line %d: the payload is not the one JSON object its line holds" % k)
        e = {"line": k, "kind": m["tag"], "keys": ",".join(sorted(p)), "text": text, "slot_bytes": len(text.encode("utf-8")) + 1, "hash": None, "slot": None, "moved": None}
        o = r.get("object")
        if is_blob_row(r):                                           # THE ONE-KEY GUARD (board :8792): a blob row whose payload is not exactly {"content": text} falls to the else branch, a STRUCTURE, and is listed
            h = o.extra[len(L.HASH_PREFIX):]
            if h not in blobs or hashlib.sha256(blobs[h]).hexdigest() != h:
                raise Refused("line %d: a blob row whose content is not in the blob folder under its hash" % k)
            e.update(cls="BLOB-CONTENT", hash=h, slot=L.HASH_PREFIX + h, moved=len(blobs[h]))
        else:
            data = text.encode("utf-8")
            h = sha256_bytes(data)
            new_blobs[h] = data
            e.update(cls="STRUCTURE", hash=h, slot=L.HASH_PREFIX + h, moved=len(data), leaves=leaf_count(p))
        entries.append(e)
    return {"entries": entries, "new_blobs": new_blobs}


def by_reference_lines(row_lines, plan):
    """The row file with each payload replaced by its slot: head, one tab, the slot. A line with no payload is untouched."""
    at = dict((e["line"], e) for e in plan["entries"])
    out = []
    for i, ln in enumerate(row_lines, 1):
        e = at.get(i)
        out.append(ln if e is None else ln.rstrip("\n").partition("\t")[0] + "\t" + e["slot"] + "\n")
    return out


def moved_tsv(plan):
    out = ["line\tkind\tclass\tkeys\tslot_bytes_before\tbytes_moved\tslot"]
    for e in plan["entries"]:
        out.append("%d\t%s\t%s\t%s\t%d\t%s\t%s" % (e["line"], e["kind"], e["cls"], e["keys"], e["slot_bytes"], "-" if e["moved"] is None else e["moved"], e["slot"]))
    return "\n".join(out) + "\n"


def structures_tsv(plan):
    out = ["line\tkind\ttop_keys\tleaf_values\tbytes\thash"]
    for e in plan["entries"]:
        if e["cls"] == "STRUCTURE":
            out.append("%d\t%s\t%s\t%d\t%d\t%s" % (e["line"], e["kind"], e["keys"], e["leaves"], e["moved"], e["hash"]))
    return "\n".join(out) + "\n"


def by_kind(entries, sizes=None):
    """{kind: {"rows", "blob", "structures", "slot_bytes", "moved", "written"}}: bytes out of the rows against the bytes of the blobs the slots name (sizes: {hash: bytes on disk}, None -> the planned bytes)."""
    acc = collections.OrderedDict()
    for e in entries:
        a = acc.setdefault(e["kind"], {"rows": 0, "blob": 0, "structures": 0, "slot_bytes": 0, "moved": 0, "written": 0})
        a["rows"] += 1
        a["slot_bytes"] += e["slot_bytes"]
        a["blob" if e["cls"] == "BLOB-CONTENT" else "structures"] += 1
        a["moved"] += e["moved"]
        a["written"] += (e["moved"] if sizes is None else sizes.get(e["hash"], 0))
    return acc


def by_kind_tsv(entries, sizes):
    out = ["kind\trows_with_payload\tblob_content_rows\tstructure_rows\tfree_text_rows\tvalues_kept\tbytes_moved_out_of_the_rows\tbytes_of_the_blobs_written_for_them\tslot_bytes_before_the_flag"]
    for kind, a in by_kind(entries, sizes).items():
        out.append("%s\t%d\t%d\t%d\t0\t0\t%d\t%d\t%d" % (kind, a["rows"], a["blob"], a["structures"], a["moved"], a["written"], a["slot_bytes"]))
    return "\n".join(out) + "\n"


def disk_sizes(blob_dir, hashes):
    out = {}
    for h in hashes:
        p = os.path.join(blob_dir, h)
        if os.path.isfile(p):
            out[h] = os.path.getsize(p)
    return out


def check_br_slots(flagged, plain):
    """(ii) ONE VALUE OR ONE HASH. Every line keeps its head byte for byte; a line with a tab holds after it exactly one id or one sha256 hash: no brace, no quote, no space. -> (ok, [lines])."""
    probs, n_slots = [], 0
    if len(flagged) != len(plain):
        probs.append("%d lines, %d expected" % (len(flagged), len(plain)))
    for i, (f, p) in enumerate(zip(flagged, plain), 1):
        fh, ft, slot = f.rstrip("\n").partition("\t")
        ph, pt, _pay = p.rstrip("\n").partition("\t")
        if fh != ph:
            probs.append("line %d: the head changed" % i)
        if bool(ft) != bool(pt):
            probs.append("line %d: a payload slot appeared or went" % i)
        if ft:
            n_slots += 1
            if not (BR_ID.match(slot) or BR_HASH.match(slot)) or any(c in slot for c in '{}"\' \t'):
                probs.append("line %d: the slot is not one id or one hash: %s" % (i, slot[:40]))
    return (not probs), (["RED  " + x for x in probs[:6]] if probs else ["PASS  %d lines, every head as without the flag, %d slots, each exactly one id or one sha256 hash (no brace, no quote, no space)" % (len(flagged), n_slots)])


def check_br_no_byte_lost(plan, flagged, plain, blob_dir):
    """(iii) NO BYTE LOST. Per kind: the bytes moved out of the rows equal the bytes of the blobs the slots name on disk; each moved payload rebuilds from its slot and blob to the old payload text; the row file lost
    exactly the bytes the table says. -> (ok, [lines])."""
    probs = []
    sizes = disk_sizes(blob_dir, set(e["hash"] for e in plan["entries"] if e["hash"]))
    at = dict((e["line"], e) for e in plan["entries"])
    for e in plan["entries"]:
        slot = flagged[e["line"] - 1].rstrip("\n").partition("\t")[2]
        h = slot[len(L.HASH_PREFIX):] if BR_HASH.match(slot) else None
        path = os.path.join(blob_dir, h) if h else None
        if not path or not os.path.isfile(path):
            probs.append("line %d: the blob its slot names is not in the folder" % e["line"])
            continue
        data = read_bytes(path)
        rebuilt = payload_text({L.K_CONTENT: data.decode("utf-8")}) if e["cls"] == "BLOB-CONTENT" else data.decode("utf-8")
        if rebuilt != e["text"]:
            probs.append("line %d: the payload does not rebuild from its blob" % e["line"])
    lines = []
    for kind, a in by_kind(plan["entries"], sizes).items():
        ok_k = a["moved"] == a["written"]
        if not ok_k:
            probs.append("%s: %d bytes moved out, %d bytes of blobs written" % (kind, a["moved"], a["written"]))
        lines.append("%s  %-14s rows %4d (blob content %d, structures %d, free text 0, values 0), bytes moved %7d, bytes of the blobs written for them %7d, slot bytes before %7d" % ("PASS" if ok_k else "RED ", kind, a["rows"], a["blob"], a["structures"], a["moved"], a["written"], a["slot_bytes"]))
    before = sum(len(x.encode("utf-8")) for x in plain)
    after = sum(len(x.encode("utf-8")) for x in flagged)
    want = before - sum(e["slot_bytes"] for e in plan["entries"]) + sum(1 + len(e["slot"].encode("utf-8")) for e in plan["entries"])
    if after != want:
        probs.append("the row file is %d bytes, the table says %d" % (after, want))
    lines.append("%s  the row file: %d bytes before, %d after = %d less the payload slots (%d) plus the new slots (%d)" % ("PASS" if after == want else "RED ", before, after, before, sum(e["slot_bytes"] for e in plan["entries"]), sum(1 + len(e["slot"].encode("utf-8")) for e in plan["entries"])))
    return (not probs), (["RED  " + x for x in probs[:6]] + lines if probs else lines)


def check_br_hashes(flagged, blob_dir):
    """(iv) EVERY HASH RESOLVES: each hash in a slot names a file of the blob folder whose sha256 is that hash. -> (ok, [lines])."""
    probs, n = [], 0
    for i, ln in enumerate(flagged, 1):
        slot = ln.rstrip("\n").partition("\t")[2]
        if BR_HASH.match(slot):
            n += 1
            h = slot[len(L.HASH_PREFIX):]
            path = os.path.join(blob_dir, h)
            if not os.path.isfile(path):
                probs.append("line %d: no blob %s" % (i, h[:12]))
            elif sha256_file(path) != h:
                probs.append("line %d: blob %s is not the bytes that hash names" % (i, h[:12]))
    return (not probs), (["RED  " + x for x in probs[:6]] if probs else ["PASS  %d hash slots, each names a blob whose sha256 is that hash" % n])


def check_br_structures(plan, rows, text, meta=None):
    """(v) THE STRUCTURES: every payload that is a JSON OBJECT and not a blob row's content is a structure, whatever its leaf count (board :8780). The rows of STRUCTURES.tsv equal an independent recount from the lifted
    rows (a blob row is told by its object's hash detail, not by the plan), also per kind of row when meta is given. -> (ok, [lines])."""
    recount, kinds = 0, collections.Counter()
    for i, r in enumerate(rows):
        p, o = r.get("payload"), r.get("object")
        if isinstance(p, dict) and p and not is_blob_row(r):
            recount += 1
            if meta is not None:
                kinds[meta[i]["tag"]] += 1
    listed = len(text.splitlines()) - 1
    planned = collections.Counter(e["kind"] for e in plan["entries"] if e["cls"] == "STRUCTURE")
    ok = listed == recount == sum(planned.values()) and (meta is None or kinds == planned)
    return ok, ["%s  STRUCTURES.tsv lists %d rows, the recount from the lifted rows is %d, the plan holds %d%s" % ("PASS" if ok else "RED ", listed, recount, sum(planned.values()),
                "; per kind %s" % dict(sorted(planned.items())) if ok else ""),
                "      the one-key guard: blob rows whose payload is not exactly the one key content: %d (listed above as structures; expected 0)" % guard_count(rows)]


# ------------------------------------------------------------------------------------------------------------------------------------- the held world's candidate (AWIG-NF1B2)
HELD_PARTS = (L.SECTION_PARTS["W"][0], L.SECTION_PARTS["K"][0])          # H1's and KY1's line-id ranges (3022 to 3101, 3156 to 3435)
SIX = ("actor", "action", "object", "target", "rule_cited", "payload")
UNBORN_REASON = re.compile(r"names with no usable birth: (\S+) (.+)$")


def table_lines(text):
    return [ln for ln in text.split("\n") if re.match(r"R\d+ ", ln)]


def line_id(ln):
    return int(re.match(r"R(\d+) ", ln).group(1))


def held_world_table(ctx, a, out, pack_table_text, lit_lines=()):
    """The whole table for the held world: the pack chain's combined table (T2 to G1, V1, IW1, LX1, N1) with H1's world lines and KY1's lines, every line sorted by its id. H1 and KY1 are generated by their own flags
    with the three switches OFF, as the own checkers take them; their tables are read, never edited. lit_lines (AWIG-RR1G): the landing lines of G-LIT (band 9000 up), added to the sort; none off.
    -> (text, {"pack": n, "H1": n, "KY1": n})."""
    got, held_ranges = {}, {}
    for label, flag, extra, fname in (("H1", "--h1", ["--held-world", a.held_world, "--obs-stream", a.obs_stream], "WORLD-TABLE.txt"), ("KY1", "--ky1", ["--held-world", a.held_world], "TABLE.txt")):
        d = os.path.join(out, "heldrun", label)
        buf = io.StringIO()
        with switches(False), contextlib.redirect_stdout(buf):
            code = tg.main(ctx.common_argv() + ["--out", d, flag] + extra)
        if code not in (0, 3):
            raise Refused("%s's own flag exits %d: its table is not read" % (label, code))
        got[label] = table_lines(read_text(os.path.join(d, fname)))
        own_ids = table_ids(read_text(os.path.join(d, "TABLE.txt")))          # AWIG-RR1A re-cut 3: the part's WHOLE own table (H1's world and observation lines, 80 ids), not only the world lines the held world reads
        held_ranges[label] = (min(own_ids), max(own_ids), len(set(own_ids)))
    ctx.held_ranges = held_ranges
    pack = table_lines(pack_table_text)
    allr = sorted(pack + got["H1"] + got["KY1"] + list(lit_lines), key=line_id)
    ids = [line_id(x) for x in allr]
    if len(set(ids)) != len(ids):
        raise Refused("the pack chain, H1 and KY1 share a line id: the tables are not disjoint")
    return "\n".join(allr) + "\n", {"pack": len(pack), "H1": len(got["H1"]), "KY1": len(got["KY1"])}


def held_accounting(cand, trail, n_rows):
    """EVERY ROW ACCOUNTED. Each of the held world's rows (old position 1 to n_rows) is TRANSLATED (its own row stands with a line; the lines of the rows cut over it are named) or LISTED (its own row is refused by the form, or
    no row of it stands) with the reason. -> {"translated": [...], "listed": [...], "refused": [...]}; a refused row that is not an old row is attributed to the old row it was cut over."""
    ins = dict((r["new_row"], r) for r in trail[1:] if r["kind"] == "insert")
    bad = dict((f[0], (f[1], f[2])) for f in cand["failures"])
    line_no, n = {}, 0
    for kk in range(1, len(cand["meta"]) + 1):
        if kk not in bad:
            n += 1
            line_no[kk] = n
    own, dep = {}, collections.defaultdict(list)
    for kk, m in enumerate(cand["meta"], 1):
        o = cand["origin"][m["pre"]]
        if o["old"] is not None:
            own[o["old"]] = kk
        else:
            rec = ins.get(o["out"])
            if rec:
                dep[rec["old_row"]].append(kk)
    translated, listed, refused = [], [], []
    for old in range(1, n_rows + 1):
        kk = own.get(old)
        if kk is None:
            listed.append({"old": old, "pos": None, "reason": "no-row-stands", "text": "a line cut or folded the row"})
        elif kk in bad:
            listed.append({"old": old, "pos": kk, "reason": bad[kk][0], "text": bad[kk][1]})
        else:
            translated.append({"old": old, "pos": kk, "line": line_no[kk], "tag": cand["meta"][kk - 1]["tag"], "cut_over": [line_no[d] for d in dep.get(old, []) if d not in bad],
                               "cut_over_refused": [d for d in dep.get(old, []) if d in bad]})
    for kk, (name, text) in sorted(bad.items()):
        o = cand["origin"][cand["meta"][kk - 1]["pre"]]
        src = o["old"] if o["old"] is not None else (ins[o["out"]]["old_row"] if o["out"] in ins else None)
        refused.append({"pos": kk, "own": o["old"] is not None, "old": src, "tag": cand["meta"][kk - 1]["tag"], "reason": name, "text": text})
    return {"translated": translated, "listed": listed, "refused": refused}


def unborn_of(text):
    m = UNBORN_REASON.search(text or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def check_held_accounted(acc, expected):
    """(ii) translated plus listed is the held world's row count (read from the file, not from the run) and no row is in both. -> (ok, [lines])."""
    t, l = [e["old"] for e in acc["translated"]], [e["old"] for e in acc["listed"]]
    both, total = set(t) & set(l), len(t) + len(l)
    probs = []
    if total != expected:
        probs.append("translated %d plus listed %d is %d, the held world holds %d rows" % (len(t), len(l), total, expected))
    if both:
        probs.append("%d row(s) in both: %s" % (len(both), sorted(both)[:4]))
    if len(set(t) | set(l)) != expected:
        probs.append("%d distinct rows accounted, %d expected" % (len(set(t) | set(l)), expected))
    return (not probs), (["RED  " + x for x in probs] if probs else ["PASS  translated %d plus listed %d = %d rows of the held world, none in both, every old position 1 to %d once" % (len(t), len(l), total, expected)])


def check_held_unborn(rows, unborn, refused):
    """(iv) THE UNBORN STAY UNBORN: no row of the candidate is the birth of an unborn name (a row whose object is the name, under no prefix or a kind prefix), and every refusal names one of the unborn. -> (ok, [lines])."""
    probs = []
    cands = set(unborn) | set(p + n for n in unborn for p in lf.KIND_PREFIXES)
    born = [n for n in set(r.get("object") for r in rows if isinstance(r.get("object"), str)) if n in cands]
    if born:
        probs.append("a row births an unborn name: %s" % sorted(born))
    named = set(unborn_of(e["text"])[1] for e in refused) - {None}
    stray = named - set(unborn)
    if stray:
        probs.append("a refusal names a thing that is not in the unborn list: %s" % sorted(stray))
    if any(unborn_of(e["text"])[1] is None for e in refused):
        probs.append("a row is refused for a reason other than an unborn name")
    return (not probs), (["RED  " + x for x in probs] if probs else ["PASS  the %d unborn names (%s) have no birth row in the candidate; all %d refused rows are refused for one of them" % (len(unborn), ", ".join(mask(x) for x in sorted(unborn)), len(refused))])


def check_held_six_key(rows, envelope):
    """The lift ran on the six-key view: no row of the candidate carries a key of the envelope (the keys of the held world's file beyond the six). -> (ok, [lines])."""
    bad = [i for i, r in enumerate(rows, 1) if set(r) & set(envelope)]
    return (not bad), (["RED  %d row(s) carry an envelope key, first %s" % (len(bad), bad[:3])] if bad else ["PASS  %d rows, none carries any of the %d envelope keys of the held world (%s); the keys are the six, and the lift's own marker" % (len(rows), len(envelope), ", ".join(sorted(envelope)))])


def held_tsvs(acc, cand):
    rows = cand["rows"]
    t = ["old_row\tposition\tline\tkind\tlines_of_rows_cut_over_it\trows_cut_over_it_and_refused"]
    for e in acc["translated"]:
        t.append("%d\t%d\t%d\t%s\t%s\t%s" % (e["old"], e["pos"], e["line"], e["tag"], ",".join(str(x) for x in e["cut_over"]) or "-", ",".join(str(x) for x in e["cut_over_refused"]) or "-"))
    l = ["old_row\tposition\treason\tdetail"]
    for e in acc["listed"]:
        l.append("%d\t%s\t%s\t%s" % (e["old"], "-" if e["pos"] is None else e["pos"], e["reason"], mask(e["text"])))
    u = ["unborn_name\tfield\tposition_of_the_refused_row\tkind\tthe_old_row_it_is_or_was_cut_over\tis_the_old_row_itself"]
    for e in sorted(acc["refused"], key=lambda e: (str(unborn_of(e["text"])[1]), e["pos"])):
        f, n = unborn_of(e["text"])
        u.append("%s\t%s\t%d\t%s\t%s\t%s" % (mask(n or "-"), f or "-", e["pos"], e["tag"], "-" if e["old"] is None else e["old"], "yes" if e["own"] else "no"))
    return "\n".join(t) + "\n", "\n".join(l) + "\n", "\n".join(u) + "\n"


def held_world_candidate(ctx, a, build, pack_table_text, out, checks, parts_pack):
    """The held world's candidate (AWIG-NF1B2): see the module note. Writes DIR/held/. -> a result dict. Raises Refused on a refusal; a red check is appended to `checks`."""
    hd = os.path.join(out, "held")
    pack_table_text = tg.kl1_without_frame(pack_table_text)          # AWIG-KL1 (board :10072 (1)): the held world is translated without the lines of the frame of kinds and without the kept prefixes, as before the frame
    rows_in_file = tg.h1_read_world(a.held_world)
    wdoc = tg.h1_wrap(rows_in_file, "held-world-copy")
    lit, lit_lines = None, ()
    if getattr(a, "literal_step", False):          # AWIG-RR1G: G-LIT's step over the pack's table text (no N1) and the held rows; its guards go on the pack's lines in the held world's table, its landing lines are added to it
        lit_dir = os.path.join(out, "heldrun", "lit")
        with switches(True):
            lit = tg.th1_lit(a.pack, ctx.doc, build["text"], rows_in_file, a.inventory, lit_dir)
        pack_table_text = tg.th1_lit_guard(pack_table_text, lit["guards"])
        lit_lines = table_lines(lit["lit_text"])
        with switches(True):
            for name, ok_, detail in tg.th1_lit_checks(lit, a.pack, rows_in_file, a.inventory, lit_dir):
                checks.append(("(G-LIT) " + name, ok_, [detail]))
        write_text(os.path.join(hd, "LIT-LEDGER.txt"), tg.th1_lit_ledger(lit))
    if tg.RR1M_CHECKS:          # AWIG-RR1M: the pack's lines for the checks of the objects the band writes (the held rows' own checks, written whole) hold on no held row; the pack's own table text (build["text"]) is not touched
        pack_table_text = tg.rr1m_guard(pack_table_text, tg.rr1m_objects(rows_in_file, ctx.doc, ctx.app_rows))
    table, counts = held_world_table(ctx, a, out, pack_table_text, lit_lines) if lit_lines else held_world_table(ctx, a, out, pack_table_text)          # off, the call is the one it always was (AWIG-NB1's module spies on its four positional arguments)
    if lit is not None:
        lit_ids = [line_id(x) for x in lit_lines]
        inside = sorted((x, n) for x in lit_ids for lo, hi, n in tuple(L.CHAIN_PARTS) + held_parts(ctx, a) + tuple(parts_pack) if lo <= x <= hi)          # the table rule of archi :8965: G-LIT's lines stand in a band of their own
        checks.append(("(G-LIT) THE LANDING LINES STAND IN THEIR OWN BAND: no landing line id (the band starts at R%d) lies inside the range of a part the lift reads" % tg.TH1_LIT_FIRST, not inside,
                       ["RED  R%d lies inside the range of %s" % (x, n) for x, n in inside] or ["PASS  %d landing lines, R%s to R%s, none inside the range of any part" % (len(lit_ids), min(lit_ids) if lit_ids else "-", max(lit_ids) if lit_ids else "-")]))
    with switches(True):
        _text, trail, docB = tg.h1_run(wdoc, table, os.path.join(out, "heldrun"), "held")
        rows_out = tg.all_rows(docB)
        moves = tg.n1_moves(rows_out)
        recs = tg.n1_move_records(rows_out, tg.all_rows(tg.n1_apply_moves(docB, moves)), moves)
        cleared, _crecs = apply_clears(docB, build)
        doc_final = tg.n1_apply_moves(cleared, moves)
    summary = trail[0]
    if summary["rows_in"] != len(rows_in_file) or summary["rows_cut"] or summary["rows_folded"]:
        raise Refused("the translator took %d rows in (the file holds %d), cut %d, folded %d" % (summary["rows_in"], len(rows_in_file), summary["rows_cut"], summary["rows_folded"]))
    mv = os.path.join(out, "heldrun", "MOVES.jsonl")
    write_bytes(mv, tg.move_records_bytes(recs))
    moves_l = L.read_jsonl(mv)
    six = [L.to_six(r) for r in tg.all_rows(doc_final)]
    if getattr(a, "round", False):          # AWIG-RR1A: the held lines take their held rows' own times; off, the call is the one it always was (AWIG-TH3's module spies on its five positional arguments)
        cand = lift_candidate(six, trail, moves_l, [L.to_six(r) for r in rows_in_file], held_parts(ctx, a) + tuple(parts_pack), held_rows=rows_in_file)
    else:
        cand = lift_candidate(six, trail, moves_l, [L.to_six(r) for r in rows_in_file], HELD_PARTS + tuple(parts_pack))
    cand["kept"] = set()          # AWIG-KL1: no class keeps its prefix in the held world's names
    row_lines = [x for x in cand["lines"] if x]
    blobs = blob_files(cand)
    br = by_reference_plan(cand, blobs)
    flagged = by_reference_lines(row_lines, br)
    names_txt, _groups = names_file(cand)
    names_lines = names_txt.splitlines(True)
    acc = held_accounting(cand, trail, len(rows_in_file))
    # files
    bd = os.path.join(hd, "blobs")
    write_text(os.path.join(hd, "candidate-founding.lines"), "".join(flagged))
    write_text(os.path.join(hd, "candidate-names.tsv"), names_txt)
    for h, data in sorted(blobs.items()):
        write_bytes(os.path.join(bd, h), data)
    for h, data in sorted(br["new_blobs"].items()):
        write_bytes(os.path.join(bd, h), data)
    stx = structures_tsv(br)
    write_text(os.path.join(hd, "PAYLOAD-MOVED.tsv"), moved_tsv(br))
    write_text(os.path.join(hd, "PAYLOAD-MOVED-BY-KIND.tsv"), by_kind_tsv(br["entries"], disk_sizes(bd, set(e["hash"] for e in br["entries"] if e["hash"]))))
    write_text(os.path.join(hd, "STRUCTURES.tsv"), stx)
    write_text(os.path.join(hd, "HELD-INTERIM.tsv"), held_text(cand, held_parts(ctx, a) + tuple(parts_pack), trail))
    t_tsv, l_tsv, u_tsv = held_tsvs(acc, cand)
    write_text(os.path.join(hd, "HELD-WORLD-TRANSLATED.tsv"), t_tsv)
    write_text(os.path.join(hd, "HELD-WORLD-LISTED.tsv"), l_tsv)
    write_text(os.path.join(hd, "HELD-UNBORN.tsv"), u_tsv)
    write_text(os.path.join(hd, "positions.tsv"), positions_text(cand))
    cs, ns = sha256_file(os.path.join(hd, "candidate-founding.lines")), sha256_file(os.path.join(hd, "candidate-names.tsv"))
    write_text(os.path.join(hd, "CANDIDATE-SHA256.txt"), "%s  held/candidate-founding.lines (%d row lines, by reference)\n%s  held/candidate-names.tsv (%d names)\nthe held world's candidate: %d rows in, %d translated, %d listed; the six-key view; %s\n" % (
        cs, len(row_lines), ns, len(names_lines), len(rows_in_file), len(acc["translated"]), len(acc["listed"]), L.STAND_IN_NOTE))
    # checks
    ok, ls = check_held_accounted(acc, len([x for x in read_text(a.held_world).splitlines() if x.strip()]))
    checks.append(("(H1) EVERY HELD ROW ACCOUNTED: translated plus listed is the file's row count, none in both", ok, ls))
    envelope = sorted(set(k for r in rows_in_file for k in r) - set(SIX))
    ok, ls = check_held_six_key(cand["rows"], envelope)
    checks.append(("(H2) THE LIFT RAN ON THE SIX-KEY VIEW", ok, ls))
    oks, l1 = check_br_slots(flagged, row_lines)
    okn, l2 = check_br_no_byte_lost(br, flagged, row_lines, bd)
    okh, l3 = check_br_hashes(flagged, bd)
    stand = [k for k, ln in enumerate(cand["lines"]) if ln]
    okt, l4 = check_br_structures(br, [cand["rows"][k] for k in stand], stx, [cand["meta"][k] for k in stand])
    checks.append(("(H3) NO TEXT: every payload slot of the held world's candidate holds one hash; no byte lost; every hash resolves; the structures listed", oks and okn and okh and okt, l1 + l2 + l3 + l4))
    ok, ls = check_held_unborn(cand["rows"], cand["unborn"], acc["refused"])
    if getattr(a, "round", False) and not cand["unborn"] and not acc["refused"]:
        checks.append(("(H4) THE UNBORN STAY UNBORN: not checked, 0 unborn (AWIG-NB1_BIRTHS is on: there is nothing left to keep unborn; this is NOT a pass)", None, ["NOT CHECKED  0 unborn names, 0 refused rows"]))
    else:
        checks.append(("(H4) THE UNBORN STAY UNBORN: listed with their rows, never born", ok, ls))
    ok3, l5, _dec = check_iii_wellformed(row_lines, names_lines, cand["table"], len(row_lines))
    checks.append(("(H5) WELL FORMED: the held world's lines (before the slots) decode and the names file holds every id they use", ok3, l5))
    return {"cand": cand, "br": br, "acc": acc, "flagged": flagged, "plain": row_lines, "cs": cs, "ns": ns, "trail": trail, "dead": len(summary["dead_lines"]), "counts": counts, "dir": hd, "rows_out": len(rows_out), "lit": lit}


def held_world_fields(held_path):
    rows = [json.loads(l) for l in read_text(held_path).splitlines() if l.strip()]
    cnt = collections.Counter(k for r in rows for k in r)
    own = ("actor", "action", "object", "target", "rule_cited", "payload")
    out = ["held world copy: %d rows ; top-level fields and the rows that carry each:" % len(rows)]
    for k, n in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])):
        out.append("  %-18s %4d  %s" % (k, n, "a column or the payload of the row: a table can name it" if k in own else "ENVELOPE: no table writes it; P2's inverse returns it (the refused flag dissolves into the refusal kind at the action's tag, archi :8512 (1))"))
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------------------------------------- THE LEDGER FLAG (AWIG-CC1B)
# NOTE[CC1B] every decision below is also a line of NOTES.md in the build's evidence folder. The flag reads three files, each asserted by sha256 before it is read, and writes a COPY of the by-reference candidate with rows
# added at its end (a thing's id IS the position of its birth row, so rows put anywhere else would move every later id and the candidate less these rows could not equal the unflagged one; the move to the genesis order is CC4's).
LR_DIR = "ledger"
LR_LEDGER = ("planning/method/AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv", "0dc68c1400d7acb681f6dc8eede522123cf9f0ef89042bcbb3c6637ccdc7a10a")          # the ledger v0.20, frozen until CC12 runs once
LR_CLAUSES = ("AWIG-TE1E-", "CLAUSES-v4.tsv", "c4e0db30dada504bb25c464b30cfe13e5b36df8f3a7dd76d292c93a86886514d")        # TE1E re-cut 1's clause table v4 (the one folder of that prefix under planning/evidence)
LR_SIDE = ("planning/method/AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv", "c0b06c5e8fdb0436041b9ace48db37f4b3e6e2fd80f11b7f5a805d31f0cbba70")                           # the operation list: one row per operation name (this build's side file)
LR_NO_CLAUSE = ("planning/evidence/AWIG-LG1-PART-1-STEP-1-BEARS-FIFTEEN-LEDGER-ROWS-AS-THINGS/AWIG-LEDGER-THINGS-WITH-NO-CLAUSE-v0.1-2026-11-14.tsv", "565b9ffa9b2703d0cc7b41303c9ed14893be90991e184f592ea2081163022933")          # NOTE[LG1] archi's ruling S3 (board :9956): the ledger rows that step 1 bears as things with NO clause line (every R row of layer 2, the view, the two terms of the view loop), id, why, ruling; the second table of the selection, beside the clause table, held in the evidence folder of the unit that made it as the clause table is (mtr board :10065 S1); the clause table keeps its own figure
LR_LEDGER_ONLY = ("WRITE-ACTIVITY", "owner-tunnel-consumer", "external-tunnel-consumer")          # NOTE[CC1B] mtr :9486 (1): operations the ledger's T rows name (the ledger is the standard) with no row in the pack or the held world: rows of the law like the others, no inputs, no old row
LR_OP_BIRTH, LR_OP_RULE = "CREATE-OP", "CAP-IS-LAW"          # NOTE[CC1B] mtr :9458 (2): an operation is a row of the LAW: the act CREATE-OP, the old declaring row's actor and rule cited (NB1's form); CAP-IS-LAW when that name is not born once in the candidate
LR_FOUNDER, LR_BIRTH, LR_REL, LR_SEAL, LR_ROOT, LR_EM = "PC_RUNTIME", "CREATE-INFO", "op:CREATE-RELATIONSHIP", "event-store", "space:root", "EM"       # names of the candidate this flag reads, all born in its first 283 rows
LR_FW = "foundation-world"                                  # the world the things and the operations are nested in; itself nested in the root
LR_KIND_CLASS = "class:operation"                           # the kind class of an operation, born in the main copy by the table tool's frame before this step's first row
LR_FIELDS = ("built-from", "call", "arg", "world", "scope", "reads", "check-kind", "check-param")      # the field kinds: things born first, each the detail of the relationship rows that carry that field
LR_FIELD_PREFIX = "field-"
LR_NATIVE_OPS = ("T-B-007", "T-B-009", "T-B-017", "T-B-022")            # the four native operations' T rows; with T-L-001 to T-L-048 they are the ledger's operation rows
LR_LIFECYCLE_PREFIX = "T-L-"
LR_KEY_KINDS = ("seam_act_definition", "incarnation_act_definition")      # act kinds defined as rows of law: no worked example of their shape, so key terms for mtr's word (NOTE[CC1B]: plan section 1 design (a): an operation no shape fits gets no row)
LR_CLAUSE_COLS = ("thing", "role", "index", "name", "form", "call", "args", "reads", "not_scope", "not_kind", "world", "count", "needs", "source")
LR_CLAUSE_REF = re.compile(r"^c\d+(\.\d+)*$")
LR_ID_PIECE = re.compile("^(?:%s)$" % lf.ID_PATTERN)
LR_DETAIL_PIECE = re.compile("^(?:%s|[0-9]+)$" % lf.ID_PATTERN)
LR_HASH_SLOT = re.compile(r"^sha256:[0-9a-f]{64}$")
LR_ROLE_ORDER = ("clause", "output", "input")                # a call's part names a row of the called thing; when a name is used by several rows the clause is taken first (NOTE[CC1B]: such calls are listed in AMBIGUOUS-CALLS.tsv for mtr; the call string stays whole in the row's blob)


def lr_rows(path, want_sha, label):
    """The data rows of a tab-separated file as dicts, after its sha256 is asserted (a different hash is a STOP, plan section 7 (b)); lines that start with # are comments."""
    data = read_bytes(path)
    if sha256_bytes(data) != want_sha:
        raise Refused("%s: sha256 %s is not the asserted %s (plan section 7 (b): STOP, one exchange with archi)" % (label, sha256_bytes(data), want_sha))
    lines = [x for x in data.decode("utf-8").split("\n") if x != "" and not x.startswith("#")]
    head = lines[0].split("\t")
    rows = []
    for n, x in enumerate(lines[1:], 2):
        f = x.split("\t")
        if len(f) != len(head):
            raise Refused("%s: line %d holds %d fields, the header %d" % (label, n, len(f), len(head)))
        rows.append(dict(zip(head, f)))
    return rows


def lr_clauses_path(repo):
    base = os.path.join(repo, "planning", "evidence")
    d = sorted(x for x in os.listdir(base) if x.startswith(LR_CLAUSES[0]))
    if len(d) != 1:
        raise Refused("the clause table is not found by its evidence folder (%d folders start with %s)" % (len(d), LR_CLAUSES[0]))
    return os.path.join(base, d[0], LR_CLAUSES[1])


def lr_load_inputs(repo):
    ledger = lr_rows(os.path.join(repo, LR_LEDGER[0]), LR_LEDGER[1], "the ledger v0.20")
    clauses = lr_rows(lr_clauses_path(repo), LR_CLAUSES[2], "CLAUSES-v4.tsv")
    side = lr_rows(os.path.join(repo, LR_SIDE[0]), LR_SIDE[1], "the operations side file")
    extra = lr_rows(os.path.join(repo, LR_NO_CLAUSE[0]), LR_NO_CLAUSE[1], "the table of the ledger rows with no clause line")
    return ledger, clauses, side, extra


def lr_old_definitions(pack_path, held_path):
    """The pack's records (a list) and the held world's rows (a list), read only."""
    doc = json.loads(read_text(pack_path))
    recs = [r for s in doc["steps"] for r in s["records"]]
    held = [json.loads(x) for x in read_text(held_path).splitlines() if x.strip()]
    return recs, held


def lr_side_declarations(term, recs, held):
    """-> (inputs, checks) of one operation from its OLD definition: inputs [(name, required, default_given, default, from_payload_from_only)], checks [dict].
    A pack operation: definition.params in their order and then the names payload_from adds (optional: RR1B re-cut 3's hole, a default on an input with no declaration row). An act kind defined as a row of law (mtr :9458 (5)):
    a seam act the payload keys of its defining row less rule_id, kind and text; an incarnation act its row_fields (required) and optional_fields (optional). An act word of the pack or the held world with no definition
    (NB1's three, FOUND-STORE and the like): the payload keys of its rows, required when every use holds the key. NOTE[CC1B] RESUME on mtr :9458 (2) (5) (6) (8)."""
    name = term.split(" (")[0]
    pack = [r for r in recs if r.get("action") == "CREATE-OP" and (r.get("payload") or {}).get("name") == name]
    if pack:
        df = pack[0]["payload"]["definition"]
        params, defaults = df.get("params") or {}, df.get("param_defaults") or {}
        ins = [(k, v == "required", k in defaults, defaults.get(k), False) for k, v in params.items()]
        ins += [(k, False, k in defaults, defaults.get(k), True) for k in (df.get("payload_from") or []) if k not in params]
        return ins, list(df.get("checks") or [])
    kind = [r for r in recs if (r.get("payload") or {}).get("kind") in LR_KEY_KINDS and r.get("object") == name]
    if kind:
        p = kind[0]["payload"]
        if p["kind"] == "seam_act_definition":
            return [(k, True, False, None, False) for k in p if k not in ("rule_id", "kind", "text")], []
        return [(k, True, False, None, False) for k in (p.get("row_fields") or [])] + [(k, False, False, None, False) for k in (p.get("optional_fields") or [])], []
    uses = [h for h in held if h.get("action") == name] or [r for r in recs if r.get("action") == name]
    if uses:
        keys = []
        for u in uses:
            for k in (u.get("payload") or {}):
                if k not in keys:
                    keys.append(k)
        return [(k, all(k in (u.get("payload") or {}) for u in uses), False, None, False) for k in keys], []
    if name in LR_LEDGER_ONLY:
        return [], []
    raise Refused("the side file names %r and neither the pack nor the held world holds an operation, an act kind or an act word of that name" % name)


def lr_old_row(name, recs, held):
    """-> (actor, rule cited) of the old row that declares or first uses an operation: its CREATE-OP row in the pack, the defining row of an act kind, the first pack row of that act word, the first held row of it (NB1's form: the old
    row's own actor and rule). -> None when no old row exists."""
    for r in recs:
        if (r.get("action") == "CREATE-OP" and (r.get("payload") or {}).get("name") == name) or ((r.get("payload") or {}).get("kind") in LR_KEY_KINDS and r.get("object") == name):
            return r["actor"], r["rule_cited"]
    for r in list(recs) + list(held):
        if r.get("action") == name:
            return r["actor"], r["rule_cited"]
    return None


def lr_ledger_names(ledger):
    """[(name, the ledger operation row that holds it)] in the ledger's order: the names of the operation T rows (T-B-007, -009, -017, -022 and T-L-001 to T-L-048), a group row split at ' / ' with its bracket cut."""
    out = []
    for r in ledger:
        if r["id"] in LR_NATIVE_OPS or r["id"].startswith(LR_LIFECYCLE_PREFIX):
            out += [(c.strip(), r["id"]) for c in re.sub(r"\s*\(.*$", "", r["term"]).split(" / ")]
    return out


def lr_json(v, sort=False):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=sort).encode("utf-8")


def lr_needed(ledger, clauses, side, extra=()):
    """The needed things in the order of the build: the things of the clause table and the things of the table of ledger rows with no clause line, ONE list of one kind in the ledger's order, then one thing per OPERATION NAME, the side
    file's rows in its order (mtr :9458 (8): a group row of the ledger is one row per operation it names, each citing its T row in the source column). The clause table keeps its own figure (78); the count of the things is read from the two tables.
    A thing of the second table has no clause row: its birth, its nesting link and its built-from links only. -> list of dicts."""
    by_thing = collections.OrderedDict()
    for r in clauses:
        by_thing.setdefault(r["thing"], []).append(r)
    extra_ids = [r["id"] for r in extra]
    twice = sorted(set(i for i in extra_ids if extra_ids.count(i) > 1))
    if twice:
        raise Refused("the table of the ledger rows with no clause line names an id twice: %s" % twice)
    in_ledger = set(r["id"] for r in ledger)
    lacks = [i for i in extra_ids if i not in in_ledger]
    if lacks:
        raise Refused("the table of the ledger rows with no clause line names %s, which no row of the ledger v0.20 holds" % lacks)
    both = [i for i in extra_ids if i in by_thing]
    if both:
        raise Refused("an id stands in both the clause table and the table of the ledger rows with no clause line: %s" % both)
    neither = [r["id"] for r in ledger if re.fullmatch(r"R[0-9]+", r["id"]) and r["layer"].split()[:1] == ["2"] and r["id"] not in by_thing and r["id"] not in set(extra_ids)]
    if neither:
        raise Refused("an R row of layer 2 of the ledger stands in neither table, and every one of them is a thing born by this step (archi's ruling S3 sentence 1): %s" % neither)
    clause_things = [r for r in ledger if r["id"] in by_thing]
    if sorted(r["id"] for r in clause_things) != sorted(by_thing):
        raise Refused("the clause table's things are not all rows of the ledger v0.20")
    if len(clause_things) != 78:
        raise Refused("the clause table holds %d things, not the 78 (plan section 1)" % len(clause_things))
    things = [r for r in ledger if r["id"] in by_thing or r["id"] in set(extra_ids)]
    n_ops = sum(1 for r in ledger if r["id"] in LR_NATIVE_OPS or r["id"].startswith(LR_LIFECYCLE_PREFIX))
    if n_ops != 52:
        raise Refused("the ledger holds %d operation rows, not the 4 native and the 48 lifecycle (52)" % n_ops)
    out = []
    for r in things:
        out.append({"id": r["id"], "term": r["term"], "kind": "thing", "english": r["formula_or_law"], "built_from": r["built_from"].split(), "table": by_thing.get(r["id"], []), "row": r})
    for r in side:
        m = re.match(r"^(T-[A-Z]-\d+)\b", r["source"])
        out.append({"id": r["id"], "term": r["term"], "kind": "operation", "english": r["formula_or_law"], "built_from": r["built_from"].split(), "table": [], "row": r, "t_row": m.group(1) if m else "-"})
    ids = [x["id"] for x in out]
    if len(set(ids)) != len(ids):
        raise Refused("a needed thing is named twice: %s" % sorted(i for i in set(ids) if ids.count(i) > 1))
    terms = [x["term"] for x in out if x["kind"] == "operation"]
    if len(set(terms)) != len(terms):
        raise Refused("the side file holds two rows of one operation name: %s" % sorted(t for t in set(terms) if terms.count(t) > 1))
    return out


def lr_resolver(clauses):
    """For each thing: its rows by index, its input names, its output names and its clause indexes; the lookups the references need."""
    by = collections.OrderedDict()
    for r in clauses:
        by.setdefault(r["thing"], []).append(r)
    look = {}
    for t, rs in by.items():
        d = {"index": dict((r["index"], r) for r in rs), "part": collections.defaultdict(list)}
        for r in rs:
            for nm in (list(dict.fromkeys([r["name"]] + r["name"].split(", "))) if r["name"] != "-" else []):          # an output name is also read as its list (TE1C re-cut 1)
                if r["role"] in LR_ROLE_ORDER:
                    d["part"][nm].append(r)
        look[t] = d
    return look


def lr_tok(text):
    return [] if text in ("-", "") else text.split(";")


def lr_local(look, thing, tok, allow_p=False):
    """A token of args, world, scope or reads inside one thing: an input's name, a clause's index, the parent p. -> the row, or None."""
    d = look[thing]
    if tok == "p" and allow_p:
        return d["index"].get("p")
    ins = [r for r in d["part"].get(tok, []) if r["role"] == "input"]
    if ins:
        return ins[0]
    return d["index"].get(tok) if LR_CLAUSE_REF.match(tok) else None


def lr_call(look, thing, call, ambiguous):
    """A call 'X:part': -> ('row', the row of X) | ('thing', X) | ('none', None) for the given distinction's own 'given' | ('outside', X). A part used by several rows takes the clause first, then the output, then the input (listed)."""
    if call == "-":
        return ("none", None)
    cid, _, part = call.partition(":")
    if cid not in look:
        return ("none", None) if cid == "given" else ("outside", cid)
    if not part:
        return ("thing", cid)
    rows = look[cid]["part"].get(part, [])
    if not rows:
        raise Refused("%s: the call %s names a part no row of %s defines" % (thing, call, cid))
    rows = sorted(rows, key=lambda r: LR_ROLE_ORDER.index(r["role"]))
    if len(rows) > 1:
        ambiguous.append((thing, call, [x["index"] for x in rows]))
    return ("row", rows[0])


def lr_names_map(names_txt):
    """name -> the position of its FIRST birth, from the names file's lines (id TAB name); and dup: name -> every position, for a name born more than once. NOTE[CC1B] mtr :9486 (3): ONE owner, the first birth stands, a later birth of a
    living name is refused by L25 (the one-thing law at birth); the names this flag READS FIXED (the founder, the acts, the seal) must be born once."""
    out, dup = {}, {}
    for ln in names_txt.splitlines():
        if not ln:
            continue
        i, _, nm = ln.partition("\t")
        if nm in out:
            dup.setdefault(nm, [out[nm]]).append(lf_parse(i))
        else:
            out[nm] = lf_parse(i)
    return out, dup


def lf_parse(i):
    return lf.parse_id(i)


def lr_accounting(ledger, side, recs, held):
    """EVERY OPERATION THE OS PERFORMS (plan section 3 A2 i): the operation names of the pack (CREATE-OP) and of the held world, the action words of both and the act kinds defined as rows of law must each be a row of the side file,
    which holds ONE ROW PER OPERATION NAME (mtr :9458 (8)); and every name a ledger operation row holds is a side row or a KEY TERM (named by the ledger, no operation or act word of the old record).
    -> {ops, by_side, ledger_names, key, unaccounted}. Without this the count would read only the side file's own list and miss an operation the side file forgot."""
    side_terms = set(r["term"] for r in side)
    ops = collections.OrderedDict()
    for r in recs:
        if r.get("action") == "CREATE-OP":
            ops[r["payload"]["name"]] = "pack operation"
        ops.setdefault(r["action"], "pack action word")
        if (r.get("payload") or {}).get("kind") in LR_KEY_KINDS:
            ops.setdefault(r["object"], "act kind defined as a row of law")
    for h in held:
        if h.get("action") == "CREATE-OP":
            ops.setdefault((h.get("payload") or {})["name"], "held-world operation")
        ops.setdefault(h["action"], "held-world action word")
    by_side = [o for o in ops if o in side_terms]
    unacc = [(o, w) for o, w in ops.items() if o not in side_terms]
    lnames = lr_ledger_names(ledger)
    key = []          # NOTE[CC1B] mtr :9486 (1): the ledger is the standard, so no name a ledger operation row holds is a key term: a name without a side row is UNACCOUNTED
    unacc += [(n, "named by the ledger row %s and a side row is missing" % t) for n, t in lnames if n not in side_terms and n not in ops]
    unacc += [(n, "named by the ledger row %s and a side row is missing" % t) for n, t in lnames if n not in side_terms and n in ops]
    return {"ops": ops, "by_side": by_side, "ledger_names": lnames, "key": key, "unaccounted": unacc}


def lr_build(base_lines, names_txt, repo, pack_path, held_path, inputs=None):
    """THE BUILD of the added rows: -> a dict (new_lines, new_names, blobs, needed, index, outside, ambiguous, key_terms, theatre, input hashes). Pure: it reads the three asserted files and the old definitions, writes nothing."""
    ledger, clauses, side, extra = inputs if inputs else lr_load_inputs(repo)
    recs, held = lr_old_definitions(pack_path, held_path)
    needed = lr_needed(ledger, clauses, side, extra)
    look = lr_resolver(clauses)
    base_pos, dup = lr_names_map(names_txt)
    for nm in (LR_FOUNDER, LR_BIRTH, LR_REL, LR_SEAL, LR_ROOT, LR_EM, LR_OP_BIRTH, LR_OP_RULE, LR_KIND_CLASS):
        if nm not in base_pos or nm in dup:
            raise Refused("the candidate does not hold exactly one birth of the name %r this flag reads" % nm)
    base_n = len(base_lines)
    thing_ids = set(x["id"] for x in needed if x["kind"] == "thing")          # the things of the clause table and of the table with no clause line: a built-from link is written when its target is one of them
    births, rels, blobs = [], [], {}          # births: (name, hash or None); rels: (member, target, detail) by name
    outside, ambiguous = [], []

    def blob(b):
        h = sha256_bytes(b)
        blobs[h] = b
        return h

    births.append((LR_FW, blob(("the foundation world of this build: the world the constitution's things and the operations are nested in, itself nested in the root (design/79 section 4 step 5)").encode("utf-8"))))
    for f in LR_FIELDS:
        births.append((LR_FIELD_PREFIX + f, None))
    expect = {}                                # id -> the counts the count must find
    for x in needed:
        births.append((x["id"], blob(x["english"].encode("utf-8") if x["kind"] == "thing" else lr_json({"operation": x["term"], "t_row": x["t_row"], "english": x["english"]}))))
        for r in x["table"]:
            births.append(("%s.%s" % (x["id"], r["index"]), blob(lr_json(dict((c, r[c]) for c in LR_CLAUSE_COLS if c != "thing")))))
        x["decl"], x["checks"] = ([], [])
        if x["kind"] == "operation":
            x["decl"], x["checks"] = lr_side_declarations(x["term"], recs, held)
            for (k, req, dg, dv, extra) in x["decl"]:
                body = {"input": k, "required": req}
                if dg:
                    body["default"] = dv
                if extra:
                    body["from"] = "payload_from"
                births.append(("%s.in.%s" % (x["id"], k), blob(lr_json(body))))
            for n, c in enumerate(x["checks"], 1):
                births.append(("%s.ck%d" % (x["id"], n), blob(lr_json(c, True))))
    rels.append((LR_FW, LR_ROOT, LR_EM))
    for x in needed:
        t = x["id"]
        if x["kind"] == "operation":
            rels.append((t, LR_KIND_CLASS, ("lit", AC_NEST)))
        rels.append((t, LR_FW, LR_EM))
        n_bf = 0
        for b in x["built_from"]:
            if b == "given":
                continue
            if b in thing_ids:
                rels.append((t, b, LR_FIELD_PREFIX + "built-from"))
                n_bf += 1
            else:
                outside.append((t, b))
        n_rows = 0
        for r in x["table"]:
            me = "%s.%s" % (t, r["index"])
            n_rows += 1
            if r["role"] == "clause" and "." in r["index"]:
                parent = "%s.%s" % (t, r["index"].rsplit(".", 1)[0])
            elif r["role"] == "clause":
                parent = "%s.p" % t
            else:
                parent = t
            rels.append((me, parent, LR_EM))
            kind, tgt = lr_call(look, t, r["call"], ambiguous)
            if kind == "row":
                rels.append((me, "%s.%s" % (tgt["thing"], tgt["index"]), LR_FIELD_PREFIX + "call"))
            elif kind == "thing":
                rels.append((me, tgt, LR_FIELD_PREFIX + "call"))
            elif kind == "outside":
                outside.append((t + "." + r["index"], tgt))
            world_text = "-" if (r["role"] == "input" and r["form"] != "bound") else r["world"]          # NOTE[CC1B] TE1C's check reads a world field as references except on an input that is not 'bound'; read the same way
            for field, text, allow_p in (("arg", r["args"], False), ("world", world_text, False), ("scope", r["not_scope"], True)):
                for tok in lr_tok(text):
                    row = lr_local(look, t, tok, allow_p)
                    if row is None:
                        raise Refused("%s %s: the %s %r is no input, no clause and not the parent of %s" % (t, r["index"], field, tok, t))
                    rels.append((me, "%s.%s" % (t, row["index"]), LR_FIELD_PREFIX + field))
            if r["role"] in ("clause", "output"):
                for tok in lr_tok(r["reads"]):
                    if LR_CLAUSE_REF.match(tok):
                        row = lr_local(look, t, tok)
                        if row is None:
                            raise Refused("%s %s: the reads %r names no clause of %s" % (t, r["index"], tok, t))
                        rels.append((me, "%s.%s" % (t, row["index"]), LR_FIELD_PREFIX + "reads"))
        for (k, req, dg, dv, extra) in x["decl"]:
            rels.append(("%s.in.%s" % (t, k), t, LR_EM))
            n_rows += 1
        for n, c in enumerate(x["checks"], 1):
            me = "%s.ck%d" % (t, n)
            rels.append((me, t, LR_EM))
            n_rows += 1
            if c.get("check") in base_pos:
                rels.append((me, c["check"], LR_FIELD_PREFIX + "check-kind"))
            else:
                outside.append((me, "check kind " + str(c.get("check"))))
            if c.get("param") and any(k == c["param"] for (k, _r, _d, _v, _e) in x["decl"]):
                rels.append((me, "%s.in.%s" % (t, c["param"]), LR_FIELD_PREFIX + "check-param"))
        expect[t] = {"rows": n_rows, "built_from": n_bf}
    # the positions: every spec is one line; a birth's id is its own line's position
    new_names = []
    pos = {}
    k = base_n
    for (nm, _h) in births:
        k += 1
        if nm in base_pos or nm in pos:
            raise Refused("the added name %r is already born" % nm)
        pos[nm] = k
        new_names.append((lf.id_text(k), nm))
    first_rel = base_n + len(births) + 1
    t3 = base_lines[0].split(" ")[5]
    def ident(nm):
        if isinstance(nm, tuple):
            return nm[1]
        return lf.id_text(pos[nm]) if nm in pos else lf.id_text(base_pos[nm])
    seal, founder = ident(LR_SEAL), ident(LR_FOUNDER)
    refused_names, refused = set(), []
    law, fallback = {}, []                     # operation thing -> (actor name, rule name): the old declaring row's own (NB1's form); the founder and CAP-IS-LAW where that name is not born once in the candidate
    for x in needed:
        if x["kind"] == "operation":
            old_row = lr_old_row(x["term"], recs, held)
            actor, rule = old_row if old_row else (LR_FOUNDER, LR_OP_RULE)
            if old_row is None:
                fallback.append((x["term"], "no old row: the founder and %s" % LR_OP_RULE))
            if actor not in base_pos:
                fallback.append((x["term"], "the actor %s is not born in the candidate: the founder" % actor))
                actor = LR_FOUNDER
            if rule not in base_pos:
                fallback.append((x["term"], "the rule %s is not born in the candidate: %s" % (rule, LR_OP_RULE)))
                rule = LR_OP_RULE
            for nm_ in (actor, rule):
                if nm_ in dup and nm_ not in refused_names:
                    refused_names.add(nm_)
                    for q in dup[nm_][1:]:
                        refused.append((nm_, "the birth %s (row %d) is a later birth of a living name: refused by L25, not used; the first birth %s (row %d) stands" % (lf.id_text(q), q, lf.id_text(base_pos[nm_]), base_pos[nm_])))
            law[x["id"]] = (actor, rule)

    def fmt(nm, birth):
        """(actor id, action id, rule id) of a row about the name nm: a row of an operation is a row of the law, every other row is the creator's assertion citing the sealing row's form."""
        root = nm.split(".")[0]
        if root in law:
            return ident(law[root][0]), (ident(LR_OP_BIRTH) if (birth and nm == root) else ident(LR_BIRTH if birth else LR_REL)), ident(law[root][1])
        return founder, ident(LR_BIRTH if birth else LR_REL), seal

    new_lines = []
    for (nm, h) in births:
        a_, act_, r_ = fmt(nm, True)
        new_lines.append("%s %s %s _ %s %s %s %s%s\n" % (a_, act_, ident(nm), r_, t3, t3, t3, "" if h is None else "\tsha256:" + h))
    for (me, tgt, det) in rels:
        a_, act_, r_ = fmt(me, False)
        new_lines.append("%s %s %s %s:%s %s %s %s %s\n" % (a_, act_, ident(me), ident(tgt), ident(det), r_, t3, t3, t3))
    accounting = lr_accounting(ledger, side, recs, held)
    keys = [(n, "named by the ledger row %s, no operation or act word of the pack or the held world" % t, t) for n, t in accounting["key"]]
    theatre = []
    for x in needed:
        if x["id"].startswith("L") and x["kind"] == "thing":
            cls = [r["reads"] for r in x["table"] if r["role"] == "class"]
            theatre.append((x["id"], x["term"], ";".join(cls), x["row"]["test"]))
    return {"refused": refused, "law": dict((t, (ident(a), ident(r))) for t, (a, r) in law.items()), "op_birth": ident(LR_OP_BIRTH), "fallback": fallback, "accounting": accounting, "new_lines": new_lines, "new_names": new_names, "blobs": blobs, "needed": needed, "expect": expect, "outside": outside, "ambiguous": ambiguous, "key_terms": keys,
            "theatre": theatre, "base_n": base_n, "first_rel": first_rel, "seal": seal, "founder": founder, "fw": ident(LR_FW), "em": ident(LR_EM), "ids": dict((nm, ident(nm)) for nm in pos),
            "birth": ident(LR_BIRTH), "rel": ident(LR_REL), "t3": t3, "field_built_from": ident(LR_FIELD_PREFIX + "built-from"), "kind_class": ident(LR_KIND_CLASS)}


def lr_parse(lines):
    """The added lines as tuples (line index from 1, actor, action, object, target value, target detail or None, rule piece, payload slot or None); a line that is not eight pieces is returned as ('BAD', index, text)."""
    out = []
    for i, ln in enumerate(lines, 1):
        text = ln[:-1] if ln.endswith("\n") else ln
        head, tab, slot = text.partition("\t")
        p = head.split(" ")
        if len(p) != 8:
            out.append(("BAD", i, text))
            continue
        tv, _, td = p[3].partition(":")
        out.append((i, p[0], p[1], p[2], tv, td or None, p[4], slot if tab else None, p[5:8]))
    return out


def lr_check_cite(parsed, res):
    """THE CITE (plan A2 ii, as ruled by mtr :9458 (2)): every row of a THING of the constitution cites the sealing row's form and no rule; every row of an OPERATION is a row of the LAW: its birth is the act CREATE-OP by the actor of the old
    declaring row, and it and every row under it cite that old row's rule, never the sealing row (an operation is never a z row, design/82 check 4)."""
    names = dict((v, k) for k, v in res["ids"].items())
    bad = []
    for t in parsed:
        if t[0] == "BAD":
            bad.append("line %s is not eight pieces" % t[1])
            continue
        i, actor, action, obj, tv, td, rule, slot, _tm = t
        root = names.get(obj, "?").split(".")[0]
        if root in res["law"]:
            want_actor, want_rule = res["law"][root]
            if rule != want_rule or rule == res["seal"]:
                bad.append("line %d: a row of the operation %s cites %s, not the rule %s of its old declaring row" % (i, root, rule, want_rule))
            if actor != want_actor:
                bad.append("line %d: a row of the operation %s has the actor %s, not %s" % (i, root, actor, want_actor))
            if obj == res["ids"][root] and action in (res["birth"], res["op_birth"]) and action != res["op_birth"]:
                bad.append("line %d: the birth of the operation %s is not a CREATE-OP row" % (i, root))
        elif rule != res["seal"]:
            bad.append("line %d cites %s, not the sealing row's form %s" % (i, rule, res["seal"]))
    return bad


def lr_kind_form(res):
    """The one form of row that may carry the geometry word as its detail: (the id of the kind class, the id of the relationship act, the ids of the step's operation things)."""
    return res["kind_class"], res["rel"], frozenset(res["ids"][x["id"]] for x in res["needed"] if x["kind"] == "operation")


def lr_check_text(parsed, t3, kind_form=None):
    """No byte of an added row outside ids, numbers, times and hash references: the actor, action and object are ids, the target an id with an id or a number as its one detail, the rule an id, the times the stand-in times, the slot a sha256 reference.
    With kind_form (lr_kind_form), the word of the geometry (AC_NEST) is also lawful as the detail of a row of the relationship act that links an operation thing of the step to the kind class, and on no other row."""
    bad = []
    for t in parsed:
        if t[0] == "BAD":
            continue
        i, actor, action, obj, tv, td, rule, slot, times = t
        for nm, v in (("actor", actor), ("action", action), ("object", obj), ("rule", rule)):
            if not LR_ID_PIECE.match(v):
                bad.append("line %d: the %s piece %r is not an id" % (i, nm, v))
        if tv != "_" and not LR_ID_PIECE.match(tv):
            bad.append("line %d: the target %r is not an id" % (i, tv))
        if td is not None and not LR_DETAIL_PIECE.match(td) and not (kind_form is not None and td == AC_NEST and tv == kind_form[0] and action == kind_form[1] and obj in kind_form[2]):
            bad.append("line %d: the detail %r is not an id or a number" % (i, td))
        if slot is not None and not LR_HASH_SLOT.match(slot):
            bad.append("line %d: the payload slot %r is not a hash reference" % (i, slot))
        if list(times) != [t3, t3, t3]:
            bad.append("line %d: the times %r are not the candidate's stand-in times" % (i, times))
    return bad


def names_of(res):
    """id -> name of the added things."""
    return dict((v, k) for k, v in res["ids"].items())


def lr_count(parsed, res):
    """THE COUNT, read from the written rows alone (not from the builder's lists): each needed thing's assertion row, its nesting link into the foundation world, its rows (the births nested under it by place rows) and its built-from rows.
    -> (the lines of COUNT.txt, the names of the things with anything missing)."""
    names = dict((v, k) for k, v in res["ids"].items())
    birth_at, nest_at, children, bf = {}, {}, collections.defaultdict(set), collections.Counter()
    for t in parsed:
        if t[0] == "BAD":
            continue
        i, actor, action, obj, tv, td, rule, slot, _tm = t
        if action in (res["birth"], res["op_birth"]) and slot is not None:
            birth_at.setdefault(obj, (i, action, rule))
        elif action == res["rel"]:
            if tv == res["fw"] and td == res["em"]:
                nest_at.setdefault(obj, i)
            elif td == res["field_built_from"]:
                bf[obj] += 1
            elif td == res["em"]:
                children[tv].add(obj)
    lines, missing = [], []
    for x in res["needed"]:
        t = x["id"]
        tid = res["ids"][t]
        seen, stack = set(), [tid]
        while stack:
            for c in children.get(stack.pop(), ()):
                if c in birth_at and c not in seen:
                    seen.add(c)
                    stack.append(c)
        under = sorted(seen)
        want = res["expect"][t]
        gaps = []
        want_birth = (res["op_birth"], res["law"][t][1]) if t in res["law"] else (res["birth"], res["seal"])          # a thing is asserted citing the sealing row; an operation is a CREATE-OP row of the law citing its rule
        if tid not in birth_at or birth_at[tid][1:] != want_birth:
            gaps.append("assertion row" if t not in res["law"] else "row of the law")
        if tid not in nest_at:
            gaps.append("nesting link")
        if len(under) != want["rows"]:
            gaps.append("rows %d of %d" % (len(under), want["rows"]))
        if bf[tid] != want["built_from"]:
            gaps.append("built-from rows %d of %d" % (bf[tid], want["built_from"]))
        if gaps:
            missing.append(t)
        lines.append("%s\t%s\t%s\t%s %s\tlink %s\trows %d of %d\tbuilt-from %d of %d\t%s" % (t, x["kind"], x["term"][:48], "law row" if t in res["law"] else "assertion", ("line %d" % birth_at[tid][0]) if tid in birth_at else "-", ("line %d" % nest_at[tid]) if tid in nest_at else "-",
                                                                                                     len(under), want["rows"], bf[tid], want["built_from"], "MISSING: " + ", ".join(gaps) if gaps else "present"))
    return lines, missing


def lr_count_text(res, parsed, hashes):
    lines, missing = lr_count(parsed, res)
    n = collections.Counter(x["kind"] for x in res["needed"])
    acc = res["accounting"]
    n_clause = sum(1 for x in res["needed"] if x["kind"] == "thing" and x["table"])
    head = ["COUNT of the needed things (AWIG-CC1B, resumed on mtr :9458; AWIG-LG1 part 1): the %d things of the clause table v4 and the %d things of the table of the ledger rows with no clause line, as creator's assertions, and ONE THING PER OPERATION NAME as a row of the law, read from the added rows alone." % (n_clause, n["thing"] - n_clause),
            "inputs by sha256: " + "; ".join("%s %s" % (k, v) for k, v in sorted(hashes.items())),
            "needed: %d (%d things, %d operations); present as rows in the flagged copy: %d; MISSING: %d%s" % (
                len(res["needed"]), n["thing"], n["operation"], len(res["needed"]) - len(missing), len(missing), (" -> " + ", ".join(missing)) if missing else ""),
            "the old record's operation names, action words and act kinds (the pack's CREATE-OP names, action words and defining rows of act kinds, the held world's): %d; each a side-file row: %d; unaccounted: %d%s" % (
                len(acc["ops"]), len(acc["by_side"]), len(acc["unaccounted"]), (" -> " + ", ".join(o for o, _w in acc["unaccounted"])) if acc["unaccounted"] else ""),
            "the ledger's 52 operation rows hold %d names, each a side-file row (side-file rows %d); key terms listed apart (KEY-TERMS.tsv): %d" % (
                len(acc["ledger_names"]), len(acc["ledger_names"]) - len(acc["key"]), len(res["key_terms"])),
            "built_from ids outside the needed set (the K family and the other rows no table lists, other builds' rows), no row written, listed in OUTSIDE-REFS.tsv: %d references to %d ids" % (len(res["outside"]), len(set(b for _t, b in res["outside"]))),
            "columns: id, kind, term, assertion row (a thing) or row of the law (an operation), nesting link into the foundation world, rows under it (found of expected), built-from rows (found of expected), verdict"]
    return "\n".join(head + lines) + "\n", missing


def lr_tsv(head, rows):
    return "\t".join(head) + "\n" + "".join("\t".join(str(c) for c in r) + "\n" for r in rows)


def ledger_rows_run(a, out, base_lines, names_txt, checks):
    """THE FLAG --ledger-rows (AWIG-CC1B). Needs --by-reference. Writes DIR/ledger/: the copy of the candidate with the rows added at its end (candidate-founding.lines, candidate-names.tsv), the added rows alone (LEDGER-ROWS.lines,
    LEDGER-NAMES.tsv), their blobs, COUNT.txt, ROWS-BY-THING.tsv, KEY-TERMS.tsv, OUTSIDE-REFS.tsv, THEATRE.tsv and INPUTS.txt; appends its checks. The candidate files of DIR are not touched."""
    if not getattr(a, "by_reference", False):
        raise Refused("--ledger-rows needs --by-reference: the added rows hold hash references in their payload slots")
    res = lr_build(base_lines, names_txt, REPO, a.pack, a.held_world)
    res2 = lr_build(base_lines, names_txt, REPO, a.pack, a.held_world)
    equal = res["new_lines"] == res2["new_lines"] and res["new_names"] == res2["new_names"] and res["blobs"] == res2["blobs"]
    parsed = lr_parse(res["new_lines"])
    hashes = {"ledger v0.20": LR_LEDGER[1], "CLAUSES-v4.tsv": LR_CLAUSES[2], "operations side file": LR_SIDE[1], "table of the ledger rows with no clause line": LR_NO_CLAUSE[1]}
    count_txt, missing = lr_count_text(res, parsed, hashes)
    d = os.path.join(out, LR_DIR)
    names_all = names_txt + ("" if names_txt.endswith("\n") else "\n") + "".join("%s\t%s\n" % x for x in res["new_names"])
    write_text(os.path.join(d, "candidate-founding.lines"), "".join(base_lines) + "".join(res["new_lines"]))
    write_text(os.path.join(d, "candidate-names.tsv"), names_all)
    write_text(os.path.join(d, "LEDGER-ROWS.lines"), "".join(res["new_lines"]))
    write_text(os.path.join(d, "LEDGER-NAMES.tsv"), "".join("%s\t%s\n" % x for x in res["new_names"]))
    for h, b in sorted(res["blobs"].items()):
        write_bytes(os.path.join(d, "blobs", h), b)
    write_text(os.path.join(d, "COUNT.txt"), count_txt)
    write_text(os.path.join(d, "KEY-TERMS.tsv"), lr_tsv(("name", "why", "ledger_row"), res["key_terms"]))
    write_text(os.path.join(d, "LAW-ROWS.tsv"), lr_tsv(("id", "operation", "ledger_row", "actor_id", "rule_id"), [(x["id"], x["term"], x["t_row"], res["law"][x["id"]][0], res["law"][x["id"]][1]) for x in res["needed"] if x["kind"] == "operation"]))
    write_text(os.path.join(d, "LAW-FALLBACKS.tsv"), lr_tsv(("operation_or_name", "what"), res["fallback"] + res["refused"]))
    write_text(os.path.join(d, "OUTSIDE-REFS.tsv"), lr_tsv(("from", "outside_id"), res["outside"]))
    write_text(os.path.join(d, "AMBIGUOUS-CALLS.tsv"), lr_tsv(("thing", "call", "rows_with_that_name_in_the_called_thing", "taken"), [(t, c, ";".join(r), r[0]) for t, c, r in sorted(set((t, c, tuple(r)) for t, c, r in res["ambiguous"]))]))
    write_text(os.path.join(d, "THEATRE.tsv"), lr_tsv(("law", "term", "class_words_of_its_table", "its_own_ledger_test_column_verbatim"), res["theatre"]))
    write_text(os.path.join(d, "INPUTS.txt"), "".join("%s  %s\n" % (v, k) for k, v in sorted(hashes.items())))
    t3 = res["t3"]
    cite, text = lr_check_cite(parsed, res), lr_check_text(parsed, t3, lr_kind_form(res))
    base_b, added_b = "".join(base_lines).encode("utf-8"), "".join(res["new_lines"]).encode("utf-8")
    copy_b = read_bytes(os.path.join(d, "candidate-founding.lines"))
    unchanged = copy_b[:len(base_b)] == base_b and copy_b[len(base_b):] == added_b and read_bytes(os.path.join(out, "candidate-founding.lines")) == base_b and read_bytes(os.path.join(d, "LEDGER-ROWS.lines")) == added_b
    nm_ = names_of(res)
    n_law = sum(1 for t in parsed if t[0] != "BAD" and nm_.get(t[3], "?").split(".")[0] in res["law"])
    checks.append(("(CC1B ii) THE CITE: every row of a thing cites the sealing row's form (%s) and no rule; every row of an operation is a row of the LAW (CREATE-OP, the old declaring row's rule), never the sealing row" % res["seal"], not cite,
                   cite[:6] or ["PASS  %d added rows: %d of operations cite their rule, %d of things cite %s" % (len(parsed), n_law, len(parsed) - n_law, res["seal"])]))
    checks.append(("(CC1B iii) NO TEXT: no byte of an added row outside ids, numbers, times and hash references", not text, text[:6] or ["PASS  %d added rows, every piece an id, a number, a stand-in time or a sha256 reference" % len(parsed)]))
    checks.append(("(CC1B iv) ADDITIONS ONLY: the candidate copy less the added rows is the candidate byte for byte", unchanged, ["%s  %d candidate rows then %d added rows (%d births, %d relationship rows); %d added names" % (
        "PASS" if unchanged else "RED ", len(base_lines), len(res["new_lines"]), res["first_rel"] - res["base_n"] - 1, len(res["new_lines"]) - (res["first_rel"] - res["base_n"] - 1), len(res["new_names"]))]))
    checks.append(("(CC1B i) THE COUNT AT ZERO: every needed thing is present as rows in the flagged copy", not missing, [count_txt.splitlines()[2]] + (["RED  missing: " + ", ".join(missing)] if missing else [])))
    acc = res["accounting"]
    checks.append(("(CC1B i) EVERY OPERATION THE OS PERFORMS is one side-file row (one thing per operation name); every name of a ledger operation row is a side row", not acc["unaccounted"], ["%s  %d names of the old record, %d side rows; the ledger's operation rows hold %d names, %d key terms; unaccounted %d%s" % (
        "PASS" if not acc["unaccounted"] else "RED ", len(acc["ops"]), len(acc["by_side"]), len(acc["ledger_names"]), len(acc["key"]), len(acc["unaccounted"]), (": " + ", ".join(o for o, _w in acc["unaccounted"])) if acc["unaccounted"] else "")]))
    checks.append(("(CC1B vi) TWO BUILDS BYTE-EQUAL (the added rows, names and blobs)", equal, ["%s  %d rows, %d names, %d blobs" % ("PASS" if equal else "RED ", len(res["new_lines"]), len(res["new_names"]), len(res["blobs"]))]))
    return res



# ------------------------------------------------------------------------------------------------------------------------------------- THE DEFINITIONS FLAG (AWIG-DF1)
# NOTE[DF1] every decision below is also a line of NOTES.md in the build's evidence folder. The flag reads the held parameter rows the lift lists (HELD-INTERIM.tsv of the same run), the pack's and the held world's old definitions
# (read only), and the ledger flag's copy, and writes a COPY of that copy with rows ADDED AT ITS END (the same reason as CC1B's: a thing's id is the position of its birth row). mtr :9459: observed values are NOT a parameter's named
# choices; each held parameter's definition declares its kind (a named-choices dimension where its values are names: word 10's injective values), its value shape, and its range 'not stated', listed for the owner.
DF_DIR = "definitions"
DF_OBSERVED_CHOICES = False          # NOTE[DF1] mtr :9459: default off. True writes each parameter's observed values as choices nested in its definition and places the held values (run once for information, in no acceptance)
DF_KIND_NAME = "injective values"    # the kind of word 10 whose values are named things; the thing's name IS the module's kind name, so a checker reads the kind from the name
DF_SHAPES = ("one dot", "tuple")     # word 3: a value is one dot, or a tuple (a host holding two or more rows of the parameter)
DF_RANGE_NOT_STATED = "not stated"   # the declared range of a definition whose setup no old row names (listed for the owner in NOT-STATED.tsv)
DF_FIELDS = ("kind", "shape", "range")
DF_TWO_CHOICES = "two choices"      # AWIG-FR1 part 1C R1 (archi :10460): the kind word of the founder's made dimension members-told-by (word 10's two choices: the dots 0 and 1, names of the two sides); born here ONCE, spelled exactly as words.KINDS spells it
DF_DIMENSION = ("members-told-by", "set-by-condition", "set-by-listing")      # born by step 1's frame before the class of classes (tools/refound/table_gen.py KL1_DIMENSION, KL1_BY_CONDITION, KL1_BY_LISTING): the dimension and its two choices, in that order
DF_EXISTENCE = ("existence", "not-there", "there")      # AWIG-SH1 P3f R1 (archi :10567): born by step 1's frame before the class of classes (tools/refound/table_gen.py KL1_EXISTENCE, KL1_NOT_THERE, KL1_THERE): the parameter existence and its two choices, the value 0 and the value 1, in that order
DF_KIND_LINE = "line of numbers"     # the kind of a number parameter that the table of readings calls a count at the measure 1 (design/79 word 10); born ONCE here when the copy lacks it, reused by the actor-classes step
DF_NUMBER_TABLE = ("planning/method/AWIG-NUMBER-PARAMETERS-READ-ONE-BY-ONE-v0.1-2026-11-14.tsv", "0ba6bd5b477bb98dfb11a83f56fc92b4499ea51e23578469c6564ebe954c656b")          # the readings of the number parameters, read by path and sha256 as the ledger step reads the clause table
DF_READING_COUNT, DF_READING_LISTED = "a count at the measure 1", "listed"
DF_JOIN = re.compile("^(%s)-(.*)$" % lf.ID_PATTERN)          # a detail written 'parameter-value' (the lift's form): the id before the join sign, the value after it
DF_WHY = {"kind": "injective values: one dot per thing, the line is the things (design/79 word 10); a named-choices dimension whose range is not stated is NOT ATTACHED and holds no value",
          "one dot": "a value of this parameter is one dot (word 3)", "tuple": "a value of this parameter is a tuple of slots (word 3, tuple_slots): a host holds two or more rows of it",
          "not stated": "the range of this definition is not stated by any old row; the observed values are observations and never the range (mtr :9459)",
          DF_TWO_CHOICES: "two choices: the kind of word 10 whose two dots are named sides (0 and 1, names of the sides only); the kind of the dimension members-told-by (archi :10460)",
          DF_KIND_LINE: "a line of numbers: an origin and a unit with its measure (design/79 word 10); the kind of a number parameter that the table of readings reads as a count at the measure 1"}


def df_held_rows(text):
    """The held parameter rows of HELD-INTERIM.tsv: -> list of dicts (writing_line, part, source_old_row, row, payload, reason). A line that is not eight tab-separated fields is refused by name."""
    out = []
    lines = [x for x in text.split("\n") if x]
    head = lines[0].split("\t")
    for n, ln in enumerate(lines[1:], 2):
        f = ln.split("\t")
        if len(f) != len(head):
            raise Refused("HELD-INTERIM.tsv line %d holds %d fields, the header %d" % (n, len(f), len(head)))
        d = dict(zip(head, f))
        d["row"], d["payload"] = json.loads(d["row"]), json.loads(d["payload"])
        out.append(d)
    return out


def df_fate(row, observed=False):
    """The one fate of a held parameter row -> (fate, why). A row with no host or no value is LISTED with its reason; every other row has its parameter BORN WITH ITS DEFINITION (the value stays an observation of the record because
    the range is not stated); with DF_OBSERVED_CHOICES a value is PLACED after the later of the two things it names (the host and the choice)."""
    r = row["reason"]
    if r.startswith("handle:"):
        return "LISTED", "no host: the host is a row handle (%s)" % r
    if "with no declaration or link row of that object" in r:
        return "LISTED", "no host: %s" % r
    if "has no value in its target" in r:
        return "LISTED", "no value: %s" % r
    if "untold dimension" in r:
        return "LISTED", "no dimension is told for the value (%s)" % r
    if observed:
        return "PLACED", "the value is placed after the later of the host and the choice it names (%s)" % r
    return "BORN-WITH-DEFINITION", "the parameter is born with its definition; the value stays an observation (%s)" % r


def df_old_names(recs, held_old):
    """What the OLD rows name about a parameter, by the plain name: -> (param_kinds {name: set of words}, value_domain {name: [domains]}). Read only; a unit, an origin, a measure or a range is named by none of them."""
    kinds, dom = collections.defaultdict(set), collections.defaultdict(list)
    for r in list(recs) + list(held_old):
        if r.get("action") != "CREATE-OP":
            continue
        d = (r.get("payload") or {}).get("definition") or {}
        for k, v in (d.get("param_kinds") or {}).items():
            kinds[k].add(str(v))
        for c in d.get("checks") or []:
            if c.get("check") == "value_domain":
                dom[c.get("param")].append(list(c.get("domain") or []))
    return kinds, dom


def df_plain(target):
    for p in SCRATCH_PREFIXES:
        if target.startswith(p):
            return target[len(p):]
    return target


DF_COMPATIBLE_BIRTHS = ("CREATE-INFO",)          # NOTE[DF1] mtr :9544 (2): LF3. A held parameter is a piece of information the record names; a born thing of the respelled name whose birth row is CREATE-INFO is of a compatible kind. An operation, an actor, a view or a rule of the same spelling is not.


def df_resolve(target, base_lines, names_txt, taken):
    """LF3 (a name is spelled the same in every field that names a thing): -> (name of the born thing the parameter IS, or None, why). The respelled name is the target less its scratch prefix; exactly one born thing under that
    spelling (the full name or the name under a kind prefix), born by a compatible act, and not already the parameter of another target: then it IS that thing and its definition rows attach to it (no second birth); else the parameter is born under its own name."""
    pl = df_plain(target)
    ids = collections.OrderedDict()
    for ln in names_txt.splitlines():
        if ln:
            i, _, nm = ln.partition("\t")
            if nm == pl or any(nm == pre + pl for pre in lf.KIND_PREFIXES):
                ids[i] = nm
    if not ids:
        return None, "no thing of the respelled name %r is born: born under its own name" % pl
    if len(ids) > 1:
        return None, "%d things are born under the respelled name %r (%s): not one thing, born under its own name" % (len(ids), pl, ", ".join(sorted(ids.values())))
    (i, nm), = ids.items()
    pos = lf.parse_id(i)
    act_id = base_lines[pos - 1].split(" ")[1].partition(":")[0]
    act = None
    for ln in names_txt.splitlines():
        if ln.startswith(act_id + "\t"):
            act = ln.partition("\t")[2]
            break
    if act not in DF_COMPATIBLE_BIRTHS:
        return None, "the thing %s (%s) was born by %s, not of a compatible kind: born under its own name" % (nm, i, act)
    if nm in taken:
        return None, "the thing %s is already the parameter of %s: born under its own name" % (nm, taken[nm])
    return nm, "the respelled name %r names the thing %s (%s), born by %s: the parameter IS that thing" % (pl, nm, i, act)


def df_written(lines):
    """THE COUNTING FUNCTION of the step (the one reading of a written parameter): {id of a parameter thing: [its written values, in order]} - a detail written 'parameter-value' (the lift's form) on the action, the object or the target of a row."""
    out = collections.OrderedDict()
    for ln in lines:
        p = ln.split("\t", 1)[0].split(" ")
        for piece in p[1:4]:
            _v, _, det = piece.partition(":")
            m = DF_JOIN.match(det) if det else None
            if m:
                out.setdefault(m.group(1), []).append(m.group(2))
    return out


def df_folded(lines):
    """{id of a parameter thing: how many rows of the candidate hold a written value of it}: the count of df_written."""
    return collections.Counter(collections.OrderedDict((k, len(v)) for k, v in df_written(lines).items()))


def df_form_of(v):
    """The form of one written value, told from its text (archi :10009): 'reference' (ids joined by the join sign: declared dots or injective values), 'mark' (a whole number in base 62), else 'other'."""
    if v and all(RCK.ID_RE.fullmatch(x) for x in v.split(lf.JOIN)):
        return "reference"
    if v and all(c in lf.ALPHABET for c in v):
        return "mark"
    return "other"


def df_number_table(repo, table=None):
    """The readings of the number parameters: {name: (reading, why)}, from the table read by its path with its sha256 asserted (a different hash is a STOP). A reading that is neither 'a count at the measure 1' nor 'listed', and a name twice, are refused by name."""
    table = table or DF_NUMBER_TABLE
    out = collections.OrderedDict()
    for r in lr_rows(os.path.join(repo, table[0]), table[1], "the table of number parameters"):
        if r["reading"] not in (DF_READING_COUNT, DF_READING_LISTED):
            raise Refused("the table of number parameters: the reading %r of %r is neither %r nor %r" % (r["reading"], r["parameter"], DF_READING_COUNT, DF_READING_LISTED))
        if r["parameter"] in out:
            raise Refused("the table of number parameters holds the name %r twice" % r["parameter"])
        out[r["parameter"]] = (r["reading"], r["why"])
    return out


class DfId(str):
    """A thing named by its id (a written parameter is taken by the id its piece names), never by a name."""


def df_unaccounted(res, written):
    """The ids of the counting function's set that are neither a member with definition rows nor listed with a reason (the plant of PD1 part 2: a written parameter left out of the set is named here)."""
    members = set()
    for k in res["params"]:
        members.add(str(res["thing_of"][k]) if isinstance(res["thing_of"][k], DfId) else res["ident"](res["thing_of"][k]))
    return [i for i in written if i not in members]


def df_build(base_lines, names_txt, led, held_rows, recs, held_old, observed=False, np_table=None):
    """THE BUILD of the definition rows: -> a dict (new_lines, new_names, blobs, params, fates, ...). Pure: it writes nothing. THE SET: the held rows' parameters as always, and every id the counting function (df_written) finds in the copy;
    a written parameter is taken by its id (no finder by name, no second birth). np_table: the readings of the number parameters (df_number_table); None is an empty table (every number parameter is then listed)."""
    base_pos, dup = lr_names_map(names_txt)
    for nm in (LR_FOUNDER, LR_BIRTH, LR_REL, LR_SEAL, LR_FW, LR_EM):
        if nm not in base_pos or nm in dup:
            raise Refused("the candidate does not hold exactly one birth of the name %r this flag reads" % nm)
    base_n = len(base_lines)
    t3 = led["t3"]
    np_table = np_table or {}
    kinds_old, dom_old = df_old_names(recs, held_old)
    params = collections.OrderedDict()
    for h in held_rows:
        t = h["row"]["target"]
        p = params.setdefault(t, {"rows": [], "hosts": collections.Counter(), "values": [], "written": [], "name": t})
        p["rows"].append(h)
        p["hosts"][h["row"]["object"]] += 1
        v = h["payload"].get("value", h["payload"])
        if json.dumps(v, ensure_ascii=False) not in [json.dumps(x, ensure_ascii=False) for x in p["values"]]:
            p["values"].append(v)
    blobs, births, rels = {}, [], []

    def blob(b):
        hh = sha256_bytes(b)
        blobs[hh] = b
        return hh
    for f in DF_FIELDS:
        births.append((LR_FIELD_PREFIX + f, None))
    births.append((DF_KIND_NAME, blob(DF_WHY["kind"].encode("utf-8"))))
    for s in DF_SHAPES:
        births.append((s, blob(DF_WHY[s].encode("utf-8"))))
    births.append((DF_RANGE_NOT_STATED, blob(DF_WHY[DF_RANGE_NOT_STATED].encode("utf-8"))))
    for f in DF_FIELDS:
        rels.append((LR_FIELD_PREFIX + f, LR_FW, LR_EM))
    for nm in (DF_KIND_NAME,) + DF_SHAPES + (DF_RANGE_NOT_STATED,):
        rels.append((nm, LR_FW, LR_EM))
    # AWIG-FR1 part 1C R1: THE ONE DEFINITION OF THE FOUNDER's DIMENSION members-told-by, in the form of every held parameter's (a kind row, a shape row, a range row, its two choices nested with EM), written whether or not DF_OBSERVED_CHOICES is on; the dimension and its choices
    # are born by step 1's frame (found once there), the kind word 'two choices' is born here once with the other kind words; a name born twice, or not born, is refused
    dim, ch0, ch1 = DF_DIMENSION
    for nm in DF_DIMENSION:
        if nm not in base_pos or nm in dup:
            raise Refused("the candidate does not hold exactly one birth of the name %r that the founder's dimension needs (born by step 1's frame)" % nm)
    if DF_TWO_CHOICES in base_pos or DF_TWO_CHOICES in [b[0] for b in births]:
        raise Refused("the kind word %r is already born: it is born once, here" % DF_TWO_CHOICES)
    births.append((DF_TWO_CHOICES, blob(DF_WHY[DF_TWO_CHOICES].encode("utf-8"))))
    rels.append((DF_TWO_CHOICES, LR_FW, LR_EM))
    rels.append((dim, DF_TWO_CHOICES, LR_FIELD_PREFIX + "kind"))
    rels.append((dim, DF_SHAPES[0], LR_FIELD_PREFIX + "shape"))
    rels.append((dim, DF_RANGE_NOT_STATED, LR_FIELD_PREFIX + "range"))
    rels.append((ch0, dim, LR_EM))
    rels.append((ch1, dim, LR_EM))
    # AWIG-SH1 P3f R1 (archi :10567): THE PARAMETER existence, in the same form as members-told-by (a kind row, a shape row, a range row, its two choices nested with EM, the order of the EM rows telling the value 0 and the value 1); its own two choices; the kind word
    # 'two choices' is the one born above, never born again; a name born twice, or not born, is refused
    ex, ex0, ex1 = DF_EXISTENCE
    for nm in DF_EXISTENCE:
        if nm not in base_pos or nm in dup:
            raise Refused("the candidate does not hold exactly one birth of the name %r that the parameter existence needs (born by step 1's frame)" % nm)
    rels.append((ex, DF_TWO_CHOICES, LR_FIELD_PREFIX + "kind"))
    rels.append((ex, DF_SHAPES[0], LR_FIELD_PREFIX + "shape"))
    rels.append((ex, DF_RANGE_NOT_STATED, LR_FIELD_PREFIX + "range"))
    rels.append((ex0, ex, LR_EM))
    rels.append((ex1, ex, LR_EM))
    info = collections.OrderedDict()
    thing_of, lf3_why, taken, listed, kind_of = {}, {}, {}, collections.OrderedDict(), {}
    written = df_written(base_lines)          # THE SET'S OTHER HALF: every id the counting function finds, with its written values
    name_of_id = {}
    carriers = collections.Counter()
    for ln in names_txt.splitlines():
        if ln:
            i, _, nm = ln.partition("\t")
            name_of_id[i] = nm
            carriers[nm] += 1
    merged = {}
    for t, p in params.items():
        if t in base_pos or t in [b[0] for b in births]:
            raise Refused("the parameter name %r is already born" % t)
        shape = DF_SHAPES[1] if any(c >= 2 for c in p["hosts"].values()) else DF_SHAPES[0]
        info[t] = {"shape": shape}
        exists, why = df_resolve(t, base_lines, names_txt, taken)          # NOTE[DF1] LF3, mtr :9544 (2)
        lf3_why[t] = why
        if exists:
            taken[exists] = t
            thing_of[t] = exists
            tid = lf.id_text(base_pos[exists])
            p["name"] = t
            p["name_in_copy"] = exists
            if tid in written:          # a held parameter whose thing also holds written values: ONE member, the rows once
                p["written"] = written[tid]
                merged[tid] = t
        else:
            thing_of[t] = t
            births.append((t, blob(lr_json({"old_target": t, "rows": len(p["rows"]), "hosts": len(p["hosts"])}, True))))
            p["nest"] = True          # its nesting link is laid in the loop below, directly before its definition rows (the place it always had)
    for tid, vs in written.items():          # a written parameter is taken by its id: the thing the piece names IS the parameter
        if tid in merged:
            continue
        nm = name_of_id.get(tid, tid)
        params[tid] = {"rows": [], "hosts": collections.Counter(), "values": [], "written": vs, "name": nm, "name_in_copy": nm}
        thing_of[tid] = DfId(tid)
        lf3_why[tid] = "a written parameter, taken by its id %s (%d written values)" % (tid, len(vs))
        info[tid] = {"shape": DF_SHAPES[0]}
    need_line = False
    for key, p in params.items():
        wv = p["written"]
        if any(RCK.value_dots(v) >= 2 for v in wv):          # the shape of a written value is the checker's own count of its dots
            info[key]["shape"] = DF_SHAPES[1]
        forms = collections.Counter(df_form_of(v) for v in wv)
        kind_of[key] = DF_KIND_NAME
        if "reference" in forms and "mark" in forms:
            raise Refused("the parameter %r (%s) holds references AND marks (%s): STOP, to the architect (archi :10009 part V7); no row is written for it" % (p["name"], key, dict(forms)))
        if not wv or set(forms) == {"reference"}:
            continue
        if "other" in forms:
            listed[key] = "a written value of this parameter is of a form the step does not read (neither a reference nor a mark: %s)" % dict(forms)
            continue
        nm = p["name_in_copy"]          # a number parameter: every written value is a mark; its kind comes from the table, never by default
        row = np_table.get(nm)
        if row is None:
            listed[key] = "number parameter: the table of readings holds no row for the name %r; a kind is never defaulted" % nm
        elif carriers[nm] != 1:
            listed[key] = "number parameter: the name %r is carried by %d things of the copy; the table reads a name, not a thing" % (nm, carriers[nm])
        elif row[0] == DF_READING_LISTED:
            listed[key] = "number parameter listed by the table of readings: %s" % row[1]
        else:
            kind_of[key] = DF_KIND_LINE
            need_line = True
    for key, p in params.items():
        if p.get("nest"):
            rels.append((key, LR_FW, LR_EM))
        if key in listed:
            continue
        rels.append((thing_of[key], kind_of[key], LR_FIELD_PREFIX + "kind"))
        rels.append((thing_of[key], info[key]["shape"], LR_FIELD_PREFIX + "shape"))
        rels.append((thing_of[key], DF_RANGE_NOT_STATED, LR_FIELD_PREFIX + "range"))
    if need_line and DF_KIND_LINE not in base_pos:          # the word 'line of numbers' is born ONCE: here, when the copy lacks it
        births.append((DF_KIND_LINE, blob(DF_WHY[DF_KIND_LINE].encode("utf-8"))))
        rels.append((DF_KIND_LINE, LR_FW, LR_EM))
    if need_line and DF_KIND_LINE in dup:
        raise Refused("the word %r is born more than once in the candidate" % DF_KIND_LINE)
    choice_of = {}
    if observed:
        for t, p in params.items():
            if t in listed:
                continue
            for v in p["values"]:
                cn = "%s/%s" % (t, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
                if cn in base_pos or cn in [b[0] for b in births]:
                    raise Refused("the choice name %r is already born" % cn)
                births.append((cn, None))
                rels.append((cn, thing_of[t], LR_EM))
                choice_of[(t, json.dumps(v, ensure_ascii=False))] = cn
    new_names, pos = [], {}
    k = base_n
    for (nm, _h) in births:
        k += 1
        pos[nm] = k
        new_names.append((lf.id_text(k), nm))
    ident = lambda nm: str(nm) if isinstance(nm, DfId) else (lf.id_text(pos[nm]) if nm in pos else lf.id_text(base_pos[nm]))
    seal, founder, birth_a, rel_a = ident(LR_SEAL), ident(LR_FOUNDER), ident(LR_BIRTH), ident(LR_REL)
    new_lines = []
    for (nm, h) in births:
        new_lines.append("%s %s %s _ %s %s %s %s%s\n" % (founder, birth_a, ident(nm), seal, t3, t3, t3, "" if h is None else "\tsha256:" + h))
    for (me, tgt, det) in rels:
        new_lines.append("%s %s %s %s:%s %s %s %s %s\n" % (founder, rel_a, ident(me), ident(tgt), ident(det), seal, t3, t3, t3))
    fates, placed = [], 0
    for h in held_rows:
        fate, why = df_fate(h, observed)
        t = h["row"]["target"]
        host = h["row"]["object"]
        if fate == "PLACED":
            v = h["payload"].get("value", h["payload"])
            cn = choice_of.get((t, json.dumps(v, ensure_ascii=False)))
            if host in base_pos and cn and h["row"]["actor"] in base_pos and h["row"]["rule_cited"] in base_pos:
                new_lines.append("%s %s %s %s:%s %s %s %s %s\n" % (ident(h["row"]["actor"]), rel_a, ident(host), ident(cn), ident(thing_of[t]), ident(h["row"]["rule_cited"]), t3, t3, t3))
                placed += 1
            else:
                fate, why = "LISTED", "no host or no actor or rule born in the candidate for the placed value (%s)" % h["reason"]
        if t in listed and fate in ("BORN-WITH-DEFINITION", "PLACED"):
            fate, why = "LISTED", "the parameter carries no definition row and stands on the list: %s (%s)" % (listed[t], h["reason"])
        fates.append((h["writing_line"], h["part"], h["source_old_row"], host, t, json.dumps(h["payload"], ensure_ascii=False), fate, why, ident(thing_of[t])))
    defs = []
    for t, p in params.items():
        pl = df_plain(t) if t in info and not isinstance(thing_of[t], DfId) else p["name"]
        is_w = isinstance(thing_of[t], DfId)
        ov = sorted(set(p["written"])) if is_w else p["values"]
        reason = lf3_why[t] + ((" | %d written values stand untouched (kinds of value: %s)" % (len(p["written"]), dict(collections.Counter(df_form_of(v) for v in p["written"])))) if p["written"] and not is_w else "")
        reason += (" | NO DEFINITION ROW: %s" % listed[t]) if t in listed else ""
        defs.append((p["name"], ident(thing_of[t]), "-" if t in listed else kind_of[t], "-" if t in listed else info[t]["shape"], "-" if t in listed else DF_RANGE_NOT_STATED, len(p["rows"]), len(p["hosts"]),
                     "|".join(sorted(kinds_old.get(pl, ()))) or "-", json.dumps(dom_old.get(pl, []), ensure_ascii=False) if dom_old.get(pl) else "-", "yes" if (is_w or df_plain(t) in base_pos) else "no",
                     json.dumps(ov, ensure_ascii=False), ("written: " + str(thing_of[t])) if is_w else (("IS " + thing_of[t]) if thing_of[t] != t else "born as " + t), reason))
    return {"new_lines": new_lines, "new_names": new_names, "blobs": blobs, "params": params, "fates": fates, "defs": defs, "ident": ident, "seal": seal, "founder": founder, "t3": t3, "base_n": base_n,
            "births": births, "rels": rels, "placed": placed, "thing_of": thing_of, "listed": listed, "kind_of": kind_of, "written": written, "kind": ident(DF_KIND_NAME), "range": ident(DF_RANGE_NOT_STATED), "field_kind": ident(LR_FIELD_PREFIX + "kind"), "field_shape": ident(LR_FIELD_PREFIX + "shape"),
            "field_range": ident(LR_FIELD_PREFIX + "range"), "fw": ident(LR_FW), "em": ident(LR_EM), "rel": rel_a, "birth": birth_a}


def df_read_back(res):
    """From the WRITTEN rows alone: for each parameter id, whether a kind row, a shape row and a range row exist. -> {param name: (has kind, has shape, has range)}."""
    parsed = lr_parse(res["new_lines"])
    have = collections.defaultdict(set)
    for t in parsed:
        if t[0] == "BAD":
            continue
        _i, _a, action, obj, tv, td, _r, _s, _tm = t
        if action == res["rel"]:
            for fld, key in ((res["field_kind"], "kind"), (res["field_shape"], "shape"), (res["field_range"], "range")):
                if td == fld:
                    have[obj].add(key)
    return dict((t, tuple(k in have[res["ident"](res["thing_of"][t])] for k in DF_FIELDS)) for t in res["params"])


def df_list_rows(res):
    """THE ONE LIST (NOT-STATED.tsv): one line for each parameter of the set. The columns of today keep their order; the id of the thing is the new last column. A listed parameter's line holds its reason and empty fields."""
    rows = []
    for key, x in zip(res["params"], res["defs"]):          # defs is built in the order of params
        p = res["params"][key]
        if key in res["listed"]:
            rows.append((x[0], x[1], "", "none", "", "no definition row: " + res["listed"][key], "", "", x[1]))
        else:
            rows.append((x[0], x[1], DF_RANGE_NOT_STATED, "written", len(p["written"]), "the range is not stated; the definition rows are written with the declared dot 'not stated' (kind: %s)" % res["kind_of"][key], x[10], "the range of this parameter", x[1]))
    return rows


def definitions_run(a, out, led, checks):
    """THE FLAG --definitions (AWIG-DF1). Needs --by-reference and --ledger-rows. Writes DIR/definitions/: the copy of the ledger flag's copy with the definition rows added at its end (candidate-founding.lines, candidate-names.tsv),
    the added rows alone, their blobs, FATES.tsv (one line per held parameter row), DEFINITIONS.tsv (read back from the written rows), NOT-STATED.tsv and INPUTS.txt; appends its checks. The files of DIR and of DIR/ledger are not touched."""
    if not (getattr(a, "by_reference", False) and led is not None):
        raise Refused("--definitions needs --by-reference and --ledger-rows: the definition rows are added to the ledger flag's copy")
    observed = DF_OBSERVED_CHOICES
    led_lines = read_text(os.path.join(out, LR_DIR, "candidate-founding.lines")).splitlines(True)
    led_names_txt = read_text(os.path.join(out, LR_DIR, "candidate-names.tsv"))
    recs, held_old = lr_old_definitions(a.pack, a.held_world)
    held_rows = df_held_rows(read_text(os.path.join(out, "HELD-INTERIM.tsv")))
    np_table = df_number_table(REPO)          # NOTE[PD1] the readings of the number parameters, by path and sha256
    res = df_build(led_lines, led_names_txt, led, held_rows, recs, held_old, observed, np_table)
    res2 = df_build(led_lines, led_names_txt, led, held_rows, recs, held_old, observed, np_table)
    equal = res["new_lines"] == res2["new_lines"] and res["new_names"] == res2["new_names"] and res["blobs"] == res2["blobs"] and res["fates"] == res2["fates"]
    d = os.path.join(out, DF_DIR)
    names_all = led_names_txt + ("" if led_names_txt.endswith("\n") else "\n") + "".join("%s\t%s\n" % x for x in res["new_names"])
    write_text(os.path.join(d, "candidate-founding.lines"), "".join(led_lines) + "".join(res["new_lines"]))
    write_text(os.path.join(d, "candidate-names.tsv"), names_all)
    write_text(os.path.join(d, "DEFINITIONS-ROWS.lines"), "".join(res["new_lines"]))
    write_text(os.path.join(d, "DEFINITIONS-NAMES.tsv"), "".join("%s\t%s\n" % x for x in res["new_names"]))
    for h, b in sorted(res["blobs"].items()):
        write_bytes(os.path.join(d, "blobs", h), b)
    write_text(os.path.join(d, "FATES.tsv"), lr_tsv(("writing_line", "part", "source_old_row", "host", "parameter", "payload", "fate", "why", "parameter_id"), res["fates"]))
    write_text(os.path.join(d, "DEFINITIONS.tsv"), lr_tsv(("parameter", "id", "kind", "shape", "range", "rows", "hosts", "old_param_kinds", "old_value_domain", "plain_name_already_born", "observed_values", "thing", "lf3_reason"), res["defs"]))
    write_text(os.path.join(d, "NOT-STATED.tsv"), lr_tsv(("parameter", "thing", "range", "definition_rows", "folded_values_standing", "reason", "observed_values_not_the_range", "the_owner_names", "thing_id"), df_list_rows(res)))          # THE ONE LIST: every parameter of the set, one line each; the name first, the id last
    hashes = {"HELD-INTERIM.tsv rows": str(len(held_rows)), "definitions mode": "observed choices (information)" if observed else "range not stated (mtr :9459)", DF_NUMBER_TABLE[0]: DF_NUMBER_TABLE[1]}
    write_text(os.path.join(d, "INPUTS.txt"), "".join("%s  %s\n" % (v, k) for k, v in sorted(hashes.items())))
    parsed = lr_parse(res["new_lines"])
    text = lr_check_text(parsed, res["t3"])
    cite = ["line %s cites %s, not the sealing row's form %s" % (t[0], t[6], res["seal"]) for t in parsed if t[0] != "BAD" and t[6] != res["seal"] and not observed]
    base_b, added_b = "".join(led_lines).encode("utf-8"), "".join(res["new_lines"]).encode("utf-8")
    copy_b = read_bytes(os.path.join(d, "candidate-founding.lines"))
    unchanged = copy_b[:len(base_b)] == base_b and copy_b[len(base_b):] == added_b and read_bytes(os.path.join(d, "DEFINITIONS-ROWS.lines")) == added_b
    one_fate = len(res["fates"]) == len(held_rows) and all(f[6] in ("LISTED", "BORN-WITH-DEFINITION", "PLACED", "NOT-DEFINED") for f in res["fates"])
    back = df_read_back(res)
    missing = [t for t, v in back.items() if t not in res["listed"] and not all(v)]
    leaked = [t for t in res["listed"] if any(back[t])]
    unaccounted = df_unaccounted(res, res["written"])
    probe = DV.check_definition(DF_KIND_NAME, None)
    refused = DV.value_in_definition(DF_KIND_NAME, None, "any-value")
    probe_l = DV.check_definition(DF_KIND_LINE, None)
    refused_l = DV.value_in_definition(DF_KIND_LINE, None, "any-value")
    mod_ok = ((not probe["attached"]) and probe["missing"] == ["line"] and (not refused[0]) and refused[1] and refused[1][0].kind == "not-attached"
              and (not probe_l["attached"]) and bool(probe_l["missing"]) and (not refused_l[0]) and refused_l[1] and refused_l[1][0].kind == "not-attached")          # the step's probe reads BOTH kind words
    n_by = collections.Counter(f[6] for f in res["fates"])
    checks.append(("(DF1 iii) ONE FATE EACH: every held parameter row has exactly one line in FATES.tsv", one_fate, ["%s  %d held rows, %d fate lines: %s" % ("PASS" if one_fate else "RED ", len(held_rows), len(res["fates"]), dict(n_by))]))
    checks.append(("(DF1 iv) ADDITIONS ONLY: the definitions copy less the added rows is the ledger flag's copy byte for byte", unchanged, ["%s  %d candidate rows then %d added rows; %d added names; %d parameters" % (
        "PASS" if unchanged else "RED ", len(led_lines), len(res["new_lines"]), len(res["new_names"]), len(res["params"]))]))
    checks.append(("(DF1 ii) THE CITE AND NO TEXT: every added row cites the sealing row's form, and no byte of one lies outside ids, numbers, times and hash references", not (text or cite), (text + cite)[:6] or ["PASS  %d added rows" % len(parsed)]))
    checks.append(("(DF1 i) EVERY PARAMETER IS DEFINED: a kind row, a shape row and a range row, read back from the written rows", not missing, ["%s  %d parameters; %d with all three rows, %d listed with no row (the one list holds the reason)%s" % (
        "PASS" if not missing else "RED ", len(back), len(back) - len(missing) - len(res["listed"]), len(res["listed"]), (" -> missing: " + ", ".join(missing[:8])) if missing else "")]))
    checks.append(("(DF1 i-b) A LISTED PARAMETER CARRIES NO DEFINITION ROW AND STANDS ON THE LIST WITH ITS REASON: no kind, shape or range row is written for it", not leaked, ["%s  %d parameters listed with no definition row%s" % (
        "PASS" if not leaked else "RED ", len(res["listed"]), (" -> definition rows found: " + ", ".join(leaked[:8])) if leaked else "")]))
    n_listed_w = len([k for k in res["listed"] if res["ident"](res["thing_of"][k]) in res["written"]])
    checks.append(("(PD1 vii) THE SET: every id the counting function finds is a parameter of the step (its three rows, or listed with its reason); a written parameter is taken by its id", not unaccounted, ["%s  %d ids found, %d with rows, %d listed%s" % (
        "PASS" if not unaccounted else "RED ", len(res["written"]), len(res["written"]) - len(unaccounted) - n_listed_w, n_listed_w, (" -> left out: " + ", ".join(unaccounted[:8])) if unaccounted else "")]))
    checks.append(("(DF1 v) THE MODULE'S ANSWER for the definition written: injective values with no line is not attached, and a value proposed in it is refused at the attachment by name", mod_ok, ["%s  attached=%s lacks=%s; value refused: %s" % (
        "PASS" if mod_ok else "RED ", probe["attached"], probe["missing"], refused[1][0].named() if refused[1] else "NOT REFUSED")]))
    checks.append(("(DF1 vi) TWO BUILDS BYTE-EQUAL (the added rows, names, blobs and fates)", equal, ["%s  %d rows, %d names, %d blobs, %d fates" % ("PASS" if equal else "RED ", len(res["new_lines"]), len(res["new_names"]), len(res["blobs"]), len(res["fates"]))]))
    return res


# ------------------------------------------------------------------------------------------------------------------------------------- THE ACTOR-CLASSES FLAG (AWIG-CC5)
# NOTE[CC5] every decision below is also a line of NOTES.md in the build's evidence folder. The flag reads the pack copy's actor classes (pack:actor-classes, the system class of CONST-ACTOR-CATEGORY, pack:axis-category, pack:familiar-names with
# their regions, pack:class-ceilings), the ledger v0.20 (sha asserted) and the term expressions (sha asserted), and writes a COPY of the definitions copy (with --definitions) or of the ledger flag's copy with rows ADDED AT ITS END (a thing's id is the
# position of its birth row). The class things are the word things the candidate already holds (no word founded twice); each is found by its NS link into its pack, never by its name ('driver' is born twice in the candidate).
AC_DIR = "actor-classes"
AC_TERM_EXPRESSIONS = ("planning/method/AWIG-TERM-EXPRESSIONS-v0.3-2026-11-02.tsv", "83f23652963fc4b0fae94b5152200b0d651a6145beb8060dce141e04fe00c3d7")          # the expression rows (the T rows' first landing); the ledger v0.20 carries the landed T rows
AC_NEST = "NS"                                  # the geometry word of a membership link, written as the WORD in the detail slot, as the candidate's own links to a class (owner in human, SYSTEM in system) write it (lift.py NEST)
AC_KIND_VALUES, AC_KIND_LINE = "injective values", "line of numbers"          # word 10's kinds; the first is DF1's name for a named-choices dimension, reused when the base holds it
AC_FIELD_KIND, AC_FIELD_ORIGIN, AC_FIELD_MEASURE, AC_FIELD_RANGE = LR_FIELD_PREFIX + "kind", LR_FIELD_PREFIX + "origin", LR_FIELD_PREFIX + "measure", LR_FIELD_PREFIX + "range"
AC_A02_SETUP = {"origin": "0", "measure": "1"}          # NOTE[CC5] A02 is a point on SCOT's gradient: a line of numbers, origin 0 (a blob), measure 1, range 0 to 1 (a fully declared thing); a point between the ends needs a finer measure the CLASS declares (ledger A02), so none is written here
AC_A02_RANGE = "0 to 1"
AC_A02_ENDS = {"0": "unstructured (a blob: a value read under no dimension but its hash)", "1": "structured (a fully declared thing)"}
AC_DOTS = collections.OrderedDict([          # NOTE[CC5] the dots of each distinction, the ledger's own words (clause names of the A rows) or design/79 section 6's 'word' column, hyphenated where the written form's separator would split them
    ("A01", ("observed", "asserted")), ("A02", ("0", "1")), ("A03", ("touching", "not-touching")), ("A04", ("single", "multiple")), ("A05", ("originates", "reacts")),
    ("A06", ("sensor", "display", "program", "none")), ("A07", ("persistent", "one-happening")), ("A08", ("genesis", "constitution", "later-act")), ("A09", ("direct", "mediated")), ("A10", ("unique", "copied"))])
AC_IDS = tuple(AC_DOTS)
AC_A01_PLACEMENT = {"inside": "observed", "outside": "asserted"}          # NOTE[CC5] the owner :9500: A01 is inside or outside the OS; the dots keep v0.20's names until the next version, so the reading is written by PLACEMENT: inside = observed, outside = asserted
AC_A01_BY_CATEGORY = {"human": "outside", "ai": "outside", "program": "inside"}          # :9499/:9500 'human and llm API and internet incoming stuff are outside', 'programs ... inside'
AC_A01_BY_NAME = {"driver": "inside", "firmware": "inside"}          # :9500 'firmware is still within the os' (his later word over the old category counterparty, SW-21); the driver is a program of ours
AC_A01_CITE = "owner :9499 and :9500 (confirmed 'Yes'); words side file v0.1 line 1"
AC_TAG_END = {"S": "1", "U": "0"}          # NOTE[CC5] the tag set {S} is the structured end of SCOT's gradient (point 1), {U} the unstructured end (point 0); a set holding more than one tag states no one point
AC_AXIS_MAP = (("tags", "A02"), ("single-or-organisation", "A04"))          # NOTE[CC5] the old axes that ARE a distinction of the ten by name and by source (SCOT M8 structured or unstructured; SCOT M1 single or multiple); 'hardware' is NOT mapped to A03 (no row equates them: RAISE)
AC_A02_CONFLICT = {"LLM-model": "design/79 v0.35 section 6 (Example) reads an LLM over an API as structured, while the old region's tags are [U] (the unstructured arm): the old tag names a judgment arm, A02 names where the OUTPUT lies"}          # NOTE[CC5] CONFLICT shown, never harmonised (rule 7): the reading is OPEN until mtr rules which reading governs
AC_OLD_AXES = ("category", "tags", "single-or-organisation", "seen", "ruled", "hardware")
AC_W22 = {"glass": "verified", "sealed": "unverified"}          # :9500 'verified or unverified is W22's two readings of an actor's information'; the old axis 'seen' (glass, sealed) is that reading; information only, no row is written for it (it is not one of the ten)
AC_SKIPPED_CATEGORY = ("none",)          # the category axis's second level is the absence of a category (an actor in no category), not a class of actors


def ac_pack_row(recs, obj):
    """The LAST CREATE-INFO row of a pack object (the live one: the first row of pack:actor-classes, with its 'agentic' levels, is superseded by the second). -> payload or None."""
    hit = [r for r in recs if r.get("action") == "CREATE-INFO" and r.get("object") == obj]
    return hit[-1]["payload"] if hit else None


def ac_old_classes(recs):
    """THE ACTOR CLASSES OF THE OLD RECORD, read from the pack copy's rows: the category classes (pack:actor-classes' live levels, the system class CONST-ACTOR-CATEGORY names, pack:axis-category's counterparty), the seven familiar names with their
    regions, and the actors each class holds (the CREATE-ACTOR rows and CONST-ACTOR-CATEGORY's system_actors). -> {classes: [dict], actors: [(actor, class)], skipped: [(name, reason)]}."""
    ac = ac_pack_row(recs, "pack:actor-classes")
    ce = ac_pack_row(recs, "pack:class-ceilings")
    ax = ac_pack_row(recs, "pack:axis-category")
    fn = ac_pack_row(recs, "pack:familiar-names")
    rule = [r for r in recs if r.get("action") == "CREATE-RULE" and r.get("object") == "CONST-ACTOR-CATEGORY"]
    if not (ac and ce and ax and fn and rule):
        raise Refused("the pack copy lacks a row the actor classes are read from (pack:actor-classes, pack:class-ceilings, pack:axis-category, pack:familiar-names or CONST-ACTOR-CATEGORY)")
    rp = rule[0]["payload"]
    if " or system" not in rp["text"] or not rp.get("system_actors"):
        raise Refused("CONST-ACTOR-CATEGORY does not name the category 'system' with its system_actors")
    classes, skipped = [], []
    caps = ce.get("capabilities") or {}
    for w in ac["levels"]:
        classes.append({"name": w, "group": "category", "pack": "pack:actor-classes", "region": None, "ceiling": list(caps[w]) if w in caps else None, "relations": []})
    classes.append({"name": "system", "group": "category", "pack": None, "region": None, "ceiling": None, "relations": []})
    for w in ax["levels"]:
        if w in AC_SKIPPED_CATEGORY:
            skipped.append((w, "the absence of a category (an actor in no category), the second level of pack:axis-category: not a class of actors"))
        else:
            classes.append({"name": w, "group": "category", "pack": "pack:axis-category", "region": None, "ceiling": None, "relations": []})
    regions = fn["regions"]
    for w in fn["levels"]:
        reg = regions[w]
        classes.append({"name": L.RESPELL.get(w, w), "group": "familiar", "pack": "pack:familiar-names", "region": dict((k, list(v)) for k, v in reg["axes"].items()), "ceiling": None, "relations": list(reg.get("relations") or [])})
    names = [c["name"] for c in classes]
    if len(set(names)) != len(names):
        raise Refused("two classes of the old record carry one name: %s" % sorted(n for n in set(names) if names.count(n) > 1))
    actors = []
    for r in recs:
        if r.get("action") == "CREATE-ACTOR":
            actors.append((r["payload"]["actor_id"], r["payload"]["actor_class"]))
    for a_ in rp["system_actors"]:
        if (a_, "system") not in actors:
            actors.append((a_, "system"))
    for a_, c_ in actors:
        if c_ not in names:
            raise Refused("the actor %s is in the class %s, which is no class of the old record" % (a_, c_))
    return {"classes": classes, "actors": actors, "skipped": skipped}


def ac_a01(cl):
    """-> (dot or None, source or open reason). A01 by PLACEMENT (the owner :9500)."""
    name = cl["name"]
    if name in AC_A01_BY_NAME:
        old = (" (the old region held the category %s: his later word governs)" % cl["region"]["category"][0]) if cl["region"] and cl["region"]["category"] != ["program"] else ""
        return AC_A01_PLACEMENT[AC_A01_BY_NAME[name]], "%s: %s is %s the OS%s" % (AC_A01_CITE, name, AC_A01_BY_NAME[name], old)
    cat = name if cl["group"] == "category" else (cl["region"]["category"][0] if len(cl["region"]["category"]) == 1 else None)
    if cat in AC_A01_BY_CATEGORY:
        return AC_A01_PLACEMENT[AC_A01_BY_CATEGORY[cat]], "%s: category %s is %s the OS" % (AC_A01_CITE, cat, AC_A01_BY_CATEGORY[cat])
    return None, "the owner's word names a human, an AI API and what comes in from the internet (outside) and the programs, the drivers and the firmware (inside); it does not name %s (category %s)" % (name, cat or "none stated")


def ac_axis(cl, axis):
    """A reading from an old axis the ten share by name -> (dot or None, source or open reason). A class that holds one value of the axis states it; one that holds several states no reading."""
    if cl["group"] == "category":
        extra = ""
        if cl["ceiling"] is not None and axis == "tags":
            extra = "; pack:class-ceilings holds the arms %s for it, a capability (which rule it may be the arm of), not a reading of its output" % cl["ceiling"]
        return None, "a category class has no region in the old record: no row states its %s%s" % (axis, extra)
    vals = cl["region"].get(axis)
    if axis == "tags":
        if cl["name"] in AC_A02_CONFLICT:
            return None, "CONFLICT, both sides kept: pack:familiar-names region %s tags %s; %s" % (cl["name"], vals, AC_A02_CONFLICT[cl["name"]])
        if vals is not None and len(vals) == 1 and vals[0] in AC_TAG_END:
            return AC_TAG_END[vals[0]], "pack:familiar-names region %s: tags %s (the end of the gradient: %s)" % (cl["name"], vals, AC_A02_ENDS[AC_TAG_END[vals[0]]].split(" (")[0])
    else:
        if vals is not None and len(vals) == 1:
            return {"single": "single", "organisation": "multiple"}[vals[0]], "pack:familiar-names region %s: %s %s (an organisation is the multiple)" % (cl["name"], axis, vals)
    return None, "pack:familiar-names region %s holds %s on the old axis %s: more than one value, so no one reading" % (cl["name"], vals, axis)


def ac_readings(cl):
    """THE TEN READINGS OF ONE CLASS -> OrderedDict {A01..A10: (dot or None, source or the reason it is open)}. A reading is STATED only by the old region (an axis the ten share by name, holding one value) or by the owner's word; every other is OPEN."""
    out = collections.OrderedDict()
    out["A01"] = ac_a01(cl)
    for axis, ident in AC_AXIS_MAP:
        out[ident] = ac_axis(cl, axis)
    for k in AC_IDS:
        if k not in out:
            hw = ""
            if k == "A03" and cl["region"] is not None:
                hw = "; the old axis 'hardware' holds %s for it, and no row equates that axis with A03 (RAISE)" % cl["region"].get("hardware")
            out[k] = (None, "no row of the old record and no word of the owner states this reading of any class%s" % hw)
    return collections.OrderedDict((k, out[k]) for k in AC_IDS)


def ac_w22(cl):
    """Information only (not one of the ten, no row): the old axis 'seen' read as W22's two readings (:9500)."""
    if cl["region"] is None:
        return "-"
    v = cl["region"].get("seen") or []
    return AC_W22[v[0]] if len(v) == 1 else "-"


def ac_id_names(names_txt):
    """id text -> name for every line of a names file (the first line of an id stands)."""
    out = {}
    for ln in names_txt.splitlines():
        if ln:
            i, _, nm = ln.partition("\t")
            out.setdefault(i, nm)
    return out


def ac_class_ids(base_lines, names_txt, old, base_pos, id_name):
    """The id of each class thing IN THE CANDIDATE: the member of its pack by an NS link (a name may be born twice: 'driver', 'human'); the system class is the one thing of that name. -> ({class name: id int}, {(actor name, class id): link line index})."""
    rel = base_pos[LR_REL]
    links = {}
    for k, ln in enumerate(base_lines, 1):
        p = ln.split("\t")[0].split(" ")
        if len(p) == 8 and p[1] == lf.id_text(rel) and ":" in p[3]:
            t, _, d = p[3].partition(":")
            if d == AC_NEST and "-" not in t and "-" not in p[2] and ":" not in p[2]:
                links.setdefault((lf.parse_id(p[2]), lf.parse_id(t)), k)
    out = {}
    for cl in old["classes"]:
        w = cl["name"]
        if cl["pack"] is None:
            ids = sorted(set(lf.parse_id(i) for i, n in id_name.items() if n == w))
        else:
            ids = sorted(set(o for (o, t) in links if id_name.get(lf.id_text(o)) == w and id_name.get(lf.id_text(t)) == cl["pack"]))
        if len(ids) != 1:
            raise Refused("the class %r is not exactly one thing of the candidate (%d found by %s): STOP, plan section 7 (a)" % (w, len(ids), "its link into " + cl["pack"] if cl["pack"] else "its name"))
        out[w] = ids[0]
    return out, links


def ac_build(base_lines, names_txt, led, old, ledger_rows):
    """THE BUILD of the actor-class rows -> a dict (new_lines, new_names, blobs, classes, readings, members, dims). Pure: it writes nothing."""
    base_pos, dup = lr_names_map(names_txt)
    for nm in (LR_FOUNDER, LR_BIRTH, LR_REL, LR_SEAL, LR_FW, LR_EM, LR_FIELD_PREFIX + "built-from") + AC_IDS:
        if nm not in base_pos or nm in dup:
            raise Refused("the candidate does not hold exactly one birth of the name %r this flag reads" % nm)
    id_name = ac_id_names(names_txt)
    cls_id, links = ac_class_ids(base_lines, names_txt, old, base_pos, id_name)
    base_n = len(base_lines)
    t3 = led["t3"]
    terms = dict((r["id"], r["term"]) for r in ledger_rows)
    blobs, births, rels = {}, [], []

    def blob(b):
        h = sha256_bytes(b)
        blobs[h] = b
        return h

    def need(nm, text):
        """A name this flag needs: the base's own birth when it holds one (DF1's kind word and fields), else born here."""
        if nm in dup:
            raise Refused("the name %r is born more than once in the candidate" % nm)
        if nm in base_pos:
            return False
        births.append((nm, blob(text.encode("utf-8") if isinstance(text, str) else text)))
        return True
    new_things = []
    for nm, why in ((AC_FIELD_KIND, "the field of a dimension's kind"), (AC_FIELD_ORIGIN, "the field of a line of numbers' origin"), (AC_FIELD_MEASURE, "the field of a line of numbers' measure"), (AC_FIELD_RANGE, "the field of a dimension's range")):
        if need(nm, why):
            new_things.append(nm)
    for nm, why in ((AC_KIND_VALUES, "injective values: one dot per thing, the line is the things (design/79 word 10); the kind of a distinction whose readings are named choices"),
                    (AC_KIND_LINE, "a line of numbers: an origin and a unit with its measure (design/79 word 10); the kind of A02, a point on SCOT's gradient")):
        if need(nm, why):
            new_things.append(nm)
    dims = collections.OrderedDict()
    for k in AC_IDS:
        dn = k + ".dim"
        kind = AC_KIND_LINE if k == "A02" else AC_KIND_VALUES
        dots = AC_DOTS[k]
        body = {"distinction": k, "term": terms[k], "kind": kind, "dots": list(dots), "source": "design/79 v0.35 section 6 and the ledger v0.20 row %s" % k}
        if k == "A02":
            body.update({"origin": AC_A02_SETUP["origin"], "measure": AC_A02_SETUP["measure"], "range": AC_A02_RANGE, "ends": AC_A02_ENDS,
                         "note": "a point between the ends needs a finer measure, which the class that reads there declares (ledger A02); no point between is written here"})
        if k == "A01":
            body["note"] = "the dots keep v0.20's names; a class's value is written by PLACEMENT, inside the OS = observed, outside it = asserted (the owner :9500)"
        births.append((dn, blob(lr_json(body, True))))
        for d in dots:
            dbody = {"dimension": dn, "dot": d}
            if k == "A02":
                dbody["mark"] = d
                dbody["end"] = AC_A02_ENDS[d]
            if k == "A01":
                dbody["placement"] = "inside the OS" if d == "observed" else "outside the OS"
            births.append(("%s.%s" % (dn, d), blob(lr_json(dbody, True))))
        if k == "A02":
            for part, val in (("origin", AC_A02_SETUP["origin"]), ("measure", AC_A02_SETUP["measure"]), ("range", AC_A02_RANGE)):
                births.append(("%s.%s" % (dn, part), blob(val.encode("utf-8"))))
        dims[k] = {"name": dn, "kind": kind, "dots": list(dots)}
    for nm in new_things:
        rels.append((nm, LR_FW, LR_EM))
    for k in AC_IDS:
        dn = k + ".dim"
        rels.append((dn, k, LR_EM))
        rels.append((dn, dims[k]["kind"], AC_FIELD_KIND))
        for d in dims[k]["dots"]:
            rels.append(("%s.%s" % (dn, d), dn, LR_EM))
        if k == "A02":
            for part, fld in (("origin", AC_FIELD_ORIGIN), ("measure", AC_FIELD_MEASURE), ("range", AC_FIELD_RANGE)):
                rels.append(("%s.%s" % (dn, part), dn, LR_EM))
                rels.append((dn, "%s.%s" % (dn, part), fld))
    readings, opens = collections.OrderedDict(), []
    for cl in old["classes"]:
        rd = ac_readings(cl)
        readings[cl["name"]] = rd
    # membership: the actors the old record puts in a class are nested in it by an NS link; a link the candidate holds stays, a missing one is added (the actor is found by its name, which must be one thing)
    members, added_links = [], []
    for actor, cname in old["actors"]:
        cid = cls_id[cname]
        aids = sorted(set(lf.parse_id(i) for i, n in id_name.items() if n == actor))
        have = [a_ for a_ in aids if (a_, cid) in links]
        if have:
            members.append((actor, cname, have[0], "in the candidate (line %d)" % links[(have[0], cid)]))
            continue
        if actor not in base_pos or actor in dup:
            raise Refused("the actor %r is not exactly one thing of the candidate, so no member link can be added for it" % actor)
        members.append((actor, cname, base_pos[actor], "added here"))
        added_links.append((("id", base_pos[actor]), ("id", cid), ("lit", AC_NEST)))
    rels.extend(added_links)
    stated = []
    for cl in old["classes"]:
        for k, (dot, _src) in readings[cl["name"]].items():
            if dot is not None:
                stated.append((("id", cls_id[cl["name"]]), "%s.%s.%s" % (k, "dim", dot), k + ".dim"))
    rels.extend(stated)
    new_names, pos = [], {}
    k_ = base_n
    for (nm, _h) in births:
        k_ += 1
        if nm in base_pos or nm in pos:
            raise Refused("the added name %r is already born" % nm)
        pos[nm] = k_
        new_names.append((lf.id_text(k_), nm))

    def ident(x):
        if isinstance(x, tuple):
            return lf.id_text(x[1]) if x[0] == "id" else x[1]
        return lf.id_text(pos[x]) if x in pos else lf.id_text(base_pos[x])
    seal, founder, birth_a, rel_a = ident(LR_SEAL), ident(LR_FOUNDER), ident(LR_BIRTH), ident(LR_REL)
    new_lines = []
    for (nm, h) in births:
        new_lines.append("%s %s %s _ %s %s %s %s%s\n" % (founder, birth_a, ident(nm), seal, t3, t3, t3, "" if h is None else "\tsha256:" + h))
    for (me, tgt, det) in rels:
        new_lines.append("%s %s %s %s:%s %s %s %s %s\n" % (founder, rel_a, ident(me), ident(tgt), ident(det), seal, t3, t3, t3))
    all_names = dict(id_name)
    all_names.update(dict(new_names))
    return {"new_lines": new_lines, "new_names": new_names, "blobs": blobs, "classes": old["classes"], "cls_id": cls_id, "readings": readings, "members": members, "dims": dims, "births": births, "rels": rels,
            "ident": ident, "seal": seal, "founder": founder, "t3": t3, "base_n": base_n, "rel": rel_a, "birth": birth_a, "em": ident(LR_EM), "ns": AC_NEST, "field_kind": ident(AC_FIELD_KIND),
            "fw": ident(LR_FW), "id_name": all_names, "skipped": old["skipped"], "built_from_field": ident(LR_FIELD_PREFIX + "built-from")}


def ac_read_back(res):
    """From the WRITTEN rows alone (res['new_lines'] and the names): -> {kinds: {Ak: kind name}, dots: {Ak: [dot]}, readings: {(class id text, Ak): dot}, members: [(actor id text, class id text)]}."""
    nm = res["id_name"]
    kinds, dots, readings, members = {}, collections.defaultdict(list), {}, []
    for t in lr_parse(res["new_lines"]):
        if t[0] == "BAD":
            continue
        _i, _a, action, obj, tv, td, _r, _s, _tm = t
        if action != res["rel"] or td is None:
            continue
        dname = nm.get(td, "")
        if td == res["field_kind"]:
            kinds[nm[obj][:-4]] = nm[tv]
        elif td == res["em"] and nm.get(tv, "").endswith(".dim") and nm.get(obj, "").startswith(nm[tv] + ".") and nm[obj][len(nm[tv]) + 1:] in AC_DOTS.get(nm[tv][:-4], ()):
            dots[nm[tv][:-4]].append(nm[obj][len(nm[tv]) + 1:])
        elif dname.endswith(".dim") and nm.get(tv, "").startswith(dname + ".") and nm[tv][len(dname) + 1:] in AC_DOTS.get(dname[:-4], ()):
            readings[(obj, dname[:-4])] = nm[tv][len(dname) + 1:]
        elif td == res["ns"]:
            members.append((obj, tv))
    return {"kinds": kinds, "dots": dict(dots), "readings": readings, "members": members}


def ac_gradient_problems(rb):
    """A02 IS A POINT ON THE GRADIENT (plan A2 iii): its dimension is a line of numbers set up to the module's basic level, and every reading of it is a mark that line names; a two-choice A02 is refused by name."""
    bad = []
    kind = rb["kinds"].get("A02")
    if kind != AC_KIND_LINE:
        bad.append("A02 is declared %r: refused by name, a structured-or-unstructured reading is a point on SCOT's gradient (a line of numbers, a point between the ends allowed), never a two-choice (ledger A02, design/79 section 6)" % (kind,))
        return bad
    d = DV.check_definition(AC_KIND_LINE, AC_A02_SETUP)
    if not d["attached"]:
        bad.append("A02's line of numbers is not attached: its setup lacks %s" % d["missing"])
        return bad
    for (_c, k), dot in sorted(rb["readings"].items()):
        if k == "A02":
            v, why = DV.check_value(d["dimension"], dot)
            if why:
                bad.append("a reading of A02, the mark %s: %s" % (dot, why[0].named()))
    for dot in rb["dots"].get("A02", []):
        v, why = DV.check_value(d["dimension"], dot)
        if why:
            bad.append("A02's dot %s: %s" % (dot, why[0].named()))
    return bad


def ac_read_by_class(res, rb):
    """-> OrderedDict {class name: OrderedDict {Ak: dot or None}} from the read-back (the written rows), in the classes' order."""
    out = collections.OrderedDict()
    for cl in res["classes"]:
        cid = lf.id_text(res["cls_id"][cl["name"]])
        out[cl["name"]] = collections.OrderedDict((k, rb["readings"].get((cid, k))) for k in AC_IDS)
    return out


def ac_pairs(read, classes):
    """EVERY PAIR OF CLASSES compared on the ten readings -> list of (a, b, status, differing, open). APART: a distinction both state differs; EQUAL: all ten stated by both and equal; NO-STATED-DIFFERENCE: no stated difference and a reading open on a side."""
    out = []
    names = [c["name"] for c in classes]
    for i, a_ in enumerate(names):
        for b_ in names[i + 1:]:
            diff = [k for k in AC_IDS if read[a_][k] is not None and read[b_][k] is not None and read[a_][k] != read[b_][k]]
            opn = [k for k in AC_IDS if read[a_][k] is None or read[b_][k] is None]
            out.append((a_, b_, "APART" if diff else ("EQUAL" if not opn else "NO-STATED-DIFFERENCE"), diff, opn))
    return out


def ac_pair_problems(pairs, listed):
    """PLAN A2 (iv-b): each pair of classes differs on at least one stated reading, or stands in EQUAL-PAIRS.tsv; a listed pair that differs is stale. -> list of problems, each naming the pair."""
    bad = []
    for a_, b_, status, diff, opn in pairs:
        if status != "APART" and (a_, b_) not in listed:
            bad.append("the pair (%s, %s) differs on no stated reading (%s) and is not in EQUAL-PAIRS.tsv" % (a_, b_, "all ten equal" if status == "EQUAL" else "open: " + ",".join(opn)))
        if status == "APART" and (a_, b_) in listed:
            bad.append("the pair (%s, %s) is listed in EQUAL-PAIRS.tsv and differs on %s" % (a_, b_, ",".join(diff)))
    return bad


def ac_old_separators(a_, b_, classes):
    """What the OLD record separates two classes by, information for archi (never a reading): the old axes whose sets differ and the relations. -> text."""
    ca, cb = [c for c in classes if c["name"] == a_][0], [c for c in classes if c["name"] == b_][0]
    if ca["region"] is None or cb["region"] is None:
        return "-"
    out = ["%s: %s against %s" % (ax, ca["region"].get(ax), cb["region"].get(ax)) for ax in AC_OLD_AXES if ca["region"].get(ax) != cb["region"].get(ax)]
    if ca["relations"] != cb["relations"]:
        out.append("relations: %s against %s" % (ca["relations"], cb["relations"]))
    return "; ".join(out) or "nothing: the same region and the same relations"


def ac_no_term_on_class(res, ledger_rows, expr_rows, copy_lines):
    """PLAN (b), NO TERM STANDS ON A CLASS: no ledger row, no expression row and no built-from row of the candidate names a class. -> (violations [text], info [text]). A built_from token is a class when it spells a class name or a class thing's id; the term
    R04 'actor class' is the NOTION of a class, not a class, and its callers are listed as information (RAISE: whether a term that calls the notion stands on a class)."""
    words = set(c["name"].lower() for c in res["classes"])          # a built_from is a list of ids split by spaces, so a class is spelled as the candidate spells it (the hyphenated familiar names)
    cids = set(lf.id_text(i) for i in res["cls_id"].values())
    term_of = dict((r["id"], (r["term"] or "").strip().lower()) for r in ledger_rows)
    bad, info = [], []
    for label, rows in (("ledger v0.20", ledger_rows), ("term expressions v0.3", expr_rows)):
        for r in rows:
            for tok in r["built_from"].split():
                if tok.lower() in words or tok in cids or term_of.get(tok, "") in words:
                    bad.append("%s row %s builds from %s, a class" % (label, r["id"], tok))
    callers = [r["id"] for r in ledger_rows if "R04" in r["built_from"].split()]
    info.append("%d ledger rows call R04, the term 'actor class' (the notion of a class, not a class): %s" % (len(callers), " ".join(callers)))
    bf = res["built_from_field"]
    n_bf = 0
    for ln in copy_lines:
        p = ln.split("\t")[0].split(" ")
        if len(p) == 8 and ":" in p[3]:
            t, _, d = p[3].partition(":")
            if d == bf:
                n_bf += 1
                if t in cids:
                    bad.append("a built-from row of the candidate (object %s) names the class %s" % (p[2], t))
    info.append("%d built-from rows of the candidate copy read, %d ledger rows, %d expression rows" % (n_bf, len(ledger_rows), len(expr_rows)))
    return bad, info


def ac_plant_two_choice(res):
    """PLANT 1 (plan A2 iii): a copy of the result whose A02 dimension is declared a two-choice (the kind row of A02.dim points at a thing named 'two choices'). -> the copy."""
    out = dict(res)
    nm = dict(res["id_name"])
    tc_id = lf.id_text(res["base_n"] + len(res["births"]) + 1000)
    nm[tc_id] = "two choices"
    old_kind = res["ident"](AC_KIND_LINE)
    a02 = res["ident"]("A02.dim")
    lines = []
    for ln in res["new_lines"]:
        p = ln.split("\t")[0].split(" ")
        if len(p) == 8 and p[1] == res["rel"] and p[2] == a02 and p[3] == "%s:%s" % (old_kind, res["field_kind"]):
            ln = ln.replace(p[3], "%s:%s" % (tc_id, res["field_kind"]), 1)
        lines.append(ln)
    out["new_lines"], out["id_name"] = lines, nm
    return out


def ac_plant_copy_readings(read, src, dst):
    """PLANT 2 (plan A2 iv-b): a copy of the read-back table in which the class dst carries the readings of the class src. -> the copy."""
    out = collections.OrderedDict((c, collections.OrderedDict(v)) for c, v in read.items())
    out[dst] = collections.OrderedDict(out[src])
    return out


def ac_tsv_classes(res, read):
    """CLASSES.tsv: one line per class: its id, group, members, the ten readings (the dot, or OPEN), the W22 reading (information) and the old relations."""
    rows = []
    for cl in res["classes"]:
        mem = ",".join(a_ for a_, c_, _i, _w in res["members"] if c_ == cl["name"]) or "-"
        rd = [read[cl["name"]][k] or "OPEN" for k in AC_IDS]
        rows.append([cl["name"], lf.id_text(res["cls_id"][cl["name"]]), cl["group"], mem] + rd + [ac_w22(cl), ",".join(cl["relations"]) or "-"])
    return lr_tsv(["class", "id", "group", "members"] + list(AC_IDS) + ["w22_information_only", "old_relations"], rows)


def ac_tsv_open(res):
    rows = []
    for cl in res["classes"]:
        for k, (dot, why) in res["readings"][cl["name"]].items():
            if dot is None:
                rows.append([cl["name"], lf.id_text(res["cls_id"][cl["name"]]), k, why])
    return lr_tsv(["class", "id", "distinction", "why_open_and_what_the_record_holds"], rows)


def ac_tsv_stated(res):
    rows = []
    for cl in res["classes"]:
        for k, (dot, src) in res["readings"][cl["name"]].items():
            if dot is not None:
                rows.append([cl["name"], lf.id_text(res["cls_id"][cl["name"]]), k, dot, src])
    return lr_tsv(["class", "id", "distinction", "dot", "source"], rows)


def actor_classes_run(a, out, led, df, checks):
    """THE FLAG --actor-classes (AWIG-CC5). Needs --by-reference and --ledger-rows. Writes DIR/actor-classes/: a COPY of the definitions copy (with --definitions) or of the ledger flag's copy with the rows added at its end
    (candidate-founding.lines, candidate-names.tsv), the added rows alone, their blobs, CLASSES.tsv, STATED.tsv, OPEN.tsv, PAIRS.tsv, EQUAL-PAIRS.tsv, MEMBERS.tsv, DIMENSIONS.tsv and INPUTS.txt; appends its checks. The files of DIR, DIR/ledger and DIR/definitions are not touched."""
    if not (getattr(a, "by_reference", False) and led is not None):
        raise Refused("--actor-classes needs --by-reference and --ledger-rows: the added rows are added to the ledger flag's copy")
    src_dir = DF_DIR if df is not None else LR_DIR
    base_lines = read_text(os.path.join(out, src_dir, "candidate-founding.lines")).splitlines(True)
    base_names = read_text(os.path.join(out, src_dir, "candidate-names.tsv"))
    recs, _held_old = lr_old_definitions(a.pack, a.held_world)
    ledger_rows = lr_rows(os.path.join(REPO, LR_LEDGER[0]), LR_LEDGER[1], "the ledger v0.20")
    expr_rows = lr_rows(os.path.join(REPO, AC_TERM_EXPRESSIONS[0]), AC_TERM_EXPRESSIONS[1], "the term expressions v0.3")
    old = ac_old_classes(recs)
    res = ac_build(base_lines, base_names, led, old, ledger_rows)
    res2 = ac_build(base_lines, base_names, led, old, ledger_rows)
    equal = res["new_lines"] == res2["new_lines"] and res["new_names"] == res2["new_names"] and res["blobs"] == res2["blobs"] and res["readings"] == res2["readings"]
    d = os.path.join(out, AC_DIR)
    names_all = base_names + ("" if base_names.endswith("\n") else "\n") + "".join("%s\t%s\n" % x for x in res["new_names"])
    write_text(os.path.join(d, "candidate-founding.lines"), "".join(base_lines) + "".join(res["new_lines"]))
    write_text(os.path.join(d, "candidate-names.tsv"), names_all)
    write_text(os.path.join(d, "ACTOR-ROWS.lines"), "".join(res["new_lines"]))
    write_text(os.path.join(d, "ACTOR-NAMES.tsv"), "".join("%s\t%s\n" % x for x in res["new_names"]))
    for h, b in sorted(res["blobs"].items()):
        write_bytes(os.path.join(d, "blobs", h), b)
    rb = ac_read_back(res)
    read = ac_read_by_class(res, rb)
    pairs = ac_pairs(read, res["classes"])
    write_text(os.path.join(d, "CLASSES.tsv"), ac_tsv_classes(res, read))
    write_text(os.path.join(d, "STATED.tsv"), ac_tsv_stated(res))
    write_text(os.path.join(d, "OPEN.tsv"), ac_tsv_open(res))
    write_text(os.path.join(d, "PAIRS.tsv"), lr_tsv(("class_a", "class_b", "status", "differing_readings", "readings_open_on_a_side"), [(x, y, s, ",".join(df_) or "-", ",".join(op) or "-") for x, y, s, df_, op in pairs]))
    by_name = dict((c["name"], c) for c in res["classes"])
    eq = [(x, y, s, ",".join(op), ac_w22(by_name[x]) + " | " + ac_w22(by_name[y]), ac_old_separators(x, y, res["classes"])) for x, y, s, df_, op in pairs if s != "APART"]
    write_text(os.path.join(d, "EQUAL-PAIRS.tsv"), lr_tsv(("class_a", "class_b", "status", "readings_open_on_a_side", "w22_information_only_a_and_b", "what_the_old_record_separates_them_by_information_only"), eq))
    write_text(os.path.join(d, "MEMBERS.tsv"), lr_tsv(("actor", "class", "actor_id", "link"), [(a_, c_, lf.id_text(i_), w_) for a_, c_, i_, w_ in res["members"]]))
    write_text(os.path.join(d, "DIMENSIONS.tsv"), lr_tsv(("distinction", "dimension", "dimension_id", "kind", "dots"), [(k, v["name"], res["ident"](v["name"]), v["kind"], " ".join("%s=%s" % (x, res["ident"]("%s.%s" % (v["name"], x))) for x in v["dots"])) for k, v in res["dims"].items()]))
    write_text(os.path.join(d, "SKIPPED.tsv"), lr_tsv(("name", "why_not_a_class"), res["skipped"]))
    hashes = {"ledger v0.20": LR_LEDGER[1], "term expressions v0.3": AC_TERM_EXPRESSIONS[1], "base copy": src_dir}
    write_text(os.path.join(d, "INPUTS.txt"), "".join("%s  %s\n" % (v, k) for k, v in sorted(hashes.items())))
    parsed = lr_parse(res["new_lines"])
    text = [x for x in lr_check_text(parsed, res["t3"]) if not x.endswith("the detail %r is not an id or a number" % AC_NEST)]          # the one geometry word of a membership link is the lift's own (NS), not text
    cite = ["line %s cites %s, not the sealing row's form %s" % (t[0], t[6], res["seal"]) for t in parsed if t[0] != "BAD" and t[6] != res["seal"]]
    base_b, added_b = "".join(base_lines).encode("utf-8"), "".join(res["new_lines"]).encode("utf-8")
    copy_b = read_bytes(os.path.join(d, "candidate-founding.lines"))
    unchanged = copy_b[:len(base_b)] == base_b and copy_b[len(base_b):] == added_b and read_bytes(os.path.join(d, "ACTOR-ROWS.lines")) == added_b
    # (ii) every class its ten: the written rows give each stated reading back, and every other reading is a line of OPEN.tsv
    n_stated = n_open = 0
    wrong = []
    for cl in res["classes"]:
        for k, (dot, _w) in res["readings"][cl["name"]].items():
            got = read[cl["name"]][k]
            if dot is None:
                n_open += 1
                if got is not None:
                    wrong.append("%s %s: open in OPEN.tsv and a row reads %s" % (cl["name"], k, got))
            else:
                n_stated += 1
                if got != dot:
                    wrong.append("%s %s: expected %s, the rows read %s" % (cl["name"], k, dot, got))
    n_slots = len(res["classes"]) * len(AC_IDS)
    open_lines = len(ac_tsv_open(res).splitlines()) - 1
    ok_ten = not wrong and n_stated + n_open == n_slots and open_lines == n_open
    grad = ac_gradient_problems(rb)
    plant1 = ac_gradient_problems(ac_read_back(ac_plant_two_choice(res)))
    cid_set = set(lf.id_text(i) for i in res["cls_id"].values())
    mem_back = set((o, t) for o, t in rb["members"])
    mem_have = set()
    for ln in base_lines:
        p = ln.split("\t")[0].split(" ")
        if len(p) == 8 and p[1] == res["rel"] and p[3].endswith(":" + res["ns"]):
            mem_have.add((p[2], p[3].partition(":")[0]))
    miss = [(a_, c_) for a_, c_, i_, _w in res["members"] if (lf.id_text(i_), lf.id_text(res["cls_id"][c_])) not in (mem_back | mem_have)]
    listed = set((x, y) for x, y, *_r in eq)
    pair_bad = ac_pair_problems(pairs, listed)
    swap = [x for x in ac_pair_problems(ac_pairs(ac_plant_copy_readings(read, "firmware", "human-user"), res["classes"]), listed) if "(human-user, firmware)" in x and "is not in EQUAL-PAIRS.tsv" in x]          # NOTE[CC5] PLANT 2: the pair the copy makes alike must be named
    nt_bad, nt_info = ac_no_term_on_class(res, ledger_rows, expr_rows, base_lines + res["new_lines"])
    n_by = collections.Counter(s for _x, _y, s, _d, _o in pairs)
    checks.append(("(CC5 i) ADDITIONS ONLY, THE CITE, NO TEXT: the actor-classes copy less the added rows is the base copy byte for byte; every added row cites the sealing row's form; no byte of one lies outside ids, numbers, times and hash references", unchanged and not (text or cite),
                   (text + cite)[:6] or ["%s  %d base rows then %d added rows (%d births, %d relationship rows); %d added names; base copy: %s" % ("PASS" if unchanged else "RED ", len(base_lines), len(res["new_lines"]), len(res["births"]), len(res["rels"]), len(res["new_names"]), src_dir)]))
    checks.append(("(CC5 ii) EVERY CLASS ITS TEN: each class's ten readings read back from the written rows as a value of its declared dimension, or a line of OPEN.tsv; the class's members nested by links", ok_ten and not miss,
                   wrong[:6] + (["RED  member link missing: %s" % miss] if miss else []) or ["PASS  %d classes x 10 readings = %d readings: %d stated and read back, %d open and listed; %d members nested (%d added links)" % (
                       len(res["classes"]), n_slots, n_stated, n_open, len(res["members"]), sum(1 for m in res["members"] if m[3] == "added here"))]))
    checks.append(("(CC5 iii) A02 ON THE GRADIENT: A02 is a line of numbers set up to the module's basic level and every reading of it a mark that line names; PLANT 1 (a two-choice A02 on a copy) is refused by name", not grad and bool(plant1),
                   grad[:4] + ([] if plant1 else ["RED  PLANT 1 was not refused"]) or ["PASS  A02 kind %s, %d readings; PLANT 1 refused: %s" % (rb["kinds"].get("A02"), sum(1 for (_c, k) in rb["readings"] if k == "A02"), plant1[0][:150])]))
    checks.append(("(CC5 iv) NO TERM STANDS ON A CLASS: no ledger row, no expression row and no built-from row of the candidate names a class", not nt_bad, nt_bad[:6] or (["PASS  0 rows build from a class"] + nt_info)))
    checks.append(("(CC5 iv-b) EVERY PAIR APART: each pair of classes differs on a stated reading or stands in EQUAL-PAIRS.tsv; PLANT 2 (firmware's readings copied onto human-user on a copy) is refused by name", not pair_bad and bool(swap),
                   pair_bad[:6] + ([] if swap else ["RED  PLANT 2 was not refused"]) or ["PASS  %d pairs: %s; PLANT 2 refused: %s" % (len(pairs), dict(n_by), swap[0][:170])]))
    checks.append(("(CC5 v) TWO BUILDS BYTE-EQUAL (the added rows, names, blobs and readings)", equal, ["%s  %d rows, %d names, %d blobs" % ("PASS" if equal else "RED ", len(res["new_lines"]), len(res["new_names"]), len(res["blobs"]))]))
    return res


# ------------------------------------------------------------------------------------------------------------------------------------- the re-homing flag (design/79 section 5.0: a rule with no region is a statement, refused at its decision row)
RH_DIR = "rehome"
RH_DRAFT, RH_APPROVE, RH_CREATE_OP, RH_LAW_CITED = "draft-rule", "approve-rule", "CREATE-OP", "law-cited"
RH_KEPT_DECISIONS = ("EXTERNAL-TUNNEL", "OWNER-TUNNEL", "SYS-RECORD")          # the three pack rules that hold region rows: their decision rows stay
RH_ACT_KINDS = tuple("ACT-KIND-%02d" % i for i in range(1, 13)) + ("INCARNATION-LOAD", "INCARNATION-END")          # the fourteen kinds of act the pack wrote as rules
RH_ID = re.compile(lf.ID_PATTERN)


def rh_read_list(path):
    """REHOME-LIST.tsv -> [{"name", "home" (a or b), "laws" [spelling of each law thing], "words"}]. A row with no home a or b is refused."""
    rows = []
    for ln in read_text(path).split("\n"):
        if not ln or ln.startswith("#") or ln.startswith("name\t"):
            continue
        c = ln.split("\t")
        if len(c) < 4 or c[1] not in ("a", "b"):
            raise Refused("REHOME-LIST: a row with no home a or b: %r" % ln[:90])
        rows.append({"name": c[0], "home": c[1], "laws": [] if c[2] == "-" else c[2].split(";"), "words": c[3]})
    if len(set(r["name"] for r in rows)) != len(rows):
        raise Refused("REHOME-LIST: a name stands in two rows")
    return rows


def rh_head(ln):
    """-> (the pieces before the tab, the rest from the tab or the newline)."""
    h, t, rest = ln.partition("\t")
    return h.rstrip("\n").split(" "), (t + rest if t else ("\n" if ln.endswith("\n") else ""))


def rh_obj(piece):
    return piece.split(":")[0]


def rh_pass(lines, names, rows, step1_len):
    """THE RE-HOMING PASS over the finished lines of a candidate copy. lines: the row lines (each with its newline); names: [(id, name)]; rows: the list; step1_len: how many lines step 1's own candidate holds.
    PART 1: the approve-rule row of each listed thing is not written (its draft row and every other row stay); for each home b thing, one row per law thing its list row names that the copy holds: the draft row's actor, act and cite,
    the object the thing with the detail law-cited, a dash and the law thing, directly after the latest of the thing's last own row of step 1, the law's birth row and the birth row of the word law-cited. PART 2: for each home a thing, every row whose object is the thing
    and whose act is draft-rule takes the act CREATE-OP. Every id is renumbered by the new positions. -> dict."""
    nm = dict(names)
    byname = collections.defaultdict(list)
    for i, n in names:
        byname[n].append(i)
    one = lambda n: byname[n][0] if len(byname.get(n, [])) == 1 else None
    draft, approve, create_op, lawcited = one(RH_DRAFT), one(RH_APPROVE), one(RH_CREATE_OP), one(RH_LAW_CITED)
    if None in (draft, approve, create_op):
        raise Refused("the copy holds no single thing named %s, %s or %s" % (RH_DRAFT, RH_APPROVE, RH_CREATE_OP))
    P = [rh_head(x) for x in lines]
    n = len(lines)

    def thing_of(name):
        c = [i for i in byname.get(name, []) + byname.get("grant:" + name, []) if lf.parse_id(i) <= n and P[lf.parse_id(i) - 1][0][1] == draft and rh_obj(P[lf.parse_id(i) - 1][0][2]) == i]
        if len(c) != 1:
            raise Refused("REHOME-LIST row %s: %d things born by %s carry that name" % (name, len(c), RH_DRAFT))
        return c[0]
    thing = collections.OrderedDict((r["name"], thing_of(r["name"])) for r in rows)
    row_of = dict((thing[r["name"]], r) for r in rows)
    removed, retired, seen = set(), [], collections.Counter()
    for k, (p, _rest) in enumerate(P, 1):
        if p[1] == approve and rh_obj(p[2]) in row_of:
            removed.add(k)
            seen[rh_obj(p[2])] += 1
            r = row_of[rh_obj(p[2])]
            retired.append({"line": k, "name": r["name"], "id": rh_obj(p[2]), "home": r["home"], "actor": nm.get(p[0], p[0]), "cite": nm.get(p[4], p[4])})
    bad = [r["name"] for r in rows if seen[thing[r["name"]]] != 1]
    if bad:
        raise Refused("these listed things do not have exactly one %s row: %s" % (RH_APPROVE, bad[:8]))
    act_rows, acts = {}, []
    for r in rows:
        if r["home"] != "a":
            continue
        for k, (p, _rest) in enumerate(P, 1):
            if k not in removed and rh_obj(p[2]) == thing[r["name"]] and p[1] == draft:
                act_rows[k] = create_op
                acts.append({"line": k, "name": r["name"], "id": thing[r["name"]]})
    laws, no_thing, inserts, order = [], [], collections.defaultdict(list), 0
    for r in rows:
        if r["home"] != "b":
            continue
        t = thing[r["name"]]
        if not r["laws"]:
            no_thing.append({"name": r["name"], "words": r["words"], "why": "ruled: a statement with no law row"})
            continue
        last_own = max(k for k in range(1, min(step1_len, n) + 1) if k not in removed and rh_obj(P[k - 1][0][2]) == t)
        lost = []
        for tok in r["laws"]:
            c = byname.get(tok, [])
            if lawcited is None:
                lost.append("%s (the detail word %s is not born in the copy)" % (tok, RH_LAW_CITED))
            elif tok in thing:
                lost.append("%s (a listed statement: a law row never names one)" % tok)
            elif len(c) != 1:
                lost.append("%s (%s)" % (tok, "no thing of the candidate has this name" if not c else "%d things have this name" % len(c)))
            else:
                order += 1
                at = max(last_own, lf.parse_id(c[0]), lf.parse_id(lawcited))
                inserts[at].append((order, P[lf.parse_id(t) - 1][0], t, c[0]))
                laws.append({"name": r["name"], "id": t, "law": tok, "law_id": c[0], "after": at})
        if lost:
            no_thing.append({"name": r["name"], "words": r["words"], "why": "; ".join(lost)})
    seq = []
    for k in range(1, n + 1):
        if k not in removed:
            seq.append(("old", k))
        seq.extend(("new", v[1:]) for v in sorted(inserts.get(k, []), key=lambda x: x[0]))
    new_pos = dict((v, q) for q, (kind, v) in enumerate(seq, 1) if kind == "old")

    def remap(tok):
        def sub(m):
            p0 = lf.parse_id(m.group(0))
            if p0 not in new_pos:
                raise Refused("the id %s names a row the pass removed" % m.group(0))
            return lf.id_text(new_pos[p0], lf.parse_family(m.group(0))[0])
        return RH_ID.sub(sub, tok)
    out_lines, inserted = [], []
    for q, (kind, v) in enumerate(seq, 1):
        if kind == "old":
            p, rest = P[v - 1]
            p = list(p)
            if v in act_rows:
                p[1] = act_rows[v]
            p[:5] = [remap(x) for x in p[:5]]
            out_lines.append(" ".join(p) + rest)
        else:
            dp, t, law = v
            p = [dp[0], dp[1], "%s:%s-%s" % (t, lawcited, law), "_", dp[4]] + list(dp[5:8])
            p[:5] = [remap(x) for x in p[:5]]
            out_lines.append(" ".join(p) + "\n")
            inserted.append(q)
    return {"lines": out_lines, "names": [(remap(i), x) for i, x in names], "retired": retired, "laws": laws, "no_thing": no_thing, "acts": acts, "pos_map": new_pos, "removed": sorted(removed),
            "inserted": inserted, "thing": thing, "act_rows": act_rows, "draft": draft, "approve": approve, "create_op": create_op, "law_cited": lawcited, "remap": remap}


def rh_labels(names):
    """id -> name, a name held by more than one id taking its birth number (name#1, name#2): the same spelling for the input and the output."""
    cnt = collections.Counter(x for _i, x in names)
    seen, lab = collections.Counter(), {}
    for i, x in names:
        seen[x] += 1
        lab[i] = x if cnt[x] == 1 else "%s#%d" % (x, seen[x])
    return lab


def rh_render(lines, names):
    """Each line with its five pieces written by name (the ids replaced), so the input and the output are compared without the positions."""
    lab = rh_labels(names)
    out = []
    for ln in lines:
        p, rest = rh_head(ln)
        out.append(" ".join([RH_ID.sub(lambda m: "<%s>" % lab.get(m.group(0), m.group(0)), x) for x in p[:5]] + p[5:]) + rest)
    return out


def rh_checks(res, lines_in, names_in, rows):
    """THE PASS'S OWN CHECK (each can fail; plants in the test module). -> [(name, ok, [lines])]."""
    out_lines, out_names = res["lines"], res["names"]
    nm_out = dict(out_names)
    by_out = collections.defaultdict(list)
    for i, x in out_names:
        by_out[x].append(i)
    P = [rh_head(x) for x in out_lines]
    draft, approve, create_op, lawcited = res["draft"], res["approve"], res["create_op"], res["law_cited"]
    remap, pos_map = res["remap"], res["pos_map"]
    d_out, a_out, c_out = remap(draft), remap(approve), remap(create_op)
    checks = []
    # (i) no decision row of a listed thing; the decisions that remain are the kept three and no other
    left = [(k, nm_out.get(rh_obj(p[2]), p[2])) for k, (p, _r) in enumerate(P, 1) if p[1] == a_out]
    listed_left = [x for x in left if x[1] in set(r["name"] for r in rows) or x[1].replace("grant:", "") in set(r["name"] for r in rows)]
    stray = [x for x in left if x[1] not in RH_KEPT_DECISIONS]
    checks.append(("(RH1 i) NO LISTED THING HAS A DECISION ROW: the %s rows that remain are those of the %d rules that hold region rows (%s) and no other" % (RH_APPROVE, len(RH_KEPT_DECISIONS), ", ".join(RH_KEPT_DECISIONS)), not stray and not listed_left,
                   ["RED  line %d: a %s row of %s stands" % (k, RH_APPROVE, x) for k, x in stray[:8]] or ["PASS  %d %s rows removed (%d things listed); %d remain: %s" % (len(res["removed"]), RH_APPROVE, len(rows), len(left), ", ".join(x for _k, x in left))]))
    # (ii) each home b thing has one row for each law thing named and found, and the rest is listed
    want = collections.Counter((l["id"], l["law_id"]) for l in res["laws"])
    got = collections.Counter()
    for p, _r in P:
        if p[1] == d_out and ":" in p[2] and p[2].count("-") >= 1:
            o = p[2].split(":", 1)
            tail = o[1].split("-", 1)
            if len(tail) == 2 and tail[0] == remap(lawcited):
                got[(o[0], tail[1])] += 1
    miss = [k for k in want if got.get((remap(k[0]), remap(k[1])), 0) != 1]
    n_tok = sum(len(r["laws"]) for r in rows if r["home"] == "b")
    n_lost = sum(len(x["why"].split("; ")) for x in res["no_thing"] if not x["why"].startswith("ruled"))
    checks.append(("(RH1 ii) THE LAW ROWS: each home b thing has exactly one row for each law thing its list row names and the candidate holds; the others are in NO-THING.tsv", not miss and len(res["laws"]) + n_lost == n_tok,
                   ["RED  %s has no single law row for %s" % (nm_out.get(remap(a), a), nm_out.get(remap(b), b)) for a, b in miss[:8]] + ([] if len(res["laws"]) + n_lost == n_tok else ["RED  %d law rows and %d listed make %d, the list names %d" % (len(res["laws"]), n_lost, len(res["laws"]) + n_lost, n_tok)])
                   or ["PASS  %d law rows for %d law names (%d names are no thing of the candidate and are listed)" % (len(res["laws"]), n_tok, n_lost)]))
    # (iii) no law row names a thing born after it
    late = []
    for q in res["inserted"]:
        for tok in RH_ID.findall(P[q - 1][0][2]):
            if lf.parse_id(tok) >= q:
                late.append((q, nm_out.get(tok, tok)))
    checks.append(("(RH1 iii) NO LAW ROW NAMES A THING BORN AFTER IT (its thing, the word %s and the law thing each have a birth row before the law row)" % RH_LAW_CITED, not late,
                   ["RED  line %d names %s, born at or after it" % (q, x) for q, x in late[:8]] or ["PASS  %d law rows, each after the birth of its three names" % len(res["inserted"])]))
    # (iv) the lines less the pass's own changes equal its input
    r_in, r_out = rh_render(lines_in, names_in), rh_render(out_lines, out_names)
    kept = [k for k in range(1, len(lines_in) + 1) if k not in set(res["removed"])]
    ins = set(res["inserted"])
    out_kept = [x for q, x in enumerate(r_out, 1) if q not in ins]
    diffs = []
    for k, ox in zip(kept, out_kept):
        ix = r_in[k - 1]
        if k in res["act_rows"]:
            ip = ix.split(" ")
            ip[1] = "<%s>" % RH_CREATE_OP
            ix = " ".join(ip)
        if ix != ox:
            diffs.append((k, ix[:90], ox[:90]))
    names_same = [x for _i, x in names_in] == [x for _i, x in out_names]
    checks.append(("(RH1 iv) THE LINES LESS THE PASS'S OWN CHANGES EQUAL ITS INPUT: the output less the law rows is the input less the decision rows, each line read by the names of its ids (not by the positions), the act kinds' act apart; the names are the same names in the same order",
                   len(kept) == len(out_kept) and not diffs and names_same,
                   ["RED  input line %d differs: %s  /  %s" % d for d in diffs[:6]] + ([] if names_same else ["RED  the names differ"]) + ([] if len(kept) == len(out_kept) else ["RED  %d kept lines and %d output lines" % (len(kept), len(out_kept))])
                   or ["PASS  %d lines read equal by name; %d decision rows out, %d law rows in, %d act kind rows re-acted; %d names equal" % (len(kept), len(res["removed"]), len(res["inserted"]), len(res["act_rows"]), len(out_names))]))
    # (v) the fourteen kinds of act: no row of one has the act draft-rule, and each has rows with the act CREATE-OP
    bad_act = []
    for x in RH_ACT_KINDS:
        ids = [i for i in by_out.get(x, []) if lf.parse_id(i) <= len(P)]
        if not ids:
            continue
        mine = [p for p, _r in P if rh_obj(p[2]) in ids]
        if any(p[1] == d_out for p in mine) or not any(p[1] == c_out for p in mine):
            bad_act.append(x)
    n_a = sum(1 for r in rows if r["home"] == "a")
    checks.append(("(RH1 v) THE ACT KINDS: each of the %d has no row with the act %s and has its rows with the act %s" % (len(RH_ACT_KINDS), RH_DRAFT, RH_CREATE_OP), not bad_act and n_a == len(RH_ACT_KINDS) and len(res["acts"]) > 0,
                   ["RED  %s still has a row with the act %s" % (x, RH_DRAFT) for x in bad_act[:8]] + ([] if n_a == len(RH_ACT_KINDS) else ["RED  the list holds %d act kinds, not %d" % (n_a, len(RH_ACT_KINDS))])
                   or ["PASS  %d act kind rows carry the act %s; the %d kinds name no %s row" % (len(res["acts"]), RH_CREATE_OP, len(RH_ACT_KINDS), RH_DRAFT)]))
    return checks


def rh_tsv(head, rows_):
    return "\t".join(head) + "\n" + "".join("\t".join(str(x) for x in r) + "\n" for r in rows_)


def rehome_run(a, out, led, df, ac, checks, step1_len):
    """THE FLAG --rehome-list (AWIG-RH1). Needs --by-reference and --ledger-rows. Reads the last copy the run wrote (actor-classes, else definitions, else ledger), runs the re-homing pass over it and writes DIR/rehome/
    (candidate-founding.lines, candidate-names.tsv, blobs/, RETIRED-DECISIONS.tsv, LAW-ROWS.tsv, NO-THING.tsv, ACT-KINDS.tsv, POSITIONS.tsv, INPUTS.txt); appends its checks. The other files of DIR are not touched."""
    if not (getattr(a, "by_reference", False) and led is not None):
        raise Refused("--rehome-list needs --by-reference and --ledger-rows: the pass reads the last copy of the ledger flag")
    src = AC_DIR if ac is not None else DF_DIR if df is not None else LR_DIR
    lines = read_text(os.path.join(out, src, "candidate-founding.lines")).splitlines(True)
    names = [tuple(x.split("\t", 1)) for x in read_text(os.path.join(out, src, "candidate-names.tsv")).split("\n") if x]
    rows = rh_read_list(a.rehome_list)
    res = rh_pass(lines, names, rows, step1_len)
    d = os.path.join(out, RH_DIR)
    write_text(os.path.join(d, "candidate-founding.lines"), "".join(res["lines"]))
    write_text(os.path.join(d, "candidate-names.tsv"), "".join("%s\t%s\n" % x for x in res["names"]))
    if os.path.isdir(os.path.join(out, src, "blobs")):
        shutil.copytree(os.path.join(out, src, "blobs"), os.path.join(d, "blobs"), dirs_exist_ok=True)
    rm = res["remap"]
    nm_in = dict(names)
    write_text(os.path.join(d, "RETIRED-DECISIONS.tsv"), rh_tsv(("input_line", "thing", "thing_id_in", "home", "actor", "old_cite"), [(x["line"], x["name"], x["id"], x["home"], x["actor"], x["cite"]) for x in res["retired"]]))
    where = dict(((rh_obj(p[2]), p[2].split(":", 1)[1].split("-", 1)[1]), q) for q, (p, _r) in enumerate((rh_head(x) for x in res["lines"]), 1) if q in set(res["inserted"]))
    write_text(os.path.join(d, "LAW-ROWS.tsv"), rh_tsv(("thing", "thing_id_out", "law", "law_id_out", "output_line", "directly_after_output_line"),
               [(l["name"], rm(l["id"]), l["law"], rm(l["law_id"]), where[(rm(l["id"]), rm(l["law_id"]))], where[(rm(l["id"]), rm(l["law_id"]))] - 1) for l in res["laws"]]))
    write_text(os.path.join(d, "NO-THING.tsv"), rh_tsv(("thing", "law_words_of_the_list", "why_no_row"), [(x["name"], x["words"], x["why"]) for x in res["no_thing"]]))
    write_text(os.path.join(d, "ACT-KINDS.tsv"), rh_tsv(("thing", "thing_id_in", "input_line", "act_in", "act_out"), [(x["name"], x["id"], x["line"], RH_DRAFT, RH_CREATE_OP) for x in res["acts"]]))
    write_text(os.path.join(d, "POSITIONS.tsv"), rh_tsv(("input_line", "output_line"), sorted(res["pos_map"].items())))
    write_text(os.path.join(d, "INPUTS.txt"), "%s  %s (the list)\n%s  %s/candidate-founding.lines (input)\n%s  %s/candidate-names.tsv (input)\n" % (
        sha256_file(a.rehome_list), os.path.basename(a.rehome_list), sha256_file(os.path.join(out, src, "candidate-founding.lines")), src, sha256_file(os.path.join(out, src, "candidate-names.tsv")), src))
    for name, ok_, ls in rh_checks(res, lines, names, rows):
        checks.append((name, ok_, ls))
    return res


def parse_args(argv):
    ap = argparse.ArgumentParser(prog="new_founding", description="The new founding in full, step one: the whole table chain run together, lifted, and a candidate new-form founding file written on scratch.")
    ap.add_argument("--pack", required=True)
    ap.add_argument("--held-world", required=True)
    ap.add_argument("--obs-stream", required=True)
    ap.add_argument("--table2", default=None)
    for k, v in DEFAULTS.items():
        ap.add_argument("--" + k, default=v)
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-own-checks", action="store_true", help="skip the nineteen own-checker runs of the flags")
    ap.add_argument("--held-world-candidate", action="store_true", help="AWIG-NF1B2: also write the held world's candidate (388 rows through the whole table, six-key view, by reference) into DIR/held/ (default off)")
    ap.add_argument("--by-reference", action="store_true", help="AWIG-NF1B1: write every payload slot as one value or one sha256 hash; free text and structures go whole into blobs/ (default off)")
    ap.add_argument("--round", action="store_true", help="AWIG-RR1A: turn on, for the run, TH1's seven switches, TH1_BY_VALUE and NB1_BIRTHS, read the floors through tg.th1_floors, give the held lines their held rows' own times (default off)")
    ap.add_argument("--ledger-rows", action="store_true", help="AWIG-CC1B: with --by-reference, write DIR/ledger/: a COPY of the candidate with the things of the clause table, the things of the table of ledger rows with no clause line, and every operation added as rows at its end (default off)")
    ap.add_argument("--definitions", action="store_true", help="AWIG-DF1: with --by-reference and --ledger-rows, write DIR/definitions/: a COPY of the ledger flag's copy with each held parameter's definition (kind, shape, range 'not stated') added as rows at its end, and FATES.tsv (default off)")
    ap.add_argument("--actor-classes", action="store_true", help="AWIG-CC5: with --by-reference and --ledger-rows, write DIR/actor-classes/: a COPY of the definitions copy (with --definitions) or of the ledger flag's copy with each actor class's ten readings added as declared values (rows at its end), CLASSES.tsv, OPEN.tsv, EQUAL-PAIRS.tsv (default off)")
    ap.add_argument("--literal-step", action="store_true", help="AWIG-RR1G: with --held-world-candidate, write each held row whose value differs from its pack twin's with its own value (G-LIT's step, tg.th1_lit); --round turns it on (default off)")
    ap.add_argument("--rehome-list", default=None, help="AWIG-RH1: with --by-reference and --ledger-rows, write DIR/rehome/: a COPY of the last copy the run wrote with the decision row of each thing of the list not written, a row for each law thing a statement names, and the act CREATE-OP on the rows of an act kind (design/79 section 5.0); the value is the list file, tools/refound/REHOME-LIST.tsv (default off)")
    a = ap.parse_args(argv)
    if a.round:
        a.literal_step = True          # AWIG-RR1G: --round passes the literal step with the other switches
    if a.table2 is None:
        d = sorted(x for x in os.listdir(os.path.join(REPO, "planning", "evidence")) if x.startswith("AWIG-REFOUND-C4-"))
        if len(d) != 1:
            raise Refused("TABLE-2 is not found by its evidence folder (%d candidate folders)" % len(d))
        a.table2 = os.path.join(REPO, "planning", "evidence", d[0], "TABLE-2-DECIDES-NOTHING.tsv")
    return a


# ------------------------------------------------------------------------------------------------------------------------------------- the run
def run(a):
    """The whole run, with the round constants of table_gen.py on for it when a.round (AWIG-RR1A) and restored after. -> the Result dict of _run."""
    with round_on(bool(getattr(a, "round", False))), capture_rr1e_bands():
        return _run(a)


def _run(a):
    """The whole run. -> a Result dict (the files are written into a.out). Raises Refused on a refusal; a red check is in result['checks'] and result['red'] counts them."""
    out = a.out
    if tg._inside(out, os.path.join(REPO, "src")) or tg._inside(a.pack, os.path.join(REPO, "src")):
        raise Refused("the pack copy or the output folder is under src/: this driver runs over a scratch copy")
    if getattr(a, "rehome_list", None) and not (getattr(a, "by_reference", False) and getattr(a, "ledger_rows", False)):
        raise Refused("--rehome-list needs --by-reference and --ledger-rows: the pass reads the last copy of the ledger flag")
    os.makedirs(out, exist_ok=True)
    pack_sha, held_sha, obs_sha = sha256_file(a.pack), sha256_file(a.held_world), sha256_file(a.obs_stream)
    ctx = Context(a)
    checks = []          # (name, ok, [lines])
    res = {"out": out}
    ran, own_text = own_checks(ctx, out, a.skip_own_checks)
    write_text(os.path.join(out, "OWN-CHECKS.txt"), own_text.replace(out, "<OUT>"))
    with switches(True):
        build = build_pack_table(ctx, os.path.join(out, "chain"))
        tA = os.path.join(out, "TABLE-A.txt")
        write_text(tA, build["text"])
        _t, _tr, prevA = tg.run_scratch(a.pack, tA, a.inventory, os.path.join(out, "runA"))
        lp = build["plans"]["LX1"]
        n1p = tg.n1_plan(tg.all_rows(prevA), tg.all_rows(ctx.doc), lp["kind_last_id"] + 1)
        n1_text = tg.render_names_table(n1p, ["part six's lines as the combined run takes them (their own header is in N1's TABLE.txt); N1 stands LAST: the next free range after LX1's"])
        problems = tg.check_names_table_text(n1_text, n1p, ctx.app_rows) + tg.names_generation_conservation(n1p) + build["problems"]
        table_text = build["text"] + "\n" + n1_text
        write_text(os.path.join(out, "COMBINED-TABLE.txt"), table_text)
        os.remove(tA)
        outs = []
        for n in (1, 2):
            d = os.path.join(out, "run%d" % n)
            text, trail, doc_out = tg.run_scratch(a.pack, os.path.join(out, "COMBINED-TABLE.txt"), a.inventory, d)
            outs.append((d, text, trail, doc_out))
        eq_files = ("pack-out.json", "trail.jsonl")
        b1 = [read_bytes(os.path.join(outs[0][0], f)) for f in eq_files]
        b2 = [read_bytes(os.path.join(outs[1][0], f)) for f in eq_files]
        runs_equal = (b1 == b2, "pack-out sha256 %s ; trail sha256 %s" % (sha256_bytes(b1[0]), sha256_bytes(b1[1])))
        trail, docB = outs[0][2], outs[0][3]
        rows_out = tg.all_rows(docB)
        moves = tg.n1_moves(rows_out)
        doc_moved_nc = tg.n1_apply_moves(docB, moves)
        recs = tg.n1_move_records(rows_out, tg.all_rows(doc_moved_nc), moves)
        input_same = (sha256_file(a.pack) == pack_sha, pack_sha)
        names_checks, ledger = tg.verify_names_run(ctx.doc, prevA, docB, doc_moved_nc, moves, recs, trail, n1p, runs_equal, input_same)
        e6_probs, e6_found = e6_against_r1(rows_out)
        cleared, crecs = apply_clears(docB, build)
        doc_final = tg.n1_apply_moves(cleared, moves)
    summary = trail[0]
    # ranges
    ranges = []
    for label, flags, is_pack in CHAIN:
        if label == "N1":
            ids = table_ids(n1_text)
            ranges.append((label, min(ids), max(ids), len(set(ids))))
        elif label in ran and ran[label]["ids"]:
            ranges.append((label,) + tuple(ran[label]["ids"]))
    rp, rl = ranges_check(ranges) if ranges else ([], [])
    ok, lines = (chain_whole_check(ran, ranges) if ran else (False, ["SKIPPED  the own checks did not run (--skip-own-checks): the chain-whole check is not taken"]))
    checks.append(("(i) THE CHAIN IS WHOLE: every table ran once, each own checker green, line-id ranges disjoint and in order", ok if ran else True, lines))
    bad = [(n, d) for n, ok_, d in names_checks if not ok_]
    checks.append(("(i) THE NAMES ORDER CHECK and the order table's own checks (N1's verify over the combined output; E1 E2 E3 E5 E6 matching exactly)", not bad, ["%s  %s -- %s" % ("PASS" if ok_ else "RED ", mask(n)[:110], mask(d)[:200]) for n, ok_, d in names_checks]))
    checks.append(("(i) E6 against R1's declared early-cited set (R1's own order check finds the approve-rule early cites; E6 is N1's own constant)", not e6_probs, e6_probs or ["PASS  R1's check finds exactly E6's %d cites %s; the rule is in R1_BOOTSTRAP" % (len(e6_found), sorted(e6_found))]))
    checks.append(("(i) THE TABLES' OWN TEXT CHECKS (V1, IW1, LX1, N1: MECE and conservation)", not problems, problems[:6] or ["PASS  the four tables' own text checks and generation conservation"]))
    n_in, n_out = summary["rows_in"], summary["rows_out"]
    ok_c = n_in == len(tg.all_rows(ctx.doc)) and n_out == len(rows_out) and n_in + summary["rows_inserted"] - summary["rows_cut"] - summary["rows_folded"] == n_out
    checks.append(("(i) ROWS IN = ROWS OUT less the inserts plus the cuts and folds the trail names", ok_c, ["%s  in %d, out %d, inserted %d, cut %d, folded %d, dead lines %s, inert lines %s" % (
        "PASS" if ok_c else "RED ", n_in, n_out, summary["rows_inserted"], summary["rows_cut"], summary["rows_folded"], ",".join(summary["dead_lines"]) or "none", ",".join(summary["inert_lines"]) or "none")]))
    # the lift
    old_rows = L._read_rows(a.pack)
    write_bytes(os.path.join(out, "pack-out.json"), b1[0])
    write_bytes(os.path.join(out, "trail.jsonl"), b1[1])
    write_bytes(os.path.join(out, "MOVES.jsonl"), tg.move_records_bytes(recs))
    write_bytes(os.path.join(out, "CLEARS.jsonl"), "".join(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n" for x in crecs).encode("utf-8"))
    write_bytes(os.path.join(out, "pack-moved.json"), tg.translate.dump_pack(doc_final))
    moves_l = L.read_jsonl(os.path.join(out, "MOVES.jsonl"))
    rows_in = tg.all_rows(doc_final)
    parts = ((build["plans"]["V1"]["first_id"], build["plans"]["V1"]["last_id"], "V1"), (build["plans"]["IW1"]["first_id"], build["plans"]["IW1"]["last_id"], "IW1"),
             (lp["first_id"], lp["kind_last_id"], "LX1"), (n1p["first_id"], n1p["last_id"], "N1"))
    if getattr(a, "round", False):          # AWIG-RR1A re-cut 3: R1, R2 and G1 from the run's own tables (AWIG-LF1: lift.part_of reads these passed ranges before its constants, so no constant is set aside)
        parts = parts + round_chain_parts(build["ranges"])
    cand = lift_candidate(rows_in, trail, moves_l, old_rows, parts)
    cand2 = lift_candidate(rows_in, trail, moves_l, old_rows, parts)
    row_lines = [x for x in cand["lines"] if x]
    names_txt, groups = names_file(cand)
    names_lines = names_txt.splitlines(True)
    lift_equal = (L.render_lines(cand["lines"]) == L.render_lines(cand2["lines"]) and names_file(cand2)[0] == names_txt)
    ok3, l3, decoded = check_iii_wellformed(row_lines, names_lines, cand["table"], len(cand["rows"]))
    ok2, l2 = check_ii_lift(row_lines, names_lines, decoded, cand["kept"])
    ok2b, l2b = check_ids_by_position(cand, names_lines)
    fwd = L.forward_uses(cand["rows"], cand["table"])
    fwd_names = sorted(set(n for _i, _c, n, _b in fwd))
    ok_f = set(fwd_names) <= set(DECLARED_FORWARD) and not cand["unborn"] and not cand["failures"]
    blobs = blob_files(cand)
    okb, lb = check_blobs(cand, blobs)
    checks.append(("(ii) THE LIFT RAN", ok2 and ok2b and ok_f, l2 + l2b + ["%s  uses before a birth in the candidate: %d uses of %d names %s (allowed: the names of E1 E2 E3 E5 E6); unborn names %d; rows the form refused %d" % (
        "PASS" if ok_f else "RED ", len(fwd), len(fwd_names), [mask(x) for x in fwd_names], len(cand["unborn"]), len(cand["failures"]))]))
    checks.append(("(iii) WELL FORMED", ok3 and okb, l3 + lb))
    ok_bn, l_bn = check_blobs_named(cand)
    checks.append(("(iv) EVERY BLOB BIRTH IS NAMED BY A WRITTEN LINE OTHER THAN ITS BIRTH (a blob no line names has no carrier)", ok_bn, l_bn))
    # files
    by_ref = bool(getattr(a, "by_reference", False))
    br = by_reference_plan(cand, blobs) if by_ref else None
    flagged = by_reference_lines(row_lines, br) if by_ref else None
    write_text(os.path.join(out, "candidate-founding.lines"), "".join(flagged if by_ref else row_lines))
    write_text(os.path.join(out, "candidate-names.tsv"), names_txt)
    write_text(os.path.join(out, "NAME-GROUPS.tsv"), groups_text(groups))
    cs = sha256_file(os.path.join(out, "candidate-founding.lines"))
    ns = sha256_file(os.path.join(out, "candidate-names.tsv"))
    write_text(os.path.join(out, "CANDIDATE-SHA256.txt"), "%s  candidate-founding.lines (%d row lines)\n%s  candidate-names.tsv (%d names)\nthe two files are one candidate: %s; the names file maps each id to its name (role prefix cut by names_audit.py's strip list, no id merged)\n%s\n" % (
        cs, len(row_lines), ns, len(names_lines), ("the row file is the BY-REFERENCE form: each payload slot holds one id or one sha256 hash, the texts and structures are whole in blobs/" if by_ref else "the row file holds no text but payloads"), L.STAND_IN_NOTE))
    write_text(os.path.join(out, "positions.tsv"), positions_text(cand))
    write_text(os.path.join(out, "HELD-INTERIM.tsv"), held_text(cand, parts, trail))
    for h, data in sorted(blobs.items()):
        write_bytes(os.path.join(out, "blobs", h), data)
    if by_ref:
        for h, data in sorted(br["new_blobs"].items()):
            write_bytes(os.path.join(out, "blobs", h), data)
        bdir = os.path.join(out, "blobs")
        write_text(os.path.join(out, "PAYLOAD-MOVED.tsv"), moved_tsv(br))
        stx = structures_tsv(br)
        write_text(os.path.join(out, "STRUCTURES.tsv"), stx)
        write_text(os.path.join(out, "PAYLOAD-MOVED-BY-KIND.tsv"), by_kind_tsv(br["entries"], disk_sizes(bdir, set(e["hash"] for e in br["entries"] if e["hash"]))))
        oks, ls = check_br_slots(flagged, row_lines)
        checks.append(("(vi) BY REFERENCE: ONE VALUE OR ONE HASH in every payload slot, every head as without the flag", oks, ls))
        okn, ln_ = check_br_no_byte_lost(br, flagged, row_lines, bdir)
        checks.append(("(vi) BY REFERENCE: NO BYTE LOST, per kind of row, and each payload rebuilds from its slot and its blob", okn, ln_))
        okh, lh = check_br_hashes(flagged, bdir)
        checks.append(("(vi) BY REFERENCE: EVERY HASH RESOLVES to a blob whose sha256 it is", okh, lh))
        okt, lt = check_br_structures(br, cand["rows"], stx, cand["meta"])
        checks.append(("(vi) BY REFERENCE: THE STRUCTURES listed for the lift equal the recount", okt, lt))
    ledger = ledger_rows_run(a, out, flagged, names_txt, checks) if getattr(a, "ledger_rows", False) else None          # AWIG-CC1B: default off; off, not one byte differs
    definitions = definitions_run(a, out, ledger, checks) if getattr(a, "definitions", False) else None          # AWIG-DF1: default off; off, not one byte differs
    actors = actor_classes_run(a, out, ledger, definitions, checks) if getattr(a, "actor_classes", False) else None          # AWIG-CC5: default off; off, not one byte differs
    rehome = rehome_run(a, out, ledger, definitions, actors, checks, len(row_lines)) if getattr(a, "rehome_list", None) else None          # AWIG-RH1: default off; off, not one byte differs
    size_txt, sizes = size_figures(cand, rows_in, a.pack, a.held_world, blobs, n_in, old_rows)
    if by_ref:
        size_txt += "  THE BY-REFERENCE FILE (flag --by-reference, measured): candidate-founding.lines %d bytes with the stand-in times, %d without ; the payload slots before: %d bytes in %d rows ; the blobs by reference: %d files in blobs/\n" % (
            sum(len(x.encode("utf-8")) for x in flagged), sum(len(x.encode("utf-8")) for x in flagged) - len(flagged) * 3 * (1 + L.time_codec.LEFT_WIDTH + L.time_codec.RIGHT_WIDTH),
            sum(e["slot_bytes"] for e in br["entries"]), len(br["entries"]), len(blobs) + len(br["new_blobs"]))
    write_text(os.path.join(out, "SIZE-REPORT.txt"), size_txt)
    write_text(os.path.join(out, "held-world-fields.txt"), held_world_fields(a.held_world))
    n_cut = sum(len(v) for v in groups.values())
    checks.append(("(iv) THE SIZE (information)", True, size_txt.splitlines()[1:6]))
    res_equal = lift_equal and runs_equal[0]
    checks.append(("(v) TWO RUNS BYTE-EQUAL (translator pack and trail; the lift's lines and names) and the pack, the held world and the filed stream equal before and after", res_equal and sha256_file(a.pack) == pack_sha and sha256_file(a.held_world) == held_sha and sha256_file(a.obs_stream) == obs_sha,
                   ["%s  %s ; lift lines %s names %s ; pack %s held world %s stream %s equal before and after" % ("PASS" if res_equal else "RED ", runs_equal[1], "equal" if lift_equal else "DIFFER", "equal" if lift_equal else "DIFFER", pack_sha[:12], held_sha[:12], obs_sha[:12])]))
    held = None
    if getattr(a, "held_world_candidate", False):
        held = held_world_candidate(ctx, a, build, table_text, out, checks, parts)
    if tg.RR1E_ENVELOPE:          # AWIG-RR1E, plan stop (d): the levels' lines and the envelope's lines stand in bands of their own, no id inside the range of a part the lift reads (the table rule of archi :8965, ii)
        rr_parts = tuple(L.CHAIN_PARTS) + tuple(parts) + (held_parts(ctx, a) if held else ())
        inside = sorted((x, n) for lab, (lo_, hi_) in sorted(RR1E_BANDS.items()) for x in range(lo_, hi_ + 1) for lo, hi, n in rr_parts if lo <= x <= hi)
        spans = ", ".join("%s R%d to R%d" % (lab, lo_, hi_) for lab, (lo_, hi_) in sorted(RR1E_BANDS.items()))
        checks.append(("(RR1E) THE LEVELS' AND THE ENVELOPE'S LINES STAND IN THEIR OWN BANDS: no line id of either (%s) lies inside the range of a part the lift reads" % (spans or "none written"), not inside and bool(RR1E_BANDS),
                       ["RED  R%d lies inside the range of %s" % (x, n) for x, n in inside[:12]] or (["PASS  %s, none inside the range of any part" % spans] if RR1E_BANDS else ["RED  the switch is on and no line was written"])))
    if getattr(a, "round", False):          # AWIG-RR1A re-cut 3, stop (i): every part's range is one run of ids from its own table, in order, outside the bands
        prs = [(k, v[0], v[1], v[2]) for k, v in sorted(build["ranges"].items())]
        prs += [(k, min(i_), max(i_), len(set(i_))) for k, i_ in (("V1", table_ids(build["pieces"]["V1"])), ("IW1", table_ids(build["pieces"]["IW1"])), ("LX1", table_ids(build["pieces"]["LX1"])), ("N1", table_ids(n1_text)))]
        prs += [(k, v[0], v[1], v[2]) for k, v in sorted(getattr(ctx, "held_ranges", {}).items())]
        okp, lp_ = part_ranges_check(prs)
        checks.append(("(i) EVERY PART'S LINE-ID RANGE IS ONE RUN OF IDS FROM ITS OWN TABLE (the ranges R1, R2, G1, H1 and KY1 the lift is given), in order, outside the bands", okp, lp_))
    # the report
    rep = ["CHECKS of the driver (each written apart from the lift and the tables)"]
    red = 0
    for name, ok_, ls in checks:
        rep.append(("NOTE" if ok_ is None else "PASS" if ok_ else "RED ") + "  " + name)          # None: a check that had nothing to check (AWIG-RR1A's H4 with the births on); never a pass, never red
        rep += ["      " + x for x in ls]
        red += 0 if ok_ is None or ok_ else 1
    rep.append("")
    rep.append("reds: %d" % red)
    write_text(os.path.join(out, "CHECKS.txt"), "\n".join(rep) + "\n")
    write_text(os.path.join(out, "RANGES.txt"), "\n".join(rl) + "\n")
    index = ["AWIG-REFOUND-NF1 candidate: %d row lines (candidate-founding.lines sha256 %s), %d names (candidate-names.tsv sha256 %s), %d held interim rows listed (HELD-INTERIM.tsv), %d name groups that fall to one name (NAME-GROUPS.tsv), %d blob files" % (
        len(row_lines), cs, len(names_lines), ns, len(cand["held"]), len(groups), len(blobs))]
    if by_ref:
        index.append("AWIG-NF1B1 BY REFERENCE: %d payload slots (%d blob content, %d structures listed in STRUCTURES.tsv, 0 free text, 0 values), %d blob files in blobs/" % (
            len(br["entries"]), sum(1 for e in br["entries"] if e["cls"] == "BLOB-CONTENT"), sum(1 for e in br["entries"] if e["cls"] == "STRUCTURE"), len(blobs) + len(br["new_blobs"])))
    if held:
        index.append("AWIG-NF1B2 HELD WORLD CANDIDATE (held/): %d rows in, %d translated, %d listed, %d refused rows for %d unborn names, %d held interim rows; held/candidate-founding.lines sha256 %s (by reference, %d row lines), %d translator lines dead over the held world" % (
            len(held["acc"]["translated"]) + len(held["acc"]["listed"]), len(held["acc"]["translated"]), len(held["acc"]["listed"]), len(held["acc"]["refused"]), len(held["cand"]["unborn"]), len(held["cand"]["held"]), held["cs"], len(held["plain"]), held["dead"]))
    write_text(os.path.join(out, "INDEX.txt"), "\n".join(index) + "\n")
    for d in ("own", "chain", "runA", "run1", "run2", "heldrun"):
        shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    res.update({"checks": checks, "red": red, "cand": cand, "build": build, "table_text": table_text, "rows_out": rows_out, "doc_final": doc_final, "moves": moves, "ran": ran, "ranges": ranges, "sizes": sizes,
                "groups": groups, "n1p": n1p, "names_lines": names_lines, "row_lines": row_lines, "by_ref": br, "flagged_lines": flagged, "held": held, "decoded": decoded, "cs": cs, "ns": ns, "ctx": ctx, "summary": summary, "e6_found": e6_found, "ledger": ledger, "definitions": definitions, "actors": actors, "rehome": rehome})
    return res


def main(argv=None):
    try:
        a = parse_args(argv)
        res = run(a)
    except (Refused, tg.Refusal, tg.translate.Refusal, L.LiftRefused, lf.LineFormRefused) as e:
        sys.stdout.write("REFUSED: %s\n" % e)
        return 2
    sys.stdout.write(read_text(os.path.join(a.out, "CHECKS.txt")))
    sys.stdout.write(read_text(os.path.join(a.out, "INDEX.txt")))
    return 0 if res["red"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
