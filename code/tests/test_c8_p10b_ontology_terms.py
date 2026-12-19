# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-test · OS-architecture vocabulary
# (the founding record's first row, a known-answer self-test of the record's hash encoding read at every
# waking, a founded vocabulary row, a founded rule with its refusal at the relation-row step). NON-GOAL: no
# offensive capability of any kind — every assertion proves design/56 v0.56 B11 by FUNCTION: the first row
# names the four primitives it is written in, the ontology's Part 1 terms enter as one information row, and a
# relationship whose two ends are one thing at one time is refused by name. Full declaration:
# SCOPE-STATEMENT.md.
"""C8 P10b — THE ONTOLOGY TERMS FOUNDED AT GENESIS (design/56 v0.56 B11 + §7 P10; archi :4947, :5021, :5022;
plan planning/exec/C8-P10b-ONTOLOGY-TERMS-FOUNDED-AT-GENESIS.md, frozen sha256 e53510e1…, countersigned archi
:5027, dispatched mgr :5053).

HOW the plan's words land on this code (each derived from a file, not invented):
  * the four primitives ride the FIRST row's own payload (FOUND-STORE kept first, `ground` kept, every
    by-action reader untouched): `hash_scheme` (digest AND encoding, with a known-answer value whose three
    key orders — as written, alphabetical, canonical — all differ, so an encoding that orders keys any other
    way moves its hash), `row_order` (the append position is the order; the CLOCK is carried INSIDE it as a
    recorded observation, never a fifth primitive — archi :4947 (2)), `act_shape` (the four places AND the
    rule citation), `key_binding` (the binding AND its signature scheme, kernel/crypto.py's tag).
  * the wake reads the declared scheme: kernel.boot._wake_constitution recomputes the known answer when the
    field is present; a world whose first row lacks it (every older version) reads exactly as before.
  * the Part 1 terms are ONE category_pack information row `pack:ontology-terms` in a new step
    `02b-ontology` after the boot actors, asserted by PC_RUNTIME so the founding prefix stays contiguous.
  * the owner's two-ends law is founded as `REL-LAW-TWO-ENDS` (vocabulary row first, rule row second, same
    step) and its refusal is a gate step beside the containment bar, keyed on the DERIVED ROW (a payload
    carrying subject, object and a geometry), so any op minting a relation row meets it; it runs before the
    loop test and binds only a world whose record carries the rule.

  A1  the first row names its primitives; canonical_hash(known_answer.value) == known_answer.hash.
      PLANT: a scratch pack whose known-answer hash is altered -> the A1 reading reds.
  A2  the wake proves against it: a first row whose known answer disagrees with the running encoding (an
      altered hash, or the encoder monkeypatched to order keys by their text) is refused by name; the real
      world wakes; a first row without the field reads exactly as before. PLANT: the wake reader removed.
  A3  the terms row: category_packs()["ontology-terms"]["levels"] == the 23 Part 1 ids read from
      design/59-ontology/ontology.json; definitions keyed by levels, each the ontology note verbatim; the
      relationship sentence design/56 B11 verbatim. PLANT: a scratch pack without the row.
  A4  the founding prefix holds: founding_prefix_end() == the last founded seq; the anchors unchanged.
      PLANT: the terms row asserted by another actor -> the prefix closes early.
  A5  the two-ends refusal: subject == object refused citing REL-LAW-TWO-ENDS for AD, IN, NS, EM, a refusal
      row on the record; two different ends admitted as today; a containment self-edge between established
      actors refused ONCE, by the new rule; a world founded without the rule row: the arm stands aside.
      PLANT: the arm removed -> the self-relation admits.
  A6  TICK-POLICY and FS-LAW-MOUNT re-worded as requirements, meaning unchanged, ids unchanged.
  A7  the founding moved by exactly this (both sides git-pinned, the §A57 era-pin act): record 1's four
      fields, the new step's two rows, the two texts, the version bump; records 238 -> 240; CREATE-INFO +1,
      CREATE-RULE +1; op-population 97, OP_CHECKS 19, ATTESTED 88.

RUNNER OF RECORD (per-module): PYTHONPATH=src:tests python3 -m unittest tests.test_c8_p10b_ontology_terms -v
"""

import contextlib
import copy
import json
import os
import shutil
import sys
import tempfile
import unicodedata
import unittest
from collections import Counter
from collections.abc import Mapping

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

import era_pin                                                        # noqa: E402

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ONTOLOGY_JSON = os.path.join(REPO, "design", "59-ontology", "ontology.json")
DESIGN_56 = os.path.join(REPO, "design", "56-CAMPAIGN-8-ACTOR-DIMENSIONS-AND-THE-LOAD-ACT.md")

TERMS_PACK = "ontology-terms"
TERMS_OBJECT = "pack:" + TERMS_PACK
TWO_ENDS = "REL-LAW-TWO-ENDS"
NEW_STEP = "02b-ontology"
PRIMITIVES = ("hash_scheme", "row_order", "act_shape", "key_binding")
GEOMETRIES = ("AD", "IN", "NS", "EM")

TICK_TEXT = "the timer-tick input class shall be admitted only as recorded sensor arrivals (clock-as-sensor)"
MOUNT_TEXT = ("mount rules are LAW: attaching, configuring, or detaching a filesystem must be a recorded, "
              "authorized amendment to the namespace (design/10 §6, the mount rows).")


# ---- reading the definitive sources (never a copy held here) -------------------------------------------

def _part1():
    """design/59's Part 1 terms, in ontology.json order: [(id, note)]."""
    with open(ONTOLOGY_JSON, encoding="utf-8") as f:
        terms = json.load(f)["terms"]
    return [(t["id"], t["note"]) for t in terms if t.get("section") == "Part 1"]


def _b11():
    """design/56's B11 row, the owner's two sentences' verbatim source."""
    with open(DESIGN_56, encoding="utf-8") as f:
        rows = [line for line in f if line.startswith("    B11.")]
    assert len(rows) == 1, "design/56 carries exactly one B11 row"
    return rows[0]


# ---- worlds ------------------------------------------------------------------------------------------



def _step(pack, name):
    rows = [s for s in pack["steps"] if s["step"] == name]
    assert len(rows) == 1, (name, len(rows))
    return rows[0]


def _drop_row(pack, obj):
    st = _step(pack, NEW_STEP)
    n0 = len(st["records"])
    st["records"] = [r for r in st["records"] if r.get("object") != obj]
    assert len(st["records"]) == n0 - 1, (obj, n0)
    return pack



def _refusals(store):
    return [e for e in store.all() if e.get("action") == "op-refused"]


# ---- the acceptance readings (each returns its problems; [] is green) ---------------------------------



def _terms_problems(store, views):
    """A3 — the terms row, read off the record and the pack fold, against design/59 and design/56."""
    out = []
    ids = [i for i, _n in _part1()]
    packs = views.category_packs()
    if TERMS_PACK not in packs:
        return ["no %s pack in the vocabulary fold" % TERMS_PACK]
    if list(packs[TERMS_PACK]["levels"]) != ids:
        out.append("levels %r != Part 1 ids %r" % (list(packs[TERMS_PACK]["levels"]), ids))
    rows = [e for e in store.by_action("CREATE-INFO") if e.get("object") == TERMS_OBJECT]
    if len(rows) != 1:
        return out + ["%d rows name %s" % (len(rows), TERMS_OBJECT)]
    p = rows[0]["payload"]
    defs = p.get("definitions") or {}
    if list(defs.keys()) != ids:
        out.append("definitions keys != levels")
    for i, note in _part1():
        if defs.get(i) != note:
            out.append("definition of %s is not the ontology note verbatim" % i)
    rel = p.get("relationship") or ""
    if not rel or rel not in _b11() or "AT THE EXISTENCE LEVEL" not in rel or "Venn2" not in rel \
            or "content comparisons of fields" not in rel:
        out.append("the relationship sentence is not design/56 B11's verbatim")
    if p.get("source") != "design/59 Part 1; design/56 v0.56 B11":
        out.append("source %r" % (p.get("source"),))
    return out



# =========================================================================================================
# A2 — THE WAKE PROVES AGAINST IT
# =========================================================================================================
def _alter_known_answer_hash(rec):
    rec["payload"]["hash_scheme"]["known_answer"]["hash"] = "sha256:" + "f" * 64


def _strip_scheme(rec):
    rec["payload"].pop("hash_scheme", None)



# =========================================================================================================
# A5 — THE TWO-ENDS REFUSAL
# =========================================================================================================
_PLANT_OP = "PLANT-RELATION-ROW"


def _register_plant(gate):
    """A native op (no definition, never the interpreter) minting a relation-shaped row: the arm is keyed on
    the derived row, so it meets this op exactly as it meets CREATE-RELATIONSHIP (the VT-2b one-home idiom)."""
    def _handler(actor, params):
        return {"actor": actor, "action": _PLANT_OP, "object": params.get("subject"),
                "rule_cited": "CAP-IS-LAW",
                "payload": {"subject": params.get("subject"), "object": params.get("object"),
                            "geometry": params.get("geometry")}}
    gate.register(_PLANT_OP, {"params": {}, "rules": ["CAP-IS-LAW"]}, _handler)



# =========================================================================================================
# A7 — THE FOUNDING MOVED BY EXACTLY THIS (two git-pinned artifacts, the §A57 era-pin act)
# =========================================================================================================
# Both sides are HISTORICAL artifacts pinned by commit (the test_ep14 ruling-1(a) reasoning): a later founding
# move changes the live pack and never this comparison. Each pin was checked by the pack blob's own sha256 at
# the pinning (base 5d789cb0…, after = this unit's final mint), never by the version number (board :410).
BASE_REV = "ece9358c2d170ab82fc6906ff44150548c0f5298"    # the autosync commit that landed the 1.61.0 pack
AFTER_REV = "3ea187b71ac042a3bdd720c5662d830ef9e3f751"   # the autosync commit that landed this unit's 1.62.0 pack
VERSION_MOVE = "1.61.0 -> 1.62.0"


class TestA7TheFoundingMovedByExactlyThis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if AFTER_REV is None:
            raise AssertionError("the after-commit is not pinned yet")
        cls.base = era_pin.pack_at(BASE_REV, missing="assert")
        cls.after = era_pin.pack_at(AFTER_REV, missing="assert")

    def test_the_version_moved_one_minor(self):
        old, new = VERSION_MOVE.split(" -> ")
        self.assertEqual((self.base["founding_version"], self.after["founding_version"]), (old, new))
        self.assertTrue(self.after["description"].startswith("v" + new + " ("))
        self.assertTrue(self.after["description"].endswith(self.base["description"]))



if __name__ == "__main__":
    unittest.main()
