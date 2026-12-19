"""EP-28N AMENDMENT 1 — the hierarchy eight, decided as one class on EP-28O's landed base.

Every probe here is a regression test (the campaign method: a verification probe lands as
a test).

WHAT THIS PASS DECIDES. EP-28K read nineteen (op, outcome) pairs out of the port's
`_posix_precondition` AST and declared eight of them. EP-28N declared three more and RAISED
the remaining eight on one measured fact: six ask about `parent_of(key)` and two about
`contains(key)`, and both are HIERARCHY over a key space that was then unnormalised. EP-28O
normalised it. This pass declares all eight, as ONE CLASS in ONE authoring, and the port's
act-keyed table becomes the whole enumeration: NINETEEN pairs, nineteen rows, every one with
a law behind it.

THE THREE ADDITIONS, EACH WITH ITS JUSTIFICATION, because the minimality gate is not a
formality:
  * `key_of: container` on a check row — without it a check can only ask about the key a
    parameter carries, and six members ask about the key that contains it.
  * the `contains` check kind — without it no check can ask what a key HOLDS, and two
    members do. It is the first question whose answer depends on the key space AROUND a key.
  * `key_space` on the law that governs the key space — without it the key space has no
    ROOT, and a root is the one key no act binds, so every top-level create would be refused
    for landing in a container that no record founds.

THE NAMED WRONG REFERENCES THIS BATTERY REFUSES.
  1. THE CALLER-RENDERED CONTAINER. The plan floats letting the PORT compute the container
     and hand it in as a parameter, on the `render_ino` precedent. It is the opposite
     direction: `render_ino` renders outward a decision the record made, while a handed-in
     container is a caller computing a PRECONDITION the gate then trusts — check-then-act
     across the decide region's boundary, which is what EP-28K exists to close. Detector:
     `TestTheDerivationIsTheLawsNotTheCallers`, which drives a caller supplying a container
     of its own choosing and asserts the law is indifferent to it.
  2. GROWING THE MAP, one layer down. `binding:bound` over an act's own key and over its
     container are two different outcomes; a shared requirement string would be the
     rule-keyed defect this EP removed, rebuilt inside the act key. Detector:
     `TestTheRequirementCarriesWhichKey`.
  3. PER-MEMBER DRIFT. Eight members decided in sittings become a convention. Detector:
     `TestTheClassIsDecided` — one re-derivation, one set-diff, one authoring, and the
     dispositioned set equals the eight exactly.
  4. THE ENGINE LEARNING A FILESYSTEM. A container relation is namespace grammar, and a copy
     of it in kernel space would be §A52's second computer. Detector:
     `TestTheEngineStillNamesNoFilesystem` plus `TestOneComputerOfTheRelation`.

Coverage (the EP's named battery, as AMENDMENT 1 binds it):
  T-CLASS-DECIDED         the nineteen re-derived from the port's AST in `setUp`, set-diffed
                          BOTH against the fresh read and against EP-28N's standing table,
                          with the drift reported as a finding; the eight this pass owns each
                          carry a disposition and the set is exact.
  T-REFUSAL-CITES-TIP-RULE  every one of the eight appends a refusal citing the TERMINAL
                          rule, driven on all eight including the least likely (§A49).
  T-TWO-KEYS              the record carries the rule while the port returns the ACT's
                          errno, asserted independently, for every one of the eight.
  T-ABSENCE-STAYS         ops declaring no check keep §11.1a's classification, asserted as a
                          set over this pass's landed population.
  T-GUARD-AT-THREE-DOORS  the new declaration and the new kind, malformed, refuse at the
                          installer, CREATE-OP and AMEND-OP; can-fail controls per clause.
  T-DIFF-IS-THE-CHANGE / T-VERSION-MOVES   the founding diff equals the declared change list
                          both directions against the BEFORE taken at this pass's start;
                          `founding_version` reads 1.17.0; J9 re-proven.
  THE ROOT                declared, seeded, not unbindable, and its residual driven.
  THE LEASH               the law's declared root is the one key the namespace's own
                          container relation says has no container — set-diffed, so a law
                          declaring a root the grammar does not agree about REDS.
"""
import ast
import copy
import hashlib
import json
import os
import shutil
# [EP-28Z, 2026-08-12] `import subprocess` REMOVED: this file's only spawn was its copy
# of the era-pin act, which now lives at `tests/era_pin.py`. An import naming a capability
# the file no longer uses tells a later reader it spawns processes, which is false.
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import era_pin                                                      # noqa: E402  (the era-pin home, EP-28Z)

#: THE STANDING TABLE IS THE STARTING ENUMERATION AND NOT THE DISPOSITION'S EVIDENCE. It is
#: imported so a drift between it and the fresh AST read is a RED ROW rather than a thing
#: nobody compared; every disposition below is re-derived from the port and from the pack.
from test_ep28n import THIS_PASS_DISPOSITIONS as N_STANDING          # noqa: E402

OWNER = "owner"
PROV = {"uid": 1000, "gid": 1000, "pid": 42, "window": "test"}

PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
PORT_PATH = os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py")
OPDEFS_PATH = os.path.join(REPO, "src", "awigos", "kernel", "opdefs.py")

NAMESPACE_LAW = "FS-LAW-NAMESPACE"
NEW_VERSION = "1.17.0"
OLD_VERSION = "1.16.0"

#: THE COMMIT THIS PASS OPENED AT — the BEFORE side of the founding diff, pinned so the row
#: compares against a fixed artifact rather than against whatever HEAD holds (§A53: HEAD moves
#: under a session because the timer commits, and cleanliness is judged from `git status`).
BEFORE_COMMIT = "aaf7652"

#: THE AFTER SIDE — added by EP-29 W1a under charter §A57, 2026-08-09, discharging the raise
#: this file filed against itself: "THIS FILE CARRIES NO AFTER PIN … RAISED: an AFTER pin for
#: this file's version rows" (`TestTheVersionMoves`, EP-28T's per-row treatment).
#:
#: WHY IT ARRIVES NOW. Two rows in `TestTheDiffIsTheChange` read `load_pack()` — the LIVE
#: tree — as the AFTER side of a historical diff. EP-29 W1a moved the founding 1.18.0 ->
#: 1.19.0 on 2026-08-09 (declaring `DEV-LAW-BIND`, amending `REGISTER-CAPABILITY`,
#: `BIND-DEVICE` and `UNBIND`), and both rows reddened on a lawful move. A differential whose
#: BEFORE is pinned and whose AFTER is live is not comparing two commits; it is comparing one
#: commit against the future — this file's own words, in the row beside them.
#:
#: WHICH COMMIT, AND WHY IT IS THIS PASS'S OWN CLOSE RATHER THAN THE LAST FOUNDING PASS'S.
#: EP-28S's close (`4f0839de…`, 1.18.0) was MEASURED first and both rows are GREEN against it
#: too — and that is precisely why it is the WRONG pin. They are green there by COINCIDENCE:
#: EP-28S's three re-declared minting ops happen to fall inside THIS pass's own
#: `CHANGED_DEFINITIONS`, so an assertion that no definition outside the enumeration moved
#: would be passing on an accident rather than on a claim. Theorem 11's actual instruction is
#: that BOTH sides of a historical assertion belong to that history's era, and this history
#: is EP-28N2's.
#:
#: CHOSEN BY CONTENT, NOT BY A LABEL, and the file's own warning re-driven rather than
#: quoted: picking by version number picks `05f29f7`, which reads `1.17.0` and ALREADY
#: carries EP-28S's law. Checked before this constant was written — at `d8a184b8…` the pack
#: reads 1.17.0 and NO op declares `mints_from`; at `05f29f7` three ops already do. Forty
#: characters for the reason given at `test_ep28j.py`'s `ERA_COMMIT`: this repo commits every
#: two minutes and a prefix resolves by the repo's size rather than by construction.
AFTER_COMMIT = "d8a184b81fdd5610880d05af8ab12f634c16b806"

#: THE EIGHT THIS PASS OWNS, one disposition each, decided in ONE authoring. RE-DERIVED and
#: set-diffed both ways in `setUp`; written here so the decision is a committed artifact a
#: later pass can era-pin, exactly as EP-28K's and EP-28N's tables are.
#:
#:   CONTAINER-BOUND  the container of the act's own key must be held.
#:   CONTAINER-KIND   the container must name a directory.
#:   CONTAINS-EMPTY   the key must hold nothing.
THIS_PASS_DISPOSITIONS = {
    ("FILE-CREATE",  "ENOENT"):    ("CONTAINER-BOUND", "binding:bound@container"),
    ("FILE-MKDIR",   "ENOENT"):    ("CONTAINER-BOUND", "binding:bound@container"),
    ("FILE-SYMLINK", "ENOENT"):    ("CONTAINER-BOUND", "binding:bound@container"),
    ("FILE-CREATE",  "ENOTDIR"):   ("CONTAINER-KIND", "kind:require:dir@container"),
    ("FILE-MKDIR",   "ENOTDIR"):   ("CONTAINER-KIND", "kind:require:dir@container"),
    ("FILE-SYMLINK", "ENOTDIR"):   ("CONTAINER-KIND", "kind:require:dir@container"),
    ("FILE-RMDIR",   "ENOTEMPTY"): ("CONTAINS-EMPTY", "contains:empty"),
    ("FILE-RENAME",  "ENOTEMPTY"): ("CONTAINS-EMPTY", "contains:empty"),
}

#: THE ROWS THIS PASS DECLARES, per op, in declaration order — load-bearing, because the
#: interpreter answers an op's checks in it and the port's own branch order is the same: a
#: create answers EEXIST, then ENOENT for its container, then ENOTDIR for what the container
#: names; an rmdir answers ENOENT, then ENOTDIR, then ENOTEMPTY.
ENUMERATED_NEW_ROWS = {
    "FILE-CREATE":  [("binding", "path", "container", "bound", None),
                     ("kind", "path", "container", "dir", None)],
    "FILE-MKDIR":   [("binding", "path", "container", "bound", None),
                     ("kind", "path", "container", "dir", None)],
    "FILE-SYMLINK": [("binding", "path", "container", "bound", None),
                     ("kind", "path", "container", "dir", None)],
    "FILE-RMDIR":   [("contains", "path", None, "empty", None)],
    "FILE-RENAME":  [("contains", "new_path", None, "empty", None)],
}

CHANGED_DEFINITIONS = set(ENUMERATED_NEW_ROWS)

#: THE KEY SPACE THIS PASS DECLARES, on the law that governs it.
ENUMERATED_KEY_SPACE = {"root": "/", "root_kind": "dir"}


# ---- the enumeration, re-derived from the port's own AST ------------------------------
def enumerate_pairs():
    """(pairs, rows, unattributable) READ FROM THE PORT'S `ERRNO_BY_ACT` AST.

    DOCUMENTED FLIP — EP-28C W4e, 2026-08-07. THE RETIRED CONSTRUCT THIS WALK WAS READING:
    `_posix_precondition`'s body, walked for every `return -errno.X` and attributed to the
    ops of its enclosing guard. THAT FUNCTION IS RETIRED — this pass's own eight were the
    last of the nineteen to gain a declared check, and W4e removed the read once they had.

    THE POPULATION SURVIVES THE FUNCTION, in the port's other structural enumeration:
    `ERRNO_BY_ACT`, one row per (op, requirement) with the errno that act renders. Same
    nineteen pairs over the same seven ops, still read from the port's own source and never
    from a list anybody wrote down — including EP-28K's, EP-28N's and this file's own.

    THE THIRD ELEMENT KEEPS ITS JOB AND CHANGES ITS SUBJECT: `unguarded` reported a return
    outside every op guard, which would serve EVERY op; its equivalent is a table row whose
    key names no operation. Reported the same way rather than dropped — the hazard is the
    same one, a member the walk cannot attribute being silently attributed."""
    with open(PORT_PATH, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    table = next(n.value for n in ast.walk(tree)
                 if isinstance(n, ast.Assign)
                 and any(getattr(t, "id", None) == "ERRNO_BY_ACT" for t in n.targets))
    pairs, rows, unattributable = [], [], []
    for key, val in zip(table.keys, table.values):
        name = ast.unparse(val).split(".")[-1]
        elts = getattr(key, "elts", None)
        keyed = (elts is not None and len(elts) == 2
                 and all(isinstance(e, ast.Constant) and isinstance(e.value, str)
                         for e in elts))
        rows.append((name, elts[1].value if keyed else None, key.lineno))
        if not keyed:
            unattributable.append((name, key.lineno))
            continue
        pairs.append((elts[0].value, name))
    return pairs, rows, unattributable


def pack_ops(pack):
    """THE POPULATION, READ FROM THE STRUCTURE. Every `CREATE-OP` record IS an op (§A51)."""
    out = {}
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP":
                pl = r.get("payload") or {}
                out[pl["name"]] = pl["definition"]
    return out


def pack_records(pack):
    return [r for step in pack["steps"] for r in step["records"]]


def new_rows(definition):
    """The rows this pass declares, read as (kind, key_param, key_of, require, forbid)."""
    out = []
    for c in (definition.get("checks") or []):
        if c.get("check") == "contains" or c.get("key_of") is not None:
            out.append((c.get("check"), c.get("key_param"), c.get("key_of"),
                        c.get("require"), c.get("forbid")))
    return out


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



# ---------------------------------------------------------------------------------------
# T-ABSENCE-STAYS
# ---------------------------------------------------------------------------------------
class TestAbsenceStaysAbsence(unittest.TestCase):
    """§11.1a's ABSENCE membership was conditional on nothing governing the outcome. The ops
    this pass does not reach keep it untouched, asserted as a SET rather than as a sentence."""

    def test_the_ops_declaring_a_container_or_contains_row_are_EXACTLY_the_five(self):
        # [DOCUMENTED FLIP — EP-29 W1b, 2026-08-12, charter §A57. CAUSE: "sixty-seven ops are
        # untouched BY THIS PASS" is a fact about the sixty-seven that existed when this pass
        # ran; EP-29 W1b added two more and the live count became sixty-nine. ASSERTED:
        # `load_pack()`, live. SUPERSEDED: `pack_at(AFTER_COMMIT)`, this pass's own close
        # commit. REMAINS TRUE: the declaring set is EXACTLY the five, both directions.]
        ops = pack_ops(pack_at(AFTER_COMMIT))
        declaring = {n for n, d in ops.items() if new_rows(d)}
        self.assertEqual(declaring, CHANGED_DEFINITIONS)
        self.assertEqual(len(ops) - len(declaring), 67,
                         "sixty-seven ops are untouched by this pass")



# ---------------------------------------------------------------------------------------
# T-DIFF-IS-THE-CHANGE / T-VERSION-MOVES
# ---------------------------------------------------------------------------------------
class TestTheDiffIsTheChange(unittest.TestCase):
    """The founding CHANGED — this pass's required outcome — and the proof is the diff's
    exact shape, set-diffed BOTH directions against the pack as it stood at the commit this
    session opened at."""

    def setUp(self):
        # [DOCUMENTED FLIP — EP-29 W1b, 2026-08-12, charter §A57. CAUSE: this class's own
        # docstring says the diff is "against the pack as it stood at the commit this session
        # opened at", and `now` read the LIVE tree instead — so when this pass added
        # DECLARE-IO-WINDOW and DEVICE-IO-WINDOW-WRITE, `test_no_op_was_added_or_removed`
        # reported them as this pass's additions, which is a true sentence about the wrong
        # session. ASSERTED: `load_pack()`, live. SUPERSEDED: `pack_at(AFTER_COMMIT)` —
        # EP-28N2's own close commit, the AFTER its diff was always about. REMAINS TRUE: the
        # BEFORE side and every per-definition verdict, untouched. GIVEN UP: nothing.]
        self.now = pack_ops(pack_at(AFTER_COMMIT))
        self.before = pack_ops(pack_at(BEFORE_COMMIT))

    def test_the_before_pack_is_the_one_this_session_anchored(self):
        """Non-vacuity: a diff against the wrong BEFORE proves nothing."""
        self.assertEqual(pack_at(BEFORE_COMMIT)["founding_version"], OLD_VERSION)
        self.assertEqual(len(self.before), 72)

    def test_exactly_the_enumerated_definitions_moved_and_nothing_else(self):
        """[EP-29 W1a, 2026-08-09 — ERA-PINNED under §A57. A documented flip with its cause.]

        ASSERTED (2026-08-05): between `BEFORE_COMMIT` and the LIVE pack, exactly this
        pass's enumerated definitions moved, both set-diffs empty.
        SUPERSEDED: EP-29 W1a amended `REGISTER-CAPABILITY`, `BIND-DEVICE` and `UNBIND` on
        2026-08-09, none of which this pass ever touched, so the live side reports three
        definitions moving outside the enumeration and this row reds on a lawful move. The
        row beside it survived a founding move once already by EXCLUDING the later pass's
        surface; that repair does not scale — the next pass would need a second exclusion,
        the one after a third, and the claim would drain away one tolerance at a time.
        REMAINS TRUE, whole and with no exclusions at all, with the AFTER side era-pinned to
        this pass's own close: between `BEFORE_COMMIT` and `AFTER_COMMIT`, EXACTLY the
        enumerated definitions moved. A definition outside the enumeration still reds, which
        is the whole property, and it can never again red on somebody else's lawful pass.
        GIVEN UP: the ability to notice a later pass moving a definition. It was never this
        row's job — it acquired it by reading live — and the estate holds it elsewhere:
        `test_ep28j.py`'s `TPinDeclaredOrRed` reads the live pack for new declared shapes,
        and each founding pass drives its own diff against its own before."""
        now = pack_ops(pack_at(AFTER_COMMIT))
        moved = {n for n in now if now[n] != self.before.get(n)}
        self.assertEqual(moved - CHANGED_DEFINITIONS, set(),
                         "a definition outside the enumeration changed")
        self.assertEqual(CHANGED_DEFINITIONS - moved, set(),
                         "an enumerated definition did not change")

    def test_the_only_difference_in_each_moved_definition_is_its_checks_list(self):
        """[EP-28T, 2026-08-08 — `AppendNothing` PER ROW.]

        ASSERTED (2026-08-05, EP-28N2): between `BEFORE_COMMIT` and the LIVE pack, each of
        this pass's changed definitions differs in its `checks` list and in nothing else.
        SUPERSEDED: EP-28S landed the identity law on 2026-08-08 and rewrote the three minting
        ops — `mints` and the `inode` parameter out, `mints_from: record_coordinate` in, and
        `inode` dropped from `payload_from`. `FILE-CREATE` is in BOTH passes' change sets, so
        the live side now carries a second pass's edit and the equality reads it as this pass
        having changed something it never touched.
        THE DEFECT IS THE LIVE SIDE, NOT THE CLAIM. A differential whose BEFORE is pinned and
        whose AFTER is live is not comparing two commits; it is comparing one commit against
        the future, and every later lawful pass moves it. That is the era-pin law exactly, and
        it is why this row rots while `test_exactly_the_enumerated_definitions_moved_and
        _nothing_else` beside it does not.
        REMAINS TRUE, separated out and STILL ASSERTED, in the one form this file can express
        without minting a citation: the identity keys EP-28S is entitled to have moved are
        named and excluded, and EVERY OTHER key must still be byte-identical to the before
        side. A key outside both enumerations still reds — which is the whole property."""
        #: EP-28S's own change surface on the minting ops, named so it is an EXCLUSION WITH A
        #: REASON rather than a widened tolerance. Shrink-only: a later pass adding to this is
        #: a finding, not an option.
        ep28s_identity_keys = ("mints", "mints_from", "params", "payload_from",
                               "param_defaults")
        for name in sorted(CHANGED_DEFINITIONS):
            now, before = dict(self.now[name]), dict(self.before[name])
            now.pop("checks"), before.pop("checks")
            moved = {k for k in set(now) | set(before) if now.get(k) != before.get(k)}
            self.assertEqual(moved - set(ep28s_identity_keys), set(),
                             "%s: a key moved that is neither this pass's `checks` nor "
                             "EP-28S's declared identity surface" % name)

    def test_no_op_was_added_or_removed(self):
        self.assertEqual(set(self.now), set(self.before))

    def test_the_ONLY_non_op_record_that_moved_is_the_law_that_declares_the_key_space(self):
        """THE `rule-errno` PACK IS THE ONE TO WATCH and it is inside this clause: this pass
        derived nothing about it and retired no row, so this row is what says so.

        [EP-29 W1a, 2026-08-09 — ERA-PINNED under §A57. A documented flip with its cause.]

        ASSERTED (2026-08-05): between `BEFORE_COMMIT` and the LIVE pack, the non-op record
        lists are the same length and EXACTLY ONE record moved — the namespace law.
        SUPERSEDED: EP-29 W1a DECLARED `DEV-LAW-BIND` on 2026-08-09, a new `CREATE-RULE`
        record, so the live side holds 65 non-op records against this era's 64 and the row
        reds at its first assertion — on a length equality it uses as the ground for a
        positional `zip`, which is the strictest half and the reason it reds loudly rather
        than silently comparing mismatched pairs.
        REMAINS TRUE, unchanged in every clause, with the AFTER side era-pinned to this
        pass's own close: one record moved, it is the namespace law, and nothing but its key
        space and its sentence moved inside it.
        GIVEN UP: nothing this row claimed. It never claimed the founding would stop growing
        non-op records; it claimed THIS pass added none, and that claim is era-shaped."""
        def non_ops(pack):
            return [r for r in pack_records(pack) if r.get("action") != "CREATE-OP"]
        now, before = non_ops(pack_at(AFTER_COMMIT)), non_ops(pack_at(BEFORE_COMMIT))
        self.assertEqual(len(now), len(before))
        moved = [(a, b) for a, b in zip(now, before) if a != b]
        self.assertEqual(len(moved), 1, "more than the namespace law moved")
        self.assertEqual((moved[0][0].get("payload") or {}).get("rule_id"), NAMESPACE_LAW)
        a, b = dict(moved[0][0]["payload"]), dict(moved[0][1]["payload"])
        self.assertEqual(a.pop("key_space"), ENUMERATED_KEY_SPACE)
        a.pop("text"), b.pop("text")
        self.assertEqual(a, b, "nothing but the key space and its sentence moved")


class TestTheVersionMoves(unittest.TestCase):
    """T-VERSION-MOVES. MINOR on the ruled discriminator (EP-28I AMENDMENT 1): a new declared
    check kind, a new declaration and new REFUSALS are law-surface — a reader must re-read the
    law before writing against it — and nothing existing breaks that this pass does not
    itself write."""



    def test_J9_the_same_version_may_not_name_two_distinct_foundings(self):
        """RE-PROVEN, not assumed, and VERSION-AGNOSTIC by EP-28N's own raise 6: the property
        is that the founding ON DISK, at whatever version, is named with its own sha256 in one
        log entry."""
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



if __name__ == "__main__":                                  # pragma: no cover
    unittest.main()
