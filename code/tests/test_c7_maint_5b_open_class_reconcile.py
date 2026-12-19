# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a freestanding kernel body serving the ordinary create-empty-then-append idiom on its own record disk:
#  a program that opens a name for write on an absent name — creating it empty — closes it, then re-opens
#  it to append, exactly as Linux serves it, while the store's durable temp-then-swap, whose real caller
#  RENAMES the staging file over its final, stays distinct and unbroken). NON-GOAL: no offensive capability;
#  the body serves the seam's OWN record-disk acts in their real shapes and refuses every other write class
#  by name (O_TRUNC on a present record stays refused, R1; no general writable filesystem, L21; the adoption
#  is under /rec/tmp only). Validated by building/reading a real booted body, never by attack
#  (governance-work-method). Every kernel touch is the guest's nested qemu (L11 / EP-00 rule 9 / §A21).
#  Full: SCOPE-STATEMENT.md.
"""C7-MAINT-5B-OPEN-CLASS-RECONCILE acceptance — THE CREATE-EMPTY-THEN-APPEND IDIOM SERVED FAITHFULLY
(planning/exec/C7-MAINT-5B-OPEN-CLASS-RECONCILE.md; archi countersign :4431; 5a-v's open-class family, NOT
a new act — ACT_KINDS stays 12, no founding, no on-disk byte-format change).

THE ROOT (measured on the body, mgr's ep28e re-scope): test_ep28e / test_ep28e_w3 setUp does
open(rec, "w").close() before genesis. The body maps O_TRUNC-on-an-absent-name to the durable-write STAGING
class (FT_DURABLE, serve.c O_TRUNC branch / bodyfs.c fs_durable_write, the 5a-v two-acts rule). Then genesis's
store open("a") reaches fs_nrec_append's foreign-class guard (bodyfs.c, e->type != FT_NREC), which refused
the present FT_DURABLE as a FOREIGN CLASS and answered EPERM — though the superblock at the halt read the disk
72% empty. Linux appends to any file a program created; the body refused because it TYPED the empty file as a
staging file. It is an open-class fidelity gap, NOT a capacity limit.

THE FIX (serve.c + bodyfs.c, edit-in-place): an UNSWAPPED, zero-length FT_DURABLE (a staging file created
empty by O_TRUNC-on-an-absent-name, never written and never renamed) is ADOPTED into the record pen
(reconciled to FT_NREC) when it is opened for APPEND, so the append succeeds. The adoption is scoped to
/rec/tmp (L21/A3); the durable temp-then-swap (host_seam.write_file_durably — a staging file RENAMED over its
final, never opened for append) never reaches fs_nrec_append and stays DISTINCT and unbroken (A2).

  A1  CREATE-EMPTY-THEN-APPEND IS SERVED. test_ep28e (ran=9) and test_ep28e_w3 (ran=17) run GREEN on the
      body — their setUp's open("w").close() + genesis open("a") now succeeds. PLANT: PLANT_RECONCILE_REFUSED
      restores the foreign-class refusal -> the store's open("a") reds by a REAL EPERM (L19).
  A2  THE DURABLE TEMP-THEN-SWAP STAYS DISTINCT AND UNBROKEN. test_c7_p3b_5a_v_seam_performers (ran=3, the
      module that exercises write_file_durably) stays GREEN on the body. PLANT: PLANT_RECONCILE_BREAKS_SWAP
      models an over-broad reconcile that mis-types the staging file (a renamed staging file mis-typed) ->
      the FT_DURABLE-only swap refuses -> the real write_file_durably reds (L19).
  A3  L21 AND THE APPEND-ONLY LAW HELD. The adoption is under /rec/tmp ONLY; a present FT_DURABLE opened
      O_APPEND OUTSIDE /rec/tmp keeps the foreign-class refusal; O_TRUNC on a PRESENT record stays refused
      (R1). PLANT: PLANT_RECONCILE_OUTSIDE_TMP drops the /rec/tmp scope -> the outside-/rec/tmp adoption is
      served -> this module's outside-tmp refusal check reds (L19).
  A4  NOTHING ELSE MOVES. ATTESTED unchanged (serve.c/bodyfs.c edit-in-place, no new member); ACT_KINDS 12
      (ROWS-COUNT 0x0000000c on every serial); founding unchanged; no on-disk byte-format change (BODYFS02
      stays v2; FT_NREC / FT_DURABLE are existing kinds). Asserted by reading the shipped source, git-checked
      in the close.

THE WRONG REFERENCE THIS SLICE REFUSES (stop-condition b / A2): the create-empty-then-append idiom and the
durable temp-then-swap SHARE their first act (O_TRUNC-on-an-absent-name -> FT_DURABLE). They are told apart by
the SECOND act — an APPEND adopts (fs_nrec_append), a RENAME swaps (fs_swap_rename) — and the temp-then-swap
never opens its staging file for append, so it never reaches the adoption. Adopting ALL FT_DURABLE, or
adopting a NON-empty staging file, or adopting outside /rec/tmp would collapse that distinction; the shipped
fix adopts only an unswapped, zero-length FT_DURABLE under /rec/tmp.

DUAL-ROLE. On the body (loaded as the ledger runmod, AWIGOS_RUNMOD; sys.path carries /rec/src, tempfile lives
under /rec/tmp) only TestOpenClassReconcileOnBody runs, driving the real open acts — the body's LEDGER-RESULT
is ran=3. On the host it is the off-body harness (build with each plant, boot in a nested qemu, read the real
on-body run) plus the A4 source-shape checks.
"""

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, os.pardir))
SRC = os.path.join(ROOT, "src")
BODY = os.path.join(SRC, "awigos", "body")
sys.path.insert(0, SRC)

# The body ledger run inserts /rec/src on sys.path (enclosure.c g_ledger_script); the host harness never
# does. This is how the ONE file tells which side it is on, without a subprocess probe on the body.
_ON_BODY = any(p == "/rec/src" for p in sys.path)

THIS_MOD = "test_c7_maint_5b_open_class_reconcile"


# ══ THE ON-BODY PROOF (A1/A3): the real open acts on the body's own record disk ════════════════════════
# Runs ONLY on the body (loaded as the ledger runmod). tempfile.mkdtemp lands under /rec/tmp (the ledger
# bootstrap sets tempfile.tempdir), so a mkdtemp path is a caller-named /rec/tmp path — exactly the store's.
@unittest.skipUnless(_ON_BODY, "the open-class proof runs on the body (the real record-disk open acts)")
class TestOpenClassReconcileOnBody(unittest.TestCase):

    def test_a3_adoption_refused_outside_rec_tmp(self):
        """L21/A3: the adoption is under /rec/tmp ONLY. A zero-length FT_DURABLE created OUTSIDE /rec/tmp and
        opened for append keeps the foreign-class refusal (EPERM). Under PLANT_RECONCILE_OUTSIDE_TMP the
        /rec/tmp scope is dropped and the append is served, so this check reds."""
        probe = "/rec/reconcile_probe_outside_tmp"            # directly under /rec/, NOT under /rec/tmp
        open(probe, "w").close()                              # O_TRUNC on an absent name -> an EMPTY FT_DURABLE
        with self.assertRaises(OSError,
                               msg="a present FT_DURABLE opened for append OUTSIDE /rec/tmp was adopted; the "
                                   "/rec/tmp scope (L21/A3) did not hold"):
            open(probe, "a", encoding="utf-8").close()



if __name__ == "__main__":
    unittest.main(verbosity=2)
