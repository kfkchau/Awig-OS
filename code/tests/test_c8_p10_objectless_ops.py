"""C8-P10 SIBLING — THE FOUR OBJECT-LESS OPERATIONS DECLARE THEIR OBJECT, AND THE THREE STANDING THINGS ARE FOUNDED.

Plan: planning/exec/C8-P10-OBJECTLESS-OPS-DECLARE-OBJECT.md (second re-mint, sha256 c6c72ca1…; archi :5060 option (i),
:5062 riders, :5081 countersign). TICK, ACCEPT-SUCCESSION, REVOKE-SUCCESSION and HANDOVER were founded with no object
place, so every row they appended carried object None. Each now declares a constant `object_derive` naming what it acts
on (system:clock / system:succession / system:succession / system:root-authority), and the three things are founded
first as items (step 08d2-standing-items, three PC_RUNTIME CREATE-INFO rows of kind standing_item), so the record's
maker lookup answers the founding runtime for each: fixed by ROWS, never by a code special case.

  A1  each names its object (and the pack declares it).
  A2  the items are founded inside the founding prefix; creator_of == PC_RUNTIME before and after acts; REVIEW of each
      object by SYSTEM, bob and owner admitted.
  A3  the action-keyed readers answer the same across the two versions (canonical-hash equal).
  A4  the bind-less view seals re-key off None onto the three objects, pinned; exposure pinned beside them (alice's
      consumption listed in the new world, nothing in the base world) — intended, broader than one tick (:5081).
  A5  the P10a census method, re-run with the new info kind named, maps the four ops to [activity]-family terms and
      the three rows to [information].
  A6  the founding moved by exactly this (git-pinned base vs after).

Each in-suite control shows its check can fail (L19). Host only; nothing here reaches the guest.
"""

import contextlib
import copy
import importlib.util
import json
import os
import re
import sys
import tempfile
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

import era_pin  # noqa: E402

OBJECTS = {"TICK": "system:clock", "ACCEPT-SUCCESSION": "system:succession",
           "REVOKE-SUCCESSION": "system:succession", "HANDOVER": "system:root-authority"}
ITEMS = {"system:clock": "the clock the timer-tick sensor arrivals record",
         "system:succession": "the designation-acceptance pair the succession operations act on",
         "system:root-authority": "the root instruction authority HANDOVER passes"}
NEW_STEP = "08d2-standing-items"
AFTER_STEP = "08d-succession-ops"
RUNTIME = "PC_RUNTIME"

BASE_REV = "3ea187b71ac042a3bdd720c5662d830ef9e3f751"    # the autosync commit that landed the 1.62.0 pack (C8-P10b)
AFTER_REV = "ada10977ba54eb9550c49480c771186487fb5bbd"   # the autosync commit that landed this unit's 1.63.0 pack
VERSION_MOVE = "1.62.0 -> 1.63.0"

EVIDENCE = os.path.join(REPO, "planning", "evidence", "C8-P10-OBJECTLESS-OPS-DECLARE-OBJECT")
P10A_CENSUS = os.path.join(REPO, "planning", "evidence", "C8-P10a-ONTOLOGY-AND-GENESIS-CENSUS-SPIKE", "scratch",
                           "census.py")
P10_CENSUS = os.path.join(EVIDENCE, "census_p10.py")
ONTOLOGY_JSON = os.path.join(REPO, "design", "59-ontology", "ontology.json")


# ---- worlds ------------------------------------------------------------------------------------------------------



def _base_pack():
    return era_pin.pack_at(BASE_REV, missing="assert")



def _without_object(pack, name):
    p = copy.deepcopy(pack)
    for s in p["steps"]:
        for r in s["records"]:
            if r["action"] == "CREATE-OP" and r["payload"]["name"] == name:
                r["payload"]["definition"].pop("object_derive", None)
    return p


def _unbound(pack):
    """C8-P10c: the pack WITHOUT its pack:ontology-terms row — an older-world founding the term question does not
    bind. The object-less definitions this file compares (the base era, the TICK control) are exactly what the op
    door now refuses in a bound world (an activity names its object); founded unbound, they found as they did,
    and the comparison they carry is unchanged (the terms row is read by no reader these tests measure)."""
    p = copy.deepcopy(pack)
    for s in p["steps"]:
        s["records"] = [r for r in s["records"] if r.get("object") != "pack:ontology-terms"]
    return p


def _without_items(pack):
    p = copy.deepcopy(pack)
    p["steps"] = [s for s in p["steps"] if s["step"] != NEW_STEP]
    return p



def _h(s):
    import hashlib
    return hashlib.sha256(s.encode()).hexdigest()



def _bindless_views(store):
    """The founded views whose pack content is the latest-per-object filter fold over every record: no bind and an
    empty trigger (crossing.pack_content's second shape)."""
    out = {}
    for e in store.by_action("CREATE-VIEW"):
        p = e.get("payload") or {}
        if p.get("kind") == "view_definition" and not p.get("bind") and not p.get("when"):
            out["view:%s" % p["name"]] = "view:%s@%d" % (p["name"], e["seq"])
    return out



class _FlatNamesForFrozenScripts:
    """AWIG-RENAME-BULK: a FROZEN evidence script (planning/evidence/..., never edited) imports the source folders by their old flat names
    (`from founding import install`, `from kernel import opdefs`). While it loads, each awigos.<folder> module already imported is also
    visible under the flat name; the aliases are removed afterwards, so no flat name outlives the load."""
    _FLAT = ("body", "bridge", "founding", "hosting", "kernel", "observe", "subsystems")

    def __enter__(self):
        import importlib
        self.added = []
        for n in self._FLAT:
            try:
                importlib.import_module("awigos." + n)
            except ImportError:
                continue
        for name, mod in list(sys.modules.items()):
            if name.startswith("awigos.") and name.split(".")[1] in self._FLAT:
                flat = name[len("awigos."):]
                if flat not in sys.modules:
                    sys.modules[flat] = mod
                    self.added.append(flat)
        return self

    def __exit__(self, *exc):
        for flat in self.added:
            sys.modules.pop(flat, None)
        return False


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    with _FlatNamesForFrozenScripts():
        spec.loader.exec_module(mod)
    return mod


# ---- A1 ----------------------------------------------------------------------------------------------------------



# ---- A2 ----------------------------------------------------------------------------------------------------------



# ---- A3 ----------------------------------------------------------------------------------------------------------



# ---- A4 ----------------------------------------------------------------------------------------------------------

# A DATED TAKING, 2026-09-24, over the git-pinned after-pack's pack-exact world (build_kernel) and the fixed sequence
# (reader-delta's act script): the seal of the two bind-less views reader-delta names. It depends on the pinned pack,
# the sequence and pack_content's own code, never on the attested source bytes (see _spine_world). A unit that
# changes pack_content or the founding installer re-takes these and names the move.
PINNED_SEALS = {
    "view:1.1.1": "sha256:296ad9f08498ed1f3df46c870cd7173fd9f412177ab7d056f648582e3ba80de8",
    "view:4.1": "sha256:fee51811c7b7d40362d391a190bb2680506008e5c8e7d113d779c0f42a990c45",
}



# ---- A5 ----------------------------------------------------------------------------------------------------------

def _activity_family():
    with open(ONTOLOGY_JSON, encoding="utf-8") as fh:
        terms = {t["id"]: t for t in json.load(fh)["terms"]}

    def reaches(tid, seen=()):
        if tid == "activity":
            return True
        return any(reaches(p, seen + (tid,)) for p in terms.get(tid, {}).get("from_", []) if p not in seen)
    return {tid for tid in terms if terms[tid].get("section") == "Part 1" and reaches(tid)}



# ---- A6 ----------------------------------------------------------------------------------------------------------

class TestA6TheFoundingMovedByExactlyThis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if AFTER_REV is None:
            raise AssertionError("the after-commit is not pinned yet")
        cls.base = era_pin.pack_at(BASE_REV, missing="assert")
        cls.after = era_pin.pack_at(AFTER_REV, missing="assert")

    def test_the_version_moved_one_minor_with_a_head_paragraph(self):
        old, new = VERSION_MOVE.split(" -> ")
        self.assertEqual((self.base["founding_version"], self.after["founding_version"]), (old, new))
        self.assertTrue(self.after["description"].startswith("v" + new + " ("))
        self.assertTrue(self.after["description"].endswith(self.base["description"]))
        head = self.after["description"][:-len(self.base["description"])]
        for word in ("08d2-standing-items", "standing_item", "240 -> 243", "system:clock", "OP_CHECKS"):
            self.assertIn(word, head)



if __name__ == "__main__":
    unittest.main()
