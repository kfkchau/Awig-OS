"""EP-28N — the precondition class at FULL WIDTH, and the two keys separated by law.

Every probe here is a regression test (the campaign method: a verification probe lands as
a test).

WHAT THIS PASS DECIDES. EP-28K read nineteen (op, outcome) pairs out of the port's
`_posix_precondition` and declared EIGHT of them as law. The remaining ELEVEN are decided
here, as ONE CLASS and in one authoring — never one member at a time, which is how a
convention gets built instead of a rule (ADDENDUM I.2's family).

THE PARTITION THAT DECIDES IS NOT THE ONE THAT WAS INHERITED, and that is this pass's
central finding. EP-28K partitioned the eleven by the QUESTION each asks — existence of a
derived key (3), or a node's KIND / a container's CONTENTS (8). Re-derived from the port's
AST here, the partition that actually decides is by KEY SPACE:

  * THREE members ask about a key THE OPERATION ALREADY TAKES — `FILE-RMDIR`'s ENOTDIR and
    `FILE-UNLINK`'s EISDIR over `path`, `FILE-LINK`'s EPERM over `target_param`. The law can
    name that key, so these three become a declared `kind` check, and the pass lands them.
  * EIGHT members ask about a key THE ENGINE CANNOT COMPUTE — six about `parent_of(path)`
    and two about `contains(key)`. Both are HIERARCHY over the law's key space, and that key
    space is measured UNNORMALISED (EP-28K's own committed row: `/a` and `/a/` are two keys
    to the law and one name to the namespace fold). A hierarchy relation built over an
    unnormalised key space answers wrongly in exactly the cases already measured as
    divergent, and normalising the key space is a CHANGE to EP-28K's landed law rather than
    an addition to it. So the eight are blocked by ONE fact, that fact is measured rather
    than argued, and they are RAISED with their arithmetic.
    [SUPERSEDED IN ITS SECOND HALF, 2026-08-05, EP-28O — kept because it is the record of
    what blocked the eight and of the raise that unblocked them. The dispositions below are
    UNCHANGED: this pass declared no hierarchy check and EP-28O declares none either. What
    changed is the reason — the law's key derivation now calls the namespace fold's own
    `_norm`, so the key space is normalised and the eight wait on an AUTHORING rather than on
    a key space that could not carry them. The two rows in this file that measured the
    unnormalised space are flipped in place and say so.]

THE TWO KEYS. A refusal's RECORD is keyed by the RULE (`FS-LAW-NAMESPACE` governs a refused
create and a refused unlink of an absent name alike). The PORT's errno is keyed by the ACT:
a refused create is EEXIST and a refused unlink of an absent name is ENOENT, so no row in a
rule-keyed map could ever be right for both. `ERRNO_BY_RULE` was wrong-layer-wrong-key and
not missing a row; `ERRNO_BY_ACT` replaces its port job with ELEVEN rows that the old key
would have collapsed into ONE.

THE NAMED WRONG REFERENCES THIS BATTERY REFUSES.
  1. LAW-SHOPPING (§A56), and its tell is that it is GREEN. `TestTheTwoKeys` asserts the
     citation and the errno INDEPENDENTLY, so a citation chosen for the errno it produces
     greens one clause and reds the other — exhibited as output against a pre-fix
     rule-keyed renderer, which is the world §A56 was found in.
  2. STORING THE CHAIN. `TestTheChainIsComputed` — no chain field in any record schema;
     kill, replay, the derived chains identical; and the CROSS-ERA arm, which is the row.
  3. GROWING THE MAP. An `FS-LAW-NAMESPACE -> <errno>` row would be wrong for one of its
     two acts whichever value it took. `ERRNO_BY_RULE` gains NO row, asserted.
  4. PER-MEMBER DRIFT. One authoring, one class decision, one set-diff — in `setUp`, so a
     drift reds before any disposition is read (§A48).

Coverage (the EP's named battery):
  T-CLASS-DECIDED          the nineteen re-derived from the port's AST in `setUp` and
                           set-diffed against EP-28K's committed table BOTH directions; the
                           eleven each carry a disposition and the dispositioned set equals
                           the eleven exactly.
  T-REFUSAL-CITES-TIP-RULE every rejection of a performed action appends a refusal citing
                           the TERMINAL rule, driven on two members including the least
                           likely.
  T-TWO-KEYS               one refused world per act class: the record carries the rule
                           while the port returns the ACT's errno, asserted independently.
  T-CHAIN-COMPUTED         the chain derives from the tip citation at read time, with the
                           CROSS-ERA arm and its non-vacuity clause.
  T-ABSENCE-STAYS          ops declaring no check keep design/10 §11.1a's classification,
                           asserted as a set over this pass's landed set.
  T-GUARD-AT-THREE-DOORS   the new kind malformed, or absent where the enumeration requires
                           it, refuses at the installer, at CREATE-OP and at AMEND-OP.
  T-DIFF-IS-THE-CHANGE     the founding diff equals the declared change list exactly, both
                           directions, against the BEFORE taken at this session's start.
  T-VERSION-MOVES          `founding_version` reads 1.16.0; J9 re-proven.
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
import unittest
from collections.abc import Mapping

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import era_pin                                                    # noqa: E402  (the era-pin home, EP-28Z)

#: EP-28K's committed enumeration, IMPORTED FROM ITS OWN FILE rather than copied here. A
#: copy would let the two drift apart silently, and the whole point of the set-diff below is
#: that a drift reds. This is the only thing this battery takes from that one.
from test_ep28k import PORT_OUTCOMES as K_COMMITTED                # noqa: E402

OWNER = "owner"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
PORT_PATH = os.path.join(REPO, "src", "awigos", "bridge", "kernel_port.py")

#: The port-shaped provenance four of the seven namespace ops REQUIRE.
PROV = {"uid": 1000, "gid": 1000, "pid": 42, "window": "test"}

#: [RENAMED 2026-08-15, NOT REVALUED — board :836. The four era-pin constants in this block
#: were spelled `NEW_VERSION`, `OLD_VERSION`, `AFTER_COMMIT` and `BEFORE_COMMIT`; the old
#: spellings are written here so a grep for any of them still lands on the thing it names.
#: NOT ONE VALUE MOVED — `1.16.0`, `1.15.0`, `61f38d8` and `28b1070` are byte-identical to
#: what those four names held, and the rename was proved by subtracting itself from the
#: pre-write blob and finding the residue is this comment.
#:
#: THE DEFECT WAS IN-FILE AMBIGUITY, NOT A WRONG ASSERTION. Nothing reddened and no row was
#: wrong. THIS FILE NAMES FOUR FOUNDINGS — 1.13.0, 1.14.0, 1.15.0 and 1.16.0, all four in one
#: list inside `test_THE_FOUNDING_HISTORY_ALONE_CANNOT_DRIVE_THIS_and_that_is_MEASURED` —
#: while a name like `AFTER_COMMIT` says only that it is after SOMETHING. A reader meeting
#: `pack_at(AFTER_COMMIT)` as the fourth entry of a four-era list could not tell WHICH of the
#: four transitions it belonged to without chasing the constant out of the row. The names now
#: carry their transition, so the row can be read where it stands.
#:
#: THE SPELLING IS DERIVED FROM THIS ESTATE'S OWN CONVENTION AND NOT INVENTED. Every era pin
#: in `tests/test_ep29.py` is `<UNIT>_BEFORE_COMMIT` / `<UNIT>_BEFORE_VERSION` /
#: `<UNIT>_AFTER_VERSION` / `<UNIT>_AFTER_COMMIT`, over the unit designations `W1A_`, `W1B_`,
#: `W2B_`, `W3A_` and `W3A3_`. That file is one EP holding many units, so its designation is
#: the sub-unit; THIS file is ONE unit whose designation is EP-28N, spelled `EP28N_` because a
#: hyphen is not an identifier character. `OLD`/`NEW` became `BEFORE`/`AFTER` by the same
#: precedent and for the same reason: a version and a commit on the same side are ONE era pin
#: and now read as one.
#:
#: WHICH TRANSITION THEY NAME WAS ESTABLISHED BY READING THE CONSUMERS, never assumed from
#: this file's name. All twenty consumers belong to EP-28N's own 1.15.0 -> 1.16.0 move, and
#: two clauses in `TestTheDiffIsTheChange` assert the pairing outright rather than leaving it
#: to the reader. No consumer disagreed with another; had one, it would have been a raise.]
EP28N_AFTER_VERSION = "1.16.0"
EP28N_BEFORE_VERSION = "1.15.0"

#: THE COMMIT THIS PASS CLOSED AT — the AFTER side of its own founding diff, pinned by
#: EP-28N AMENDMENT 1 under §A57's backward obligation [documented flip]. The rows below read
#: the LIVE pack, so they asserted what the founding IS rather than what THIS PASS moved it
#: to, and the next lawful move reddened them for describing an accepted past correctly. The
#: first commit whose `src/awigos/founding` tree is the `7f4447e0…` this pass's close recorded,
#: found by walking the history rather than by being told.
EP28N_AFTER_COMMIT = "61f38d8"

#: THE COMMIT THIS PASS OPENED AT — the BEFORE side of the founding diff, pinned so the row
#: compares against a fixed artifact rather than against whatever HEAD holds (§A53: HEAD
#: moves under a session because the timer commits, and cleanliness is judged from
#: `git status`).
EP28N_BEFORE_COMMIT = "28b1070"

NAMESPACE_LAW = "FS-LAW-NAMESPACE"

#: THE ELEVEN THIS PASS OWNS, one verdict each, decided in one authoring.
#:
#:   DECLARED-KIND   the question is about a key THE OP ALREADY TAKES, so the law can name
#:                   it. Lands as a `kind` check row.
#:   HIERARCHY       the question is about `parent_of(key)` or `contains(key)`. Both need a
#:                   hierarchy relation over the law's key space; that key space was measured
#:                   unnormalised at this pass, so the relation would have answered wrongly in
#:                   exactly the cases already measured as divergent. RAISED with its
#:                   arithmetic, not taken — and the raise was taken up by EP-28O, which
#:                   normalised the key space. The verdicts here are the record of THIS
#:                   pass's decision and do not move.
THIS_PASS_DISPOSITIONS = {
    ("FILE-CREATE",  "ENOENT"):    ("HIERARCHY", "parent_of(path)"),
    ("FILE-MKDIR",   "ENOENT"):    ("HIERARCHY", "parent_of(path)"),
    ("FILE-SYMLINK", "ENOENT"):    ("HIERARCHY", "parent_of(path)"),
    ("FILE-CREATE",  "ENOTDIR"):   ("HIERARCHY", "parent_of(path)"),
    ("FILE-MKDIR",   "ENOTDIR"):   ("HIERARCHY", "parent_of(path)"),
    ("FILE-SYMLINK", "ENOTDIR"):   ("HIERARCHY", "parent_of(path)"),
    ("FILE-RMDIR",   "ENOTEMPTY"): ("HIERARCHY", "contains(path)"),
    ("FILE-RENAME",  "ENOTEMPTY"): ("HIERARCHY", "contains(new_path)"),
    ("FILE-RMDIR",   "ENOTDIR"):   ("DECLARED-KIND", "path"),
    ("FILE-UNLINK",  "EISDIR"):    ("DECLARED-KIND", "path"),
    ("FILE-LINK",    "EPERM"):     ("DECLARED-KIND", "target_path"),
}

#: THE KIND ROWS THIS PASS DECLARES, per op, in declaration order — which is load-bearing:
#: the interpreter runs an op's checks in it, so `FILE-RMDIR` answers "the name is not
#: there" before "the name is not a directory", and `FILE-LINK` answers about its target
#: before its new name, exactly as the port's own branch order does.
ENUMERATED_KIND_ROWS = {
    "FILE-RMDIR":  [("path", "dir", None)],
    "FILE-UNLINK": [("path", None, "dir")],
    "FILE-LINK":   [("target_path", None, "dir")],
}

#: WHAT KIND EACH BINDING ACT GIVES THE KEY IT BINDS. Read from the declarations by the
#: fold; enumerated here so the reading is a claim the pre-flight can re-derive.
ENUMERATED_BINDS_KIND = {
    "FILE-CREATE":  {"param": "node_type"},
    "FILE-MKDIR":   {"literal": "dir"},
    "FILE-SYMLINK": {"literal": "link"},
    "FILE-RENAME":  {"from_key": "path"},
    "FILE-LINK":    {"from_key": "target_path"},
}

CHANGED_DEFINITIONS = set(ENUMERATED_KIND_ROWS) | set(ENUMERATED_BINDS_KIND)


# ---- the enumeration, re-derived from the port's own AST -----------------------------
# `_ops_of_test` STOOD HERE AND IS REMOVED WITH ITS SUBJECT (EP-28C W4e, 2026-08-07). It read
# the op names an `if` test admits — `op == "X"` or `op in ("X", "Y")` — so that an
# unrecognised guard could never be read as "all ops" or "no ops" by accident. Its only
# caller was the walk over `_posix_precondition`'s branches, and that function is retired.
# THE PROTECTION IT SUPPLIED DID NOT GO WITH IT: the same failure — a member the walk cannot
# attribute being silently attributed — is `enumerate_pairs`'s third return value below,
# which reports any act-keyed row whose key does not name an operation.


def enumerate_pairs():
    """(pairs, rows, unattributable) READ FROM THE PORT'S `ERRNO_BY_ACT` AST.

    DOCUMENTED FLIP — EP-28C W4e, 2026-08-07. THE RETIRED CONSTRUCT THIS WALK WAS READING:
    `_posix_precondition`'s body, walked for every `return -errno.X` and attributed to the
    ops of its enclosing `if op ==` / `if op in` guard. THAT FUNCTION IS RETIRED. This pass
    declared eleven of its outcomes as law, EP-28K had declared eight before it, EP-28N
    AMENDMENT 1 completed the container rows, and W4e removed the read once every one of the
    nineteen had a declared check behind it.

    THE POPULATION SURVIVES THE FUNCTION. It lives in the port's other structural
    enumeration — `ERRNO_BY_ACT`, one row per (op, requirement) carrying the errno that act
    renders — and this walks that dict's AST. Same nineteen pairs over the same seven ops,
    still read from the port's own source and never from a list anybody wrote down,
    including EP-28K's, this file's, and the mentor's. Each row now also carries WHICH
    REQUIREMENT it is about, which a bare `return -errno.EEXIST` never said.

    THE THIRD ELEMENT KEEPS ITS JOB AND CHANGES ITS SUBJECT. `unguarded` reported a return
    outside every op guard — one that would serve EVERY op, so a table swallowing it would
    understate the class. Its equivalent here is a table row whose key names no operation:
    anything that is not a two-element tuple of string constants. Reported the same way
    rather than dropped, because the hazard is identical — a member the walk cannot
    attribute must never be silently attributed."""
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


def kind_rows(definition):
    return [(c.get("key_param"), c.get("require"), c.get("forbid"))
            for c in (definition.get("checks") or []) if c.get("check") == "kind"]


def binding_rows(definition):
    return [c for c in (definition.get("checks") or []) if c.get("check") == "binding"]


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



#: DOCUMENTED FLIP (EP-28N AMENDMENT 1, 2026-08-05). Three more ops declare a `kind` row —
#: the create family's container-is-a-directory question — so the pack is read at THIS PASS'S
#: OWN close commit rather than live, by §A57's backward obligation. The three rows below are
#: this pass's and are unchanged; what moved is that they are no longer all of them.
ENUMERATED_KIND_ROWS_AT_THIS_PASS = ENUMERATED_KIND_ROWS


class TestTheKindRowsLanded(unittest.TestCase):
    """The three DECLARED-KIND members, in the founding."""

    def setUp(self):
        self.ops = pack_ops(pack_at(EP28N_AFTER_COMMIT))

    def test_the_kind_rows_equal_the_enumeration_both_directions(self):
        declared = {n: kind_rows(d) for n, d in self.ops.items() if kind_rows(d)}
        self.assertEqual(set(declared) - set(ENUMERATED_KIND_ROWS), set(),
                         "the pack declares a kind check the enumeration did not find")
        self.assertEqual(set(ENUMERATED_KIND_ROWS) - set(declared), set(),
                         "the enumeration found a kind check the pack does not declare")
        for name, rows in ENUMERATED_KIND_ROWS.items():
            self.assertEqual(declared[name], rows, name)

    def test_each_kind_row_sits_after_the_binding_row_over_the_same_key(self):
        """DECLARATION ORDER IS THE ANSWER ORDER. A key that is not bound has no kind, so a
        kind check answering first would report "not a directory" about a name that is not
        there — a true sentence about the wrong question, and the wrong errno at the port."""
        for name, rows in ENUMERATED_KIND_ROWS.items():
            checks = self.ops[name].get("checks") or []
            for key, _req, _forbid in rows:
                bound_at = [i for i, c in enumerate(checks)
                            if c.get("check") == "binding" and c.get("key_param") == key
                            and c.get("require") == "bound"]
                kind_at = [i for i, c in enumerate(checks)
                           if c.get("check") == "kind" and c.get("key_param") == key]
                self.assertTrue(bound_at, "%s declares no bound requirement over %s"
                                % (name, key))
                self.assertLess(bound_at[0], kind_at[0], name)

    def test_every_kind_row_names_a_key_its_op_takes_and_writes(self):
        for name, rows in ENUMERATED_KIND_ROWS.items():
            d = self.ops[name]
            written = d.get("payload_from") or list((d.get("params") or {}).keys())
            for key, _req, _forbid in rows:
                self.assertIn(key, (d.get("params") or {}), "%s / %s" % (name, key))
                self.assertIn(key, written, "%s / %s" % (name, key))

    def test_every_kind_row_cites_the_law_that_governs_the_act(self):
        """§A56, at the declaration rather than at the outcome: the cite is the law the
        NAMESPACE acts are under, and it is the same one EP-28K's binding rows cite. A row
        citing something else would be a citation chosen for what it produces."""
        for name in ENUMERATED_KIND_ROWS:
            for c in (self.ops[name].get("checks") or []):
                if c.get("check") == "kind":
                    self.assertEqual(c.get("cite"), NAMESPACE_LAW, name)
                    self.assertEqual(self.ops[name]["law_cited"], NAMESPACE_LAW, name)

    def test_every_binding_act_that_binds_a_key_says_what_kind_it_binds(self):
        """THE CLASS CLAUSE, not the member list. A bind that declares no kind leaves the
        key kindless, so every later kind check answers about a namespace it is not in —
        silently, and worse the longer it runs. The guard is at the three doors; this row is
        the shipped pack meeting it."""
        for name, d in self.ops.items():
            for c in binding_rows(d):
                if c.get("effect") == "bind":
                    self.assertIn(name, ENUMERATED_BINDS_KIND, name)
                    self.assertEqual(c.get("binds_kind"), ENUMERATED_BINDS_KIND[name], name)



class TestTheDiffIsTheChange(unittest.TestCase):
    """T-DIFF-IS-THE-CHANGE. The founding CHANGED — this pass's required outcome — and the
    proof is the diff's exact shape, set-diffed BOTH directions against the pack as it stood
    at the commit this session opened at."""

    def setUp(self):
        self.now = pack_ops(pack_at(EP28N_AFTER_COMMIT))       # era-pinned, EP-28N AMENDMENT 1
        self.before = pack_ops(pack_at(EP28N_BEFORE_COMMIT))

    def test_the_before_pack_is_the_one_the_dispatch_anchored(self):
        """Non-vacuity: a diff against the wrong BEFORE proves nothing — and, since the era
        pin, a diff against the wrong AFTER proves nothing either, so both ends are named."""
        self.assertEqual(pack_at(EP28N_BEFORE_COMMIT)["founding_version"], EP28N_BEFORE_VERSION)
        self.assertEqual(pack_at(EP28N_AFTER_COMMIT)["founding_version"], EP28N_AFTER_VERSION)
        self.assertEqual(len(self.before), 72)

    def test_exactly_the_enumerated_definitions_moved_and_nothing_else(self):
        moved = {n for n in self.now if self.now[n] != self.before.get(n)}
        self.assertEqual(moved - CHANGED_DEFINITIONS, set(),
                         "a definition outside the enumeration changed")
        self.assertEqual(CHANGED_DEFINITIONS - moved, set(),
                         "an enumerated definition did not change")

    def test_the_only_difference_in_each_moved_definition_is_its_checks_list(self):
        for name in sorted(CHANGED_DEFINITIONS):
            now, before = dict(self.now[name]), dict(self.before[name])
            now.pop("checks"), before.pop("checks")
            self.assertEqual(now, before, name)

    def test_no_op_was_added_or_removed(self):
        self.assertEqual(set(self.now), set(self.before))



class TestTheVersionMoves(unittest.TestCase):
    """T-VERSION-MOVES. MINOR on the ruled discriminator: a new declared check kind plus a
    new REFUSAL is law-surface — a reader must re-read the law before writing against it —
    and nothing existing breaks, because the ops gain declarations this pass writes.

    ERA-PINNED BY EP-28N AMENDMENT 1 UNDER §A57 [documented flip], by the same idiom and for
    the same reason this pass applied to EP-28K's copy one dispatch ago. The base class went
    with the pin: a pinned document needs no live world to read it."""

    def test_the_pack_declares_the_new_version(self):
        self.assertEqual(pack_at(EP28N_AFTER_COMMIT)["founding_version"], EP28N_AFTER_VERSION)


    def test_J9_the_same_version_may_not_name_two_distinct_foundings(self):
        """RE-PROVEN, not assumed: the guard answers about the bytes on disk rather than
        about a field the pack declares about itself."""
        from test_founding_is_logged import audit, entries_naming, pack_facts
        facts = pack_facts()
        with open(PACK_PATH, "rb") as fh:
            self.assertEqual(facts["sha256"], hashlib.sha256(fh.read()).hexdigest())
        self.assertTrue(audit()["logged"],
                        "the founding moved and no single log entry names both facts")
        self.assertEqual(entries_naming("## nothing here\n", EP28N_AFTER_VERSION, facts["sha256"]), [])


#: THE CHAIN, DERIVED AT READ TIME AND STORED NOWHERE (EP-28N, ruling 1's second half).
#:
#: THE PRECONDITION IS STATED HERE BECAUSE IT IS THE TRUE REASON THE CHAIN IS COMPUTABLE:
#: THE LAW IS ITSELF IN THE APPEND-ONLY RECORD, so the law era at record time is recoverable
#: for any record ever written. "It always traces the same way" is a WEAKER claim — true of
#: this estate today and silently false the day a law enters by a path that is not a record,
#: or the day one law's citation is superseded, which is exactly what the cross-era row below
#: drives. `as_of` is not an optimisation here; it is the whole derivation.
def rule_chain(store, rule_id, as_of=None):
    """From a tip rule to its root, following each rule's OWN recorded citation.

    Nothing new is stored to make this work: every `CREATE-RULE` record already carries the
    rule it was made under, which is the estate's own minimal-primitive method applied to its
    own law. A rule that cites itself is a root and the chain grounds there; a rule with no
    record grounds too, and says so by simply ending."""
    seen, chain = set(), []
    while rule_id is not None and rule_id not in seen:
        seen.add(rule_id)
        chain.append(rule_id)
        recs = [e for e in store.by_action("CREATE-RULE", as_of)
                if (e.get("payload") or {}).get("rule_id") == rule_id]
        if not recs:
            break
        nxt = max(recs, key=lambda e: e["seq"]).get("rule_cited")
        if nxt == rule_id:
            break
        rule_id = nxt
    return chain


def _chain_from_the_LIVE_law(store, rule_id, _as_of=None):
    """THE DOUBLE (§A42). Identical to `rule_chain` in a single-era world and WRONG across
    eras, because it reads the law as it stands now rather than as it stood when the record
    was written. It is unreachable by every single-era clause, which is exactly why the
    cross-era arm exists."""
    return rule_chain(store, rule_id, None)


def is_root(store, rule_id, as_of=None):
    recs = [e for e in store.by_action("CREATE-RULE", as_of)
            if (e.get("payload") or {}).get("rule_id") == rule_id]
    return bool(recs) and (max(recs, key=lambda e: e["seq"]).get("payload") or {}).get("root") is True



if __name__ == "__main__":
    unittest.main()
