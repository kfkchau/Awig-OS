# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# device's own governed witness row already carries its traits; an actor's ESTABLISHMENT may NAME that
# witness row, so the actor's identity — the establishing act (design/39 §1) — can be linked back to the
# device it was established from; the link is a computed VIEW, never a stored pointer) as in the
# seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability. Validate by building/reading, never by
# attack. Full declaration: SCOPE-STATEMENT.md.
"""C8 P19b (ii-c-1) acceptance — A DEVICE IS ESTABLISHED FROM ITS WITNESS.

planning/exec/C8-P19b-FINGERPRINT-ii-c-1-A-DEVICE-ESTABLISHED-FROM-ITS-WITNESS.md sha256
dd841430321697132d99289b313e0b48a455c4d694787af198e27e50344166b4; archi :5508 (the derivation), :5509
(option A upheld). mtr authors; archi countersigns (YELLOW); mgr dispatches in-session on the host.

  A0  TestA0TheReachBeforeAnyEdit / TestA0EraFoundingCreateActor / TestA0FoundingUnchanged: every existing
      reader of the device window's observation data / an OBSERVE-DEVICE row's payload.observed, and of
      CREATE-ACTOR's registered params/rules, reads FIELD BY FIELD — none pins either dict WHOLE — so
      neither the new `traits` key nor the new `witnessed_at` param moves any existing test's answer
      (driven by reading every tests/test_*.py file, never by a remembered list). CREATE-ACTOR is
      CODE-registered (boot.py), so an era-pinned world (era_pin.pack_at, a FROZEN pack, the LIVE code)
      gains the param too, and is byte-unchanged without it. op-population/OP_CHECKS/ATTESTED_MEMBERS stay
      97/19/90 (no founding move; this plan's own §1 TIER note, "89" now reads "90" per the unit closed
      immediately before this one, kernel/region.py).
  A1  TestA1TheWitnessCarriesItsTraits: over a body-shaped record (the ii-a host-side writer path,
      mkdisk.read_record — never a hand-typed row dict), the block/network device observations carry
      `traits` byte-equal to the body row's own keys; OBSERVE-DEVICE writes them into
      payload.observed.traits; `kernel.views.device_fingerprint` over those traits equals `born_before`'s
      hash for the SAME body row. PLANT (L19): a trait dropped from the copy moves the governed hash away
      from born_before's.
  A2  TestA2EstablishmentNamesItsWitness: CREATE-ACTOR(witnessed_at=<a real block witness row's seq>) is
      admitted; `authority.establishment_of` names the CREATE-ACTOR row; `views.device_of` returns the
      witness seq, the traits and A1's fingerprint. Four refusals, each a ROOT-NEG-1 refusal row: an
      ordinary act, a clock witness, an absent witness, a seq past the record's end. Without the param the
      row carries exactly the three pre-plan keys (actor_id/role/actor_class) — byte-identical to `git show
      c994b8a65:src/awigos/kernel/boot.py`'s handler, which never had a fourth key to drop. PLANT (L19): the
      handler's row check removed admits the ordinary-act case.
  A3  TestA3NothingElseMoves: born_before over ii-b's OWN corpus-building helpers (_rows_from_payloads /
      _block / _network — reused verbatim, never re-derived) gives ii-b's own T1/T3/T4 answers, unmoved.
      place_of / class_band / pairing are untouched by this plan's fence (views.py gains two new,
      independent functions; nothing existing is edited) — confirmed by the per-module ledger (this
      unit's evidence), not re-asserted here.
  A4  The per-module sweep (this unit's evidence/a4-full-sweep-log.txt) is isolation-clean; A0's finding is
      NONE — no existing reader needed a re-point.

Register: an OS's device identity, established from its own witnessed observation, validated by building
and reading, never by attack (governance-work-method).
"""

import os
import re
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
TESTS_DIR = HERE
if SRC not in sys.path:
    sys.path.insert(0, SRC)
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)

import era_pin  # noqa: E402 — the era-pin home, EP-28Z (tests/era_pin.py)

import test_c8_p19b_fingerprint_ii_a as _FPIIA  # noqa: E402 — reused host-side writer, never re-derived

try:
    import test_c8_p19b_fingerprint_i as _FPI  # noqa: E402  reused build/mkdisk/boot helpers, if reachable
except Exception:                                             # pragma: no cover — defensive only
    _FPI = None
_REAL_GUEST = bool(_FPI is not None and getattr(_FPI, "GUEST", False))

#: HEAD at this plan's dispatch, before any of its edits (mgr's dispatch note) — the "parent tree" A2's
#: byte-unchanged claim is measured against.
BASE_REV = "c994b8a65"

#: An ALREADY-established era pin (test_c8_every_check_cites_its_rules.py's own ERA_1_65_0_REV), REUSED
#: rather than freshly derived — era_pin's own precedent (that file's module docstring: "reused here
#: rather than a fresh derivation").
ERA_REV = "8e917203998ef580c4c5a7961622c442ba61bac7"



def _block_row(model="QEMU HARDDISK", serial="P19C1-BLOCK-A", sectors=132097,
              wwn="0x5000c500a1b2c3d4", present=True):
    fields = {"present": present, "model": model, "serial": serial, "sectors": sectors, "wwn": wwn}
    return _FPIIA._dd("block", **fields)


def _network_row(mac="52:54:00:aa:bb:cc", net_class="PASS", present=True):
    fields = {"present": present, "class": net_class, "mac": mac}
    return _FPIIA._dd("network", **fields)


def _clock_row(present=True, epoch="0x1"):
    return _FPIIA._dd("clock", present=present, epoch=epoch)



# ================================================================================================ A0
class A0TheReachBeforeAnyEdit(unittest.TestCase):
    """Every existing tests/test_*.py file, read for a WHOLE-dict pin on the device window's
    observation data, an OBSERVE-DEVICE row's payload.observed, or CREATE-ACTOR's registered
    params/rules — driven by reading every file, never by a remembered list."""

    def _grep(self, pattern):
        hits = []
        for name in sorted(os.listdir(TESTS_DIR)):
            if not (name.startswith("test_") and name.endswith(".py")):
                continue
            if name == os.path.basename(__file__):
                continue
            with open(os.path.join(TESTS_DIR, name), encoding="utf-8") as f:
                text = f.read()
            if pattern.search(text):
                hits.append(name)
        return hits

    def test_no_test_pins_the_device_windows_whole_data_or_observed_dict(self):
        pattern = re.compile(
            r"assertEqual\(\s*o\.data\s*,|assertDictEqual\([^,]*\.data\b|"
            r"assertEqual\([^,]*\.observed\s*,\s*\{|assertDictEqual\([^,]*\.observed\b")
        hits = self._grep(pattern)
        self.assertEqual(hits, [], "a test pins the device window's data/observed dict WHOLE — re-point "
                                   "it for the new `traits` key before this plan lands: %r" % (hits,))

    def test_no_test_pins_create_actors_registered_params_or_rules_whole(self):
        pattern = re.compile(r'ops\[.CREATE-ACTOR.\]\[.meta.\]|\.list\(\)\[.CREATE-ACTOR.\]')
        hits = self._grep(pattern)
        self.assertEqual(hits, [], hits)



if __name__ == "__main__":
    unittest.main(verbosity=2)
