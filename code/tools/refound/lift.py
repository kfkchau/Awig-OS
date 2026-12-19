#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a tool that takes the translated scratch output of the rule table, lifts every
# interim word the earlier table parts carried in a row (the geometry word, the order word, the refusal word, a hash and a parameter's value) to the one detail attached to a field or to the
# tag at the action, re-maps every old position pointer through a position map built from the translation trail, builds the table of names last so each id is the position of the row that
# births it, writes the output as lines of the new written form through tools/refound/line_form.py and prints the size of the new form against the old; it runs over a scratch copy of the
# founding pack and of the held world and never over the real record). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""lift.py - THE WRITTEN-FORM LIFT (AWIG-REFOUND-S6). Pure functions over line_form.py and time_codec.py; the command at the end is the only part that opens a file.

    python3 -I tools/refound/lift.py --section LABEL --rows PACK-OUT.json --trail TRAIL.jsonl [--moves MOVES.jsonl] [--old-pack PACK-COPY.json] [--world] [--held-times --held-rows HELD-ROWS.jsonl] --out DIR

WHAT IT TAKES. The output of one translator run (rows in their final order: the five columns and a payload), the trail of that run (which line wrote or changed each row), and, for the
chain through the names part, the five moves of N1. It reads the old pack (a COPY) only for the old payload key order of the rules and for the old kind of a creating act.

WHAT IT WRITES (into DIR): lines.txt (the new written form, one line per row, the three times each a declared SCRATCH STAND-IN written through the time codec, NO chain piece), names.tsv
(name, id, row, the way the column writes it), positions.tsv (final position, translator-output position, old position, the line that wrote it, the kind of row), SIZE-REPORT.txt, and the
listings. Two runs over the same input are byte-equal.

THE HELD TIMES (AWIG-TH3, default off). With --held-times and the held rows as the world file holds them (--held-rows, one record per line, the three envelope keys record_time, submission_time and
occurrence_time), a line made from an old held row carries that row's OWN three times through the time codec, each the text the old record reported (a device report kept as reported, a quality of
the row, never compared as an order); a line with no old held row keeps the stand-in. A held row with a missing time, or one the codec does not give back exactly, is refused by name. The six-key view
of a held row has no envelope, so the held rows are one more input. With the switch off the output is the output of the lift without it, byte for byte.

THE LIFT TABLE (brief constants of mtr, board :8530 section B, each one a constant below, each revertable):
  found-name, found-blob       -> CREATE-INFO; a blob keeps its content in the payload and carries its sha256 as the ONE DETAIL on its own object (the blob's name ends at the position id)
  declare-input, declare-check -> CREATE-RELATIONSHIP; an input's landing is the one detail on the target (design/76 7.6 (q), board :8448)
  the side word of a class-membership row of an operation (T4B's input side, LX1's output side; the interim key side) -> the one detail on the OBJECT field, beside the geometry word on the target (board :8548 (3)):
                                  the only kind of row with a detail on two fields; every other row carries at most one
  a link's geometry word       -> the one detail on the target: IN lifted to NS for membership, scope, tier, role and class with the member as the object (a link written with the container
                                  as the object is SWAPPED, each swapped row named from the trail), AD for a tunnel's sender, for what a tunnel permits and for the tunnel's target (touching, an interface: board :8563 (5)), IN only where the corpus means overlap
  an order word                -> the one detail on the target
  the refusal word             -> the founded kind joined to the action's tag
  a hash                       -> the one detail on the row's object (its action where the object is empty)
  a PARAMETER row              -> the host row is found by what the interim row itself holds (a told field; `on`, the input or member whose name is the target of a declaration or link row of
                                  that object; a row handle; otherwise the first row that is not a link whose object is the same) and the value is written as the parameter name's id, a hyphen
                                  and the typed value (a whole number in base62, a hash as its text, a reference as the thing's id). Only the FIRST value of a host, in the interim rows' order,
                                  may take the detail, and only when the host carries no detail and every name the detail uses is born before the host; every other value is a SECOND ROW
                                  that restates the host act with its detail, placed where the parameter row stood (so no name is used before its birth), unless the host is a row of
                                  ANOTHER THING than the parameter's own (AWIG-LF5: the parameter is then HELD whole, below). HELD and listed, left as an
                                  interim row: a value that is a word with no birth row, a value naming a thing born at or after the row, a time source (a time field carries no detail),
                                  a row with no host, a row whose host is a row of another thing (AWIG-LF5: its own actor and rule stay on the record)
  the kind of a CREATE-INFO row -> a class-membership row citing the row's own creating rule (the old pack's kind word is the label; the label is born before its first use)
  ids                          -> z. and base62 by position in the FINAL order; the names table is built LAST over the whole lifted output
  pointers                     -> an old position (the audit's ref_seq) is re-mapped through the composed position map and proved to point at the row it pointed at

A ROW CARRIES AT MOST ONE DETAIL. A second tag is a second row restating the act (design/76 7.6 (p), board :8448).

WHAT IT DOES NOT DO. It signs nothing, builds no chain, writes no real row, chooses no real time, edits no table, no translator and no src file. A name it cannot find a birth for is LISTED and
never given one (the caller may supply a labelled WHAT-IF, as S5's run did); a row it cannot fold stays an interim row and is LISTED.
"""
import argparse
import collections
import copy
import hashlib
import importlib.util
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lf = _load("awigos_refound_s6_line_form", "line_form.py")
time_codec = lf.time_codec
try:          # AWIG-SW6E PART M1A: the births of a record are the one module's (design/88 [L2], [L4]); a copy of this file in a scratch folder finds the package from the folder the run stands in
    BR = importlib.import_module("tools.constitution.births")
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))          # loaded by its path under the isolated switch: the repository root on the path
    BR = importlib.import_module("tools.constitution.births")

# ------------------------------------------------------------------------------------------------------------------------------------- the constants (each one revertable)
RETIRED_WORD = "ce" + "ll"                          # the word LX1 retires, written in two pieces so that this tool holds no use of it; every printed name masks it
MASK = "[LX1]"
STAND_IN_TIME = "2026-01-01T00:00:00+00:00"          # the ONE declared SCRATCH STAND-IN for all three times of every row (the real times belong to the real pass)
HELD_TIME_KEYS = ("record_time", "submission_time", "occurrence_time")      # the three envelope keys of a held row, in the order of the form's three time pieces (device reports kept as reported, L16)
STAND_IN_NOTE = "SCRATCH STAND-IN TIME (not a real time): %s, the record, submission and occurrence time of every line; the real times belong to the real pass" % STAND_IN_TIME
HELD_TIMES_NOTE = "HELD TIMES: a line made from an old held row carries that row's own record, submission and occurrence time as reported; every other line carries the SCRATCH STAND-IN TIME %s" % STAND_IN_TIME
FOUND_NAME, FOUND_BLOB, DECLARE_INPUT, DECLARE_CHECK, PARAMETER = "found-name", "found-blob", "declare-input", "declare-check", "parameter"
CREATE_INFO, LINK = "CREATE-INFO", "CREATE-RELATIONSHIP"
INTERIM_ACTS = (FOUND_NAME, FOUND_BLOB, DECLARE_INPUT, DECLARE_CHECK, PARAMETER)
K_GEOMETRY, K_ORDER, K_REFUSED, K_HASH, K_VALUE = "geometry", "order", "refused", "hash", "value"     # the five interim words the plan names
K_ON, K_FIELD, K_LANDS, K_INSTANCE, K_TYPE, K_CONTENT = "on", "field", "lands_in", "instance", "type", "content"
K_SIDE = "side"                                      # LX1's interim word on a class-membership row of an operation: which side of the operation the class is of (board :8548 (3))
SIDE_WORDS = ("input", "output")                     # the two lawful values; the detail is the word itself (the same colon form as the geometry word)
LIFTED_KEYS = (K_GEOMETRY, K_ORDER, K_REFUSED, K_HASH, K_VALUE, K_ON, K_FIELD, K_LANDS, K_SIDE)      # none of these may remain in a payload but on a HELD row
INTERIM_SCOPE = {K_GEOMETRY: ("CREATE-RELATIONSHIP",), K_ORDER: ("CREATE-RELATIONSHIP",), K_REFUSED: None, K_HASH: ("attestation", "dual-audit-record", "dual-audit-b-record"),
                 K_VALUE: ("parameter",), K_ON: ("parameter",), K_FIELD: ("parameter",), K_LANDS: ("declare-input", "CREATE-RELATIONSHIP"), K_SIDE: ("CREATE-RELATIONSHIP",)}
#                                                      the actions on whose payload a key IS an interim word (a key of the same name on another action is the old record's own content, e.g. a rule's value)
CARRIED_KEYS = (K_TYPE, K_CONTENT, K_INSTANCE)       # stay in the payload by their plans (T4's type on a name's birth, B1's and T5's content, T5's R1's and G1's row handle); LISTED, never lifted
FIELDS = ("actor", "action", "object", "target")     # the four fields that may carry a detail; a time field carries none (the unit's A0 drives it)
COLUMNS = lf.COLUMNS
NEST, ADJ, OVER = "NS", "AD", "IN"
DETAIL_JOIN = "-"                                    # WORKING CHOICE: a parameter's detail is the parameter name's id, this mark, then the typed value (design/76 7.6 (c): the name or unit thing names the number)
LANDING_UNDERSCORE = "-"                             # WORKING CHOICE: the underscore is the empty mark and a detail holds none, so a landing word is written with a hyphen (occurrence-time)
SECOND_MARK = "_second"                              # a private key of the lifted rows (never written): the row restates the act of a host row, so it is a use of its names and the birth of none
HASH_PREFIX = "sha256:"                              # the written text of a hash (the old record's own digests carry it)
LITERAL_WORD_VALUES = "hold"                         # WORKING CHOICE: a value that is a word with no birth row is HELD ("write" would put the word in the detail as text; text is never a value, 7.6 (l))
UNTOLD_FIELD_FOLD = True                             # WORKING CHOICE: a parameter row that told no field folds by its structure; False lists every untold row as an interim row (the strict reading of :8454 (4))
KINDS_FOR_CREATE_INFO = False                        # constant 7, EMPTIED by AWIG-REFOUND-KR1 (board :8563 (6)): the lift writes no kind row; a lift that writes rows no table wrote is not a lift. The 31 class-membership rows and 3 class births are table lines of LX1's part (tools/refound/table_gen.py, --lx1). True restores the lift's own rows (the synthetic tests set it)
RESPELL = {"human user": "human-user", "LLM model": "LLM-model", "user application": "user-application", "instruction information": "instruction-information"}
#                                                      WORKING CHOICE: a name holding a space (the written form's separator) is spelled with a hyphen, as N1 spelled the fourth one
RESPELL_JOINS = ("instruction information",)        # N1 already births the hyphen spelling of this word (board :8306 (5)), so joining the spaced use to it is the intended one; any other join is refused
HELD_TARGET_PARTS = ("derive.where.liveness", "derive.where.tree_kind")      # V1's two untold dimensions, held and listed by constant 10
TIME_SOURCE = "param:time_source"                    # H1's time source: it qualifies a time and a time carries no detail, so the row is held and listed (constant 4)
NAME_ROW_LINKS = True                                # AWIG-BL1: a parameter row `on` the label of a closer takes the closer's name row as its host and is written as a second row; False holds it, as before
NAME_ROW_TARGET = "param:closers"                    # AWIG-BL1: the parameter whose value is the label of a closer; its row is the closer's name row
DEFAULT_ROWS = True                                  # AWIG-BL1 part 2, AWIG-PD1 part 1: every default of an operation's input is written as a second row of the operation's definition row, in the one form; False holds it, as before
DEFAULT_TARGET = "param:default"                     # AWIG-BL1 part 2: the interim name under which the table writes the row of a default
DEFAULT_FIELD = "field-default"                      # AWIG-BL1 part 2: the field word that is the target of the written row; born once before its first use
DEFAULT_HOST_ACT = "CREATE-OP"                       # AWIG-BL1 part 2: the act of an operation's own definition row, the host of the second row
ACT_VARIABLE, ACT_WORD = "$actor", "actor"           # AWIG-BL1 part 2: a default of '$actor' reads the act's own actor: the born axis word actor; any other '$name' reads the value of the input of that name
INPUT_PREFIX = "param:"                              # AWIG-BL1 part 2: the interim prefix of a parameter's name
FORWARD_KNOWN = ("PC_RUNTIME", "FOUND-STORE", "CREATE-OP", "CAP-IS-LAW")      # the declared exceptions of the names part (E1, E2, E3) as the names they use before birth
OWN_INPUT_VALUE_TARGETS = ("param:mints", "param:mints_from", "param:lies_in")      # AWIG-SW6E-PIV-B adds param:place (the input that gives the founded thing its place, board :12047). AWIG-SW6E-PIV-A (board :12018): the word of an operation's mints or mints_from names ITS OWN INPUT; the value resolves to that input ('param:' plus the word), by definition, never to a thing of the same bare spelling (driver and socket are things too). A word that is no input of its operation resolves as any value does. () restores the earlier resolve
BOOTSTRAP = ("PC_RUNTIME", "CREATE-OP", "CREATE-VIEW", "CREATE-INFO", "CREATE-ACTOR", "CREATE-TUNNEL", "FOUND-STORE")      # z.1 to z.7 (board :8248)
# AWIG-SW6E PART P6 (design/87 ADDENDUM 3 R2 and R6, board :12357; archi's [A1] of board :12407): THE LIFT DECLARES EVERY INPUT NAME OF A DEFINITION, AND ITS STAMPED NAMES. Each constant is one revertable choice.
DECLARE_EVERY_NAME = True                            # P6: False writes no row of this part (the lift as it stood); True writes, for each operation definition that the old rows carry, one declaration row for each name of the old gate's declared set that the operation has no row for, and the births those rows and the stamped names need
DECLARE_LABELS = ("NF1",)                            # P6: the lifts that make the chain's copy carry the name NF1 (the driver's lift of the pack); the measure's lift of the rows of one recorded act (label SW6E-CMP) is one row to one row and is never given a row it did not hold
HELD_PART_NAMES = ("H1", "KY1")                      # P6: a lift whose parts name one of these is the held world's: its candidate is not the copy and takes no row of this part
OLD_GATE_KEPT = "tools/refound/kept_old_gate.py"            # BUILD 3A PART 1: the old gate's declared_params and param_door_sets are READ FROM THE KEPT TABLE made once from the old part (the method folder, AWIG-KEPT-OLD-GATE-READINGS-2026-12-06.tsv), never called here
OBJECT_LANDING_KEYS = ("object_param", "mints", "mints_from")      # P6 [A1] (K1): the words of a definition that name the input that stands in the OBJECT: the object's own input and the founded thing's input
TARGET_LANDING_KEYS = ("target_param",)               # P6 [A1] (K1): the word that names the input that stands in the TARGET
TIME_LANDING_KEYS = ("occurrence_time_param",)        # P6: the word that names the input that is the row's third time piece (its landing word is written occurrence-time, as the table's rows are)
CONTENT_LANDING_KEYS = ("payload_from",)              # P6 [A1] (K2): an input that no coordinate word names but the payload does takes the word content, as the table writes it; every other name takes none
ADDED_KEY = "added"                                  # P6: the meta key of a row that the lift writes of its own (a birth or a declaration): it is the row of no input row, so its pre is None
ADDED_DECLARE_TAG = "DECLARE-NAME"                   # P6: the tag of a declaration row of this part (the tag DECLARE-INPUT is the table's, counted against the input rows by the lift's own check)
STAMP_TARGETS = ("param:stamp_actor",)               # P6: the attribute row that names a field that the gate stamps: its value names that field as an input name
# AWIG-SW6E PART LF-1 STEP 1 (design/87 ADDENDUM 5, board :12683 [A1]): EVERY 'stays' KEY OF EVERY CHECK OF THE PACK's 99 DEFINITIONS STANDS AS A ROW OF THE COPY (the owner's appendix, rows A053 to A110: 'my ruling: stays').
# table_gen.check_entries gives all 316 entries and no problem; the DROP was here: a check parameter row whose value is a word with no birth row (92 rows), or a name born later in the record (7 rows), was HELD, and the definitions step then
# listed the held row as an observation. A check parameter's value that is a plain word is a NAME (the check's own text names a thing by its word); the row is written once the word is a thing.
CHECK_KEY_PREFIX = "check-key:"                      # LF-1: the interim prefix of a check parameter's name (table_gen.CKEY_PREFIX; a test pins them equal)
CHECK_WORD_ROWS = True                               # LF-1 STEP 1: False holds every check parameter row whose value is a word with no birth row, or a name born later, as before; True writes it, in the copy only (the gate of P6's rows: declare_names) (revertable)
WORD_NO_BIRTH = "a word with no birth row"           # the reason value_pieces gives
# AWIG-SW6E PART LF-1 (archi's ruling, board :12710, ADDENDUM 17 of the plan list v3; plan text fe671074, marked line 2): THE KEY-SPACE ROOT. The law's own declaration FS-LAW-NAMESPACE (pack steps[8].records[1].payload.key_space: root and root_kind, as the pack states them) stands as rows of the rule, under the
# two names that the copy holds. The ruling names these two parameters; no other parameter row of a rule is laid by this mend (the count by kind of the others is a list for archi: the evidence folder, AWIG-SW6E-PART-LF-1-.../ROOT-COUNT-BY-KIND.txt).
RULED_PARAMS = ("param:key_space.root", "param:key_space.root_kind")
# AWIG-SW6E PART LF-1 STEP 3 (design/87 ADDENDUM 4 and 5): THE DECLARATIONS OF THE 20 OPERATIONS THAT THE BODY'S CODE REGISTERS, each name TOLD (declared or read: the declare-input row of PART P6, its landing as ADDENDUM 4 says) or MADE (returned and made by the code:
# a declaration row that SAYS 'made'), read from tools/constitution/code_registrations.py (the reader of the code's own registrations: nothing is typed here), in the copy only (the gate of P6's rows).
CODE_OP_ROWS = True                                  # LF-1 STEP 3: False lays none of these rows (revertable)
MADE_LANDING = "made"                                # the word of a declaration row of a MADE name, in the place of a landing (tools/constitution/loop.py reads it)
TOLD_PAYLOAD_LANDING = "content"                     # the landing of a told name that is neither the object's nor the target's input: the word the table writes for a name that the payload carries (K2)
KIND_OF_OPERATION = "operation"                      # the kind class of an operation, the pack's own: class:operation (the chain's operations carry the kind link into it)
CODE_OP_ACTOR, CODE_OP_RULE = "PC_RUNTIME", "CAP-IS-LAW"      # the actor and the rule of the birth of an operation that the code registers and no row of the chain births (the fallback of the ledger rows' own: the creator and CAP-IS-LAW)

# which part wrote which line ids (the line-id ranges of PF1); a section passes the ranges that differ
CHAIN_PARTS = ((1, 16, "T2"), (17, 28, "T3"), (29, 614, "T4"), (615, 1102, "T5"), (1103, 1113, "T6"), (1114, 1213, "T6B"), (1214, 1371, "T4B"), (1372, 1478, "O1"), (1479, 1701, "I1"),
               (1702, 2391, "B1"), (2392, 2900, "R1"), (2901, 3006, "R2"), (3007, 3021, "G1"))
SECTION_PARTS = {"P": ((3022, 3473, "N1"), (3474, 4301, "LX1")), "L": ((3474, 4301, "LX1"),), "V": ((3104, 3155, "V1"),), "I": ((3436, 3473, "IW1"),), "W": ((3022, 3101, "H1"),), "O": ((3022, 3101, "H1"),), "K": ((3156, 3435, "KY1"),)}
T3_LINK_LINES = {"R017": (NEST, "actor class"), "R019": (NEST, "actor role"), "R021": (ADJ, "what a tunnel permits (AD: touching, an interface; board :8563 (5))"),
                 "R023": (ADJ, "a tunnel's sender"), "R025": (NEST, "a view's bind"), "R027": (NEST, "a view's parent")}
CONTAINER_PACK_PREFIX = "pack:"                      # a pack and an attestation are CONTAINERS: a link written with one as the object has the member as the target and is swapped;
CONTAINER_ACTION = "attestation"                     # the independent check reads the same two kinds from the rows, not from the lift's own book
CLASS_PREFIX = "class:"                              # the chain's role prefix of a class label (the strip is LX1's): a link to a class says its object is a MEMBER of the class (a pack is a member of its kind), never a container listing members


# ------------------------------------------------------------------------------------------------------------------------------------- small helpers
class LiftRefused(ValueError):
    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = listing or []


def mask(text):
    """A text as the evidence prints it: the word LX1 retires is masked (an old key that holds it is quoted by its place, never by the word)."""
    return text.replace(RETIRED_WORD, MASK)


def show(v):
    return mask(json.dumps(v, ensure_ascii=False))


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Ref(object):
    """A name used inside a detail; its id is known only when the names table is built, last."""
    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Ref) and self.name == other.name

    def __ne__(self, other):
        return not self == other

    def __hash__(self):
        return hash(("Ref", self.name))

    def __repr__(self):
        return "Ref(%r)" % (self.name,)


class PD(lf.Detailed):
    """A detail whose text still holds names: a tuple of text pieces and Ref pieces, turned into text by finalize() once the table of names exists."""

    def __init__(self, value, parts):
        lf.Detailed.__init__(self, value, tuple(parts))


def plain(v):
    """A field value without its detail."""
    while isinstance(v, lf.Detailed):
        v = v.value
    return v


def plain_name(v):
    """The name a field value is about (through a detail, a NOT or a kind mark's value), or None."""
    v = plain(v)
    if isinstance(v, (lf.Not, lf.Kind)):
        return plain_name(v.value)
    return v if isinstance(v, str) else None


def has_detail(v):
    return isinstance(v, lf.Detailed)


def n_details(row):
    return sum(1 for f in FIELDS if has_detail(row.get(f)))


def side_row(row):
    """A class-membership row of an operation that carries its side as the detail on the object (the word itself); it is the one kind of row that carries a detail on two fields."""
    o = row.get("object")
    return row.get("action") == LINK and type(o) is lf.Detailed and o.extra in SIDE_WORDS


def base62_number(n):
    """A whole number as the detail writes it: base62, shortest, a minus sign for a negative number."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise LiftRefused("not-a-number", "%r" % (n,))
    return ("-" if n < 0 else "") + lf.to_base62(abs(n))


def respell_rows(rows, table=None):
    """-> (new rows, how many column values were respelled). One thing, one written name (AWIG-LF3): the map is applied in every field that names a thing. The five columns, and on a parameter row the two
    interim words that name a thing, `on` (the member or input the row is on) and `value` (a word naming a born thing); each by the whole value, never a part of one. Every other key of a payload (a
    blob's content, a text) is content and is never touched. The count is of column values only; a respelled payload word is not in it."""
    table = RESPELL if table is None else table
    naming = (K_ON, K_VALUE)
    out, n = [], 0
    for r in rows:
        r = copy.deepcopy(r)
        for c in COLUMNS:
            v = r.get(c)
            if isinstance(v, str) and v in table:
                r[c] = table[v]
                n += 1
        p = r.get("payload")
        if r.get("action") == PARAMETER and isinstance(p, dict):
            for k in naming:
                v = p.get(k)
                if isinstance(v, str) and v in table:
                    p[k] = table[v]
        out.append(r)
    return out, n


def to_six(row):
    """A row of a record with an envelope (the held world) as the keys the form has pieces for: the columns that are not empty and the payload when it is a non-empty object."""
    out = {"actor": row["actor"], "action": row["action"]}
    for c in ("object", "target", "rule_cited"):
        if row.get(c) is not None:
            out[c] = row[c]
    p = row.get("payload")
    if isinstance(p, dict) and p:
        out["payload"] = copy.deepcopy(p)
    return out


def prefix_candidates(births):
    """name -> the canonical names (under no prefix and under each declared old kind prefix) that have a birth: the same resolution as the names table."""
    def cands(name):
        out = []
        if name in births:
            out.append(name)
        for p in lf.KIND_PREFIXES:
            if p + name in births:
                out.append(p + name)
        return out
    return cands


# ------------------------------------------------------------------------------------------------------------------------------------- provenance: the trail and the moves give each final row its origin
def read_jsonl(path):
    with open(path, "rb") as fh:
        return [json.loads(ln) for ln in fh.read().decode("utf-8").split("\n") if ln.strip()]


def apply_moves_order(n, moves):
    """The permutation of N1's five moves: the translator-output positions in their final order (the rule of the names part's own pass, written again from the move records)."""
    take = set(m["row_was"] for m in moves if m["moved"])
    before = {}
    for m in moves:
        if m["moved"]:
            before.setdefault(m["stands_before_output_row"], []).append(m["row_was"])
    order = []
    for i in range(1, n + 1):
        if i in take:
            continue
        order.extend(before.get(i, []))
        order.append(i)
    if sorted(order) != list(range(1, n + 1)):
        raise LiftRefused("moves-not-a-permutation", "the move records do not give a permutation of %d rows" % n)
    return order


def _line_key(lid):
    m = re.match(r"R(\d+)$", lid)
    return (int(m.group(1)) if m else 0, lid)


def origins_from_trail(trail, n_out, moves=None):
    """For each row of the final order: {out: its position in the translator's output, old: the old position of the row it is or None, line: the line that inserted it or None,
    changed: the lines that changed it}. A row no line touched is not in the trail; the kept rows keep the order of the old rows, so the old positions are counted off."""
    if not trail or trail[0].get("kind") != "summary":
        raise LiftRefused("trail-without-summary", "the first record of a trail is its summary")
    recs = trail[1:]
    ins = dict((r["new_row"], r) for r in recs if r["kind"] == "insert")
    chg = collections.defaultdict(list)
    for r in recs:
        if r["kind"] == "change":
            chg[r["new_row"]].append(r["line"])
    gone = set(r["old_row"] for r in recs if r["kind"] in ("cut", "fold"))
    kept_old = [k for k in range(1, trail[0]["rows_in"] + 1) if k not in gone]
    out_old, it = {}, iter(kept_old)
    for p in range(1, n_out + 1):
        if p in ins:
            continue
        try:
            out_old[p] = next(it)
        except StopIteration:
            raise LiftRefused("trail-short", "the trail leaves fewer kept rows than the output holds")
    if next(it, None) is not None:
        raise LiftRefused("trail-long", "the trail leaves more kept rows than the output holds")
    order = apply_moves_order(n_out, moves) if moves else list(range(1, n_out + 1))
    return [{"out": p, "old": out_old.get(p), "line": (ins[p]["line"] if p in ins else None), "changed": sorted(chg.get(p, []), key=_line_key)} for p in order]


def part_of(line, parts):
    if not line:
        return None
    k = _line_key(line)[0]
    for a, b, name in tuple(parts) + tuple(CHAIN_PARTS):          # AWIG-LF1: the ranges a caller passes first, the constants after, so a passed range is never shadowed by a constant
        if a <= k <= b:
            return name
    return None


# ------------------------------------------------------------------------------------------------------------------------------------- A0 helpers: what an output holds
def interim_here(action, key):
    """True when `key` on a payload of this action is an interim word (see INTERIM_SCOPE)."""
    if key not in INTERIM_SCOPE:
        return False
    scope = INTERIM_SCOPE[key]
    return scope is None or action in scope


def interim_words_by_kind(rows):
    """For each interim word and each travelling key, the rows that carry it, by action. -> {key: Counter(action)}."""
    out = collections.defaultdict(collections.Counter)
    for r in rows:
        p = r.get("payload")
        if isinstance(p, dict):
            for k in LIFTED_KEYS + CARRIED_KEYS:
                if k in p and (k in CARRIED_KEYS or interim_here(r["action"], k)):
                    out[k][r["action"]] += 1
    return dict(out)


def time_field_probe():
    """Can the written form carry a detail on a time field? Driven on line_form and the codec: a time piece holding the colon of a detail is refused by name on read and on write. -> (can_carry, [evidence])."""
    ev = []
    marks = time_codec.encode_iso(STAND_IN_TIME)
    ev.append("a plain time (%s) is written by the codec as the 13 marks %s" % (STAND_IN_TIME, marks))
    refused_read = refused_write = False
    bad_piece = marks[:-3] + ":ab"
    try:
        lf._time_text(bad_piece)
    except lf.LineFormRefused as e:
        refused_read = True
        ev.append("READ: a time piece with a detail (%s) is refused by name %s" % (bad_piece, e.name))
    try:
        lf._time_piece(STAND_IN_TIME + ":ab")
    except (lf.LineFormRefused, time_codec.TimeCodecRefused) as e:
        refused_write = True
        ev.append("WRITE: a time text given a detail (%s:ab) is refused by name %s" % (STAND_IN_TIME, getattr(e, "name", "?")))
    tbl = lf.names_to_ids([{"actor": "a", "action": "a", "object": "a"}])
    try:
        lf.encode_row({"actor": "a", "action": "a", "object": "a"}, tbl, (STAND_IN_TIME, STAND_IN_TIME, STAND_IN_TIME))
        ev.append("a row with three plain times writes its 8 pieces")
    except lf.LineFormRefused as e:
        ev.append("UNEXPECTED: %s" % e)
    return (not (refused_read and refused_write)), ev


# ------------------------------------------------------------------------------------------------------------------------------------- A0 helpers: the rules' values, the pointers
def old_leaf_paths(payload):
    """The leaf paths of an old payload in its own key order (a map is walked; a list or a scalar is a leaf)."""
    out = []

    def walk(v, path):
        if isinstance(v, dict) and v:
            for k, x in v.items():
                walk(x, path + [k])
        else:
            out.append(".".join(path))
    if isinstance(payload, dict):
        walk(payload, [])
    return out


def rule_value_orders(rows, origin, old_rows):
    """Constant 2. For each rule that has parameter rows on its object: the order of those rows in the output beside the order of the same keys in the old pack's payload.
    -> [(rule name, interim names in order, old names in order, same)]. A rule where the two differ is the caller's to list."""
    first = BR.first_births([r["object"] if (r["action"] not in INTERIM_ACTS and r["action"] != LINK and isinstance(r.get("object"), str)) else None for r in rows])          # the one module's births, of the rows that are no interim act and no link
    names = collections.OrderedDict()
    for i, r in enumerate(rows):
        if r["action"] == PARAMETER and isinstance(r.get("target"), str) and r.get("object") in first and rows[first[r["object"]]]["action"] in ("draft-rule", "CREATE-RULE"):
            nm = r["target"].split(":", 1)[1] if ":" in r["target"] else r["target"]
            lst = names.setdefault(r["object"], [])
            if nm not in lst:
                lst.append(nm)
    out = []
    for rule, interim in names.items():
        o = origin[first[rule]]["old"]
        old_names = [x for x in old_leaf_paths((old_rows[o - 1].get("payload") or {})) if x in interim] if o else []
        out.append((rule, interim, old_names, old_names == interim))
    return out


POINTER_NAME = re.compile(r"(^|[._])(seq|ref|refs|pointer|position|pos|row|index|idx)($|[._\[])")


def pointer_census(rows):
    """Payload integers that may hold a position: by NAME (the leaf name reads as a position) and by VALUE SHAPE alone (an integer from 1 to the number of rows on any other path).
    -> {"by_name": {(action, path): [values]}, "by_shape": {(action, path): [values]}}."""
    n = len(rows)
    by_name, by_shape = collections.defaultdict(list), collections.defaultdict(list)

    def walk(v, path, action):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(x, path + "." + k, action)
        elif isinstance(v, list):
            for x in v:
                walk(x, path + "[]", action)
        elif isinstance(v, int) and not isinstance(v, bool):
            if POINTER_NAME.search(path.split("payload", 1)[-1]):
                by_name[(action, path)].append(v)
            elif 1 <= v <= n:
                by_shape[(action, path)].append(v)
    for r in rows:
        p = r.get("payload")
        if isinstance(p, dict):
            walk(p, "payload", r["action"])
    return {"by_name": dict(by_name), "by_shape": dict(by_shape)}


def interim_left_by_range(res, parts=None):
    """After the lift, every row that still carries an interim word, by the range (the part) of the line that wrote it. -> {part: Counter(key)}, and the held rows apart: {part: count}.
    A row no line inserted is a pack row (its part is the string pack row)."""
    parts = SECTION_PARTS.get(res["label"], ()) if parts is None else parts
    lifted, origin = res["lifted"], res["origin"]
    left, held = collections.defaultdict(collections.Counter), collections.Counter()
    for k, r in enumerate(lifted.rows):
        m = lifted.meta[k]
        o = origin[m["pre"]] if m["pre"] is not None else None
        part = (part_of(o["line"], parts) if o and o["line"] else None) or ("pack row" if o and o["old"] is not None else "no line")
        if m["tag"] == "HELD-PARAM":
            held[part] += 1
            continue
        p = r.get("payload")
        a = r["action"] if isinstance(r["action"], str) else getattr(r["action"], "value", None)
        if isinstance(p, dict):
            for key in LIFTED_KEYS:
                if key in p and isinstance(a, str) and interim_here(a, key):
                    left[part][key] += 1
    return dict(left), dict(held)


def detail_colon_probe():
    """Does the written form admit the colon of a detail INSIDE a detail (name, colon, value)? Driven: a detail holding a colon is written and read back to the same field. -> (admitted, evidence)."""
    tbl = lf.names_to_ids([{"actor": "a", "action": "a", "object": "a"}, {"actor": "a", "action": "a", "object": "b"}])
    row = {"actor": "a", "action": "a", "object": lf.Detailed("b", "z.5:7")}
    try:
        line = lf.encode_row(row, tbl, (STAND_IN_TIME,) * 3)
        back, _t, _c = lf.decode_line(line, tbl)
        return back == row, "written %r, read back %s" % (line.split("\t")[0].split(" ")[2], "equal" if back == row else "DIFFERENT")
    except lf.LineFormRefused as e:
        return False, "refused by name %s" % e.name


# ------------------------------------------------------------------------------------------------------------------------------------- the lift
def link_decision(part, line, work, i, birth_action):
    """-> (word, swap, why) for the geometry word of link row i, decided by the part that wrote the line, for T3 by the line, and by the kind of the object's birth row.
    A name's spelling never decides."""
    r = work[i]
    obj = plain_name(r.get("object"))
    if part == "T3":
        w, why = T3_LINK_LINES.get(line, (None, None))
        return (w, False, "T3 %s" % why) if w else (None, False, "a T3 line the table does not know (%s)" % line)
    if part == "I1":
        if birth_action.get(obj) == "CREATE-TUNNEL":
            return ADJ, False, "I1 the tunnel's target (AD: touching, an interface; board :8563 (5))"
        return NEST, True, "I1 a member of a pack (the pack was written as the object: swapped)"
    if part == "KY1":
        if birth_action.get(obj) == CONTAINER_ACTION:
            return NEST, True, "KY1 a member of an attestation (the attestation was written as the object: swapped)"
        return NEST, False, "KY1 the class of the key-bind"
    if part in ("T4", "T4B", "B1", "R1", "V1", "IW1", "H1", "LX1"):
        return NEST, False, "%s membership, scope, tier, role or class (the member is the object)" % part
    return None, False, "no rule for part %s" % (part,)


def classify_param_host(rows, i, byobj, inst):
    """-> (host index, field, how) or (None, None, reason) for parameter row i, found by what the interim row itself holds: a told field; `on` (the input or member whose name is the target of a
    declaration or link row of that object); a handle (the row that carries it); otherwise the first row that is not interim and not a link whose object is the parameter's object."""
    r = rows[i]
    p = r.get("payload") or {}
    obj = r.get("object")
    on = p.get(K_ON)

    def decl(j):
        return j != i and rows[j].get("action") in (LINK, DECLARE_INPUT, DECLARE_CHECK) and plain_name(rows[j].get("target")) == on

    def plain_row(j):
        return j != i and rows[j].get("action") not in INTERIM_ACTS and rows[j].get("action") != LINK

    if K_FIELD in p:
        if on is not None:
            c = [j for j in byobj.get(obj, []) if decl(j)]
            return (c[0], p[K_FIELD], "told:%s, on a link" % p[K_FIELD]) if c else (None, None, "a told field with no row of that object whose target is %s" % on)
        c = [j for j in byobj.get(obj, []) if plain_row(j)]
        return (c[0], p[K_FIELD], "told:%s" % p[K_FIELD]) if c else (None, None, "a told field with no host row")
    if not UNTOLD_FIELD_FOLD:
        return None, None, "field not told (strict reading)"
    if on is not None:
        c = [j for j in byobj.get(obj, []) if decl(j)]
        return (c[0], "target", "on:the input or member in the target") if c else (None, None, "on %s with no declaration or link row of that object" % on)
    if obj in inst:
        h = inst[obj][0]
        act = rows[h].get("action")
        if act == DECLARE_CHECK:
            return h, "target", "handle:the check declaration, its kind in the target"
        if str(act).startswith("any"):
            return None, None, "handle:a condition row"
        return h, "action", "handle:the outcome row, the verdict in the action"
    c = [j for j in byobj.get(obj, []) if plain_row(j)]
    return (c[0], "object", "object:the first row that is not a link whose object is the same") if c else (None, None, "no host row")


def name_row_of(rows, i, byobj):
    """AWIG-BL1: the NAME ROW of the label that parameter row i is `on`: the nearest earlier parameter row of the same object whose target is NAME_ROW_TARGET and whose value is that label, or None."""
    r = rows[i]
    on = (r.get("payload") or {}).get(K_ON)
    for j in reversed(byobj.get(r.get("object"), [])):
        q = rows[j]
        qp = q.get("payload") or {}
        if j < i and q.get("action") == PARAMETER and q.get("target") == NAME_ROW_TARGET and qp.get(K_VALUE) == on and K_ON not in qp:
            return j
    return None


def default_row_plan(rows, i, byobj, birth, resolve):
    """AWIG-BL1 part 2: the plan of the row of a default (a parameter row under DEFAULT_TARGET that names an input in `on`). -> ("second", host, "object", detail pieces, how, births) or ("held", reason).
    The host is the nearest definition row (DEFAULT_HOST_ACT) of the same operation before the row (an operation written twice has a default row for each writing); the detail is the input's parameter, the join, then the value: a field of the act (the born axis word actor, or
    the parameter of another input) or a name (the thing the table bears for the word). A number, a truth value, a list, a map or null is not written. births: the names this row needs born before it, in order
    (the field word, then the input's parameter when it has no birth row), each as (name, payload)."""
    r = rows[i]
    p = r.get("payload") or {}
    on, value = p.get(K_ON), p.get(K_VALUE)
    hosts = [j for j in byobj.get(r.get("object"), []) if j < i and rows[j].get("action") == DEFAULT_HOST_ACT]
    if not hosts:
        return ("held", "the default of %s has no definition row of its operation before it" % on)
    if not (isinstance(on, str) and on.startswith(INPUT_PREFIX)):
        return ("held", "the default names no input")
    cands = prefix_candidates(birth)
    named = cands(on)
    if len(named) > 1:
        return ("held", "the input %s has more than one birth" % on)
    refs, need = [], []
    if isinstance(value, str) and len(value) > 1 and value.startswith("$"):
        word = ACT_WORD if value == ACT_VARIABLE else INPUT_PREFIX + value[1:]
        if word not in birth:
            return ("held", "the default reads %s and that word has no birth row" % value)
        pieces, refs = [Ref(word)], [word]
    elif isinstance(value, str):
        pieces, refs, why = value_pieces(value, resolve)
        if why:
            return ("held", why)
    else:
        return ("held", "a default that is a number, a truth value, a list, a map or null is listed and not written")
    if DEFAULT_FIELD not in birth:
        need.append((DEFAULT_FIELD, None))
    if named:
        refs.append(named[0])
    else:
        need.append((on, {K_TYPE: "reference"}))
    late = [x for x in refs if birth.get(x) is None or birth[x] >= i]
    if late:
        return ("held", "the value names %s, born at or after this row (a forward id cannot be written)" % ", ".join(late[:2]))
    det = [Ref(named[0] if named else on), DETAIL_JOIN] + pieces
    return ("second", hosts[-1], "object", det, "default of an input (input row %d)" % (i + 1), need)


def thing_of(row):
    """AWIG-LF4: the THING a row is a writing of, as the guard of the fold reads it: the actor, the rule cited and the object of the row (each without its detail)."""
    return (plain(row.get("actor")), plain(row.get("rule_cited")), plain(row.get("object")))


def show_thing(t):
    return "actor %s, rule %s, object %s" % tuple(mask(str(x)) for x in t)


def show_origin(o):
    """The line that inserted a row, or the old row it is."""
    return o["line"] if o.get("line") else "old row %s" % o.get("old")


def host_is_other_thing(p, h, how):
    """AWIG-LF4 (archi :9229 (4)): None when row h is a row of THE THING the detail of parameter row p belongs to; else (the thing of p, the thing of h).
    A parameter's detail belongs to its own writing, thing_of(p). A host found by the parameter's HANDLE is that thing by the handle (the host row carries the instance the parameter names: the outcome the
    parameter annotates). A host found by the object, by an `on` declaration or by a told field is that thing when the host row has the same actor, the same rule and the same object. A fold onto any other
    row would change the act of ANOTHER thing, which the first birth of a name (the birth map) must never decide; the caller stops the lift by name."""
    if str(how).startswith("handle"):
        hp = h.get("payload")
        if isinstance(hp, dict) and plain(hp.get(K_INSTANCE)) == plain(p.get("object")):
            return None
        return thing_of(p), thing_of(h)
    return None if thing_of(p) == thing_of(h) else (thing_of(p), thing_of(h))


def value_pieces(value, resolve):
    """-> (pieces, refs, why_held). The typed value as the detail writes it: a whole number in base62, a hash as its text, a reference as the thing's id (a Ref until the table exists)."""
    if isinstance(value, bool):
        n = resolve("yes" if value else "no")
        return ([Ref(n)], [n], None) if n else (None, [], "a yes or no with no birth row")
    if isinstance(value, int):
        return [base62_number(value)], [], None
    if isinstance(value, str):
        if value.startswith(HASH_PREFIX):
            return [value], [], None
        n = resolve(value)
        if n:
            return [Ref(n)], [n], None
        if LITERAL_WORD_VALUES == "write" and value and not any(c in lf.DETAIL_FORBIDDEN for c in value):
            return [value], [], None
        return None, [], "a word with no birth row"
    return None, [], "a value of no value type (%s)" % type(value).__name__


# ------------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART 5 SITTING 1: an act's inputs are rows (design/87 ADDENDUM 3, K1 and K2)
QUALIFYING_LANDINGS = ("content", "payload", "detail")      # K2 (design/87 ADDENDUM 3): the landings of a qualifying input
K2_FIELD = "action"                                          # K2: a qualifying input is the ONE DETAIL of the field that it qualifies, the ACTION by default (ADDENDUM 2); another field where the definition says so (none says so today)


def input_field(words):
    """THE ACT FIELD that carries the one detail of an input, from the landing words of its declare-input rows: a coordinate landing (the object, the target: K1) is that field; a qualifying landing (content, payload, detail: K2) is the ACTION; any other landing (occurrence-time, kind, made)
    is no detail and no field. -> the field, or None. ONE function for the measure's lay of a recorded act and the writer's lay of a live one."""
    k1 = next((w for w in words if w in FIELDS and w != K2_FIELD), None)
    if k1 is not None:
        return k1
    return K2_FIELD if any(w in QUALIFYING_LANDINGS for w in words) else None


def free_words(table, inputs):
    """AWIG-SW6E PART 5 SITTING 1c, archi's R22 (board :13579; the rows of 12 Dec, ADDENDUM 1): THE LABELS OF AN ACT's INPUTS. An input that qualifies the act (K2: its field is the action) and whose value is a WORD WITH NO BIRTH ROW in the world's names table is laid on the act's own row as a text: the word is BORN AS A LABEL before its first use
    (the lay's birth scaffold, as it births a kind word), and the detail names the label as it names any thing, by its id (input_detail_text, unchanged). A label is a member of no class of things; whether the word names a living thing is asked by a check's levels, never by the lay.
    `inputs` = [(name, field, value)]. -> the words that need a label, each once, in the inputs' order: a str the written form can hold as a name, no hash, no birth in `table` (no candidate under any spelling, and not the kind-prefixed spelling of a thing that is born). A held value of ANOTHER cause is none of these (a coordinate input: the act's own object or target, K1;
    a thing born at or after the row; a value of no value type): value_pieces still holds it. ONE function for the measure's lay of a recorded act and the writer's lay of a live one; it holds no list of words."""
    out = []
    for _name, field, value in inputs:
        if field != K2_FIELD or not isinstance(value, str) or value.startswith(HASH_PREFIX) or lf._check_name(value) is not None or any(c in lf.DETAIL_FORBIDDEN for c in value):
            continue
        if table._candidates(value) or value in out:
            continue
        if any(value.startswith(p) and table._candidates(value[len(p):]) for p in lf.KIND_PREFIXES):
            continue          # the kind-prefixed spelling of a thing that is born (op:CREATE-INFO, the thing CREATE-INFO): a second birth under it would make the thing's own name ambiguous; value_pieces holds it as before
        out.append(value)
    return out


def input_detail_text(name, value, resolve, table):
    """THE TEXT OF THE ONE DETAIL OF AN INPUT by the chain's one fold (design/87 [L1], [L3]): the input name's id, DETAIL_JOIN, the value (value_pieces: a whole number, a hash as its text, a reference as the thing's id).
    -> (text, None), or (None, the cause) when the fold cannot write it (a word with no birth row, a value of no type, a name that no one birth holds, a mark the form forbids). ONE fold: the measure and the writer both call it."""
    pieces, _refs, why = value_pieces(value, resolve)
    if why:
        return None, why
    try:
        text = "".join(x if isinstance(x, str) else ref_id(x.name, table) for x in [Ref(name), DETAIL_JOIN] + pieces)
    except LiftRefused as e:
        return None, "the fold cannot name it: %s" % e
    if any(c in lf.DETAIL_FORBIDDEN for c in text):
        return None, "the detail text holds a mark the form forbids"
    return text, None


def own_input_of_value(rows, i, byobj, resolve, added=None):
    """AWIG-SW6E-PIV-A (board :12018): for a parameter row i whose target is one of OWN_INPUT_VALUE_TARGETS (mints, mints_from), the INPUT of its own operation that the value word names: the name INPUT_PREFIX + word, which resolves to a birth AND which a declare-input row
    of the SAME operation (the row's object) before row i declares. -> the input's canonical name, or None (then the value resolves as any value does). Nothing but those two targets reads it."""
    r = rows[i]
    v = (r.get("payload") or {}).get(K_VALUE)
    if added is not None and r.get("target") in STAMP_TARGETS and isinstance(v, str) and INPUT_PREFIX + v in added["stamped"].get(r.get("object"), ()):
        return resolve(INPUT_PREFIX + v)          # AWIG-SW6E-P6: the name that an operation's stamp_actor row lists is the input name the lift has just given a birth, so the row folds as any parameter row does
    if r.get("target") not in OWN_INPUT_VALUE_TARGETS or not isinstance(v, str):
        return None
    name = INPUT_PREFIX + v
    if not any(j < i and ((rows[j].get("action") == DECLARE_INPUT and rows[j].get("target") == name) or (r.get("target") == "param:lies_in" and (rows[j].get("payload") or {}).get(K_ON) == name)) for j in byobj.get(r.get("object"), ())):
        return None          # AWIG-SW6E-PIV-B: for param:place only, a row of the SAME operation that qualifies the input by its 'on' (CREATE-ROLE's default on param:space: the pack names the input in payload_from and param_defaults, and declares no params row) stands for its declaration
    return resolve(name)


# ------------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART P6: every input name of a definition, and its stamped names
_OLD_GATE = []


def old_gate():
    """P6 (BUILD 3A PART 1): THE OLD GATE'S OWN READING OF A DEFINITION, kept: the object that answers declared_params (the declared set of one definition) and param_door_sets (the set and the stamped fields) from the kept table
    that tools/refound/make_kept_old_gate.py made ONCE from the old part. This tool opens and imports nothing of the old part. A definition that is not one of the pack the table was made over stops the lift by name
    (kept-table-other-pack); a table that cannot be read stops it by name (old-gate-not-callable): this tool holds no second reading of a definition."""
    if _OLD_GATE:
        return _OLD_GATE[0]
    try:
        m = sys.modules.get("awigos_refound_kept_old_gate")
        if m is None:
            m = _load("awigos_refound_kept_old_gate", "kept_old_gate.py")
            sys.modules["awigos_refound_kept_old_gate"] = m
        reader = m.Reader()
        if m.RECORDER[0] is None:
            m.load()
    except Exception as e:
        raise LiftRefused("old-gate-not-callable", "the kept table of the old gate's readings (%s) cannot be read: %s" % (OLD_GATE_KEPT, e))
    _OLD_GATE.append(reader)
    return reader


def definitions_of(old_rows):
    """P6: {operation name: its definition} of the CREATE-OP rows of the old rows that carry one (kind op_definition); the first writing of a name stands."""
    out = {}
    for r in old_rows or ():
        if not isinstance(r, dict):
            continue
        o, p = r.get("object"), r.get("payload")
        if r.get("action") == DEFAULT_HOST_ACT and isinstance(o, str) and isinstance(p, dict) and p.get("kind") == "op_definition" and isinstance(p.get("definition"), dict):
            out.setdefault(o, p["definition"])
    return out


def _named_by(d, key):
    """P6: the names that the word `key` of a definition names: a bare name, a longhand {param: name}, or a list of names."""
    v = d.get(key)
    if isinstance(v, str):
        return [v]
    if isinstance(v, dict):
        return [v["param"]] if isinstance(v.get("param"), str) else []
    if isinstance(v, (list, tuple)):
        return [x for x in v if isinstance(x, str)]
    return []


def input_landing(d, name):
    """P6 [A1] (board :12407): THE LANDING OF AN INPUT NAME, read from where the definition names it. -> (the landing word with an underscore, or None, why).
    The object's own input and the founded thing's input land in the object (K1); a target's input in the target (K1); the time input in the occurrence time; a name that the payload alone names takes content (K2, as the table writes it); every other name has none (K2).
    A name that two coordinate words name (the object and the target) has none, as the table writes it; a name that a coordinate word and the payload both name (BORDER-SUBMIT's entity) carries the coordinate, the act field."""
    claims = []
    for keys, word in ((OBJECT_LANDING_KEYS, "object"), (TARGET_LANDING_KEYS, "target"), (TIME_LANDING_KEYS, "occurrence_time")):
        if any(name in _named_by(d, k) for k in keys):
            claims.append(word)
    if len(claims) > 1:
        return None, "two routings name it (%s): no landing is written" % ", ".join(claims)
    if claims:
        return claims[0], "a coordinate word of the definition names it: %s" % claims[0]
    if any(name in _named_by(d, k) for k in CONTENT_LANDING_KEYS):
        return "content", "the payload names it"
    return None, "no word of the definition routes it"


def added_birth(actor, rule, name, typ):
    """P6: the row that births an input name the lift adds (the birth of a default's input, written in the same form): a CREATE-INFO row of the operation's own actor and rule, the type a reference where the name lands in the object or the target."""
    b = {"actor": actor, "action": CREATE_INFO, "object": name}
    if rule is not None:
        b["rule_cited"] = rule
    if typ:
        b["payload"] = {K_TYPE: typ}
    return b


def added_declare(actor, rule, op, name, word):
    """P6: the declaration row the lift adds, in the form the table's declare-input rows take after the lift: a relationship row of the operation to the input, the landing the one detail on the target (none: the plain name)."""
    r = {"actor": actor, "action": LINK, "object": op, "target": lf.Detailed(name, word.replace("_", LANDING_UNDERSCORE)) if word else name}
    if rule is not None:
        r["rule_cited"] = rule
    return r


def added_names_plan(rows, old_rows, birth, part, plan=None):
    """P6: THE NAMES THE LIFT ADDS, in two calls over one plan. For each operation whose definition the old rows carry and whose CREATE-OP row stands in `rows`: the declared set is READ BY CALLING the old gate (declared_params) and its stamped names by param_door_sets,
    never read here a second time. part "stamped" (called BEFORE the parameter rows are planned): a stamped name with no birth gets one before the operation's row, so the parameter row that lists it resolves to it and is written as every parameter row is.
    part "declared" (called AFTER them, so the births that a default's row makes stand in `birth`): a declared name that the operation has no declaration row for gets one, with its landing (input_landing), written after the operation's own rows and its declarations
    (after the name's own birth where that stands later); a name with no birth gets a birth before the operation's row. `birth` is the lift's own map of births and is given the new births (the position of the operation's row less a half).
    -> {"before": {row index: [birth specs]}, "after": {row index: [declaration specs]}, "declared": {op: {names}}, "stamped": {op: {names}}, "listing": [(op, name, landing or kind, why)]}."""
    if plan is None:
        plan = {"before": collections.defaultdict(list), "after": collections.defaultdict(list), "declared": collections.defaultdict(set), "stamped": collections.defaultdict(set), "listing": []}
    defs = definitions_of(old_rows)
    if not defs:
        return plan
    gate = old_gate()
    op_row, decl_at = {}, collections.defaultdict(list)
    for i, r in enumerate(rows):
        o = r.get("object")
        if not isinstance(o, str):
            continue
        if r.get("action") == DEFAULT_HOST_ACT:
            op_row.setdefault(o, i)
        elif r.get("action") == DECLARE_INPUT:
            decl_at[o].append(i)
    for op in sorted((o for o in defs if o in op_row), key=lambda o: op_row[o]):
        d, j = defs[op], op_row[op]
        try:
            names, stamped = sorted(gate.declared_params(d)), sorted(gate.param_door_sets(d)[1])
        except Exception as e:          # a definition that the old gate's reading cannot read: listed by name, and no row is written for it
            if type(e).__name__ == "KeptRefused":          # BUILD 3A PART 1 [A2]: a definition of ANOTHER pack is never "unread": the lift refuses it by name
                raise LiftRefused(getattr(e, "code", "kept-table-other-pack"), str(e))
            if part == "declared":
                plan["listing"].append((op, "-", "unread", "the old gate's reading raised %s" % type(e).__name__))
            continue
        actor, rule = plain(rows[j].get("actor")), plain(rows[j].get("rule_cited"))
        if part == "stamped":
            for s in stamped:
                t = INPUT_PREFIX + s
                if birth.get(t) is None:
                    plan["before"][j].append(("birth", actor, rule, t, None))
                    birth[t] = j - 0.5
                plan["stamped"][op].add(t)
                plan["listing"].append((op, t, "stamped", "the definition's stamp_actor list"))
            continue
        have = set(plain(rows[k].get("target")) for k in decl_at.get(op, ()))
        after = max(decl_at.get(op, [j]))
        for n in names:
            t = INPUT_PREFIX + n
            if t in have:
                continue
            word, why = input_landing(d, n)
            at = after
            if birth.get(t) is None:
                plan["before"][j].append(("birth", actor, rule, t, "reference" if word in ("object", "target") else None))
                birth[t] = j - 0.5
            elif birth[t] > at:
                at = birth[t]
            plan["after"][at].append(("declare", actor, rule, op, t, word))
            plan["declared"][op].add(t)
            plan["listing"].append((op, t, word or "-", why))
    return plan


def spelling_of():
    """LF-1 STEP 1: the spelling a name has once its role prefix is cut (names_audit.stripped, the chain's own function: the final names file spells every thing so), the module loaded once, by its path."""
    if "fn" not in _SPELL:
        where = [HERE]
        if getattr(BR, "__file__", None):          # a copy of this file in a scratch folder finds the chain's tool from the births module it has already found (the repository root three folders above it), as old_gate() finds the source folder
            where.append(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(BR.__file__)))), "tools", "refound"))
        for folder in where:
            if os.path.exists(os.path.join(folder, "names_audit.py")):
                spec = importlib.util.spec_from_file_location("awigos_refound_lf1_names_audit", os.path.join(folder, "names_audit.py"))
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _SPELL["fn"] = mod.stripped
                break
        else:
            raise LiftRefused("names-audit-not-found", "the chain's own spelling function (tools/refound/names_audit.py stripped) cannot be found beside this file or in the repository")
    return _SPELL["fn"]


_SPELL = {}


def plan_check_rows(rows, work, pending, plan, birth, resolve, default_births, defer_at, res):
    """LF-1 STEP 1 (design/87 ADDENDUM 5; the owner's appendix rows A053 to A110 rule every key of a check 'stays'): the check parameter rows that the main pass HELD, planned once every other row is planned and every other birth stands.
    A held row is one of two kinds. (1) Its value is a plain WORD with no birth row (unbound, bound, container, dir, a record field's name, an operator): a word is a NAME and a name is born ONCE (word 24), by its SPELLING (the final names file spells
    a thing without its role prefix): the word that one thing already spells is that thing; the word that no thing spells is born by a CREATE-INFO row of the host's own actor and rule, written just before the first row that uses it; a word that two
    things spell, or a name that no row ever births, stays HELD and is listed by name (books). (2) Its value names a thing born at a LATER row: the row is written AFTER that birth (defer_at), where no name stands before its birth. Every such row is a
    SECOND row of its host (the host's own fold was decided without it), in the one form of every check parameter. A row it cannot write stays HELD with its reason. Nothing here reads a key or a value by its spelling except to find the thing the spelling names."""
    strip = spelling_of()
    spelled = collections.defaultdict(list)
    for nm in birth:
        if isinstance(nm, str):
            spelled[strip(nm)].append(nm)
    cands = prefix_candidates(birth)
    for i in sorted(pending):
        host, field, how = pending[i]
        r = rows[i]
        p = r.get("payload") or {}
        tgt, value = r.get("target"), p.get(K_VALUE)
        pieces, refs, held = value_pieces(value, resolve)
        fresh = None
        if held == WORD_NO_BIRTH:
            direct = cands(value)
            alts = [n for n in spelled.get(value, ()) if n not in direct]
            inputs = [x for x in direct + alts if x.startswith(INPUT_PREFIX)]
            if (direct or len(alts) > 1) and len(inputs) == 1:          # archi's word (board :12705): a word that two things spell, one of them an INPUT, names the input (the check key 'field' names an input name)
                pieces, refs, held = [Ref(inputs[0])], [inputs[0]], None
                res.books["check-word-same-spelling"].append((i, value, inputs[0]))
            elif direct or len(alts) > 1:
                held = "the word %s names more than one thing: %s" % (show(value), " | ".join(mask(x) for x in (direct + alts)[:4]))
                res.books["check-word-ambiguous"].append((i, value, direct + alts))
            elif alts:
                pieces, refs, held = [Ref(alts[0])], [alts[0]], None
                res.books["check-word-same-spelling"].append((i, value, alts[0]))
            elif lf._check_name(value) is None:
                fresh = value
                pieces, refs, held = [Ref(value)], [value], None
            else:
                held = "the word %s cannot be a name of the written form: %s" % (show(value), lf._check_name(value)[1])
        pname = resolve(tgt) if isinstance(tgt, str) else None
        if held is None and pname is None:
            held = "the parameter's name has no birth row"
        hostval = work[host].get(field)
        if held is None and (hostval is None or plain_name(hostval) is None):
            held = "the host row has no value in its %s" % field
        if held:
            plan[i] = ("held", None, None, None, held)
            res.books["check-row-held"].append((i, str(tgt), value, held))
            continue
        det = [Ref(pname), DETAIL_JOIN] + pieces
        late = [x for x in refs + [pname] if x != fresh and (birth.get(x) is None or birth[x] >= i)]
        if any(birth.get(x) is None for x in late):
            plan[i] = ("held", None, None, None, "the value names %s, which no row births" % ", ".join(x for x in late if birth.get(x) is None)[:80])
            res.books["check-row-held"].append((i, str(tgt), value, plan[i][4]))
            continue
        other = host_is_other_thing(rows[i], rows[host], how)
        if other:
            plan[i] = ("held", None, None, None, "its host is a row of another thing: the detail belongs to (%s), the row is of (%s)" % (show_thing(other[0]), show_thing(other[1])))
            res.books["held-other-thing"].append((i, host, str(tgt), value, other[0], other[1], how))
            continue
        plan[i] = ("second", host, field, det, how)
        if late:
            defer_at[i] = max(int(-(-birth[x] // 1)) for x in late)          # the whole index at or after the birth (the added births stand at a half)
        if fresh is not None:
            default_births[i] = list(default_births.get(i, ())) + [(fresh, None)]
            birth[fresh] = i
            spelled[fresh].append(fresh)
            res.books["check-word-birth"].append((i, fresh))


def code_registrations_module():
    """LF-1 STEP 3: tools/constitution/code_registrations.py, imported by the name the repository gives it (the births module's way: a copy of this file in a scratch folder finds the repository from the births module)."""
    try:
        return importlib.import_module("tools.constitution.code_registrations")
    except ImportError:
        sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
        return importlib.import_module("tools.constitution.code_registrations")


def slot_has(slot, name):
    """True when the reader's slot of a record's object or target is made from the input `name`: the input itself, or a template that names it ('op:{name}'): K1, the input from which the code makes the act's object or target lands in that field."""
    if slot[0] == "input":
        return slot[1] == name
    if slot[0] == "constructed":
        return "{%s}" % name in slot[1]
    return False


def code_op_declarations(regs=None):
    """-> {operation word: {"told": {name: landing word}, "made": [names], "regs": [registered names], "listed": [text]}} from the reader's lists (code_registrations.read): the operation word is the registered name and, where the handler's record has a constant action word
    that differs from it, that word too (the act the law names: ATTEST-ENGINE's record is the act 'attestation'). A told name lands in the object where it is the input that the record's object is taken from, in the target where it is the target's (K1); every other told name lands as the table writes a payload-borne name (K2).
    A made name is one the code makes and no caller gives. A seam (the ruling's list) is laid nowhere. A name that is both told and made stays told and is listed."""
    regs = regs if regs is not None else code_registrations_module().read()
    out = collections.OrderedDict()
    for r in regs:
        if not r.get("op"):
            continue
        words = [r["action"][1]] if r["action"][0] == "constant" and r["action"][1] != r["op"] else [r["op"]]          # ONE declaration under the name of the act (archi :12726 (3)): where the record's constant action word differs from the registered name, the act's word stands and the registered name has none
        opt = set(n for n, src, w in r["names"] if src in ("declared", "read") and w == "optional")
        for w in words:
            d = out.setdefault(w, {"told": collections.OrderedDict(), "made": [], "regs": [], "listed": [], "optional": set()})
            d["regs"].append(r["op"])
            d["optional"] |= set(n for n in r["told"] if n in opt)
            for n in r["told"]:
                land = "object" if slot_has(r["object"], n) else ("target" if slot_has(r["target"], n) else TOLD_PAYLOAD_LANDING)
                if n in d["told"] and d["told"][n] != land and land in ("object", "target"):
                    d["told"][n] = land
                d["told"].setdefault(n, land)
            for n in r["made"]:
                if n not in d["made"]:
                    d["made"].append(n)
            d["listed"] += ["%s: %s" % (r["op"], u) for u in r["unread_names"] if u not in d["listed"]]
    for w, d in out.items():
        both = [n for n in d["made"] if n in d["told"]]
        if both:
            d["listed"].append("%s: told and made, laid as told: %s" % (w, ", ".join(both)))
            d["made"] = [n for n in d["made"] if n not in both]
    return out


def added_code_ops(rows, birth, added, resolve, cands, n, regs=None):
    """LF-1 STEP 3: the rows of the operations that the code registers, after the last row, in the plan of P6's rows (added["after"][n-1]): the birth of the operation where no row of the chain births it (its bare name), the birth of each input name that has none
    (param:<name>), and one declaration row for each name that the operation has no declaration row for: a TOLD name's with its landing, a MADE name's with the word MADE_LANDING. Every name is born once; a name that the chain already declares is not declared again. -> the listing [(operation, name, landing or made, why)]."""
    decls = code_op_declarations(regs)
    have = collections.defaultdict(set)
    for r in rows:
        if r.get("action") == DECLARE_INPUT and isinstance(r.get("object"), str):
            have[r["object"]].add(plain(r.get("target")))
    for op, names in added["declared"].items():
        have[op] |= set(names)
    at = added["after"][n - 1]
    listing = []
    linked = set()          # (operation, class) of the link rows that the chain's own rows hold already
    for r in rows:
        t = r.get("target")
        if r.get("action") == LINK and isinstance(r.get("object"), str) and isinstance(t, str) and t.startswith(CLASS_PREFIX):
            linked.add((r["object"], t))
    op_rule = {}
    for r in rows:
        if r.get("action") == DEFAULT_HOST_ACT and isinstance(r.get("object"), str):
            op_rule.setdefault(r["object"], plain(r.get("rule_cited")))
    strip = spelling_of()
    spelled = collections.defaultdict(list)
    for nm_ in birth:
        if isinstance(nm_, str):
            spelled[strip(nm_)].append(nm_)

    def input_thing(name):
        """the thing that an input name is: param:<name> where it is born; else the one thing that spells the name (word 24: one spelling, one thing); else param:<name>, to be born."""
        t = INPUT_PREFIX + name
        if birth.get(t) is not None:
            return t, False
        alts = spelled.get(name, [])
        if len(alts) == 1:
            return alts[0], False
        return t, True

    for word, d in decls.items():
        c = cands(word)
        if len(c) > 1:
            listing.append((word, "-", "unread", "the operation's word names more than one thing: %s" % " | ".join(c[:3])))
            continue
        if c:
            op = c[0]
        else:
            op = word          # under no kind prefix, as the law table's own births of the code's operations stand (step 2a): an op: name is an operation of the pack, and the views' alias rows (step 6) are made for those
            rule = CODE_OP_RULE
            at.append(("birth", CODE_OP_ACTOR, rule, op, None))
            birth[op] = n - 0.5
            listing.append((word, op, "born", "no row of the chain births this operation: born here, once"))
        actor_rule = (CODE_OP_ACTOR, op_rule.get(op, CODE_OP_RULE))          # the declaration cites the rule of the operation's own row, where the chain has one (the founding operations' rows stand before the cut)
        for name, land in list(d["told"].items()) + [(m, MADE_LANDING) for m in d["made"]]:
            t, fresh = input_thing(name)
            if t in have[op]:
                continue
            if fresh:
                at.append(("birth", actor_rule[0], None, t, "reference" if land in ("object", "target") else None))          # an input name's birth cites no rule, as every input name's birth in the chain's own rows (found-name)
                birth[t] = n - 0.5
                spelled[name].append(t)
            at.append(("declare", actor_rule[0], actor_rule[1], op, t, land))
            if name in d["optional"] and len(spelled.get("optional", ())) == 1 and len(spelled.get("yes", ())) == 1:          # the handler's own form: a name that the register call or a get leaves optional has the one row that the chain writes for an optional input (the detail optional-yes)
                at.append(("optional", actor_rule[0], actor_rule[1], op, t, spelled["optional"][0], spelled["yes"][0]))
            have[op].add(t)
            listing.append((word, t, land, "told" if land != MADE_LANDING else "made"))
        kc = CLASS_PREFIX + KIND_OF_OPERATION
        if (op, kc) not in linked and birth.get(kc) is not None:          # the kind link of each code operation, once (archi :12726 (4)): (operation, class:operation, NS), as the pack's operations carry it
            at.append(("link", CODE_OP_ACTOR, op_rule.get(op, CODE_OP_RULE), op, kc, NEST))
            linked.add((op, kc))
            listing.append((word, op, "kind link", "into " + kc))
        for u in d["listed"]:
            listing.append((word, "-", "unread", u))
    return listing


def make_added(spec):
    """P6: the row of one spec of added_names_plan."""
    if spec[0] == "birth":
        return added_birth(*spec[1:])
    if spec[0] == "link":          # LF-1: a link row of a thing into a class (the thing the object, the class the target, the word NS the one detail)
        _k, actor, rule, thing, cls, word = spec
        r = {"actor": actor, "action": LINK, "object": thing, "target": lf.Detailed(cls, word)}
        if rule is not None:
            r["rule_cited"] = rule
        return r
    if spec[0] == "optional":          # LF-1: the one row of an optional input: the declaration row restated with the detail <optional>-<yes>
        _k, actor, rule, op, thing, opt, yes = spec
        r = {"actor": actor, "action": LINK, "object": op, "target": PD(thing, [Ref(opt), DETAIL_JOIN, Ref(yes)])}
        if rule is not None:
            r["rule_cited"] = rule
        return r
    return added_declare(*spec[1:])


# ------------------------------------------------------------------------------------------------------------------------------------- AWIG-SW6E PART PL-1: THE PLACE OF EVERY THING
PLACE_LINKS = True                                   # PL-1 (archi :12776, :12779 [A1]): True, the lift of the pack's copy lays ONE nesting link beside the record of each thing that a record of the founding bears, into the space the ONE READING (place_reading) gives; False lays none, as before (revertable)
PLACE_LINK_TAG = "PLACE-LINK"                        # PL-1: the tag of a row of this part (no count of the other tags moves)
PLACE_PAYLOAD_KEY = "space"                          # PL-1: the pack's own key of the space a record states (src/awigos/kernel/authority.py space_of reads the same key)
INFO_SPACE_KIND = "info_space"                       # PL-1: the pack's own word of the mother space's kind (authority.py mother_space: the CREATE-INFO whose payload kind is this)
PLACE_ATTR_TARGET = "param:lies_in"                  # PL-1: the interim target of an operation's PLACE ROW (table_gen.PL1_ATTR, the parameter row of PART IV-B): its value is the word of the input that gives the founded thing its place
DEFAULT_ON_KEY = K_ON                                # PL-1: the key of a default's parameter row that names the input it is the default of


def mother_space(old_rows):
    """THE MOTHER SPACE, read as authority.py mother_space reads it: the object of the first CREATE-INFO record whose payload kind is info_space; None where the records hold none. Never typed."""
    for r in old_rows or ():
        p = r.get("payload")
        if r.get("action") == CREATE_INFO and isinstance(p, dict) and p.get("kind") == INFO_SPACE_KIND and isinstance(r.get("object"), str):
            return r["object"]
    return None


def place_reading(place, values, payload, mother):
    """THE ONE READING OF A PLACE, called by the lift (a founding record) and by the measure (an act); no second reading stands anywhere (archi's [A1], board :12779). ITS ORDER:
    (1) the value of the input that the operation's own place row names (place = (the input's word, its default or None)): the value that `values` holds for the word, else the input's default;
    (2) for a record with no such value, its payload's 'space';
    (3) else the mother space.
    -> the name of the space, or None where even the mother space is None. `values` is the act's inputs (the measure) or the record's payload (the lift); `payload` is the record's payload (the lift) or None (an act)."""
    if place is not None and values is not None:
        word, default = place
        v = values.get(word)
        if v is None or v == "":
            v = default
        if v is not None and v != "":
            return v
    if isinstance(payload, dict) and payload.get(PLACE_PAYLOAD_KEY) not in (None, ""):
        return payload[PLACE_PAYLOAD_KEY]
    return mother


def place_rows_of(rows):
    """{operation's bare name: (the input word its place row names, the default of that input or None)}, READ FROM THE INTERIM ROWS the lift holds (the parameter rows PART IV-B's table lines write: target param:lies_in, value the input's word; a default is the parameter row whose target is param:default and whose `on` names the input). No operation and no input is named here."""
    strip = spelling_of()
    out, dflt = {}, {}
    for r in rows:
        if r.get("action") != PARAMETER or not isinstance(r.get("object"), str):
            continue
        p = r.get("payload") if isinstance(r.get("payload"), dict) else {}
        if r.get("target") == PLACE_ATTR_TARGET and isinstance(p.get(K_VALUE), str):
            out[strip(r["object"])] = p[K_VALUE]
        elif r.get("target") == DEFAULT_TARGET and isinstance(p.get(DEFAULT_ON_KEY), str):
            dflt[(strip(r["object"]), p[DEFAULT_ON_KEY])] = p.get(K_VALUE)
    return dict((op, (w, dflt.get((op, INPUT_PREFIX + w)))) for op, w in out.items())


def place_plan_of(rows, origin, old_rows, birth):
    """PL-1: the place link of each thing that a record of the founding bears. A row is the RECORD's own row when it has an old row (origin): its thing is the row's object, WHATEVER ACT the translation lays the record as (AWIG-SW6E BUILD 4A-3, archi :13144: the old law states the place of EVERY record, authority.py space_of,
    so a rule that the translation lays as a draft lies in its space like any other thing the record births); a link row, a parameter row and an interim row bear no thing here.
    Each such thing, once, lies in the space THE ONE READING gives (place_reading, the record's payload as the values); the mother space itself lies in no space (two identical ends are no relationship: REL-LAW-TWO-ENDS).
    -> ([(row index, thing, space, how)] in the order of the rows, the mother space). Refused by name: a stated space that no row births (the space is no thing the founding holds); a thing that states itself as its own space."""
    if not old_rows:
        return [], None
    mother = mother_space(old_rows)
    places = place_rows_of(rows)
    strip = spelling_of()
    plan, seen = [], set()
    for i, r in enumerate(rows):
        o = origin[i]["old"]
        if o is None or not (1 <= o <= len(old_rows)):
            continue
        rec = old_rows[o - 1]
        thing = creating_object(r)
        if thing is None or not isinstance(thing, str) or thing in seen:
            continue
        if r.get("action") in (LINK, PARAMETER) or r.get("action") in INTERIM_ACTS:
            continue
        payload = rec.get("payload") if isinstance(rec.get("payload"), dict) else None
        op = strip(rec["action"]) if isinstance(rec.get("action"), str) else None
        space = place_reading(places.get(op), payload, payload, mother)
        seen.add(thing)
        if space is None or thing == space:
            if space is not None and thing == mother:
                continue          # the mother space: the root of the tree, in no space
            if space is None:
                continue          # a founding that holds no mother space lays no link (nothing to name)
            raise LiftRefused("place-is-the-thing", "the record of %s states itself as its own space" % mask(thing), [(i + 1, thing)])
        how = "the mother space" if space == mother else "the space the record states"          # a label for the listing; the reading is place_reading's alone
        plan.append((i, thing, space, how))
    for i, thing, space, _how in plan:
        if birth.get(space) is None:
            raise LiftRefused("place-not-a-thing", "the record of %s states the space %s, and no row of the founding bears that thing" % (mask(thing), mask(space)), [(i + 1, thing, space)])
    lies = dict((t, sp) for _i, t, sp, _h in plan)
    for _i, thing, _space, _how in plan:
        seen_, x = set(), thing
        while x in lies and x not in seen_:
            seen_.add(x)
            x = lies[x]
        if x in seen_:
            raise LiftRefused("place-cycle", "the spaces that the records state lead %s back to %s: no chain reaches the mother space" % (mask(thing), mask(x)), [(thing, x)])
    return plan, mother


class Lifted(object):
    """The result of the lift of one section."""

    def __init__(self):
        self.rows = []              # the lifted rows (details still holding names)
        self.meta = []              # per row: {"pre": index in the input or None, "tag": the kind of row, ...}
        self.pre_to_post = {}       # input index (0-based) -> position (1-based) of the row it became, or of the host it folded into
        self.books = collections.defaultdict(list)
        self.counts = collections.Counter()


def lift_rows(rows, origin, parts=(), old_rows=None, label="?", extra_born=(), declare_names=None, place_links=None):
    """THE LIFT of one section. rows: the translator's output rows in their final order (five columns and a payload); origin: origins_from_trail. -> Lifted.
    declare_names (AWIG-SW6E PART P6): None reads the constants (DECLARE_EVERY_NAME, DECLARE_LABELS, HELD_PART_NAMES); True or False says it.
    place_links (AWIG-SW6E PART PL-1): None follows declare_names (the rows of the chain's copy); True or False says it (the part's own tests say True beside declare_names False)."""
    parts = tuple(parts)
    used = set(r.get(c) for r in rows for c in COLUMNS if isinstance(r.get(c), str))
    clash = sorted(k for k, v in RESPELL.items() if k in used and v in used and k not in RESPELL_JOINS)
    if clash:
        raise LiftRefused("respell-collision", "the respelling of %s would join two names" % ", ".join(clash), clash)
    rows, n_respelled = respell_rows(rows)
    n = len(rows)
    res = Lifted()
    res.counts["column values respelled (a space in a name)"] = n_respelled
    byobj, inst = collections.defaultdict(list), collections.defaultdict(list)
    objs = [r.get("object") if isinstance(r.get("object"), str) else None for r in rows]
    birth = BR.first_births(objs, extra=extra_born)           # the one module's births; a name the caller says is born elsewhere sits at -1 (a labelled WHAT-IF of a section that does not carry the names part)
    birth_action = BR.first_acts(objs, [r["action"] for r in rows], skip=(LINK,))
    if declare_names is None:
        declare_names = DECLARE_EVERY_NAME and label in DECLARE_LABELS and not any(len(pt) > 2 and pt[2] in HELD_PART_NAMES for pt in parts)
    copy_rows = CHECK_WORD_ROWS and bool(declare_names)          # LF-1 STEP 1: the rows of the COPY (the lift of the pack by the driver), under the gate of PART P6's rows; the held world's candidate and the measure's lift of one recorded act are not the copy and take none
    added = added_names_plan(rows, old_rows, birth, "stamped") if declare_names else None          # AWIG-SW6E PART P6: the births of the stamped names stand in `birth` before the parameter rows are planned, so the stamp rows resolve to them
    for i, r in enumerate(rows):
        if objs[i] is not None:
            byobj[objs[i]].append(i)
        p = r.get("payload")
        if isinstance(p, dict) and K_INSTANCE in p:
            inst[p[K_INSTANCE]].append(i)
    cands = prefix_candidates(birth)

    def resolve(name):
        c = cands(name)
        return c[0] if len(c) == 1 else None

    # ---- AWIG-SW6E PART PL-1 (archi :12776, :12779 [A1]): the place link of each thing that a record of the founding bears, laid beside its record by the ONE reading of a place (place_reading); the copy's own lift only (the gate of P6's rows), and only where the records are known
    place_at = collections.defaultdict(list)          # the index of the row after which a link is written -> [(thing, space, how, row of its record)]
    if PLACE_LINKS and (declare_names if place_links is None else place_links) and old_rows is not None:
        plan_p, _mother = place_plan_of(rows, origin, old_rows, birth)
        for i_, thing_, space_, how_ in plan_p:
            at_ = max(i_, birth[space_])          # a link stands after the later of the two births (a thing born before its space is placed once the space stands: no use before a birth)
            while at_ + 1 < n and plain(rows[at_ + 1].get("object")) == thing_:          # PL-1M: and after the rows that follow its record and name it (its own links: a reader of a thing's FIRST nesting link as its viewer, declared_in_record.view_plan, reads the thing's own link and never the place link)
                at_ += 1
            place_at[at_].append((thing_, space_, how_, i_))
    work = [copy.deepcopy(r) for r in rows]
    swapped = set()
    tag = ["PACK" if origin[i]["old"] is not None else "INSERT" for i in range(n)]
    # ---- links: the word, the direction
    for i, r in enumerate(work):
        if r["action"] != LINK or not isinstance(r.get("payload"), dict):
            continue
        p = r["payload"]
        if K_ORDER in p:
            word = p.pop(K_ORDER)
            r["target"] = lf.Detailed(plain(r["target"]), word)
            res.books["order"].append((i, origin[i]["line"], word))
            tag[i] = "LINK"
        elif K_GEOMETRY in p:
            old_word = p.pop(K_GEOMETRY)
            part, line = part_of(origin[i]["line"], parts), origin[i]["line"]
            word, swap, why = link_decision(part, line, work, i, birth_action)
            if word is None:
                word, swap = old_word, False
                res.books["links-no-rule"].append((i, line, old_word, why))
            if swap:
                r["object"], r["target"] = r["target"], r["object"]
                if isinstance(r["object"], str) and resolve(r["object"]):
                    r["object"] = resolve(r["object"])          # the member is written under the name its birth row carries (a bare spelling would collide with it in the object column)
                swapped.add(i)
                res.books["swapped"].append((i, line, why))
            r["target"] = lf.Detailed(plain(r["target"]), word)
            res.books["link-words"].append((i, line, old_word, word, swap, why))
            tag[i] = "LINK"
        if K_SIDE in p:
            side = p.get(K_SIDE)
            if side in SIDE_WORDS:
                p.pop(K_SIDE)
                r["object"] = lf.Detailed(plain(r["object"]), side)          # the side is the one attached detail on the OBJECT field, beside the geometry word on the target (:8548 (3))
                res.books["side"].append((i, origin[i]["line"], side))
                tag[i] = "LINK"
            else:
                res.books["side-unknown"].append((i, origin[i]["line"], side))
        if not p:
            r.pop("payload", None)
    # ---- the interim acts, the hash, the refusal word
    for i, r in enumerate(work):
        a = r["action"]
        p = r.get("payload") if isinstance(r.get("payload"), dict) else None
        if a == FOUND_NAME:
            r["action"] = CREATE_INFO
            tag[i] = "NAME"
        elif a == FOUND_BLOB:
            r["action"] = CREATE_INFO
            tag[i] = "BLOB"
            content = p.get(K_CONTENT) if p else None
            if not isinstance(content, str):
                res.books["held-blob"].append((i, "a blob row with no text content"))
            else:
                d = HASH_PREFIX + sha256_text(content)
                nm = plain(r["object"])
                r["object"] = lf.Detailed(nm, d)
                res.books["blob-hash"].append((i, nm, d, nm == "blob:" + d[len(HASH_PREFIX):len(HASH_PREFIX) + 12]))
        elif a == DECLARE_INPUT:
            r["action"] = LINK
            tag[i] = "DECLARE-INPUT"
            if p and K_LANDS in p:
                land = p.pop(K_LANDS).replace("_", LANDING_UNDERSCORE)
                r["target"] = lf.Detailed(plain(r["target"]), land)
                res.books["landing"].append((i, land))
                if not p:
                    r.pop("payload", None)
        elif a == DECLARE_CHECK:
            r["action"] = LINK
            tag[i] = "DECLARE-CHECK"
        p = r.get("payload") if isinstance(r.get("payload"), dict) else None
        if p is not None and K_HASH in p and r["action"] in ("dual-audit-record", "dual-audit-b-record", CONTAINER_ACTION):
            h = p.pop(K_HASH)
            f = "object" if r.get("object") is not None else "action"
            r[f] = lf.Detailed(plain(r[f]), h)
            res.books["hash"].append((i, f, h))
            if not p:
                r.pop("payload", None)
        if p is not None and K_REFUSED in p and r["action"] not in INTERIM_ACTS:
            word = p.pop(K_REFUSED)
            r["action"] = lf.Kind(word, plain(r["action"]))
            res.books["refused"].append((i, word))
            if not p:
                r.pop("payload", None)
    # ---- the parameter rows: the host and the field of each, then fold, second row or held
    plan = {}
    link_target = {}            # AWIG-BL1: input row of a closer's explanation link -> the closer's label, the target of its second row
    default_births = {}         # AWIG-BL1 part 2: input row of a default -> the names its second row needs born before it, (name, payload)
    started = set()
    check_pending = {}          # AWIG-SW6E PART LF-1 STEP 1: check parameter row -> (host, field, how) of a row HELD for its value (a word with no birth row, or a name born later), planned again after every other row is planned
    defer_at = {}               # LF-1 STEP 1: second row -> the index of the input row after which it is written (the last birth that its value names)
    taken = set(i for i in range(n) if n_details(work[i]))      # a host that already carries a detail takes none (one detail to a row)
    for i, r in enumerate(rows):
        if r["action"] != PARAMETER:
            continue
        p = r.get("payload") or {}
        tgt = r.get("target")
        if tgt == TIME_SOURCE:
            plan[i] = ("held", None, None, None, "a time source qualifies a time and a time field carries no detail")
            continue
        if any(t in str(tgt) for t in HELD_TARGET_PARTS):
            plan[i] = ("held", None, None, None, "V1's untold dimension (constant 10)")
            continue
        host, field, how = classify_param_host(rows, i, byobj, inst)
        if DEFAULT_ROWS and tgt == DEFAULT_TARGET and K_ON in p:
            # AWIG-BL1 part 2, AWIG-PD1 part 1: every default of an input is a second row of the operation's definition row, in the one form; no default takes the plain fold or second-row path below
            dp = default_row_plan(rows, i, byobj, birth, resolve)
            if dp[0] == "held":
                plan[i] = ("held", None, None, None, dp[1])
                continue
            _k, dhost, dfield, ddet, dhow, dneed = dp
            other_second = host_is_other_thing(rows[i], rows[dhost], dhow)
            if other_second:
                plan[i] = ("held", None, None, None, "its host is a row of another thing: the detail belongs to (%s), the row is of (%s)" % (show_thing(other_second[0]), show_thing(other_second[1])))
                res.books["held-other-thing"].append((i, dhost, str(tgt), p.get(K_VALUE), other_second[0], other_second[1], dhow))
                continue
            plan[i] = ("second", dhost, dfield, ddet, dhow)
            link_target[i] = DEFAULT_FIELD
            default_births[i] = dneed
            for nm, _pay in dneed:
                birth[nm] = i
            continue
        link_to = None
        if host is None and NAME_ROW_LINKS and K_ON in p:          # AWIG-BL1: the link of a closer's explanation: its host is the declaration its name row was written on
            j = name_row_of(rows, i, byobj)
            nr = plan.get(j) if j is not None else None
            if nr is not None and nr[0] in ("fold", "second") and nr[2] == "object":
                host, field, how, link_to = nr[1], nr[2], "on a name row (input row %d)" % (j + 1), p[K_ON]
        if host is None:
            plan[i] = ("held", None, None, None, how)
            continue
        if host in swapped:
            if K_FIELD in p and field in ("object", "target"):
                field = "target" if field == "object" else "object"          # a field told before the swap: the detail follows the member
            elif field == "target":
                field = "object"
        own_in = own_input_of_value(rows, i, byobj, resolve, added)
        pieces, refs, held = ([Ref(own_in)], [own_in], None) if own_in else value_pieces(p.get(K_VALUE), resolve)
        pname = resolve(tgt) if isinstance(tgt, str) else None
        if held is None and pname is None:
            held = "the parameter's name has no birth row"
        hostval = work[host].get(field)
        if held is None and (hostval is None or plain_name(hostval) is None):
            held = "the host row has no value in its %s" % field
        if held:
            plan[i] = ("held", None, None, None, held)
            if copy_rows and held == WORD_NO_BIRTH and isinstance(tgt, str) and (tgt.startswith(CHECK_KEY_PREFIX) or tgt in RULED_PARAMS):
                check_pending[i] = (host, field, how)          # LF-1 STEP 1: planned again below, once the births of the other rows stand
            continue
        det = [Ref(pname), DETAIL_JOIN] + pieces
        all_refs = refs + [pname]
        late = [x for x in all_refs if birth.get(x) is None or birth[x] >= i]
        if late:
            plan[i] = ("held", None, None, None, "the value names %s, born at or after this row (a forward id cannot be written)" % ", ".join(late[:2]))
            if copy_rows and isinstance(tgt, str) and tgt.startswith(CHECK_KEY_PREFIX) and all(birth.get(x) is not None for x in late):
                check_pending[i] = (host, field, how)          # LF-1 STEP 1: a name born later is no reason to lose the key: the row is written after that birth
            continue
        restating = tgt in OWN_INPUT_VALUE_TARGETS or tgt in STAMP_TARGETS          # AWIG-SW6E-P6: a stamp_actor row is a second row as a mints row is, so no row that stood keeps less than it held; AWIG-SW6E-PIV-A: a mints or mints_from row is ALWAYS a second row (the form of the two rows that stood) and never takes the host's detail: the operation's own row keeps the detail it has (the fixed compare)
        if link_to is None and not restating and host not in taken and host not in started and all(birth[x] < host for x in all_refs):
            # AWIG-LF4: a fold never moves a detail onto the row of ANOTHER THING. The birth map says the names are born before the host, which makes the fold lawful by the lift's own test, but that test
            # says nothing of whose row the host is; a host that is a row of another thing than the parameter's own stops the lift by name (the detail, the two things, the lines), and is never left to
            # the first birth of a name to decide.
            other = host_is_other_thing(rows[i], rows[host], how)
            if other:
                raise LiftRefused("fold-onto-another-thing", "the detail %s = %s of input row %d (%s) would fold onto input row %d (%s), a row of another thing: the detail belongs to (%s), the row is of (%s)" % (
                    mask(str(tgt)), show(p.get(K_VALUE)), i + 1, show_origin(origin[i]), host + 1, show_origin(origin[host]), show_thing(other[0]), show_thing(other[1])),
                    [(i + 1, show_origin(origin[i]), host + 1, show_origin(origin[host]), str(tgt), p.get(K_VALUE), other[0], other[1])])
            taken.add(host)
            plan[i] = ("fold", host, field, det, how)
        else:
            # AWIG-LF5 (mtr's ruling on LF4's builder's raise, revertable by archi): a second row copies EVERY column of its host row (actor, action, object, rule) and puts the detail on one field, so a second row
            # whose host is a row of ANOTHER THING states, on an act that thing never stated, a detail that thing never stated, and the parameter's own act (who bound it, under which rule) is gone. Such a
            # parameter is HELD whole as its input row (actor, rule, target and payload kept), as a parameter with no host is, and is listed by name in books["held-other-thing"]. A host that is the same thing
            # is a second row as before. The host is still counted as started: the order in which the later values of the host fold or restate does not move.
            other_second = host_is_other_thing(rows[i], rows[host], how)
            if other_second:
                plan[i] = ("held", None, None, None, "its host is a row of another thing: the detail belongs to (%s), the row is of (%s)" % (show_thing(other_second[0]), show_thing(other_second[1])))
                res.books["held-other-thing"].append((i, host, str(tgt), p.get(K_VALUE), other_second[0], other_second[1], how))
            else:
                plan[i] = ("second", host, field, det, how)
                if link_to is not None:
                    link_target[i] = link_to
        if not restating:
            started.add(host)           # only the FIRST value of a host (in the interim rows' order) may take the detail; the rest are second rows in that order (constant 2)
    if added is not None:
        added_names_plan(rows, old_rows, birth, "declared", added)          # AWIG-SW6E PART P6: the declarations, after the default rows have made their births
    if check_pending:
        plan_check_rows(rows, work, check_pending, plan, birth, resolve, default_births, defer_at, res)          # AWIG-SW6E PART LF-1 STEP 1: the held check parameter rows, once every other birth stands
    if added is not None and CODE_OP_ROWS and n:
        res.books["code-op-listing"].extend(added_code_ops(rows, birth, added, resolve, prefix_candidates(birth), n))          # AWIG-SW6E PART LF-1 STEP 3: the declarations of the operations that the code registers, after every other birth (a name that a thing already spells is that thing)
    # ---- the kind of a CREATE-INFO row (constant 7)
    kind_of = {}
    if KINDS_FOR_CREATE_INFO and old_rows is not None:
        for i, r in enumerate(rows):
            o = origin[i]["old"]
            if r["action"] == CREATE_INFO and o is not None and 1 <= o <= len(old_rows):
                op = old_rows[o - 1].get("payload")
                if isinstance(op, dict) and isinstance(op.get("kind"), str) and K_TYPE not in (r.get("payload") or {}):
                    kind_of[i] = op["kind"]
    # ---- AWIG-LF2: each blob is BORN ONCE. A found-blob row that is the SAME ROW as the birth of its name and text that stands first (every column and the whole payload equal) is a second birth
    # of equal content: design/79 section 7 (atomic-write-once) tells it "already there" and nothing else moves. It makes no line, it is listed in books["already-there"] with the input row of the birth that
    # stands, and every row that names the blob keeps naming it (the name's id is the position of its first birth, which stands). A second write that differs in any column or in the payload may carry a fact of
    # its own: it is KEPT, as before, and listed in books["second-birth-kept"].
    blob_key = [(r["object"], r["payload"][K_CONTENT]) if (r["action"] == FOUND_BLOB and isinstance(r.get("object"), str) and isinstance(r.get("payload"), dict)
                                                          and isinstance(r["payload"].get(K_CONTENT), str)) else None for r in rows]
    stood, already = BR.first_births(blob_key), {}          # a blob row of one name and one text: the first stands
    for i, r in enumerate(rows):
        if blob_key[i] is None:
            continue
        s, bp = stood[blob_key[i]], r["payload"]
        if s == i:
            continue
        if r == rows[s]:
            already[i] = s
            res.books["already-there"].append((i, origin[i]["line"], plain(r["object"]), HASH_PREFIX + sha256_text(bp[K_CONTENT]), s, origin[s]["line"]))
        else:
            res.books["second-birth-kept"].append((i, origin[i]["line"], plain(r["object"]), s, origin[s]["line"]))
    if already:
        res.counts["second births of equal content told already there"] = len(already)
    # ---- emission
    out_rows, out_meta = [], []

    def emit(row, pre, tg, extra=None):
        out_rows.append(row)
        m = {"pre": pre, "tag": tg}
        if extra:
            m.update(extra)
        out_meta.append(m)
        return len(out_rows)

    def flush_added(k):
        """AWIG-SW6E PART P6: the declaration rows that stand after input row k, written before the next row (a row of no input row: its pre is None)."""
        for spec in (added["after"].get(k, ()) if added is not None else ()):
            if spec[0] == "birth":          # LF-1 STEP 3: a birth that stands in the block after the last row (an operation that the code registers, an input name)
                emit(make_added(spec), None, "NAME", {ADDED_KEY: True})
                res.books["added-birth"].append((spec[3], spec[4]))
                continue
            emit(make_added(spec), None, ADDED_DECLARE_TAG, {ADDED_KEY: True})
            res.books["added-declare"].append((spec[3], spec[4], spec[5]))

    def emit_second(i, pl):
        _k, host, field, det, how = pl
        for nm, pay in default_births.get(i, ()):
            b = {"actor": plain(work[host]["actor"]), "action": CREATE_INFO, "object": nm}
            if work[host].get("rule_cited") is not None:
                b["rule_cited"] = plain(work[host]["rule_cited"])
            if pay:
                b["payload"] = dict(pay)
            emit(b, i, "NAME", {"born_for": i})
        row = {}
        for c in COLUMNS:
            v = work[host].get(c)
            if v is not None:
                row[c] = v if isinstance(v, lf.Kind) else plain(v)
        row[field] = PD(plain(row[field]), det)
        if i in link_target:
            row["target"] = link_target[i]
        row[SECOND_MARK] = True
        res.pre_to_post[i] = emit(row, i, "SECOND", {"host": host, "field": field, "how": how})
        res.books["second"].append((i, host, field, how))

    deferred = collections.defaultdict(list)          # LF-1 STEP 1: input row index -> the second rows written after it (a value that names a thing born at a later row)
    for i, k in defer_at.items():
        deferred[k].append(i)

    def flush_deferred(k):
        for i in sorted(deferred.get(k, ())):
            emit_second(i, plan[i])
            res.books["check-row-deferred"].append((i, k))

    new_label = set()
    place_pend = []          # PL-1M: the place links that stand after a row not yet emitted; a row the emission skips (folded, second, already laid) carries its links to the next row that is emitted
    stands = set()          # AWIG-SW6E BUILD 4A-3 (a): the (thing, space) ends of each nesting link row the copy already holds (a rule's scope link into the space it governs): a thing that such a row places in the space its record gives is placed ONCE, by that row
    for r_ in work:
        t_ = r_.get("target")
        if r_.get("action") == LINK and isinstance(t_, lf.Detailed) and t_.extra == NEST and r_.get("object") is not None:
            stands.add((plain_name(r_["object"]), plain_name(t_.value)))

    def flush_places():
        for thing_, space_, how_, rec_i in place_pend:          # PL-1: the place link, beside the record's row (or after the row that births its space)
            if (thing_, space_) in stands:
                res.books["place-link-stands"].append((thing_, space_, rec_i))          # laid once: a recorded row already holds this very link
                continue
            pr = {"actor": rows[rec_i]["actor"], "action": LINK, "object": thing_, "target": lf.Detailed(space_, NEST)}
            if rows[rec_i].get("rule_cited") is not None:
                pr["rule_cited"] = rows[rec_i]["rule_cited"]
            emit(pr, None, PLACE_LINK_TAG, {"host": rec_i})
            res.books["place-links"].append((thing_, space_, how_, rec_i))
        del place_pend[:]
    for i, r in enumerate(work):
        place_pend.extend(place_at.pop(i, ()))
        if added is not None:
            if i > 0:
                flush_added(i - 1)
        if i > 0:
            flush_deferred(i - 1)
        if added is not None:
            for spec in added["before"].get(i, ()):
                emit(make_added(spec), None, "NAME", {ADDED_KEY: True})
                res.books["added-birth"].append((spec[3], spec[4]))
        if i in already:
            continue
        pl = plan.get(i)
        if pl and pl[0] == "fold":
            continue
        if pl and pl[0] == "second":
            if i in defer_at:
                continue
            emit_second(i, pl)
            continue
        tg = tag[i]
        if pl and pl[0] == "held":
            tg = "HELD-PARAM"
            res.books["held-param"].append((i, pl[4]))
        if "payload" in r and not r["payload"]:
            r.pop("payload")
        res.pre_to_post[i] = emit(r, i, tg)
        if i in kind_of:
            label = kind_of[i]
            if label not in birth and label not in new_label:
                new_label.add(label)
                b = {"actor": r["actor"], "action": CREATE_INFO, "object": label}
                if r.get("rule_cited") is not None:
                    b["rule_cited"] = r["rule_cited"]
                emit(b, None, "KIND-LABEL")
                res.books["kind-labels"].append((label, i))
            lk = {"actor": r["actor"], "action": LINK, "object": plain(r["object"]), "target": lf.Detailed(label, NEST)}
            if r.get("rule_cited") is not None:
                lk["rule_cited"] = r["rule_cited"]
            emit(lk, None, "KIND-LINK", {"host": i})
            res.books["kind-links"].append((i, label))
        flush_places()
    flush_places()
    if place_at:
        raise LiftRefused("place-link-not-laid", "a place link stands after a row that the emission never reached", [(t, sp) for v in place_at.values() for t, sp, _h, _r in v])
    if added is not None and n:
        flush_added(n - 1)
    if n:
        for k_ in sorted(k for k in deferred if k >= n - 1):          # a row that names a thing born in the block after the last row stands after that block
            flush_deferred(k_)
    if added is not None and n:
        res.counts["declaration rows added (P6)"] = len(res.books["added-declare"])
        res.counts["birth rows added (P6)"] = len(res.books["added-birth"])
        res.books["added-listing"].extend(added["listing"])
    for i, s in sorted(already.items()):
        res.pre_to_post[i] = res.pre_to_post[s]                      # a pointer to the second birth reads the line of the birth that stands
    pre_pos = dict((m["pre"], k) for k, m in enumerate(out_meta) if m["pre"] is not None)
    for i, pl in sorted(plan.items()):
        if pl[0] != "fold":
            continue
        _k, host, field, det, how = pl
        k = pre_pos[host]
        out_rows[k][field] = PD(plain(out_rows[k][field]), det)
        res.pre_to_post[i] = k + 1
        res.books["fold"].append((i, host, field, how))
    for i, pl in plan.items():
        res.counts["parameter rows " + pl[0]] += 1
    res.rows, res.meta = out_rows, out_meta
    return res


# ------------------------------------------------------------------------------------------------------------------------------------- the names table, built LAST over the lifted rows
def ref_id(name, table):
    c = table._candidates(name)
    if len(c) != 1:
        raise LiftRefused("detail-name", "the name %r in a detail resolves under %d births" % (name, len(c)))
    return table.id_of(c[0])


def creating_object(row):
    """The name a row is the BIRTH ROW of, or None: the row's object without its detail, except that a restating row (a second row, marked) births nothing, and a membership link (the nested word on its target) births nothing: its object is a member that
    exists on its own and may be created by a later row (the swapped links of a pack's members name the operations the pack's rows list before they are created)."""
    o = row.get("object")
    if o is None or row.get(SECOND_MARK):
        return None
    if row.get("action") == LINK and isinstance(row.get("target"), lf.Detailed) and row["target"].extra == NEST:
        return None
    return plain_name(o)


def names_view(rows):
    """The rows as the names table reads them: the object plain, a membership link without its object."""
    out = []
    for r in rows:
        v = dict(r)
        if r.get("object") is not None:
            o = creating_object(r)
            v["object"] = o if o is not None else lf.Detailed(plain(r["object"]), "-")      # wrapped: a use of the name, not a birth of it
        out.append(v)
    return out


def build_names(rows, whatif=None):
    """The names table over the lifted rows: a name's id is z. and the base62 position of the FIRST row that is its birth row (S5's rule, line_form.names_to_ids, over names_view). -> (table, unborn names
    in order of use). whatif: the caller's labelled positions for names no row births ({name: position}); the table built from rows is never altered by this tool."""
    try:
        table = lf.names_to_ids(names_view(rows))
    except lf.LineFormRefused as e:
        raise LiftRefused(e.name, e.reason, e.listing)
    unborn = []
    for c, nm, k in table.unborn:
        if nm not in unborn:
            unborn.append(nm)
    if whatif:
        table = table.supplemented(whatif)
    return table, unborn


def whatif_after(rows, names):
    """A labelled WHAT-IF: the unborn names placed in order of use at the positions after the last row (a test input of the caller, never a birth this tool chose)."""
    return dict((nm, len(rows) + 1 + j) for j, nm in enumerate(names))


def finalize(rows, table):
    """The rows with every detail turned into its text (a name in a detail becomes its id)."""
    out = []
    for r in rows:
        r = dict(r)
        r.pop(SECOND_MARK, None)
        for f in FIELDS:
            v = r.get(f)
            if isinstance(v, PD):
                text = "".join(x if isinstance(x, str) else ref_id(x.name, table) for x in v.extra)
                r[f] = lf.Detailed(v.value, text)
        out.append(r)
    return out


def check_held_rows(world_rows):
    """The held rows' times as the form can write them. Refused by name (listing every offender): held-time-missing, a row whose time is absent, empty or not a text; held-time-not-exact, a row
    whose time the codec refuses or does not give back to the old text exactly. A time is never repaired, rounded or defaulted."""
    missing, inexact = [], []
    for n, w in enumerate(world_rows, 1):
        for key in HELD_TIME_KEYS:
            t = w.get(key) if isinstance(w, dict) else None
            if not isinstance(t, str) or not t:
                missing.append("held row %d %s: %r" % (n, key, t))
                continue
            try:
                back = time_codec.decode_iso(time_codec.encode_iso(t))
            except time_codec.TimeCodecRefused as e:
                inexact.append("held row %d %s %r: the codec refuses (%s)" % (n, key, t, e.name))
                continue
            if back != t:
                inexact.append("held row %d %s %r: the codec gives back %r" % (n, key, t, back))
    if missing:
        raise LiftRefused("held-time-missing", "%d held time(s) are absent; none is given one" % len(missing), missing)
    if inexact:
        raise LiftRefused("held-time-not-exact", "%d held time(s) the codec does not give back exactly; none is lifted by a form that loses it" % len(inexact), inexact)


def held_times(meta, origin, world_rows, require_all=False):
    """For each lifted line (meta: Lifted.meta, or a kept subset of it, in the order of the lines) the triple of its old held row's three times as that row reports them (record, submission,
    occurrence), or None for a line with no old held row. The link is the lift's own: meta['pre'] is the line's input row, origin[pre]['old'] its old position, counted in world_rows (1-based).
    Every held row is checked first (check_held_rows). require_all: refused by name (held-row-without-one-line, listing them) when a held row has no line or more than one. The lift's lines are
    not touched; the caller hands the result to encode_all."""
    check_held_rows(world_rows)
    out, seen = [], collections.Counter()
    for m in meta:
        pre = m.get("pre")
        old = origin[pre]["old"] if pre is not None else None
        if old is None:
            out.append(None)
            continue
        if not 1 <= old <= len(world_rows):
            raise LiftRefused("held-row-not-given", "a line comes from old row %d and %d held rows were given" % (old, len(world_rows)))
        seen[old] += 1
        out.append(tuple(world_rows[old - 1][k] for k in HELD_TIME_KEYS))
    if require_all:
        off = ["held row %d has %d line(s)" % (n, seen[n]) for n in range(1, len(world_rows) + 1) if seen[n] != 1]
        if off:
            raise LiftRefused("held-row-without-one-line", "%d held row(s) do not have exactly one line" % len(off), off)
    return out


_held_times = held_times                       # run_section's parameter of the same name hides the function inside it


def encode_all(rows, table, times=None, row_times=None):
    """-> (lines, failures). Every row is written as a line; a row the form refuses is listed with the refusal's name and its line is None (never repaired). row_times: None, or one triple per row
    (held_times), None for a row that keeps the stand-in."""
    times = times or (STAND_IN_TIME, STAND_IN_TIME, STAND_IN_TIME)
    if row_times is not None and len(row_times) != len(rows):
        raise LiftRefused("row-times-length", "%d rows and %d time triples" % (len(rows), len(row_times)))
    lines, bad = [], []
    for i, r in enumerate(rows, 1):
        try:
            lines.append(lf.encode_row(r, table, times if row_times is None or row_times[i - 1] is None else row_times[i - 1]))
        except lf.LineFormRefused as e:
            lines.append(None)
            bad.append((i, e.name, e.reason))
    return lines, bad


def decode_all(lines, table):
    out = []
    for ln in lines:
        out.append(None if ln is None else lf.decode_line(ln, table)[0])
    return out


# ------------------------------------------------------------------------------------------------------------------------------------- positions and pointers
def old_to_final(origin, lifted):
    """The composed position map: old position -> final position (after the lift), for every row that still stands."""
    m = {}
    for i, o in enumerate(origin):
        if o["old"] is not None and i in lifted.pre_to_post:
            m[o["old"]] = lifted.pre_to_post[i]
    return m


def pointer_fields(rows, names=("ref_seq",)):
    """Payload keys that hold a position, found by NAME: -> [(index, key, value)]."""
    out = []
    for i, r in enumerate(rows):
        p = r.get("payload")
        if isinstance(p, dict):
            for k in names:
                if k in p and isinstance(p[k], int) and not isinstance(p[k], bool):
                    out.append((i, k, p[k]))
    return out


def remap_pointers(lifted, ptr_rows, mapping):
    """Rewrite each pointer (given as final-order input indices, key, old value) through the map old -> final position. -> the list of (final row position, key, old, new)."""
    done = []
    for i, k, old in ptr_rows:
        pos = lifted.pre_to_post[i]
        row = lifted.rows[pos - 1]
        if old not in mapping:
            raise LiftRefused("pointer-target-gone", "the pointer %s=%d of final row %d names a position no row stands at" % (k, old, pos))
        row["payload"][k] = mapping[old]
        done.append((pos, k, old, mapping[old]))
    return done


# ------------------------------------------------------------------------------------------------------------------------------------- the checks (each written apart from the lift: it reads rows and tables, never the lift's own books)
def oracle_base62(n):
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    s = ""
    while n:
        n, r = divmod(n, 62)
        s = alphabet[r] + s
    return s or "0"


def forward_uses(rows, table):
    """-> [(row position, column, canonical name, birth position)] for every use of a name in a column or inside a detail that is not strictly after the name's birth (a row's own object at its birth
    is no use). The name is the one the birth row carries, so a bare spelling and its prefixed form count as one thing."""
    out = []
    for i, r in enumerate(rows, 1):
        uses = [(c, n) for c, n in lf.row_names(r)]
        for f in FIELDS:
            v = r.get(f)
            if isinstance(v, PD):
                uses += [("detail", x.name) for x in v.extra if isinstance(x, Ref)]
        for c, n in uses:
            cs = table._candidates(n)
            if not cs:
                continue
            canon = min(cs, key=lambda x: table.births[x])
            b = table.births[canon]
            if b > i or (b == i and not (c == "object")):
                out.append((i, c, canon, b))
    return out


def forward_baseline(rows_in):
    """The input's own uses before a birth, by name: Counter. Taken on the translator's output (respelled, the interim acts unborn and so not counted) with the same rule as the check."""
    rows, _n = respell_rows(rows_in)
    try:
        table = lf.names_to_ids(names_view(rows))
    except lf.LineFormRefused as e:
        raise LiftRefused(e.name, e.reason, e.listing)
    return collections.Counter(n for _i, _c, n, _b in forward_uses(rows, table))


def check_names(rows, table, unborn, bootstrap=False, baseline_forward=None, strict_counts=True):
    """(i) NAMES. Every id is z. and the one-based position of the FIRST row whose object is the name; the ids are a bijection; the bootstrap is z.1 to z.7 (when the section carries the names part);
    unborn names are listed; the uses before a birth are exactly the set the input already had (the names part's declared exceptions and its known red). -> (ok, lines)."""
    ok, lines = True, []
    first = BR.first_births([o if isinstance(o, str) else None for o in map(creating_object, rows)], start=1)          # the one module's births, the position counted from 1
    wrong = [(n, p, first.get(n)) for n, p in table.births.items() if first.get(n) != p]
    ids = [table.id_of(n) for n in table.births]
    bad_ids = [(n, p) for n, p in table.births.items() if not any(table.id_of(n) == f + oracle_base62(p) for f in lf.ID_FAMILIES)]
    if wrong or len(set(ids)) != len(ids) or bad_ids:
        ok = False
    lines.append("%s  ids: %d names, %d distinct ids, %d not the first creating row, %d differ from an independent base62" % ("PASS" if not (wrong or bad_ids or len(set(ids)) != len(ids)) else "RED ", len(table.births), len(set(ids)), len(wrong), len(bad_ids)))
    if bootstrap:
        got = [table.names.get(p) for p in range(1, 8)]
        okb = got == list(BOOTSTRAP) and [table.id_of(n) for n in got] == ["z.%d" % p for p in range(1, 8)]
        ok = ok and okb
        lines.append("%s  bootstrap z.1 to z.7: %s" % ("PASS" if okb else "RED ", " ".join(str(g) for g in got)))
    lines.append("%s  unborn names (listed, none given a birth): %d %s" % ("INFO", len(unborn), ", ".join(mask(u) for u in unborn[:12])))
    fwd = forward_uses(rows, table)
    names_fwd = collections.Counter(n for _i, _c, n, _b in fwd)
    if baseline_forward is not None:
        extra = sorted(set(names_fwd) - set(baseline_forward))
        okf = not extra and (not strict_counts or all(names_fwd[n] <= baseline_forward[n] for n in names_fwd))
        ok = ok and okf
        lines.append("%s  uses before a birth: %d uses of %d names; the input had %d uses of %d names; new names used before birth: %d %s" % (
            "PASS" if okf else "RED ", len(fwd), len(names_fwd), sum(baseline_forward.values()), len(baseline_forward), len(extra), ", ".join(mask(x) for x in extra[:8])))
    else:
        lines.append("INFO  uses before a birth: %d uses of %d names" % (len(fwd), len(names_fwd)))
    return ok, lines


def check_lift(pre_rows, lifted):
    """(ii) LIFT. Every interim word of the input is lifted exactly once and none remains in a payload outside the held rows; no row carries more than one detail. The counts are taken from the INPUT rows
    and from the lifted rows, never from the lift's own books. -> (ok, lines)."""
    ok, lines = True, []
    rows_final = lifted.rows
    held = set(k for k, m in enumerate(lifted.meta) if m["tag"] == "HELD-PARAM")
    left = collections.Counter()
    for i, r in enumerate(rows_final):
        p = r.get("payload")
        if isinstance(p, dict) and i not in held:
            a = r["action"] if isinstance(r["action"], str) else r["action"].value
            for k in LIFTED_KEYS:
                if k in p and interim_here(a, k):
                    left[(a, k)] += 1
    lines.append("%s  interim keys left in a payload outside the held rows: %d %s" % ("PASS" if not left else "RED ", sum(left.values()), sorted(left.items())[:6]))
    ok = ok and not left
    two = [i + 1 for i, r in enumerate(rows_final) if n_details(r) > 1 and not side_row(r)]
    lines.append("%s  rows with two details (the side rows carry one on the object and one on the target, one detail to a field: %d): %d %s" % (
        "PASS" if not two else "RED ", sum(1 for r in rows_final if n_details(r) > 1 and side_row(r)), len(two), two[:6]))
    ok = ok and not two
    pre = collections.Counter()
    for r in pre_rows:
        p = r.get("payload") if isinstance(r.get("payload"), dict) else {}
        a = r["action"]
        for k in (K_GEOMETRY, K_ORDER, K_REFUSED, K_HASH, K_LANDS, K_SIDE):
            if k in p and interim_here(a, k):
                pre[k] += 1
        if a == FOUND_BLOB:
            pre["blob"] += 1
        if a == PARAMETER:
            pre["parameter"] += 1
    tags = collections.Counter(m["tag"] for m in lifted.meta)
    born_in, born_out = collections.Counter(), collections.Counter()           # (name, hash) of each blob birth in the input, and of each blob row in the lifted rows
    for r in pre_rows:
        bp = r.get("payload")
        if r["action"] == FOUND_BLOB and isinstance(r.get("object"), str) and isinstance(bp, dict) and isinstance(bp.get(K_CONTENT), str):
            born_in[(plain(r["object"]), HASH_PREFIX + sha256_text(bp[K_CONTENT]))] += 1
    for k, r in enumerate(rows_final):
        if lifted.meta[k]["tag"] == "BLOB" and isinstance(r.get("object"), lf.Detailed):
            born_out[(plain(r["object"]), str(r["object"].extra))] += 1
    already = sum(n - born_out[key] for key, n in born_in.items() if born_out[key] >= 1 and n > born_out[key])      # a second birth told "already there": its blob stands on a birth in the lifted rows
    words = sum(1 for k, r in enumerate(rows_final) if lifted.meta[k]["tag"] == "LINK" and isinstance(r.get("target"), lf.Detailed))
    kinds = tags.get("KIND-LINK", 0)
    blobs = sum(1 for k, r in enumerate(rows_final) if lifted.meta[k]["tag"] == "BLOB" and isinstance(r.get("object"), lf.Detailed) and str(r["object"].extra).startswith(HASH_PREFIX))
    lands = sum(1 for k, r in enumerate(rows_final) if lifted.meta[k]["tag"] == "DECLARE-INPUT" and type(r.get("target")) is lf.Detailed)
    audit = sum(1 for r in rows_final if type(r["action"]) is lf.Detailed and r["action"].value in ("dual-audit-record", "dual-audit-b-record"))
    sides = sum(1 for r in rows_final if side_row(r) and type(r["object"]) is lf.Detailed)
    hashes = sum(1 for r in rows_final if r["action"] == CONTAINER_ACTION and type(r.get("object")) is lf.Detailed) + audit
    refused = sum(1 for k, r in enumerate(rows_final) if isinstance(r["action"], lf.Kind) and lifted.meta[k]["tag"] != "SECOND")
    pdet = sum(1 for k, r in enumerate(rows_final) if lifted.meta[k]["tag"] != "SECOND" and any(isinstance(r.get(f), PD) for f in FIELDS))
    nsec = tags.get("SECOND", 0)
    nheld = tags.get("HELD-PARAM", 0)
    eq = [("geometry and order words written once each", pre[K_GEOMETRY] + pre[K_ORDER], words),
          ("blobs with their hash as the one detail", pre["blob"], blobs + already),
          ("landings of the inputs", pre[K_LANDS], lands),
          ("side words as the one detail on the object", pre[K_SIDE], sides),
          ("hashes as the row's detail", pre[K_HASH], hashes),
          ("refusal words joined to the action", pre[K_REFUSED], refused),
          ("parameter rows folded, restated or held", pre["parameter"], pdet + nsec + nheld)]
    for what, a, b in eq:
        good = a == b
        ok = ok and good
        lines.append("%s  %s: the input holds %d, the lifted rows hold %d" % ("PASS" if good else "RED ", what, a, b))
    return ok, lines


def check_swaps(pre_rows, lifted):
    """(constant 3) Every link the input wrote with a CONTAINER (a pack's or an attestation's object) as the object and a word for the members must stand in the lifted rows with the container as the
    TARGET and the member as the object, the nested word on the target; a link to a class label (the chain's class: prefix) is a membership of its object and is not counted (a kind link: the pack is the member of its kind).
    The containers are read from the input rows (a pack information thing, an attestation), never from the lift's own book. -> (ok, lines, failures)."""
    cont = set()
    for r in pre_rows:
        o = r.get("object")
        if isinstance(o, str) and ((r["action"] == CREATE_INFO and o.startswith(CONTAINER_PACK_PREFIX)) or r["action"] == CONTAINER_ACTION):
            cont.add(o)
    n, fails = 0, []
    for i, r in enumerate(pre_rows):
        if r["action"] != LINK or not isinstance(r.get("payload"), dict) or K_GEOMETRY not in r["payload"]:
            continue
        if r.get("object") in cont and i in lifted.pre_to_post and not str(r.get("target") or "").startswith(CLASS_PREFIX):
            n += 1
            post = lifted.rows[lifted.pre_to_post[i] - 1]
            t = post.get("target")
            good = isinstance(t, lf.Detailed) and plain_name(t) == r["object"] and plain_name(post.get("object")) != r["object"] and (t.extra == NEST)
            if not good:
                fails.append(i + 1)
    return (not fails), ["%s  %d links were written with a container as the object; each stands with the member as the object and the container as the target: %d do not %s" % ("PASS" if not fails else "RED ", n, len(fails), fails[:5])], fails


def check_round_trip(rows_final, lines, table, row_times=None):
    """(iv) ROUND TRIP. Every line decodes to the row it was written from, field for field, detail for detail, payload for payload. row_times (held_times): a line with a triple decodes to that
    triple. -> (ok, lines, failures)."""
    fails = []
    for i, (r, ln) in enumerate(zip(rows_final, lines), 1):
        if ln is None:
            fails.append((i, "not written"))
            continue
        try:
            back, times, chain = lf.decode_line(ln, table)
        except lf.LineFormRefused as e:
            fails.append((i, e.name))
            continue
        want = dict((k, v) for k, v in r.items() if v is not None)
        own = row_times[i - 1] if row_times is not None else None
        if back != want or chain is not None or (set(times) != set([STAND_IN_TIME]) if own is None else tuple(times) != tuple(own)):
            fails.append((i, "differs"))
    return (not fails), ["%s  %d lines decode to the rows they were written from; %d do not %s" % ("PASS" if not fails else "RED ", len(lines) - len(fails), len(fails), fails[:4])], fails


def check_pointers(lifted, origin, ptrs, old_rows=None):
    """(iii) POINTERS. ptrs: the pointers of the INPUT found by name ([(input index, key, old position)]). For each, the value WRITTEN in the lifted row names a final row that is the image of the old
    position (by the trail), and that row's action and object are the old row's unless a table line changed it (then both are printed). -> (ok, lines)."""
    ok, lines = True, []
    for i, key, old in ptrs:
        pos = lifted.pre_to_post.get(i)
        row = lifted.rows[pos - 1]
        written = (row.get("payload") or {}).get(key)
        good, note = False, ""
        if isinstance(written, int) and not isinstance(written, bool) and 1 <= written <= len(lifted.rows):
            m = lifted.meta[written - 1]
            orow = origin[m["pre"]] if m["pre"] is not None else None
            same = orow is not None and orow["old"] == old
            tgt = lifted.rows[written - 1]
            na = tgt["action"].value if isinstance(tgt["action"], lf.Kind) else plain(tgt["action"])
            no = plain_name(tgt.get("object")) if tgt.get("object") is not None else None
            oa = old_rows[old - 1].get("action") if old_rows is not None else None
            oo = old_rows[old - 1].get("object") if old_rows is not None else None
            kept = old_rows is None or (oa == na and oo == no) or bool(orow and orow["changed"])
            good = same and kept
            note = "the row at %d came from old position %s; old action %s object %s, new action %s object %s%s" % (
                written, orow["old"] if orow else None, oa, mask(str(oo)), mask(str(na)), mask(str(no)), "" if (oa == na and oo == no) else " (changed by lines %s)" % (orow["changed"] if orow else None))
        ok = ok and good
        lines.append("%s  final row %d %s: old %d, written %s; %s" % ("PASS" if good else "RED ", pos, key, old, written, note))
    if not ptrs:
        lines.append("INFO  no pointer found by name in this section")
    return ok, lines


def size_report(pre_rows, lines, tags, pack_bytes, old_rows=None):
    """The bytes of the new form against the JSON of the same translated rows (compact and indent 2) and against the pack, and the share each kind of row takes. Information only."""
    ok_lines = [(ln, t) for ln, t in zip(lines, tags) if ln is not None]
    total = sum(len(ln.encode("utf-8")) for ln, _t in ok_lines)
    time_bytes = 3 * (1 + time_codec.LEFT_WIDTH + time_codec.RIGHT_WIDTH)
    without_times = total - len(ok_lines) * time_bytes
    compact = sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in pre_rows)
    indent2 = sum(len(json.dumps(r, indent=2, ensure_ascii=False).encode("utf-8")) for r in pre_rows)
    by_tag = collections.OrderedDict()
    for ln, t in ok_lines:
        e = by_tag.setdefault(t, [0, 0, 0])
        b = len(ln.encode("utf-8"))
        h, tab, p = ln.rstrip("\n").partition("\t")
        e[0] += 1
        e[1] += b - time_bytes
        e[2] += len(p.encode("utf-8")) + (1 if tab else 0)
    rep = {"lines": len(ok_lines), "lines_bytes": total, "lines_bytes_without_times": without_times, "time_bytes": len(ok_lines) * time_bytes, "translated_rows": len(pre_rows),
           "json_compact_bytes": compact, "json_indent2_bytes": indent2, "pack_file_bytes": pack_bytes, "by_tag": by_tag,
           "payload_bytes": sum(v[2] for v in by_tag.values())}
    if old_rows is not None:
        rep["old_pack_rows"] = len(old_rows)
        rep["old_pack_rows_compact_bytes"] = sum(len(json.dumps(r, separators=(",", ":"), ensure_ascii=False).encode("utf-8")) for r in old_rows)
    return rep


def render_size_report(rep, label, note=None):
    out = ["SIZE REPORT, section %s (%s)" % (label, note or STAND_IN_NOTE)]
    out.append("  lines %d ; bytes %d ; without the stand-in times %d ; payload text %d (%.2f%% of the lines without times)" % (
        rep["lines"], rep["lines_bytes"], rep["lines_bytes_without_times"], rep["payload_bytes"], 100.0 * rep["payload_bytes"] / max(1, rep["lines_bytes_without_times"])))
    out.append("  the %d translated rows as compact JSON %d bytes (the new form without times is %.2f%% of it), as indent-2 JSON %d (%.2f%%)" % (
        rep["translated_rows"], rep["json_compact_bytes"], 100.0 * rep["lines_bytes_without_times"] / max(1, rep["json_compact_bytes"]), rep["json_indent2_bytes"],
        100.0 * rep["lines_bytes_without_times"] / max(1, rep["json_indent2_bytes"])))
    if "old_pack_rows" in rep:
        out.append("  the pack file %d bytes (%d rows, %d bytes as compact JSON); the new form without times is %.2f%% of the pack file" % (
            rep["pack_file_bytes"], rep["old_pack_rows"], rep["old_pack_rows_compact_bytes"], 100.0 * rep["lines_bytes_without_times"] / max(1, rep["pack_file_bytes"])))
    out.append("  the share each kind of row takes (rows, bytes without times, share of the bytes, payload bytes):")
    for t, (rows_n, b, pb) in sorted(rep["by_tag"].items(), key=lambda kv: -kv[1][1]):
        out.append("    %-12s %6d rows %10d bytes %6.2f%%  payload %9d" % (t, rows_n, b, 100.0 * b / max(1, rep["lines_bytes_without_times"]), pb))
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------------------------------------------- one section, whole
def unborn_names_of(rows_in):
    """The names a section's rows use that no row of the section births, the five interim acts left out (the lift consumes them): in order of first use."""
    rows, _n = respell_rows(rows_in)
    try:
        table = lf.names_to_ids(names_view(rows))
    except lf.LineFormRefused as e:
        raise LiftRefused(e.name, e.reason, e.listing)
    out = []
    for c, nm, k in table.unborn:
        if nm not in out and nm not in INTERIM_ACTS:
            out.append(nm)
    return out


def run_section(label, rows_in, trail, moves=None, old_rows=None, pack_bytes=0, parts=None, pointer_names=("ref_seq",), what_if=False, held_times=False, world_rows=None):
    """Lift one section and run its checks. rows_in: the translator output rows (the five columns and a payload; a record with an envelope is passed through to_six first by the caller).
    -> a dict with the lifted rows, the table, the lines, the books and the checks. The caller writes the files."""
    parts = SECTION_PARTS.get(label, ()) if parts is None else parts
    origin = origins_from_trail(trail, len(rows_in), moves)
    extra = unborn_names_of(rows_in) if what_if else ()
    lifted = lift_rows(rows_in, origin, parts, old_rows, label, extra_born=extra)
    rows = lifted.rows
    table, unborn = build_names(rows)
    for r in rows:                                     # a name used only inside a detail needs a birth too
        for f in FIELDS:
            v = r.get(f)
            if isinstance(v, PD):
                for x in v.extra:
                    if isinstance(x, Ref) and not table._candidates(x.name) and x.name not in unborn:
                        unborn.append(x.name)
    wf = whatif_after(rows, unborn) if unborn else None
    names_table = table.supplemented(wf) if wf else table
    ptrs = pointer_fields(rows_in, pointer_names)
    mapping = old_to_final(origin, lifted)
    done = remap_pointers(lifted, ptrs, mapping) if ptrs else []
    fin = finalize(rows, names_table)
    row_times = None
    if held_times:
        if world_rows is None:
            raise LiftRefused("held-rows-not-given", "the held times need the held rows as the world file holds them (the six-key view has no envelope)")
        row_times = _held_times(lifted.meta, origin, world_rows)
    lines, failures = encode_all(fin, names_table, row_times=row_times)
    return {"label": label, "row_times": row_times, "origin": origin, "lifted": lifted, "table": names_table, "table_raw": table, "unborn": unborn, "whatif": wf, "final": fin, "lines": lines, "failures": failures,
            "pointers": done, "mapping": mapping, "pointers_found": ptrs}


def render_lines(lines):
    return "".join(ln for ln in lines if ln is not None)


def render_names_tsv(table, unborn, whatif):
    out = ["name\tid\trow\tas_written\tlabel\n"]
    by_pos = {}
    for (col, pos), text in sorted(table.spellings.items()):
        by_pos.setdefault(pos, []).append("%s=%s" % (col, text))
    for name, pos in sorted(table.births.items(), key=lambda kv: kv[1]):
        out.append("%s\t%s\t%d\t%s\t%s\n" % (mask(name), table.id_of(name), pos, mask(";".join(by_pos.get(pos, []))), "WHATIF-UNBORN" if (whatif and name in whatif) else ""))
    return "".join(out)


def render_positions_tsv(res):
    out = ["final\toutput\told\tkind\tline\tchanged_by\n"]
    origin, lifted = res["origin"], res["lifted"]
    for k, m in enumerate(lifted.meta, 1):
        o = origin[m["pre"]] if m["pre"] is not None else None
        out.append("%d\t%s\t%s\t%s\t%s\t%s\n" % (k, o["out"] if o else "-", (o["old"] if o and o["old"] is not None else "-"), m["tag"], (o["line"] if o and o["line"] else "-"),
                                                  ",".join(o["changed"]) if o and o["changed"] else "-"))
    return "".join(out)


def render_listings(res, old_rows=None):
    """The listings of one section as {file name: text}: the held rows, the swapped links named from the trail, the folded and restated parameters, the pointers, the links by the line that wrote them."""
    lifted, origin = res["lifted"], res["origin"]
    out = {}
    h = ["held parameter rows (kept as interim rows, listed): the final position, the row, the reason"]
    for i, why in lifted.books["held-param"]:
        k = lifted.pre_to_post[i]
        r = lifted.rows[k - 1]
        h.append("%d\t%s\t%s" % (k, show({c: r.get(c) for c in COLUMNS if r.get(c) is not None} | {"payload": r.get("payload")}), mask(why)))
    out["HELD.tsv"] = "\n".join(h) + "\n"
    sw = ["swapped links, named from the trail: final position, the line that wrote the row, the reason"]
    for i, line, why in lifted.books["swapped"]:
        sw.append("%d\t%s\t%s" % (lifted.pre_to_post[i], line, why))
    out["SWAPPED.tsv"] = "\n".join(sw) + "\n"
    lk = ["every link row by the line that wrote it: line, part, final position, the old word, the word written, the member end (before the lift and after it; - where the word is not nesting), why"]
    for i, line, old_w, new_w, swap, why in sorted(lifted.books["link-words"], key=lambda t: (_line_key(t[1] or "R0"), t[0])):
        lk.append("%s\t%s\t%d\t%s\t%s\t%s\t%s" % (line, part_of(line, SECTION_PARTS.get(res["label"], ())), lifted.pre_to_post[i], old_w, new_w,
                                                        ("target before, object after" if swap else "object") if new_w == NEST else "-", mask(why)))
    for i, line, word in lifted.books["order"]:
        lk.append("%s\t%s\t%d\t%s\t%s\t%s\t%s" % (line, part_of(line, SECTION_PARTS.get(res["label"], ())), lifted.pre_to_post[i], "order", word, "object", "the order word of a condition-to-outcome link"))
    out["LINKS.tsv"] = "\n".join(lk) + "\n"
    pf = ["parameter rows folded onto a host's field (fold) or restated as a second row (second): final position, kind, how the host was found, the field"]
    for i, host, field, how in lifted.books["fold"]:
        pf.append("%d\tfold\t%s\t%s" % (lifted.pre_to_post[i], mask(how), field))
    for i, host, field, how in lifted.books["second"]:
        pf.append("%d\tsecond\t%s\t%s" % (lifted.pre_to_post[i], mask(how), field))
    out["PARAMS.tsv"] = "\n".join(pf) + "\n"
    sd = ["side words lifted to the one detail on the object: final position, the line that wrote the row, the part, the side"]
    for i, line, side in lifted.books["side"]:
        sd.append("%d\t%s\t%s\t%s" % (lifted.pre_to_post[i], line, part_of(line, SECTION_PARTS.get(res["label"], ())), side))
    out["SIDES.tsv"] = "\n".join(sd) + "\n"
    pt = ["pointers re-mapped: final position of the row, key, old position, new position"]
    for pos, key, old, new in res["pointers"]:
        pt.append("%d\t%s\t%d\t%d" % (pos, key, old, new))
    out["POINTERS.tsv"] = "\n".join(pt) + "\n"
    return out


def section_checks(res, rows_in, strict_forward=True, bootstrap=False, held_old=None):
    """The checks (i) to (iv) of one lifted section, each written apart from the lift. -> [(name, ok, [lines])]."""
    lifted = res["lifted"]
    base = forward_baseline(rows_in)
    out = []
    ok, ln = check_names(lifted.rows, res["table_raw"], res["unborn"], bootstrap, base, strict_forward)
    out.append(("(i) NAMES: ids are z. and the position of the first creating row, no new use before a birth", ok, ln))
    ok, ln = check_lift(rows_in, lifted)
    out.append(("(ii) LIFT: every interim word lifted exactly once, none left, no row with two details", ok, ln))
    ok, ln, _f = check_swaps(rows_in, lifted)
    out.append(("(ii) MEMBERS: a link written with the container as the object stands with the member as the object", ok, ln))
    ok, ln = check_pointers(lifted, res["origin"], res["pointers_found"], held_old)
    out.append(("(iii) POINTERS: every re-mapped pointer points at the row it pointed at", ok, ln))
    ok, ln, fails = check_round_trip(res["final"], res["lines"], res["table"], res.get("row_times"))
    out.append(("(iv) ROUND TRIP: every line decodes to the row it was written from", ok and not res["failures"], ln + (["RED   rows the form refused: %s" % res["failures"][:4]] if res["failures"] else [])))
    return out


# ------------------------------------------------------------------------------------------------------------------------------------- the command
def _read_rows(path):
    with open(path, "rb") as fh:
        doc = json.loads(fh.read().decode("utf-8"))
    return [r for s in doc["steps"] for r in s["records"]]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lift", description="Lift one translated section to the new written form.")
    ap.add_argument("--section", required=True)
    ap.add_argument("--rows", required=True)
    ap.add_argument("--trail", required=True)
    ap.add_argument("--moves")
    ap.add_argument("--old-pack")
    ap.add_argument("--world", action="store_true", help="the rows are a record with an envelope (the held world): keep the six keys the form has pieces for")
    ap.add_argument("--held-times", action="store_true", help="each line made from an old held row carries that row's own three times (default off); needs --held-rows")
    ap.add_argument("--held-rows", help="the held rows as the world file holds them, one record per line (the envelope keys record_time, submission_time, occurrence_time)")
    ap.add_argument("--what-if", action="store_true", help="the section does not carry the names part: the names no row births get a labelled WHAT-IF position after the last row")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.held_times and not args.held_rows:
        sys.stdout.write("REFUSED held-rows-not-given: --held-times needs --held-rows\n")
        return 2
    try:
        rows_in = _read_rows(args.rows)
        if args.world:
            rows_in = [to_six(r) for r in rows_in]
        trail = read_jsonl(args.trail)
        moves = read_jsonl(args.moves) if args.moves else None
        old_rows = _read_rows(args.old_pack) if args.old_pack else None
        pack_bytes = os.path.getsize(args.old_pack) if args.old_pack else 0
        world_rows = read_jsonl(args.held_rows) if args.held_times else None
        res = run_section(args.section, rows_in, trail, moves, old_rows, pack_bytes, what_if=args.what_if, held_times=args.held_times, world_rows=world_rows)
    except (LiftRefused, lf.LineFormRefused, OSError, ValueError) as e:
        sys.stdout.write("REFUSED: %s\n" % e)
        return 2
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "lines.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_lines(res["lines"]))
    with open(os.path.join(args.out, "names.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_names_tsv(res["table"], res["unborn"], res["whatif"]))
    with open(os.path.join(args.out, "positions.tsv"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_positions_tsv(res))
    tags = [m["tag"] for m in res["lifted"].meta]
    rep = size_report(rows_in, res["lines"], tags, pack_bytes, old_rows)
    with open(os.path.join(args.out, "SIZE-REPORT.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_size_report(rep, args.section, HELD_TIMES_NOTE if args.held_times else None))
    sys.stdout.write("%s: %d rows in, %d lines out, %d refused rows, %d unborn names (what-if, listed)\n" % (args.section, len(rows_in), len(res["lines"]) - len(res["failures"]), len(res["failures"]), len(res["unborn"])))
    return 0 if not res["failures"] else 3


if __name__ == "__main__":
    sys.exit(main())
