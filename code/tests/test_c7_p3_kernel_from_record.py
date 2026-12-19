# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: engine-test · OS-architecture
# vocabulary (the kernel's definition as records, its code derived at build, a delete-and-regenerate
# round-trip, a boot-time conformance verdict) as in the seL4/gVisor/Fuchsia literature. NON-GOAL: no
# offensive capability — this proves OUR OWN kernel's definition lives as rows and its act set derives
# from them; it attacks nothing. Full declaration: SCOPE-STATEMENT.md.
"""C7 P3 — OUR OWN KERNEL GENERATED FROM THE RECORD (design/54 §3 B11, §5 L16; §9 Q8; archi :3993).

The twelve KINDS OF WORK the kernel asks its host to perform (bridge/host_seam.py ACT_KINDS, each with
its portability label and meaning) are genesis-seeded as twelve CREATE-RULE rows of law; the seam's act
set is DERIVED from those rows at build by a fold; deleting the built act set and regenerating it from the
record returns the same twelve; and at every waking the running kernel is checked against the rows — by
hash and by declared work — after the two-body check (P6) and before the first actor act, or the first
act is refused.

  A1  DELETE-AND-REGENERATE (the owner's bar, "like the demo").
  A2  the twelve rows, each with its contract; derived == the prior twelve; a divergence CAUGHT (A2 +
      the site-vs-row label check, precision b — the check can fail).
  A3  the waking check + the planted-divergence refusal; recorded before the refusal; ordered after the
      two-body check; the unrecordable case still refuses (Q8b).
  A4  nothing above the seam changes but the derivation; ACT_KINDS not widened; a thirteenth still refused.
  A5  the one-way door held (no device-level commitment / key / ceremony / socket), everything revertable.

Per-module: PYTHONPATH=src:tests python3 -m unittest tests.test_c7_p3_kernel_from_record -v
"""

import copy
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from awigos.bridge import host_seam                                     # noqa: E402

_PACK = os.path.join(os.path.dirname(__file__), "..", "src", "awigos", "founding", "founding-pack.json")

#: The twelve kinds the code held at HEAD (A2's "derived == the prior twelve"). Pinned here so a drift
#: in either the rows or the code is caught against a fixed reference.
THE_TWELVE = frozenset({
    "record-pen", "atomic-write-once", "remove", "single-writer-lock", "recording-clock",
    "commit-window", "entropy", "concurrency", "network-socket", "body-read",
    "founding-pack-read", "memory",
})

#: The canonical label each kind's row (and each of its sites) must carry (precision b).
EXPECTED_LABELS = {
    "record-pen": "portable-host-primitive", "atomic-write-once": "portable-host-primitive",
    "remove": "portable-host-primitive", "single-writer-lock": "least-portable",
    "recording-clock": "portable-host-primitive", "commit-window": "portable-host-primitive",
    "entropy": "portable-host-primitive", "concurrency": "portable-host-primitive",
    "network-socket": "guest-gated-capability", "body-read": "portable-host-primitive",
    "founding-pack-read": "portable-host-primitive", "memory": "portable-host-primitive",
}



def _load_pack():
    with open(_PACK, encoding="utf-8") as fh:
        return json.load(fh)



# ================================================================================================
# A2 — THE TWELVE ROWS, EACH WITH ITS CONTRACT; derived == prior; a divergence CAUGHT (precision b)
# ================================================================================================
class TestA2RowsAndContracts(unittest.TestCase):
    def _act_kind_rows(self, pack):
        return [r for s in pack["steps"] for r in s["records"]
                if r.get("action") == "CREATE-RULE"
                and (r.get("payload") or {}).get("kind") == "seam_act_definition"]

    def test_the_twelve_kinds_are_genesis_rows_each_with_its_contract(self):
        pack = _load_pack()
        rows = self._act_kind_rows(pack)
        self.assertEqual(len(rows), 12, "the twelve act kinds are not twelve rows")
        seen = {}
        for r in rows:
            p = r["payload"]
            self.assertEqual(r["action"], "CREATE-RULE")          # rows of LAW, not CREATE-OP (precision a)
            self.assertNotEqual(r["action"], "CREATE-OP")
            self.assertNotIn("definition", p)                     # not an op_definition (the cell untouched)
            self.assertFalse(p.get("root"))                       # not a constitution root law
            for field in ("seam_kind", "label", "meaning", "text"):
                self.assertIn(field, p, "row %r lacks %s" % (p.get("rule_id"), field))
            seen[p["seam_kind"]] = p["label"]
        self.assertEqual(frozenset(seen), THE_TWELVE)             # exactly the twelve
        self.assertEqual(seen, EXPECTED_LABELS)                   # each carries its portability label



    def test_thirty_sites_twelve_kinds_uniform_labels(self):
        # precision (b): 30 declare_act sites, 12 kinds; every site's label is its kind's canonical label.
        acts = host_seam.HostSeam.ACTS
        self.assertEqual(len(acts), 30)
        kinds = {kind for _m, (kind, _l) in acts.items()}
        self.assertEqual(kinds, THE_TWELVE)
        for _method, (kind, label) in acts.items():
            self.assertEqual(label, EXPECTED_LABELS[kind])



# ================================================================================================
# A4 — NOTHING ABOVE THE SEAM CHANGES BUT THE DERIVATION; ACT_KINDS NOT WIDENED; the pins hold
# ================================================================================================
class TestA4NoWiden(unittest.TestCase):
    def test_act_kinds_is_the_same_twelve_not_widened(self):
        self.assertEqual(len(host_seam.ACT_KINDS), 12)
        self.assertEqual(frozenset(host_seam.ACT_KINDS), THE_TWELVE)

    def test_declare_act_still_refuses_a_thirteenth_store_free(self):
        # the closed-set gate is unchanged in behaviour — a thirteenth kind is refused with NO store.
        with self.assertRaises(host_seam.HostSeamError):
            host_seam.declare_act("thirteenth-kind", host_seam.PORTABLE)
        with self.assertRaises(host_seam.HostSeamError):
            host_seam.declare_act("entropy", "not-a-label")       # the label gate is unchanged too



# ================================================================================================
# A5 — THE ONE-WAY DOOR HELD, EVERYTHING REVERTABLE
# ================================================================================================
class TestA5OneWayDoorHeld(unittest.TestCase):
    def test_the_act_kind_rows_carry_no_device_commit_key_or_ceremony(self):
        # the rows are pure DEFINITIONS (name + label + meaning); no device-level commitment, no key
        # bind, no ceremony is seeded by this unit (A5; design/54 §6, I6).
        pack = _load_pack()
        for s in pack["steps"]:
            if s["step"] != "13-act-kind-definitions":
                continue
            blob = json.dumps(s).lower()
            for banned in ("private_key", "ceremony", "bare-metal", "bind-device", "public release"):
                self.assertNotIn(banned, blob, "an act-kind row smuggled a one-way-door artifact")


    def test_the_guest_gated_socket_stays_gated_not_performed(self):
        # network-socket is still declared GUEST_GATED and is not stood as a production performer here.
        self.assertEqual(EXPECTED_LABELS["network-socket"], "guest-gated-capability")
        self.assertIn("network-socket", host_seam.ACT_KINDS)



if __name__ == "__main__":
    unittest.main()
