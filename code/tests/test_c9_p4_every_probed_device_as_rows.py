# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary (a
# received segment's rows are testimony; the estate restates each device observation as its own governed
# row, then establishes the device's identity from that row; a check refuses a restatement that claims
# more, less or other than the received row). Hosted (Python) estate only: this module never boots — it
# reads two REAL captures taken at A0 in the pinned lab guest's nested qemu. NON-GOAL: no offensive
# capability. Validate by building and reading. Full declaration: SCOPE-STATEMENT.md.
"""C9-P4 acceptance — EVERY PROBED DEVICE AS ROWS (planning/exec/C9-P4-EVERY-PROBED-DEVICE-AS-ROWS.md;
archi :5953, :6073 (A)).

THE TWO REAL CAPTURES (A0, read here, never re-booted):
  planning/evidence/C9-P4-EVERY-PROBED-DEVICE-AS-ROWS/real-present-return.txt  the stick's pen boot (P1k's
      A3 -kernel boot) with a blank IDE primary master and a virtio NIC attached: block and network PRESENT.
  planning/evidence/C9-P4-EVERY-PROBED-DEVICE-AS-ROWS/real-absent-return.txt   the same boot with no disk
      and no NIC flag (D0's flags): block and network ABSENT, shape-equal to C9-P2a's serial-d0.txt.
Each carries the printed SERIAL-ROW lines, the BOOT-FACTS line and the segment's `real_digest`; the hosted
pen is the return rebuilt from them through P1k's own `_rebuild_and_receive`.

  A1  TestA1Present / TestA1Absent   the restatement, three sources (pen row via the receipt, the capture's
                                     own printed text, the BOOT-FACTS sha re-derived from the RESTATED rows).
  A2  TestA2Phantom                  three refusals, each recorded, no row; PLANT 1 (claim-equality guard
                                     always-true) and PLANT 2 (row-existence guard out) each red the check.
  A3  TestA3IdempotentRowlessReceiptless
  A4  TestA4TheLaw                   the census of `region_acts` deciders in src/, and its plant.
  A5  TestA5NothingElseMoves         the registry is unchanged by the act.

A6, NAMED AND NOT CERTIFIED: the act has not run on a real return from the owner's machine (C9-P2). Two
devices with identical exported traits are ONE identity (`device_actor_id` derives from {device, traits}
only): the record cannot tell them apart, and that is named, not built around. `device-bound` (an act with
standing) is not decided here, and no device is named.
"""

import ast
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from collections.abc import Mapping
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, HERE)

import test_c9_p1k_probe_on_the_stick as p1k                  # noqa: E402  (its _rebuild_and_receive)

EVIDENCE = os.path.join(REPO, "planning", "evidence", "C9-P4-EVERY-PROBED-DEVICE-AS-ROWS")
PRESENT_CAPTURE = os.path.join(EVIDENCE, "real-present-return.txt")
ABSENT_CAPTURE = os.path.join(EVIDENCE, "real-absent-return.txt")
D0_SERIAL = os.path.join(REPO, "planning", "evidence", "C9-P2a-THE-MACHINE-SHAPE-MATRIX", "serial-d0.txt")

ACTOR = "SYSTEM"   # the recorder; A0's actor proof: the whole's gate admits it for both ops, no grant widened
_SERIALROW_RE = re.compile(r"^SERIAL-ROW: (.+)$", re.M)
_BOOTFACTS_RE = re.compile(r"^BOOT-FACTS: sha256=([0-9a-f]{64})$", re.M)
_DIGEST_RE = re.compile(r"^# real_digest: (\S+)$", re.M)


def _read_capture(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    rows = [json.loads(m.group(1)) for m in _SERIALROW_RE.finditer(text)]
    return {"rows": rows, "digest": _DIGEST_RE.search(text).group(1),
            "boot_facts_sha": _BOOTFACTS_RE.search(text).group(1)}



def _plain(v):
    """A frozen record value as plain dicts/lists (mappingproxy/tuple thawed), for equality with JSON."""
    if isinstance(v, Mapping):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    return v



def _boot_facts_sha_from(observed_by_device):
    """The P1k two-reader check's host reader (test_c9_p1k ... test_boot_facts_sha_equals_the_hosts_own_
    rederivation): diskcheck.c's own row grammar, byte for byte, re-encoded from the given values."""
    def _jstr(v):
        return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'
    head = '{"payload":{"kind":"device-discovery","device":"'

    def _row_bytes(device):
        d = observed_by_device[device]
        present = d["present"]
        traits = d.get("traits") or {}
        if device == "block":
            row = head + 'block","present":' + ("true" if present else "false")
            if "model" in traits:
                row += ',"model":' + _jstr(traits["model"])
                row += ',"serial":' + _jstr(traits["serial"])
                row += ',"sectors":' + str(int(traits["sectors"]))
                if "wwn" in traits:
                    row += ',"wwn":"' + traits["wwn"] + '"'
        elif device == "network":
            row = (head + 'network","present":' + ("true" if present else "false")
                   + ',"class":"' + traits["class"] + '"')
            if "mac" in traits:
                row += ',"mac":"' + traits["mac"] + '"'
        else:
            row = head + 'clock","present":' + ("true" if present else "false") \
                + ',"epoch":"' + traits["epoch"] + '"'
        return (row + "}}").encode("ascii")

    return hashlib.sha256(b"\n".join(_row_bytes(d) for d in ("block", "network", "clock"))).hexdigest()



# ================================================================================================ A4
def _region_acts_deciders(roots):
    """Every function in the .py files under `roots` that CALLS `region_acts` (a Name or an attribute
    of that name), as `<relpath>:<function>`. `region_acts`' own definition is not a call."""
    found = set()
    for root in roots:
        for dirpath, _dirs, files in os.walk(root):
            for name in files:
                if not name.endswith(".py"):
                    continue
                path = os.path.join(dirpath, name)
                with open(path, encoding="utf-8") as f:
                    tree = ast.parse(f.read(), filename=path)
                for fn in ast.walk(tree):
                    if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    for node in ast.walk(fn):
                        if isinstance(node, ast.Call):
                            f_ = node.func
                            called = f_.id if isinstance(f_, ast.Name) else (
                                f_.attr if isinstance(f_, ast.Attribute) else None)
                            if called == "region_acts":
                                found.add("%s:%s" % (os.path.relpath(path, root), fn.name))
    return found


class TestA4TheLaw(unittest.TestCase):
    SRC = os.path.join(REPO, "src", "awigos")     # AWIG-RENAME-BULK: the package folder (the census names files relative to it)


    def test_PLANT_a_second_reader_that_decides_reds_the_census_naming_it(self):
        d = tempfile.mkdtemp(prefix="c9-p4-census-plant-")
        self.addCleanup(shutil.rmtree, d, True)
        with open(os.path.join(d, "second_reader.py"), "w", encoding="utf-8") as f:
            f.write("from awigos.kernel import region\n\n\n"
                    "def decide_on_the_interior(gate, store, fetch):\n"
                    "    for pen in region.region_acts(store, fetch).values():\n"
                    "        gate.execute('CREATE-INFO', 'SYSTEM', {'content': str(len(pen['rows']))})\n")
        found = _region_acts_deciders([self.SRC, d])
        self.assertNotEqual(found, {"kernel/region.py:restate_received_devices"},
                            "the plant did not red the census")
        self.assertIn("second_reader.py:decide_on_the_interior", found)



if __name__ == "__main__":
    unittest.main()
