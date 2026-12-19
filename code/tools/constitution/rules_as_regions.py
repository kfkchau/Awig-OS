#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library writer and reader of the constitution's rules as allowed regions: it reads the founding pack and the
# operations side file, writes the side file of regions (a class or a thing on each axis, the scope and outcome of each rule, the later rows that narrow it), reads that file into a scratch copy of the region store in the written form of
# tools/refound/line_form.py, and reads each worked case's point by membership through the region query; it opens no file of the record, builds no chain, signs nothing and edits no table).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""rules_as_regions.py - THE RULES AS ALLOWED REGIONS (AWIG-CC11A, build c1; design/79 v0.35 section 5.0 and C16; mtr :9446 and archi :9447 on the plan's stop).

    python3 tools/regions/rules_as_regions.py --write-side [PATH]     generate the side file (planning/method/AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv by default)
    python3 tools/regions/rules_as_regions.py --check                 the checks A2 (i) to (v) on the committed side file and the evidence folder's CASES.tsv, KEY-RULES.tsv and CASE-POINTS.tsv
    python3 tools/regions/rules_as_regions.py --plants                the plants, each made on a copy of the side file and each red
    python3 tools/regions/rules_as_regions.py --list                  the rules of the list, each a region or a KEY-RULES line
    python3 tools/regions/rules_as_regions.py --pack-links            the founding pack's packs that owe a nesting link to the root (RG1's or CC4's rows), listed, written nowhere

THE LIST. The 26 constitutional rules of the founding pack (CREATE-RULE records with root true), the law's rules (the non-root rules the operations' checks cite), the founding openness grant (pack steps[51].records[0]), the rule-making
region (T-B-006, the pack rule CAP-IS-LAW), the owner's regions (L21) and every rule the operations name in law_cited, each listed by command. A rule of the list is a REGION (some rule block of the side file cites it) or a line of
KEY-RULES.tsv with its reason; none is missing.

THE REGIONS. A rule block is an allowed region of the interaction space: its SCOPE on every axis (actor, operation, object, target, and each situation axis it reads), each axis a class (a thing whose members are linked to it) or one thing,
and its OUTCOME (a permission's outcome is the act's own point, allowed). No row says deny. An axis left out never reads 'any'. A point is allowed when it lies in the region on every axis the region names.
THE OPENNESS GRANT is written as what it reached: for each operation of the operations list, one region per actor class (the categories of CONST-ACTOR-CATEGORY, each a declared class), its object and target axes the operation's
declared kinds, a situation axis for each of the operation's checks (the class 'passes'). The rule-making operations, the succession operations and RESOLVE-DISPUTE are named in the tables below as outside it: each has its own region whose actor
class is the owner's powers, so no region beside it widens it.
A NARROWING IS THE LATER ROW OF THE RULE IT NARROWS (archi :9447 (4)): a scope row after the rule's decision row, with its own decision row, read position-aware (the rule is in force from the line after its latest decision row to its retirement
row; its scope on an axis is the latest scope row before that decision row). SOP, whose relation is a pair (actor, object's maker), is the second form the ruling allows: the wide region retired and one box per actor born after it, each cited
to the wide one by a `narrows` row. A narrowing left beside a wide region still in force is refused by name.

TWO AXES THE LEDGER GIVES (the script re-run over the operations side file of build (a), mtr :9467 (2)): AMEND-PACK's object (and its target, the object itself) is the class of the pack names less the z rows, the z rows read by command as the
protected_packs of the pack's rules (ledger L23: 'an amendment naming any z row is refused'); HANDOVER's target is the successor, and the successor is the human class (ledger T-L-045: 'a non-human successor refused by the class (L7)'). Each is a
declared class with its members linked; a pack that is a z row and an actor that is no human lie outside, so C15b and C16b are refused by membership.
THE SUCCESSOR AXIS ON ALL THREE (the script once more, mtr :9511 (2), D13): the successor is the object of DESIGNATE-SUCCESSOR (class SUCC.human, target TGT.human), the target of HANDOVER (TGT.human) and the actor of ACCEPT-SUCCESSION (only the human class has a region);
REVOKE-SUCCESSION names no successor and is unchanged.
THE THREE ACTS OF THE LEDGER (mtr :9511 (1), D12): WRITE-ACTIVITY, owner-tunnel-consumer and external-tunnel-consumer are operations of the list read from the operations file; each has ONE region, the founding rule's own (SYS-RECORD, OWNER-TUNNEL,
EXTERNAL-TUNNEL), and no grant per actor class beside it.
THE FILTER'S OUTSIDE SOURCE (the script once more, mtr :9539 (3), D15): NET-LAW-FILTER has ONE region of its own, its actor axis read from the rule's TEXT by command: the text says where the world hands us a fact it is INPUT, so the actor is the outside source,
a declared class (A01.OUTSIDE, ledger A01's separate side, its members linked); the operation is SOCKET-CONNECT, the crossing in. A source that is not a member lies outside; every other operation lies outside (the text states what it does not reach).
THE SUCCESSOR AXIS AS THE LAW'S ROW (mtr :9539 (4), D16): the human-class successor axis is on the first and only row of the owner's regions over DESIGNATE-SUCCESSOR and HANDOVER and of the one region of ACCEPT-SUCCESSION (D13), so no wide row is in force
before it or beside it; a program or an agent as successor lies outside by membership (C16d, C16g, C16h, C16i, G10).
THE BODY'S MODE HAS LEFT (AWIG-SV1 PART 2A; archi :10341, :10427): no stored value row, no act that sets it, no rule of it. The system class's SESSION-OPEN, FILE-OPEN and GRANT regions carry no condition and stand at all times as their rules decide.
HANDOVER, CREATE-RULE, RESOLVE-DISPUTE and DESIGNATE-SUCCESSOR hold no system-class region, so M-29, M-30, M-32 are L4's refusals with nothing to narrow.
BORN INSIDE THE BOUND (archi :9585, mtr :9585 step 1, D18): every grant is its first and only row; the constitutional constraints are the latest rows of the decide-rule region (RULE-MAKING/DECIDE-DRAFT, z), each row's object
axis the class of drafts that carry the bound in their own axes; a decision act on a draft that does not carry it lies in no region of decide-rule and is refused by L4.
PACK-SCOPE (archi :9610, mtr :9615 (1a), D19 D20): the sixth row of the decide-rule region admits an AMEND-PACK grant draft only with its object class written BY WORLD (a nesting-source row naming the world S, every member lying
in S through its chain of nesting links, W13, L14, T-B-030), less the z packs (L23), S within the decider's reach; the decide-rule region's actor axis is the rule-making region's actor set (RULE-MAKERS, T-B-006: the owner at
install), the owner's reach the root, so every founding draft passes and the grants keep PACKS.not-z, a class by world of the root.
A DECIDER'S REACH (archi :9631, mtr :9632 (2), D23): the object class of the region in force that holds its decision act. Clause (iii) reads 'S lies within the object class of the region in force that holds the decider's
decision act'; for a delegate that region is its own DELEGATION REGION (a draft over decide-rule the owner decides), so L4 at its decision does the whole check. The FIFTH clause of the decide-rule region's object class
(its eighth row, ROOT-NEG-3's force): a delegation is admitted only when its own object class lies within that class, by containment (region_query.relation), and a sub-delegation is held by the same clause read on the
delegate's own class, recursively. The owner-only drafts (the duty rows of :9606, the regions of the body's mode, mtr :9629 (1)) are left out of the decide-rule region (its seventh row) and held by regions whose actor is
the owner. C46f is ALLOWED as ruled (mtr :9629 (4), archi :9631 (4): obligations only add, a duty-row draft is bounded by the ceiling alone).
THE TWO SETTINGS (archi :9604, :9605, :9606, mtr :9615 (1b), D21): the body's two floor rows (obligations whose actor is the body: the record level's floor on sit.record-level, a rule's decision and retirement rows and the class
link rows; the stamp depth's floor on sit.stamp-depth, the terminal view), SYS-RECORD's region the record level's ceiling (unchanged), every step to the master view the stamp depth's ceiling; the OWNER-ONLY row is a region over
decide-rule whose actor is the owner and whose object is the duty-row drafts within the bounds, and the decide-rule region's seventh row leaves the duty-row drafts out, so a delegate's decision on one is refused (L4). No
default row is born: with no duty row of the law in force the body does the floor (L4).
RULE 11 (method 3c): every reading of a class against a class (membership, containment) is a call to region_query.relation and every nesting walk a call to region_store.chain_reach (the one walk, the view of word 13's Nested; AWIG-SW6E PART M3); the tool defines none. In the scratch
record a nesting link is a CREATE-RELATIONSHIP row whose target carries NS and a nesting source the same act whose target carries field-range (mtr :9629): no new act word.

THE ROWS OF THE STORE (the form of tools/gate_loop/loop.py, read only): a region row with its holds rows for each class or thing on an axis (tools/foundation/region_store.py); then per rule `scope`, `outcome`, `cite`, `narrows`, `decide`
and `retire` rows; `made-by` rows for the makers. All three times of every row are one constant, so two builds are byte-equal.

THE CHECKS (each can fail; the plants prove it):
  (i)   every rule block read back from the rows of the store equals the side file's block; every class region read back by its id holds its declared members; every rule names the four act axes and an outcome;
  (ii)  each runnable case, read by membership, gives the answer written for it (CASES.tsv; the points in CASE-POINTS.tsv; the cases generated from each operation's declaration);
  (iii) no row says deny, and no narrowing stands beside a wide region still in force;
  (iv)  the list is whole;
  (v)   two builds are byte-equal; the pack is unchanged by the run;
  (vi)  born inside the bound: the bounds recomputed from the store read back (its classes, nesting links and nesting sources) equal the six classes of drafts the decide-rule regions hold;
  (vii) no default row: the duty rows of the body in force are the two floor rows.
Exit 0 when every check holds; 1 when one fails (listed, never fixed here); 2 when it cannot run; 3 on bad arguments.
"""
import sys

sys.dont_write_bytecode = True

import glob
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
SIDE_OPS_PATH = os.path.join(REPO, "planning", "method", "AWIG-OPERATIONS-SIDE-v0.1-2026-11-06.tsv")
SIDE_PATH = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")
EVIDENCE_GLOB = os.path.join(REPO, "planning", "evidence", "AWIG-CC11A-*")


if not __package__:                    # run by its path: the repository root on the path, the package named and imported
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    __package__ = "tools.constitution"
    __import__(__package__)
from . import region_query as rq
from . import loop as GL          # AWIG-SW6E PART M2 (design/88 [L7]): the ONE decider; every worked case of this tool is asked of it and no answer is computed here
from . import code_registrations as codereg          # AWIG-SW6E PART I: the body's own operations, read by command from the code's own registrations
rs = rq.rs
line_form = rs.line_form
CREATOR, CREATE = rs.CREATOR, rs.CREATE

ACT_AXES = ("actor", "operation", "object", "target")
SIT = "sit."
ALLOW, REFUSE = "ALLOW", "REFUSE"
LAW_DEFAULT = "L4"

# the acts the store's rows add to the store's own `region` and `holds`
SCOPE, OUTCOME, CITE, NARROWS, DECIDE, RETIRE, MADE_BY = "scope", "outcome", "cite", "narrows", "decide", "retire", "made-by"
SHED, FUNCTION_SHED = "shed", "FUNCTION-SHED"          # NOTE[SV1P2A] archi :10427: the row kind of a program's shed row in a scenario world (the shed's word is the defined operation FUNCTION-SHED, SV1 part 2B); a side kind, never in the side file
LOAD, INCARNATION_LOAD = "load", "INCARNATION-LOAD"          # NOTE[SV1P1] archi :10370: the row kind of a program's load row (the act word is the body's own, src/awigos/kernel/views.py LOAD_ROW_KIND): a side kind and no book kind, no case world appends it
ACT_NAMES = (SCOPE, OUTCOME, CITE, NARROWS, DECIDE, RETIRE)

# refusals by name
AXIS_UNNAMED = "axis-unnamed"
AXIS_READS_ANY = "axis-reads-any"
NO_OUTCOME = "no-outcome"
DENY_ROW = "deny-row"
UNKNOWN_KIND = "unknown-row-kind"
CLASS_UNDECLARED = "class-undeclared"
NARROWING_BESIDE_WIDE = "narrowing-beside-wide"
BAD_ROW = "bad-row"
TEXT_NAMES_NO_SOURCE = "text-names-no-outside-source"

SIDE_KINDS = ("name", "thing", "class", "member", "link", "rule", "scope", "outcome", "cite", "narrows", "decide", "retire", LOAD, SHED)
DENY_WORDS = re.compile(r"\b(deny|denies|denied|denial|must not|forbid|forbids|forbidden|prohibit)\b", re.I)
SIDE_COLUMNS = ("kind", "name", "axis", "value", "note")
CASE_FIXTURE = "case fixture"          # NOTE[TF1B2] the mark of a test name: the source a test rule's row holds, and the note a test thing's row holds

# the narrowing rules of the plan list, in the pack's order, each the id the later rows cite
ROOT_NEG_6, SIGHT_IS_LAW, SOP, PACK_SCOPE = "ROOT-NEG-6", "SIGHT-IS-LAW", "SOP", "PACK-SCOPE"
NARROWERS = (ROOT_NEG_6, SIGHT_IS_LAW, SOP, PACK_SCOPE, "OWNER-SETTINGS", "ROOT-NEG-3")      # NOTE[CC11A] D20 D21 the last two are later rows of the decide-rule region

# ---------------------------------------------------------------------------------------------------------------------------------- the hand content (the one hand of this build)

CATS = ("human", "ai", "program", "system")
ACTORS_BY_CAT = {                                  # CONST-ACTOR-CATEGORY: human, ai, program, system; the case world's actors (CASES.tsv header) and one program
    "human": ["owner", "alice", "bob", "h1"],
    "ai": ["ag1", "peer1"],
    "program": ["prog1"],
    "system": ["SYSTEM", "PC_RUNTIME", "surv"],
}
NO_CLASS_ACTORS = ["xa"]                           # an actor with no category row in force: no class holds it
OWNERS = ["owner"]                                 # the class of the owner's powers (L21, T-B-004)
EXTERNAL_SENDERS = ["peer1"]                       # senders bound by an established tunnel (EXTERNAL-TUNNEL)
VIEW_OF_ACTOR_CLASS = {"CAT.human": "VIEW.human", "CAT.ai": "VIEW.ai", "CAT.program": "VIEW.program", "CAT.system": "VIEW.system",
                       "OWNERS": "VIEW.owners", "EXTERNAL-SENDERS": "VIEW.external", "SYSTEM": "VIEW.system", "A01.OUTSIDE": "VIEW.outside",
                       "RULE-MAKERS": "VIEW.owners"}   # one view per actor class (design/79 section 9); NOTE[CC11A] D19 the rule-making region's actor set reads the owner's view
SYSTEM_VIEW = "VIEW.system"                        # only the OS sees the ids: its view holds every thing
# NOTE[CC11A] D15 the outside source (NET-LAW-FILTER's text: where the world hands us a fact it is INPUT): a declared class of the actor axis, ledger A01's separate side (the asserted actor), its members linked; an actor with no category is not a member unless declared
OUTSIDE_CLASS = "A01.OUTSIDE"
OUTSIDE_SOURCES = ["cp1"]
FILTER_RULE, FILTER_OP = "NET-LAW-FILTER", "SOCKET-CONNECT"
SOURCE_PHRASE = re.compile(r"world\s+hands\s+us\s+a\s+fact", re.I)      # the words of the rule's text that name the outside source
BODY_THING = "SYSTEM"          # the body: the one running entity that holds the writer's office (R15); the thing SYSTEM stays when its stored mode leaves
SURVIVAL_ACT_RULE, SWITCH_RULE = "SURVIVAL-ACT-RECORDED", "FULL-AUTO-LONGEVITY"
# NOTE[SV1P2A] archi :10341, mtr :10440, :10447: the pack laws whose only citing rows (or whose key line) left with the stored mode are OWED, not removed and not made to pass; SV1 part 2B owes their expression (the shed as a defined operation and the shed program's refusals)
OWED_WITH_SV1_PART_2B = ()          # NOTE[SV1P2B] the three pack laws owed by SV1 part 2A each stand as a KEY-RULES line now; the accounting reads a key line before an owed status
SURVIVAL_NO_REGION = ("HANDOVER", "CREATE-RULE", "RESOLVE-DISPUTE", "DESIGNATE-SUCCESSOR")      # the system class holds no region of these: M-29, M-30, M-32 are L4's refusals
# NOTE[CC11A] D18 the constitutional constraints are the LATEST ROWS of the decide-rule region (archi :9585): its object axis is the class of drafts that carry the bound in their own axes
DECIDE_DRAFT_REGION = "RULE-MAKING/DECIDE-DRAFT"
DRAFTS_SIGHT, DRAFTS_SOP, DRAFTS_L07 = "DRAFTS.sight", "DRAFTS.sight+sop", "DRAFTS.sight+sop+l07"
L07 = "L07"
SUCCESSOR_OPS = {"DESIGNATE-SUCCESSOR": "object", "ACCEPT-SUCCESSION": "actor"}       # the axis that holds the successor on each of the two (NOTE[SW6E-GC1] HANDOVER left it: since PART SA-2 the rule L21/HANDOVER names no successor on any axis, its object and target are root-authority and its guard is sit.successor-accepted, archi :12522 (2))
SUCC_ANY = "SUCC.any"          # a class of every actor: the object axis of the draft that lacks the L07 bound
DRAFT_OK, DRAFT_WIDE, DRAFT_SELF, DRAFT_NONHUMAN = "DRAFT/ok", "DRAFT/wide-sight", "DRAFT/self-review", "DRAFT/nonhuman-successor"
# NOTE[CC11A] D19 the actor set of the rule-making region (T-B-006: 'whose actor set holds whoever may decide a rule'), a class with its members by links: the owner at install (the same set as OWNERS, so no verdict moves),
# a delegate of rule-making by a later member link (archi :9606: 'whatever actor set the rule-making region holds at the time (a delegate of rule-making included)'); OWNERS stays the owner's class row (L21)
RULE_MAKERS = "RULE-MAKERS"
DELEGATE = "bob"              # the case world's delegate of rule-making (a human, an established account), linked in by the world 'delegate'
# NOTE[CC11A] D20 PACK-SCOPE, the fourth bound (archi :9610 (1) to (5)): a pack is placed by its NESTING LINK (W13, L14; W24 family 'r'), a pack lies in a world through the chain of links (T-B-030's shape); a class of packs BY WORLD
# carries a definition row naming its nesting source, the world S (a computed class: a pack born later into S joins by its link); the bound on an AMEND-PACK draft: (i) its object class is written by world, (ii) less the z packs (L23),
# (iii) S within the decider's own reach. The owner's reach is the root (archi :9610 (3)); (iii) for any other decider is the formula stop of KEY-RULES.tsv (PACK-SCOPE, PART)
NESTING_LINK, NESTING_SOURCE = "nesting-link", "nesting-source"
# AWIG-FR1 part 1C R1 (archi :10386, :10460, :10468): every class carries ONE value on the founder's dimension members-told-by, a link row from the class to its choice, written beside the class row; the choices are born by step 1's frame before the class of classes
MEMBERS_TOLD_BY, SET_BY_CONDITION, SET_BY_LISTING = "members-told-by", "set-by-condition", "set-by-listing"
VALUE_RELATION = MEMBERS_TOLD_BY          # the relation word of a value link row: link members-told-by <class> <choice>
SHED_SET, SHED_SET_TARGET = "OWNER-SHED.programs", "OWNER-SHED.programs.target"          # NOTE[SV1P2B] archi :10461 (2): the set of programs the owner names for the body to shed and its target twin; each told by listing in its own birth
SET_BY_LISTING_EXACT = ("OWNERS", "RULE-MAKERS", "OBJ.role", "TGT.role", SHED_SET, SHED_SET_TARGET)          # archi's list (:10460, :10468, :10428): the classes whose members are told by listing; the founding sets and the role classes' @-classes by prefix below; every other class is told by condition
SET_BY_LISTING_PREFIXES = ("FOUNDING.", "OBJ.role@", "TGT.role@")
ROOT_WORLD, CHILD_WORLD, WORLD_2 = "root", "w1", "w2"       # R16 the root, the governed space; w1 and w2 two worlds nested in it (the case world)
PACK_WORLDS = {"pk1": CHILD_WORLD, "pk9": WORLD_2}           # the world each pack is placed in; every other pack lies in the root directly (archi :9610 (2): 'in the installed world today EVERY PACK LIES IN THE ROOT')
PACKS_W1, PACKS_W2, PACKS_ROOT, PACKS_HAND = "PACKS.w1.not-z", "PACKS.w2.not-z", "PACKS.root", "PACKS.hand"
DRAFTS_PACK = "DRAFTS.sight+sop+l07+pack"
DRAFT_PACK_Z, DRAFT_PACK_HAND, DRAFT_PACK_W1 = "DRAFT/pack-with-z", "DRAFT/pack-not-by-world", "DRAFT/pack-w1"
DRAFT_PACK_W2, DRAFT_PACK_ROOT = "DRAFT/pack-w2", "DRAFT/pack-root"
# NOTE[CC11A] D23 A DECIDER'S REACH (archi :9631 (1) to (3)): the object class of the region in force that holds its decision act; for the owner at install the decide-rule region's, for a delegate its own DELEGATION REGION,
# a draft over decide-rule (a y rule the owner decides) whose object class names the drafts it may decide; L4 at the delegate's decision does the whole check. THE FIFTH CLAUSE of the decide-rule region's object class:
# a delegation is admitted only when its own object class lies WITHIN that region's object class, by containment (C11, W13: box inside box; a call to region_query.relation), and the same clause read on a delegate's
# own region holds a sub-delegation, recursively (ROOT-NEG-3's force, design/31 E1). Clause (iii) of PACK-SCOPE reads 'S lies within the object class of the region in force that holds the decider's decision act'.
DELEGATION = "DELEGATION"                     # the family of the delegation drafts (a name of mine, revertable): an allowed region over decide-rule, a y rule the owner decides
DRAFTS_NOT_OWNER_ONLY, DRAFTS_ATTENUATED = "DRAFTS.bounded-not-owner-only", "DRAFTS.bounded-attenuated"
DRAFTS_DECIDABLE = "DRAFTS.decidable"          # AWIG-SW6E PART 4 SITTING 2 (archi :13421, draft 2): the decide-rule region's object class in ONE version, a class by the law table (the things of the kind record less the duty-row drafts); the seven old classes of drafts leave, the model below keeps them as the oracle of the generator's own cases
DRAFT_CHECK_CITES = ("SIGHT-IS-LAW", "SOP", "CONST-AUTHORITY-ANCHORED", "PACK-SCOPE", "ROOT-NEG-3")          # the laws of archi's six CHECK rows of DECIDE-DRAFT: a hand case of DECIDE-DRAFT that is REFUSED by one of them rests on the draft checks, which the form reads over a copy (the generator's scratch world lays no check)
DRAFTS_IN_W1, DRAFTS_IN_ROOT, DRAFTS_UNBOUNDED = "DRAFTS.pack-in-w1", "DRAFTS.pack-in-root", "DRAFTS.with-unbounded"
DRAFT_DELEG_W1, DRAFT_DELEG_UNB, DRAFT_DELEG_BOB = "DRAFT/delegation-w1", "DRAFT/delegation-unbounded", "DRAFT/delegation-bob"
DRAFT_SUB_W1, DRAFT_SUB_ROOT = "DRAFT/subdelegation-w1", "DRAFT/subdelegation-root"
# NOTE[CC11A] D27 THE OWNER'S RULE ON SETTINGS (archi :9671 (1), mtr :9672 (2); his words, words side v0.7 entry 11): every setting is the owner's; he hands the power over a setting FOR A REGION by a delegation region whose
# object class lies within the SETTINGS row's (or the survival region's) object class, the containment clause read recursively; his later row retires it. The acts of the case world lie in worlds (a1 in w1, activity-a in w2)
ACTS_W1, ACTS_W2 = "ACTIVITIES.w1", "ACTIVITIES.w2"
DRAFTS_DEPTH_W1 = "DRAFTS.depth-in-w1"
DRAFT_DUTY_DEPTH_W1, DRAFT_DUTY_DEPTH_W2, DRAFT_DUTY_RECORD_W1 = "DRAFT/duty-depth-w1", "DRAFT/duty-depth-w2", "DRAFT/duty-record-w1"
DRAFT_DELEG_DEPTH_W1, DRAFT_SUB_DEPTH_W1 = "DRAFT/delegation-depth-w1", "DRAFT/subdelegation-depth-w1"
DELEGATION_CLASSES = {"DRAFTS.pack-in-w1": ("AMEND-PACK", "w1"), "DRAFTS.pack-in-root": ("AMEND-PACK", "root"), DRAFTS_DEPTH_W1: ("stamp-climb", "w1")}       # class: (the drafts' operation, the world)
# NOTE[CC11A] D24 NO NEW ACT WORD (mtr :9629, archi :9631 (4)): in the scratch record a nesting link is a CREATE-RELATIONSHIP row whose target carries the NS detail and a nesting source the same act whose target carries
# field-range (RG1's form, born_in_candidate.py lines 68 to 71); the side file keeps its own row names nesting-link and nesting-source, the names RG1's landed reader maps
CREATE_REL, NS_DETAIL, FIELD_RANGE = "CREATE-RELATIONSHIP", "NS", "field-range"
# NOTE[SV1P2B] archi :10461, :10469, :10475 (rule T7): the shed is the defined operation FUNCTION-SHED (a case-fixture thing of the operation axis, family t), its parameters carry definition rows in the held parameters' form (each kind read from the body's code, src/awigos/kernel/views.py:1433), each parameter's input row is nested with EM in the operation; the owner's decided rule BODY-ACTS/FUNCTION-SHED lets the body shed the programs of his set by listing
FIELD_KIND, FIELD_SHAPE, EM_DETAIL, NOT_STATED = "field-kind", "field-shape", "EM", "not stated"
DEFINITION_ROW_WORDS = (FIELD_KIND, FIELD_SHAPE, FIELD_RANGE)
DEFINITION_WORDS = (FIELD_KIND, FIELD_SHAPE, FIELD_RANGE, EM_DETAIL)          # the side file's link words of a definition row and of an input row: the translator writes each as a CREATE-RELATIONSHIP row whose detail is the word; the scratch record keeps them plain relation words, so a definition's range row is never read as a nesting source
KIND_LINE, KIND_INJECTIVE, KIND_TWO, SHAPE_DOT, SHAPE_TUPLE = "line of numbers", "injective values", "two choices", "one dot", "tuple"
SHED_PARAMETERS = (("step", KIND_LINE, SHAPE_DOT), ("of", KIND_LINE, SHAPE_DOT), ("budget", KIND_LINE, SHAPE_TUPLE), ("from_form", KIND_INJECTIVE, SHAPE_DOT), ("to_form", KIND_INJECTIVE, SHAPE_DOT), ("forced_by", KIND_INJECTIVE, SHAPE_DOT), ("final_act", KIND_TWO, SHAPE_DOT))          # the body's fields as its code uses them (views.py:1433, gate.py:3120-3153); kind and function are no parameters (the act's word and its object)
SHED_INPUT_PREFIX = FUNCTION_SHED + ".in."
SHED_TRUTH_SIDES = ("no", "yes")          # the record's own two truth words (planning/method/AWIG-NAMES-AGAINST-HIS-WORDS.md:520, :582): the two sides of final_act, reused, never born again
SHED_RULE, SHED_UNLISTED = "BODY-ACTS/FUNCTION-SHED", "prog-unlisted"
SHED_PROGRAMS = tuple(ACTORS_BY_CAT["program"])          # the programs the owner's set names in the case fixture
SHED_OBJECT_THINGS = (SHED_UNLISTED,) + tuple(p for p, _k, _s in SHED_PARAMETERS) + tuple(SHED_INPUT_PREFIX + p for p, _k, _s in SHED_PARAMETERS)
SHED_TEST_THINGS = (FUNCTION_SHED,) + SHED_OBJECT_THINGS
# NOTE[CC11A] D21 THE TWO SETTINGS (archi :9604 (1) to (3), :9605 Reading A, :9606; mtr :9615 (1b)): each is carried by THE BODY'S DUTY ROW, an obligation (C16: its outcome a situation class) whose actor is the body; the level and
# the depth are classes on two situation axes, the shape of CC8 re-cut 2 (sit.record-level: kinds of act; sit.stamp-depth: steps up the act's declared nesting, never a list of view ids); the two FLOOR rows are z rows in force;
# SYS-RECORD's region stays the record level's CEILING, unchanged; the stamp depth's ceiling is every step to the master view; the OWNER-ONLY row is a region over decide-rule (actor the owner, L21; object the duty-row drafts
# within the bounds) and the decide-rule region's latest row leaves the duty-row drafts out, so a delegate's decision on one lies in no region (L4); NO default row is born (:9604 (2): the default is the floor by L4)
RECORD_AXIS, DEPTH_AXIS = "sit.record-level", "sit.stamp-depth"
RECORD_OP, STAMP_OP = "WRITE-ACTIVITY", "stamp-climb"      # the recording act (SYS-RECORD's operation); the view's check-and-stamp up the climb (a name of mine, CC8's spelling, revertable)
PLACE_KIND, BELOW_GATE = "place", "below-the-gate"         # the kind of the link rows that place a thing in a class a rule in force names; a thing that is no act crossing the gate (design/22's line)
FLOOR_KINDS = ("DECIDE-DRAFT", "RETIRE-RULE", PLACE_KIND)  # the record level's floor: a rule's decision and retirement rows (the two-row lifecycle) and the class link rows
LEVEL_FLOOR, LEVEL_CEILING = "LEVEL.floor", "LEVEL.ceiling"
VIEW_CLIMB = ("v-terminal", "v-parent", "v-grandparent", "v-master")      # the act's declared nesting: each view nested in the next, the master view last
VIEW_OFF = "v-off"                                         # a view nested in the master view, off the act's climb
STEPS = tuple("step-%d" % k for k in range(len(VIEW_CLIMB)))             # the dots of the depth: step-0 the terminal view, step-k k steps up; derived from the climb, never typed
DEPTH_FLOOR, DEPTH_CEILING = "DEPTH.floor", "DEPTH.ceiling"
RECORD_LEVEL, STAMP_DEPTH, OWNER_SETTINGS = "RECORD-LEVEL", "STAMP-DEPTH", "OWNER-SETTINGS"
RECORD_FLOOR_RULE, DEPTH_FLOOR_RULE = "BODY-DUTY/RECORD-LEVEL-FLOOR", "BODY-DUTY/STAMP-DEPTH-FLOOR"
SETTINGS_REGION = "RULE-MAKING/DECIDE-DRAFT/SETTINGS"          # PART 4 SITTING 2: the generated region left (the law table's row SETTINGS/DECIDE-DRAFT states the same rule); the name stays for the tests that name what left
TABLE_SETTINGS_DECIDE = "SETTINGS/DECIDE-DRAFT"
TABLE_SETTINGS_REGIONS = "SETTINGS/DECIDE-DRAFT-REGIONS"          # AWIG-SW6E PART 4 SITTING 2d (mtr :13531 (2)): the owner alone decides the drafts of his own regions over a setting (the three SETTINGS/ rules); the decide-rule region leaves them out, so a delegate never holds them. Laid before TABLE_SETTINGS_DECIDE: it is in force at the decision rows of the three
SETTINGS_LAID_AT_THE_DECIDE_RULE = (TABLE_SETTINGS_REGIONS, TABLE_SETTINGS_DECIDE)
DRAFTS_DUTY = "DRAFTS.duty-in-bounds"
OUT_PERMIT, OUT_RECORDED, OUT_STAMPED = "OUT.permit", "OUT.recorded", "OUT.stamped"
DUTY_OP = {RECORD_AXIS: RECORD_OP, DEPTH_AXIS: STAMP_OP}
DUTY_BOUNDS = {RECORD_AXIS: (LEVEL_FLOOR, LEVEL_CEILING), DEPTH_AXIS: (DEPTH_FLOOR, DEPTH_CEILING)}
DRAFT_DUTY_RECORD, DRAFT_DUTY_DEPTH = "DRAFT/duty-record", "DRAFT/duty-depth"
DRAFT_DUTY_OFF, DRAFT_DUTY_LOW, DRAFT_DUTY_GATE = "DRAFT/duty-depth-off-climb", "DRAFT/duty-below-floor", "DRAFT/duty-below-the-gate"
FAR_PACK_WORLD, FAR_PACK, FAR_WORLD = "far-pack", "name-far", "w-far"          # NOTE[SW6E-PM2] [A1] the case world that places a far thing of the kind name in a declared other world (WORLDS), the thing, and the world
WORLDS = {      # the rows a later act appends to the side file (the three worlds of the stored mode left with it, AWIG-SV1 PART 2A)
    # NOTE[CC11A] D20 the narrowed world of archi :9503 (the old tested PACK-SCOPE's refusal only once the owner narrowed the grant): the owner's later row of the human class's AMEND-PACK grant onto the packs of w1
    "narrowed": [(SCOPE, "GRANT/AMEND-PACK/human", "object", PACKS_W1 + "@human", "-"), (CITE, "GRANT/AMEND-PACK/human", "-", PACK_SCOPE, "-"), (DECIDE, "GRANT/AMEND-PACK/human", "-", "-", "-")],
    # NOTE[CC11A] D23 a delegate of rule-making holds its own delegation region (archi :9631 (1)): the owner's decision row of a delegation draft (D19's member link into RULE-MAKERS is struck)
    "delegate": [(DECIDE, "DRAFT/delegation-bob", "-", "-", "-")],
    "delegated-w1": [(DECIDE, "DRAFT/delegation-w1", "-", "-", "-")],
    # NOTE[CC11A] D27 the owner hands the stamp depth for w1 to bob; then takes it back (his later row retires the delegation region)
    "settings-w1": [(DECIDE, "DRAFT/delegation-depth-w1", "-", "-", "-")],
    "settings-w1-back": [(DECIDE, "DRAFT/delegation-depth-w1", "-", "-", "-"), (RETIRE, "DRAFT/delegation-depth-w1", "-", "-", "-")],
    # NOTE[SW6E-PM2] [A1] (archi :12342, :12359) the far thing of the kind 'name' (the pack names): the generator's own rows place name-z in the root by a nesting link, so the thing is no far thing and a class by world (the packs of the root) holds it, as the one decider reads. A thing of a DECLARED OTHER WORLD
    # is born by this world's rows (a thing on the two axes, one nesting link into a world that no row nests in the root), laid at the record's end: the same row form that places every pack. No answer is written to match; the side file is not changed.
    FAR_PACK_WORLD: [("thing", FAR_PACK, "object", "-", "a thing of the kind name that a declared other world holds"), ("thing", FAR_PACK, "target", "-", "a thing of the kind name that a declared other world holds"), ("link", NESTING_LINK, FAR_PACK, FAR_WORLD, "-")],
}
BOOK_KINDS = (SCOPE, OUTCOME, CITE, NARROWS, DECIDE, RETIRE)      # the row kinds a world may append and still share its record's store (rule-book events only)
# AWIG-SW6E PART G-3: a worked case that reads a class which follows the succession acts (a chain-next class on a situation axis, PART VIII) is asked in a world whose ACTS the fold reads; a world's row is one act by its ROLE (the operation and the
# start are read from the class's own five small classes, never written here) and its who ('successor' is the case world's human successor, ACTORS_BY_CAT). No world row is ever a member of the class: the class lists what the fold reads.
SUCCESSION_WORLDS = {"succession-accepted": (("designate", "successor"), ("accept", "successor"))}          # the owner designates the successor and the successor accepts, in that order
ACT_ROW, WORLD_SUCCESSOR = "act", "successor"
CONSTANT_CELL = "=constant"          # a cell of CASE-POINTS.tsv (object or target) that takes the constant object of the operation's definition (constant_objects), read by command and never typed again

# NOTE[CC11A] D3 the operations the openness grant does not reach, each with its own region whose actor class is the owner's powers (ruling :9446 (3); lifecycle 5 steps 2, 7, M-13, M-30; lifecycle 15; DICT-LAW)
OWNER_ONLY_OPS = {
    "CREATE-RULE": ("RULE-MAKING", "CAP-IS-LAW"), "CREATE-OBLIGATION": ("RULE-MAKING", "CAP-IS-LAW"), "DECIDE-DRAFT": ("RULE-MAKING", "CAP-IS-LAW"), "RETIRE-RULE": ("RULE-MAKING", "CAP-IS-LAW"),
    "DESIGNATE-SUCCESSOR": ("L21", "L21-OWNER-REGIONS"), "REVOKE-SUCCESSION": ("L21", "L21-OWNER-REGIONS"), "HANDOVER": ("L21", "L21-OWNER-REGIONS"),
    "RESOLVE-DISPUTE": ("DICT-LAW", "DICT-LAW"),
}
# NOTE[FR1A] the OS's two founding rules (the owner's ruling, board :10289; archi's form, :10293): L21/CREATE-OP and L21/CREATE-VIEW, the founder's assertion: the source cell is a board string, so step 2 writes them as the creator's rows (ASSERTED), in force before the cut;
# the object of each is its own set, FOUNDING.<operation>, holding the frame-of-kinds class the operation creates (class:operation, class:view: held by step 1, never made here); the target is the same set on the target axis
KC_OPERATION, KC_VIEW, KC_BLOB = "class:operation", "class:view", "class:blob"
FOUNDING_SOURCE, FOUNDING_FAMILY = "board :10289, :10293", "L21-OWNER-REGIONS"
FOUNDING_SETS = {"CREATE-OP": (KC_OPERATION,), "CREATE-VIEW": (KC_VIEW,), "CREATE-INFO": (KC_BLOB,)}          # operation -> the kind classes its object set and its target set hold (NOTE[FR1D] a LIST; CREATE-INFO adds the kind class of each information kind of the pack: founding_kind_classes)
# NOTE[SH1P2V3] THE VIEW PAIR (archi :10496, :10497): a thing is a member of OBJ.view and of TGT.view by its kind link into class:view, so each of the two sets LISTS the kind class (one member line, no thing row: step 1 holds the class);
# each OBJ.view@<class> is built from OBJ.view's member lines (sight), so it lists the kind class wherever VIEW.<class> lists it; OBJ.rule, OBJ.record and TGT.record are not touched (:10515)
SET_KIND_CLASS = {"view": KC_VIEW}          # kind -> the kind class its OBJ.<kind> and TGT.<kind> sets list beside the kind's things
KIND_CLASS_PREFIX = "class:"          # [SW6E-KL-1] the spelling of the kind class of a kind (class:view is the same word); every operation's object kind has one, so that a thing that an act names has its kind link into a class that its set lists
FOUNDING_RULES = (("L21/CREATE-OP", "CREATE-OP"), ("L21/CREATE-VIEW", "CREATE-VIEW"), ("L21/CREATE-INFO", "CREATE-INFO"))          # (rule, operation); the actor class is OWNERS
FOUNDING_WHAT = {"CREATE-OP": "operation", "CREATE-VIEW": "view", "CREATE-INFO": "piece of information"}
# NOTE[FR1c5] THE FOUNDING RULE L21/GRANT (archi's table of 13 Nov row 7, board :10371 (4), :10386 (3)): the owner's rule-making acts of the openness grant, in force before the cut; actor OWNERS, operation GRANT, object OBJ.grant, target TGT.grant (the kind's own classes, no set of its own);
# each GRANT rule (GRANT/<operation>/<class>) is a member of both by its own member lines, written in its own write
GRANT_FOUNDING_RULE, GRANT_FOUNDING_OP, GRANT_FOUNDING_SOURCE = "L21/GRANT", "GRANT", "board :10371 (4), :10386 (3)"
GRANT_OBJECT_SET, GRANT_TARGET_SET, GRANT_RULE_PREFIX = "OBJ.grant", "TGT.grant", "GRANT/"
GRANT_FOUNDING_FAMILY = "CAP-IS-LAW"          # the owner's making of a GRANT rule IS rule-making (the act the rule-making region reads as CREATE-RULE is told GRANT for these rules): the rule-making family, whose object set is not read against the sight bound (its object is a rule, never a thing of a view)
# NOTE[SH1P3fR2] THE FOUNDING RULE L21/REVOKE, the mirror of L21/GRANT (archi's word of 21 Nov, A3; board :10545, :10555): the owner's REVOKE of a GRANT rule, in force before the cut, a z row; actor OWNERS, operation REVOKE, object OBJ.grant, target TGT.grant, the family of L21/GRANT;
# it is a thing of both axes and a member of TGT.record by its own rows, and NO member of OBJ.grant or TGT.grant (a founding rule is no GRANT rule): a REVOKE of L21/GRANT, of L21/REVOKE or of a rule that is no GRANT rule lies in no region
REVOKE_FOUNDING_RULE, REVOKE_FOUNDING_OP, REVOKE_FOUNDING_SOURCE = "L21/REVOKE", "REVOKE", "board :10545, :10555"
REVOKE_FOUNDING_FAMILY = GRANT_FOUNDING_FAMILY
FOUNDING_OF_THE_GRANT = {GRANT_FOUNDING_OP: GRANT_FOUNDING_RULE, REVOKE_FOUNDING_OP: REVOKE_FOUNDING_RULE}          # the operation of the grant -> the founding rule of its owner's act (the mirror pair)


def founding_kind_classes(pack):
    """-> {operation: tuple of the kind classes its object set and its target set hold}: FOUNDING_SETS, with the kind class ('class:' + the kind word) of each information kind of the PACK's CREATE-INFO records added to CREATE-INFO's, in the words' order. Read by command on the pack (pack.path), never on the candidate."""
    out = dict((op, tuple(kcs)) for op, kcs in FOUNDING_SETS.items())
    with open(pack.path, "rb") as fh:
        data = json.loads(fh.read().decode("utf-8"))
    kinds = sorted(set("class:" + r["payload"]["kind"] for st in data["steps"] for r in st["records"] if r["action"] == "CREATE-INFO" and isinstance(r.get("payload"), dict) and r["payload"].get("kind")))
    out["CREATE-INFO"] = out["CREATE-INFO"] + tuple(k for k in kinds if k not in out["CREATE-INFO"])
    return out
# NOTE[FR1D] THE BODY's ALLOWANCES (archi's table of 13 Nov rows 8 and 9, board :9919, :9920): a family of their own, BODY-ACTS, citing L15 and L05 in the ledger's spelling; the actor scope is the THING SYSTEM, as SYS-RECORD scopes it, never the class CAT.system;
# the object set and the target set are the owner's rule's for the same operation; allowances (OUT.permit), never duty rows; the source cell is a board string, so step 2 reads them as asserted
BODY_ACTS_FAMILY, BODY_ACTS_SOURCE, BODY_ACTS_CITES = "BODY-ACTS", "board :9919, :9920", ("L15", "L05")
BODY_ACTS_RULES = (("BODY-ACTS/CREATE-OP", "CREATE-OP"), ("BODY-ACTS/CREATE-INFO", "CREATE-INFO"))          # (rule, operation); the actor scope is the thing BODY_THING
# NOTE[CC11A] D9 AMEND-PACK's object (and its target, the object itself, R14) is the pack names less the z rows (ledger L23: 'an amendment naming any z row is refused'; CASES C15b)
PACKS_NOT_Z, PACKS_Z, TGT_PACKS_NOT_Z = "PACKS.not-z", "PACKS.z", "TGT.PACKS.not-z"
# NOTE[CC11A] D10 HANDOVER's target axis is the successor, and the successor is the human class (ledger T-L-045 'a non-human successor refused by the class (L7)'; CASES C16b)
HANDOVER_TARGET_CLASS = "TGT.human"          # the successor as a target (HANDOVER; DESIGNATE-SUCCESSOR with no third thing, R14)
RULE_OBJECT_OPS = ("CREATE-RULE", "CREATE-OBLIGATION", "RETIRE-RULE")        # their object is a rule: the class of the rules that are not constitutional (L23)
# NOTE[CC11A] D12 the three acts the ledger names (T-L-040 WRITE-ACTIVITY, T-L-048 owner-tunnel-consumer / external-tunnel-consumer) are operations of the list, read from the operations file like every other; each has ONE region, the founding rule's own
# (SYS-RECORD, OWNER-TUNNEL, EXTERNAL-TUNNEL), AS the hand region and not beside a grant per actor class: a grant beside it would admit alice to owner-tunnel-consumer and a peer with an unverified identity to the tunnel, and their own cases (C13b, C14b) answer REFUSED
# by the rule's text; lifecycle 12 step 5 names the body as the one writer of its own activity (K1), and the founding rule names SYSTEM, so the actor stays the thing SYSTEM and not the whole system class (PC_RUNTIME and surv are not named)
HAND_REGION_OPS = {"WRITE-ACTIVITY": "SYS-RECORD", "owner-tunnel-consumer": "OWNER-TUNNEL", "external-tunnel-consumer": "EXTERNAL-TUNNEL"}
EXTRA_OPS = ("AMEND-OP", STAMP_OP) + tuple(HAND_REGION_OPS)      # NOTE[CC11A] D21 stamp-climb: the view's check-and-stamp up the act's climb, the operation of the stamp-depth duty rows
# NOTE[CC11A] D13 the successor axis (ledger T-L-045 'a non-human successor refused by the class (L7)', lifecycle 15 steps 1 to 3): the successor is the OBJECT of DESIGNATE-SUCCESSOR (param successor; the target is the object itself, R14), the TARGET of HANDOVER and the ACTOR of
# ACCEPT-SUCCESSION ('the accepter is the record's actor'); on each of the three the successor's axis holds the human class, so a non-human successor lies outside by membership
SUCCESSOR_OBJECT_CLASS = "SUCC.human"
SUCCESSOR_TARGET_OPS = ("DESIGNATE-SUCCESSOR",)          # NOTE[SW6E-PSA2] HANDOVER is out (EDIT 1a draft 5, row L21/HANDOVER, target '-': the definition names no target input, so the target is its object, R14): it reads constant_target_ops like every such operation
ACTOR_CATS_OF = {"ACCEPT-SUCCESSION": ("human",)}
KIND_ALIAS = {"new-path": "path"}
TARGET_KIND_ALIAS = {"target-path": "path", "target": "path", "new-path": "path", "to": "entity", "grantees": "entity"}
# NOTE[SW6E-B5C] a situation the law's own text names and no check declares (the DEV-LAW-INTAKE never-clause, T-B-026) is a CHECK ROW of the operation (archi's two CHECK rows, laid by tools/refound/table_gen.py): no rule names a check's axis, so no list of them stands here
CHECK_WAIT_OUTSIDE = {"sit.conflict-check": ("skip",), "sit.arrival-bound": ("one",)}          # NOTE[SW6E-B5C] the OUTSIDE value of each of the two: a hand case that states it waits for the form's reading; a case that states the INSIDE value (run, above-one) states no more than 'the check holds' and is run without the pair
STATE_CHECK_KINDS = ("binding", "kind")          # NOTE[SW6E-B5C] the check kinds that the form reads from the case's OWN rows (the state of a key: an unbound key passes a requirement of 'unbound'): every other kind needs an act or an input that a worked case does not hold, so its ALLOWED case waits for the form's reading
CHECK_WAIT_AXES = ("sit.conflict-check", "sit.arrival-bound")          # NOTE[SW6E-B5C] the two situations that the law's own text named and no rule names any more (archi's two CHECK rows are theirs): the hand cases that state them wait for the form's reading
GONE_AXES = ("sit.judged-world", "sit.judged-path")          # NOTE[SW6E-B5C] the judged axes of class D (ANSWER-RETURNED's fingerprint) left with the strike: a hand map that states one waits for the form
LEFT_AXES = ("sit.perm-value",)          # NOTE[SW6E-B4A2] the situation axes that left the record (the permission value of the file, mtr [M3], the owner's word of 6 Dec 23:30): a hand case whose point names one is listed, not run
HAND_MEMBERS = {        # the case world's things of each kind (CASES.tsv header and the cases' own objects); every kind also has K-a (held by every view) and K-z (held by no view but the OS's)
    "path": ["f1", "f9", "d1-f1", "d1-f0"],
    "object": ["x2", "x3"],
    "region": ["r1", "r2", "r3", "r9"],
    "secret": ["s1"],
    "device": ["dv1", "dv9"],
    "handle": ["hd1"],
    "connection": ["sk1"],
    "socket": ["sk2", "sk3"],
    "channel": ["ch0", "ch1", "ch2"],
    "ref-seq": ["en1"],
    "intake": ["in1", "in2"],
    "crossing": ["ho1"],
    "record": ["d1"],
    "rule": ["rr1", "rr2", "rr3", "rr4"],          # AWIG-SW6E PART 4 SITTING 2 (archi :13474 (d)): the four stand-in drafts of the ordinary rules are case fixtures of the kind rule (ORDINARY_RULE_DRAFTS), held by RULES.ordinary by their kind; their listing in the old list left
    # AWIG-SW6E PART LT-C: no 'system' member is typed here: each constant object of a definition (TICK's clock, the succession, the root authority) is a thing of its kind read from the pack by Op.constant_object
    "name": ["pk1", "pk9", "dual-audit-actions"],
    "entity": ["alice", "bob"],
}
OUTSIDE_VIEW = ("f9", "secret-value-s1", "nowhere")        # things no view but the OS's holds (and the K-z things)
OUTSIDE_OBJECT = OUTSIDE_VIEW[1]          # AWIG-SW6E BUILD 4A-3 (a): the outside thing the generated case of an object outside a class names (read from the one tuple, never typed again)
MADE_BY_LINKS = (("x2", "alice"), ("x3", "bob"))           # relationship rows: the object x was made by the actor
ORDINARY_RULE_DRAFTS = ("rr1", "rr2", "rr3", "rr4")
ACT_WORLDS = {"a1": "w1", "activity-a": "w2"}
CASE_ACTS = tuple(ACT_WORLDS)          # AWIG-SW6E PART I: the case world's acts, the keys of their placement (ACT_WORLDS): things of the copy, in no rule's class by listing
CASE_THINGS = {"q1": "instruction", "q2": "tunnel-request", "t1-target": "tunnel-target"}          # AWIG-SW6E PART I: the hand-case things of the three tunnel classes, each with what it IS (the condition a class reads), never a member list
THE_RECORD = "record"          # the act's own record: the thing a no-object act writes (Op._obj_kind's default kind), and the third thing of the case world's WRITE-ACTIVITY
NO_OBJECT_KIND = "record"
CONDITION_CLASSES = {          # AWIG-SW6E PART I (archi :11777): each class of a real rule that is told by a CONDITION: (axis, the condition in the pack's own words); its members are made by Model.condition_members, never typed
    "ACTIVITIES": ("object", "every thing that lies in the root (SYS-RECORD: SYSTEM may record any activity as evidence, scope space:root)"),
    "TGT.activities": ("target", "the same things (R14: the target of a recording is the thing itself)"),
    "OBJ.record": ("object", "the things that an act with no named object writes"),
    "INSTRUCTIONS": ("object", "the instruction that a sending act of the owner makes"),
    "TUNNEL-REQUESTS": ("object", "the request that comes through an established tunnel"),
    "TGT.tunnel-targets": ("target", "the target that the tunnel's own row binds"),
}
NATURE_OF_CLASS = {"INSTRUCTIONS": "instruction", "TUNNEL-REQUESTS": "tunnel-request", "TGT.tunnel-targets": "tunnel-target"}
VALUES_BY_AXIS = {      # the values a situation axis can carry, the first the value inside the rule's class
    "sit.identity-at-tunnel": ("verified", "unverified"),
    "sit.through": ("owner-tunnel", "t1", "other-tunnel"),
}


CONSTANT_HAS_INPUT = re.compile(r"[{}]")          # AWIG-SW6E PART LT-C: a name template that names an input holds a replacement field; one that holds none gives every act the same object


def pack_words(x, out=None):
    """AWIG-SW6E PART LT-C: every string VALUE the pack's records hold (a key is no word): the words the chain births as things of the copy."""
    out = set() if out is None else out
    if isinstance(x, str):
        out.add(x)
    elif isinstance(x, dict):
        for v in x.values():
            pack_words(v, out)
    elif isinstance(x, list):
        for v in x:
            pack_words(v, out)
    return out


def norm(s):
    return s.replace("_", "-")


class RulesRefused(ValueError):
    """A refusal by name; .name is one of the names above; .listing holds what it reports."""

    def __init__(self, name, reason, listing=None):
        ValueError.__init__(self, "REFUSED %s: %s" % (name, reason))
        self.name = name
        self.reason = reason
        self.listing = list(listing or [])


# ---------------------------------------------------------------------------------------------------------------------------------- reading the pack

class Op(object):
    def __init__(self, name, defn, tier, pos, extra=False):
        self.name, self.defn, self.tier, self.pos, self.extra = name, defn, tier, pos, extra
        self.law = defn.get("law_cited")
        self.checks = [dict(c) for c in (defn.get("checks") or [])]
        self.obj_kind = self._obj_kind()
        self.tgt_kind, self.tgt_optional = self._tgt_kind()
        self.code = defn.get("code")          # AWIG-SW6E PART I: where the body's code registers it (file:line), None for an operation the pack or the side file states
        self.inputs = list(defn.get("inputs") or [])

    def read_code(self, defn):
        """AWIG-SW6E PART I: the definition of this operation AS THE CODE STATES IT (code_registrations.definition_of, merged over its registrations) laid over the definition it had: its law_cited stays (the cite rows of the rules that name it do not move)."""
        keep = self.defn.get("law_cited")
        self.defn = dict(self.defn)
        upd = dict((k, v) for k, v in defn.items() if k not in ("law_cited", "rules"))
        if "object_const" not in defn and self.name not in HAND_REGION_OPS:          # the ledger already defines this operation's old act (its inputs are the old record's fields): that definition stands; the code's object and target slots are listed, never laid over it
            for k in ("object_param", "object_derive", "target_param", "target_const", "target_derive"):
                upd.pop(k, None)
        self.defn.update(upd)
        self.defn["law_cited"] = keep
        self.code_rules = list(defn.get("rules") or [])          # the code's own cites of an operation the side file already states: kept apart, the cite rows of the rules that name it do not move
        self.obj_kind = self._obj_kind() if self.name not in HAND_REGION_OPS else NO_OBJECT_KIND          # a hand region's operation names its sets in its own rule (SYS-RECORD's ACTIVITIES): no kind of its own
        self.tgt_kind, self.tgt_optional = self._tgt_kind()
        self.code = defn.get("code")
        self.inputs = list(defn.get("inputs") or [])
        self.law = self.defn.get("law_cited")

    def _obj_kind(self):
        od = self.defn.get("object_derive")
        if od:
            return self._clean(od["tpl"].split(":")[0])
        oc = self.defn.get("object_const")          # AWIG-SW6E PART I: the object is a constant of the code (the attestation's 'engine'): its kind is the constant's own
        if oc:
            return self._clean(oc)
        p = self.defn.get("object_param")
        if p:
            return self._clean(p)
        return "record"        # no third thing and no named object: the act's own record

    def states_obj_kind(self):
        """[SW6E-KL-1] True when the definition itself states the kind of the object (an object constant, a derived name or an input that names it); False for the default 'the act's own record' that _obj_kind returns where the definition names no object, and for a hand region's operation (no kind of its own)."""
        return self.name not in HAND_REGION_OPS and bool(self.defn.get("object_derive") or self.defn.get("object_const") or self.defn.get("object_param"))

    def constant_template(self):
        """AWIG-SW6E PART LT-C: (kind, the template's text) when the definition derives its object from a template that names no input ('system:clock', TICK's; 'system:succession', ACCEPT-SUCCESSION's and REVOKE-SUCCESSION's; 'system:root-authority',
        HANDOVER's): every act of the operation has that one object. READ from the definition, never typed; None for any other definition (an input names the object, or the definition names none)."""
        od = self.defn.get("object_derive")
        tpl = od.get("tpl") if isinstance(od, dict) else None
        if not isinstance(tpl, str) or CONSTANT_HAS_INPUT.search(tpl) or ":" not in tpl:
            return None
        return self.obj_kind, tpl

    @staticmethod
    def _clean(s):
        s = norm(s)
        s = KIND_ALIAS.get(s, s)
        if s.endswith("-id"):
            s = s[:-3]
        return s

    def _tgt_kind(self):
        p = self.defn.get("target_param")
        if not p:
            return None, False
        k = TARGET_KIND_ALIAS.get(norm(p), norm(p))
        return k, (self.defn.get("params") or {}).get(p) != "required"

    def cites(self):
        out = []
        for x in [self.law] + list(self.defn.get("rules") or []) + [c.get("cite") for c in self.checks]:
            if x and x not in out:
                out.append(x)
        return out


class Pack(object):
    """The founding pack read by command: operations in pack order (then the held-world acts the operations side file adds), the rules, the openness grant record."""

    def __init__(self, path=PACK_PATH, side_ops_path=SIDE_OPS_PATH):
        with open(path, "rb") as fh:
            raw = fh.read()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self.path = path
        data = json.loads(raw.decode("utf-8"))
        self.data = data          # AWIG-SW6E PART LT: the law table's rows cite a record of the pack by its path (steps[i].records[j]) and by its hash
        self.ops, self.rules, self.grant = [], [], None
        for i, step in enumerate(data["steps"]):
            for j, r in enumerate(step["records"]):
                if r["action"] == "CREATE-OP":
                    pl = r["payload"]
                    self.ops.append(Op(pl["name"], pl["definition"], pl.get("tier", "ordinary"), "steps[%d].records[%d]" % (i, j)))
                elif r["action"] == "CREATE-RULE":
                    pl = r["payload"]
                    self.rules.append({"id": pl["rule_id"], "root": bool(pl.get("root")), "pos": "steps[%d].records[%d]" % (i, j), "payload": pl})
                elif r["action"] == "GRANT" and r["object"] == "grant:founding-openness":
                    self.grant = {"pos": "steps[%d].records[%d]" % (i, j), "payload": r["payload"]}
        names = [o.name for o in self.ops]
        self.side_extra, self.hand_ops = [], []
        if os.path.exists(side_ops_path):
            with open(side_ops_path, encoding="utf-8") as fh:
                for ln in fh.read().split("\n"):
                    if not ln.strip() or ln.startswith("#") or ln.startswith("id\t"):
                        continue
                    term = ln.split("\t")[1].split(" (")[0].strip()
                    if term in HAND_REGION_OPS:       # NOTE[CC11A] D12 an operation of the list whose one region is the founding rule's own, no grant per actor class beside it
                        if term not in self.hand_ops:
                            self.hand_ops.append(term)
                    elif term not in names and term not in self.side_extra and term not in EXTRA_OPS:       # NOTE[CC11A] D11 AMEND-OP has its own region (L21/AMEND-OP): a row for it adds no grant beside it
                        self.side_extra.append(term)
        for t in self.side_extra:
            self.ops.append(Op(t, {"law_cited": "CAP-IS-LAW"}, "owner", "operations side file", extra=True))
        for t in self.hand_ops:        # the tier is not read from the file; not owner-tier, as at the :9467 close (the three never joined AMEND-OP's object class)
            self.ops.append(Op(t, {"law_cited": HAND_REGION_OPS[t]}, "ordinary", "operations side file", extra=True))
        self.op_by_name = dict((o.name, o) for o in self.ops)
        self.code_regs = codereg.read()
        self.body_things = codereg.own_things()
        self.code_ops, self.code_listed, defs = [], [], {}
        for reg in self.code_regs:
            if reg["op"] is None:
                self.code_listed.append(("%s:%s" % (reg["file"], reg["line"]), "; ".join(reg["listed"])))
                continue
            d = codereg.definition_of(reg)
            d["code"] = "%s:%s" % (reg["file"], reg["line"])
            for w in (reg["op"],) + ((reg["action"][1],) if reg["action"][0] == "constant" and reg["action"][1] != reg["op"] else ()):
                if w not in defs:
                    defs[w] = d
                else:          # a second registration of the name: its inputs join, a different object or target is LISTED (the first stands: the file order)
                    for i in d["inputs"]:
                        if i not in defs[w]["inputs"]:
                            defs[w]["inputs"].append(i)
                    for c in d.get("rules") or reg["rules"]:
                        if c not in (defs[w].get("rules") or []):
                            defs[w].setdefault("rules", []).append(c)
                    if any(defs[w].get(k) != d.get(k) for k in ("object_param", "object_const", "object_derive", "target_param")):
                        self.code_listed.append((w, "registered twice with a different object or target (%s and %s): the first stands" % (defs[w]["code"], d["code"])))
            for w in (reg["op"],):
                defs[w].setdefault("rules", [])
                for c in reg["rules"]:
                    if c not in defs[w]["rules"]:
                        defs[w]["rules"].append(c)
            for k in ("object", "target", "action"):
                if reg[k][0] == "unread":
                    self.code_listed.append(("%s:%s" % (reg["file"], reg["line"]), "%s slot unread (%s): the object of the draft stands as R14 gives it" % (k, reg[k][1])))
        for w, d in sorted(defs.items()):
            o = self.op_by_name.get(w)
            if o is None:
                self.code_ops.append(Op(w, dict(d, law_cited=(d.get("rules") or [None])[0]), "ordinary", "the body's code " + d["code"], extra=True))
            elif o.extra:
                had = (o.obj_kind, o.tgt_kind)
                o.read_code(d)
                if "object_const" not in d and w not in HAND_REGION_OPS and (d.get("object_param") or d.get("object_derive") or d.get("target_param")):
                    self.code_listed.append((w, "the ledger's definition of the old act stands (kind %s); the code's object slot is %s, target %s: listed, not laid over it" % (had[0], d.get("object_param") or d.get("object_derive") or "-", d.get("target_param") or "-")))
        self.code_op_by_name = dict((o.name, o) for o in self.code_ops)

    def constitutional(self):
        return [r for r in self.rules if r["root"]]

    def constant_target_ops(self):
        """AWIG-SW6E PART LT-C [M1] (2): the operations of constant_objects whose target IS their object (R14: the definition names no target input), less the operations whose rule names a target class of its own (SUCCESSOR_TARGET_OPS: HANDOVER's successor, the
        human class). Read from the definitions and the generator's own list of target classes; no name typed here."""
        const = self.constant_objects()
        return [o.name for o in self.ops if o.name in const and o.tgt_kind is None and o.name not in SUCCESSOR_TARGET_OPS]

    def constant_objects(self):
        """AWIG-SW6E PART LT-C: {operation: (kind, name)} the constant object that each definition derives with no input, each a thing of its kind (Op.constant_template). The name is spelled as the side file spells a held thing, WITHOUT its kind prefix
        (as root-authority has always been spelled); where the pack holds that bare word as another word (the payload words 'clock' and 'succession' of TICK's and the succession operations' own derivations, which the chain births as things of the copy), one spelling would name two things,
        so the name stays as the pack births it ('system:clock')."""
        words = pack_words(self.data)
        out = {}
        for o in self.ops:
            c = o.constant_template()
            if c is not None:
                kind, tpl = c
                bare = tpl.partition(":")[2]
                out[o.name] = (kind, tpl if bare in words else bare)
        return out

    def law_rules(self):
        """The non-root rules the operations' checks cite, in the order of the pack."""
        cited = set()
        for o in self.ops:
            for c in o.checks:
                if c.get("cite"):
                    cited.add(c["cite"])
        root = set(r["id"] for r in self.constitutional())
        return [r for r in self.rules if r["id"] in cited and r["id"] not in root]

    def rule_text(self, rid):
        """The text of a rule of the pack, by command."""
        for r in self.rules:
            if r["id"] == rid:
                return r["payload"].get("text", "")
        return ""

    def outside_source_named(self, rid=FILTER_RULE):
        """True when the rule's own text names the outside source (NOTE[CC11A] D15): the actor axis of its region is read from this text, never written by hand."""
        return bool(SOURCE_PHRASE.search(self.rule_text(rid)))

    def z_packs(self):
        """The packs an amendment may not name (L23: no z row is amendable through the gate), read BY COMMAND as the protected_packs of the pack's rules, in the pack's order.
        NOTE[CC11A] D9 no other pack is listed as a z row by any frozen row, so none is written here by hand"""
        out = []
        for r in self.rules:
            for x in r["payload"].get("protected_packs") or []:
                if x not in out:
                    out.append(x)
        return out

    def law_cited_ids(self):
        out = []
        for o in self.ops:
            if not o.extra and o.law and o.law not in out:
                out.append(o.law)
        return out

    def list_ids(self):
        """THE LIST by command: the constitutional rules, the law's rules, the openness grant, the owner's regions, then every law_cited id not yet named."""
        ids = [r["id"] for r in self.constitutional()] + [r["id"] for r in self.law_rules()]
        ids += ["OPENNESS-GRANT", "L21-OWNER-REGIONS", SURVIVAL_ACT_RULE, SWITCH_RULE]       # NOTE[CC11A] D17 the two rules of the body's mode: the descent's rows and the switch the owner sets
        ids += [RECORD_LEVEL, STAMP_DEPTH, OWNER_SETTINGS]       # NOTE[CC11A] D21 the two settings' rules (archi :9604, :9606): the two floor rows and the owner-only row
        for x in self.law_cited_ids():
            if x not in ids:
                ids.append(x)
        return ids


# ---------------------------------------------------------------------------------------------------------------------------------- the law table (AWIG-SW6E PART LT)

LAW_TABLE_PATH = os.path.join(REPO, "planning", "method", "AWIG-LAW-TABLE-v0.1-2026-11-26.tsv")
LAW_COLUMNS = ("row", "name", "actor", "operation", "object", "target", "situation", "outcome", "cite", "law_path", "law_sha256", "old_site", "narrows", "members", "reason", "ruled_by")
ROW_RULE, ROW_CLASS, ROW_LISTED, ROW_NARROW = "RULE", "CLASS", "LISTED", "NARROW"
ROW_FOUNDS = "FOUNDS"          # AWIG-SW6E PART LT-E: the fifth kind of row: an operation, and the input that names the thing it founds (a founding word the pack's own definition lacks)
LAW_ROW_KINDS = (ROW_RULE, ROW_CLASS, ROW_LISTED, ROW_NARROW, ROW_FOUNDS)
OPENNESS_FAMILY = "OPENNESS-GRANT"          # the family of the openness rules: such a rule may be left out and never restated (PART LT [M1] (2))
WORLD_FORMS = (ROOT_WORLD, CHILD_WORLD, WORLD_2)          # the worlds a 'lists:' class may name: one world of the case world's own placement, never a list of things
PACK_PATH_FORM = re.compile(r"^steps\[(\d+)\]\.records\[(\d+)\]$")
# refusals of the table, by name
LAW_TABLE_MISSING = "law-table-missing"
LAW_BAD_ROW = "law-table-bad-row"
LAW_TEXT_MISSING = "law-text-missing"            # a row with no law text: no path, a path the pack does not hold, or a cite that is not the rule at the path
LAW_TEXT_MOVED = "law-text-moved"                # the record at the path no longer hashes to the row's law_sha256
LAW_NAMES_NOT_HELD = "law-names-not-held"        # a 'names:' class names a thing the law at its path does not name
TYPED_MEMBER = "typed-member"                    # a members cell that is no form the decider reads (a typed list beside 'lists:' or 'less:', a tier)
FOUNDING_HOLDS_NONE = "founding-holds-none"      # a 'founding:<operation>' class of an operation the pack holds no row of
OPERATION_UNKNOWN = "operation-unknown"
FOUNDS_INPUT_NOT_NAMED = "founds-input-not-named"          # AWIG-SW6E PART LT-E: a FOUNDS row whose input is no input the operation's own template names
FOUNDS_ALREADY_HELD = "founds-already-held"          # AWIG-SW6E PART LT-E: a FOUNDS row of an operation whose definition already holds a founding word (or a second FOUNDS row of one operation)
NARROWS_NOTHING = "narrows-nothing"              # a narrows cell naming a rule the generator does not write
LAW_RULE_LEFT_OUT = "law-rule-left-out"          # a law rule left out with no RULE row of the table citing the same law to replace it
OPENNESS_RESTATED = "openness-rule-restated"     # an openness rule may only be left out
RULE_BORN_TWICE = "rule-born-twice"              # a RULE row named as a rule the generator writes, with no narrows of its own name (a restatement says so)
# AWIG-SW6E PART LT-E: the founding word of a definition (the pack's own 'mints' and 'mints_from') and the one side line of a FOUNDS row: link mints <operation> <input>
FOUNDING_ATTRS = ("mints", "mints_from")
MINTS_WORD = FOUNDING_ATTRS[0]
TEMPLATE_INPUT = re.compile(r"\{(\w+)\}")
# AWIG-SW6E PART V-F: the four new forms of the table (the class of operations '*', the meet '<class>@<view>', the target '=', a CLASS row named as a view)
CLASS_OF_OPERATIONS = "*"                        # in the operation cell of a RULE row: the class of operations that the generator writes an openness rule for, read from the generator (Model.generic_ops, Model.actor_cats), never typed
TARGET_IS_OBJECT = "="                           # in the target cell: the target holds what the object holds (the object's twin on the target axis), met as the object is
OPENNESS_NAME = re.compile(r"^GRANT/\*/(" + "|".join(CATS) + ")$")
VIEW_NAMES = tuple(sorted(set(VIEW_OF_ACTOR_CLASS.values())))          # the views the generator makes: a CLASS row of the table may take the place of one (F-d)
CONSTANT_NOT_A_THING = "constant-object-not-a-thing"          # an operation of the class '*' whose definition holds a constant object that is no thing of the generator's model: a STOP to archi, never a thing typed in ([M1])

# AWIG-SW6E PART VIII (V2): the two words of a class row that follow the succession acts: 'chain-end:<start>;<designate>;<accept>;<clear>;<move>' lists the holder of the chain's end, 'chain-next:<the same five>' the accepted successor that stands.
# The cell names the start (an actor the pack makes) and four operations (each by its part in the fold); the cell is written as five small classes beside the class (CHAIN_ROLES), each listing its names, and the decider reads the fold from them (tools/constitution/loop.py).
CHAIN_END, CHAIN_NEXT = "chain-end", "chain-next"
CHAIN_FORMS = (CHAIN_END, CHAIN_NEXT)
CHAIN_ROLES = ("start", "designate", "accept", "clear", "move")          # the five parts of the cell, in the cell's order: the start, then the four operations of the fold
CHAIN_AUX = re.compile(r"^(.+)\.(chain-end|chain-next)\.(start|designate|accept|clear|move)$")          # the name of a part's class: <class>.<word>.<role>
CHAIN_NOT_HELD = "chain-name-not-held"          # a chain cell names a start that the pack makes no actor of, or an operation that neither the pack nor the code states
CHAIN_CLASS_REPLACED = ("OWNERS",)          # the classes of the generator that a chain row replaces the member rows of (its class row stands); any other class the generator writes is refused by name
GENERATOR_CLASSES = ("OWNERS", "RULE-MAKERS", "EXTERNAL-SENDERS")


# AWIG-SW6E PART CL-1: the form 'less:<first class>:<left-out class>' of a class row's members cell: the class holds what the first class holds at the act's line and the left-out class holds at none. The cell names two classes of the table and holds no member;
# it is written as two small classes beside the class, <class>.less.first and <class>.less.out, each listing the name of its class, and the decider reads the two names from them (tools/constitution/loop.py: Record.read_less_classes, Record.member). A left-out class that must hold
# a named thing and a chain word together is two rows that nest (the first class of the outer row is the inner row's class).
LESS = "less"
LESS_PARTS = ("first", "out")
LESS_AUX = re.compile(r"^(.+)\.less\.(first|out)$")          # the name of a part's class: <class>.less.<part>
# AWIG-SW6E PART 4 (sitting 1; archi :13381, :13394 [A1]): the form 'a class that is the MEET of two classes' (a class of the law table met with a view: a thing held by both, read at the act's line) is written as two small classes <class>.meet.first and <class>.meet.second, each listing the NAME of one class;
# and the form 'the things of an axis whose own rows state a named fact' as <class>.fact.word (the name of the word of a link row) and, where the fact names a value, <class>.fact.value. The class lists no member of its own in either form (tools/constitution/loop.py: Record.read_meet_classes, read_fact_classes, member).
MEET_PARTS = ("first", "second")
FACT_PARTS = ("word", "value")
MADE_BY_WORD = MADE_BY          # the word of the link rows that state who made a thing (C08's exclusion of a linked thing): the fact a 'less what a made' class reads
FACT_CLASS_PREFIX = "MADE-BY."          # the class of the things whose own rows state 'made by <the maker>': MADE-BY.<maker>


def meet_aux(cls, part):
    return "%s.meet.%s" % (cls, part)


def fact_aux(cls, part):
    return "%s.fact.%s" % (cls, part)


# AWIG-SW6E PART 4 SITTING 1b (archi :13464 to :13466; mtr :13482, :13483 (D)): the fact cell of the law table, and the two facts of each grant.
FACT_KIND = "fact"          # the members cell of a fact class: fact:<word> or fact:<word>:<value>; the one reader is fact_cell
SIGHT_PREFIX = "SIGHT"          # the second class of a meet of a view that the generator lists: SIGHT.<view tail> = the things the view lists, no kind class of the frame; the target axis takes the twin name + ".target"
FACT_FOUNDING = "founding"          # AWIG-SW6E PART 4 SITTING 2 (archi :13474 (a)): the fact of a rule that the founding established: the value law-text on each rule that the founding pack founds, laid-region on each rule block that the laying itself writes
FACT_ROOT_MARK = "root-mark"          # AWIG-SW6E PART 4 SITTING 2 (mtr :13485 gap 2): the root mark of a constitutional rule as a row of the word (archi's word root, spelled so because the name root is born twice already); the value is the root
FACT_TIER = "tier-of"          # AWIG-SW6E PART 4 SITTING 2 (archi :13470): the fact of an operation of the owner's tier: the value is the tier's thing, owner (the 94 operations of the pack state it as a nesting step; the generator lays this word on every one of the 118, so the scratch world and the copy read ONE spelling)
FOUNDING_LAW, FOUNDING_REGION = "law-text", "laid-region"          # the two values of the word founding (archi's closed list: law-text, region; the second is spelled laid-region because the name region is the act word of the region rows)
TIER_OWNER = "owner"          # the value of the word tier-of
FACT_VIEW_OF = "view-of"          # AWIG-SW6E PART 4 SITTING 2 (archi :13421: 'the view that the record gives the class of the draft\'s own actor axis'): the row of an actor class that gives its view (the class, the view); the reader of a draft's scope reads it, the generator's typed VIEW_OF_ACTOR_CLASS is laid once as these rows
FACT_LINK_WORDS = ("made-by", FACT_FOUNDING, FACT_ROOT_MARK, FACT_TIER, FACT_VIEW_OF)          # the words of the facts that the generator lays as link rows (a row of the operation or of the thing: its own): the chain's read-back reads each as the link it says; row_check.REGION_ACTS reads this tuple too (PART 4 SITTING 2: no typed copy)
REPLACED_TWIN = {"RULES.ordinary": "TGT.rules", "OWNER-TIER-OPS": "TGT.owner-tier-ops"}          # a class that the table replaces -> the target twin that the generator wrote beside it (the same condition, read on the target axis)
FACT_WORD = re.compile(r"^[A-Za-z][A-Za-z0-9.\-]*$")


_DECLARED = {}          # (path, size, mtime) of the law table -> the declared fact words


def declared_fact_words(path=None):
    """AWIG-SW6E PART 4 SITTING 2 (archi :13497 (a), (b)): ONE function returns the fact words that are DECLARED: the generator's own tuple of the words that its code lays (FACT_LINK_WORDS) and the words of the law table's fact cells ('fact:<word>[:<value>]'). Both chain tools read it (born_in_candidate.links_of, row_check.store_row_acts); no fact word is typed in either. The list is read from the declarations, never from the laid rows, so a link row of an undeclared word is still refused at step 3."""
    path = path or LAW_TABLE_PATH
    st = os.stat(path) if os.path.exists(path) else None
    key = (path, st.st_size, st.st_mtime_ns) if st else (path,)
    if key not in _DECLARED:
        words = list(FACT_LINK_WORDS)
        for r in law_table_rows(path):
            if r["row"] == ROW_CLASS and r["members"].partition(":")[0] == FACT_KIND:
                w = fact_cell(r["members"])[0]
                if w not in words:
                    words.append(w)
        _DECLARED[key] = tuple(words)
    return _DECLARED[key]


def fact_cell(cell):
    """AWIG-SW6E PART 4 SITTING 1b (mtr :13483 (D)): the one reader of the members cell 'fact:<word>' or 'fact:<word>:<value>' (cell is the whole members cell, spelled 'fact:...'): -> (word, value or None). Refused by name when it has more than two parts or a part that is no plain name. The law table's class rows and the generator's own operation classes both read the cell here."""
    head, _colon, rest = cell.partition(":")
    parts = rest.split(":")
    if head != FACT_KIND or len(parts) > 2 or not all(FACT_WORD.match(p) for p in parts):
        raise RulesRefused(TYPED_MEMBER, "a fact class holds 'fact:<word>' or 'fact:<word>:<value>', each a plain name (the cell is %r)" % cell, [cell])
    return parts[0], (parts[1] if len(parts) == 2 else None)
LESS_BAD = "less-class-refused"                # a 'less' class that names a class the table does not hold, a view, itself, or a cycle (a cell of the wrong shape, or a typed list, is TYPED_MEMBER)
LESS_CLASS_REPLACED = ()                       # a less class is always a new class: no class of the generator is replaced by one


def less_aux(cls, part):
    return "%s.less.%s" % (cls, part)


def less_cell(arg):
    """-> (first, out) the two class names of a 'less' cell; refused by name when the cell has not exactly two distinct non-empty names (a typed list of members has a separator no class name holds)."""
    names = arg.split(":")
    if len(names) != 2 or any(not n or re.search(r"[;,\s]", n) for n in names) or names[0] == names[1]:          # a cell of any other shape (one name, a typed list, an empty side) is no form the decider reads
        raise RulesRefused(TYPED_MEMBER, "a less cell holds two distinct class names, <first>:<left-out>, and no typed list of members: %r" % arg, [arg])
    return names[0], names[1]


# AWIG-SW6E PART RL-1B (archi :12344, :12360 [A1], [A2]; mtr :12314): THE TWO FORMS OF THE LAW TABLE THAT READ A BOUND AND A KIND AT THE WRITE.
# (a) THE BOUND, the form 'inside:<axis>:<ceiling class>[;<axis>:<ceiling class>...][|<box>...]' of a class row's members cell: the class holds a rule or a draft when, on EVERY axis one box names, the rule's OWN scope class on the axis is the same as or lies inside the ceiling
# class (a thing is a region of itself alone); a class of two boxes holds what either box holds. The cell is written as small classes beside the class, <class>.inside.<box>.<axis>, each on the NAMED AXIS and listing the name of its ceiling class; the decider reads the boxes from them and
# the scope of the draft from the draft's own rows at the act's line, by the one relation of two sets (tools/constitution/loop.py: Record.read_inside_classes, Record.member). The class lists no member: the writer lays no listing for it.
# (b) THE KIND, no new word: a 'less' or 'inside' row named as a class THE GENERATOR MAKES (RULES.ordinary, TGT.rules, DRAFTS.duty-in-bounds ...) takes the place of that class's generated list; the rest of the generator reads its own listing as before (the table holds no row for a class: the listing stands).
INSIDE = "inside"
BOX_SEP = "|"
INSIDE_AUX = re.compile(r"^(.+)\.inside\.(\d+)\.(\d+)$")          # the name of a part's class: <class>.inside.<box>.<axis>
INSIDE_BAD = "inside-class-refused"          # an 'inside' cell of the wrong shape, or one that names a ceiling no axis of the generator holds, or a class met with a view
HEADER_ONLY = "<a table that holds a header only>"          # the name of the empty table: no file stands for it
GENERATED_NAMES = {}          # the pack's sha256 -> the names of the classes that the generator itself makes (the generator run once over a table that holds a header only)


def ceiling_aux(cls, box, k):
    return "%s.inside.%d.%d" % (cls, box, k)


def ceiling_cell(arg):
    """-> [[(axis, ceiling class)]] the boxes of an 'inside' cell, in the cell's order; refused by name when a box names no axis or no class, names an axis twice, or when the cell holds no box. A class name may hold ':' (a thing's own name); the axis is what stands before the first ':'."""
    boxes = []
    for part in arg.split(BOX_SEP):
        box = []
        for pair in part.split(";"):
            axis, sep, cls = pair.partition(":")
            if not sep or not axis or not cls or re.search(r"[\s,|;]", axis) or re.search(r"[\s,|]", cls):
                raise RulesRefused(INSIDE_BAD, "an inside cell holds boxes of <axis>:<ceiling class> pairs joined by ';' (boxes by '|'), and no typed list of members: %r" % arg, [arg])
            if axis in [a for a, _ in box]:
                raise RulesRefused(INSIDE_BAD, "an inside box names the axis %s once: %r" % (axis, arg), [arg])
            box.append((axis, cls))
        boxes.append(box)
    return boxes


def chain_aux(cls, word, role):
    return "%s.%s.%s" % (cls, word, role)


def chain_cell(arg):
    """-> the five names of a chain cell, in CHAIN_ROLES order; refused by name when the cell has not five distinct non-empty names."""
    names = arg.split(";")
    if len(names) != len(CHAIN_ROLES) or any(not n for n in names) or len(set(names)) != len(names):
        raise RulesRefused(TYPED_MEMBER, "a chain cell holds five distinct names: <start>;<designate>;<accept>;<clear>;<move>: %r" % arg, [arg])
    return names


def pack_actor_names(pack):
    """The actors the pack's own rows make (their CREATE-ACTOR rows' object), by command."""
    return [rec.get("object") for step in pack.data["steps"] for rec in step["records"] if rec.get("action") == "CREATE-ACTOR" and rec.get("object")]


def pack_record_at(pack, path):
    """The record of the pack at a path of the form steps[i].records[j], or None."""
    m = PACK_PATH_FORM.match(path or "")
    if not m:
        return None
    try:
        return pack.data["steps"][int(m.group(1))]["records"][int(m.group(2))]
    except (IndexError, KeyError, TypeError):
        return None


def record_sha256(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _cells(cell):
    return [] if cell in ("", "-") else cell.split(";")


def world_of(cell):
    """AWIG-SW6E PART LT-A [M1] (1): the world a 'lists:' cell names, WITHOUT ITS KIND PREFIX, as the generator spells its own worlds ('lists:space:root' names the world 'root', R16's governed space). The prefix is taken off before the world is read against
    WORLD_FORMS and before it is written as the class's nesting source; any other spelling of a world stays as given, and a name that is no world stays refused."""
    for p in line_form.KIND_PREFIXES:
        if cell.startswith(p):
            return cell[len(p):]
    return cell


def law_table_rows(path=None):
    """-> [dict] the table's rows as written (header checked, shape checked, nothing resolved): '#' lines are notes, '-' is empty."""
    path = path or LAW_TABLE_PATH
    if path == HEADER_ONLY:          # PART RL-1B: the table that holds a header and nothing else (the generator alone)
        return []
    if not os.path.exists(path):
        raise RulesRefused(LAW_TABLE_MISSING, "the generator's input, the law table, is not at %s" % path, [path])
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    rows, header = [], False
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln.strip() or ln.startswith("#"):
            continue
        cells = ln.split("\t")
        if not header:
            if tuple(cells) != LAW_COLUMNS:
                raise RulesRefused(LAW_BAD_ROW, "line %d is not the table's header (%s)" % (n, ", ".join(LAW_COLUMNS)), [ln])
            header = True
            continue
        if len(cells) != len(LAW_COLUMNS):
            raise RulesRefused(LAW_BAD_ROW, "line %d has %d cells, not %d" % (n, len(cells), len(LAW_COLUMNS)), [ln])
        r = dict(zip(LAW_COLUMNS, cells))
        r["line"] = n
        if r["row"] not in LAW_ROW_KINDS:
            raise RulesRefused(LAW_BAD_ROW, "line %d has the row kind %r (RULE, CLASS, LISTED, NARROW or FOUNDS)" % (n, r["row"]), [ln])
        rows.append(r)
    if not header:
        raise RulesRefused(LAW_BAD_ROW, "the law table has no header line", [path])
    return rows


def law_listed(path=None):
    """-> {(scenario, step): reason}: the LISTED rows of the table (the loop's verdicts that differ from the scenario file's, each with its reason); gl1 reads its LISTED from here."""
    out = {}
    for r in law_table_rows(path):
        if r["row"] != ROW_LISTED:
            continue
        scn, sep, step = r["name"].partition(":")
        if not sep or not scn or not step or r["reason"] in ("", "-"):
            raise RulesRefused(LAW_BAD_ROW, "line %d: a LISTED row names a scenario and a step (L12:6) and holds its reason" % r["line"], [r["name"]])
        if (scn, step) in out:
            raise RulesRefused(LAW_BAD_ROW, "line %d: the LISTED row %s stands twice" % (r["line"], r["name"]), [r["name"]])
        out[(scn, step)] = r["reason"]
    return out


def founding_things(pack, operation):
    """The things the pack's own rows of an operation bear (their object), by command, in the pack's order."""
    out = []
    for step in pack.data["steps"]:
        for rec in step["records"]:
            if rec.get("action") == operation and rec.get("object") and rec["object"] not in out:
                out.append(rec["object"])
    return out


def _strings_of(x, out):
    if isinstance(x, str):
        out.append(x)
    elif isinstance(x, dict):
        for k, v in x.items():
            out.append(str(k))
            _strings_of(v, out)
    elif isinstance(x, list):
        for v in x:
            _strings_of(v, out)
    return out


def template_inputs(defn):
    """AWIG-SW6E PART LT-E: the inputs a definition's own object template names ('window:{window}' -> ['window']), read from the definition and never typed; [] when the definition derives no object from a template."""
    od = defn.get("object_derive")
    tpl = od.get("tpl") if isinstance(od, dict) else None
    return TEMPLATE_INPUT.findall(tpl) if isinstance(tpl, str) else []


def founds_rows(table):
    """AWIG-SW6E PART LT-E: the FOUNDS rows of a read table, in the table's order."""
    return [r for r in table if r["row"] == ROW_FOUNDS]


def generated_class_names(pack):
    """AWIG-SW6E PART RL-1B (b): the names of the classes the generator makes by itself: the generator run once over a table that holds a header only, kept by the pack's sha256. A 'less' or 'inside' row named as one of them takes that class's place."""
    key = pack.sha256
    if key not in GENERATED_NAMES:
        text, _model = generate(pack, HEADER_ONLY)
        GENERATED_NAMES[key] = frozenset(ln.split("\t")[1] for ln in text.split("\n") if ln.startswith("class\t"))
    return GENERATED_NAMES[key]


def read_law_table(path=None, pack=None):
    """-> [dict] the table's rows, every one resolved against the pack: its law text found at its path and its hash equal (a row that cites none, or whose text has moved, is REFUSED BY NAME), a 'names:' class holding only names the law names,
    a 'lists:' class naming one world and nothing typed, a 'founding:' class of an operation the pack holds rows of, an operation the pack or the code states. Refuses; never repairs."""
    pack = pack or Pack()
    rows = law_table_rows(path)
    seen = set()
    founded_ops = set()
    for r in rows:
        where = "line %d (%s %s)" % (r["line"], r["row"], r["name"])
        if r["row"] == ROW_LISTED:
            continue
        if r["name"] in ("", "-") or (r["row"], r["name"]) in seen:
            raise RulesRefused(LAW_BAD_ROW, "%s: a row names itself once" % where, [r["name"]])
        seen.add((r["row"], r["name"]))
        for c in ("actor", "operation", "object", "target", "situation", "outcome"):
            if DENY_WORDS.search(r[c]):
                raise RulesRefused(DENY_ROW, "%s: a word of refusal in the cell %s (L4)" % (where, c), [r[c]])
        rec = pack_record_at(pack, r["law_path"])
        if r["cite"] in ("", "-") or r["law_path"] in ("", "-") or r["law_sha256"] in ("", "-"):
            raise RulesRefused(LAW_TEXT_MISSING, "%s cites no law text (cite, law_path and law_sha256 are required)" % where, [r["name"]])
        if rec is None:
            raise RulesRefused(LAW_TEXT_MISSING, "%s: the pack holds no record at %s" % (where, r["law_path"]), [r["name"], r["law_path"]])
        rid = (rec.get("payload") or {}).get("rule_id")
        if rid is not None and rid != r["cite"]:
            raise RulesRefused(LAW_TEXT_MISSING, "%s: the record at %s is the rule %s, not %s" % (where, r["law_path"], rid, r["cite"]), [r["name"], r["law_path"]])
        if record_sha256(rec) != r["law_sha256"]:
            raise RulesRefused(LAW_TEXT_MOVED, "%s: the record at %s hashes to %s, not the row's %s" % (where, r["law_path"], record_sha256(rec), r["law_sha256"]), [r["name"], r["law_path"]])
        if r["row"] == ROW_NARROW:
            if not _cells(r["narrows"]):
                raise RulesRefused(LAW_BAD_ROW, "%s: a NARROW row names the rules it leaves out" % where, [r["name"]])
        elif r["row"] == ROW_RULE:
            if "-" in (r["actor"], r["operation"], r["object"]) or r["outcome"] != "permit":
                raise RulesRefused(LAW_BAD_ROW, "%s: a RULE row names an actor, an operation, an object and the outcome permit" % where, [r["name"]])
            if r["operation"] != CLASS_OF_OPERATIONS and r["operation"] not in pack.op_by_name and r["operation"] not in pack.code_op_by_name:          # F-a: '*' is the class of operations, read at the laying
                raise RulesRefused(OPERATION_UNKNOWN, "%s: neither the pack nor the code states the operation %s" % (where, r["operation"]), [r["name"], r["operation"]])
            for pair in _cells(r["situation"]):
                if "=" not in pair or pair.startswith("=") or pair.endswith("="):
                    raise RulesRefused(LAW_BAD_ROW, "%s: a situation is axis=value pairs joined by ';'" % where, [pair])
        elif r["row"] == ROW_FOUNDS:          # PART LT-E: the operation and the input that names the thing it founds; the other cells say nothing
            if r["operation"] in ("", "-") or r["object"] in ("", "-") or any(r[c] != "-" for c in ("actor", "target", "situation", "outcome", "narrows", "members")):
                raise RulesRefused(LAW_BAD_ROW, "%s: a FOUNDS row names an operation and an input (object) and no other cell" % where, [r["name"]])
            op_ = pack.op_by_name.get(r["operation"])
            if op_ is None:
                raise RulesRefused(OPERATION_UNKNOWN, "%s: the pack holds no definition of the operation %s" % (where, r["operation"]), [r["name"], r["operation"]])
            if any(k in op_.defn for k in FOUNDING_ATTRS) or r["operation"] in founded_ops:
                raise RulesRefused(FOUNDS_ALREADY_HELD, "%s: the operation %s already holds a founding word" % (where, r["operation"]), [r["name"], r["operation"]])
            founded_ops.add(r["operation"])
            if r["object"] not in template_inputs(op_.defn):
                raise RulesRefused(FOUNDS_INPUT_NOT_NAMED, "%s: the template of %s names no input %r (it names %s)" % (where, r["operation"], r["object"], ", ".join(template_inputs(op_.defn)) or "none"), [r["name"], r["object"]])
        elif r["row"] == ROW_CLASS:
            kind, sep, arg = r["members"].partition(":")
            if r["name"].startswith("VIEW.") and (r["name"] not in VIEW_NAMES or kind != "lists"):          # F-d: a view is the root's things by 'lists:<world>' and no other form; a name that is no view of the generator is none
                raise RulesRefused(TYPED_MEMBER if r["name"] in VIEW_NAMES else LAW_BAD_ROW, "%s: a class named as a view (%s) is one of the generator's views and holds 'lists:<world>' and nothing typed" % (where, ", ".join(VIEW_NAMES)), [r["name"], r["members"]])
            if not sep or not arg:
                raise RulesRefused(TYPED_MEMBER, "%s: a class holds 'lists:<world>', 'names:<a>;<b>', 'founding:<operation>', 'chain-end:<cell>', 'chain-next:<cell>' or 'less:<first class>:<left-out class>' or 'inside:<axis>:<ceiling class>', and no other form" % where, [r["members"]])
            if kind == "lists":
                if world_of(arg) not in WORLD_FORMS:
                    raise RulesRefused(TYPED_MEMBER, "%s: 'lists:' names one world (%s) and holds no typed member: %r" % (where, ", ".join(WORLD_FORMS), arg), [r["members"]])
            elif kind == "names":
                held = _strings_of(rec, [])
                missing = [x for x in arg.split(";") if not x or not any(re.search(r"(?<![\w.:-])%s(?![\w.:-])" % re.escape(x), h) for h in held)]
                if missing:
                    raise RulesRefused(LAW_NAMES_NOT_HELD, "%s: the law at %s does not name %s" % (where, r["law_path"], ", ".join(repr(x) for x in missing)), missing)
            elif kind == "founding":
                if not founding_things(pack, arg):
                    raise RulesRefused(FOUNDING_HOLDS_NONE, "%s: the pack holds no row of the operation %s" % (where, arg), [arg])
            elif kind in CHAIN_FORMS:          # PART VIII (V2): the start an actor of the pack, each of the four a stated operation, all refused by name; the class a generator class only where its member rows are replaced
                cell = chain_cell(arg)
                if cell[0] not in pack_actor_names(pack):
                    raise RulesRefused(CHAIN_NOT_HELD, "%s: the pack makes no actor %r (the start of a chain cell)" % (where, cell[0]), [cell[0]])
                for op_ in cell[1:]:
                    if op_ not in pack.op_by_name and op_ not in pack.code_op_by_name:
                        raise RulesRefused(CHAIN_NOT_HELD, "%s: neither the pack nor the code states the operation %r (a chain cell)" % (where, op_), [op_])
                if (r["name"] in GENERATOR_CLASSES and r["name"] not in CHAIN_CLASS_REPLACED) or CHAIN_AUX.match(r["name"]) or r["name"].startswith(("VIEW.", "CAT.", "OBJ.", "TGT.")):
                    raise RulesRefused(LAW_BAD_ROW, "%s: a chain class is a new class or a class whose member rows the generator replaces (%s)" % (where, ", ".join(CHAIN_CLASS_REPLACED)), [r["name"]])
            elif kind == LESS:          # PART CL-1: two classes of this table (read below, once every class row is known); the class a new class beside the generator's
                less_cell(arg)
                if r["name"] in GENERATOR_CLASSES or CHAIN_AUX.match(r["name"]) or LESS_AUX.match(r["name"]) or INSIDE_AUX.match(r["name"]) or r["name"].endswith(".target") or r["name"].startswith(("VIEW.", "CAT.")) \
                        or (r["name"].startswith(("OBJ.", "TGT.")) and r["name"] not in generated_class_names(pack)):          # PART RL-1B (b): a class the generator makes (RULES.ordinary, TGT.rules) takes the place of its generated list; a view, a category, an owner's class and a part of a cell never
                    raise RulesRefused(LESS_BAD, "%s: a less class is a new class of the table or a class the generator makes (it takes that list's place), never a view, a twin or a part of a cell" % where, [r["name"]])
            elif kind == INSIDE:          # PART RL-1B (a): the boxes of the cell (read below against the classes the generator makes)
                ceiling_cell(arg)
                if r["name"] in GENERATOR_CLASSES or CHAIN_AUX.match(r["name"]) or LESS_AUX.match(r["name"]) or INSIDE_AUX.match(r["name"]) or r["name"].endswith(".target") or r["name"].startswith(("VIEW.", "CAT.")) \
                        or (r["name"].startswith(("OBJ.", "TGT.")) and r["name"] not in generated_class_names(pack)):
                    raise RulesRefused(INSIDE_BAD, "%s: an inside class is a new class of the table or a class the generator makes (it takes that list's place), never a view, a twin or a part of a cell" % where, [r["name"]])
            elif kind == FACT_KIND:          # AWIG-SW6E PART 4 SITTING 1b (mtr :13483 (D)): a fact class of the table, read by fact_cell (the one reader); another spelling is refused by the else below
                fact_cell(r["members"])
                if r["name"] in GENERATOR_CLASSES or CHAIN_AUX.match(r["name"]) or LESS_AUX.match(r["name"]) or INSIDE_AUX.match(r["name"]) or r["name"].startswith(("VIEW.", "CAT.", "OBJ.", "TGT.")):
                    raise RulesRefused(LAW_BAD_ROW, "%s: a fact class is a new class of the table, never a view, a category, a generator class or a part of a cell" % where, [r["name"]])
            else:
                raise RulesRefused(TYPED_MEMBER, "%s: the members form %r is none the decider reads" % (where, kind), [r["members"]])
    class_names = set(r["name"] for r in rows if r["row"] == ROW_CLASS)
    less_rows = dict((r["name"], less_cell(r["members"].partition(":")[2])) for r in rows if r["row"] == ROW_CLASS and r["members"].partition(":")[0] == LESS)          # PART CL-1: class -> (first, left-out)
    for name, (first_, out_) in less_rows.items():
        where = "the less class %s" % name
        for x in (first_, out_):
            if (x not in class_names and x not in generated_class_names(pack)) or x.startswith("VIEW.") or x == name:          # PART RL-1B (b): a class the generator makes may be named (the kind class OBJ.rule, RULES.constitutional)
                raise RulesRefused(LESS_BAD, "%s: %r is no class of this table that a less class can name (a view is met by '@', never named; a class does not leave itself out)" % (where, x), [name, x])
        seen_, todo_ = set(), [name]          # a cycle: the class is reached again by following the first and the left-out class through less rows
        while todo_:
            c_ = todo_.pop()
            for x in less_rows.get(c_, ()):
                if x == name:
                    raise RulesRefused(LESS_BAD, "%s: the class leaves a class out that reaches it again (a cycle)" % where, [name])
                if x not in seen_:
                    seen_.add(x)
                    todo_.append(x)
    for r in rows:          # F-a, F-b, F-c: the new forms of a RULE row, each read against the classes the table declares
        if r["row"] != ROW_RULE:
            continue
        where = "line %d (%s %s)" % (r["line"], r["row"], r["name"])
        star = r["operation"] == CLASS_OF_OPERATIONS
        view_of_actor = VIEW_OF_ACTOR_CLASS.get(r["actor"], "VIEW.human")
        if "@" in r["object"]:
            cls, _a, v = r["object"].partition("@")
            if cls not in class_names or "VIEW." + v != view_of_actor:
                raise RulesRefused(LAW_BAD_ROW, "%s: an object '<class>@<view>' names a class of this table and the view of the row's actor (%s)" % (where, view_of_actor), [r["object"]])
        if r["target"] == TARGET_IS_OBJECT and not ("@" in r["object"] or r["object"] in class_names):
            raise RulesRefused(LAW_BAD_ROW, "%s: a target '=' needs an object that is a class of this table (or its '@' meet): only such a class has a twin on the target axis" % where, [r["object"]])
        if star:
            c = r["actor"].partition("CAT.")[2] if r["actor"].startswith("CAT.") else ""
            if r["name"] != "GRANT/*/%s" % c or not OPENNESS_NAME.match(r["name"]) or r["narrows"] != r["name"]:
                raise RulesRefused(LAW_BAD_ROW, "%s: a row over the class of operations is named GRANT/*/<actor class> for the actor class CAT.<class> and restates itself (its narrows cell is its name)" % where, [r["name"], r["narrows"]])
            if "@" not in r["object"] or r["target"] != TARGET_IS_OBJECT or r["cite"] != OPENNESS_FAMILY or _cells(r["situation"]):
                raise RulesRefused(LAW_BAD_ROW, "%s: a row over the class of operations has an object '<class>@<view>', the target '=', the cite %s and no situation of its own" % (where, OPENNESS_FAMILY), [r["name"]])
        elif "*" in r["name"]:
            raise RulesRefused(LAW_BAD_ROW, "%s: a name with '*' belongs to a row over the class of operations" % where, [r["name"]])
    return rows


def things_in_world(model, world):
    """The things of the case world that lie in a world (the chain of nesting links reaches it): what a 'lists:<world>' class holds."""
    below = Links(model.nest).under(world)
    unplaced = world == ROOT_WORLD          # NOTE[SW6E-PV-G] (archi :12174 (B), mtr [M1]): a thing that no row places lies in the root, core by default; a thing that the generator declares outside (OUTSIDE_VIEW and the z things: no placing row, kept out of every view but the OS's) stays out, and is raised to archi
    return [x for x in model.object_things if rq.holds(below, frozenset([x])) or (unplaced and x not in model.nest and x not in model.outside)]


# ---------------------------------------------------------------------------------------------------------------------------------- the model of the world and the generator

class Model(object):
    """Everything the side file and the generated cases are written from: the pack's operations and rules and the hand content above."""

    def __init__(self, pack):
        self.pack = pack
        self.ops = pack.ops
        self.generic_ops = [o for o in self.ops if o.name not in OWNER_ONLY_OPS and o.name not in HAND_REGION_OPS and o.name != "REVIEW"]      # NOTE[CC11A] D18 REVIEW's grant is born as SOP's boxes, its first and only rows
        self.hand_ops = [o for o in self.ops if o.name in HAND_REGION_OPS]
        self.owner_tier_ops = [o.name for o in self.ops if o.tier == "owner"]
        self.kinds = []
        for o in self.ops:
            if o.name in HAND_REGION_OPS:          # AWIG-SW6E PART I: a hand region's operation names its sets in its own rule, never a kind of its own
                continue
            for k in (o.obj_kind, o.tgt_kind):
                if k and k not in self.kinds:
                    self.kinds.append(k)
        for k in ("entity", "record", "system"):
            if k not in self.kinds:
                self.kinds.append(k)
        self.members = {}
        for k in self.kinds:
            self.members[k] = [k + "-a", k + "-z"] + [x for x in HAND_MEMBERS.get(k, [])]
        self.constants = {}          # AWIG-SW6E PART LT-C: {operation: (kind, name)} the constant object that each definition derives with no input, read from the pack; each is a thing of its kind
        for w, c in pack.constant_objects().items():
            if c[0] in self.members:
                self.constants[w] = c
                if c[1] not in self.members[c[0]]:
                    self.members[c[0]].append(c[1])
        for o in self.ops:          # AWIG-SW6E PART I: the constant a code operation's record names (the attestation's engine) is a thing of its kind
            c = o.defn.get("object_const")
            if c and o.obj_kind in self.members and c not in self.members[o.obj_kind]:
                self.members[o.obj_kind].append(c)
        self.z_packs = pack.z_packs()
        for z in self.z_packs:         # the z packs are things of the name kind (the pack names), so the class that leaves them out is visible in the rows
            if z not in self.members["name"]:
                self.members["name"].append(z)
        # NOTE[CC11A] D20 the placement of the case world's packs, its world w1 and the views of the act's climb: one nesting link each (L14: no hanging thing; R16: everything else is nested in the root)
        self.nest = {}
        for x in self.members["name"]:
            self.nest[x] = [PACK_WORLDS.get(x, ROOT_WORLD)]
        self.nest[CHILD_WORLD] = [ROOT_WORLD]
        self.nest[WORLD_2] = [ROOT_WORLD]
        for child, parent in zip(VIEW_CLIMB, VIEW_CLIMB[1:]):
            self.nest[child] = [parent]
        self.nest[VIEW_OFF] = [VIEW_CLIMB[-1]]
        self.nest[VIEW_CLIMB[-1]] = [ROOT_WORLD]
        for x, w in ACT_WORLDS.items():           # NOTE[CC11A] D27 the acts' placement (the stamp depth and the record level FOR A REGION read the acts by world)
            self.nest[x] = [w]
        # AWIG-SW6E PART I (archi :11776 (1) (3), :11782 (1)): the body's own operations and the things its own acts name are the creator's assertions, nested in the root (the body's links in the root, design/79 word 13); each operation's inputs are input
        # rows nested with EM in the operation (the form of the shed's input rows); every actor, and the act's own record, lies in the root (R16: everything else is nested in the root)
        self.code_names = sorted(set(r["op"] for r in pack.code_regs if r["op"]))
        self.body_things = sorted(set(pack.body_things) | set(self.code_names))
        self.input_things = {}
        for w in self.code_names:
            o = pack.op_by_name.get(w) or pack.code_op_by_name.get(w)
            for i in (o.inputs if o is not None else []):
                self.input_things["%s.in.%s" % (w, i)] = w
        for x in self.body_things:
            self.nest[x] = [ROOT_WORLD]
        for x, w in self.input_things.items():
            self.nest[x] = [w]
        for a in [a for c in CATS for a in ACTORS_BY_CAT[c]] + NO_CLASS_ACTORS + OUTSIDE_SOURCES:
            self.nest.setdefault(a, [ROOT_WORLD])
        self.nest.setdefault(THE_RECORD, [ROOT_WORLD])
        self.body_only = set()          # the body's things that no list of the case world already held: held by the OS's view only (set below, beside the object things)
        self.sources = {PACKS_NOT_Z: ROOT_WORLD, PACKS_W1: CHILD_WORLD, PACKS_W2: WORLD_2, PACKS_ROOT: ROOT_WORLD, ACTS_W1: CHILD_WORLD, ACTS_W2: WORLD_2}       # the classes by world: each class's nesting source (its definition row)
        self.draft_sources = dict((c, w) for c, (op, w) in DELEGATION_CLASSES.items())      # NOTE[CC11A] D23 D27 the delegation classes by world (a definition row each)
        self.root_rule_ids = [r["id"] for r in pack.constitutional()]
        self.ordinary_rule_ids = [r["id"] for r in pack.rules if not r["root"]] + list(ORDINARY_RULE_DRAFTS) + ["rule-a", "rule-z"]
        self.actor_class = {}
        for c in CATS:
            for a in ACTORS_BY_CAT[c]:
                self.actor_class[a] = c
        self.all_actors = [a for c in CATS for a in ACTORS_BY_CAT[c]]
        self.specials = list(CASE_THINGS) + ["SYSTEM", THE_RECORD, "nowhere", "secret-value-s1"]
        self.object_things = []
        for k in self.kinds:
            for m in self.members[k]:
                self._add_obj(m)
        for x in list(CASE_ACTS) + list(CASE_THINGS) + [THE_RECORD, "nowhere", "secret-value-s1"]:
            self._add_obj(x)
        for x in self.root_rule_ids + self.ordinary_rule_ids + self.owner_tier_ops:
            self._add_obj(x)
        for x in self.all_actors + NO_CLASS_ACTORS + OUTSIDE_SOURCES:
            self._add_obj(x)
        for x in self.body_things + sorted(self.input_things):          # AWIG-SW6E PART I: a thing the case world's lists already hold keeps its view; a thing only the body's code names is held by the OS's own view
            if x not in self.object_things:
                self.body_only.add(x)
            self._add_obj(x)
        self.outside = set(OUTSIDE_VIEW) | set(k + "-z" for k in self.kinds)
        self.view_members = {}
        self.founding_sets = founding_kind_classes(pack)          # NOTE[FR1D] each founding rule's sets hold a LIST of kind classes
        frame_kcs = set(kc for kcs in self.founding_sets.values() for kc in kcs)
        self.own_kind_classes = dict((k, KIND_CLASS_PREFIX + k) for k in sorted(set(o.obj_kind for o in self.ops if o.states_obj_kind() and o.obj_kind)) if KIND_CLASS_PREFIX + k not in frame_kcs and k not in SET_KIND_CLASS)          # [SW6E-KL-1] the kind class of EVERY operation's object kind that the frame of kinds does not hold, read from the definitions (Op.obj_kind), never typed for one operation
        self.set_kind_class = dict(SET_KIND_CLASS, **self.own_kind_classes)
        for v in sorted(set(VIEW_OF_ACTOR_CLASS.values())):
            self.view_members[v] = [x for x in self.object_things if v == SYSTEM_VIEW or (x not in self.outside and x not in self.body_only)] + [kc for kcs in self.founding_sets.values() for kc in kcs] + list(self.own_kind_classes.values())          # NOTE[FR1A] the classes of the frame of kinds stand in every view; [SW6E-KL-1] so do the kind classes of the operations' object kinds (held by step 1, no thing row)
        self.made_by = dict(MADE_BY_LINKS)

    def things_in_root(self, axis):
        """AWIG-SW6E PART I: every thing that lies in the root (archi :11777 (1)): the things of the axis whose chain of nesting links reaches the root, the things the copy places on the axis AT THE FOUNDING (a thing born later by an act is listed as not covered)."""
        below = Links(self.nest).under(ROOT_WORLD)
        pool = list(self.object_things) if axis == "object" else list(self.object_things) + ["SYSTEM"]
        out = []
        for x in pool:
            if x not in out and rq.holds(below, frozenset([x])):
                out.append(x)
        return out

    def condition_members(self, cls):
        """AWIG-SW6E PART I (archi :11777): the members of a class of a real rule that is told by a CONDITION (CONDITION_CLASSES), made from the condition and never typed."""
        axis, _words = CONDITION_CLASSES[cls]
        if cls in ("ACTIVITIES", "TGT.activities"):
            return self.things_in_root(axis)
        if cls == "OBJ.record":
            return self.with_kind_class(NO_OBJECT_KIND)
        nature = NATURE_OF_CLASS[cls]
        return [x for x in self.specials if CASE_THINGS.get(x) == nature]

    def _add_obj(self, x):
        if x not in self.object_things:
            self.object_things.append(x)

    @staticmethod
    def actor_cats(op):
        """The actor classes the operation's regions are written for: every category, or the ones the successor axis leaves (ACCEPT-SUCCESSION: the human class)."""
        return ACTOR_CATS_OF.get(op.name, CATS)

    def with_kind_class(self, kind):
        """-> the things of the kind and, for a kind of SET_KIND_CLASS, its kind class after them: a member line of its own, never a thing row, never in members[kind] (which would give the class thing rows and a second entry in VIEW.*)."""
        return list(self.members[kind]) + ([self.set_kind_class[kind]] if kind in self.set_kind_class else [])

    # the classes of each axis -------------------------------------------------------------------------------------------------

    def object_class(self, op):
        if op.name in RULE_OBJECT_OPS:       # NOTE[CC11A] D7 the rule-making region's object class is the rules that are not constitutional (L23), a smaller class, so M-08/M-21/M-22 lie outside it
            return "RULES.ordinary", self.ordinary_rule_ids
        if op.name == "AMEND-PACK":
            return PACKS_NOT_Z, self.packs_not_z()
        if op.name == "DESIGNATE-SUCCESSOR":       # NOTE[CC11A] D13 the successor is the object, and the successor is the human class
            return SUCCESSOR_OBJECT_CLASS, list(ACTORS_BY_CAT["human"])
        return "OBJ." + op.obj_kind, self.with_kind_class(op.obj_kind)

    def packs_of(self, world, less_z=True):
        """The packs whose chain of nesting links passes through the world (NOTE[CC11A] D20: a class by world, archi :9610 (1)), less the z packs unless asked."""
        below = Links(self.nest).under(world)
        return [x for x in self.members["name"] if rq.holds(below, frozenset([x])) and not (less_z and x in self.z_packs)]

    def packs_not_z(self):
        return self.packs_of(ROOT_WORLD)

    def target_class(self, op):
        okind = op.obj_kind
        if op.name in RULE_OBJECT_OPS:
            return "TGT.rules", self.ordinary_rule_ids
        if op.name == "AMEND-PACK":
            return TGT_PACKS_NOT_Z, self.packs_not_z()
        if op.name in SUCCESSOR_TARGET_OPS:
            return HANDOVER_TARGET_CLASS, list(ACTORS_BY_CAT["human"])
        if op.tgt_kind is None:
            return "TGT." + okind, self.with_kind_class(okind)
        if op.tgt_optional:
            mem = list(self.members[okind]) + [m for m in self.members[op.tgt_kind] if m not in self.members[okind]]
            return "TGT.%s+%s" % (okind, op.tgt_kind), mem
        return "TGT." + op.tgt_kind, self.with_kind_class(op.tgt_kind)


def value_of_class(name):
    """The value a class takes on members-told-by, by archi's list (:10460, :10468): by listing for OWNERS, RULE-MAKERS, every FOUNDING.* set and its target twin and each role class; by condition for every other class."""
    return SET_BY_LISTING if (name in SET_BY_LISTING_EXACT or name.startswith(SET_BY_LISTING_PREFIXES)) else SET_BY_CONDITION


class SideBuilder(object):
    """Accumulates the rows of the side file in order."""

    def __init__(self, fixtures=()):
        self.rows = []
        self.fixtures = frozenset(fixtures)      # NOTE[TF1B2] the names of the case lists: each of their thing rows is marked, by name and never by site
        self.listed = set()          # PART VIII (V2): the classes whose members are told by listing though their name is no name of the generator's list (a chain class and the classes of its cell)

    def add(self, kind, name, axis="-", value="-", note="-"):
        if kind == "thing" and note == "-" and name in self.fixtures:
            note = CASE_FIXTURE
        self.rows.append((kind, name, axis, value, note))
        if kind == "class":
            self.rows.append(("link", VALUE_RELATION, name, SET_BY_LISTING if name in self.listed else value_of_class(name), "-"))          # R1: the class's ONE value, the next row of the file

    def text(self, header):
        lines = ["\t".join(SIDE_COLUMNS)] + ["# " + h for h in header]
        lines += ["\t".join(r) for r in self.rows]
        return "\n".join(lines) + "\n"


def view_of(model, actor_value):
    """The view of the actor an axis value names: a class of actors, or one actor by its category; the human view otherwise."""
    if actor_value in VIEW_OF_ACTOR_CLASS:
        return VIEW_OF_ACTOR_CLASS[actor_value]
    cat = model.actor_class.get(actor_value)
    return VIEW_OF_ACTOR_CLASS["CAT." + cat] if cat else "VIEW.human"


class Links(object):
    """The relationship rows the bounds read (NOTE[CC11A] D20): the nesting links {member: [containers]} (W13; a thing may lie in several worlds) and the nesting source of each class by world {class: world}."""

    def __init__(self, nest=None, source=None):
        self.nest, self.source = nest or {}, source or {}
        self._kids, self._below = None, {}

    def add(self, relation, obj, target):
        if relation == NESTING_LINK:
            self.nest.setdefault(obj, [])
            if target not in self.nest[obj]:
                self.nest[obj].append(target)
            self._kids, self._below = None, {}
        elif relation == NESTING_SOURCE:
            self.source[obj] = target

    def under(self, world):
        """The things whose chain of nesting links passes through the world, the world itself left out (T-B-030's shape; NESTING IS TRANSITIVE, W13). NOTE[SW6E-M3] the walk is the one walk, called: region_store.chain_reach, downward from the world."""
        if world not in self._below:
            if self._kids is None:
                self._kids = {}
                for child, parents in self.nest.items():
                    for parent in parents:
                        self._kids.setdefault(parent, []).append(child)
            self._below[world] = frozenset(rs.chain_reach([world], lambda x: self._kids.get(x, ()), down=True)) - frozenset([world])
        return self._below[world]


def links_of_rows(rows):
    """Links from side rows (kind, name, axis, value, note[, line])."""
    out = Links()
    for r in rows:
        if r[0] == "link":
            out.add(r[1], r[2], r[3])
    return out


def bounds_of(scope, members, model, links):
    """-> (sight, sop, l07, pack, duty, delegation): whether a draft carries each constitutional bound IN ITS OWN AXES (archi :9585 (2); NOTE[CC11A] D18, D20, D21, D23). `scope` is the draft's {axis: class or thing};
    `members(axis, value)` the set a class or thing holds as the rows declare it; `links` the nesting links and the classes' nesting sources. Every reading of a class against a class is a call to region_query.relation
    (rule 11: C11, a class a region on one axis; X within Y when the word is equal or inside).
    SIGHT-IS-LAW: the object axis is written within the things the actor class's view holds (design/79 section 9). SOP: a draft about REVIEW has an actor axis that excludes the maker of the object (C08's exclusion of a linked thing).
    L07: a draft about a succession has its successor axis in the human class. PACK-SCOPE (archi :9610 (3), :9631 (3)): a draft about AMEND-PACK has its object class written BY WORLD (a nesting source S, every member lying
    in S through its chain of links), holds no z pack (L23), and S lies within the object class of the region that holds the decider's decision act: at install the decide-rule region's, every world under the root, and for
    a delegate its own delegation region's, read by L4 at its decision. A DELEGATION (a draft over decide-rule) carries the four bounds by construction (archi :9631 (2): they travel inside it); its own clause, the
    fifth, is read on the classes by class_sets. duty (archi :9604 (3), :9631 (4)): None for a draft that is no duty row; for a duty row (a scope on sit.record-level or sit.stamp-depth) True when its actor is the body,
    its operation the setting's act and its class lies within the ceiling (obligations only add, so no draft goes below the floor), else False."""
    holds = rq.holds          # NOTE[CC11A] D25 rule 11: the one predicate of region_query (segment 0): A holds B, or A is B
    inside = scope["object"] in getattr(model, "inside_classes", ())          # NOTE[SW6E-GC1] a draft whose object is an 'inside' class (the owner's setting, read by its ceilings): the class lists no member, so the generator reads it as the one thing it names
    if scope["operation"] == "DECIDE-DRAFT":
        return True, True, True, True, (True if inside else None), True          # NOTE[SW6E-GC1] archi :12568: a draft over an inside class (a setting) is OWNER-ONLY: it lies in the owner's SETTINGS class and in neither class of the decide-rule region nor of a delegate
    obj = frozenset(members("object", scope["object"]))
    sight = True if inside else holds(frozenset(model.view_members[view_of(model, scope["actor"])]), obj)          # the class is a region of the object axis, laid by its ceilings, never a thing a view holds: its sight is the ceilings' (read by the decider)
    sop = True
    if scope["operation"] == "REVIEW":
        actors = frozenset(members("actor", scope["actor"]))
        sop = not any(holds(actors, frozenset([maker])) and holds(obj, frozenset([thing])) for thing, maker in MADE_BY_LINKS)
    l07 = True
    axis = SUCCESSOR_OPS.get(scope["operation"])
    if axis:
        l07 = holds(frozenset(ACTORS_BY_CAT["human"]), frozenset(members(axis, scope[axis])))
    pack = True
    if scope["operation"] == "AMEND-PACK":
        src = links.source.get(scope["object"])
        z = frozenset(members("object", PACKS_Z)) - frozenset([PACKS_Z])
        pack = (src is not None and holds(links.under(src), obj) and not any(holds(obj, frozenset([x])) for x in z)
                and holds(links.under(ROOT_WORLD) | frozenset([ROOT_WORLD]), frozenset([src])))
    duty = None
    for ax in (RECORD_AXIS, DEPTH_AXIS):
        if ax in scope:
            hi = DUTY_BOUNDS[ax][1]
            duty = scope["actor"] == BODY_THING and scope["operation"] == DUTY_OP[ax] and holds(frozenset(members(ax, hi)), frozenset(members(ax, scope[ax])))
    if inside and duty is None:
        duty = True          # NOTE[SW6E-GC1] owner-only (archi :12568): the class is the owner's setting, within its own ceilings by its definition
    return sight, sop, l07, pack, duty, False


def class_sets(drafts, flags, scopes, members, links, base_records):
    """{class of drafts: tuple of drafts} (NOTE[CC11A] D18, D20, D21, D23, D27): the classes the decide-rule regions and the delegation regions name, each computed from the drafts' own axes, in the order of the stream.
    The four bounds give the classes in turn (each the smaller after the one before); the owner-only drafts (duty rows, the regions over the body's mode) are left out of the decide-rule region and held by the owner's
    regions (SETTINGS). Then THE CONTAINMENT CLAUSE (archi :9631 (2), :9671 (1)): a delegation lies in a class exactly when its own object class, as it stands, lies within that class; read on the decide-rule
    region's class (its fifth clause), on the owner's SETTINGS class (a delegation inside his own setting) and on every delegation class (DELEGATION_CLASSES: the drafts of one operation for a world W),
    until no class moves, so recursively. Every reading is a call to region_query.holds."""
    holds = rq.holds
    four = [d for d in drafts if all(flags[d][:4])]
    owner_only = set(d for d in four if flags[d][4] is not None)
    br = list(base_records)          # the records the owner's view holds (d1): in every class the decide-rule region's rows name, as at the :9603 close
    out = {DRAFTS_SIGHT: br + [d for d in drafts if flags[d][0]], DRAFTS_SOP: br + [d for d in drafts if flags[d][0] and flags[d][1]],
           DRAFTS_L07: br + [d for d in drafts if all(flags[d][:3])], DRAFTS_PACK: br + four,
           DRAFTS_NOT_OWNER_ONLY: br + [d for d in four if d not in owner_only]}
    plain = [d for d in four if d not in owner_only]
    dele = [d for d in plain if flags[d][5]]
    nondele = [d for d in plain if not flags[d][5]]
    duty = [d for d in four if flags[d][4] is True]

    def by_world(pool, op, world):
        return set(d for d in pool if scopes[d]["operation"] == op and links.source.get(scopes[d]["object"]) is not None
                   and holds(links.under(world) | frozenset([world]), frozenset([links.source[scopes[d]["object"]]])))

    sets = {DRAFTS_ATTENUATED: set(br) | set(nondele), DRAFTS_DUTY: set(duty)}
    sets[DRAFTS_DECIDABLE] = sets[DRAFTS_ATTENUATED]          # PART 4 SITTING 2: the decide-rule region names DRAFTS.decidable; for the generator's model it is the class that the fifth clause bounds (one set under two names)
    for cls, (op, world) in DELEGATION_CLASSES.items():
        if cls in links.source:          # the class's definition row names its world
            sets[cls] = by_world(duty if op in DUTY_OP.values() else nondele, op, links.source[cls])
    # the pairs (delegation, class): first every pair whose delegation's object class has its drafts (the base, or a declared class's members) within the class's base; then, read until none moves, a pair falls when
    # a delegation its object class holds is not held by the class (so a sub-delegation is read on the delegate's own class, recursively); every class-against-class reading a call to region_query.holds
    def base_of(oc):
        return frozenset(sets[oc]) if oc in sets else frozenset(members("object", oc))

    pairs = set((d, cls) for d in dele for cls in sets if holds(frozenset(sets[cls]), base_of(scopes[d]["object"])))
    for _round in range(64):
        fall = set((d, cls) for (d, cls) in pairs
                   if any((e, scopes[d]["object"]) in pairs and (e, cls) not in pairs for e in dele))
        if not fall:
            break
        pairs -= fall
    else:
        raise RulesRefused(BAD_ROW, "the delegation classes do not settle: a delegation's object class keeps moving", sorted(dele))
    for d, cls in pairs:
        sets[cls].add(d)
    for cls, held in sets.items():
        out[cls] = [d for d in br + list(drafts) if d in held]
    return dict((k, tuple(v)) for k, v in out.items())          # each in the order of the stream (the base records first)


DRAFT_CLASSES = (DRAFTS_SIGHT, DRAFTS_SOP, DRAFTS_L07, DRAFTS_PACK, DRAFTS_NOT_OWNER_ONLY, DRAFTS_ATTENUATED, DRAFTS_DUTY)


def scopes_of_rows(rows):
    """-> (order, family, first scope, members): the rule blocks of a list of side rows: each rule's scope at its FIRST decision row (or all its scope rows when it is never decided), its family, and the set each class holds."""
    order, family, first, pend, members = [], {}, {}, {}, {}
    for kind, name, axis, value, note in rows:
        if kind == "rule":
            order.append(name)
            family[name] = value
            pend[name] = {}
        elif kind == "scope" and name in pend:
            pend[name][axis] = value
        elif kind == "decide" and name in pend and name not in first:
            first[name] = dict(pend[name])
        elif kind == "class":
            members.setdefault((axis, name), set())
        elif kind == "member":
            members.setdefault((axis, name), set()).add(value)
    for name in order:
        first.setdefault(name, dict(pend[name]))
    return order, family, first, members


REAL_IN_THE_CASE_LISTS = ("owner", "SYSTEM", "PC_RUNTIME", "record", "dual-audit-actions")      # NOTE[TF1B2] a name a case list shares with a real source (the pack holds each): it carries no mark


def case_fixture_names(m):
    """NOTE[TF1B2] the things this tool invents for its cases: the case lists of the hand content (the actors, the hand members, the a and z of each kind, the activities, the case drafts, the specials, the views and steps of the climb,
    the kind below the gate, the values of the judged path), less the names a real source holds. The mark is chosen by NAME: the thing rows of one list are written at several sites that also write real things."""
    names = set(m.all_actors) | set(NO_CLASS_ACTORS) | set(OUTSIDE_SOURCES) | set(CASE_ACTS) | set(ORDINARY_RULE_DRAFTS) | set(m.specials) | set(("rule-a", "rule-z"))
    names |= set(VIEW_CLIMB) | set(STEPS) | set((VIEW_OFF, BELOW_GATE))
    names |= set(SHED_TEST_THINGS)          # NOTE[SV1P2B] the shed's test things carry the mark
    for mem in HAND_MEMBERS.values():
        names.update(mem)
    for k in m.kinds:
        names.update((k + "-a", k + "-z"))
    return names - set(REAL_IN_THE_CASE_LISTS)


KIND_OF_A_KIND = (("grant", "record"), ("rule", "record"))          # AWIG-SW6E PART KD-1 (archi :13170 (e), marked line [A3]): (a kind, the kind it is a kind of): ONE nesting link between the two kind classes each; a grant and a rule are each a kind of record
KIND_GRANT, KIND_RULE = "grant", "rule"          # the kind of a GRANT rule (the openness grant's own rules) and the kind of every other rule the generator births (by draft-rule, or by the creator's assertion)


def kind_statements(rows, fixtures, keep_listed, pack_births, grant_rules):
    """AWIG-SW6E PART KD-1 (archi :13170; marked lines [A2] to [A4]): EVERY THING HAS ONE KIND, STATED AT ITS BIRTH. -> (the rows, the kept): the side file's rows with the member rows of the KIND SETS (OBJ.<k> on the object axis, TGT.<k> on the target axis, each listing its kind class class:<k>) of the things that carry ONE kind LEFT OUT, and one
    row of kind link (the relation nesting-link into the kind class) laid for each such thing, after the rows; the kind of a kind lies in one nesting link between the two kind classes (KIND_OF_A_KIND). A thing that carries its kind: a rule that the generator births (a GRANT rule: kind grant; any other rule: kind rule; a rule that a record of the pack
    bears keeps the link that the frame lays by the act word), a case fixture of one kind (its kind is the one set that lists it, OBJ.k and TGT.k). A thing in KEEP_LISTED (an actor: its kind comes from the act's input; a thing that no view but the OS's holds: a kind link would put it in every view by the kind class) keeps its listing. A class told by a condition (CONDITION_CLASSES) keeps its
    listing. The kept = [(set, thing, why)], each named. Read from the rows and the model's own lists, never a list of names."""
    classes = dict((r[1], r[2]) for r in rows if r[0] == "class")
    sets_of_kind = {}          # kind set -> its kind
    for r in rows:
        if r[0] == "member" and r[1] in classes and r[1] not in CONDITION_CLASSES and r[1].split(".", 1)[0] in ("OBJ", "TGT") and r[3] == KIND_CLASS_PREFIX + r[1].split(".", 1)[1] and classes[r[1]] == ("object" if r[1].startswith("OBJ.") else "target"):
            sets_of_kind[r[1]] = r[1].split(".", 1)[1]
    above = dict(KIND_OF_A_KIND)
    held_by = {}          # a kind -> the kinds whose sets hold a thing of it: its own, and the kind it is a kind of
    for k in set(sets_of_kind.values()) | set(above):
        held_by[k] = {k, above[k]} if k in above else {k}
    listed_in_a_kind_set = set(r[3] for r in rows if r[0] == "member" and r[1] in sets_of_kind and r[3] != KIND_CLASS_PREFIX + sets_of_kind[r[1]])
    all_rules = set(r[1] for r in rows if r[0] == "rule") & listed_in_a_kind_set          # a rule that a kind set lists
    rules = all_rules - set(pack_births)
    kind_of, kept, listed_kinds = {}, [], {}
    for x in sorted(rules):
        kind_of[x] = KIND_GRANT if x in set(grant_rules) else KIND_RULE
    # AWIG-SW6E PART 4 (sitting 1; plan section 3 (2)): EACH CASE FIXTURE TAKES ITS ONE KIND, a kind link at its birth. The kind sets are classes that a view meets (OBJ.<k>@<view> is the meet of the two, read at the act's line), so a kind link no longer puts every fixture of the kind into every such class: the member rows of a thing that no record of the pack bears
    # (its kind stands in no record but this side file) leave the kind sets, one kind link laid for it. A thing that a record of the pack bears keeps its listing (the record's own kind link may name another kind than the generator's: named below, in the returned kept list). A thing that kind sets of two kinds list is refused by name.
    pack_borne = set(pack_births)
    one_kind = {}
    for r in rows:
        if r[0] == "member" and r[1] in sets_of_kind and r[3] != KIND_CLASS_PREFIX + sets_of_kind[r[1]] and r[3] not in rules and r[3] not in pack_borne:
            one_kind.setdefault(r[3], set()).add(sets_of_kind[r[1]])
    for x, ks in sorted(one_kind.items()):
        if len(ks) != 1:
            raise RulesRefused(TYPED_MEMBER, "the thing %s is listed in the kind sets of %d kinds (%s): a thing has ONE kind, stated at its birth" % (x, len(ks), ", ".join(sorted(ks))), [x])
        kind_of[x] = next(iter(ks))
    framed = {}          # a rule that a record of the pack bears (SYS-RECORD, OWNER-TUNNEL, EXTERNAL-TUNNEL): the frame lays its link into class:rule in the copy, but the scratch world (the side text alone) holds no frame, so its listing STAYS (generated cases G17.*), named
    # A CASE FIXTURE KEEPS ITS LISTING (named, found by the part's own check): a class of a view (OBJ.<k>@<class>, OBJ.<k>@<class>~<maker>) lists the kind class beside the subset of the kind's things that it holds, so a kind link would put EVERY fixture of the kind into every such class
    # (worked case C12b: alice reviews x2, which she made; the class that leaves x2 out would list it through class:object); a fixture is therefore no thing that carries a kind link here
    for r in rows:
        if r[0] == "member" and r[1] in sets_of_kind and r[3] != KIND_CLASS_PREFIX + sets_of_kind[r[1]] and r[3] in fixtures and r[3] not in rules:
            listed_kinds.setdefault(r[3], set()).add(sets_of_kind[r[1]])
    for x, ks in sorted(listed_kinds.items()):
        kept.append((x, keep_listed.get(x, "a case fixture: a class of a view lists its kind class beside a subset of the kind's things, so a kind link would put the fixture in each (worked case C12b)")))
    out, links = [], []
    for r in rows:
        if r[0] == "member" and r[1] in sets_of_kind and (r[3] in kind_of or r[3] in framed) and sets_of_kind[r[1]] in held_by[kind_of.get(r[3]) or framed[r[3]]]:
            continue
        out.append(r)
    for x in sorted(kind_of):
        links.append(("link", NESTING_LINK, x, KIND_CLASS_PREFIX + kind_of[x], "KD-1: the one kind of %s, stated at its birth" % x))
    for x in sorted(set(r[1] for r in rows if r[0] == "rule") - set(grant_rules)):          # AWIG-SW6E PART 4 SITTING 2 (archi :13474 (a)): every rule block that the laying itself writes and that is of the kind rule (the owner's regions, the body's, the case fixtures; a rule that a record of the pack bears has its kind told by the frame and is among them) bears the fact founding = laid-region. A grant is of the kind grant and no rule of this kind; a law text of the pack bears founding = law-text, laid with the pack's rules
        links.append(("link", FACT_FOUNDING, x, FOUNDING_REGION, "the rule block %s is written by the laying itself, not by an act of rule-making (archi :13474 (a))" % x))
    for k, parent in KIND_OF_A_KIND:
        links.append(("link", NESTING_LINK, KIND_CLASS_PREFIX + k, KIND_CLASS_PREFIX + parent, "KD-1: the kind %s is a kind of %s: ONE nesting link between the two kind classes" % (k, parent)))
    left = [x for x in out if x[0] == "member" and x[1] in sets_of_kind and x[3] != KIND_CLASS_PREFIX + sets_of_kind[x[1]]]
    cut = len(out)          # the founding lines (link mints) stay the LAST lines of the side file, as the law table's FOUNDS rows lay them: the kind links go before them
    while cut and out[cut - 1][0] == "link" and out[cut - 1][1] == MINTS_WORD:
        cut -= 1
    return out[:cut] + links + out[cut:], dict(kind_of, **framed), [(a[1], a[3], keep_listed.get(a[3], "a name that a record of the pack bears or a case list shares with a real source: its kind is told by the record already, its listing stays")) for a in left]


def generate(pack=None, law_table=None):
    """-> (side file text, Model). Deterministic: two calls give equal text.
    AWIG-SW6E PART LT: the law table (law_table, a path; the kept file by default) is the generator's input beside the pack: its RULE rows are laid by block() as the generator lays its own rules, its NARROW rows (and the narrows of a RULE row)
    leave out the rules they name, its CLASS rows are declared before the rules; a table with a header only moves nothing."""
    pack = pack or Pack()
    table = read_law_table(law_table, pack)
    if not pack.outside_source_named():
        raise RulesRefused(TEXT_NAMES_NO_SOURCE, "the text of %s names no outside source (the world hands us a fact): its actor axis cannot be read from it" % FILTER_RULE, [FILTER_RULE])
    m = Model(pack)
    # ---- AWIG-SW6E PART V-F (F-d): a CLASS row named as a view takes the place of the generator's own list of that view (Model.view_members); its members are read in the table's own form ('lists:<world>'), the classes of the frame of kinds stay as the pack bears them
    view_rows = dict((r["name"], r) for r in table if r["row"] == ROW_CLASS and r["name"] in VIEW_NAMES)
    for v_, r_ in view_rows.items():
        m.view_members[v_] = things_in_world(m, world_of(r_["members"].partition(":")[2])) + [kc for kcs in m.founding_sets.values() for kc in kcs] + list(m.own_kind_classes.values())
    b = SideBuilder(case_fixture_names(m))
    # AWIG-SW6E BUILD 4A-3 (a) (archi :13144 (Q1), mtr's text 3fb7f9db): a CASE FIXTURE's birth carries its place: the model PLACES each fixture that things_in_world put in the root BY DEFAULT (no placing row, not declared outside: K-a) in the root, so the nesting-link loop below writes ONE link row for it
    # and every class by condition that reads the root (ACTIVITIES) reads it from the same placement; a thing the model declares outside (K-z) is left unplaced (unrelated is its meaning). A name that the pack's records bear is placed by the lift (tools/refound/lift.py place_plan_of), never here: only a thing whose row bears the case-fixture mark.
    # AWIG-SW6E BUILD 4A-3 (b) item (5) (mtr [M1], archi :13144): the same placement for an OPERATION THAT THE GENERATOR BEARS and no record of the pack births (the operations the side file of the held acts adds to the pack's): the old law has every record with no space in the mother space; read from each operation's own source (a pack record or not), never listed here
    pack_births = set()          # the names a record of the pack bears, by the bare spelling of its object and each string its payload holds (a pack's members): the lift places them

    def _strings(v):
        if isinstance(v, str):
            yield v
        elif isinstance(v, dict):
            for w in v.values():
                for x in _strings(w):
                    yield x
        elif isinstance(v, (list, tuple)):
            for w in v:
                for x in _strings(w):
                    yield x
    for step_ in pack.data["steps"]:
        for r_ in step_["records"]:
            if isinstance(r_.get("object"), str):
                pack_births.add(r_["object"].split("#")[0].split(":", 1)[-1])
            pack_births.update(_strings(r_.get("payload")))
    generated_ops = set(o.name for o in pack.ops if not str(o.pos).startswith("steps[") and o.name not in pack_births)
    for x in dict.fromkeys(things_in_world(m, ROOT_WORLD)):
        if (x in b.fixtures or x in generated_ops) and x not in m.nest and x not in m.outside and x != ROOT_WORLD:
            m.nest[x] = [ROOT_WORLD]
    # ---- names that are only born (laws, the outcome, the acts' relations)
    laws = []
    for x in pack.list_ids() + [SIGHT_IS_LAW, ROOT_NEG_6, SOP, "BOOT-INT", BODY_ACTS_FAMILY]:
        if x not in laws:
            laws.append(x)
    for o in pack.ops + pack.code_ops:
        for c in o.cites():
            if c not in laws:
                laws.append(c)
    for r in table:          # a law the table cites is a born name (a FOUNDS row cites the record of the operation itself, a thing the side file already holds: no name of its own, PART LT-E)
        if r["cite"] not in ("", "-") and r["cite"] not in laws and r["row"] != ROW_FOUNDS:
            laws.append(r["cite"])
    for x in laws:
        b.add("name", x, note="a law or a family named by a cite row")
    b.add("name", "OUT.permit", note="the outcome: the act's own point is allowed (C16)")
    # ---- the actor axis
    for c in CATS:
        b.add("class", "CAT." + c, "actor", note="category %s of CONST-ACTOR-CATEGORY" % c)
        for a in ACTORS_BY_CAT[c]:
            b.add("member", "CAT." + c, "actor", a)
    b.add("class", "OWNERS", "actor", note="the owner's powers (L21, T-B-004)")
    chain_rows = dict((r["name"], r) for r in table if r["row"] == ROW_CLASS and r["members"].partition(":")[0] in CHAIN_FORMS)          # PART VIII (V2): a class row of either chain word; for a class the generator writes (OWNERS) it replaces the member rows only
    for a in (OWNERS if "OWNERS" not in chain_rows else ([chain_cell(chain_rows["OWNERS"]["members"].partition(":")[2])[0]] if chain_rows["OWNERS"]["members"].startswith(CHAIN_END + ":") else [])):
        b.add("member", "OWNERS", "actor", a)          # the chain's end lists its one holder, the start, and the fold reads the rest; the chain's next lists nothing
    b.add("class", RULE_MAKERS, "actor", note="the actor set of the rule-making region (T-B-006: whoever may decide a rule, R09 one hop): the owner at install; a delegate of rule-making joins it by a member link")
    for a in OWNERS:
        b.add("member", RULE_MAKERS, "actor", a)
    b.add("class", "EXTERNAL-SENDERS", "actor", note="senders bound by an established tunnel")
    for a in EXTERNAL_SENDERS:
        b.add("member", "EXTERNAL-SENDERS", "actor", a)
    b.add("class", OUTSIDE_CLASS, "actor", note="the outside source: the world hands us a fact (the text of %s), ledger A01's separate side; a member is declared, an actor with no category is not one" % FILTER_RULE)
    for a in OUTSIDE_SOURCES:
        b.add("member", OUTSIDE_CLASS, "actor", a)
    for a in m.all_actors + NO_CLASS_ACTORS + OUTSIDE_SOURCES:
        b.add("thing", a, "actor")
    # ---- the operation axis
    for o in pack.ops:
        b.add("thing", o.name, "operation")
    for x in EXTRA_OPS:
        if x not in pack.op_by_name:
            b.add("thing", x, "operation")
    for o in [o for o in pack.code_ops if o.name not in EXTRA_OPS]:          # AWIG-SW6E PART I: the operations the body's code registers that neither the pack nor the side file names; each stands as a thing of the operation axis and no grant stands beside it (the creator asserts, the owner has granted nothing)
        b.add("thing", o.name, "operation")
    b.add("thing", FUNCTION_SHED, "operation")          # NOTE[SV1P2B] archi :10461 (1): the shed is a defined operation, a case-fixture thing (family t); its parameters stand on the object axis below
    # ---- the object axis: every thing, then the classes
    for x in m.object_things:
        b.add("thing", x, "object")
    for x in SHED_OBJECT_THINGS:          # NOTE[SV1P2B] the unlisted program, the seven parameters and their input rows: case-fixture things of the object axis
        b.add("thing", x, "object")
    for k, kc in m.own_kind_classes.items():          # [SW6E-KL-1] the kind class of the kind: a thing with a link into the mark that lists the kind classes (the frame's own form: a kind link into class:kind), the OBJ.<kind> and TGT.<kind> sets below list it
        b.add("link", NESTING_LINK, kc, GL.MARK)
    for k in m.kinds:
        b.add("class", "OBJ." + k, "object", note="the kind %s" % (k if "OBJ." + k not in CONDITION_CLASSES else "%s: %s" % (k, CONDITION_CLASSES["OBJ." + k][1])))
        for x in (m.condition_members("OBJ." + k) if "OBJ." + k in CONDITION_CLASSES else m.with_kind_class(k)):
            b.add("member", "OBJ." + k, "object", x)
    b.add("class", "RULES.ordinary", "object", note="the rules that are not constitutional (L23: no z row is amendable through the gate)")
    for x in m.ordinary_rule_ids:
        b.add("member", "RULES.ordinary", "object", x)
    b.add("class", "RULES.constitutional", "object", note="the 26 constitutional rules, by command")
    for x in m.root_rule_ids:
        b.add("member", "RULES.constitutional", "object", x)
    b.add("class", SUCCESSOR_OBJECT_CLASS, "object", note="the successor of DESIGNATE-SUCCESSOR: the human class (ledger T-L-045, L7: a non-human successor is refused by the class)")
    for x in ACTORS_BY_CAT["human"]:
        b.add("member", SUCCESSOR_OBJECT_CLASS, "object", x)
    b.add("class", SUCC_ANY, "object", note="every actor of the case world, any category: the object axis of the case-fixture draft that lacks the L07 bound (DRAFT/nonhuman-successor)")
    for x in m.all_actors + NO_CLASS_ACTORS + OUTSIDE_SOURCES:
        b.add("member", SUCC_ANY, "object", x)
    b.add("class", PACKS_Z, "object", note="the z rows an amendment may not name: the protected packs of the pack's rules, by command (L23)")
    for x in m.z_packs:
        b.add("member", PACKS_Z, "object", x)
    b.add("class", PACKS_NOT_Z, "object", note="the packs of the root less the z rows: a class by world, its nesting source the root (archi :9610 (4)), the smaller class AMEND-PACK's object is (L23)")
    for x in m.packs_not_z():
        b.add("member", PACKS_NOT_Z, "object", x)
    # NOTE[CC11A] D20 the classes of the case-fixture pack drafts: by world w1 less z (carries the bound), by world root with the z packs (lacks (ii)), a hand list naming no world (lacks (i))
    for cls, mem, note in ((PACKS_W1, m.packs_of(CHILD_WORLD), "the packs of the world w1 less the z rows: a class by world, its nesting source w1"),
                           (PACKS_W2, m.packs_of(WORLD_2), "the packs of the world w2 less the z rows: a class by world, its nesting source w2"),
                           (PACKS_ROOT, m.packs_of(ROOT_WORLD, less_z=False), "the packs of the root, the z rows included: a class by world that does not leave the z packs out"),
                           (PACKS_HAND, ["pk1", "pk9"], "a hand list of packs: a class that names no world")):
        b.add("class", cls, "object", note=note)
        for x in mem:
            b.add("member", cls, "object", x)
    for opn, kcs in m.founding_sets.items():          # NOTE[FR1A] the object set of a founding rule: the kind classes its operation creates, held by step 1 (one member line per kind class)
        b.add("class", "FOUNDING.%s" % opn, "object", note="the object set of the founding rule of %s: it holds the kind class%s %s" % (opn, "es" if len(kcs) > 1 else "", ", ".join(kcs)))
        for kc in kcs:
            b.add("member", "FOUNDING.%s" % opn, "object", kc)
    b.add("class", SHED_SET, "object", note="the programs the owner names for the body to shed (archi :10461 (2)): a set by listing, a test thing; with no member the body sheds nothing")
    for x in SHED_PROGRAMS:
        b.add("member", SHED_SET, "object", x)
    b.add("class", "OWNER-TIER-OPS", "object", note="the operations of tier owner (T-B-004, the class under the owner's regions)")
    for x in m.owner_tier_ops:
        b.add("member", "OWNER-TIER-OPS", "object", x)
    # AWIG-SW6E PART 4 SITTING 2 (archi :13470, :13474 (a); mtr :13485 gap 2): THE FACTS OF A RULE AND OF AN OPERATION, each ONE ROW of the thing's own, laid once here; the classes RULES.* and OWNER-TIER-OPS read them (the law table's fact cells), no member row
    for v_ in (FOUNDING_LAW, FOUNDING_REGION):          # the two values of the word founding: things of both axes (a value is a thing a row names)
        b.add("thing", v_, "object")
        b.add("thing", v_, "target")
    for x in m.owner_tier_ops:          # the operation states the owner's tier as a row of its own (the 94 that the pack states by a nesting step now state it in this one spelling too; the 24 that the operations side file founds state it here)
        b.add("link", FACT_TIER, x, TIER_OWNER, "the operation %s is of the owner's tier (T-B-004, CAP-IS-LAW): its own row (archi :13470)" % x)
    for r_ in pack.rules:          # the rule that the founding pack founds: its text
        b.add("link", FACT_FOUNDING, r_["id"], FOUNDING_LAW, "the rule %s stands by the founding pack's own act (archi :13474 (a))" % r_["id"])
    for r_ in pack.rules:          # AWIG-SW6E PART 4 SITTING 2: the rule things that the founding pack founds keep their listing in the kind set of the kind rule, named: their kind link is laid by the founding frame in the copy, and the scratch world (the side text alone) holds no frame (KD-1's kept, as the rules a record of the pack bears)
        b.add("member", "OBJ.rule", "object", r_["id"])
    for c_, v_ in sorted(VIEW_OF_ACTOR_CLASS.items()):          # the view of each actor class, a row of the class (the third reader of the form reads the bound of the sight from it)
        b.add("link", FACT_VIEW_OF, c_, v_, "the view of the actor class %s is %s (design/79 section 9; the draft's sight bound reads it)" % (c_, v_))
    for x in m.root_rule_ids:          # the root mark of a constitutional rule, a row of the word (the pack states it as a field of the rule's payload and as a nesting step; no row of the word stood)
        b.add("link", FACT_ROOT_MARK, x, ROOT_WORLD, "the rule %s bears the root mark: a constitutional rule (CONST-SELF-PROTECT; mtr :13485 gap 2)" % x)
    for cls, mem, note in ((ACTS_W1, [x for x in CASE_ACTS if ACT_WORLDS.get(x) == CHILD_WORLD], "the activities of the world w1: a class by world, its nesting source w1"),
                           (ACTS_W2, [x for x in CASE_ACTS if ACT_WORLDS.get(x) == WORLD_2], "the activities of the world w2: a class by world, its nesting source w2"),
                           ("ACTIVITIES", m.condition_members("ACTIVITIES"), "activities the record keeps: " + CONDITION_CLASSES["ACTIVITIES"][1]),
                           ("INSTRUCTIONS", m.condition_members("INSTRUCTIONS"), "instruction information: " + CONDITION_CLASSES["INSTRUCTIONS"][1]),
                           ("TUNNEL-REQUESTS", m.condition_members("TUNNEL-REQUESTS"), "requests of a tunnel's permitted class: " + CONDITION_CLASSES["TUNNEL-REQUESTS"][1])):
        b.add("class", cls, "object", note=note)
        for x in mem:
            b.add("member", cls, "object", x)
    for v in sorted(m.view_members):
        b.add("class", v, "object", note=(view_rows[v]["reason"] if view_rows[v]["reason"] not in ("", "-") else "a view of the law table (%s)" % view_rows[v]["members"]) if v in view_rows else "the view of an actor class: the things it holds (design/79 section 9)")
        for x in m.view_members[v]:
            b.add("member", v, "object", x)
        if v in view_rows:          # F-d: the generator declares no second class of the name; the row's world is the view's nesting source
            b.add("link", NESTING_SOURCE, v, world_of(view_rows[v]["members"].partition(":")[2]))
    # ---- the target axis
    for x in m.object_things + ["SYSTEM"]:
        b.add("thing", x, "target")
    seen_t = set()
    tclasses = []
    for o in pack.ops:
        if o.name in HAND_REGION_OPS:
            continue
        n, mem = m.target_class(o)
        if n not in seen_t:
            seen_t.add(n)
            tclasses.append((n, mem))
    if "TGT.rule" not in seen_t:          # PART 4 SITTING 2: the kind set of the kind rule on the target axis, the first class of the twin of every class of rules (OBJ.rule's twin, as TGT.view is OBJ.view's)
        tclasses.append(("TGT.rule", m.with_kind_class("rule") + [r_["id"] for r_ in pack.rules if r_["id"] not in m.members["rule"]]))          # PART 4 SITTING 2: the same listing on the target axis (the pack's own rule things, named at OBJ.rule)
    for n, mem in tclasses:
        b.add("class", n, "target", note="the third thing, or the object itself when there is none (R14)")
        for x in mem:
            b.add("member", n, "target", x)
    for opn, kcs in m.founding_sets.items():          # NOTE[FR1A] the target set of a founding rule: the same kind classes on the target axis (no thing row of them: step 1 holds them)
        b.add("class", "FOUNDING.%s.target" % opn, "target", note="the target set of the founding rule of %s: it holds the kind class%s %s" % (opn, "es" if len(kcs) > 1 else "", ", ".join(kcs)))
        for kc in kcs:
            b.add("member", "FOUNDING.%s.target" % opn, "target", kc)
    b.add("thing", SHED_UNLISTED, "target")
    b.add("class", SHED_SET_TARGET, "target", note="the target twin of the owner's set of programs: the third thing of a shed is the program itself (R14)")
    for x in SHED_PROGRAMS:
        b.add("member", SHED_SET_TARGET, "target", x)
    for cls, mem in (("TGT.activities", m.condition_members("TGT.activities")), ("TGT.tunnel-targets", m.condition_members("TGT.tunnel-targets")), ("TGT.owner-tier-ops", tuple(m.owner_tier_ops))):
        b.add("class", cls, "target")
        for x in mem:
            b.add("member", cls, "target", x)
    # ---- the situation axes
    sit_axes = []          # NOTE[SW6E-B5C] no check's axis is laid: a check is the operation's own condition, read by the decider's form
    for axis in ("sit.identity-at-tunnel", "sit.through"):
        sit_axes.append((axis, VALUES_BY_AXIS[axis][0], VALUES_BY_AXIS[axis][1]))
    seen_sit = []
    for axis, inside, outside in sit_axes:
        if axis in seen_sit:
            continue
        seen_sit.append(axis)
        vals = VALUES_BY_AXIS.get(axis, (inside, outside))
        for v in vals:
            b.add("thing", v, axis)
    # NOTE[CC11A] D21 the two settings' dimensions: sit.record-level (its dots the kinds of act, the operations of the list and the class link kind 'place') and sit.stamp-depth (its dots the steps up the act's declared nesting)
    kinds = [o.name for o in pack.ops] + [x for x in EXTRA_OPS if x not in pack.op_by_name] + [PLACE_KIND]
    for k in kinds + [BELOW_GATE]:
        b.add("thing", k, RECORD_AXIS)
    level_classes = ((LEVEL_FLOOR, list(FLOOR_KINDS), "the record level's FLOOR (z): a rule's decision and retirement rows and the link rows that place a thing in a class a rule in force names, recorded always"),
                     (LEVEL_CEILING, kinds, "the record level's CEILING, SYS-RECORD's region (z): every act that crosses the gate, each kind of act of the list; nothing below the gate is an act"),
                     ("LEVEL.floor+FILE-WRITE", list(FLOOR_KINDS) + ["FILE-WRITE"], "a level of the case fixture: the floor's kinds and FILE-WRITE"),
                     ("LEVEL.FILE-WRITE", ["FILE-WRITE"], "a level of the case fixture: FILE-WRITE alone, without the floor's kinds"),
                     ("LEVEL.floor+below-the-gate", list(FLOOR_KINDS) + [BELOW_GATE], "a level of the case fixture: the floor's kinds and a kind below the gate"))
    for cls, mem, note in level_classes:
        b.add("class", cls, RECORD_AXIS, note=note)
        for x in mem:
            b.add("member", cls, RECORD_AXIS, x)
    for s in STEPS + (VIEW_OFF,):
        b.add("thing", s, DEPTH_AXIS)
    depth_classes = ((DEPTH_FLOOR, [STEPS[0]], "the stamp depth's FLOOR (z): the terminal view, named on the act's own row, runs the seven checks and stamps (step-0, no step up)"),
                     (DEPTH_CEILING, list(STEPS), "the stamp depth's CEILING (z): every step of the act's declared nesting up to the master view"),
                     ("DEPTH.one-step", list(STEPS[:2]), "a depth of the case fixture: the terminal view and one step up"),
                     ("DEPTH.off-climb", [STEPS[0], VIEW_OFF], "a depth of the case fixture written with the id of the view v-off, a view off the act's climb"))
    for cls, mem, note in depth_classes:
        b.add("class", cls, DEPTH_AXIS, note=note)
        for x in mem:
            b.add("member", cls, DEPTH_AXIS, x)
    # ---- relationship rows
    for obj, maker in MADE_BY_LINKS:
        b.add("link", MADE_BY, obj, maker)
    # NOTE[CC11A] D20 the nesting links (W13: a relationship thing naming the member and the container; L14) and the definition rows of the classes by world (each names its nesting source)
    for x, parents in m.nest.items():
        for p in parents:
            b.add("link", EM_DETAIL if x in m.input_things else NESTING_LINK, x, p)          # AWIG-SW6E PART I: an input row is nested with EM in its operation, the shed's form
    for cls, world in m.sources.items():
        b.add("link", NESTING_SOURCE, cls, world)
    for p_, kd_, sh_ in SHED_PARAMETERS:          # NOTE[SV1P2B] the definition rows of each parameter in the held parameters' form, the kind row first (tools/constitution/row_check.py reads the kind before the choices)
        b.add("link", FIELD_KIND, p_, kd_)
        b.add("link", FIELD_SHAPE, p_, sh_)
        b.add("link", FIELD_RANGE, p_, NOT_STATED)
    for side_ in SHED_TRUTH_SIDES:          # final_act is of the kind two choices: its two sides are the record's own no and yes, written as EM choice rows ('<parameter>:EM') in the held parameters' one form, as members-told-by's two choices stand (archi's ruling :10530)
        b.add("link", EM_DETAIL, side_, "final_act")
    for p_, _kd, _sh in SHED_PARAMETERS:          # each parameter's input row is nested with EM in the operation, the form the ledger step ties an input row to its operation
        b.add("link", EM_DETAIL, SHED_INPUT_PREFIX + p_, FUNCTION_SHED)
    b.add(LOAD, ACTORS_BY_CAT["program"][0], "-", "-", "the case fixture program's load row (archi :10370): one program stands loaded from the first rows, so its acts read as a program's acts in a run; the generator's rule book reads no run")

    # ---- the rules: every grant is BORN INSIDE THE BOUND, its first and only row (archi :9585 (3), mtr :9585 (1)); the constitutional constraints are the latest rows of the decide-rule region, written first
    # ---- AWIG-SW6E PART LT: the law table's classes, declared before the rules; the rules it narrows or restates
    star_rows = dict((r["actor"].partition("CAT.")[2], r) for r in table if r["row"] == ROW_RULE and r["operation"] == CLASS_OF_OPERATIONS)          # PART V-F (F-a): the rows over the class of operations, by actor class; each is laid below, one rule for each operation, in the openness loop
    rule_rows = [r for r in table if r["row"] == ROW_RULE and r["operation"] != CLASS_OF_OPERATIONS]
    table_classes = dict((r["name"], r) for r in table if r["row"] == ROW_CLASS)
    narrowed = {}          # rule id -> the table rows that name it
    for r in table:
        for x in _cells(r["narrows"]) if r["row"] == ROW_NARROW or r in rule_rows else ():
            narrowed.setdefault(x, []).append(r)
    restated = dict((r["name"], r) for r in rule_rows if r["name"] in _cells(r["narrows"]))          # M2 (2): a RULE row named as a rule it narrows replaces that rule's block
    left_out = set(narrowed) - set(restated)
    m_ops_left_out = set(x.split("/")[1] for x in left_out if x.startswith("GRANT/"))
    written = {}           # rule id -> the family the generator writes it under (before any restatement)
    forced_drafts = set()  # the rules of the table that no restatement stands for: drafts as every owner region is
    table_members, table_world = {}, {}          # PART V-F: the members of each class of the table, and the world a 'lists:' class names (the nesting source of what a view holds of it)
    # ---- AWIG-SW6E PART CL-1: a class of the form 'less:<first>:<left-out>' lists no member (its members would freeze a moving class); it is written as the class on each axis and two small classes beside it, each listing the NAME of its class.
    chain_class_names = set(n for n, r_ in table_classes.items() if r_["members"].partition(":")[0] in CHAIN_FORMS)
    m.has_chain_classes = bool(chain_class_names)          # NOTE[SW6E-PSA2] the case of an owner-only operation whose row needs an accepted successor is asked in a succession world only where the table holds the classes that follow the succession acts
    less_cells = dict((n, less_cell(r_["members"].partition(":")[2])) for n, r_ in table_classes.items() if r_["members"].partition(":")[0] == LESS)
    inside_cells = dict((n, ceiling_cell(r_["members"].partition(":")[2])) for n, r_ in table_classes.items() if r_["members"].partition(":")[0] == INSIDE)          # PART RL-1B (a): class -> its boxes
    m.left_out = frozenset(left_out)          # NOTE[SW6E-GC1] what the generator's own cases read of the table: the grants it leaves out, the classes it declares by their ceilings, and the rules that stand in the place of a left-out grant (a rule over the same operation whose actor is a thing, never a class)
    m.inside_classes = frozenset(inside_cells)
    m.standing = {}
    for r_ in rule_rows:
        if r_["operation"] in m_ops_left_out and not r_["actor"].startswith("CAT.") and r_["name"] not in restated and r_["name"] not in left_out:
            m.standing.setdefault(r_["operation"], []).append(r_["actor"])
    # PART RL-1B (b): a 'less' or 'inside' row named as a class the generator makes takes the place of that class's generated list (laid at the end, in the place of the generated rows); the generator reads its own listing as before where the table holds no row of the class
    fact_cells = dict((n, fact_cell(r_["members"])) for n, r_ in table_classes.items() if r_["members"].partition(":")[0] == FACT_KIND)          # PART 4 SITTING 2: class -> (word, value or None)
    replaced = set(n for n in list(less_cells) + list(inside_cells) + list(fact_cells) if n in generated_class_names(pack)) if (less_cells or inside_cells or fact_cells) else set()
    twinned = (set(n for n, r_ in table_classes.items() if r_["members"].partition(":")[0] in ("lists", "names", "founding") and n not in view_rows) | set(less_cells) | set(inside_cells) | set(fact_cells)) - set(n for n in replaced if n not in fact_cells)          # the classes that have a twin on the target axis
    less_first = {}          # a less class (each axis's name, each meet) -> the name of its first class: what the bounds read of it (the left-out class only takes from it)
    made_by_laid = set()          # NOTE[SW6E-P4A] the made-by fact classes laid so far
    declared_members = {}          # NOTE[SW6E-P4A] a meet (a class of a view) and a 'less what a made' class -> the members the generator's own bounds read of it (the list the class held before it was computed): the class lists no member row now

    def twin(name, axis):
        if axis == "target" and name in twinned:
            return name + ".target"
        if axis == "target" and name.startswith("OBJ."):          # PART 4 SITTING 2: the kind set of a kind has its twin on the target axis, TGT.<kind>
            return "TGT." + name[len("OBJ."):]
        return name

    def place(tb, name):
        """PART RL-1B (b): the rows a class form lays (`tb`): put in the place of the rows the generator wrote for the class `name` (its class row, its value row and its member rows), or after the rows so far when the generator wrote none"""
        idx = next((i for i, r_ in enumerate(b.rows) if r_[0] == "class" and r_[1] == name), None)
        if idx is None:
            b.rows.extend(tb.rows)
            return
        j = idx + 1
        if j < len(b.rows) and b.rows[j][0] == "link" and b.rows[j][1] == VALUE_RELATION and b.rows[j][2] == name:
            j += 1
        b.rows[idx:] = tb.rows + [r_ for r_ in b.rows[j:] if not (r_[0] == "member" and r_[1] == name)]

    def lay_less(name, first, out, axis, note):
        """the class `name` on the axis, no member, and its two parts <name>.less.first and <name>.less.out, each a class listing one name (a chain class stands on the actor axis whatever the axis asked)"""
        less_first[name] = first
        tb = SideBuilder()
        tb.listed = b.listed
        tb.add("class", name, axis, note=note)
        for part, ref in (("first", first), ("out", out)):
            aux, ax = less_aux(name, part), "actor" if ref in chain_class_names else axis
            b.listed.add(aux)
            tb.add("class", aux, ax, note="the %s class of the less class %s" % ("first" if part == "first" else "left-out", name))
            tb.add("member", aux, ax, ref)
        place(tb, name)

    def lay_meet(name, first, second, axis, note):
        """NOTE[SW6E-P4A] the class `name` on the axis, no member, and its two parts <name>.meet.first and <name>.meet.second, each a class on the axis listing the name of one class (the class met, the view): the meet of the two, read by the decider at the act's line"""
        tb = SideBuilder()
        tb.listed = b.listed
        tb.add("class", name, axis, note=note)
        for part, ref in (("first", first), ("second", second)):
            aux = meet_aux(name, part)
            b.listed.add(aux)
            tb.add("class", aux, axis, note="the %s class of the meet %s" % (part, name))
            tb.add("member", aux, axis, ref)
        place(tb, name)

    def lay_fact(name, word, value, axis, note):
        """AWIG-SW6E PART 4 SITTING 1b (mtr :13483 (D)): the class `name` on the axis, no member, and its parts <name>.fact.word (listing the word) and, where the cell names a value, <name>.fact.value (listing it): the decider reads both (loop.py read_fact_classes) and asks the link rows of the word, below the act's line."""
        tb = SideBuilder()
        tb.listed = b.listed
        tb.add("class", name, axis, note=note)
        for part, ref in (("word", word), ("value", value)):
            if part == "value" and value is None:
                continue
            aux = fact_aux(name, part)
            b.listed.add(aux)
            tb.add("class", aux, axis, note="the %s of the fact class %s" % (part, name))
            tb.add("member", aux, axis, ref)
        place(tb, name)

    def lay_made_by(cls_name, maker):
        """NOTE[SW6E-P4A] the class of the things whose own rows state 'made by <maker>' (the link rows of the word made-by): the word and the value, each a small class listing one name; read by the decider from the link rows, never from a list"""
        name = FACT_CLASS_PREFIX + maker
        if name not in made_by_laid:
            made_by_laid.add(name)
            tb = SideBuilder()
            tb.listed = b.listed
            tb.add("class", name, "object", note="the things whose own rows state that %s made them (link rows made-by, C08's exclusion of a linked thing)" % maker)
            for part, ref in (("word", MADE_BY_WORD), ("value", maker)):
                aux = fact_aux(name, part)
                b.listed.add(aux)
                tb.add("class", aux, "object", note="the %s of the fact of %s" % (part, name))
                tb.add("member", aux, "object", ref)
            b.rows.extend(tb.rows)
        return name

    def lay_inside(name, boxes, axis, note):
        """PART RL-1B (a): the class `name` on the axis, no member, and one small class <name>.inside.<box>.<k> for each axis of each box, ON THE NAMED AXIS, listing the name of its ceiling class"""
        tb = SideBuilder()
        tb.listed = b.listed
        tb.add("class", name, axis, note=note)
        for i, box in enumerate(boxes):
            for k, (ax, ceiling) in enumerate(box):
                aux = ceiling_aux(name, i, k)
                b.listed.add(aux)
                tb.add("class", aux, ax, note="the ceiling of the axis %s in box %d of the inside class %s" % (ax, i, name))
                tb.add("member", aux, ax, ceiling)
        place(tb, name)

    for r in table_classes.values():
        kind, _s, arg = r["members"].partition(":")
        if kind == LESS:          # PART CL-1
            if r["name"] in replaced:          # PART RL-1B (b): laid at the end, in the place of the generated list
                continue
            first_, out_ = less_cells[r["name"]]
            note_ = r["reason"] if r["reason"] not in ("", "-") else "a class of the law table (%s)" % r["members"]
            lay_less(r["name"], first_, out_, "object", note_)
            lay_less(r["name"] + ".target", twin(first_, "target"), twin(out_, "target"), "target", note_)
            continue
        if kind == INSIDE:          # PART RL-1B (a)
            if r["name"] in replaced:
                continue
            note_ = r["reason"] if r["reason"] not in ("", "-") else "a class of the law table (%s)" % r["members"]
            lay_inside(r["name"], inside_cells[r["name"]], "object", note_)
            lay_inside(r["name"] + ".target", inside_cells[r["name"]], "target", note_)
            continue
        if kind == FACT_KIND:          # AWIG-SW6E PART 4 SITTING 1b (mtr :13483 (D)): a fact class of the table lays its two small classes on the object axis (lay_fact); the decider reads them
            if r["name"] in replaced:          # PART 4 SITTING 2: laid at the end, in the place of the generated list, with its twin
                continue
            word_, value_ = fact_cell(r["members"])
            lay_fact(r["name"], word_, value_, "object", r["reason"] if r["reason"] not in ("", "-") else "a fact class of the law table (%s)" % r["members"])
            lay_fact(r["name"] + ".target", word_, value_, "target", r["reason"] if r["reason"] not in ("", "-") else "a fact class of the law table (%s)" % r["members"])          # PART 4 SITTING 2: the twin on the target axis, the same fact read of the same things
            continue
        if kind in CHAIN_FORMS:          # PART VIII (V2): the class (a new one stands on the actor axis, listing nothing by rows), then the five small classes of its cell, each listing its names
            cell = chain_cell(arg)
            if r["name"] not in CHAIN_CLASS_REPLACED:
                b.listed.add(r["name"])
                b.add("class", r["name"], "actor", note=r["reason"] if r["reason"] not in ("", "-") else "a class of the law table (%s)" % r["members"])
            for role, nm in zip(CHAIN_ROLES, cell):
                aux = chain_aux(r["name"], kind, role)
                b.listed.add(aux)
                b.add("class", aux, "actor" if role == "start" else "operation", note="the %s of the chain cell of %s (%s)" % (role, r["name"], kind))
                b.add("member", aux, "actor" if role == "start" else "operation", nm)
            continue
        mem = things_in_world(m, world_of(arg)) if kind == "lists" else (arg.split(";") if kind == "names" else founding_things(pack, arg))
        if kind == "lists" and world_of(arg) == ROOT_WORLD:          # AWIG-SW6E PART RK-1: the root's class lists the kind classes as a view's listing does (line of view_members above): one list on both axes (TARGET_IS_OBJECT, R14)
            mem = mem + [kc for kcs in m.founding_sets.values() for kc in kcs] + list(m.own_kind_classes.values())
        if r["name"] in view_rows:          # F-d: declared with the views, once
            continue
        table_members[r["name"]] = mem
        if kind == "lists":
            table_world[r["name"]] = table_world[r["name"] + ".target"] = world_of(arg)
        for ax, nm in (("object", r["name"]), ("target", r["name"] + ".target")):
            b.add("class", nm, ax, note=r["reason"] if r["reason"] not in ("", "-") else "a class of the law table (%s)" % r["members"])
            for x in mem:
                b.add("member", nm, ax, x)
            if kind == "lists":
                b.add("link", NESTING_SOURCE, nm, world_of(arg))

    def table_block(row):
        """M2 (1): block(name, old_row = its ruled_by, family = its cite, cites = [its cite], scopes): the row's four axes as it names them, its operation's own situation axes, then the row's own situation.
        PART V-F (F-b, F-c): an object '<class>@<view>' is the class met with the view by sight_view(); a target '=' (or '-', R14) is the object's twin on the target axis, met as the object is."""
        op = pack.op_by_name.get(row["operation"]) or pack.code_op_by_name.get(row["operation"])
        obj, tgt = row["object"], row["target"]
        if tgt in ("-", TARGET_IS_OBJECT):          # R14: no third thing, the target is the object itself
            tgt = obj
        if "@" in obj:          # F-b: a class of the table met with the actor class's view, by the generator's own meet
            cls, _a, v = obj.partition("@")
            if tgt == obj:
                tgt = met("VIEW." + v, cls, "target")
            obj = met("VIEW." + v, cls, "object")
        elif tgt in table_classes:          # a class of the table stands on both axes: its object axis under its name, its target axis under its target twin
            tgt = tgt + ".target"
        sc = [("actor", row["actor"]), ("operation", row["operation"]), ("object", obj), ("target", tgt)]
        sc += [tuple(pair.split("=", 1)) for pair in _cells(row["situation"])]
        return row["ruled_by"], row["cite"], [row["cite"]], sc, row["reason"] if row["reason"] not in ("", "-") else "-"

    sight_classes = {}      # (class, view, axis) -> (name, members): the class held by the view of the actor class, a declared set

    def sight_view(view, ocls, omem, axis="object"):
        """The generator's own meet of a class with a view; PART V-F: also on the target axis (the twin of a class of the table)."""
        key = (ocls, view, axis)
        if key not in sight_classes:
            vm = set(m.view_members[view])
            carries = set(KIND_CLASS_PREFIX + k for k in (KIND_GRANT, KIND_RULE))          # AWIG-SW6E PART KD-1: a rule and a grant carry their kind link, and no view holds them: a sight class lists the kind class of their kinds no more (a thing of the kind would join it by the kind class, in every view)
            sight_classes[key] = ("%s@%s" % (ocls, view.split(".", 1)[1]), [x for x in omem if x in vm and x not in carries])
        return sight_classes[key][0]

    def sight(acls, ocls, omem):
        return sight_view(VIEW_OF_ACTOR_CLASS.get(acls, "VIEW.human"), ocls, omem)

    sight_seconds = {}          # AWIG-SW6E PART 4 SITTING 1c (R2, archi :13466 to :13468): (view, axis) -> the name of the class that a meet of the view reads as its SECOND class. A view that the law table names is told by its world and holds no class entry: it is its own second class. A view that the generator lists holds, beside the things it holds, the kind classes of the frame (the founding sets' and the kind classes of the operations' objects, FR1A): the decider reads a class's members by the chain of a thing (its kind step, then its nesting steps), so a thing of kind rule or grant would reach the view by the kind class or by a kind class that its kind is nested in, and no sight reaches a rule or a grant by its kind (SIGHT-IS-LAW; CAP-IS-LAW). A meet reads the view's THINGS by name instead (the class SIGHT.<view>: every thing the view lists, no kind class); a thing of the two kinds that the view lists by name stays in it. Laid once after the meets (lay_sight_seconds).

    def sight_second(view, axis):
        if view in view_rows:
            return view
        key = (view, axis)
        if key not in sight_seconds:
            sight_seconds[key] = "%s.%s" % (SIGHT_PREFIX, view.split(".", 1)[1]) + (".target" if axis == "target" else "")
        return sight_seconds[key]

    def lay_sight_seconds():
        """for each view that the generator lists and each axis that a meet of it reads: the class of the view's things, one member row for each thing the view lists and none for a kind class of the frame (the generator's own list of the view, read from the model; no typed name)"""
        held_back_ = set(KIND_CLASS_PREFIX + k for k in (KIND_GRANT, KIND_RULE))          # the kind classes of a rule and of a grant, and each class that their kind is nested in (KIND_OF_A_KIND's links), read from the kind links and never typed
        while True:
            more_ = set(KIND_CLASS_PREFIX + parent for k, parent in KIND_OF_A_KIND if KIND_CLASS_PREFIX + k in held_back_) - held_back_
            if not more_:
                break
            held_back_ |= more_
        frame_ = (set(kc for kcs in m.founding_sets.values() for kc in kcs) | set(m.own_kind_classes.values())) & held_back_          # PART 4 SITTING 2 (archi :13495 (3)): the view keeps every other kind class, so an object born after the laying is held by its kind
        for (view, axis), name in sorted(sight_seconds.items()):
            b.listed.add(name)
            b.add("class", name, axis, note="the things that the view %s lists, with no kind class of the frame: the second class of each class that the view meets on the %s axis (archi :13467 (c))" % (view, axis))
            for x in m.view_members[view]:
                if x not in frame_:
                    b.add("member", name, axis, x)

    less_meets = {}      # PART CL-1: (less class, view, axis) -> (name, the first class met, the left-out class): a less class met with a view is the first class met with it, less the same left-out class (the left-out class is no list, so it is not met)

    def met(view, cls, axis):
        """the class of the table met with the view on the axis: a members class by sight_view (the twin on the target axis), a less class by its own meet (PART CL-1)"""
        if cls in less_cells:
            key = (cls, view, axis)
            if key not in less_meets:
                first_, out_ = less_cells[cls]
                if first_ in chain_class_names:
                    raise RulesRefused(LESS_BAD, "the less class %s has the chain class %s as its first class: a chain class lists one holder and is met by no view" % (cls, first_), [cls, first_])
                fm_ = met(view, first_, axis)
                name_ = "%s@%s" % (cls if axis == "object" else cls + ".target", view.split(".", 1)[1])
                less_first[name_] = fm_
                less_meets[key] = (name_, fm_, twin(out_, axis))
            return less_meets[key][0]
        if cls in chain_class_names:
            raise RulesRefused(LESS_BAD, "the chain class %s is met by no view" % cls, [cls])
        if cls in inside_cells:
            raise RulesRefused(INSIDE_BAD, "the inside class %s is met by no view: its members are the drafts whose scope lies inside its ceilings" % cls, [cls])
        if cls not in table_members:          # PART RL-1B (b): a class the generator makes (OBJ.rule): the members it laid; PART 4 SITTING 2: on the target axis its twin (OBJ.rule -> TGT.rule)
            cls_ = twin(cls, axis)
            return sight_view(view, cls_, [r_[3] for r_ in b.rows if r_[0] == "member" and r_[1] == cls_ and r_[2] == axis], axis)
        return sight_view(view, cls if axis == "object" else cls + ".target", table_members[cls], axis)

    def block(rid, old_row, family, cites, scopes, note="-", outcome=OUT_PERMIT):
        if rid in written:
            raise RulesRefused(RULE_BORN_TWICE, "the rule %s is written twice" % rid, [rid])
        written[rid] = family
        if rid in left_out:          # PART LT: a rule the table narrows is written by no row (the caller of an openness rule does not even build its scope)
            return False
        if rid in restated:          # PART LT M2 (2): the rule's own rows are the table row's; the rule's other rows (its things, its memberships) stand as the generator writes them
            old_row, family, cites, scopes, note = table_block(restated[rid])
        b.add("rule", rid, old_row, family, note)
        for ax, val in scopes:
            b.add("scope", rid, ax, val)
        b.add("outcome", rid, "-", outcome)
        for c in [family] + [x for x in cites if x != family]:
            b.add("cite", rid, "-", c)
        b.add("decide", rid)
        return True

    def scopes_for(op, actor_cls, obj_cls=None, tgt_cls=None):
        ocn, omem = m.object_class(op)
        oc = obj_cls or sight(actor_cls, ocn, omem)
        tc = tgt_cls or m.target_class(op)[0]
        sc = [("actor", actor_cls), ("operation", op.name), ("object", oc), ("target", tc)]
        return sc

    # ---- the decide-rule region (T-B-006; actor the owner's powers L21, operation DECIDE-DRAFT, object the draft, R10), asserted in z: its founding row, then the LATEST ROWS that are the constraints
    dd = pack.op_by_name["DECIDE-DRAFT"]
    # NOTE[CC11A] D19 the actor axis is the rule-making region's actor set (RULE-MAKERS: the owner at install); PACK-SCOPE (iii) is written for that set only (the test pins its one member)
    block(DECIDE_DRAFT_REGION, "ledger T-B-006", "CAP-IS-LAW", dd.cites() + [SIGHT_IS_LAW, SOP, L07, PACK_SCOPE, "ROOT-NEG-3", OWNER_SETTINGS, SWITCH_RULE], scopes_for(dd, RULE_MAKERS, obj_cls=DRAFTS_DECIDABLE))          # PART 4 SITTING 2: ONE version, its object class DRAFTS.decidable (archi :13421); the four bounds and the fifth clause are the operation's CHECK rows, each citing its own law
    # NOTE[SW6E-B5C] the ROOT-NEG-6 step of this region (its cite row, its decision row and the one scope row sit.conflict-check=run) left: the contradiction check is the operation's own CHECK row (archi's draft_consistency of DECIDE-DRAFT, citing ROOT-NEG-6), read at the decider's form; a decision row that changes no scope is no version, and the copy lays none
    # NOTE[CC11A] D18 D20 D21 the object axis is the class of drafts that carry the bound in their own axes: sight, SOP, L07, PACK-SCOPE (by world, less z, within the owner's reach), then the duty-row drafts left out (the owner-only row)
    # NOTE[CC11A] D23 the seventh row leaves out the owner-only drafts (the duty rows, :9606; the survival region, mtr :9629 (1)); the eighth is the FIFTH clause of the object class (archi :9631 (2), ROOT-NEG-3's force)
    # PART 4 SITTING 2: the six later versions of this region (one for each class of drafts that carried a bound) and the owner-only settings region RULE-MAKING/DECIDE-DRAFT/SETTINGS leave: the bounds are CHECK rows, and the owner's duty rows are held by the law table's row SETTINGS/DECIDE-DRAFT (the same rule: archi :13421 note (c))
    for r in sorted((r_ for r_ in rule_rows if r_["name"] in SETTINGS_LAID_AT_THE_DECIDE_RULE), key=lambda r_: SETTINGS_LAID_AT_THE_DECIDE_RULE.index(r_["name"])):          # PART 4 SITTING 2: the law table's SETTINGS/DECIDE-DRAFT (the same rule as the generated region that left) is laid HERE, where that region stood, so that it is in force at the decision rows of the two floors (the decision act on a rule block lies at that rule's own decision row); SITTING 2d: and the owner's region over his own regions (TABLE_SETTINGS_REGIONS), before it, so that it is in force at the decision rows of the three SETTINGS/ rules
        if r["name"] in SETTINGS_LAID_AT_THE_DECIDE_RULE and r["name"] not in restated:
            block(r["name"], *table_block(r))
            forced_drafts.add(r["name"])
    # NOTE[CC11A] D21 THE BODY'S TWO FLOOR ROWS (archi :9604 (3), z, in force): obligations whose actor is the body; the record level's floor and the stamp depth's floor; no default row is born (the default is the floor by L4)
    acts = sight("SYSTEM", "ACTIVITIES", m.condition_members("ACTIVITIES"))
    block(RECORD_FLOOR_RULE, "board :9604 (3), :9606", RECORD_LEVEL, ["L18"],
          [("actor", BODY_THING), ("operation", RECORD_OP), ("object", acts), ("target", "TGT.activities"), (RECORD_AXIS, LEVEL_FLOOR)],
          "the body's duty row, the record level's floor: the rows the law's state is computed from are recorded always", OUT_RECORDED)
    block(DEPTH_FLOOR_RULE, "board :9604 (3), :9606", STAMP_DEPTH, ["T-B-028"],
          [("actor", BODY_THING), ("operation", STAMP_OP), ("object", acts), ("target", "TGT.activities"), (DEPTH_AXIS, DEPTH_FLOOR)],
          "the body's duty row, the stamp depth's floor: the terminal view runs the seven checks and stamps", OUT_STAMPED)

    # NOTE[FR1A] THE OS's TWO FOUNDING RULES, the founder's assertion (the source cell is a board string, no pack record): the owner may create an operation (a view) whose kind is the class of the frame; the object and the target are the rule's own sets
    for rid, fop in FOUNDING_RULES:
        o_ = pack.op_by_name[fop]
        fset = "FOUNDING.%s" % fop
        block(rid, FOUNDING_SOURCE, FOUNDING_FAMILY, o_.cites(), [("actor", "OWNERS"), ("operation", fop), ("object", fset), ("target", fset + ".target")],
              "the OS's own rule, before the owner's first act: the owner may create a %s (the owner's ruling, board :10289)" % FOUNDING_WHAT[fop])

    for rid, fop in BODY_ACTS_RULES:          # NOTE[FR1D] the body's allowance for the operation: the thing SYSTEM, the owner's rule's sets, the operation's own situation axes
        o_ = pack.op_by_name[fop]
        fset = "FOUNDING.%s" % fop
        block(rid, BODY_ACTS_SOURCE, BODY_ACTS_FAMILY, list(BODY_ACTS_CITES), [("actor", BODY_THING), ("operation", fop), ("object", fset), ("target", fset + ".target")],
              "the OS's own allowance: the body may create %s (archi's table of 13 Nov, board :9919, :9920)" % ("a piece of information" if fop == "CREATE-INFO" else "an operation"))

    # NOTE[SV1P2B] archi :10461 (2): the owner's DECIDED rule, made after the cut (a decide row, never the founder's assertion): the body (the thing SYSTEM) may shed a program of the set the owner names; a test thing of the copy (source 'case fixture'), no real rule
    block(SHED_RULE, CASE_FIXTURE, BODY_ACTS_FAMILY, list(BODY_ACTS_CITES), [("actor", BODY_THING), ("operation", FUNCTION_SHED), ("object", SHED_SET), ("target", SHED_SET_TARGET)],
          "the owner's decided rule over the set of programs he names: the body may shed a program of the set (archi :10461); a test rule of the copy")
    gop = pack.op_by_name[GRANT_FOUNDING_OP]          # NOTE[FR1c5] the founding rule of the owner's rule-making acts of the openness grant: the object and the target are the kind's own classes
    block(GRANT_FOUNDING_RULE, GRANT_FOUNDING_SOURCE, GRANT_FOUNDING_FAMILY, gop.cites(), [("actor", "OWNERS"), ("operation", GRANT_FOUNDING_OP), ("object", GRANT_OBJECT_SET), ("target", GRANT_TARGET_SET)],
          "the OS's own rule, before the owner's first act: the owner may make a rule of the openness grant (archi's table of 13 Nov row 7, board :10371 (4))")
    rop = pack.op_by_name[REVOKE_FOUNDING_OP]          # NOTE[SH1P3fR2] the founding rule of the owner's end of a grant: the same sets as the grant's, the REVOKE operation's own situation axes and cites (the pack's REVOKE reads as its GRANT)
    block(REVOKE_FOUNDING_RULE, REVOKE_FOUNDING_SOURCE, REVOKE_FOUNDING_FAMILY, rop.cites(), [("actor", "OWNERS"), ("operation", REVOKE_FOUNDING_OP), ("object", GRANT_OBJECT_SET), ("target", GRANT_TARGET_SET)],
          "the OS's own rule, before the owner's first act: the owner may end a rule of the openness grant (archi's word of 21 Nov, A3, board :10545, :10555)")

    grant_pos = pack.grant["pos"] if pack.grant else "-"
    grant_rules = []
    def star_scopes(op, c, row):
        """PART V-F (F-a, F-b, F-c): the four axes of the rule the row over the class of operations lays for an operation and an actor class; the operation's own situation axes follow (as scopes_for gives them).
        The object is the row's class met with the actor class's view, or the constant the operation's definition derives (a thing of the model); the target is the object's twin met as the object is, or today's target class where the definition names a target input (tgt_kind);
        an operation the generator gives a class of its own (AMEND-PACK, PART VI's) keeps today's object and target."""
        if m.object_class(op)[0] != "OBJ." + op.obj_kind:
            return scopes_for(op, "CAT." + c)
        view = VIEW_OF_ACTOR_CLASS["CAT." + c]
        cls = row["object"].partition("@")[0]
        const = m.constants.get(op.name)
        if const is not None:
            if const[1] not in m.object_things:
                raise RulesRefused(CONSTANT_NOT_A_THING, "the operation %s derives the constant object %s, which is no thing of the generator's model" % (op.name, const[1]), [op.name, const[1]])
            obj = const[1]
        else:
            obj = met(view, cls, "object")
        if op.tgt_kind is not None:
            tgt = m.target_class(op)[0]
        elif const is not None:
            tgt = obj
        else:
            tgt = met(view, cls, "target")
        return [("actor", "CAT." + c), ("operation", op.name), ("object", obj), ("target", tgt)]

    # ---- AWIG-SW6E PART 4 SITTING 1c (archi :13464 (a) to (d); mgr's R1: the per-operation grants stay, no merged rule is written here). Each grant that the generator writes carries ONE fact row of its operation, opened-for <actor class>; a grant whose scope keeps an object class or a target class of its own (the grouping of an actor class's grants by object class and target class: the group of most grants is the shared one) carries a second, own-region-for <actor class>. The grouping decides it, never a list of names.
    grant_ids = {}          # actor class -> [(operation, grant id, its scopes)] of the grants that are written (not left out), in the operations' order
    for op in m.generic_ops:
        for c in m.actor_cats(op):
            gid = "GRANT/%s/%s" % (op.name, c)
            if gid in left_out:          # PART LT: left out before its scope is built, so no class is declared for it
                written[gid] = OPENNESS_FAMILY
                continue
            grant_ids.setdefault(c, []).append((op, gid, star_scopes(op, c, star_rows[c]) if c in star_rows else scopes_for(op, "CAT." + c)))
    scopes_by_grant = dict((gid, sc) for grants_ in grant_ids.values() for _op, gid, sc in grants_)
    for op in m.generic_ops:
        for c in m.actor_cats(op):
            gid = "GRANT/%s/%s" % (op.name, c)
            if gid in left_out:
                continue
            block(gid, grant_pos, "OPENNESS-GRANT", op.cites(), scopes_by_grant[gid])
            grant_rules.append(gid)
    for fr_ in (GRANT_FOUNDING_RULE, REVOKE_FOUNDING_RULE):          # the two founding rules of the grant are no draft (the rule-making family): each a thing of both axes and of TGT.record by its own rows
        for ax_ in ("object", "target"):
            b.add("thing", fr_, ax_)
        b.add("member", "TGT.record", "target", fr_)
    for r_ in grant_rules:          # NOTE[FR1c5] each GRANT rule a member of OBJ.grant and TGT.grant: its member lines stand in its own write (born_in_candidate writes them inline after its draft row); the sets are sets by condition
        b.add("member", GRANT_OBJECT_SET, "object", r_)
        b.add("member", GRANT_TARGET_SET, "target", r_)
    for name, (fam, family_id) in OWNER_ONLY_OPS.items():
        if name == "DECIDE-DRAFT":
            continue
        op = pack.op_by_name[name]
        old = "ledger T-B-006" if fam == "RULE-MAKING" else ("ledger L21, T-L-045" if fam == "L21" else "steps[6].records[4]")
        block("%s/%s" % (fam, name), old, family_id, op.cites(), scopes_for(op, "OWNERS"))
    block("L21/AMEND-OP", "ledger L21, T-B-004", "L21-OWNER-REGIONS", ["BOOT-INT"],
          [("actor", "OWNERS"), ("operation", "AMEND-OP"), ("object", sight("OWNERS", "OWNER-TIER-OPS", m.owner_tier_ops)), ("target", "TGT.owner-tier-ops")])
    for r in rule_rows:          # PART LT: the table's own rules, laid as the owner's regions are (M2 (1)); a restatement was laid in place of the rule it names
        if r["name"] in restated or (r["name"] in SETTINGS_LAID_AT_THE_DECIDE_RULE and r["name"] in written):
            continue
        if r["name"] in written:
            raise RulesRefused(RULE_BORN_TWICE, "line %d: the generator already writes the rule %s (a restatement names it in its narrows)" % (r["line"], r["name"]), [r["name"]])
        block(r["name"], *table_block(r))
        forced_drafts.add(r["name"])
    block("SYS-RECORD", "steps[5].records[4]", "SYS-RECORD", [],
          [("actor", "SYSTEM"), ("operation", "WRITE-ACTIVITY"), ("object", sight("SYSTEM", "ACTIVITIES", m.condition_members("ACTIVITIES"))), ("target", "TGT.activities")])
    block("OWNER-TUNNEL", "steps[5].records[12]", "OWNER-TUNNEL", [],
          [("actor", "OWNERS"), ("operation", "owner-tunnel-consumer"), ("object", sight("OWNERS", "INSTRUCTIONS", m.condition_members("INSTRUCTIONS"))), ("target", "SYSTEM"), ("sit.through", "owner-tunnel")])
    block("EXTERNAL-TUNNEL", "steps[5].records[13]", "EXTERNAL-TUNNEL", [],
          [("actor", "EXTERNAL-SENDERS"), ("operation", "external-tunnel-consumer"), ("object", sight("EXTERNAL-SENDERS", "TUNNEL-REQUESTS", m.condition_members("TUNNEL-REQUESTS"))), ("target", "TGT.tunnel-targets"),
           ("sit.through", "t1"), ("sit.identity-at-tunnel", "verified")])
    # NOTE[CC11A] D15 NET-LAW-FILTER's region: the actor axis is the outside source the rule's text names (checked above by command), the operation the crossing in (SOCKET-CONNECT), the object and target the operation's declared kinds, the situation the operation's checks
    fop = pack.op_by_name[FILTER_OP]
    block("%s/%s" % (FILTER_RULE, FILTER_OP), "steps[20].records[0]", FILTER_RULE, [], scopes_for(fop, OUTSIDE_CLASS))

    # NOTE[CC11A] D6 D18 SOP's relation is a pair (actor, the object's maker), written by link rows (made-by) as one box per actor: REVIEW's grant is BORN as the boxes, their first and only rows (no wide row, no retirement)
    review = pack.op_by_name["REVIEW"]
    ocls, omem = m.object_class(review)
    for c in CATS:
        for a in ACTORS_BY_CAT[c]:
            mem = [x for x in omem if x in set(m.view_members[VIEW_OF_ACTOR_CLASS["CAT." + c]]) and m.made_by.get(x) != a]
            name = "%s@%s~%s" % (ocls, c, a)
            first_ = sight_view(VIEW_OF_ACTOR_CLASS["CAT." + c], ocls, omem)          # NOTE[SW6E-P4A] the kind held by the view (the meet of the two), less the things whose own rows state that the actor made them: a class less a class, the left-out class a fact of the link rows made-by
            declared_members[name] = list(mem)
            lay_less(name, first_, lay_made_by(name, a), "object", "the kind held by the view of %s less what %s made (link rows made-by, C08's exclusion of a linked thing)" % (c, a))
            tcls = m.target_class(review)[0]
            block("SOP/REVIEW/%s" % a, grant_pos, "OPENNESS-GRANT", review.cites() + [SOP],
                  [("actor", a), ("operation", "REVIEW"), ("object", name), ("target", tcls)], "no maker reviews its own object")


    # NOTE[CC11A] D18 four drafts awaiting a decision (case fixtures, no decide row): one carries every bound, three lack one in their own axes (CASES C43a to C43d)
    fw, rv, ds = pack.op_by_name["FILE-WRITE"], review, pack.op_by_name["DESIGNATE-SUCCESSOR"]
    fixtures = (
        (DRAFT_OK, "a draft grant of FILE-WRITE to the human class over the files the class's view holds: carries every bound", scopes_for(fw, "CAT.human")),
        (DRAFT_WIDE, "a draft grant of FILE-WRITE to the human class over every file: lacks the sight bound", scopes_for(fw, "CAT.human", obj_cls=m.object_class(fw)[0])),
        (DRAFT_SELF, "a draft grant of REVIEW to the human class over the kind, x2 included: lacks the SOP bound", [("actor", "CAT.human"), ("operation", "REVIEW"), ("object", sight("CAT.human", *m.object_class(rv))), ("target", m.target_class(rv)[0])]),
        (DRAFT_NONHUMAN, "a draft grant of DESIGNATE-SUCCESSOR to the owner over any actor: lacks the L07 bound", [("actor", "OWNERS"), ("operation", "DESIGNATE-SUCCESSOR"), ("object", SUCC_ANY), ("target", m.target_class(ds)[0])]),
    )
    fixtures = tuple((rid, note, sc, "OPENNESS-GRANT", OUT_PERMIT) for rid, note, sc in fixtures)
    # NOTE[CC11A] D20 three AMEND-PACK grant drafts (CASES C43g, C43h, C43j): by world w1 less z (carries the bound), by world root with the z packs (lacks (ii)), a hand list naming no world (lacks (i))
    ap = pack.op_by_name["AMEND-PACK"]

    def pack_draft(cls, mem):
        return [("actor", "CAT.human"), ("operation", "AMEND-PACK"), ("object", sight("CAT.human", cls, mem)), ("target", m.target_class(ap)[0])]

    # NOTE[CC11A] D21 five duty-row drafts of the body (CASES C46a, C46c, C46d, C46f, C46g): two within the bounds, one written with a view's id, one below the floor, one beyond the ceiling
    def duty_draft(axis, cls, obj=None):
        return [("actor", BODY_THING), ("operation", DUTY_OP[axis]), ("object", obj or acts), ("target", "TGT.activities"), (axis, cls)]

    fixtures += (
        (DRAFT_PACK_W1, "a draft grant of AMEND-PACK to the human class over the packs of the world w1 less the z rows: carries the bound by world", pack_draft(PACKS_W1, m.packs_of(CHILD_WORLD)), "OPENNESS-GRANT", OUT_PERMIT),
        (DRAFT_PACK_Z, "a draft grant of AMEND-PACK to the human class over the packs of the root, the z rows included: lacks the z exclusion", pack_draft(PACKS_ROOT, m.packs_of(ROOT_WORLD, less_z=False)), "OPENNESS-GRANT", OUT_PERMIT),
        (DRAFT_PACK_HAND, "a draft grant of AMEND-PACK to the human class over a hand list of packs: lacks the form by world", pack_draft(PACKS_HAND, ["pk1", "pk9"]), "OPENNESS-GRANT", OUT_PERMIT),
        (DRAFT_DUTY_RECORD, "a draft record-level duty row of the body: the floor's kinds and FILE-WRITE, within the bounds", duty_draft(RECORD_AXIS, "LEVEL.floor+FILE-WRITE"), RECORD_LEVEL, OUT_RECORDED),
        (DRAFT_DUTY_LOW, "a draft record-level duty row of the body: FILE-WRITE alone, below the floor", duty_draft(RECORD_AXIS, "LEVEL.FILE-WRITE"), RECORD_LEVEL, OUT_RECORDED),
        (DRAFT_DUTY_GATE, "a draft record-level duty row of the body: the floor's kinds and a kind below the gate, beyond the ceiling", duty_draft(RECORD_AXIS, "LEVEL.floor+below-the-gate"), RECORD_LEVEL, OUT_RECORDED),
        (DRAFT_DUTY_DEPTH, "a draft stamp-depth duty row of the body: one step up the act's climb, within the bounds", duty_draft(DEPTH_AXIS, "DEPTH.one-step"), STAMP_DEPTH, OUT_STAMPED),
        (DRAFT_DUTY_OFF, "a draft stamp-depth duty row of the body written with the id of a view off the act's climb", duty_draft(DEPTH_AXIS, "DEPTH.off-climb"), STAMP_DEPTH, OUT_STAMPED),
        (DRAFT_PACK_W2, "a draft grant of AMEND-PACK to the human class over the packs of the world w2 less the z rows: carries the bound by world", pack_draft(PACKS_W2, m.packs_of(WORLD_2)), "OPENNESS-GRANT", OUT_PERMIT),
        (DRAFT_PACK_ROOT, "a draft grant of AMEND-PACK to the human class over the packs of the root less the z rows: carries the bound by world", pack_draft(PACKS_NOT_Z, m.packs_not_z()), "OPENNESS-GRANT", OUT_PERMIT),
    )
    # NOTE[CC11A] D27 three duty-row drafts FOR A REGION (CASES C48b to C48d): the stamp depth for the acts in w1 and in w2, the record level for the acts in w1
    a_w1 = sight("SYSTEM", ACTS_W1, [x for x in CASE_ACTS if ACT_WORLDS.get(x) == CHILD_WORLD])
    a_w2 = sight("SYSTEM", ACTS_W2, [x for x in CASE_ACTS if ACT_WORLDS.get(x) == WORLD_2])
    fixtures += (
        (DRAFT_DUTY_DEPTH_W1, "a draft stamp-depth duty row of the body for the acts in w1: one step up", duty_draft(DEPTH_AXIS, "DEPTH.one-step", a_w1), STAMP_DEPTH, OUT_STAMPED),
        (DRAFT_DUTY_DEPTH_W2, "a draft stamp-depth duty row of the body for the acts in w2: one step up", duty_draft(DEPTH_AXIS, "DEPTH.one-step", a_w2), STAMP_DEPTH, OUT_STAMPED),
        (DRAFT_DUTY_RECORD_W1, "a draft record-level duty row of the body for the acts in w1: the floor's kinds and FILE-WRITE", duty_draft(RECORD_AXIS, "LEVEL.floor+FILE-WRITE", a_w1), RECORD_LEVEL, OUT_RECORDED),
    )

    # NOTE[CC11A] D23 five delegation drafts (CASES C43k to C43p, C46b, C46e, C47b): regions over decide-rule, each its actor the delegate and its object class the drafts it may decide; the owner decides them
    def deleg_draft(actor, cls):
        return [("actor", actor), ("operation", "DECIDE-DRAFT"), ("object", cls), ("target", "TGT.record")]

    b.add("class", DRAFTS_UNBOUNDED, "object", note="a hand class of drafts naming DRAFT/wide-sight, a draft without the sight bound: the object class of the delegation that lacks the fifth clause")
    b.add("member", DRAFTS_UNBOUNDED, "object", DRAFT_WIDE)
    fixtures += (
        (DRAFT_DELEG_W1, "a delegation region to bob over the drafts within w1 (the pack grant drafts whose world lies in w1, and the delegations within them)", deleg_draft(DELEGATE, DRAFTS_IN_W1), DELEGATION, OUT_PERMIT),
        (DRAFT_DELEG_UNB, "a delegation region to bob whose object class names an unbounded draft: lacks the fifth clause", deleg_draft(DELEGATE, DRAFTS_UNBOUNDED), DELEGATION, OUT_PERMIT),
        (DRAFT_DELEG_BOB, "a delegation region to bob over the drafts the decide-rule region holds (the world 'delegate')", deleg_draft(DELEGATE, DRAFTS_DECIDABLE), DELEGATION, OUT_PERMIT),
        (DRAFT_SUB_W1, "bob's delegation region to alice over the drafts within w1: within bob's own region", deleg_draft("alice", DRAFTS_IN_W1), DELEGATION, OUT_PERMIT),
        (DRAFT_SUB_ROOT, "bob's delegation region to alice over the pack grant drafts within the root: beyond bob's own region", deleg_draft("alice", DRAFTS_IN_ROOT), DELEGATION, OUT_PERMIT),
        # NOTE[CC11A] D27 the owner's delegations inside his own settings (CASES C48a, C48e, C49a): the stamp depth for w1, bob's sub-delegation of it, the survival region's draft
        (DRAFT_DELEG_DEPTH_W1, "a delegation region to bob over the stamp-depth duty-row drafts for the acts in w1: inside the owner's setting", deleg_draft(DELEGATE, DRAFTS_DEPTH_W1), DELEGATION, OUT_PERMIT),
        (DRAFT_SUB_DEPTH_W1, "bob's delegation region to alice over the stamp-depth duty-row drafts for the acts in w1: within bob's own region", deleg_draft("alice", DRAFTS_DEPTH_W1), DELEGATION, OUT_PERMIT),
    )
    for rid, note, sc, fam, outc in fixtures:
        b.add("rule", rid, CASE_FIXTURE, fam, note)
        for ax, val in sc:
            b.add("scope", rid, ax, val)
        b.add("outcome", rid, "-", outc)
        b.add("cite", rid, "-", fam)

    # ---- the classes the sight bound names (declared sets), then the classes of drafts that carry each bound, computed from the drafts' own axes in the rows above
    for (ocls_, view, axis_), (name, mem) in sorted(sight_classes.items()):
        if mem and axis_ == "object" and ((ocls_ not in m.sources and ocls_ not in table_world) or ocls_.startswith(GL.WORLD_LISTED)):          # NOTE[SW6E-P4A] a class by world (its member rows leave below, the decider computes it) is no meet; a class of the listed worlds (PACKS.) is one, its definition row kept a class that a view and a class tell and that holds a thing is THE MEET of the two, read at the act's line: it lists no member (the list below it is what the generator's bounds read of it)
            declared_members[name] = list(mem)
            lay_meet(name, ocls_, sight_second(view, axis_), axis_, "the class %s held by %s: the meet of the class and of the things the view lists, read at the act's line, a class that lists no member" % (ocls_, view))
            if ocls_ in m.sources:          # the definition row of a class of the listed worlds stays as it was (the generator's bounds read it)
                b.add("link", NESTING_SOURCE, name, m.sources[ocls_])
            elif ocls_ in table_world:
                b.add("link", NESTING_SOURCE, name, table_world[ocls_])
            continue
        b.add("class", name, axis_, note="the class %s held by %s, a declared set, stored as the smaller class" % (ocls_, view))
        for x in mem:
            b.add("member", name, axis_, x)
        if ocls_ in m.sources:          # NOTE[CC11A] D20 the class a view holds of a class by world is a class by world too: its definition row names the same nesting source
            b.add("link", NESTING_SOURCE, name, m.sources[ocls_])
        elif ocls_ in table_world:          # PART V-F: the same of a class of the table that lists a world
            b.add("link", NESTING_SOURCE, name, table_world[ocls_])
    lay_sight_seconds()          # AWIG-SW6E PART 4 SITTING 1c: after the meets, the class of the two kinds and the views less it
    for (cls_, view_, axis_), (name_, fm_, out_) in sorted(less_meets.items()):          # PART CL-1: the less classes met with a view, after the classes they take their first class from
        lay_less(name_, fm_, out_, axis_, "the less class %s held by %s, a declared condition: its first class met with the view, less the same left-out class" % (cls_, view_))
    for cls, world in m.draft_sources.items():        # NOTE[CC11A] D23 the definition rows of the delegation classes by world
        b.add("link", NESTING_SOURCE, cls, world)
    # ---- PART LT: the guards on what the table narrowed (each can fail; the plants show it)
    nothing = sorted(x for x in narrowed if x not in written)
    if nothing:
        raise RulesRefused(NARROWS_NOTHING, "the table narrows rules the generator does not write: %s" % ", ".join(nothing), nothing)
    for x, nrs in sorted(narrowed.items()):
        if written[x] == OPENNESS_FAMILY:
            if x in restated:
                raise RulesRefused(OPENNESS_RESTATED, "the openness rule %s is only left out (a NARROW row), never restated" % x, [x])
        elif x not in restated and not any(q["law_path"] == nr["law_path"] for nr in nrs for q in rule_rows):
            raise RulesRefused(LAW_RULE_LEFT_OUT, "the law rule %s is left out with no RULE row of the table citing the same law (%s) to replace it: a row may restate a law rule, never only remove it" % (x, nrs[0]["law_path"]), [x])
    order, family, first, cmem = scopes_of_rows(b.rows)
    links = links_of_rows(b.rows)

    def members(axis, value):
        """The members a class's rows declare (a read of the declarations, no membership reading: those are calls to region_query.relation). A less class (PART CL-1) declares none: the bounds read its first class, which holds all it holds."""
        if value in declared_members:          # NOTE[SW6E-P4A] a meet or a 'less what a made' class lists no row: the generator's bounds read the members it held before it was computed
            return set(declared_members[value]) or set([value])
        if value in less_first:
            return members(axis, less_first[value])
        return set(cmem.get((axis, value), ())) or set([value])

    drafts = [r for r in order if written.get(r, family[r]) != "CAP-IS-LAW" or r in forced_drafts]          # PART LT: a restated rule stays as the generator wrote it
    flags = dict((r, bounds_of(first[r], members, m, links)) for r in drafts)
    base_records = [x for x in m.members["record"] if x in set(m.view_members["VIEW.owners"])]
    known = set(m.object_things)
    for r in drafts:
        if r not in known:
            b.add("thing", r, "object")
            b.add("thing", r, "target")
        b.add("member", "TGT.record", "target", r)
    sets = class_sets(drafts, flags, first, members, links, base_records)
    notes = {DRAFTS_SIGHT: "the drafts that carry the SIGHT-IS-LAW bound: the object axis is written within the things the actor class's view holds",
             DRAFTS_SOP: "the drafts that carry the sight and SOP bounds: a draft about REVIEW has an actor axis that excludes the maker of the object",
             DRAFTS_L07: "the drafts that carry the sight, SOP and L07 bounds: a draft about a succession has the human class on its successor axis",
             DRAFTS_PACK: "the drafts that carry the sight, SOP, L07 and PACK-SCOPE bounds: a draft about AMEND-PACK has its object class written by world, less the z packs, its world under the root",
             DRAFTS_NOT_OWNER_ONLY: "the drafts that carry the four bounds and are no owner-only draft: the duty rows of the body are the owner's alone",
             DRAFTS_ATTENUATED: "the decide-rule region's object class with its FIFTH clause: a delegation only when its own object class lies within this class (containment, C11, W13; ROOT-NEG-3's force)",
             DRAFTS_DUTY: "the duty-row drafts of the body that carry the four bounds and lie within the ceiling of their setting (obligations only add), and the delegations inside the owner's setting",
             DRAFTS_IN_W1: "the delegation class by world w1: the pack grant drafts whose world lies within w1, and the delegations whose object class lies within this class (the fifth clause read on the delegate's region)",
             DRAFTS_IN_ROOT: "the delegation class by world root: the pack grant drafts whose world lies within the root, and the delegations whose object class lies within this class",
             DRAFTS_DEPTH_W1: "the delegation class by world w1 inside the owner's setting: the stamp-depth duty-row drafts for the acts in w1, and the delegations whose object class lies within this class"}
    for name in tuple(m.draft_sources):          # PART 4 SITTING 2: the seven classes of drafts that carried a bound leave (the law table's DRAFTS.decidable and the CHECK rows state what they stated); the three delegation classes of the generator's own test world stay listed, named
        b.add("class", name, "object", note=notes[name])
        for x in sets[name]:
            b.add("member", name, "object", x)
    m.flags = flags
    m.sets = dict(sets)
    for hand_cls in (DRAFTS_UNBOUNDED,):          # the declared object class of the delegation, as its rows declare it
        m.sets[hand_cls] = tuple(sorted(members("object", hand_cls)))
    m.first = first
    m.decided_drafts = [r for r in drafts if r in set(x[1] for x in b.rows if x[0] == "decide")]
    m.draft_ids = drafts

    # ---- AWIG-SW6E PART RL-1B: the ceilings an inside cell names are classes or things of the axis they are named on (read here, once every row of the generator stands); then the classes the table's rows replace are laid in the place of the generator's own lists
    seen_cls_ = set()
    for r_ in b.rows:          # a class the generator makes is taken by a 'less' or 'inside' row ONLY: a typed list of members (a 'names' or 'lists' row of the same name) would lay the class a second time
        if r_[0] == "class":
            if (r_[2], r_[1]) in seen_cls_:
                raise RulesRefused(TYPED_MEMBER, "the class %s on the axis %s is laid twice: a class the generator makes is replaced by a less or inside row, never by a typed list of members" % (r_[1], r_[2]), [r_[1]])
            seen_cls_.add((r_[2], r_[1]))
    known_ = set((r_[2], r_[1]) for r_ in b.rows if r_[0] in ("class", "thing"))
    for n_, boxes_ in inside_cells.items():
        for box_ in boxes_:
            for ax_, ceiling_ in box_:
                if (ax_, ceiling_) not in known_:
                    raise RulesRefused(INSIDE_BAD, "the inside class %s names the ceiling %s on the axis %s, and the generator holds no class or thing of that name on that axis" % (n_, ceiling_, ax_), [n_, ax_, ceiling_])
    for n_ in sorted(replaced, key=lambda x: [r_["name"] for r_ in table if r_["row"] == ROW_CLASS].index(x)):
        at_ = next((r_ for r_ in b.rows if r_[0] == "class" and r_[1] == n_), None)
        if at_ is None:
            raise RulesRefused(LESS_BAD, "the generator makes no class named %s" % n_, [n_])
        note_ = table_classes[n_]["reason"] if table_classes[n_]["reason"] not in ("", "-") else "a class of the law table (%s)" % table_classes[n_]["members"]
        if n_ in less_cells:
            lay_less(n_, less_cells[n_][0], less_cells[n_][1], at_[2], note_)
        elif n_ in fact_cells:          # PART 4 SITTING 2: a fact class (RULES.constitutional, OWNER-TIER-OPS) takes the place of its generated list; its twin on the target axis stands beside it
            lay_fact(n_, fact_cells[n_][0], fact_cells[n_][1], at_[2], note_)
            lay_fact(n_ + ".target", fact_cells[n_][0], fact_cells[n_][1], "target", note_)
        else:
            lay_inside(n_, inside_cells[n_], at_[2], note_)
        tw_ = REPLACED_TWIN.get(n_)          # PART 4 SITTING 2: the target twin of a replaced class (RULES.ordinary -> TGT.rules, OWNER-TIER-OPS -> TGT.owner-tier-ops) takes the same form, its parts on the target axis
        if tw_ is not None:
            if not any(r_[0] == "class" and r_[1] == tw_ for r_ in b.rows):
                raise RulesRefused(LESS_BAD, "the generator makes no class named %s (the target twin of %s)" % (tw_, n_), [n_, tw_])
            if n_ in less_cells:
                lay_less(tw_, twin(less_cells[n_][0], "target"), twin(less_cells[n_][1], "target"), "target", note_)
            elif n_ in fact_cells:
                lay_fact(tw_, fact_cells[n_][0], fact_cells[n_][1], "target", note_)
    for r in founds_rows(table):          # PART LT-E: one side line for each FOUNDS row, at the file's end: the operation founds the thing its input names (the chain writes the founding-word row from it)
        b.add("link", MINTS_WORD, r["operation"], r["object"], "the law table's FOUNDS row %s: %s founds the thing its input %s names (the law at %s)" % (r["name"], r["operation"], r["object"], r["law_path"]))
    header = [
        "AWIG-RULES-AS-REGIONS v0.1, 2026-11-06, written by AWIG-CC11A (build c1) from the founding pack (src/awigos/founding/founding-pack.json, read only) and the operations side file, by tools/regions/rules_as_regions.py --write-side.",
        "Each row is one line of the stream, in order. name: a born name. thing: a thing on an axis (a region of itself alone). class: a class thing on an axis; member: a thing linked to the class. link: a relationship row. rule: a rule thing (its old row, its family).",
        "scope: the rule's class or thing on an axis (the latest scope row before a decide row is the rule's scope on that axis from that row). outcome: the acceptable region of what then happens (the act's own point, allowed). cite: the law or family the rule is read under.",
        "narrows: the wide rule a box narrows. decide: the decision row (the rule is in force from the next line). retire: the retirement row. A narrowing is a later scope row of the same rule, or a retirement with the smaller boxes born after it.",
        "The operations list: the pack's CREATE-OP records and the held-world acts of the operations side file the pack lacks. The actor classes: the categories of CONST-ACTOR-CATEGORY. The view classes: one per actor class (design/79 section 9).",
        "A link of the relation nesting-link places its object in the world its target names (W13, L14); a link of the relation nesting-source is the definition row of a class by world: its members are the packs whose chain of nesting links passes through that world.",
        "The body's duty rows are obligations (C16: the outcome a situation class, OUT.recorded or OUT.stamped) whose actor is the body; the record level is a class on sit.record-level (kinds of act), the stamp depth a class on sit.stamp-depth (steps up the act's declared nesting).",
    ]
    # AWIG-SW6E BUILD 4A-3 (b) (archi :13144 to :13146, mtr's text 3fb7f9db): THE 20 WORLD CLASSES LIST NO MEMBER ROW. A class told by a world (its definition row, the nesting-source link, names a world; the classes whose listing the decider keeps, GL.WORLD_LISTED, are no world class here)
    # is computed by the decider from the recorded chain of each thing (loop.Record.computed_member); its class row and its definition row stay, its member rows are written by no line. The kind classes' listing among them leaves with them; the DEPTH classes (nesting classes of the stamp depth) keep their rows.
    world_classes = set(r[2] for r in b.rows if r[0] == "link" and r[1] == NESTING_SOURCE and not r[2].startswith(GL.WORLD_LISTED))
    b.rows = [r for r in b.rows if not (r[0] == "member" and r[1] in world_classes)]
    # AWIG-SW6E PART KD-1 (archi :13170, :13148 (e); marked lines [A3], [A4]): EVERY THING HAS ONE KIND, STATED AT ITS BIRTH. The kind sets (OBJ.<k>, TGT.<k>) list no member row of a thing that carries its kind: a rule that the generator births carries a link into class:grant (a GRANT rule) or class:rule (any other); a case fixture of one kind a link into its kind class;
    # one nesting link states that a grant and a rule are each a kind of record. A thing that keeps its listing (an actor, whose kind comes from the act's input; a thing that no view but the OS's holds) and a class told by a condition keep theirs, named in the model's kind_kept.
    keep_listed_ = dict((x, "an actor: its kind comes from the act's input (marked line [A4])") for x in set(m.all_actors) | set(NO_CLASS_ACTORS) | set(OUTSIDE_SOURCES))
    keep_listed_.update((x, "K-z, held by no view but the OS's: the cases of 'outside' read it as it stands, so no kind link is laid (the part moves no case)") for x in m.outside)
    for x in sorted(set(r_[1] for r_ in b.rows if r_[0] == "rule") & pack_births):          # AWIG-SW6E PART 4 SITTING 2: a rule block that a record of the pack bears (SYS-RECORD, OWNER-TUNNEL, EXTERNAL-TUNNEL, the owner's rule-making regions) is of the kind rule in the copy by the frame; the scratch world holds no frame, so it keeps its listing in the kind set of the record, named (KD-1's kept): the decide-rule region's class DRAFTS.decidable reads the kind record
        if x != SETTINGS_REGION and not any(r_[0] == "link" and r_[1] == NESTING_LINK and r_[2] == x for r_ in b.rows):
            b.add("member", "OBJ.record", "object", x)
    b.rows, m.kind_of, m.kind_kept = kind_statements(b.rows, b.fixtures, keep_listed_, pack_births, grant_rules)
    m.meet_listing = dict((k, tuple(v)) for k, v in declared_members.items())          # NOTE[SW6E-P4A] each meet and each 'less what a made' class -> the members it held before it was computed (the frozen listing of the class, kept for the proof; the side file lists none of them)
    return b.text(header), m


# ---------------------------------------------------------------------------------------------------------------------------------- reading the side file

def parse_side(text):
    """-> [(kind, name, axis, value, note, lineno)] the rows of the side file; a row of an unknown kind or one that says the words of a refusal is refused by name."""
    out = []
    for n, ln in enumerate(text.split("\n"), 1):
        if not ln.strip() or ln.startswith("#") or ln.startswith("kind\t"):
            continue
        cells = ln.split("\t")
        if len(cells) != len(SIDE_COLUMNS):
            raise RulesRefused(BAD_ROW, "line %d has %d cells, not %d" % (n, len(cells), len(SIDE_COLUMNS)), [ln])
        if cells[0] not in SIDE_KINDS:
            if DENY_WORDS.search(cells[0]):
                raise RulesRefused(DENY_ROW, "line %d is a row of the kind %r: a rule is an allowed region and nothing denies (L4)" % (n, cells[0]), [ln])
            raise RulesRefused(UNKNOWN_KIND, "line %d has the row kind %r" % (n, cells[0]), [ln])
        for c in cells[1:]:
            if DENY_WORDS.search(c):
                raise RulesRefused(DENY_ROW, "line %d says a word of refusal in a name, an axis, a value or a note: %r (L4)" % (n, c), [ln])
        out.append(tuple(cells) + (n,))
    return out


def store_rows(side):
    """-> [dict] the rows of the scratch record, in the side file's order: seeds, the acts' births, every name's birth, then the regions and the rule rows."""
    names, order = {}, []

    def see(x):
        if x not in names:
            names[x] = True
            order.append(x)

    relations = []
    for kind, a, b_, c, d, _ in side:
        if kind == "link" and a in DEFINITION_ROW_WORDS:
            continue          # NOTE[SV1P2B] a definition row (kind, shape, range) is no row of the scratch record: its target is the name of a held thing with spaces in it, which the written form cannot spell; the scratch record reads no definition
        if kind in ("name", "thing", "class", "rule", "scope", "outcome", "cite", "narrows", "decide", "retire"):
            see(a)
        if kind == "member":
            see(a)
            see(c)
        if kind == "link":
            see(b_)
            see(c)
            if a in (NESTING_LINK, NESTING_SOURCE):          # NOTE[CC11A] D24 no new act word: the act is CREATE-RELATIONSHIP, the detail NS or field-range
                see(CREATE_REL)
                see(NS_DETAIL if a == NESTING_LINK else FIELD_RANGE)
            elif a not in relations:
                relations.append(a)
        if kind == LOAD:
            see(a)
            see(INCARNATION_LOAD)
        if kind == SHED:
            see(a)
            see(FUNCTION_SHED)
        if kind in ("scope", "outcome", "cite", "narrows") and c != "-":
            see(c)
    rows = [{"actor": CREATOR, "action": CREATE, "object": s} for s in rs.vw.SEEDS]
    rows += [{"actor": CREATOR, "action": CREATE, "object": x} for x in rs.ACTS + ACT_NAMES + tuple(relations)]
    rows += [{"actor": CREATOR, "action": CREATE, "object": n} for n in order]
    for kind, a, b_, c, d, _ in side:
        if kind == "link" and a in DEFINITION_ROW_WORDS:
            continue
        if kind in ("thing", "class"):
            region = rs.region_name(b_, a)
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.REGION, b_), "object": region, "target": a})
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.HOLDS, b_), "object": a, "target": region})
        elif kind == "member":
            rows.append({"actor": CREATOR, "action": line_form.Detailed(rs.HOLDS, b_), "object": c, "target": rs.region_name(b_, a)})
        elif kind == "link" and a in (NESTING_LINK, NESTING_SOURCE):
            rows.append({"actor": CREATOR, "action": CREATE_REL, "object": b_, "target": line_form.Detailed(c, NS_DETAIL if a == NESTING_LINK else FIELD_RANGE)})
        elif kind == "link":
            rows.append({"actor": CREATOR, "action": a, "object": b_, "target": c})
        elif kind == LOAD:
            rows.append({"actor": CREATOR, "action": INCARNATION_LOAD, "object": a})
        elif kind == SHED:
            rows.append({"actor": CREATOR, "action": FUNCTION_SHED, "object": a})
        elif kind == "scope":
            rows.append({"actor": CREATOR, "action": line_form.Detailed(SCOPE, b_), "object": a, "target": c})
        elif kind in ("outcome", "cite", "narrows"):
            rows.append({"actor": CREATOR, "action": kind, "object": a, "target": c})
        elif kind in ("decide", "retire"):
            rows.append({"actor": CREATOR, "action": kind, "object": a, "target": a})
    return rows


# ---------------------------------------------------------------------------------------------------------------------------------- the rule book: the rules as the rows lay them

class RuleBook(object):
    """The rules read from a stream of events [(kind, rule, axis, value)] in line order (the side file's rows, or the store's decoded rows): per rule its decision rows with the scope in effect at each, its retirements, its cites.
    Refuses by name: a decision row whose scope lacks one of the four act axes, or an outcome (the rule is a statement), and a narrowing beside a wide rule still in force."""

    def __init__(self, events):
        self.pos = 0
        self.versions = {}       # rule -> [(position of the decide row, {axis: value}, outcome)]
        self.retires = {}        # rule -> [positions]
        self.cites = {}          # rule -> [laws in order]
        self.cite_rows = []      # [(position, rule, law)]
        self.narrows = {}        # rule -> [wide rules]
        self.order = []
        pend, scope_now, outcome_now = {}, {}, {}
        for pos, (kind, rule, axis, value) in enumerate(events, 1):
            if kind == SCOPE:
                if value in ("*", "any", "all"):
                    raise RulesRefused(AXIS_READS_ANY, "the rule %s reads %r on the axis %s: an axis left out never reads 'any', and 'all staff' is a declared class written on its axis" % (rule, value, axis), [rule, axis])
                pend.setdefault(rule, {})[axis] = value
            elif kind == OUTCOME:
                outcome_now[rule] = value
            elif kind == CITE:
                self.cite_rows.append((pos, rule, value))
                self.cites.setdefault(rule, [])
                if value not in self.cites[rule]:
                    self.cites[rule].append(value)
            elif kind == NARROWS:
                self.narrows.setdefault(rule, []).append(value)
            elif kind == DECIDE:
                cur = dict(scope_now.get(rule, {}))
                cur.update(pend.pop(rule, {}))
                missing = [a for a in ACT_AXES if a not in cur]
                if missing:
                    raise RulesRefused(AXIS_UNNAMED, "the rule %s names no value on the axis %s at its decision row (an axis left out never reads 'any')" % (rule, ", ".join(missing)), [rule] + missing)
                if rule not in outcome_now:
                    raise RulesRefused(NO_OUTCOME, "the rule %s has no outcome at its decision row (a rule with no outcome is a statement)" % rule, [rule])
                scope_now[rule] = cur
                if rule not in self.order:
                    self.order.append(rule)
                self.versions.setdefault(rule, []).append((pos, cur, outcome_now[rule]))
            elif kind == RETIRE:
                self.retires.setdefault(rule, []).append(pos)
        self.length = len(events)
        self.undecided = dict((r, dict(sc)) for r, sc in pend.items() if r not in self.versions)       # drafts awaiting a decision: their scope rows (D18)
        for rule, wides in self.narrows.items():
            first = self.versions[rule][0][0]
            for w in wides:
                rets = self.retires.get(w, [])
                if not any(r < first for r in rets):
                    raise RulesRefused(NARROWING_BESIDE_WIDE, "the rule %s narrows %s, which is still in force at the line of its decision row (%d)" % (rule, w, first), [rule, w])
        for rule, cs in self.cites.items():
            # a rule whose family (its first cite) is a narrowing, with one row only and no wide rule named, stands beside the wide one it was meant to narrow
            if rule in self.versions and cs and cs[0] in NARROWERS and len(self.versions[rule]) == 1 and rule not in self.narrows:
                raise RulesRefused(NARROWING_BESIDE_WIDE, "the rule %s is a narrowing (%s) with one decision row and no wide rule it narrows or retires" % (rule, cs[0]), [rule])

    def scope_at(self, rule, at):
        """The rule's scope in force at the line position `at`, or None when it is not in force: from the line after its latest decision row before `at`, to its retirement row."""
        best = None
        for p, sc, oc in self.versions.get(rule, ()):
            if p < at:
                best = (p, sc)
        if best is None:
            return None
        if any(best[0] < r < at for r in self.retires.get(rule, ())):
            return None
        return best[1]


def events_of_side(side):
    out = []
    for kind, a, b_, c, d, _ in side:
        if kind in (SCOPE,):
            out.append((SCOPE, a, b_, c))
        elif kind in (OUTCOME, CITE, NARROWS):
            out.append((kind, a, None, c))
        elif kind in (DECIDE, RETIRE):
            out.append((kind, a, None, None))
        elif kind == "link":
            continue
        else:
            continue
    return out


# ---------------------------------------------------------------------------------------------------------------------------------- the scratch record

class Record(object):
    """The scratch record read back from its lines: the store's regions as member sets per axis, the rule book from the decoded rows."""

    def __init__(self, lines, table):
        self.lines, self.table = list(lines), table
        self.store = rs.Store(self.lines, table)
        self.sets = {}
        for rec in self.store.regions.values():
            self.sets.setdefault(rec["axis"], {})[rec["term"]] = frozenset(rec["members"])
        events = []
        self.made_by = []
        self.links = Links()             # NOTE[CC11A] D20 the nesting links and the classes' nesting sources, read back from the rows
        for ln in self.lines:
            row, _, _ = line_form.decode_line(ln, table)
            act = row["action"]
            if isinstance(act, line_form.Detailed) and act.value == SCOPE:
                events.append((SCOPE, row["object"], act.extra, row["target"]))
            elif act in (OUTCOME, CITE, NARROWS):
                events.append((act, row["object"], None, row["target"]))
            elif act in (DECIDE, RETIRE):
                events.append((act, row["object"], None, None))
            elif act == MADE_BY:
                self.made_by.append((row["object"], row["target"]))
            elif act == CREATE_REL and isinstance(row["target"], line_form.Detailed) and row["target"].extra in (NS_DETAIL, FIELD_RANGE):
                # NOTE[CC11A] D24 a CREATE-RELATIONSHIP row whose target carries NS is a nesting link, field-range a nesting source (RG1's form)
                self.links.add(NESTING_LINK if row["target"].extra == NS_DETAIL else NESTING_SOURCE, row["object"], row["target"].value)
        self.events = events
        self.book = RuleBook(events)
        self.side_text, self._worlds = None, {}
        self.succession_acts, self._chain_classes = (), None          # AWIG-SW6E PART G-3: the acts of a succession world, in order: (role, who)
        self.asked = 0
        self.names_by_id = dict((table.id_of(name), name) for name in table.births)
        self.n_book_events = len(events)          # NOTE[SW6E-PM2] the events the lines themselves hold: a world's rows (WORLDS) are the events after them
        self._loop_worlds = {}          # NOTE[SW6E-PM2] the ONE decider's Record over this record's rows and a world's rows, kept by the world's rows

    def rule_by_id(self, rid):
        """The rule born at the id, with its decision rows as read back: (name, [(position, sorted scope items, outcome)]), or None when no rule is born there."""
        name = self.names_by_id.get(rid)
        if name is None or name not in self.book.versions:
            return None
        return name, [(p, sorted(sc.items()), oc) for p, sc, oc in self.book.versions[name]]

    def next_position(self):
        return self.book.length + 1

    def is_thing(self, axis, value):
        return value in self.sets.get(axis, {})

    def chain_classes(self):
        """AWIG-SW6E PART G-3: {class: (word, start, {role})} the classes that follow the succession acts, read from the record's own five small classes <class>.<word>.<role> (PART VIII, the loop's read_chain_classes): the start lists one actor, each of the four roles lists operations."""
        if self._chain_classes is None:
            found = {}
            for axis, byterm in self.sets.items():
                for term, mem in byterm.items():
                    parts = term.rsplit(".", 2) if isinstance(term, str) else ()
                    listed = tuple(sorted(m for m in mem if m != term))
                    if len(parts) == 3 and parts[1] in CHAIN_FORMS and parts[2] in CHAIN_ROLES and listed:
                        found.setdefault((parts[0], parts[1]), {})[parts[2]] = listed
            self._chain_classes = dict((cls, (word, roles["start"][0])) for (cls, word), roles in found.items() if len(roles) == len(CHAIN_ROLES) and len(roles["start"]) == 1)
        return self._chain_classes

    def succession_world(self, name):
        """AWIG-SW6E PART G-3: the record that reads the acts of the world SUCCESSION_WORLDS[name]. A row of a world is an act by its role and its who; any other row (a member of a chain class among them) is refused by name: the class lists what the fold reads."""
        rows = SUCCESSION_WORLDS[name]
        for r_ in rows:
            if len(r_) != 2 or r_[0] not in CHAIN_ROLES[1:] or r_[1] != WORLD_SUCCESSOR:
                raise RulesRefused(TYPED_MEMBER, "the world %s holds acts (a role of a chain cell and the successor), and no member of a class: %r" % (name, r_), [name])
        w = Record.__new__(Record)
        w.__dict__.update(self.__dict__)
        w.succession_acts = tuple((role, who) for role, who in rows)
        w._worlds = {}
        return w

    def world(self, name):
        """The record with the rows of a later act appended to the side file (WORLDS): the owner's decision row that puts the descent region in force, the descent's row, the return."""
        if not name:
            return self
        if name in SUCCESSION_WORLDS:
            if name not in self._worlds:
                self._worlds[name] = self.succession_world(name)
            return self._worlds[name]
        if name not in self._worlds and any(r[0] not in BOOK_KINDS for r in WORLDS[name]):
            # NOTE[CC11A] D19 a later act that adds a member link (the world 'delegate') changes a class's set: the world is the record rebuilt from the side file with its rows appended
            text = self.side_text.rstrip("\n") + "\n" + "\n".join("\t".join(r) for r in WORLDS[name]) + "\n"
            self._worlds[name] = build_record(text)[0]
        if name not in self._worlds:
            # the rows of a later act add no region, class or thing: they are rule-book events only, so the world shares this record's store and reads the same events with the later rows after them
            # (the unit tests compare a world with a full rebuild from the side file with the rows appended)
            w = Record.__new__(Record)
            w.__dict__.update(self.__dict__)
            w.events = self.events + events_of_side([r + (0,) for r in WORLDS[name]])
            w.book = RuleBook(w.events)
            w._worlds = {}
            self._worlds[name] = w
        return self._worlds[name]

    def loop_world(self):
        """NOTE[SW6E-PM2] -> (the ONE decider's Record, [line of each rule-book event]) over this record's rows and the rows of its world, laid at the end (design/88 [L7], B4): the case world as ROWS the one decider reads. See loop_world_of."""
        extra = tuple(self.events[self.n_book_events:])
        key = (extra, self.succession_acts)
        if key not in self._loop_worlds:
            self._loop_worlds[key] = loop_world_of(self.lines, self.table, extra, self.succession_acts)
        return self._loop_worlds[key]

    def decide(self, point, at=None):
        """NOTE[SW6E-PM2] (design/88 [L7], B4; board :12359) A CALL, NOT A DECIDER: the point as an act of the case world's rows, asked of loop.decide, and loop's verdict handed back unchanged. Nothing here reads a region, a rule or a class; there is no second decider
        in this tool. `at` is a position of the rule book (the event a rule's decision row is) or None for the end; the line of that event in the world's rows is read from them and passed as the act's 'at'."""
        lrec, event_lines = self.loop_world()
        act = dict((k, v) for k, v in point.items() if k != "_world")
        if at is not None and 1 <= at <= len(event_lines):
            act["at"] = event_lines[at - 1]
        return GL.decide(act, lrec)

    def position_of(self, kind, rule, nth=0):
        """The line position of a rule's nth decision (or retirement) row."""
        if kind == DECIDE:
            return self.book.versions[rule][nth][0]
        return self.book.retires[rule][nth]


SUCCESSOR_NAMES = {WORLD_SUCCESSOR: "h1"}          # NOTE[SW6E-PM2] the successor of a succession world, a human of the case world (C40c: the handover's target is h1)


_LOOP_WORLDS = {}          # NOTE[SW6E-PM2] the one decider's Record of a record's rows, kept by the rows (a hash of the lines and of the names table): the same rows are read once. At most three are kept.


def loop_world_of(lines, table, extra=(), succession_acts=()):
    """NOTE[SW6E-PM2] THE CASE WORLD AS ROWS FOR THE ONE DECIDER (design/88 Q2; mtr [M1]). -> (loop.Record, [the line position of each rule-book event, in the book's order]).
    The rows are this record's own, read back from its lines and written in the words of the loop's record (scenarios.store_rows, whose rename this follows): a decision row is approve-rule, an end is a decision row whose object carries the detail existence 0, a rule never decided is a DRAFT
    (a draft-rule row), laid after the last thing. The side file lays a rule's rows beside the things they name in the order of the file, and the generator reads a thing at no line, the rule book at its positions: so the rows that are no rule row are laid FIRST and the rule rows after them, in their order,
    and a position of the book is the line of its event. `extra` = the events of a world after them (WORLDS), laid at the end by the Record's own growth (loop.Record.grown, as scenarios.Copy.lay does); `succession_acts` = the acts of a succession world, each a row by the operation its role is told by
    in the class's own five small classes, by the successor, laid before the rule rows. No answer is read here."""
    key = hashlib.sha256(("".join(lines) + "\n" + repr(sorted(table.names.items()))).encode("utf-8")).hexdigest()
    k = (key, tuple(succession_acts))
    if k not in _LOOP_WORLDS:
        if len(_LOOP_WORLDS) >= 3:
            _LOOP_WORLDS.pop(next(iter(_LOOP_WORLDS)))          # the one least recently asked
        _LOOP_WORLDS[k] = _build_loop_world(lines, table, succession_acts)
    else:
        _LOOP_WORLDS[k] = _LOOP_WORLDS.pop(k)
    base, rows, at = _LOOP_WORLDS[k]
    if not extra:
        return base, at
    new = []
    end = None
    for kind, rule, axis, value in extra:
        if kind == SCOPE:
            r = {"actor": CREATOR, "action": line_form.Detailed(SCOPE, axis), "object": rule, "target": value}
        elif kind == RETIRE:
            end = end or GL.end_detail(rows)
            r = {"actor": CREATOR, "action": GL.DECIDE, "object": line_form.Detailed(rule, end), "target": rule}
        else:
            r = {"actor": CREATOR, "action": GL.DECIDE if kind == DECIDE else kind, "object": rule, "target": value if kind in (OUTCOME, CITE, NARROWS) else rule}
        new.append(line_form.encode_row(r, base.table, [rs.TIME, rs.TIME, rs.TIME]))
    try:
        return base.grown(new, base.table), at + list(range(len(base.lines) + 1, len(base.lines) + 1 + len(new)))
    except GL.GrowRefused:          # the rows laid change what the Record reads of its names: the record is built whole from the same rows
        whole = _build_loop_world(lines, table, succession_acts, extra)
        return whole[0], whole[2]


def _build_loop_world(lines, table, succession_acts, extra=()):
    """-> (loop.Record, the rows it was built from, the line of each rule-book event): see loop_world_of."""
    names = {DECIDE: GL.DECIDE, RETIRE: GL.RETIRE}
    plain, events = [], []
    for ln in lines:
        r = dict((k, v) for k, v in line_form.decode_line(ln, table)[0].items() if v is not None)
        a = r.get("action")
        if a == CREATE and r.get("object") in names:
            plain.append(dict(r, object=names[r["object"]]))
        elif (isinstance(a, line_form.Detailed) and a.value == SCOPE) or a in (OUTCOME, CITE, NARROWS, DECIDE, RETIRE):
            events.append(r)
        else:
            plain.append(r)
    for kind, rule, axis, value in extra:
        if kind == SCOPE:
            events.append({"actor": CREATOR, "action": line_form.Detailed(SCOPE, axis), "object": rule, "target": value})
        else:
            events.append({"actor": CREATOR, "action": kind, "object": rule, "target": value if kind in (OUTCOME, CITE, NARROWS) else rule})
    decided = set(r["object"] for r in events if r["action"] in (DECIDE, RETIRE))
    drafts = list(dict.fromkeys(r["object"] for r in events if r["action"] not in (DECIDE, RETIRE) and r["object"] not in decided))
    if drafts:          # NOTE[GL1] mtr :9724 (1): a rule never decided is a draft; the record marks it by a draft-row, so the decider does not read it as asserted
        if not any(r.get("action") == CREATE and r.get("object") == GL.DRAFT for r in plain):
            plain.append({"actor": CREATOR, "action": CREATE, "object": GL.DRAFT})
        plain += [{"actor": CREATOR, "action": GL.DRAFT, "object": r} for r in drafts]

    def build(acts):
        rows = list(plain) + list(acts) + list(events)
        end = GL.end_detail(rows) if any(r["action"] == RETIRE for r in events) else None
        rows = [dict(r, action=GL.DECIDE, object=line_form.Detailed(r["object"], end)) if r.get("action") == RETIRE else (dict(r, action=GL.DECIDE) if r.get("action") == DECIDE else r) for r in rows]
        t, ls = rs.encode(rows)
        first = len(plain) + len(acts) + 1
        return GL.Record(ls, t), rows, list(range(first, first + len(events)))

    lrec, rows, at = build(())
    if succession_acts:
        acts = []
        for role, who in succession_acts:
            ops = sorted(set(op for op, ps in lrec._chain_ops.items() for _cls, r_ in ps if r_ == role))
            if not ops:
                raise RulesRefused(TYPED_MEMBER, "the record has no class that follows the succession acts with the role %s: the world holds no act of it" % role, [role])
            for op in ops:
                name = SUCCESSOR_NAMES.get(who, who)
                acts.append({"actor": CREATOR if role != "accept" else name, "action": op, "object": name, "target": name})
        lrec, rows, at = build(acts)
    return lrec, rows, at


def build_record(side_text):
    """-> (Record, rows, lines, side rows). Raises RulesRefused by name."""
    side = parse_side(side_text)
    RuleBook(events_of_side(side))                      # the form, before anything is encoded
    rows = store_rows(side)
    # AWIG-SW6E PART SP-2 (second sitting, mtr [M1], board :13102): the case world's births lie in its root by ONE place link each, as the one writer lays them (scenarios.py SP-1): EXACTLY the things that things_in_world puts in the root by default (no placing row, not declared outside:
    # core by default), asked of the generator's own model, never a list of mine; never an outside thing, a class, the root itself, or a thing the side file places. The rows before them do not move.
    model = getattr(build_record, "_model", None)
    if model is None:
        model = build_record._model = Model(Pack())
    root = GL.root_birth([r["object"] for r in rows if r.get("action") == CREATE and isinstance(r.get("object"), str)])
    if root is not None:
        by_default = set(x for x in things_in_world(model, ROOT_WORLD) if x not in model.nest)
        classes = set(t[1] for t in side if t[0] == "class")
        placed = set(t[2] for t in side if t[0] == "link" and t[1] == NESTING_LINK)
        for name in dict.fromkeys(t[1] for t in side if t[0] in ("thing", "rule")):
            if name != root and name in by_default and name not in classes and name not in placed:
                rows.append({"actor": CREATOR, "action": CREATE_REL, "object": name, "target": line_form.Detailed(root, NS_DETAIL)})
    table, lines = rs.encode(rows)
    rec = Record(lines, table)
    rec.side_text = side_text
    return rec, rows, lines, side


# ---------------------------------------------------------------------------------------------------------------------------------- the cases

def evidence_dir():
    found = sorted(glob.glob(EVIDENCE_GLOB))
    return found[0] if found else None


def read_tsv(path):
    """[dict] rows of a tab file read by the head line (the first line that does not start with a hash mark); lines that start with a hash mark are skipped."""
    out, head = [], None
    with open(path, encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            if not ln.strip() or ln.startswith("#"):
                continue
            cells = ln.split("\t")
            if head is None:
                head = cells
                continue
            cells += [""] * (len(head) - len(cells))
            out.append(dict(zip(head, cells)))
    return out


def read_key_rules(path):
    """{rule: row} the rules of KEY-RULES.tsv, with their reasons."""
    return dict((r["rule"], r) for r in read_tsv(path))


def point_of(token_row, op, constants=None):
    """The case's point: the four coordinates and the situation values. The situation is a list of tokens: `fail:N` (the nth check of the operation reads outside), or axis=value; every other situation axis of the operation reads inside."""
    pt = {"actor": token_row["actor"], "operation": token_row["operation"], "object": token_row["object"], "target": token_row["target"]}
    for ax_ in ("object", "target"):          # AWIG-SW6E PART G-3 [M1]: a cell that holds CONSTANT_CELL takes the constant object of the operation's definition (the same reading as PART LT-C's), refused by name where the definition derives none
        if pt[ax_] == CONSTANT_CELL:
            if not constants or pt["operation"] not in constants:
                raise RulesRefused(CONSTANT_NOT_A_THING, "the point of %s asks the constant of %s, and its definition derives none" % (token_row.get("case", "?"), pt["operation"]), [pt["operation"]])
            pt[ax_] = constants[pt["operation"]][1]
    for tok in [t.strip() for t in token_row.get("situation", "").split(";") if t.strip()]:
        if "=" in tok:
            ax, v = tok.split("=", 1)
            if ax in CHECK_WAIT_AXES:          # NOTE[SW6E-B5C] the INSIDE value of a check says no more than 'the check holds': the point states no check (the outside values were listed before this point is made)
                continue
            if ax == "world":                 # D17 the rows a later act appends to the side file (WORLDS): the point is read in that record
                pt["_world"] = v
            else:
                pt[ax] = v
    return pt


def resolve_at(record, token):
    """`` -> the next position; decide-row:RULE -> the line of the rule's first decision row (the decision act on a draft lies at the line of its decision row, D18)."""
    if not token:
        return None
    if token.startswith("decide-row:"):
        return record.position_of(DECIDE, token[len("decide-row:"):], 0)
    return int(token)


class Case(object):
    def __init__(self, cid, group, point, at, expect, ground, role=""):
        self.id, self.group, self.point, self.at, self.expect, self.ground, self.role = cid, group, point, at, expect, ground, role


def hand_cases(pack, evidence=None, include_waiting=False):
    """-> (cases, listed): the runnable cases of CASES.tsv with their points in CASE-POINTS.tsv; `listed` the cases that are not run, each with why (the KEY-RULES lines they belong to, or a stop)."""
    evidence = evidence or evidence_dir()
    cases_rows = read_tsv(os.path.join(evidence, "CASES.tsv"))
    key = read_key_rules(os.path.join(evidence, "KEY-RULES.tsv"))
    pts = dict((r["case"], r) for r in read_tsv(os.path.join(evidence, "CASE-POINTS.tsv")))
    constants = pack.constant_objects()
    cases, listed = [], []
    for r in cases_rows:
        cid = r["case"]
        if cid not in pts:
            owner = r["rule"]
            if owner in key and key[owner].get("scope") == "PART":          # NOTE[CC11A] D20 the case of the part of a rule that stays on its KEY-RULES line
                listed.append((cid, "the part of the rule %s on its KEY-RULES line (%s): that part has no region, no membership answer" % (owner, key[owner]["class"])))
            elif owner in key:
                listed.append((cid, "the rule %s is a KEY-RULES line (%s): no region, no membership answer" % (owner, key[owner]["class"])))
            else:
                listed.append((cid, "no point in CASE-POINTS.tsv and the rule %s is not a KEY-RULES line" % owner))
            continue
        p = pts[cid]
        if p.get("role") == "superseded":          # NOTE[CC11A] D23 a case a ruling read otherwise or found with no instance: read and listed with its reason, never run (CASES.tsv keeps it byte-unchanged)
            listed.append((cid, "superseded: %s" % p.get("reading", "")))
            continue
        op = pack.op_by_name.get(p["operation"])
        gone = [t.split("=", 1)[0].strip() for t in p.get("situation", "").split(";") if "=" in t and t.split("=", 1)[0].strip() in LEFT_AXES]          # NOTE[SW6E-B4A2] a case whose point names a situation axis that left the record (LEFT_AXES, mtr [M3]) is listed with that reason, never run: the record has no such axis to attach
        if gone:
            listed.append((cid, "the situation axis %s is no axis of the record (it left with part 4a-2): the point cannot name it" % ", ".join(gone)))
            continue
        if p["operation"] == "DECIDE-DRAFT" and r["text_answer"] == "REFUSED" and r["rule"] in DRAFT_CHECK_CITES and p.get("actor") == "owner":          # PART 4 SITTING 2: the owner's decision of a draft that one of the four bounds or the fifth clause refuses: the decide-rule region holds every draft that is no duty row, the refusal is the CHECK row's (read at the form over a copy); the generator's scratch world lays no check
            listed.append((cid, "waits for the form's reading of the draft checks (PART 4 sitting 2): the owner's decision of the draft is refused by the law %s, a CHECK row of DECIDE-DRAFT that the form reads over a copy" % r["rule"]))
            continue
        stated = [t for t in (x.strip() for x in p.get("situation", "").split(";")) if t.startswith("fail:") or (t.split("=", 1)[0] in CHECK_WAIT_AXES and t.split("=", 1)[-1] in CHECK_WAIT_OUTSIDE[t.split("=", 1)[0]])]          # NOTE[SW6E-B5C] archi :13298, :13387 [A6]: a hand case that states a check OUTSIDE by a coordinate (a fail:N token, or the outside value of a check that the law's text names) waits for the form's reading of the act's own checks: listed with that reason, never run, never changed
        if stated:
            listed.append((cid, "waits for the form's reading: the case states a check by hand (%s); the decider reads the operation's own checks at the act's form (BUILD 5C), so no coordinate states one" % ", ".join(stated)))
            continue
        waits = [x["check"] for x in (op.checks if op is not None else []) if x["check"] not in STATE_CHECK_KINDS]
        in_world = p.get("at") or any(t.strip().startswith("world=") for t in p.get("situation", "").split(";"))
        if waits and r["text_answer"] == "ALLOWED" and not in_world and not include_waiting:          # include_waiting: the generator's own run (its tests) asks these cases in its world, where they hold; the checker over the candidate never passes it          # NOTE[SW6E-B5C] archi [A6]/D11, mtr's ruling of 11 Dec: a point-only ALLOWED case is asked of the decider over the candidate's own rows, where the operation's own checks are read at the form; a check of a kind that needs an act or an input (here: %s) is unread or fails there (no prior act stands), so the case WAITS for the form's reading: listed, never run, never changed. A case asked in a world of the generator's own (a `world` token, an `at`) is not asked over the candidate and runs as before
            listed.append((cid, "waits for the form's reading: the operation %s declares the check(s) %s, which the decider reads over the candidate's own rows at the act's form: no prior act or input of the case makes a check of these kinds hold or be read (a point-only ALLOWED case; a case in a world of the generator's own runs as before)" % (p["operation"], ", ".join(sorted(set(waits))))))
            continue
        cases.append(Case(cid, "hand", point_of(p, op, constants), p.get("at", ""), r["text_answer"], r["ground"], p.get("role", "")))
    return cases, listed


def hand_region_cases(op):
    """The cases written from the declaration of an operation whose one region is the founding rule's own (D12): the rule's actor with the rule's object and target inside every axis (ALLOWED), each situation outside (REFUSED), an actor the rule does not
    name (REFUSED), an object the rule's class leaves out (REFUSED), a third thing outside (REFUSED), an actor with no category (REFUSED)."""
    n = op.name
    spec = {
        "WRITE-ACTIVITY": ("SYSTEM", "a1", "record", {}, "SYS-RECORD"),
        "owner-tunnel-consumer": ("owner", "q1", "SYSTEM", {"sit.through": "owner-tunnel"}, "OWNER-TUNNEL"),
        "external-tunnel-consumer": ("peer1", "q2", "t1-target", {"sit.through": "t1", "sit.identity-at-tunnel": "verified"}, "EXTERNAL-TUNNEL"),
    }[n]
    actor, obj, tgt, sit, rule = spec

    def pt(**kw):
        d = {"actor": actor, "operation": n, "object": obj, "target": tgt}
        d.update(sit)
        d.update(kw)
        return d

    out = [Case("G12.%s.rule" % n, "generated", pt(), "", "ALLOWED", "the region %s holds the point of its own rule's text (D12)" % rule)]
    for a in ("owner", "alice", "ag1", "prog1", "PC_RUNTIME", "peer1", "SYSTEM"):
        if a != actor:
            out.append(Case("G12.%s.actor.%s" % (n, a), "generated", pt(actor=a), "", "REFUSED", "%s is not the actor %s names: no grant per actor class stands beside the rule's region" % (a, rule)))
    out.append(Case("G12.%s.xa" % n, "generated", pt(actor="xa"), "", "REFUSED", "an actor with no category lies in no region"))
    out.append(Case("G12.%s.object" % n, "generated", pt(object=OUTSIDE_OBJECT), "", "REFUSED", "%s is outside the object class of %s" % (OUTSIDE_OBJECT, rule)))          # AWIG-SW6E BUILD 4A-3 (a): x2 lies in the root now (a case fixture is placed in the root by its own link), so it is inside the class of every thing in the root; the thing here is one the model declares outside (OUTSIDE_VIEW)
    out.append(Case("G12.%s.target" % n, "generated", pt(target="nowhere"), "", "REFUSED", "nowhere is outside the target of %s" % rule))
    for axis, val in (("sit.through", "other-tunnel"), ("sit.identity-at-tunnel", "unverified")):
        if axis in sit:
            out.append(Case("G12.%s.%s" % (n, axis[len(SIT):]), "generated", pt(**{axis: val}), "", "REFUSED", "the situation %s reads %s, outside the class of %s" % (axis, val, rule)))
    return out


def generated_cases(model):
    """The cases written from each operation's declaration (mtr :9446 (2)): for each generic operation and each actor class a point in the region (ALLOWED); for each check its situation outside; an actor with no category; a thing no view holds
    (ALLOWED before the sight rows, REFUSED after, and ALLOWED for the OS's own view); a third thing outside the target class. The owner-only operations: the owner allowed, an actor outside the owner's powers refused."""
    cases = []
    pack = model.pack

    def base_point(op, actor):
        oc, omem = model.object_class(op)
        tc, tmem = model.target_class(op)
        if op.name in RULE_OBJECT_OPS:
            obj = "rr1"
        elif op.name == "DESIGNATE-SUCCESSOR":
            obj = ACTORS_BY_CAT["human"][-1]          # NOTE[CC11A] D13 the successor is the object, a human
        elif op.name in model.constants:
            obj = model.constants[op.name][1]          # AWIG-SW6E PART LT-C: the object of such an operation IS its definition's constant, never the fixture of its kind: no act can name another
        else:
            obj = op.obj_kind + "-a"
        tgt = obj if op.tgt_kind is None or op.tgt_optional else op.tgt_kind + "-a"
        if op.name in RULE_OBJECT_OPS:
            tgt = obj
        pt = {"actor": actor, "operation": op.name, "object": obj, "target": tgt}
        return pt

    for op in pack.ops:
        if op.name in HAND_REGION_OPS:
            cases += hand_region_cases(op)
            continue
        if op.name in OWNER_ONLY_OPS:
            fam = OWNER_ONLY_OPS[op.name][0]
            own_pt = base_point(op, "owner")
            if op.name == "HANDOVER" and getattr(model, "has_chain_classes", False):          # NOTE[SW6E-PSA2] EDIT 1a draft 5: the handover needs an accepted successor (row L21/HANDOVER), so the owner's point is asked in the world whose acts designate and accept one (as C40c); draft 4's G1 asked it with none
                own_pt["_world"] = sorted(SUCCESSION_WORLDS)[0]
            cases.append(Case("G1.%s.owner" % op.name, "generated", own_pt, "", "ALLOWED", "the region %s/%s holds the owner's point" % (fam, op.name)))
            cases.append(Case("G6.%s.alice" % op.name, "generated", base_point(op, "alice"), "", "REFUSED", "an actor outside the owner's powers lies in no region of %s" % op.name))
            cases.append(Case("G2.%s.xa" % op.name, "generated", base_point(op, "xa"), "", "REFUSED", "an actor with no category lies in no region"))
            if op.name in SUCCESSOR_TARGET_OPS:        # NOTE[CC11A] D10 D13 every actor as the successor: a human lies in the successor's class, any other thing lies outside it
                for a in model.all_actors + NO_CLASS_ACTORS + OUTSIDE_SOURCES:
                    pt = base_point(op, "owner")
                    pt["target"] = a
                    if op.name == "DESIGNATE-SUCCESSOR":
                        pt["object"] = a
                    human = model.actor_class.get(a) == "human"
                    cases.append(Case("G10.%s.successor.%s" % (op.name, a), "generated", pt, "", "ALLOWED" if human else "REFUSED",
                                      "the successor %s %s the human class (ledger T-L-045, L7)" % (a, "is in" if human else "is outside")))
            continue
        for c in CATS:
            if c not in model.actor_cats(op):        # NOTE[CC11A] D13 ACCEPT-SUCCESSION: the accepter is the successor, so only the human class has a region
                cases.append(Case("G11.%s.%s" % (op.name, c), "generated", base_point(op, ACTORS_BY_CAT[c][0]), "", "REFUSED",
                                  "the class %s lies outside the actor axis of %s: the successor is the human class (ledger T-L-045, L7)" % (c, op.name)))
                continue
            if "GRANT/%s/%s" % (op.name, c) in getattr(model, "left_out", ()):          # NOTE[SW6E-GC1] a grant the table leaves out is written by no row, so no case asks its openness: the case of the rule that stands in its place is written below
                continue
            rep = ACTORS_BY_CAT[c][0]
            cases.append(Case("G1.%s.%s" % (op.name, c), "generated", base_point(op, rep), "", "ALLOWED", "the grant for %s, class %s, holds a point inside every axis" % (op.name, c)))
            if op.obj_kind and op.name != "REVIEW":
                far = dict(base_point(op, rep))
                far["object"] = op.obj_kind + "-z"
                if far["target"] == base_point(op, rep)["object"]:
                    far["target"] = far["object"]
                if far["object"] in model.nest:          # NOTE[SW6E-PM2] [A1] this kind's -z thing is PLACED by a row (the root, for the pack names): it is no far thing. The far thing is born by a world of the case, in a declared other world (WORLDS): its answer is the decider's, never written here
                    far["object"], far["target"], far["_world"] = FAR_PACK, (FAR_PACK if far["target"] == far["object"] else far["target"]), FAR_PACK_WORLD
                if c == "system":
                    cases.append(Case("G5.%s.%s" % (op.name, c), "generated", far, "", "REFUSED", "a thing of a declared other world lies outside the openness grant for every actor class; the OS's view holds every thing, sight alone gives no act (archi :12292)"))
                elif op.name in FOUNDING_OF_THE_GRANT and rep == "owner":          # NOTE[FR1c5] NOTE[SH1P3fR2] the owner's act of GRANT (and of REVOKE) over a thing of the kind (OBJ.grant, TGT.grant) is allowed by the founding rule of that act, whatever the human class's view holds
                    cases.append(Case("G4b.%s.%s" % (op.name, c), "generated", far, "", "ALLOWED", "the owner's act of %s over a thing of the kind grant lies in the founding rule %s (OWNERS, OBJ.grant, TGT.grant): the class's sight bound binds a grant born by the class, not the owner's founding rule" % (op.name, FOUNDING_OF_THE_GRANT[op.name])))
                else:
                    cases.append(Case("G4b.%s.%s" % (op.name, c), "generated", far, "", "REFUSED", "the grant is born inside the sight bound: its object axis is what the class's view holds, so a thing no view holds lies outside"))
        def standing_point(actor):          # the rule's object and target sets list the kind class its operation founds (founding_sets): a thing the act itself births is a thing of both by its kind step, so the point asks that kind class
            pt_s = dict(base_point(op, actor))
            kcs = model.founding_sets.get(op.name)
            if kcs:
                pt_s["object"] = pt_s["target"] = kcs[0]
            return pt_s
        for who in getattr(model, "standing", {}).get(op.name, ()):          # NOTE[SW6E-GC1] the rule that stands in the place of the left-out grants of this operation (its actor a thing, not a class): that thing's act is allowed, and the act of each other actor class's first actor is not
            cases.append(Case("G22.%s.%s" % (op.name, who), "generated", standing_point(who), "", "ALLOWED", "the rule over %s that stands in the place of the left-out grants holds its own actor, the thing %s" % (op.name, who)))
            for c in CATS:
                other = ACTORS_BY_CAT[c][0] if ACTORS_BY_CAT[c][0] != who else (ACTORS_BY_CAT[c][1] if len(ACTORS_BY_CAT[c]) > 1 else None)
                if other is not None:
                    cases.append(Case("G22.%s.%s.not.%s" % (op.name, who, other), "generated", standing_point(other), "", "REFUSED", "the grants of %s are left out and the rule that stands in their place names the thing %s alone as its actor: %s lies in no region (L4)" % (op.name, who, other)))
        cases.append(Case("G2.%s.xa" % op.name, "generated", base_point(op, "xa"), "", "REFUSED", "an actor with no category lies in no region"))
        if op.name == "AMEND-PACK":          # NOTE[CC11A] D9 an amendment naming any z row is refused, at every line (the founding grant already leaves the z rows out), for every actor class
            for z in model.z_packs:
                for c in CATS:
                    pt = base_point(op, ACTORS_BY_CAT[c][0])
                    pt["object"] = pt["target"] = z
                    for at in ("",):
                        cases.append(Case("G9.AMEND-PACK.%s.%s%s" % (z, c, ""), "generated", pt, at, "REFUSED", "the pack %s is a z row: no amendment may name it (L23)" % z))
        if op.tgt_kind is not None and not op.tgt_optional:
            pt = base_point(op, "alice")
            pt["target"] = "nowhere"
            cases.append(Case("G7.%s.target" % op.name, "generated", pt, "", "REFUSED", "the third thing is outside the target class"))
    # SOP: each maker against its own object, the other against it
    pt = lambda actor, obj: {"actor": actor, "operation": "REVIEW", "object": obj, "target": obj}
    for obj, maker in MADE_BY_LINKS:
        for a in model.all_actors:
            cl = model.actor_class[a]
            expect = "REFUSED" if a == maker else "ALLOWED"
            cases.append(Case("G8.REVIEW.%s.%s" % (obj, a), "generated", pt(a, obj), "", expect, "SOP: %s made %s; %s %s" % (maker, obj, a, "is the maker: its box excludes the object" if a == maker else "is not the maker: its box holds it")))
    # NOTE[CC11A] D15 the outside source through the filter (NET-LAW-FILTER's region): the crossing in is allowed, every other operation of the list lies outside, a situation outside lies outside, a thing no view holds lies outside
    src = OUTSIDE_SOURCES[0]
    connect = pack.op_by_name[FILTER_OP]
    cases.append(Case("G15.%s.%s" % (FILTER_OP, src), "generated", base_point(connect, src), "", "ALLOWED", "the filter's region holds the outside source's connect over a socket the record opened"))
    far = base_point(connect, src)
    far["object"] = far["target"] = "socket-z"
    cases.append(Case("G15.%s.%s.socket-z" % (FILTER_OP, src), "generated", far, "", "REFUSED", "socket-z is held by no view the outside source holds (SIGHT-IS-LAW)"))
    for op in pack.ops:
        if op.name != FILTER_OP:
            cases.append(Case("G15.%s.%s" % (op.name, src), "generated", base_point(op, src), "", "REFUSED", "the text of the filter names the crossing in and states what it does not reach: the outside source holds no region of %s" % op.name))
    # NOTE[SV1P2A] archi :10427: the body's own SESSION-OPEN, FILE-OPEN and GRANT stand at all times as their rules decide, no condition: the founding world only (M-31, M-33, M-34 are the acts of a shed program, in the later cell map)
    sysact = ACTORS_BY_CAT["system"]
    for opn in ("SESSION-OPEN", "FILE-OPEN", "GRANT"):
        op = pack.op_by_name[opn]
        for a in sysact:
            cases.append(Case("G13.%s.%s.founding" % (opn, a), "generated", dict(base_point(op, a)), "", "ALLOWED", "the system class's %s region carries no condition: the body's own act is decided by its rule as on any day" % opn))
        for c in ("human", "ai", "program"):
            cases.append(Case("G13.%s.%s" % (opn, c), "generated", dict(base_point(op, ACTORS_BY_CAT[c][0])), "", "ALLOWED", "the %s class's grant of %s is no one's condition but its own" % (c, opn)))
    for opn in SURVIVAL_NO_REGION:         # M-29, M-30, M-32 (and the designation): the system class holds no region of these, so the point lies in none
        op = pack.op_by_name[opn]
        for a in sysact:
            cases.append(Case("G14.%s.%s.founding" % (opn, a), "generated", dict(base_point(op, a)), "", "REFUSED", "the system class holds no region of %s: L4" % opn))
    # NOTE[SV1P2B] archi :10461 CASES: the body's shed of a program of the owner's set ALLOWED citing his decided rule; of a program not in the set REFUSED by the default; the same shed by another actor REFUSED
    shed_pt = lambda actor, prog: {"actor": actor, "operation": FUNCTION_SHED, "object": prog, "target": prog}
    for prog in SHED_PROGRAMS:
        cases.append(Case("G20.%s.%s" % (FUNCTION_SHED, prog), "generated", shed_pt(BODY_THING, prog), "", "ALLOWED", "the body's shed of a program the owner named: allowed citing %s" % SHED_RULE))
        for a in [x for x in model.all_actors + NO_CLASS_ACTORS if x != BODY_THING]:
            cases.append(Case("G20.%s.%s.by.%s" % (FUNCTION_SHED, prog, a), "generated", shed_pt(a, prog), "", "REFUSED", "the rule names the thing %s as its actor: another actor's shed lies in no region (L4)" % BODY_THING))
    cases.append(Case("G20.%s.unlisted" % FUNCTION_SHED, "generated", shed_pt(BODY_THING, SHED_UNLISTED), "", "REFUSED", "a program outside the owner's set: the body's shed lies in no region (L4)"))
    # NOTE[SH1P3fR2] archi's word of 21 Nov A4 and mtr :10555: the owner's REVOKE of a GRANT rule is allowed citing the founding rule L21/REVOKE; alice's is refused; a REVOKE of a founding rule (a member of no grant set) or of a rule that is no GRANT rule is refused
    revoke_pt = lambda actor, obj: {"actor": actor, "operation": REVOKE_FOUNDING_OP, "object": obj, "target": obj}
    a_grant_rule = GRANT_RULE_PREFIX + "VIEW-SERVICE/human"
    cases.append(Case("G21.%s.owner.%s" % (REVOKE_FOUNDING_OP, a_grant_rule), "generated", revoke_pt("owner", a_grant_rule), "", "ALLOWED", "the owner ends a rule of the openness grant: lies in the founding rule %s (OWNERS, OBJ.grant, TGT.grant), a GRANT rule being a member of both sets" % REVOKE_FOUNDING_RULE))
    cases.append(Case("G21.%s.alice.%s" % (REVOKE_FOUNDING_OP, a_grant_rule), "generated", revoke_pt("alice", a_grant_rule), "", "REFUSED", "alice is no owner, and the rule is in no view the human class holds: no region holds her point (L4)"))
    for rid_, why_ in ((GRANT_FOUNDING_RULE, "a founding rule is no member of OBJ.grant or of TGT.grant: no REVOKE reaches it (L4)"), (REVOKE_FOUNDING_RULE, "a founding rule is no member of OBJ.grant or of TGT.grant: no REVOKE reaches it, this rule included (L4)"),
                       (RECORD_FLOOR_RULE, "a rule that is no GRANT rule is no member of OBJ.grant or of TGT.grant: REVOKE reaches the grants only")):
        cases.append(Case("G21.%s.owner.%s" % (REVOKE_FOUNDING_OP, rid_), "generated", revoke_pt("owner", rid_), "", "REFUSED", why_))

    # NOTE[CC11A] D18 BORN INSIDE THE BOUND: the decision act on every rule block the law decides (actor the owner's powers, operation DECIDE-DRAFT, object the rule, R10) lies in the decide-rule region at the line of its decision row
    dd = pack.op_by_name["DECIDE-DRAFT"]
    for rid in model.decided_drafts:
        pt_ = {"actor": "owner", "operation": "DECIDE-DRAFT", "object": rid, "target": rid}
        cases.append(Case("G17.%s" % rid, "generated", pt_, "decide-row:" + rid, "ALLOWED", "the rule block carries the sight, SOP, L07 and PACK-SCOPE bounds in its own axes (a duty row of the body: within its setting's floor and ceiling): its decision act lies in a decide-rule region (born inside the bound)"))
    # NOTE[CC11A] D19 D20 D21 D23 the decision acts on the drafts that await one, read from the classes: the owner's decision allowed when a decide-rule region holds the draft; bob's in the world 'delegate' when the decide-rule
    # region's class holds it, in the world 'delegated-w1' when his class of the drafts within w1 holds it; an actor with no region over decide-rule refused
    st = dict((k, frozenset(v)) for k, v in model.sets.items())
    model.waiting_drafts = []
    for rid in sorted(model.draft_ids):
        if rid in model.decided_drafts:
            continue
        good = any(rid in st[c] for c in (DRAFTS_ATTENUATED, DRAFTS_DUTY))
        for actor, world, expect, why in (("owner", "", good, "the owner's decision lies in a decide-rule region when the draft carries every bound (the owner-only rows hold the duty rows and the regions of the body's mode)"),
                                          (DELEGATE, "delegate", rid in st[DRAFTS_ATTENUATED], "bob's delegation region holds the drafts the decide-rule region holds, the owner-only drafts left out (archi :9631 (1))"),
                                          (DELEGATE, "delegated-w1", rid in st[DRAFTS_IN_W1], "bob's delegation region holds the drafts within w1 only (archi :9631 (3))"),
                                          (DELEGATE, "settings-w1", rid in st[DRAFTS_DEPTH_W1], "bob's delegation region inside the owner's setting holds the stamp-depth drafts for w1 only (archi :9671 (1))"),
                                          (DELEGATE, "settings-w1-back", False, "the owner's later row retired bob's delegation region: his act lies in no region (L4)"),
                                          (DELEGATE, "", False, "with no delegation region in force bob decides nothing"),
                                          ("alice", "", False, "alice holds no region over decide-rule")):
            pt_ = {"actor": actor, "operation": "DECIDE-DRAFT", "object": rid, "target": rid}
            if world:
                pt_["_world"] = world
            if not expect and (actor, world) in (("owner", ""), (DELEGATE, "delegate")) and model.flags[rid][4] is None:          # PART 4 SITTING 2: the decide-rule region holds every draft that is no duty row; its refusal of this one rests on a bound (the four bounds, the fifth clause), a CHECK of the operation that the form reads over a copy: the generator's scratch world lays no check, so the case waits (counted in model.waiting_drafts)
                model.waiting_drafts.append("G18.%s.%s%s" % (rid, actor, ("." + world) if world else ""))
                continue
            cases.append(Case("G18.%s.%s%s" % (rid, actor, ("." + world) if world else ""), "generated", pt_, "", "ALLOWED" if expect else "REFUSED", why))
    # NOTE[CC11A] D21 the floors as allowed acts of the body: each floor kind recorded under the floor row; any other kind of the list recorded under SYS-RECORD (the ceiling: allowed, not obliged); the stamp at the terminal view
    # under the floor row; a stamp up the climb with no duty row in force, or at a view's id, in no region
    for k in FLOOR_KINDS + ("FILE-WRITE",):
        pt_ = {"actor": BODY_THING, "operation": RECORD_OP, "object": "a1", "target": "record", RECORD_AXIS: k}
        cases.append(Case("G19.record.%s" % k, "generated", pt_, "", "ALLOWED", "the body records an act of the kind %s (%s)" % (k, "the floor" if k in FLOOR_KINDS else "SYS-RECORD's region, the ceiling: allowed, not obliged")))
    for s in STEPS + (VIEW_OFF,):
        pt_ = {"actor": BODY_THING, "operation": STAMP_OP, "object": "a1", "target": "record", DEPTH_AXIS: s}
        cases.append(Case("G19.stamp.%s" % s, "generated", pt_, "", "ALLOWED" if s == STEPS[0] else "REFUSED",
                          "the terminal view stamps (the floor)" if s == STEPS[0] else "with no duty row in force the terminal view alone stamps (L4, the default)"))
    cases.append(Case("G19.stamp.alice", "generated", {"actor": "alice", "operation": STAMP_OP, "object": "a1", "target": "record", DEPTH_AXIS: STEPS[0]}, "", "REFUSED", "the stamp-depth duty row's actor is the body"))
    return cases


def case_verdict(record, case):
    record = record.world(case.point.get("_world"))
    at = resolve_at(record, case.at)
    return record.decide(case.point, at)


def run_cases(record, cases):
    """-> (rows, red, holes): rows [(case, expect, verdict, cite, ok)], red [case ids]. A case whose answer is NONE is read and listed, never red. A case of role info (a rule that stays a statement) is read and listed:
    a difference is a HOLE (a function the old refused that no region of the list refuses), never red."""
    rows, red, holes = [], [], []
    for c in cases:
        v = case_verdict(record, c)
        want = {"ALLOWED": ALLOW, "REFUSED": REFUSE}.get(c.expect)
        ok = True if want is None else v["verdict"] == want
        if not ok:
            (holes if c.role == "info" else red).append(c.id)
        rows.append((c.id, c.expect, v["verdict"], v["cite"], ok))
    return rows, red, holes


# ---------------------------------------------------------------------------------------------------------------------------------- the checks

def read_back_blocks(book):
    """{rule: [(position, sorted scope items, outcome)]} the rule book as a comparable value."""
    return dict((r, [(p, sorted(sc.items()), oc) for p, sc, oc in v]) for r, v in book.versions.items())


def class_declarations(side):
    """{(axis, class): [members with the class first]} the declared classes and things of the side file, from the rows alone."""
    out = {}
    for kind, a, b_, c, d, _ in side:
        if kind in ("thing", "class"):
            out[(b_, a)] = [a]
        elif kind == "member":
            out.setdefault((b_, a), [a]).append(c)
    return out


def accounting(pack, book, key_rules):
    """-> (rows, missing): per rule of the list [(id, status, detail)]. A rule is a REGION when some rule block is its own (the block's family, or a later row / box that cites it as the narrowing) or reads under it (cites it);
    a KEY-RULES line otherwise; missing when neither."""
    first_decide = dict((r, v[0][0]) for r, v in book.versions.items())
    own, under = {}, {}
    for pos, rule, law in book.cite_rows:
        fam = book.cites.get(rule, [None])[0]
        is_own = law == fam or (law in NARROWERS and pos > first_decide.get(rule, pos))
        (own if is_own else under).setdefault(law, set()).add(rule)
    rows, missing = [], []
    for rid in pack.list_ids():
        if rid in OWED_WITH_SV1_PART_2B and rid not in key_rules and not (rid in own or rid in under):          # NOTE[SV1P2A] OWED, never made to pass: SV1 part 2B owes the expression
            rows.append((rid, "OWED", "owed with SV1 part 2B: its only citing rows or its key line left with the stored mode (archi :10341, mtr :10440, :10447)"))
        elif rid in key_rules and key_rules[rid].get("scope") == "PART" and (rid in own or rid in under):
            # NOTE[CC11A] D20 a rule that stands as a region and keeps one part on a KEY-RULES line (PACK-SCOPE: its bound written, clause (iii) for a decider other than the owner a formula stop)
            o = sorted(own.get(rid, ()))
            rows.append((rid, "REGION", "%d block(s) its own%s; PART on a KEY-RULES line: %s" % (len(o), (" e.g. " + o[0]) if o else "", key_rules[rid]["class"])))
        elif rid in key_rules:
            rows.append((rid, "KEY", key_rules[rid]["class"] + ": " + key_rules[rid]["reason"][:100]))
        elif rid in own or rid in under:
            o, u = sorted(own.get(rid, ())), sorted(under.get(rid, ()))
            rows.append((rid, "REGION", "%d block(s) its own%s; %d read under it%s" % (len(o), (" e.g. " + o[0]) if o else "", len(u), (" e.g. " + u[0]) if u else "")))
        else:
            rows.append((rid, "MISSING", ""))
            missing.append(rid)
    return rows, missing


def bound_report(record, model):
    """-> (drafts read, mismatches, violators): the bounds recomputed from the store READ BACK (the classes the rows declare, the nesting links and sources the rows declare, the scope each rule stands on at its first decision
    row) by the same class_sets, against the classes of drafts the decide-rule regions and the delegation regions hold as the store reads them; the violators are the decided rules the decide-rule region, the owner-only
    rows and the survival region hold none of (NOTE[CC11A] D18, D20, D21, D23: a rule the law decides is born inside the bound)."""
    def members(axis, value):
        """The members a class's rows declare, read back (a read of the declarations)."""
        st = record.sets.get(axis, {}).get(value)
        told = loop_rec.computed_by(value, axis, None)
        if told is not None and told[0] == "world":          # AWIG-SW6E BUILD 4A-3 (b), item (3): a class told by a world lists no member row; its members are THE EVALUATOR's (the things whose recorded chain reaches the world), read through the loop world of this record
            held = set(x for x in loop_rec.things(axis) if told[1] in loop_rec.chain(x, axis, (), None)) - set([value])
            return held or set([value])
        if value in loop_rec._meet or value in loop_rec._less:          # NOTE[SW6E-P4A] a meet and a class less a class list no member row: their members are the decider's one reading of them (the things of the axis that it holds in them)
            held = set(x for x in loop_rec.things(axis) if loop_rec.member(value, x, axis)) - set([value])
            return held or set([value])
        kset = loop_rec.kind_members(value, axis, None) if told is None else None
        if kset is not None:          # AWIG-SW6E PART KD-1: a kind set lists no member row of a thing that carries its kind link; its members are THE EVALUATOR's (what it lists and the things whose chain reaches one)
            return (set(kset) - set([value])) or set([value])
        if st is None:
            return set([value])
        return (set(st) - set([value])) or set([value])

    loop_rec = record.loop_world()[0]
    book = record.book
    scopes = dict((r, dict(book.versions[r][0][1])) for r in book.order)
    scopes.update(book.undecided)
    drafts = [r for r in list(book.order) + sorted(book.undecided) if book.cites.get(r, [None])[0] != "CAP-IS-LAW" and all(a in scopes[r] for a in ACT_AXES)]
    flags = dict((r, bounds_of(scopes[r], members, model, record.links)) for r in drafts)         # NOTE[CC11A] D20 D21 the nesting links and sources read back from the store, never the generator's
    owners_view = frozenset(members("object", "VIEW.owners"))
    base = [x for x in sorted(members("object", "OBJ.record")) if rq.holds(owners_view, frozenset([x]))]
    sets = class_sets(drafts, flags, scopes, members, record.links, base)
    mism, viol = [], []
    for cls in DRAFT_CLASSES + tuple(c for c in record.links.source if c.startswith("DRAFTS.")):
        if not any(cls in by_axis for by_axis in record.sets.values()):          # PART 4 SITTING 2: a class of drafts that left (the model keeps its set for the cases) is read from the rows by no one
            continue
        if any((cls + ".inside.0.0") in by_axis or (cls + ".less.first") in by_axis for by_axis in record.sets.values()):
            continue          # PART RL-1B: a class the law table's row replaces lists no member: the decider reads it by its form (the generator's listing stays the reading the cases are written from)
        declared = frozenset(members("object", cls)) - frozenset([cls])
        for d in drafts:
            if (d in sets.get(cls, ())) != rq.holds(declared, frozenset([d])) and d not in mism:
                mism.append(d)
    for r in drafts:
        if r in book.versions and not any(r in sets[c] for c in (DRAFTS_ATTENUATED, DRAFTS_DUTY)):
            viol.append(r)
    return len(drafts), mism, viol


def default_rows(book):
    """The duty rows of the body in force at the end of a stream other than the two floor rows (NOTE[CC11A] D21, archi :9604 (2): the default is the floor by L4, written nowhere, so none is born)."""
    out = []
    for r in book.order:
        sc = book.scope_at(r, book.length + 1)
        if sc and (RECORD_AXIS in sc or DEPTH_AXIS in sc) and r not in (RECORD_FLOOR_RULE, DEPTH_FLOOR_RULE):
            out.append(r)
    return out


def run_all(side_text, pack, model, cases, key_rules):
    """-> dict of the results for one side text: the refusal if the text is refused, else the record, the case rows and the red ones."""
    try:
        record, rows, lines, side = build_record(side_text)
    except RulesRefused as e:
        return {"refused": e}
    except line_form.LineFormRefused as e:
        return {"refused": RulesRefused("line-form-" + e.name, e.reason, e.listing)}
    case_rows, red, holes = run_cases(record, cases)
    return {"refused": None, "record": record, "rows": rows, "lines": lines, "side": side, "case_rows": case_rows, "red": red, "holes": holes, "bounds": bound_report(record, model), "defaults": default_rows(record.book)}


def checks(side_text=None, evidence=None, out=None):
    """-> (ok, report lines). The checks A2 (i) to (v) on the committed side file."""
    rep, ok = [], True

    def verdict(label, good, detail):
        nonlocal ok
        rep.append("%s %s: %s" % (label, "yes" if good else "NO", detail))
        if not good:
            ok = False

    evidence = evidence or evidence_dir()
    pack = Pack()
    sha_before = pack.sha256
    gen_text, model = generate(pack)
    if side_text is None:
        with open(SIDE_PATH, encoding="utf-8") as fh:
            side_text = fh.read()
    key_rules = read_key_rules(os.path.join(evidence, "KEY-RULES.tsv"))
    hcases, listed = hand_cases(pack, evidence)
    gcases = generated_cases(model)
    res = run_all(side_text, pack, model, hcases + gcases, key_rules)
    if res["refused"] is not None:
        verdict("(i) the side file is read", False, str(res["refused"]))
        return False, rep
    record, side = res["record"], res["side"]
    # (i) every rule a region, read back from the rows equal to the side file's block; every class read back by its id holds its declared members
    side_book = RuleBook(events_of_side(side))
    equal = read_back_blocks(side_book) == read_back_blocks(record.book)
    decl = class_declarations(side)
    wrong = []
    for (axis, cls), mem in decl.items():
        want = frozenset(mem)
        rid = record.store.id_of(cls, axis)
        got = record.store.ask(rid) if rid else None
        if got is None or not got["found"] or frozenset(got["members"]) != want:
            wrong.append("%s %s" % (axis, cls))
    four = all(all(a in sc for a in ACT_AXES) for r in record.book.order for _, sc, _ in record.book.versions[r])
    by_id_bad = []
    for r in side_book.order:
        rid = record.table.id_of(r)
        got = record.rule_by_id(rid)
        if got is None or got[0] != r or got[1] != read_back_blocks(side_book)[r]:
            by_id_bad.append(r)
    equal = equal and not by_id_bad
    verdict("(i) every rule a region: %d rule blocks, %d decision rows, each block read back from the rows of the store equal to the side file's, every act axis named, an outcome on each" % (len(record.book.order), sum(len(v) for v in record.book.versions.values())),
            equal and four and not wrong, "%d rules read back by id equal to their rows%s; %d classes and things read back by id with their declared members%s" % (len(side_book.order) - len(by_id_bad), (" (wrong: " + ", ".join(by_id_bad[:3]) + ")") if by_id_bad else "", len(decl), ("; wrong: " + ", ".join(wrong[:5])) if wrong else ""))
    # (ii) the cases
    cr = res["case_rows"]
    red = res["red"]
    ng = sum(1 for c in hcases)
    nolist = [c for c, why in listed if why.startswith("no point")]
    holes = res["holes"]
    ninfo = sum(1 for c in hcases if c.role == "info")
    verdict("(ii) each case, read by membership, gives the answer written for it: %d hand cases checked (%d of statements read as info, %d listed and not run) and %d generated" % (ng - ninfo, ninfo, len(listed), len(gcases)),
            not red and not nolist, "%d cases red%s; %d NONE read and listed; %d cases with no point and no KEY line%s" % (len(red), (": " + ", ".join(red[:8])) if red else "", sum(1 for r in cr if r[1] == "NONE"), len(nolist), (": " + ", ".join(nolist)) if nolist else ""))
    rep.append("    info: the cases of the rules that stay statements: %d read, %d refused by the regions as the text says, %d HOLES (a refusal of the old that no region of the list carries): %s" % (ninfo, ninfo - len(holes), len(holes), ", ".join(holes) or "none"))
    # (vi) born inside the bound: the bounds recomputed from the store read back equal the classes of drafts, and no rule the law decides lacks one
    nb, mism, viol = res["bounds"]
    verdict("(vi) born inside the bound: %d rule blocks read, the sight, SOP, L07 and PACK-SCOPE bounds, the owner-only drafts, the fifth clause (read recursively) and the two settings' ceilings recomputed from the store read back equal the classes of drafts the decide-rule regions and the delegation regions hold, and every rule the law decides lies in one" % nb,
            not mism and not viol, "%d mismatches%s; %d decided rules outside a bound%s" % (len(mism), (": " + ", ".join(mism[:4])) if mism else "", len(viol), (": " + ", ".join(viol[:4])) if viol else ""))
    # (vii) NOTE[CC11A] D21 no default row: the only duty rows of the body in force are the two floor rows (archi :9604 (2): the default is the floor by L4, written nowhere)
    dflt = res["defaults"]
    verdict("(vii) no default row: the duty rows of the body in force are the two floor rows %s and %s, and no other" % (RECORD_FLOOR_RULE, DEPTH_FLOOR_RULE), not dflt,
            "%d duty rows in force beside the floors%s" % (len(dflt), (": " + ", ".join(dflt[:4])) if dflt else ""))
    # (iii) no deny, no narrowing beside a wide region in force
    deny = [(k, a) for k, a, b_, c, d, _ in side if DENY_WORDS.search(k) or DENY_WORDS.search(a) or DENY_WORDS.search(c)]
    verdict("(iii) no row says deny or must not; no narrowing stands beside a wide region in force", not deny, "%d rows read, %d say the words; the book refuses a narrowing beside a wide rule by name" % (len(side), len(deny)))
    # (iv) the list is whole
    acct, missing = accounting(pack, record.book, key_rules)
    nreg = sum(1 for r in acct if r[1] == "REGION")
    nkey = sum(1 for r in acct if r[1] == "KEY")
    verdict("(iv) the list is whole: %d rules, %d a region, %d a KEY-RULES line" % (len(acct), nreg, nkey), not missing, "missing: %s" % (", ".join(missing) or "none"))
    # (v) two builds byte-equal; the side file equals what the generator writes; the pack unchanged
    gen2, _ = generate(Pack())
    rows2 = store_rows(parse_side(gen2))
    _, lines2 = rs.encode(rows2)
    same_text = gen_text == gen2 and gen_text == side_text
    same_lines = lines2 == res["lines"] if gen2 == side_text else False
    sha_after = hashlib.sha256(open(PACK_PATH, "rb").read()).hexdigest()
    verdict("(v) two builds byte-equal; the side file equals the generator's text; the pack unchanged by the run", same_text and same_lines and sha_before == sha_after,
            "side file %d bytes, store %d lines; pack sha256 %s" % (len(side_text.encode("utf-8")), len(res["lines"]), sha_after))
    return ok, rep


# ---------------------------------------------------------------------------------------------------------------------------------- the plants

def plants(side_text=None, evidence=None):
    """-> (ok, report lines). Each plant is made on a copy of the side file text and is red; the control (the unmutated text) is green."""
    rep, ok = [], True
    evidence = evidence or evidence_dir()
    pack = Pack()
    text, model = generate(pack)
    side_text = side_text or text
    key_rules = read_key_rules(os.path.join(evidence, "KEY-RULES.tsv"))
    hcases, _ = hand_cases(pack, evidence)
    cases = hcases + generated_cases(model)
    lines = side_text.split("\n")

    def drop(pred, nth=0):
        hits = [i for i, ln in enumerate(lines) if pred(ln.split("\t"))]
        i = hits[nth]
        return "\n".join(lines[:i] + lines[i + 1:]), lines[i]

    def say(label, good, detail):
        nonlocal ok
        rep.append("%s %s: %s" % (label, "red (as it must be)" if good else "NOT RED", detail))
        if not good:
            ok = False

    control = run_all(side_text, pack, model, cases, key_rules)
    rep.append("control green: %s (refused %s, red cases %d)" % (control["refused"] is None and not control["red"], control["refused"], len(control.get("red", []))))
    ok = ok and control["refused"] is None and not control["red"]
    # PLANT 1: one rule's actor axis removed
    t, gone = drop(lambda c: c[0] == "scope" and c[1] == "GRANT/FILE-WRITE/human" and c[2] == "actor")
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 1 the actor axis of GRANT/FILE-WRITE/human removed", r["refused"] is not None and r["refused"].name == AXIS_UNNAMED, "refused by name: %s" % (r["refused"].name if r["refused"] else "not refused"))
    # PLANT 2: one class's member link dropped
    t, gone = drop(lambda c: c[0] == "member" and c[1] == "CAT.human" and c[3] == "alice")
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    c35a = "C35a" in redc
    say("PLANT 2 the member link alice of CAT.human dropped", r["refused"] is None and c35a and len(redc) > 0, "%d cases red, among them C35a (alice FILE-CREATE): %s" % (len(redc), c35a))
    # PLANT 3: a deny row added
    t = side_text.rstrip("\n") + "\n" + "\t".join(("deny", "GRANT/FILE-WRITE/human", "actor", "alice", "-")) + "\n"
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 3 a deny row added", r["refused"] is not None and r["refused"].name == DENY_ROW, "refused by name: %s" % (r["refused"].name if r["refused"] else "not refused"))
    # PLANT 4 (NOTE[CC11A] D18): a grant born OUTSIDE the bound: the first row of GRANT/FILE-WRITE/human written wide (every file, the ones no view holds included)
    wide = "GRANT/FILE-WRITE/human"
    # the grant's classes are READ from the rule's scope rows (never a typed class name); each wide class is READ as the class that lists the thing case C03b writes on that axis, bounded by no view (not a VIEW.* set, not an '@' sight class): the object AND the target bound are both lifted, as the grant's rows bound both
    cp = [c for c in cases if c.id == "C03b"][0].point
    t = side_text
    for ax in ("object", "target"):
        grant_cls = [c[3] for c in (ln.split("\t") for ln in lines) if c[:3] == ["scope", wide, ax]][0]
        wide_cls = [c[1] for c in (ln.split("\t") for ln in lines) if c[0] == "member" and c[2] == ax and c[3] == cp[ax] and not c[1].startswith("VIEW.") and "@" not in c[1]]
        if not wide_cls:          # NOTE[SW6E-P4A] a thing that carries its kind (a kind link at its birth) is listed by no kind set: the plain class that holds it is the kind set of its kind (OBJ.<kind> or TGT.<kind>), read from its kind link
            kinds_ = [c[3][len(KIND_CLASS_PREFIX):] for c in (ln.split("\t") for ln in lines) if c[0] == "link" and c[1] == NESTING_LINK and c[2] == cp[ax] and c[3].startswith(KIND_CLASS_PREFIX)]
            wide_cls = [("OBJ." if ax == "object" else "TGT.") + k_ for k_ in kinds_]
        wide_cls = wide_cls[0]
        t = t.replace("scope\t%s\t%s\t%s" % (wide, ax, grant_cls), "scope\t%s\t%s\t%s" % (wide, ax, wide_cls), 1)
    assert t != side_text
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 4 the first row of GRANT/FILE-WRITE/human written wide, outside the sight bound", r["refused"] is None and "C03b" in redc and wide in r["bounds"][2] and ("G17.%s" % wide) not in redc,
        "C03b (alice FILE-WRITE f9, outside her view) turns ALLOWED: %s; check (vi) names it as decided outside the bound: %s; %d cases red" % ("C03b" in redc, wide in r["bounds"][2], len(redc)))
    # PLANT 4b: a narrowing of the law written beside the wide region it narrows, still in force (the later-row shape is kept for the law's own narrowings): refused by name (re-pointed by AWIG-SV1 PART 2A: the cite is SIGHT-IS-LAW, no condition of the stored mode)
    blk = ["\t".join(("rule", "GRANT/SESSION-OPEN/system~beside", "-", SIGHT_IS_LAW, "-"))]
    for ax in ("actor", "operation", "object", "target"):
        for ln in lines:
            cc = ln.split("\t")
            if cc[0] == "scope" and cc[1] == "GRANT/SESSION-OPEN/system" and cc[2] == ax:
                blk.append("\t".join(("scope", "GRANT/SESSION-OPEN/system~beside", ax, cc[3], "-")))
    blk += ["\t".join(("outcome", "GRANT/SESSION-OPEN/system~beside", "-", "OUT.permit", "-")), "\t".join(("cite", "GRANT/SESSION-OPEN/system~beside", "-", SIGHT_IS_LAW, "-")),
            "\t".join(("decide", "GRANT/SESSION-OPEN/system~beside", "-", "-", "-"))]
    r = run_all(side_text.rstrip("\n") + "\n" + "\n".join(blk) + "\n", pack, model, cases, key_rules)
    say("PLANT 4b a narrowing of the law written as a smaller region beside the wide one of GRANT/SESSION-OPEN/system in force", r["refused"] is not None and r["refused"].name == NARROWING_BESIDE_WIDE,
        "refused by name: %s" % (r["refused"].name if r["refused"] else "not refused"))
    # PLANT 5: a rule with no outcome
    t, gone = drop(lambda c: c[0] == "outcome" and c[1] == "SYS-RECORD")
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 5 the outcome of SYS-RECORD removed", r["refused"] is not None and r["refused"].name == NO_OUTCOME, "refused by name: %s" % (r["refused"].name if r["refused"] else "not refused"))
    # PLANT 6: an axis that reads '*'
    t = side_text.replace("scope\tGRANT/FILE-WRITE/human\tactor\tCAT.human", "scope\tGRANT/FILE-WRITE/human\tactor\t*", 1)
    assert t != side_text
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 6 the actor axis of GRANT/FILE-WRITE/human read '*'", r["refused"] is not None and r["refused"].name == AXIS_READS_ANY, "refused by name: %s" % (r["refused"].name if r["refused"] else "not refused"))
    # PLANT 7 (NOTE[CC11A] D9): a z pack linked into the classes AMEND-PACK's object and target are, as the human class reads them (the founding class, its sight class and the target class)
    z = pack.z_packs()[0]
    ins = {}
    for n, ln in enumerate(lines):
        c = ln.split("\t")
        if c[0] == "class" and ((c[1], c[2]) in ((PACKS_NOT_Z, "object"), (PACKS_NOT_Z + "@human", "object"), (TGT_PACKS_NOT_Z, "target"))):
            ins[n] = "\t".join(("member", c[1], c[2], z, "-"))
    assert len(ins) == 3, ins
    t = "\n".join([x for n, ln in enumerate(lines) for x in ([ln, ins[n]] if n in ins else [ln])])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 7 the z pack %s linked into the object and target classes of AMEND-PACK" % z, r["refused"] is None and "C15b" in redc, "%d cases red, among them C15b (AMEND-PACK of %s): %s" % (len(redc), z, "C15b" in redc))
    # PLANT 8 (NOTE[CC11A] D10): a non-human linked into the class HANDOVER's target is
    i = [n for n, ln in enumerate(lines) if ln.split("\t")[:3] == ["class", HANDOVER_TARGET_CLASS, "target"]][0]
    t = "\n".join(lines[:i + 1] + ["\t".join(("member", HANDOVER_TARGET_CLASS, "target", "ag1", "-"))] + lines[i + 1:])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 8 the actor ag1 (an agent) linked into %s" % HANDOVER_TARGET_CLASS, r["refused"] is None and "C16b" in redc, "%d cases red, among them C16b (HANDOVER to ag1): %s" % (len(redc), "C16b" in redc))
    # PLANT 9 (NOTE[CC11A] D13): a non-human linked into the classes DESIGNATE-SUCCESSOR's object and target are (the founding class, its sight class, the target class)
    ins = {}
    for n, ln in enumerate(lines):
        c = ln.split("\t")
        if c[0] == "class" and ((c[1], c[2]) in ((SUCCESSOR_OBJECT_CLASS, "object"), (SUCCESSOR_OBJECT_CLASS + "@owners", "object"), (HANDOVER_TARGET_CLASS, "target"))):
            ins[n] = "\t".join(("member", c[1], c[2], "ag1", "-"))
    assert len(ins) == 3, ins
    t = "\n".join([x for n, ln in enumerate(lines) for x in ([ln, ins[n]] if n in ins else [ln])])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 9 the actor ag1 (an agent) linked into %s, its sight class and TGT.human, the successor of DESIGNATE-SUCCESSOR" % SUCCESSOR_OBJECT_CLASS, r["refused"] is None and "C16d" in redc, "%d cases red, among them C16d (DESIGNATE-SUCCESSOR of ag1): %s" % (len(redc), "C16d" in redc))
    # PLANT 10 (NOTE[CC11A] D13): a grant of ACCEPT-SUCCESSION to the ai class written beside the human one
    blk = []
    for ln in lines:
        c = ln.split("\t")
        if len(c) > 1 and c[1] == "GRANT/ACCEPT-SUCCESSION/human" and c[0] in ("rule", "scope", "outcome", "cite", "decide"):
            blk.append(ln.replace("GRANT/ACCEPT-SUCCESSION/human", "GRANT/ACCEPT-SUCCESSION/ai").replace("\tCAT.human\t", "\tCAT.ai\t"))
            if c[0] == "decide":
                break
    t = side_text.rstrip("\n") + "\n" + "\n".join(blk) + "\n"
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 10 a grant of ACCEPT-SUCCESSION to the ai class written beside the human class", r["refused"] is None and "C16f" in redc, "%d cases red, among them C16f (ag1 accepts): %s" % (len(redc), "C16f" in redc))
    # PLANT 11 (NOTE[CC11A] D12): a grant of owner-tunnel-consumer to the human class written beside OWNER-TUNNEL's region
    ins = [("rule", "GRANT/owner-tunnel-consumer/human", "steps[51].records[0]", "OPENNESS-GRANT", "-"),
           ("scope", "GRANT/owner-tunnel-consumer/human", "actor", "CAT.human", "-"), ("scope", "GRANT/owner-tunnel-consumer/human", "operation", "owner-tunnel-consumer", "-"),
           ("scope", "GRANT/owner-tunnel-consumer/human", "object", "INSTRUCTIONS", "-"), ("scope", "GRANT/owner-tunnel-consumer/human", "target", "SYSTEM", "-"),
           ("scope", "GRANT/owner-tunnel-consumer/human", "sit.through", "owner-tunnel", "-"),
           ("outcome", "GRANT/owner-tunnel-consumer/human", "-", "OUT.permit", "-"), ("cite", "GRANT/owner-tunnel-consumer/human", "-", "OPENNESS-GRANT", "-"),
           ("decide", "GRANT/owner-tunnel-consumer/human", "-", "-", "-")]
    t = side_text.rstrip("\n") + "\n" + "\n".join("\t".join(x) for x in ins) + "\n"
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 11 a grant of owner-tunnel-consumer to the human class written beside OWNER-TUNNEL", r["refused"] is None and "C13b" in redc, "%d cases red, among them C13b (alice sends through the owner tunnel): %s" % (len(redc), "C13b" in redc))
    # PLANT 12 (NOTE[CC11A] D15): the outside source's member link dropped from the class the filter's actor axis names
    t, gone = drop(lambda c: c[0] == "member" and c[1] == OUTSIDE_CLASS and c[3] == OUTSIDE_SOURCES[0])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 12 the member link %s of %s dropped" % (OUTSIDE_SOURCES[0], OUTSIDE_CLASS), r["refused"] is None and "C37c" in redc, "%d cases red, among them C37c (the outside source's connect): %s" % (len(redc), "C37c" in redc))
    # PLANT 13 (NOTE[CC11A] D15): an actor with no category linked into the outside class without being declared a source
    i = [n for n, ln in enumerate(lines) if ln.split("\t")[:3] == ["class", OUTSIDE_CLASS, "actor"]][0]
    t = "\n".join(lines[:i + 1] + ["\t".join(("member", OUTSIDE_CLASS, "actor", NO_CLASS_ACTORS[0], "-"))] + lines[i + 1:])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 13 the actor %s (no category, no source) linked into %s" % (NO_CLASS_ACTORS[0], OUTSIDE_CLASS), r["refused"] is None and "C37g" in redc, "%d cases red, among them C37g: %s" % (len(redc), "C37g" in redc))
    # PLANT 14 (NOTE[CC11A] D15): the rule's text names no outside source: the actor axis cannot be read from it, refused by name
    p2 = Pack()
    for rr in p2.rules:
        if rr["id"] == FILTER_RULE:
            rr["payload"]["text"] = rr["payload"]["text"].replace("HANDS US A FACT", "gives a thing")
    try:
        generate(p2)
        named = None
    except RulesRefused as e:
        named = e.name
    say("PLANT 14 the text of %s with the words that name the outside source taken out" % FILTER_RULE, named == TEXT_NAMES_NO_SOURCE, "refused by name: %s" % named)
    # PLANTS 19 to 24 and 26 (NOTE[CC11A] D18, D20, D21), PART 4 SITTING 2: the draft that lacks a bound declared a member of the classes of drafts that carry it: THOSE CLASSES LEFT, the bounds are the CHECK rows of DECIDE-DRAFT; each of the seven plants is a plant of tests/test_awigos_sw6e_p4b_the_classes_of_drafts_and_the_rules_that_rule_making_names.py (a draft that breaks one bound ALLOWED reds)
    def plant_member(label, draft, classes, case):
        ins = {}
        for n, ln in enumerate(lines):
            c = ln.split("\t")
            if c[0] == "class" and c[2] == "object" and c[1] in classes:
                ins[n] = "\t".join(("member", c[1], "object", draft, "-"))
        assert len(ins) == len(classes), ins
        t = "\n".join([x for n, ln in enumerate(lines) for x in ([ln, ins[n]] if n in ins else [ln])])
        r = run_all(t, pack, model, cases, key_rules)
        redc = r.get("red", [])
        say(label, r["refused"] is None and case in redc and draft in r["bounds"][1], "%d cases red, among them %s; check (vi) names the class declaration that claims the bound: %s" % (len(redc), case, draft in r["bounds"][1]))

    # PLANT 25 (NOTE[CC11A] D20): the definition row of the class by world dropped: the draft no longer carries the form by world, and the second reading (check vi, from the store read back) names it
    t, gone = drop(lambda c: c[0] == "link" and c[1] == NESTING_SOURCE and c[2] == PACKS_W1 + "@human")
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 25 the nesting-source row of %s@human dropped" % PACKS_W1, r["refused"] is None and DRAFT_PACK_W1 in r["bounds"][1], "check (vi) names %s as a draft the classes claim and its axes no longer carry: %s" % (DRAFT_PACK_W1, DRAFT_PACK_W1 in r["bounds"][1]))
    # PLANT 27 (NOTE[CC11A] D21 D23): the owner-only row's actor axis written as the human class: the delegate bob, a human, decides a duty-row draft
    t = side_text.replace("scope\t%s\tactor\tOWNERS" % TABLE_SETTINGS_DECIDE, "scope\t%s\tactor\tCAT.human" % TABLE_SETTINGS_DECIDE, 1)          # PART 4 SITTING 2: the owner-only row is the law table's SETTINGS/DECIDE-DRAFT (the generated region of the same rule left)
    assert t != side_text
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 27 the actor axis of %s written as CAT.human" % TABLE_SETTINGS_DECIDE, r["refused"] is None and "C46b" in redc, "%d cases red, among them C46b: %s" % (len(redc), "C46b" in redc))
    # PLANT 28 (NOTE[CC11A] D21): a default row born: a duty-row draft of the law decided in the founding stream
    t = side_text.rstrip("\n") + "\n" + "\t".join(("decide", DRAFT_DUTY_RECORD, "-", "-", "-")) + "\n"
    r = run_all(t, pack, model, cases, key_rules)
    say("PLANT 28 a decision row of %s appended (a default row)" % DRAFT_DUTY_RECORD, r["refused"] is None and DRAFT_DUTY_RECORD in r["defaults"], "check (vii) names it: %s" % (DRAFT_DUTY_RECORD in r["defaults"]))
    # PLANT 29 (NOTE[CC11A] D21): the terminal view's dot taken out of the stamp depth's floor: the body's stamp at the terminal view lies in no region
    t, gone = drop(lambda c: c[0] == "member" and c[1] == DEPTH_FLOOR and c[3] == STEPS[0])
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 29 the member %s of %s dropped" % (STEPS[0], DEPTH_FLOOR), r["refused"] is None and "C45a" in redc, "%d cases red, among them C45a (the terminal view stamps): %s" % (len(redc), "C45a" in redc))
    # PLANTS 30 to 32 (NOTE[CC11A] D23): the fifth clause, its recursion on the delegate's own region, the delegate's own class
    plant_member("PLANT 31 %s (a sub-delegation beyond bob's region) linked into %s" % (DRAFT_SUB_ROOT, DRAFTS_IN_W1), DRAFT_SUB_ROOT, (DRAFTS_IN_W1,), "C43p")
    plant_member("PLANT 32 %s (the packs of w2) linked into %s" % (DRAFT_PACK_W2, DRAFTS_IN_W1), DRAFT_PACK_W2, (DRAFTS_IN_W1,), "C43l")
    # PLANTS 34 and 35 (NOTE[CC11A] D27): a setting the delegate was not given declared inside its class; the delegation written over the whole setting (no part restricted)
    plant_member("PLANT 34 %s (the record level, not given) linked into %s" % (DRAFT_DUTY_RECORD_W1, DRAFTS_DEPTH_W1), DRAFT_DUTY_RECORD_W1, (DRAFTS_DEPTH_W1,), "C48d")
    t = side_text.replace("scope\t%s\tobject\t%s" % (DRAFT_DELEG_DEPTH_W1, DRAFTS_DEPTH_W1), "scope\t%s\tobject\t%s" % (DRAFT_DELEG_DEPTH_W1, "DRAFTS.setting-in-bounds"), 1)
    assert t != side_text
    r = run_all(t, pack, model, cases, key_rules)
    redc = r.get("red", [])
    say("PLANT 35 the object class of %s written as the whole setting %s" % (DRAFT_DELEG_DEPTH_W1, "DRAFTS.setting-in-bounds"), r["refused"] is None and "C48d" in redc and "C48c" in redc,
        "%d cases red, among them C48c and C48d (the delegate sets beyond the part it was given): %s" % (len(redc), "C48c" in redc and "C48d" in redc))
    return ok, rep


def founding_pack_links(pack=None):
    """-> [(pack name, its birth record in the pack, the world, whose rows)]: the founding pack's packs (CREATE-INFO pack:*), each needing a nesting link to the root as an install-time z row beside its birth row
    (archi :9610 (2)); they are RG1's or CC4's to write, never this side file's (NOTE[CC11A] D20: the side file's packs are the case world's). Read by command; written nowhere by this tool."""
    pack = pack or Pack()
    with open(pack.path, "rb") as fh:
        data = json.loads(fh.read().decode("utf-8"))
    out = []
    for i, step in enumerate(data["steps"]):
        for j, r in enumerate(step["records"]):
            if r["action"] == "CREATE-INFO" and str(r.get("object", "")).startswith("pack:"):
                out.append((r["object"], "steps[%d].records[%d]" % (i, j), ROOT_WORLD, "RG1 or CC4 (archi :9610 (2): an install-time z row of the genesis block beside the birth row)"))
    return out


def list_rules():
    pack = Pack()
    text, model = generate(pack)
    evidence = evidence_dir()
    key_rules = read_key_rules(os.path.join(evidence, "KEY-RULES.tsv"))
    side = parse_side(text)
    book = RuleBook(events_of_side(side))
    rows, missing = accounting(pack, book, key_rules)
    return rows, missing


def main(argv):
    table_path = None
    if "--law-table" in argv:          # AWIG-SW6E PART LT: another table than the kept one (a scratch table); the kept file is the default
        i = argv.index("--law-table")
        if len(argv) <= i + 1 or argv[i + 1].startswith("-"):
            sys.stderr.write("--law-table needs a path\n")
            return 3
        table_path = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if "--write-side" in argv:
        i = argv.index("--write-side")
        path = argv[i + 1] if len(argv) > i + 1 and not argv[i + 1].startswith("-") else SIDE_PATH
        try:
            text, _ = generate(law_table=table_path)
        except RulesRefused as e:          # a refused table writes no side file
            print(e)
            return 1
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        print("wrote %s (%d bytes)" % (path, len(text.encode("utf-8"))))
        return 0
    if "--check" in argv:
        ok, rep = checks()
        print("\n".join(rep))
        return 0 if ok else 1
    if "--plants" in argv:
        ok, rep = plants()
        print("\n".join(rep))
        return 0 if ok else 1
    if "--list" in argv:
        rows, missing = list_rules()
        for r in rows:
            print("\t".join(r))
        print("# %d rules, %d missing" % (len(rows), len(missing)))
        return 0 if not missing else 1
    if "--pack-links" in argv:
        rows = founding_pack_links()
        print("# the founding pack's packs, each owing a nesting link to the root as an install-time z row beside its birth row (archi :9610 (2)); RG1's or CC4's rows, not this side file's; by command: python3 tools/regions/rules_as_regions.py --pack-links")
        print("pack\tbirth_record\tworld\twhose_rows")
        for r in rows:
            print("\t".join(r))
        print("# %d packs" % len(rows))
        return 0
    sys.stderr.write(__doc__)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
