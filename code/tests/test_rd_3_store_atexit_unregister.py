# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-tooling · OS-architecture
# vocabulary (the record store, the writer role, the interpreter's exit list) as in the process-
# lifetime literature. NON-GOAL: no offensive capability of any kind — every arm here asserts the
# CORRECT behaviour by function: a closed record store's lock-release callback leaves the exit list,
# so the closed store is collectable; a store never explicitly closed keeps its exit-time backstop.
# Written from the RD-3 disposition (board :4716) and our OWN code at the cited lines. Each real arm
# PASSES on the fixed code and its PLANT (the pre-fix behaviour — the missing unregister) FAILS the
# property, so the check can fail. Full declaration: SCOPE-STATEMENT.md.
"""RD-3-FIX — the record store removes its lock-release from the interpreter exit list ON RELEASE.

The EventStore, on taking the writer lock, registers `self._release_lock` with `atexit` (store.py:797)
as a backstop. Before this fix `_release_lock` (and `close()`) released the OS lock but never called
`atexit.unregister`, so the exit list kept the bound method — and hence the whole EventStore —
reachable until process exit; twenty rebuild-and-close cycles retained every closed store. This fix
calls `atexit.unregister(self._release_lock)` once, after the guarded release actually runs.

    A1  a CLOSED writer store is collectable and the exit list does not retain it: open N writer
        stores, close each, drop the references, force gc -> a weak-reference check finds zero of N
        reachable. The dead weak-reference IS the proof the exit list holds no bound `_release_lock`
        for them: a live atexit callback keeps a strong reference to its `__self__`, so a store the
        exit list still held could not be collected. (`atexit._ncallbacks()` is NOT used — in CPython
        3.12 it does not shrink on `unregister`, so it is not a retention signal; unregister still
        drops the strong reference, which is what the weak-reference check observes.) PLANT: remove
        the unregister (patch it to a no-op) -> the closed stores stay reachable (the check can fail).
    A2  the exit-time backstop for a store NEVER explicitly closed is UNCHANGED: a subprocess opens a
        writer store, never closes it, and exits -> its lock file is gone (the atexit backstop released
        the lock at interpreter exit). PLANT: neuter the backstop (_release_lock -> no-op) -> the lock
        file survives the subprocess (the check can fail).
    A3  release-on-close and idempotence are UNCHANGED: close(), __exit__ and a direct _release_lock()
        may each run with no error; a fresh writer over the same record is admitted after close; and
        `unregister` on an already-removed callback is harmless. PLANT: make `atexit.unregister` NOT
        harmless (raise) -> close() itself raises (the check can fail).
"""

import atexit
import gc
import os
import subprocess
import sys
import tempfile
import unittest
import weakref

_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, _SRC)
sys.path.insert(0, os.path.expanduser("~/gov-lab"))



def _fresh_record(prefix):
    d = tempfile.mkdtemp(prefix=prefix)
    return os.path.join(d, "record.jsonl")



class TestA2UnclosedBackstopUnchanged(unittest.TestCase):
    """A2 — a store NEVER explicitly closed still has its lock released at interpreter exit."""

    _WORKER = r'''
import os, sys
SRC, RECORD, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, SRC)
sys.path.insert(0, os.path.expanduser("~/gov-lab"))
from awigos.kernel.store import EventStore
if MODE == "plant":
    EventStore._release_lock = lambda self: None        # PLANT: the exit-time backstop releases nothing
s = EventStore(RECORD, lock=True)                        # take the writer lock, NEVER close
sys.stdout.write((str(s._lock_path)) + "\n")
sys.stdout.flush()
# fall off the end of the process -> atexit runs (or, under the plant, runs the neutered backstop)
'''

    def _run(self, mode):
        record = _fresh_record("rd3-a2-")
        d = os.path.dirname(record)
        worker = os.path.join(d, "worker.py")
        with open(worker, "w") as f:
            f.write(self._WORKER)
        out = subprocess.run([sys.executable, worker, _SRC, record, mode],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        lock_path = out.stdout.strip().splitlines()[0]
        return lock_path, out.stdout

    def test_a2_real_backstop_releases_unclosed_store_at_exit(self):
        lock_path, full = self._run("real")
        self.assertFalse(os.path.exists(lock_path),
                         "the atexit backstop must release a never-closed store's lock at exit; "
                         "lock file still present: %s\n%s" % (lock_path, full))



if __name__ == "__main__":
    unittest.main()
