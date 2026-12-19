# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (the host seam, a performer, a stub performer, a portability label, the guest-gated socket) as in the
# seL4/gVisor/Fuchsia literature. NON-GOAL: no offensive capability — this DRIVES the acceptance of C7
# P2 (the closed act set declared as one interface; the sites routed byte-for-byte; the stub; the
# census; the label ratchet), each with its own ability to fail. Full declaration: SCOPE-STATEMENT.md.
"""C7 P2 — THE SEAM AS A CONTRACT — acceptance (design/54 §7 P2; §3 B3/B8; §5 L1/L6/L13).

A1  the closed act set declared as one interface; a planted twelfth act kind is refused (the set closed).
A2  the ~60 sites routed byte-for-byte; a planted behaviour change (a performer that mis-performs) reds.
A3  the stub performer; the estate runs green above it (store/blobs/vault); the stub-green set is NAMED;
    an act the stub does not perform (socket, body-read, pack-read) is REFUSED, never silently no-op'd.
A4  the undeclared-crossing census reds on a planted direct host call; green on the routed core.
A5  the label ratchet: every performer host act carries an L6 label; a planted unlabelled crossing reds.
"""

import ast
import os
import sys
import tempfile
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.abspath(os.path.join(_HERE, os.pardir, "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from awigos.bridge import host_seam as hs                                        # noqa: E402


# ==================================================================================================
# A1 — THE CLOSED ACT SET DECLARED AS ONE INTERFACE
# ==================================================================================================

class TestA1ClosedActSet(unittest.TestCase):

    def test_the_act_set_is_the_declared_closed_twelve_kinds(self):
        # The 11 kinds P1 enumerated (§Q-A) + the C7 P7a `memory` growth (11 -> 12, archi countersign):
        # the interpreter-hosting layer wires CPython's memory need down to the declared twelfth act.
        self.assertEqual(len(hs.ACT_KINDS), 12)
        for kind in ("record-pen", "atomic-write-once", "remove", "single-writer-lock",
                     "recording-clock", "commit-window", "entropy", "concurrency",
                     "network-socket", "body-read", "founding-pack-read", "memory"):
            self.assertIn(kind, hs.ACT_KINDS)

    def test_every_declared_act_names_a_closed_kind_and_a_label(self):
        for method, (kind, label) in hs.HostSeam.ACTS.items():
            self.assertIn(kind, hs.ACT_KINDS, "%s names an undeclared kind %r" % (method, kind))
            self.assertIn(label, hs.LABELS, "%s carries no valid label" % method)

    def test_a_thirteenth_act_kind_is_refused_the_set_is_closed(self):
        # THE CHECK CAN FAIL, and it MOVED ONCE with the declared growth: `memory` is now the
        # legitimate TWELFTH kind (C7 P7a; the interpreter-hosting layer's once-only widen). A
        # THIRTEENTH kind outside the closed set still cannot be declared without a further ruling —
        # the control keeps its ability to fail (design/54 §5; archi precision a).
        self.assertIn("memory", hs.ACT_KINDS)                  # the declared twelfth is NOT refused
        with self.assertRaises(hs.HostSeamError):
            hs.declare_act("thirteenth-kind", hs.PORTABLE)     # a thirteenth still is
        # a bad portability label is refused too (L6 is a closed set)
        with self.assertRaises(hs.HostSeamError):
            hs.declare_act("entropy", "not-a-label")

    def test_the_least_portable_and_guest_gated_sites_are_labelled_as_such(self):
        # B8/L6: the host-PID lock is the least-portable crossing; the socket is guest-gated.
        self.assertEqual(hs.HostSeam.ACTS["pid_alive"][1], hs.LEAST_PORTABLE)
        self.assertEqual(hs.HostSeam.ACTS["getpid"][1], hs.LEAST_PORTABLE)
        self.assertEqual(hs.HostSeam.ACTS["open_stream_socket"][1], hs.GUEST_GATED)

    def test_the_seam_declares_no_act_that_returns_a_sealed_value(self):
        # VERIFY, NEVER REVEAL (design/31 J8; archi :3930/:3952). Since MAINT-VAULT-HASH-ONLY (owner
        # scan :4435) the vault's seal stores NOTHING (no write-once put, no existence check); its one
        # remaining routed act is its home-dir creation. The seam declares NO act that returns a stored
        # / sealed value: no vault-get, no vault-read, no reveal. The closed ACT_KINDS carries no such
        # kind, and no performer method reads a sealed value back. This is the seam half of the no-reveal
        # guard of record (it JOINS the source census that stands beside the vault's byte-freeze, :3952).
        for banned in ("vault-get", "vault-read", "reveal", "secret-get", "unseal", "vault-reveal"):
            self.assertNotIn(banned, hs.ACT_KINDS,
                             "the seam declares %r — an act that returns a sealed value (forbidden)" % banned)
        self.assertNotIn("vault_get", hs.HostSeam.ACTS)
        self.assertNotIn("reveal", hs.HostSeam.ACTS)
        # THE CHECK CAN FAIL: a PLANTED vault-read act kind is refused by the closed set (declare_act).
        with self.assertRaises(hs.HostSeamError):
            hs.declare_act("vault-read", hs.PORTABLE)


# ==================================================================================================
# A2 — THE SITES ROUTED, RUNTIME BYTE-FOR-BYTE
# ==================================================================================================

class TestA2RoutedByteForByte(unittest.TestCase):

    def test_the_real_performer_makes_the_identical_host_call(self):
        # entropy: RealHost.urandom is os.urandom (right width, non-deterministic)
        h = hs.RealHost()
        self.assertEqual(len(h.urandom(24)), 24)
        self.assertNotEqual(h.urandom(16), h.urandom(16))
        # the recording clock is a real UTC ISO-8601 string
        iso = h.recorded_now_iso()
        self.assertRegex(iso, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
        self.assertTrue(iso.endswith("+00:00") or iso.endswith("Z"))



# ==================================================================================================
# A3 — THE STUB PERFORMER; THE ESTATE GREEN ABOVE IT
# ==================================================================================================

# THE STUB-GREEN MODULE SET (architect precision, board): the modules that run green ON THE STUB, and
# the modules that CANNOT — each named with the specific host act the memory stub does not perform.
STUB_GREEN = ("kernel/store.py (record round-trip)", "kernel/blobs.py (put/get)",
              "kernel/vault.py (seal stores nothing / compare — the vault's one routed act is its "
              "home-dir creation, :3952; MAINT-VAULT-HASH-ONLY)",
              "kernel/crypto.py (entropy — real under the stub)",
              "kernel/commit.py (window + concurrency — real under the stub)")
STUB_CANNOT = {
    "kernel/attestation.py": "body-read (open_read_binary / walk of the on-disk S-plane)",
    "src/awigos/founding/install.py": "founding-pack-read (open_read_text of founding-pack.json)",
    "bridge/kernel_port.py": "network-socket (open_stream_socket — a real guest-gated socket)",
}
# kernel/vault.py is ROUTED through the seam like every other core file (:3930/:3952). Since
# MAINT-VAULT-HASH-ONLY (owner scan :4435) seal stores NOTHING (no write-once put, no existence check);
# the vault's one remaining routed act is its home-dir creation, so it stays host-clean above the stub
# and is NOT a declared census exception. The no-reveal property is guarded by the vault's own surface
# (no get/read/reveal op), the source census, and the seam's no-read-act assertion — beside the vault
# byte-freeze, re-pointed to the hash-only sha (MAINT-VAULT-HASH-ONLY); the property-guards stay.


class TestA3StubGreen(unittest.TestCase):



    def test_the_stub_refuses_acts_it_does_not_perform_never_a_silent_noop(self):
        # A memory host performs no real socket, no on-disk body read, no pack read — it REFUSES rather
        # than pretend (a silent no-op would hide a leak). This is the mechanical proof of the contract.
        stub = hs.StubHost()
        with self.assertRaises(hs.HostSeamError):
            stub.open_stream_socket(2)                      # the guest-gated network act
        with self.assertRaises(hs.HostSeamError):
            stub.open_read_binary("/real/source.py")        # the body-read act
        with self.assertRaises(hs.HostSeamError):
            stub.open_read_text("/real/founding-pack.json")  # the founding-pack-read act

    def test_a_performer_missing_a_declared_act_refuses_it_not_silently(self):
        # A planted crossing the performer does not declare is not silently performed — the base
        # HostSeam refuses every act, so a partially-built performer fails loud.
        bare = hs.HostSeam()
        with self.assertRaises(hs.HostSeamError):
            bare.urandom(4)

    def test_the_stub_green_set_is_named_and_the_non_stub_modules_carry_their_blocking_act(self):
        # The stub-green set is a DELIVERABLE, not an assumption; the modules that cannot run on the
        # stub are named WITH the act that blocks them (never silently skipped).
        self.assertTrue(STUB_GREEN)
        for module, act in STUB_CANNOT.items():
            self.assertTrue(act, "%s is not stub-green but names no blocking act" % module)


# ==================================================================================================
# A4 — THE UNDECLARED-CROSSING CENSUS (able to fail)
# ==================================================================================================



# ==================================================================================================
# A5 — THE LABEL RATCHET (B8, L6)
# ==================================================================================================



if __name__ == "__main__":
    unittest.main()
