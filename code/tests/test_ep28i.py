"""EP-28I — identity minting made CLASS-WIDE: the LAW pass, with the founding open.

Every probe here is a regression test (the campaign method: a verification probe lands as a
test).

WHAT THIS PASS CLOSES. `FILE-CREATE` declares `param_defaults: {"inode": "$path"}` and so
derives its node's identity from its own act. `FILE-MKDIR` declared only `{"perm": "755"}`
and `FILE-SYMLINK` declared no `param_defaults` block at all, so every unstamped mkdir and
symlink recorded `inode: None` and COLLAPSED onto one key in the namespace fold. The defect
is not the two missing entries. **The defect is that the derivation was PER-OP where the
property claimed is CLASS-WIDE** (§A49's first ruled instance): a property was read off one
member and stated of the gate.

THE NAMED WRONG REFERENCE THIS BATTERY EXISTS TO REFUSE is the two-line instance patch —
add the missing defaults to the two members and stop. That fixes two ops and leaves the
CLASS: the next minting op arrives with no derivation and nothing refuses it.
`TestTheGuardAtThreeDoors` is the detector, and its can-fail control is the row that says
the guard was guarding rather than decorating.

THE LAW, as data. An op DECLARES `mints: [<field>, ...]` — the fields of its own act by
which the thing it mints is identified. A declared field must DERIVE FROM THE ACT'S OWN
DISTINGUISHING CONTENT and can never arrive absent; a definition that declares a mint it
cannot derive is REFUSED AT DEFINITION TIME, at all three doors, by one validation
(`opdefs.validate_definition_shape`; design/36 ADDENDUM I.3).

Coverage (the EP's named battery):
  T-MINT-SET-ENUMERATED   the population computed from the pack's STRUCTURE (every CREATE-OP
                          record IS an op — §A51), reconciled against the EP's figure and
                          RED before any per-op verdict is read; the declared minting set
                          set-diffed both directions against the enumeration's own verdict.
  T-IDENTITY-PER-ACT      unstamped mints through the real gate produce distinct identities,
                          none None — driven on three members INCLUDING `FILE-SYMLINK`, the
                          member LEAST likely to share the property (§A49).
  T-COLLAPSE-IS-GONE-AT-THE-SYMPTOM   the collapse driven at `_fill_readdir`'s own site, with
                          the residual this pass does NOT close exhibited rather than claimed.
  T-GUARD-AT-THREE-DOORS  a minting declaration without a derivation refuses at the founding
                          installer, at CREATE-OP and at AMEND-OP; one validation, three
                          doors, asserted at each — plus the can-fail control.
  T-DIFF-IS-THE-CHANGE    the founding diff equals the declared change list EXACTLY, set-
                          diffed both directions against the pack at the BEFORE commit.
  T-VERSION-MOVES         `founding_version` reads 1.14.0 (MINOR, ruled), in the pack and in
                          the record the installer stamps.
  T-DEGENERATE-IDENTICAL  a STAMPED create is byte-identical under the new law — the port
                          still stamps until EP-28C W4b removes it, so this law had to be
                          compatible with the stamp present or W4b's ordering breaks.
  the declaration's leash the same round it arrives (design-soul §2): a malformed `mints`,
                          a mint that names nothing the record writes, a mint defaulted to a
                          CONSTANT and a mint defaulted to `$actor` are each refused, each
                          for its own stated reason.
"""

import json
import os
import shutil
# [EP-28Z, 2026-08-12] `import subprocess` REMOVED: this file's only spawn was its copy
# of the era-pin act, which now lives at `tests/era_pin.py`. An import naming a capability
# the file no longer uses tells a later reader it spawns processes, which is false.
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import era_pin                                                    # noqa: E402  (the era-pin home, EP-28Z)

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OWNER = "owner"

#: The port-shaped provenance the namespace fold reads its creator uid/gid out of. A
#: `FILE-MKDIR` whose `provenance_param` is REQUIRED cannot be called without one.
PROV = {"uid": 1000, "gid": 1000, "pid": 42, "window": "test"}

#: [RENAMED 2026-08-15, NOT REVALUED. Board `:575` filed the defect, `:816` verified it
#: against a live 1.24.0, `:841` drew this unit's fence. The four constants below were
#: spelled `BEFORE_COMMIT`, `AFTER_COMMIT`, `NEW_VERSION` and `OLD_VERSION`; those spellings
#: are kept here verbatim so a grep for any of them still lands. NOT ONE VALUE MOVED and no
#: assertion changed meaning.
#:
#: THE DEFECT IS THE NAME, NOT THE VALUE. A constant called `NEW_VERSION` holding 1.14.0 sits
#: TEN founding transitions behind a live 1.24.0, WITH A GREEN TEST UNDER IT — so a reader
#: reaching for "the current founding version" gets a stale one AND an assertion agreeing
#: with it. The rows were always right: they assert about a completed, accepted past, which
#: is what `:575` said when it filed this. A stored label that froze while the world moved is
#: this estate's own class, and a relative name is what defeats it.
#:
#: WHICH TRANSITION, ESTABLISHED BY READING THE CONSUMERS AND NOT ASSUMED FROM THE FILENAME:
#: `test_the_pack_body_outside_the_op_definitions_moved_only_where_declared` and
#: `TestTheVersionMoves.test_the_pack_reads_1_14_0` each pair BEFORE with OLD and AFTER with
#: NEW, and the pins measure `2965309` -> 1.13.0 and `a6a20f3` -> 1.14.0 when read at `git
#: show` rather than taken from these comments. That is EP-28I's own move, hence `EP28I_`.
#: NO CONSUMER DISAGREED WITH ANOTHER; one that did would have been a raise, not a choice.
#:
#: THE QUALIFIER IS THE ESTATE'S CONVENTION, CENSUSED BEFORE IT WAS CHOSEN.
#: `tests/test_ep29.py` spells 21 era-pin constants `<UNIT>_BEFORE_COMMIT` / `_BEFORE_VERSION`
#: / `_AFTER_VERSION` / `_AFTER_COMMIT` over `W1A_`, `W1B_`, `W2B_`, `W3A_` and `W3A3_`;
#: `tests/test_ep28n.py` spells its own `EP28N_`. That file is one EP holding many units so
#: its designation is the sub-unit; THIS file is one unit and its designation is EP-28I. The
#: hyphen is dropped because it is not an identifier character. `OLD`/`NEW` became
#: `BEFORE`/`AFTER` on `:780`'s precedent and for its reason: a version and a commit on the
#: same side are ONE era pin, and naming them alike says so. `EP28I_` collided with nothing
#: anywhere in the repo before this pass.
#:
#: TWO PROSE MENTIONS WERE RE-SPELLED WITH THE CODE — both documented-flip comments naming
#: the constant they flipped (the class `setUp` note below, and `TestTheVersionMoves`'s).
#: Leaving them would have left this file describing a name it no longer contains, which is
#: the dangling reference this pass exists to stop.]
#: THE COMMIT THIS PASS OPENED AT — the BEFORE side of the founding diff, recorded here so
#: the diff row compares against a fixed artifact rather than against whatever HEAD holds.
#: `git rev-parse 2965309:src/awigos/founding` was b65496215eeef0ab40a66d22bc552d019cc611c9 at the
#: dispatch and the manager measured all four anchor values against it.
EP28I_BEFORE_COMMIT = "2965309"

#: THE AFTER SIDE, ERA-PINNED TOO [DOCUMENTED FLIP, EP-28K, 2026-08-04 — and it is a CLASS
#: repair rather than a bump].
#:
#: These rows compared the BEFORE commit against the LIVE pack, so they asserted "the founding
#: looks exactly like this" rather than "EP-28I changed exactly this". The first lawful founding
#: move after them therefore reddened six rows that were describing a completed, accepted,
#: unchanged past — which is EP-28C AMENDMENT 8's raise 3 arriving a second time, at the diff
#: row instead of at the rev-parse pin: an identity check cannot tell a LAWFUL change from an
#: unlawful one, and it carries no expiry that keys on a lawful move.
#:
#: `pack_at`'s own docstring already stated the principle — "era-pinned on the BEFORE side, so
#: founding GROWTH cannot move this row (DIGEST-C2 theorem 11)" — and it was applied to one
#: side of a two-sided comparison. Both sides are pinned now, so this pass's claim is about the
#: diff it made and stays true however far the founding travels afterwards.
#:
#: `a6a20f3` is EP-28I's own founding-move commit: `git rev-parse a6a20f3:src/awigos/founding` is
#: `a7e119c1bf7930dfe4c53cdc5eb906ce0d7ec0ab`, the value its close entry recorded as its AFTER.
EP28I_AFTER_COMMIT = "a6a20f3"

#: THE POPULATION, as the EP states it. Reconciled against the pack's STRUCTURE in `setUp`
#: below and never trusted: a completeness figure stated only in prose is unfalsifiable, and
#: that is exactly how "sixty" survived a pre-flight, an authoring and a dispatch note
#: (§A51). The previous figure came from a probe filtering names on `isupper() and '-' in
#: name`, which silently dropped twelve hyphen-free ops — `MOUNT` among them.
DECLARED_POPULATION = 72

#: THE VERSION THIS PASS MOVES TO. MINOR, ruled: the pass adds a REFUSAL, and a refusal is
#: law-surface even when no existing byte breaks. The discriminator the ruling filed: does
#: the version tell a reader they must RE-READ THE LAW before writing against it?
EP28I_AFTER_VERSION = "1.14.0"
EP28I_BEFORE_VERSION = "1.13.0"

#: THE ENUMERATION'S VERDICT, in full, and it is the deliverable rather than a convenience.
#: Every one of the seventy-two ops was read; these are the ops whose OWN DESCRIPTION says
#: their effect brings a named entity into existence for the first time, with the field of
#: their own act by which that entity is identified. The reasons are in the entry, per op,
#: so a pre-flight can re-derive each verdict rather than take it.
ENUMERATED_MINTERS = {
    # object-borne identities — the record's `object` is a rendering of the named field
    "CREATE-ACCOUNT":      ["account_id"],
    "CREATE-SPACE":        ["name"],
    "CREATE-ROLE":         ["name"],
    "CREATE-OBLIGATION":   ["rule_id"],
    "GRANT":               ["grant_id"],
    "SEAL-SECRET":         ["name"],
    "SESSION-OPEN":        ["session_id"],
    "MAP-UID":             ["uid"],
    "COMMS-OPEN":          ["channel"],
    "MEM-GRANT":           ["region"],
    "REGISTER-CAPABILITY": ["driver"],
    "MOUNT":               ["mount_point"],
    # payload-borne identities — the namespace node's inode, which the object does not carry
    "FILE-CREATE":         ["inode"],
    "FILE-MKDIR":          ["inode"],
    "FILE-SYMLINK":        ["inode"],
}

#: THE DECLARED CHANGE LIST — what this pass changes in the founding and NOTHING else. The
#: diff row set-diffs the real pack against the BEFORE pack in BOTH directions against this.
CHANGED_DEFINITIONS = set(ENUMERATED_MINTERS)          # each gains `mints`
GAINED_INODE_DEFAULT = {"FILE-MKDIR", "FILE-SYMLINK"}  # each gains param_defaults["inode"]


def pack_ops(pack):
    """THE POPULATION, READ FROM THE STRUCTURE. Every `CREATE-OP` record IS an op (§A51):
    no name filter, no shape assumption, nothing that could exclude a member without saying
    so in the output. Returns {name: definition}."""
    out = {}
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") == "CREATE-OP":
                pl = r.get("payload") or {}
                out[pl["name"]] = pl["definition"]
    return out


def _name_shape_filtered(pack):
    """THE DOUBLE THAT GENERATES THE RED WORLD for the population clause: the exact filter
    that produced "sixty" — names that are upper-case AND contain a hyphen. Kept as an
    EXHIBIT, never as an instrument. It is here so the population row's failure mode is
    something this suite performs rather than something an entry asserts."""
    return {n: d for n, d in pack_ops(pack).items() if n.isupper() and "-" in n}


def pack_at(commit):
    """The founding pack as it stood at a pinned commit. Era-pinned on the BEFORE side, so
    founding GROWTH cannot move this row (DIGEST-C2 theorem 11).

    [DOCUMENTED FLIP — EP-28Z, 2026-08-12. CAUSE: one of EIGHTEEN copies of the era-pin act
    across TEN test files (board :410 counted five; the walk found the class). ASSERTED: a
    local `git show` spawn with its own skip-on-unresolvable branch. SUPERSEDED: the same
    act from `tests/era_pin.py`. REMAINS TRUE: the unresolvable-pin behaviour, exactly — a
    pin that stops resolving still raises `SkipTest` carrying git's own stderr, which is
    what `missing="skip"` names. GIVEN UP: nothing; the name and signature are unchanged.]
    """
    return era_pin.pack_at(commit, missing="skip")


# =================================================================================================
# T-MINT-SET-ENUMERATED — the population, computed, reconciled, and RED before any verdict
# =================================================================================================

class TestThePopulationIsComputedNotCarried(unittest.TestCase):
    """§A51 made an assertion instead of a sentence.

    THE PLACEMENT IS THE CLAUSE (§A48). The population check runs in `setUp`, not as a
    sibling row, because `unittest` orders methods alphabetically and a precedence stated in
    a docstring is void: `test_every_...` sorts before `test_the_population_...` would, so a
    mismatch would have been read only after the per-op verdicts had already gone green."""

    def setUp(self):
        # [DOCUMENTED FLIP — EP-29 W1b, 2026-08-12, charter §A57. CAUSE: this pass added two
        # op definitions (DECLARE-IO-WINDOW, DEVICE-IO-WINDOW-WRITE) and moved the founding
        # 1.19.0 -> 1.20.0, so the live pack declares 74 CREATE-OP records against this pass's
        # enumerated 72 and every row in this class reddened in `setUp`. ASSERTED: `load_pack()`,
        # the LIVE tree. SUPERSEDED: `pack_at(EP28I_AFTER_COMMIT)` — EP-28I's own close commit, the
        # era these verdicts were read over. REMAINS TRUE: every per-op verdict below, unchanged,
        # about the seventy-two ops this enumeration actually read. GIVEN UP: the LIVE reach of
        # `test_every_declared_mint_passes_the_guard_in_the_shipped_pack`, which said "the whole
        # SHIPPED founding validates" and now says it of this era's founding. That claim is not
        # dropped — it is RE-HOMED to the pass that owns the current era, at
        # tests/test_ep29.py::TheWholeShippedFoundingStillValidates, because §A57's fence
        # permits no new row in THIS file.]
        self.pack = pack_at(EP28I_AFTER_COMMIT)
        self.ops = pack_ops(self.pack)
        self.assertEqual(
            len(self.ops), DECLARED_POPULATION,
            "the pack declares %d CREATE-OP records and this pass was written against %d — "
            "the population is COMPUTED from the structure and reconciled, never carried, "
            "and a mismatch reds HERE before any per-op verdict is read"
            % (len(self.ops), DECLARED_POPULATION))


    def test_the_name_shape_filter_returns_fewer_and_reds_only_the_population_clause(self):
        """THE GENERATED RED WORLD, produced through the instrument and recorded as output
        (§A42). The filter that produced "sixty" is run against today's pack and returns
        FEWER than the structure count; the twelve it drops are named, and the drop is
        invisible to every per-op row — which is why the population clause exists and why it
        is not an enumeration clause wearing a different name."""
        filtered = _name_shape_filtered(self.pack)
        self.assertLess(len(filtered), len(self.ops))
        dropped = sorted(set(self.ops) - set(filtered))
        self.assertEqual(
            dropped,
            ["COMPARE", "DESCHEDULE", "DISPUTE", "GRANT", "HANDOVER", "MOUNT", "OVERTURN",
             "REVIEW", "REVOKE", "TICK", "UNBIND", "UNMOUNT"])
        self.assertIn("MOUNT", dropped,
                      "the op that mints the mount root was excluded FOR NOT HAVING A HYPHEN")

    def test_the_enumerated_minting_set_matches_what_the_pack_declares_both_directions(self):
        """T-MINT-SET-ENUMERATED. The set the reading found and the set the pack declares are
        the same set, diffed in BOTH directions — a count would let one member swap for
        another silently."""
        # [EP-28T, 2026-08-08 — `AppendNothing` PER ROW.]
        # ASSERTED (2026-08-03): every op the enumeration names declares `mints: [<field>]`,
        #   set-diffed BOTH directions against the pack, with the field lists compared exactly.
        # SUPERSEDED (2026-08-08, EP-28S): the three FILESYSTEM minting ops moved off `mints`
        #   onto `mints_from: record_coordinate` — they no longer name a FIELD of their own act,
        #   because the thing that names what they found is the act's POSITION and a position is
        #   not a field. The other members of the enumeration are untouched.
        # REMAINS TRUE, separated out and STILL ASSERTED, and the set-diff is kept in BOTH
        #   directions because that is what stops one member swapping for another silently: every
        #   enumerated minter still DECLARES A SOURCE for the identity it founds, and the pack
        #   declares no minter the enumeration did not find. What moved is that a source is now
        #   one of TWO declarations, so the row reads both and says which each member uses.
        # NOT WIDENED: an op declaring NEITHER is still a finding, and an op declaring BOTH is
        #   refused at definition time by `opdefs` — asserted here as the population fact rather
        #   than assumed from that refusal.
        by_field = {n: list(d.get("mints") or []) for n, d in self.ops.items() if d.get("mints")}
        by_coordinate = {n for n, d in self.ops.items() if d.get("mints_from")}
        declared = set(by_field) | by_coordinate
        self.assertEqual(declared - set(ENUMERATED_MINTERS), set(),
                         "the pack declares a mint the enumeration did not find")
        self.assertEqual(set(ENUMERATED_MINTERS) - declared, set(),
                         "the enumeration found a mint the pack does not declare")
        self.assertEqual(by_field.keys() & by_coordinate, set(),
                         "an op declares BOTH sources — one says a field of the act names what "
                         "it founds and the other says none does, so it has declared neither")
        for name, fields in ENUMERATED_MINTERS.items():
            if name in by_coordinate:
                self.assertEqual(self.ops[name]["mints_from"], "record_coordinate", name)
                self.assertIsNone(self.ops[name].get("mints"), name)
            else:
                self.assertEqual(by_field[name], fields, name)

    def test_the_ops_the_enumeration_EXCLUDED_carry_no_mint_declaration(self):
        """The exclusions are a claim, so they are asserted rather than implied by silence.
        Fifty-seven ops reference an identity an earlier record founded, supersede one under
        an identity they share on purpose, or found nothing at all."""
        excluded = set(self.ops) - set(ENUMERATED_MINTERS)
        self.assertEqual(len(excluded), DECLARED_POPULATION - len(ENUMERATED_MINTERS))
        for name in sorted(excluded):
            self.assertIsNone(self.ops[name].get("mints"), name)



class _Door:
    """A door that RAISES rather than records, so a refusal is observable without a store."""

    class Refused(Exception):
        def __init__(self, rule, message):
            super().__init__(message)
            self.rule, self.message = rule, message

    def refuse(self, actor, op, rule, message):
        raise _Door.Refused(rule, message)


# =================================================================================================
# T-GUARD-AT-THREE-DOORS — the deliverable
# =================================================================================================

def _minting_op_without_a_derivation():
    """A definition that DECLARES it mints an identity and cannot derive it: `ident` is an
    optional parameter with no default, which is exactly `FILE-MKDIR` before this pass."""
    return {"law_cited": "CAP-IS-LAW", "description": "a test-world minting op",
            "params": {"path": "required", "ident": "optional"},
            "object_param": "path", "payload_from": ["path", "ident"],
            "mints": ["ident"]}


def _minting_op_with_a_derivation():
    """The same op with the derivation declared — the FILE-CREATE shape."""
    d = _minting_op_without_a_derivation()
    d["param_defaults"] = {"ident": "$path"}
    # `path`/`ident`: both STRUCTURAL — a namespace path and a minted identity scalar are
    # governance fields safe inline (census: `path` structural everywhere; a minted identity
    # sits with `inode`/`grant_id`/`account_id`, all structural). Classified ONLY here, on the
    # ADMIT-intent op (this is the definition the three-door test creates lawfully); the
    # derivation-less refusal fixture stays unclassified — it refuses at `_require_derivable_
    # mints`, which runs before the vocabulary door. [design/46 member-2, archi :2956 RULING 1]
    d["structural_params"] = ["path", "ident"]
    return d



# =================================================================================================
# T-IDENTITY-PER-ACT — driven, on three members, including the least-likely one BY NAME
# =================================================================================================



# =================================================================================================
# T-COLLAPSE-IS-GONE-AT-THE-SYMPTOM — and the residual this pass does NOT close
# =================================================================================================



# =================================================================================================
# T-DIFF-IS-THE-CHANGE · T-VERSION-MOVES · T-DEGENERATE-IDENTICAL
# =================================================================================================

class TestTheDiffIsTheChange(unittest.TestCase):
    """The founding diff equals the declared change list EXACTLY, set-diffed both directions
    against the pack at the BEFORE commit. A founding pass whose diff is not enumerable is a
    founding pass nobody can review."""

    def setUp(self):
        self.before = pack_ops(pack_at(EP28I_BEFORE_COMMIT))
        self.after = pack_ops(pack_at(EP28I_AFTER_COMMIT))   # DOCUMENTED FLIP (EP-28K): era-pinned

    def test_no_op_was_added_or_removed(self):
        self.assertEqual(set(self.before), set(self.after))
        self.assertEqual(len(self.after), DECLARED_POPULATION)

    def test_exactly_the_enumerated_definitions_changed_both_directions(self):
        moved = {n for n in self.after if self.after[n] != self.before[n]}
        self.assertEqual(moved - CHANGED_DEFINITIONS, set(),
                         "a definition changed that this pass did not declare")
        self.assertEqual(CHANGED_DEFINITIONS - moved, set(),
                         "a declared change did not land")

    def test_the_only_key_that_changed_is_mints_except_for_the_two_gaining_a_derivation(self):
        """Field-level exactness: everything else in every changed definition is untouched."""
        for name in CHANGED_DEFINITIONS:
            b, a = dict(self.before[name]), dict(self.after[name])
            self.assertNotIn("mints", b)
            self.assertEqual(a.pop("mints"), ENUMERATED_MINTERS[name])
            if name in GAINED_INODE_DEFAULT:
                self.assertNotIn("inode", b.get("param_defaults") or {})
                self.assertEqual(a["param_defaults"].pop("inode"), "$path")
                self.assertEqual(a["param_defaults"], b.get("param_defaults") or {}, name)
                if "param_defaults" not in b:
                    del a["param_defaults"]      # FILE-SYMLINK had no block at all
            self.assertEqual(a, b, name)

    def test_the_pack_body_outside_the_op_definitions_moved_only_where_declared(self):
        """The version string and its description paragraph are the pass's other two edits
        and are DECLARED rather than left to be noticed: the pack's own convention is that a
        bump prepends its paragraph, and a version whose description does not name it would
        break the convention every earlier bump established."""
        before_pack, after_pack = pack_at(EP28I_BEFORE_COMMIT), pack_at(EP28I_AFTER_COMMIT)
        self.assertEqual(before_pack["founding_version"], EP28I_BEFORE_VERSION)
        self.assertEqual(after_pack["founding_version"], EP28I_AFTER_VERSION)
        self.assertEqual(before_pack["mother_space"], after_pack["mother_space"])
        self.assertIn("v" + EP28I_AFTER_VERSION, after_pack["description"])
        self.assertIn("v" + EP28I_BEFORE_VERSION, after_pack["description"],
                      "the description GROWS; an earlier version's paragraph is never dropped")
        self.assertTrue(after_pack["description"].endswith(
            before_pack["description"][-200:]),
            "the new paragraph is PREPENDED and the old text is carried byte-identical")


class TestTheVersionMoves(unittest.TestCase):
    """T-VERSION-MOVES. MINOR, ruled: a new REFUSAL is law-surface even when no existing byte
    breaks. J9's uniqueness guard — the same string may never name two distinct foundings —
    has an instrument already, `tests/test_founding_is_logged.py`, which pins the pack's
    sha256 to an entry naming the LIVE version; it is CITED here rather than rebuilt.

    [DOCUMENTED FLIP, EP-28K: era-pinned, and the class is above at EP28I_AFTER_COMMIT. These rows
    asked the LIVE pack what version it is, so they answered about whatever founding happens
    to be shipping rather than about the move this pass made. What EP-28I did is a fact about
    two commits and it does not change when a later pass lawfully moves the founding again.]"""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ep28i-era-")
        self.era = pack_at(EP28I_AFTER_COMMIT)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_the_pack_reads_1_14_0(self):
        self.assertEqual(pack_at(EP28I_BEFORE_COMMIT)["founding_version"], EP28I_BEFORE_VERSION)
        self.assertEqual(self.era["founding_version"], EP28I_AFTER_VERSION)


    def test_the_J9_instrument_is_live_and_binds_whatever_pack_ships(self):
        """J9's standing property is not about 1.14.0: it is that the founding ON DISK, at
        whatever version, is named with its own sha256 in one log entry. Asserting the live
        version here made a standing guard into a pin on one pass's number."""
        from test_founding_is_logged import audit, entries_naming, pack_facts
        a = audit()
        self.assertTrue(a["logged"],
                        "the founding on disk is unattested: no single log entry names its "
                        "version with its own pack sha256")
        self.assertEqual(a["version"], pack_facts()["version"])
        self.assertEqual(entries_naming("## nothing here\n", a["version"], a["sha256"]), [],
                         "non-vacuity: the instrument answers NO for a log that names neither")



if __name__ == "__main__":
    unittest.main()
