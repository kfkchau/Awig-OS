"""C8 P0a-iii -- THE IDENTITY TOKEN (planning/exec/C8-P0a-iii-THE-IDENTITY-TOKEN.md, frozen sha256
90cffbb5...; archi :5237 (nine leaves, one shape), :5238 (per-leaf derived salts), countersign :5243,
dispatch mgr :5424).

Named in the plan before code, landed here as regression tests (charter: every verification probe lands as
a regression test). `bridge.identity_token` computes a Merkle root over an actor's PLACE (the six design/65
readings, `kernel.views.Views.place_of`) and its three identity rows (establishment, install, bound key) --
NINE LEAVES, ONE FROZEN SHAPE. `pack:place-unread-names` founds the closed by-name vocabulary place_of's own
unread answers (and the two row-absence names) are checked against, through the one membership computer
(`kernel.opdefs.membership_refusal("unread-names", ...)`), beside the axis: kind C8-P0a-i already founded.

  A0  THE REACH: the founding counts (op-population 97, OP_CHECKS 19 unchanged; ATTESTED_MEMBERS 88 -> 89),
      `views.category_packs()` carrying the new pack, and every P0a-ii A1 kind marked token / no token by
      name (owner, a human account and an installed program/ai carry a token; a never-installed program, an
      unclassed established account with no acts, and a bare name do not carry one all six axes decided --
      P0a-ii's `no arrivals yet`/`no declared class` arms still build a token, since only a WHOLE-PLACE
      by-name short-circuit -- bare name, never installed -- withholds one).
  A1  NINE LEAVES, ONE SHAPE: the owner, a human account, an installed program and an installed ai each get
      exactly nine leaves at the same nine paths; the hardware leaf's value is the founded unread name; a
      human's `rows/install` is the founded absence name `no install row`; an unread value outside the
      founded pack is refused by name through the membership computer (PLANT). A never-installed program and
      a bare name get no token, by name.
  A2  ONE REVEAL DISCLOSES ONE READING: an inclusion proof for `place/category` verifies against the token;
      hashing every sibling axis's every founded value under the revealed salt, and under no salt, matches NO
      sibling leaf hash in the tree. PLANTS (L19): (a) one shared salt across every axis lets the revealed
      salt enumerate a sibling; (b) no salts at all lets a sibling enumerate without any reveal.
  A3  THE WIDEST REVEAL IS STATED: the establishment leaf's hash IS the seed every axis salt derives from --
      asserted as the documented cap (:5238 (i)), not a defect.
  A4  WORDS COST NOTHING; READINGS MOVE THE TOKEN: a scratch world whose familiar-names row adds a word over
      an existing region yields a byte-identical token; a classify act moving an actor's band moves its
      category/tags leaves and its token, with only the classify act itself appended to the record; the token
      computed twice over one record is byte-identical and no record carries a token.
  A5  LAYERING: no module under src/awigos/kernel/ names identity_token; ATTESTED_MEMBERS carries the new module and
      stays sorted; the count reads 89.
  A6  THE FOUNDING MOVES BY EXACTLY THIS: one new step carrying the one new CREATE-INFO
      (pack:place-unread-names); PLACE-LAW-FROZEN-LISTS's frozen_packs list grows by exactly one, a genesis
      edit to that SAME record (not a new record, not a live-world amendment); no earlier genesis record's
      own fields or POSITION moved (this unit only appends a new last step and edits one existing record's
      payload in place -- it never inserts ahead of an existing record, so no later record's seq shifts);
      op-population and OP_CHECKS unchanged.

Host only: the hosted (Python) estate, no body, no guest, no boot.
"""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import era_pin                                                        # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# The commit immediately before this unit's first edit (0d9ef042e), driven by direct git-show: founding
# 1.69.0, pack sha256 67be39d5... -- the live base this dispatch stated. era_pin.pack_at freezes this era so
# A6 stays true forever, exactly as test_c8_p0a_i_axes_founded.py's AFTER_REV does for its own unit.
BASE_REV = "0d9ef042e23b2f14ace13437100ca80d0e20aa41"
# C8-P19b-FINGERPRINT-ii-b §A57 re-pin: this unit's OWN final state, driven by direct git-show, BEFORE
# C8-P19b-ii-b's founding moved the live pack past it (founding 1.70.0, pack sha256 db343d81...) -- the
# comment above already named this design; AFTER_REV completes it exactly as test_c8_p0a_i_axes_founded.py's
# AFTER_REV does for its own unit, so A6 stays true forever regardless of how many later foundings land.
AFTER_REV = "c062e85a9d4233cdac0a0349efbec5845c9c8642"
OLD_V, NEW_V = "1.69.0", "1.70.0"
NEW_STEP = "20-place-unread-names"
FREEZE_STEP = "19-actor-axes-and-familiar-names"
FREEZE_RULE = "PLACE-LAW-FROZEN-LISTS"

NINE_PATHS = {"place/category", "place/tags", "place/single-or-organisation", "place/seen", "place/ruled",
              "place/hardware", "rows/establishment", "rows/install", "rows/bound-key"}


def _base_pack():
    return era_pin.pack_at(BASE_REV, missing="assert")


def _after_pack():
    return era_pin.pack_at(AFTER_REV, missing="assert")



def _acts_for_itself(gate, actor, minted_id):
    """`actor` performs ONE act in its OWN name -- the P0a-ii fixture idiom, reused unchanged, so `ruled`
    reads `yes` rather than `no arrivals yet` for a fixtured actor that never itself acted."""
    gate.execute("CREATE-ACTOR", actor, {"actor_id": minted_id})



# ================================================================================================ A6
class A6TheFoundingMovesByExactlyThis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = _base_pack()

    def test_version_and_description_bump(self):
        pack = _after_pack()
        self.assertEqual(pack["founding_version"], NEW_V)
        self.assertTrue(pack["description"].startswith("v" + NEW_V + " (C8-P0a-iii"))
        self.assertTrue(pack["description"].endswith(self.base["description"]),
                        "the description must ACCUMULATE (prepend), never replace, the prior foundings' paragraphs")

    def test_exactly_one_new_last_step_carrying_exactly_the_one_new_record(self):
        pack = _after_pack()
        self.assertEqual([s["step"] for s in pack["steps"]],
                         [s["step"] for s in self.base["steps"]] + [NEW_STEP])
        step = [s for s in pack["steps"] if s["step"] == NEW_STEP]
        self.assertEqual(len(step), 1)
        rows = step[0]["records"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["action"], "CREATE-INFO")
        self.assertEqual(rows[0]["payload"]["name"], "place-unread-names")

    def test_the_freeze_rules_frozen_packs_list_grew_by_exactly_one(self):
        # C8-ACTOR-CLASSES-FROZEN (archi :5431/:5441) later adds ANOTHER pack (actor-classes) to the SAME
        # frozen_packs list -- reading the ever-moving `install.load_pack()` here (unlike every sibling
        # method in this class, which reads the FROZEN `_after_pack()`) made this test's "by exactly one"
        # claim expire the moment a later founding touched the same row, which is exactly what AFTER_REV
        # exists to prevent (the file's own design note above). Re-pointed to `_after_pack()` for
        # consistency with test_version_and_description_bump / test_exactly_one_new_last_step_.../
        # test_no_earlier_genesis_record_moved..., all three of which already use it.
        pack = _after_pack()
        base_step = [s for s in self.base["steps"] if s["step"] == FREEZE_STEP][0]
        base_freeze = [r for r in base_step["records"] if r["payload"].get("rule_id") == FREEZE_RULE][0]
        live_step = [s for s in pack["steps"] if s["step"] == FREEZE_STEP][0]
        live_freeze = [r for r in live_step["records"] if r["payload"].get("rule_id") == FREEZE_RULE][0]
        self.assertEqual(len(live_freeze["payload"]["frozen_packs"]) - len(base_freeze["payload"]["frozen_packs"]), 1)
        self.assertEqual(set(live_freeze["payload"]["frozen_packs"]) - set(base_freeze["payload"]["frozen_packs"]),
                         {"place-unread-names"})
        self.assertEqual(len(live_step["records"]), len(base_step["records"]),
                         "the freeze row's edit is IN PLACE -- no sibling record added to its own step")

    def test_no_earlier_genesis_record_moved_position_only_the_freeze_rows_payload_changed_in_place(self):
        base_recs = [r for s in self.base["steps"] for r in s["records"]]
        pack = _after_pack()
        live_recs = [r for s in pack["steps"] for r in s["records"]]
        self.assertEqual(len(live_recs) - len(base_recs), 1, "exactly one record appended")
        # every base record's POSITION carries the SAME record, except the one PLACE-LAW-FROZEN-LISTS row,
        # whose payload changed in place (frozen_packs +1, its text updated) but whose position is unmoved --
        # this unit only appends a new LAST step, so it never inserts ahead of an existing record and no
        # later genesis seq (mintable by append position, store.py's "total order, minted here") shifts.
        moved = [i for i, (b, a) in enumerate(zip(base_recs, live_recs)) if b != a]
        self.assertEqual(len(moved), 1, "more than one base-position record differs: indices %r" % moved)
        self.assertEqual(base_recs[moved[0]].get("payload", {}).get("rule_id"), FREEZE_RULE)
        # and the new record is the tail, not an insertion:
        self.assertEqual(live_recs[len(base_recs):], live_recs[-1:])



if __name__ == "__main__":
    unittest.main()
