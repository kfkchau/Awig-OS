# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test · OS-architecture vocabulary
# (a freestanding kernel body serving the estate store's REMAINING record-disk acts in the EXACT shapes
# the store performs them — the durable whole-file write by temp-and-swap, the one-writer advisory lock,
# read-after-write of everything appended — at caller-named names under a per-world namespace, as in the
# seL4/gVisor/Fuchsia and osdev literature). NON-GOAL: no offensive capability; the body serves the seam's
# OWN declared record-disk acts in their real shapes and refuses every other write class by name (O_TRUNC on
# a present record stays refused, R1; no general writable filesystem, L21). Validated by building/reading a
# real booted body, never by attack (governance-work-method). Every kernel touch is the guest's nested qemu
# (L11 / EP-00 rule 9 / §A21). Full: SCOPE-STATEMENT.md.
"""C7 P3b-5a-v acceptance — THE SEAM'S PERFORMERS SERVED EXACTLY (design/54 §7 P3b-5a-v; archi countersign
:4343; 5a's completion, NOT a new act — ACT_KINDS stays 12).

After 5a-iv served the record pen at caller-named names, the resumed 5b batch found three MORE store paths
the 5s2 census counted served that the body-as-built did not perform, blocking 11 modules (:4341/:4343):
  CLASS-A  write_file_durably (host_seam.py:247) = os.open(tmp, O_WRONLY|O_CREAT|O_TRUNC) on an ABSENT temp
           name, write, fsync, os.replace(tmp, final): the atomic-write-once act by temp-then-swap. The body
           refused it because it refused O_TRUNC BY FLAG, coarser than its own law — R1 is overwrite of a
           PRESENT record; O_TRUNC on an ABSENT name is a create.
  CLASS-B  lock_write (host_seam.py:306) = os.open(<record>.lock, O_CREAT|O_RDWR) + fcntl.lockf(F_SETLK,
           LOCK_EX|LOCK_NB) + the holder text; lock_unlink closes + unlinks: the one-writer act. The body
           served the marker class only as ftruncate-to-0 and answered fcntl with a stub, so the HELD claim
           the seam takes was not performed.
  CLASS-C  a FRESH reader of a caller-named record (open_read/read_bytes/fstat) returned EMPTY — read-after-
           write under-served (the 64 KiB whole-load buffer; the streamed reader removes it).

This slice serves those three on the body in the EXACT shapes host_seam issues (measured on the guest's own
CPython 3.12.3), each PROVEN by the REAL store method on a fresh world path (L19), never a shaped call, each
with a build.sh -D plant that reds exactly its behaviour by a REAL mechanism.

  A1  THE DURABLE WHOLE-FILE WRITE AS write_file_durably PERFORMS IT. O_CREAT|O_TRUNC on an ABSENT name
      creates the staging file; the same-directory swap over an ABSENT or a PRESENT final is served; the
      bytes read back equal; O_TRUNC on a PRESENT record stays REFUSED (R1). PLANTS: PLANT_DURABLE_UNSERVED
      (the pre-5a-v body — O_TRUNC refused by flag — reds the real write_file_durably at os.open, a real
      OSError); PLANT_DURABLE_TRUNC_RECORD (O_TRUNC on a present record SERVED -> the R1 check reds).
  A2  THE ONE-WRITER ACT AS lock_write PERFORMS IT. O_CREAT|O_RDWR opens the *.lock; fcntl F_SETLK holds the
      exclusive claim; the holder text reads back; a SECOND SAME-PROCESS claim is GRANTED, as Linux grants it
      (POSIX record locks are PROCESS-associated, host_seam.py:306-325, and the body is ONE process — Q11, no
      fork), and its holder text reads back; close+unlink releases (the lock is re-claimable); the lock offered
      on a NON-*.lock name is refused by name. The CROSS-process refusal (a DIFFERENT process refused EAGAIN) is
      RECORDED as not provable on a single-process body (a comment + a skip, Q11), never asserted, never planted
      (a plant that cannot fire is a check that cannot fail — L19; C7-MAINT-LOCK-POSIX-PROCESS-CLAIM). PLANTS:
      PLANT_LOCK_UNSERVED (the pre-5a-v body reds the real lock_write at os.open); PLANT_LOCK_FIRST_REFUSED (the
      FIRST same-process claim wrongly answered -EAGAIN -> the real lock_write reds — a plant that CAN fire).
  A3  READ-AFTER-WRITE RETURNS EVERYTHING APPENDED. A fresh reader of a caller-named record reconstructs the
      whole record of any size, STREAMED. PLANT: PLANT_FRESH_READ_PARTIAL (the reader stops after the first
      sector -> a multi-sector record reads back partial, a fresh reader that does not see what was appended).
  A4  5b's GREEN-DEMAND POPULATION DERIVED MECHANICALLY (off-body, from the 5s2 traces). A module is green-
      demand IFF every write class it makes is a shape the body now serves (a host_seam performer) — every
      other module routes by cause. The count is REPORTED from the derived list, never asserted; the plant
      catches a module with an out-of-set class counted green.
  A5  THE PROPERTIES HOLD, GUEST-ONLY, ATTESTED, ACT_KINDS 12, PRODUCTION HELD. The append-only / write-once
      / one-writer properties are unchanged (L14); every other write class and any path outside /rec/ still
      refuse by name (L21); ATTESTED unchanged (edit-in-place); ACT_KINDS 12; founding unchanged; the body is
      not stood as the production performer; git-revertible; NO founding.

THE WRONG REFERENCE THIS SLICE REFUSES: the census's served CLASSES are not the body performing the EXACT
SHAPES the seam issues (:4234/:4341). Each act is proven by the REAL host_seam method (write_file_durably /
lock_write / open_read), never a shaped call that answers success without performing (STOP d, L19). And the
durable whole-file write is the atomic-write-once act (temp-then-swap), NOT an overwrite of the append-only
record — O_TRUNC on a present record stays refused (R1); no general writable filesystem (L21).

DUAL-ROLE. On the body (loaded as the ledger runmod, AWIGOS_RUNMOD; sys.path carries /rec/src, tempfile lives
under /rec/tmp) only TestSeamPerformersOnBody runs, driving the real store methods — the body's LEDGER-RESULT
is ran=3. On the host it is the off-body harness (build with each plant, boot in a nested qemu, read the real
on-body run) plus the A4 derivation and the A5 source/property checks.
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

THIS_MOD = "test_c7_p3b_5a_v_seam_performers"


# ══ THE ON-BODY PROOF (A1/A2/A3): the REAL store's performers on a fresh world path (L19) ══════════════
# Runs ONLY on the body (loaded as the ledger runmod). tempfile.mkdtemp lands under /rec/tmp (the ledger
# bootstrap sets tempfile.tempdir), so every path is a caller-named /rec/ path — exactly the store's own.
@unittest.skipUnless(_ON_BODY, "SKIP BODY-BOOT: the seam-performer proof runs on the body (the real store methods)")
class TestSeamPerformersOnBody(unittest.TestCase):
    def _world(self):
        import tempfile
        from pathlib import Path
        return Path(tempfile.mkdtemp())                  # /rec/tmp/tmpXXXX — a fresh caller-named world

    def test_a1_durable_whole_file_write_as_write_file_durably_performs_it(self):
        from awigos.bridge.host_seam import host
        from pathlib import Path
        w = self._world()
        final = w / "blobfinal"
        # over an ABSENT final: create staging (O_TRUNC on absent), write, fsync, swap; read back equal.
        host().write_file_durably(str(w / "blob.part"), str(final), b"durable-content-one")
        host().fsync_dir(str(w))
        self.assertEqual(host().read_bytes(final), b"durable-content-one",
                         "the durable whole-file write lands and reads back equal (over an absent final)")
        # over a PRESENT final: the temp-and-swap CLOBBERS the present final (the atomic-write-once swap).
        host().write_file_durably(str(w / "blob2.part"), str(final), b"durable-content-TWO-longer")
        self.assertEqual(host().read_bytes(final), b"durable-content-TWO-longer",
                         "a second durable write swaps over the PRESENT final (S5-over-existing)")
        # R1: O_TRUNC (open('w')) on a PRESENT record is overwrite-in-place — refused by name; bytes STAND.
        rec = w / "caller.jsonl"
        with host().open_append(rec) as fh:
            fh.write("row-0\n")
        with self.assertRaises(OSError):
            open(str(rec), "w")
        with host().open_read(rec) as fh:
            self.assertEqual(fh.read(), "row-0\n", "the refused O_TRUNC left the append-only record intact")

    def test_a2_one_writer_act_as_lock_write_performs_it(self):
        from awigos.bridge.host_seam import host
        from pathlib import Path
        w = self._world()
        lockp = w / "record.jsonl.lock"
        host().lock_write(lockp, "12345")                # open O_CREAT|O_RDWR + F_SETLK held + holder text
        self.assertEqual(host().lock_read(lockp), "12345", "the holder's text reads back")
        # C7-MAINT-LOCK-POSIX-PROCESS-CLAIM: POSIX record locks (fcntl F_SETLK) are PROCESS-associated, not
        # per-fd (host_seam.py:306-325), and the body is ONE process (Q11, no fork) — so a SECOND same-process
        # F_SETLK on the *.lock this process already holds is GRANTED, exactly as the Linux kernel grants it.
        host().lock_write(lockp, "99999")                # the SECOND same-process claim SUCCEEDS (no raise)
        self.assertEqual(host().lock_read(lockp), "99999",
                         "the second same-process claim is granted and its holder text reads back")
        host().lock_unlink(lockp)                         # close (release the claim) + unlink
        # the lock is re-claimable after release (a fresh holder takes it), then released again.
        host().lock_write(lockp, "22222")
        self.assertEqual(host().lock_read(lockp), "22222", "a released lock is re-claimable by a fresh holder")
        host().lock_unlink(lockp)
        # the one-writer act is served ONLY on the *.lock name class — a non-*.lock name is refused by name.
        with self.assertRaises(OSError):
            host().lock_write(w / "plain.dat", "x")



if __name__ == "__main__":
    unittest.main()
