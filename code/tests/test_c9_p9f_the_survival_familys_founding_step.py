# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-tests · OS-architecture
# vocabulary (a founding pack step that appends constitutional rule records and one policy row to a world's genesis,
# a founding version bump and the ledger entry that attests it, a reader of one policy value). Host-side only: no
# body, no guest boot. NON-GOAL: no offensive capability. Validate by reading and by the unit's own tests. Full
# declaration: SCOPE-STATEMENT.md.
"""C9-P9f-THE-SURVIVAL-FAMILYS-ONE-FOUNDING-STEP (planning/exec/C9-P9f-THE-SURVIVAL-FAMILYS-ONE-FOUNDING-STEP.md,
whole-file sha256 64b20fb205c2293a; archi countersign :6552 with forks F1, F2, F3 ruled; mtr orbit-clear :6554).
ONE founding step `28-survival-rows` of seven CREATE-RULE records, the bump 1.84.0 -> 1.85.0, and the reader of the
owner's switch.

  A1  THE STEP         `28-survival-rows` appended after `27-install-write-op`, exactly the seven records in order,
                       the owner's wording byte for byte; version 1.85.0; the description ACCUMULATES; the first 269
                       records are byte-equal to the old pack's.
  A2  A WORLD FOUNDS   a fresh world installs, chain ok, 1.85.0; the seven rules are active, the five never-list rows
                       constitutional, the switch "off"; the reader reads ON only after the owner's ordinary act and
                       OFF for "off", "ON", "true", 1 and a retired row; each constitutional row refuses amendment and
                       retirement; the chain verifies and a replay from the record reaches the same rule set.
  A3  THE READER       `Views.survival_switch` in a `# C9-P9f BEGIN/END` block after the P9b block, outside every closed
                       range the three p9 tests read; the marker census prints its key RECOGNISED; it writes nothing.
  A4  THE LEDGER       exactly ONE bump-attestation for 1.85.0 and the pack's sha; no new src member, body file or op;
                       this module has its census entry.

PLANTS (L19): a plant runs the SAME check function the real assertion runs, over a mutated copy of the real thing or
over a stand-in, and shows it red."""

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.join(REPO, "tools"))
sys.path.insert(0, HERE)

import era_pin                                                    # noqa: E402
import suite_classes                                              # noqa: E402

#: HEAD immediately before this unit's own edits (A0 (i), autosync 2026-10-07): founding 1.84.0, pack ddab5fe7,
#: 69 steps, 269 records.
BASE_REV = "62748329a4ebf73f5143a23365e7d86f1229b18e"
OLD_VERSION, NEW_VERSION = "1.84.0", "1.85.0"
PACK_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
LOG_PATH = os.path.join(REPO, "planning", "build", "BUILD-PROGRESS_v3.md")
VIEWS_PATH = os.path.join(REPO, "src", "awigos", "kernel", "views.py")
MODULE = "test_c9_p9f_the_survival_familys_founding_step"

STEP = "28-survival-rows"
SWITCH, ACT_RULE = "FULL-AUTO-LONGEVITY", "SURVIVAL-ACT-RECORDED"
NEVER = ["CONST-SURVIVAL-NO-HANDOVER", "CONST-SURVIVAL-NO-LAW-CHANGE", "CONST-SURVIVAL-NO-INVENTED-AUTHORITY",
         "CONST-SURVIVAL-NO-PERSON-OR-VAULT", "CONST-SURVIVAL-RECORDING-LAST"]
ORDER = [SWITCH] + NEVER + [ACT_RULE]
#: the owner's wording (design/63 lines 164-168 and its v0.26 clause), the plan's A1 text verbatim; a change is a stop.
TEXTS = {
    SWITCH: "no survival act is lawful unless this switch reads on; the owner sets it as a recorded act, at install or "
            "after, and the guardian reads it before any survival act",
    "CONST-SURVIVAL-NO-HANDOVER": "survival never hands the system to another body without the owner's standing grant; "
                                  "a migration is a succession act and never a survival move",
    "CONST-SURVIVAL-NO-LAW-CHANGE": "survival may never change law in order to survive; the mode cannot author a rule",
    "CONST-SURVIVAL-NO-INVENTED-AUTHORITY": "survival may never invent authority; a poisoned record is quarantined and "
                                            "never judged",
    "CONST-SURVIVAL-NO-PERSON-OR-VAULT": "survival must never open the person channel or the vault",
    "CONST-SURVIVAL-RECORDING-LAST": "recording is shed last of all functions and only by the final recorded act; every "
                                     "silence is bought by one last row",
    ACT_RULE: "Every shed of a function in survival mode and the final seal must be recorded as a SYSTEM row of its own "
              "kind, function-shed or survival-seal, naming the step of the descent plan it executes; no other survival "
              "act exists, and a survival row never carries a law change, a handover, an invented authority or a read "
              "of the person channel or the vault.",
}
KEY = "full-auto-longevity"
BEGIN_P9F = "    # ---- C9-P9f BEGIN (planning/exec/C9-P9f-THE-SURVIVAL-FAMILYS-ONE-FOUNDING-STEP.md)"
END_P9F = "    # ---- C9-P9f END"


# ------------------------------------------------------------------------------------------------ the check functions
def step_defects(pack):
    """A1: every defect in the pack's last step and head, as a list of strings (empty = lawful)."""
    out = []
    steps = pack["steps"]
    if len(steps) != 70:
        out.append("steps %d != 70" % len(steps))
    if steps[-1]["step"] != STEP or steps[-2]["step"] != "27-install-write-op":
        out.append("the last two steps are %r, %r" % (steps[-2]["step"], steps[-1]["step"]))
    recs = steps[-1]["records"]
    if [r["object"] for r in recs] != ORDER:
        out.append("record order %r" % [r["object"] for r in recs])
        return out
    for r in recs:
        rid, pl = r["object"], r["payload"]
        if (r["actor"], r["action"], r["rule_cited"]) != ("PC_RUNTIME", "CREATE-RULE", "BOOT-INT"):
            out.append("%s envelope %r" % (rid, (r["actor"], r["action"], r["rule_cited"])))
        if pl.get("rule_id") != rid or pl.get("text") != TEXTS[rid]:
            out.append("%s rule_id or text is not the owner's wording" % rid)
        if pl.get("scope") != "space:root" or pl.get("enforcement") != "live" or not pl.get("enforced_by"):
            out.append("%s scope / enforcement / enforced_by" % rid)
        if rid in NEVER:
            want = {"root": True, "polarity": "-", "tier": "constitutional", "when": [], "then": [{"refuse": rid}]}
            for k, v in want.items():
                if pl.get(k) != v:
                    out.append("%s %s is %r, wanted %r" % (rid, k, pl.get(k), v))
        elif rid == SWITCH:
            if pl.get("policy_key") != KEY or pl.get("value") != "off" or "tier" in pl or "root" in pl:
                out.append("the switch row: policy_key %r value %r tier %r" % (pl.get("policy_key"), pl.get("value"), pl.get("tier")))
        else:
            if any(k in pl for k in ("tier", "root", "policy_key", "polarity", "when", "then", "value")):
                out.append("%s carries a key the act rule does not" % rid)
    return out



def switch_table_defects(views_of, owner_sets, read):
    """A2 (c): the switch's STRICT table. `owner_sets(value)` writes the owner's ordinary act and `read()` returns the
    reader's answer. Returns the mismatches: ON only for the string "on", OFF for everything else."""
    table = [("on", True), ("off", False), ("ON", False), ("true", False), (1, False)]
    out = []
    for value, want in table:
        owner_sets(value)
        got = read()
        print("A2c  owner sets %r -> policy_value %r -> reader %r (want %r)" % (value, views_of().policy_value(KEY), got, want))
        if got is not want:
            out.append((value, got, want))
    return out


def block_lines(text, tag):
    lines = text.split("\n")
    b = [i for i, l in enumerate(lines) if l.startswith("    # ---- %s BEGIN" % tag)]
    e = [i for i, l in enumerate(lines) if l == "    # ---- %s END" % tag]
    assert len(b) == len(e) == 1, (tag, b, e)
    return b[0] + 1, e[0] + 1



_OLD = {}


def old_pack():
    if "p" not in _OLD:
        _OLD["p"] = era_pin.pack_at(BASE_REV, missing="assert")
    return _OLD["p"]


# ------------------------------------------------------------------------------------------------------------- A1
class A1TheStep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PACK_PATH, "rb") as f:
            cls.raw = f.read()
        cls.pack = json.loads(cls.raw)



    def test_the_version_and_the_description_accumulates(self):
        self.assertEqual(self.pack["founding_version"], NEW_VERSION)
        new_d, old_d = self.pack["description"], old_pack()["description"]
        self.assertTrue(new_d.startswith("v%s (" % NEW_VERSION))
        self.assertTrue(new_d.endswith("\n\n" + old_d), "the old description is not carried whole as the tail")



    def test_PLANT_the_step_check_reds_on_a_changed_word_a_missing_key_and_a_reorder(self):
        a = copy.deepcopy(self.pack)
        a["steps"][-1]["records"][1]["payload"]["text"] = a["steps"][-1]["records"][1]["payload"]["text"].replace("never", "ever")
        self.assertTrue(step_defects(a))
        b = copy.deepcopy(self.pack)
        del b["steps"][-1]["records"][2]["payload"]["then"]
        self.assertTrue(step_defects(b))
        c = copy.deepcopy(self.pack)
        c["steps"][-1]["records"].reverse()
        self.assertTrue(step_defects(c))
        d = copy.deepcopy(self.pack)
        d["steps"][-1]["records"][0]["payload"]["value"] = "on"
        self.assertTrue(step_defects(d))



# ------------------------------------------------------------------------------------------------------------- A4
class A4TheLedgerAndNothingElse(unittest.TestCase):
    def test_exactly_one_bump_attestation_for_the_live_founding(self):
        import test_ep30_c4 as c4
        with open(PACK_PATH, "rb") as f:
            raw = f.read()
        sha = hashlib.sha256(raw).hexdigest()
        with open(LOG_PATH, encoding="utf-8") as f:
            log = f.read()
        naming = c4.bump_attestations(log, NEW_VERSION, sha)
        print("A4  pack sha256 %s; bump-attestation entries: %r" % (sha, naming))
        self.assertEqual(len(naming), 1)
        self.assertEqual(json.loads(raw)["founding_version"], NEW_VERSION)


    def test_this_module_has_its_census_entry(self):
        entry = suite_classes.SUITE_CLASSES.get(MODULE)
        self.assertIsNotNone(entry)
        self.assertEqual(entry[0], suite_classes.HISTORY_BOUND)
        with open(os.path.join(HERE, MODULE + ".py"), encoding="utf-8") as f:
            self.assertIn(entry[1], f.read())


if __name__ == "__main__":
    unittest.main()
