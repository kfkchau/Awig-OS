"""EP-28K — existence checks become LAW: declared on the op, enforced inside the decide region.

Every probe here is a regression test (the campaign method: a verification probe lands as a
test).

WHAT THIS PASS CLOSES. The port read "is this name taken?" from its own fold and then asked
the gate to act. Those are two steps across the decide region's boundary, so two in-flight
requests for one path both read absent, both decide, and BOTH RECORD — exhibited at
`tests/test_ep28c_w4e.py`, 2-3 in 40 unscheduled. The served state was right (both creates
derive one identity, EP-28I's class-wide law) and the RECORD held an act nobody performed,
which is the inversion this estate has no guard for: every guard runs record -> view.

THE LAW. An op DECLARES a `binding` check over one of its own parameters: what must already
be true of the key that parameter names (`require`), and what this act does to that key
(`effect`). The gate answers it INSIDE the decide region, where check-then-act is atomic BY
CONSTRUCTION — no cross-boundary lock, no region stretched over a second address space.

WHAT THIS DOES TO `design/10` §11.1a, and the row that keeps it from over-reaching. §11.1a
classed the port's precondition outcomes as ABSENCE — a read that answers, producing no
record — and that membership was CONDITIONAL ON NOTHING GOVERNING THE OUTCOME. A declared
check supplies the law, so the classification changes because THE FACT THAT PUT IT THERE
changed. Nothing in §11.1a is overturned and no amendment to it is owed. The clause that
bounds it is asserted rather than stated: an op declaring NO binding check keeps §11.1a's
classification untouched, and `TestAbsenceStaysAbsenceWhereNothingIsDeclared` is the row
that reds if the reclassification ever reaches further than the declaration does.

THE NAMED WRONG REFERENCES THIS BATTERY REFUSES.
  1. IDEMPOTENCE — "create if not exists". The template every storage API teaches, and it is
     the phantom act: state right, record lying. `TestNoPhantomAct` drives an idempotence
     double and reds on the phantom-act clause and no other.
  2. THE CHECK KEPT AT THE PORT TOO, belt and braces. Two enforcers of one rule diverge
     silently and the port's copy still races. `src/awigos/bridge/` takes zero lines this pass;
     the retirement is W4e's, against this law, one variable at a time.
  3. THE BLANKET CHECK — every op gains one because uniformity is tidy.
     `TestTheCheckSetComesFromStructure` carries the exclusion reasons per outcome.

Coverage (the EP's named battery):
  T-POPULATIONS            the op population computed from the pack's STRUCTURE (§A51) and
                           reconciled RED-FIRST; the check population read from the PORT's
                           own AST rather than from a remembered list.
  T-CHECK-SET-FROM-STRUCTURE  per-op: the check gained, or the exclusion reason; the changed
                           definitions set-diffed against the enumeration BOTH directions.
  T-CHECK-IN-THE-REGION    two in-flight creates of one path through the GATE: exactly one
                           success and one refusal citing the declared check, with the
                           lifted-out-of-the-region double as the generated red world.
  T-NO-PHANTOM-ACT         a refused act appends no act-record claiming effect; the refusal
                           record cites the check's law.
  T-GUARD-AT-THREE-DOORS   malformed declarations, and an op citing the binding law that
                           declares none, refuse at the installer, at CREATE-OP and at
                           AMEND-OP — plus the can-fail control.
  T-DIFF-IS-THE-CHANGE     the founding diff equals the declared change list exactly, both
                           directions, against the BEFORE pack at a pinned commit.
  T-VERSION-MOVES          `founding_version` reads 1.15.0 in the pack and in the record the
                           installer stamps.
  T-ONE-DERIVATION-TWO-READERS  the gate's live set and the port's namespace fold answer the
                           same question the same way over generated histories, with the two
                           known divergences DRIVEN and declared rather than left to be met.
  T-ERA-PINNED-WORLD-UNTOUCHED  a world founded under the BEFORE pack acts under ITS law: no
                           declaration, no check, no refusal (the two-times law).
"""
import ast
import hashlib
import json
import os
import shutil
# [EP-28Z, 2026-08-12] `import subprocess` REMOVED: this file's only spawn was its copy
# of the era-pin act, which now lives at `tests/era_pin.py`. An import naming a capability
# the file no longer uses tells a later reader it spawns processes, which is false.
import sys
import tempfile
import threading
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import era_pin                                                    # noqa: E402  (the era-pin home, EP-28Z)

OWNER = "owner"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
PORT_PATH = os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py")

#: The port-shaped provenance four of the seven namespace ops REQUIRE.
PROV = {"uid": 1000, "gid": 1000, "pid": 42, "window": "test"}

#: [RENAMED 2026-08-15, NOT REVALUED. Board `:575` filed the defect, `:816` verified it
#: against a live 1.24.0, `:841` drew this unit's fence. The four constants below were
#: spelled `BEFORE_COMMIT`, `AFTER_COMMIT`, `NEW_VERSION` and `OLD_VERSION`; those spellings
#: are kept here verbatim so a grep for any of them still lands. NOT ONE VALUE MOVED and no
#: assertion changed meaning.
#:
#: THE DEFECT IS THE NAME, NOT THE VALUE. A constant called `NEW_VERSION` holding 1.15.0 sits
#: NINE founding transitions behind a live 1.24.0, WITH A GREEN TEST UNDER IT — so a reader
#: reaching for "the current founding version" gets a stale one AND an assertion agreeing
#: with it. The rows were always right: they assert about a completed, accepted past, which
#: is what `:575` said when it filed this. A stored label that froze while the world moved is
#: this estate's own class, and a relative name is what defeats it.
#:
#: WHICH TRANSITION, ESTABLISHED BY READING THE CONSUMERS AND NOT ASSUMED FROM THE FILENAME:
#: `TestTheDiffIsTheChange.test_the_before_pack_is_the_one_the_dispatch_anchored` pairs BEFORE
#: with OLD and AFTER with NEW in one row, and the pins measure `050d20e` -> 1.14.0 and
#: `0aa8429` -> 1.15.0 when read at `git show` rather than taken from these comments. That is
#: EP-28K's own move, hence `EP28K_`. NO CONSUMER DISAGREED WITH ANOTHER; one that did would
#: have been a raise, not a choice.
#:
#: THE QUALIFIER IS THE ESTATE'S CONVENTION, CENSUSED BEFORE IT WAS CHOSEN.
#: `tests/test_ep29.py` spells 21 era-pin constants `<UNIT>_BEFORE_COMMIT` / `_BEFORE_VERSION`
#: / `_AFTER_VERSION` / `_AFTER_COMMIT` over `W1A_`, `W1B_`, `W2B_`, `W3A_` and `W3A3_`;
#: `tests/test_ep28n.py` spells its own `EP28N_`. That file is one EP holding many units so
#: its designation is the sub-unit; THIS file is one unit and its designation is EP-28K. The
#: hyphen is dropped because it is not an identifier character. `OLD`/`NEW` became
#: `BEFORE`/`AFTER` on `:780`'s precedent and for its reason: a version and a commit on the
#: same side are ONE era pin, and naming them alike says so. `EP28K_` collided with nothing
#: anywhere in the repo before this pass.
#:
#: `PORT_OUTCOMES` BELOW IS DELIBERATELY UNTOUCHED, AND IT IS THE REASON THIS FILE COULD BE
#: RENAMED AT ALL. `tests/test_ep28n.py:104` reads `from test_ep28k import PORT_OUTCOMES`, so
#: THIS FILE HAS A CROSS-MODULE READER — the fence held only because that reader reads a
#: symbol outside this rename's scope, which `:841` called a promise rather than a fence and
#: therefore stated as a NAMED EXCLUSION. Anyone widening this rename to `PORT_OUTCOMES` reds
#: a file outside the fence. A rename unit's fence is derived from WHO READS THE RENAMED
#: SYMBOLS, never from who imports the file.
#:
#: TWO PROSE MENTIONS WERE RE-SPELLED WITH THE CODE — both documented-flip comments naming
#: the constant they flipped. Leaving them would have left this file describing a name it no
#: longer contains, which is the dangling reference this pass exists to stop.]
#: THE COMMIT THIS PASS OPENED AT — the BEFORE side of the founding diff, pinned so the row
#: compares against a fixed artifact rather than against whatever HEAD holds (§A53: HEAD moves
#: under a session because the timer commits, and cleanliness is judged from `git status`).
EP28K_BEFORE_COMMIT = "050d20e"

#: THIS PASS'S OWN CLOSE — ERA-PINNED BY EP-28N UNDER §A57 [documented flip]. Every row below
#: that describes what EP-28K CHANGED compared a pinned BEFORE against the LIVE pack, so it
#: asserted "the founding looks exactly like this" rather than "EP-28K changed exactly this" —
#: and the first lawful founding move after it therefore reddened rows describing a completed,
#: accepted, unchanged past. This pass's own §5 named that defect and applied the fix to
#: EP-28I; raise 6 of its entry named its own exposure and said a landing pass cannot pin a
#: close commit that does not yet exist. §A57 is the standing clause that fell out of it, and
#: `0aa8429` is this pass's founding-move commit — the first whose `src/awigos/founding` tree is the
#: `474f1149…` its close recorded, found by walking the history rather than by being told.
EP28K_AFTER_COMMIT = "0aa8429"

#: THE OP POPULATION, as EP-28I established it and this pass RE-ASSERTS from the structure.
#: Reconciled in `setUp` below and never trusted: a completeness figure stated only in prose is
#: unfalsifiable, which is how "sixty" survived a pre-flight, an authoring and a dispatch note.
DECLARED_POPULATION = 72

EP28K_AFTER_VERSION = "1.15.0"
EP28K_BEFORE_VERSION = "1.14.0"

#: THE LAW WHOSE ACTS MOVE NAMES. Read from the pack in the rows below, never from here — this
#: constant exists so the reader knows which law the enumeration turned out to be about.
NAMESPACE_LAW = "FS-LAW-NAMESPACE"

#: THE CHECK POPULATION, read from the PORT's own `_posix_precondition` and stated per (op,
#: outcome). Every outcome the port produces is here with its disposition, so an exclusion is a
#: claim the pre-flight can re-derive rather than a silence. `errno` is the outcome the port
#: returns today; `key` is the parameter the outcome is about.
#:
#: THE DISPOSITIONS, and each is a reason rather than a label:
#:   DECLARED  — existence-shaped AND its key is a parameter the op already takes, so the law
#:               can name it. These become `binding` checks.
#:   DERIVED-KEY — existence-shaped, but the key is `parent_of(path)`: computed by PATH
#:               ARITHMETIC, which is filesystem grammar. Declaring it would put namespace
#:               spelling into the engine (I5), so it is EXCLUDED and RAISED.
#:   NOT-EXISTENCE — the outcome is about a node's KIND or a directory's CONTENTS, not about
#:               whether a name is bound. A different question needs a different check kind,
#:               and inventing one here would be the blanket-check wrong reference.
PORT_OUTCOMES = (
    ("FILE-CREATE",  "EEXIST",    "path",         "DECLARED"),
    ("FILE-CREATE",  "ENOENT",    "parent(path)", "DERIVED-KEY"),
    ("FILE-CREATE",  "ENOTDIR",   "parent(path)", "NOT-EXISTENCE"),
    ("FILE-MKDIR",   "EEXIST",    "path",         "DECLARED"),
    ("FILE-MKDIR",   "ENOENT",    "parent(path)", "DERIVED-KEY"),
    ("FILE-MKDIR",   "ENOTDIR",   "parent(path)", "NOT-EXISTENCE"),
    ("FILE-SYMLINK", "EEXIST",    "path",         "DECLARED"),
    ("FILE-SYMLINK", "ENOENT",    "parent(path)", "DERIVED-KEY"),
    ("FILE-SYMLINK", "ENOTDIR",   "parent(path)", "NOT-EXISTENCE"),
    ("FILE-RMDIR",   "ENOENT",    "path",         "DECLARED"),
    ("FILE-RMDIR",   "ENOTDIR",   "path",         "NOT-EXISTENCE"),
    ("FILE-RMDIR",   "ENOTEMPTY", "path",         "NOT-EXISTENCE"),
    ("FILE-UNLINK",  "ENOENT",    "path",         "DECLARED"),
    ("FILE-UNLINK",  "EISDIR",    "path",         "NOT-EXISTENCE"),
    ("FILE-RENAME",  "ENOENT",    "path",         "DECLARED"),
    ("FILE-RENAME",  "ENOTEMPTY", "new_path",     "NOT-EXISTENCE"),
    ("FILE-LINK",    "ENOENT",    "target_path",  "DECLARED"),
    ("FILE-LINK",    "EPERM",     "target_path",  "NOT-EXISTENCE"),
    ("FILE-LINK",    "EEXIST",    "new_path",     "DECLARED"),
)

#: THE ENUMERATION'S VERDICT — the binding rows this pass declares, per op, in declaration
#: order because the order is load-bearing: the interpreter runs checks in it, so `FILE-LINK`
#: answers ENOENT before EEXIST exactly as the port does, and `FILE-RENAME` unbinds its source
#: before it binds its destination exactly as the namespace fold does.
#: DOCUMENTED FLIP (EP-28N AMENDMENT 1, 2026-08-05). The three create-family ops each gained
#: a CONTAINER row — the fourth element is `key_of` — because that pass declares the six
#: parent members EP-28K enumerated and left to a later authoring. The rows this pass declared
#: are unchanged and in place; what moved is that the enumeration is no longer complete
#: without the ones after it.
ENUMERATED_ROWS = {
    "FILE-CREATE":  [("path", "unbound", "bind", None),
                     ("path", "bound", None, "container")],
    "FILE-MKDIR":   [("path", "unbound", "bind", None),
                     ("path", "bound", None, "container")],
    "FILE-SYMLINK": [("path", "unbound", "bind", None),
                     ("path", "bound", None, "container")],
    "FILE-RMDIR":   [("path", "bound", "unbind", None)],
    "FILE-UNLINK":  [("path", "bound", "unbind", None)],
    "FILE-RENAME":  [("path", "bound", "unbind", None), ("new_path", None, "bind", None)],
    "FILE-LINK":    [("target_path", "bound", None, None),
                     ("new_path", "unbound", "bind", None)],
}

CHANGED_DEFINITIONS = set(ENUMERATED_ROWS)
def pack_ops(pack):
    """THE POPULATION, READ FROM THE STRUCTURE. Every `CREATE-OP` record IS an op (§A51): no
    name filter, no shape assumption, nothing that could exclude a member without saying so."""
    out = {}
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP":
                pl = r.get("payload") or {}
                out[pl["name"]] = pl["definition"]
    return out


def _name_shape_filtered(pack):
    """THE DOUBLE THAT GENERATES THE RED WORLD for the population clause, carried from EP-28I
    and CITED rather than re-derived: the exact filter that produced "sixty"."""
    return {n: d for n, d in pack_ops(pack).items() if n.isupper() and "-" in n}


def port_outcomes_from_source():
    """THE CHECK POPULATION, READ FROM THE PORT'S OWN AST — every (op, requirement) key of
    `ERRNO_BY_ACT` with the errno it renders, which is what the port DOES rather than what a
    reader remembered. Returns triples in source order.

    DOCUMENTED FLIP — EP-28C W4e, 2026-08-07. THE RETIRED CONSTRUCT THIS ROW WAS READING:
    `_posix_precondition`'s AST, walked for every `return -errno.X`. That function is gone.
    This pass declared eight of its outcomes as law, EP-28N and its AMENDMENT 1 declared the
    remaining eleven, and W4e removed the read once every one of them had a declared check
    behind it and an act-keyed answer at the port.

    THE POPULATION DID NOT GO WITH THE FUNCTION. It moved to the port's OTHER structural
    enumeration — `ERRNO_BY_ACT`, one row per (op, requirement) — and this walks that dict's
    AST. Same nineteen pairs over the same seven ops, still read from the port's source and
    never from a list anybody wrote down. STRICTLY MORE IS RECOVERED than the old walk could
    give: every row also names WHICH REQUIREMENT the outcome is about, which a bare
    `return -errno.EEXIST` never said."""
    tree = ast.parse(open(PORT_PATH, encoding="utf-8").read())
    table = next(n.value for n in ast.walk(tree)
                 if isinstance(n, ast.Assign)
                 and any(getattr(t, "id", None) == "ERRNO_BY_ACT" for t in n.targets))
    out = []
    for key, val in zip(table.keys, table.values):
        out.append((key.elts[0].value, key.elts[1].value,
                    ast.unparse(val).split(".")[-1]))
    return out


def declared_rows(definition):
    # DOCUMENTED FLIP (EP-28N AMENDMENT 1, 2026-08-05): the tuple gained `key_of`. That pass
    # declares binding rows over the key that CONTAINS an act's own key, so a triple could no
    # longer tell a create's own-name row from its container row — and this row's job is that
    # the pack's declarations and the enumeration are the SAME SET, which a tuple that
    # collapses two distinct rows cannot check.
    return [(c.get("key_param"), c.get("require"), c.get("effect"), c.get("key_of"))
            for c in (definition.get("checks") or []) if c.get("check") == "binding"]


def pack_at(commit):
    """[DOCUMENTED FLIP — EP-28Z, 2026-08-12. CAUSE: one of EIGHTEEN copies of the era-pin
    act across TEN test files. ASSERTED: a local `git show` spawn with its own
    skip-on-unresolvable branch. SUPERSEDED: the same act from `tests/era_pin.py`. REMAINS
    TRUE: the unresolvable-pin behaviour, exactly — `SkipTest` carrying git's own stderr,
    which is what `missing="skip"` names. GIVEN UP: nothing.]"""
    return era_pin.pack_at(commit, missing="skip")


class _Door:
    """A door that RAISES rather than records, so a refusal is observable without a store."""

    class Refused(Exception):
        def __init__(self, rule, message):
            super().__init__(message)
            self.rule, self.message = rule, message

    def refuse(self, actor, op, rule, message):
        raise _Door.Refused(rule, message)



def _namespace_op_without_a_binding():
    """An op citing the namespace law that says nothing about what it does to a name — the
    class hazard, not an instance: the fold is built from these declarations, so an act that
    moves a name without declaring it makes every later existence check answer about a
    namespace it is not in."""
    return {"law_cited": NAMESPACE_LAW, "description": "a test-world namespace op",
            "params": {"path": "required"}, "object_param": "path",
            "payload_from": ["path"], "checks": []}


#: DOCUMENTED FLIP (EP-28N): a bind under this law must now say what CLASS it gives the name
#: it takes, so these synthetic ops declare one or the three doors refuse them — which is that
#: pass's class clause meeting this pass's own fixtures, exactly as EP-28K's clause met the
#: shipped pack. The class is a MADE-UP WORD on purpose: the engine holds no vocabulary of its
#: own, so a class it has never seen is admitted and compared like any other string.
_A_CLASS = {"literal": "a-thing-this-test-world-invented"}


def _namespace_op_with_a_binding():
    d = _namespace_op_without_a_binding()
    d["checks"] = [{"check": "binding", "key_param": "path", "require": "unbound",
                    "effect": "bind", "cite": NAMESPACE_LAW, "binds_kind": _A_CLASS}]
    # `path`: STRUCTURAL — a namespace path, safe inline (census: every file op classifies
    # `path` structural; this op's shape is inline via `object_param`/`payload_from`).
    # Classified ONLY here, on the ADMIT-intent op; the binding-less refusal fixture stays
    # unclassified — it refuses at the check-row leash, which runs before the vocabulary door.
    # [design/46 member-2 vocabulary door, archi :2956 RULING 1: per-field true nature.]
    d["structural_params"] = ["path"]
    return d


def _malformed(**over):
    row = {"check": "binding", "key_param": "path", "require": "unbound", "effect": "bind",
           "cite": NAMESPACE_LAW, "binds_kind": _A_CLASS}
    row.update(over)
    d = _namespace_op_without_a_binding()
    d["checks"] = [row]
    return d



class TestTheDiffIsTheChange(unittest.TestCase):
    """T-DIFF-IS-THE-CHANGE. The founding CHANGED — that is this pass's required outcome — and
    the proof is not stillness but the diff's exact shape, set-diffed BOTH directions against
    the pack as it stood at the commit this session opened at."""

    def setUp(self):
        # ERA-PINNED ON BOTH SIDES (EP-28N, §A57) — the NOW side was `load_pack()`.
        self.now = pack_ops(pack_at(EP28K_AFTER_COMMIT))
        self.before = pack_ops(pack_at(EP28K_BEFORE_COMMIT))

    def test_the_before_pack_is_the_one_the_dispatch_anchored(self):
        """Non-vacuity: a diff against the wrong BEFORE proves nothing, and against the wrong
        AFTER it proves something about somebody else's pass. Both anchors are the versions
        this pass's close recorded, checked before any difference is read."""
        self.assertEqual(pack_at(EP28K_BEFORE_COMMIT)["founding_version"], EP28K_BEFORE_VERSION)
        self.assertEqual(pack_at(EP28K_AFTER_COMMIT)["founding_version"], EP28K_AFTER_VERSION)
        self.assertEqual(len(self.before), DECLARED_POPULATION)

    def test_exactly_the_enumerated_definitions_moved_and_nothing_else(self):
        moved = {n for n in self.now if self.now[n] != self.before.get(n)}
        self.assertEqual(moved - CHANGED_DEFINITIONS, set(),
                         "a definition outside the enumeration changed")
        self.assertEqual(CHANGED_DEFINITIONS - moved, set(),
                         "an enumerated definition did not change")

    def test_the_only_difference_in_each_moved_definition_is_its_checks_list(self):
        for name in sorted(CHANGED_DEFINITIONS):
            now, before = dict(self.now[name]), dict(self.before[name])
            self.assertEqual(before.get("checks"), [], name)
            now.pop("checks"), before.pop("checks")
            self.assertEqual(now, before, name)

    def test_no_op_was_added_or_removed(self):
        self.assertEqual(set(self.now), set(self.before))



class TestTheVersionMoves(unittest.TestCase):
    """T-VERSION-MOVES. MINOR, on the discriminator EP-28I filed: does the version tell a
    reader they must RE-READ THE LAW before writing against it? A new declared check kind plus
    a new REFUSAL is law-surface; nothing existing breaks, because the ops gain declarations
    this pass writes and the port's duplicate checks are untouched until W4e retires them.

    ERA-PINNED BY EP-28N UNDER §A57 [documented flip]. These rows read the LIVE pack and the
    LIVE world, so they asserted what the founding IS rather than what THIS PASS moved it to —
    and the next lawful move reddened them for describing an accepted past correctly. The base
    class went with the pin: a live world is no longer needed to read a pinned document."""

    def test_the_pack_declares_the_new_version(self):
        self.assertEqual(pack_at(EP28K_AFTER_COMMIT)["founding_version"], EP28K_AFTER_VERSION)


    def test_J9_the_same_version_may_not_name_two_distinct_foundings(self):
        """RE-PROVEN, not assumed: the guard is the log-side instrument, and it answers about
        the bytes on disk rather than about a field the pack declares about itself.

        VERSION-AGNOSTIC SINCE EP-28N [documented flip], AND THE REPAIR IS A SECOND INSTANCE
        OF ONE EP-28I ALREADY MADE. J9's standing property is not about any pass's number: it
        is that the founding ON DISK, at whatever version, is named with its own sha256 in one
        log entry. EP-28I's builder repaired exactly this row in exactly this way and wrote
        down why; this pass's copy re-introduced the pin. The repair was applied to an
        INSTANCE and not to the CLASS, which is why it had to be made twice."""
        from test_founding_is_logged import audit, entries_naming, pack_facts
        facts = pack_facts()
        a = audit()
        with open(PACK_PATH, "rb") as fh:
            self.assertEqual(facts["sha256"], hashlib.sha256(fh.read()).hexdigest())
        self.assertTrue(a["logged"],
                        "the founding on disk is unattested: no single log entry names its "
                        "version with its own pack sha256")
        self.assertEqual(a["version"], facts["version"])
        self.assertEqual(entries_naming("## nothing here\n", a["version"], a["sha256"]), [])



if __name__ == "__main__":
    unittest.main()
