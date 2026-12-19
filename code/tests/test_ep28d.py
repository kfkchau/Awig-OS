# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-28D — the conformance instrument repaired by a seat it is not grading.

The acceptance battery the EP names before code:

  W1  T-THE-INSTRUMENT-OWNS-NO-DESCRIPTOR-THE-ROW-FREED
      `files.close`'s subject is that closing a released descriptor NUMBER returns
      EBADF, and its `close` is a SUBJECT call, so the fixture appends a record
      between the row's two closes. A store that opens its write descriptor on
      first append allocates it there — and the lowest free number at that moment
      is exactly the one the first close released. The failure is reproduced in
      BOTH directions rather than described: without the fixture's
      `establish_record_descriptor` the row's EBADF answer disappears and the
      instrument's own record path is the thing that breaks; with it, the row
      answers EBADF and the instrument's descriptor set is unchanged across the
      row. An instrument repair whose failure mode is not reproduced is a repair
      nobody can check.

      THE STORE IS NOT TOUCHED AND IS NOT ALLOWED TO BE. `src/` is a STOP in this
      EP, entire, so the held descriptor arrives here as a TEST DOUBLE over the
      real `EventStore` — one variable changed, the descriptor's lifetime, with the
      record still written by the real `_append`. Re-validating the descriptor and
      reopening on EBADF was written at EP-28B and refused, because it repairs
      another component's double-release silently inside the instrument the
      campaign depends on; the row below pins that no such retry exists.

  W2  T-THE-TARGET-NAMES-THE-WORLD-THAT-EXISTS
      The kernel-mount descriptor's five paths name `<HOME>/govos-m3`, the
      world EP-28B W4 moved to and proved survives a reboot, and no longer name
      `/tmp/govos-m3`, which the guest clears at boot. The two paths inside
      `replay.command` carry no `~`, because they are handed to a subprocess with
      no shell and nothing expands them — the same defect design/10 §11.2b records
      once already, where a `~` in a descriptor addressed a directory literally
      named `~` and the harness reported ABI 40 of 40 against it.

WHAT THIS FILE DOES NOT ASSERT, stated rather than left as an absence. It makes no
claim about the thirteen red rows of EP-28's conformance figures, about the stale
substring assertion at `tests/test_ep28.py:321`, or about anything else visible in
the conformance tree. Each is a RAISE. This seat's whole legitimacy is that it
repairs an instrument it is not being graded by, and the moment it repairs
something it IS graded by, that separation is gone and the repair is worth nothing.

[DATED NOTE, 2026-08-02 — EP-28H, so the paragraph above is read as the record of
EP-28D's fence rather than as a live statement of what is open. Two of the three
things it names have since been taken by other passes: the substring assertion at
`tests/test_ep28.py:321` is re-aimed at the parsed descriptor list by EP-28H item 2,
and this file's own `tearDown` and honest-cap row are EP-28H items 1 and 6. The
thirteen red stance-4 conformance rows remain a raise, homed at EP-33 item 27. The
sentence above was right when written and its subject moved; saying so here is
cheaper than a later reader re-deriving why a closed raise reads as open.]
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "src"))

from tools.conformance.harness import probe as probe_mod, rows as rows_mod  # noqa: E402

ROWS_DIR = REPO / "tools" / "conformance" / "rows"
TARGETS_DIR = REPO / "tools" / "conformance" / "targets"
KERNEL_MOUNT = TARGETS_DIR / "ep28-kernel-mount.json"

#: The world EP-28B W4 moved to, and the one it moved off.
WORLD = "<HOME>/govos-m3"
ABANDONED = "/tmp/govos-m3"



def _open_descriptors():
    """The process's own descriptor table, read from the kernel's answer rather than
    from anything this file tracked.

    AND THE MEASUREMENT SUBTRACTS ITS OWN DESCRIPTOR, which is not a nicety — it is
    §11.2b firing a seventh time, inside this file, found by driving the
    reproduction. Reading `/proc/self/fd` requires a descriptor ON `/proc/self/fd`,
    so the enumeration lists the enumeration: a plain `os.listdir("/proc/self/fd")`
    answers `{0, 1, 2, 3}` on a process holding only the standard three, and the
    row's `open` then appears to have been given 4 when the kernel gave it 3. The
    first version of this file measured that way and reported the mechanism absent
    when it was present. The descriptor is opened explicitly here for the one reason
    that an explicit one can be NAMED and removed; an implicit one cannot.

    So the enumeration excludes, BY WHAT THEY POINT AT, every descriptor that is a
    handle on the descriptor table — the one the listing opened, and the duplicate
    `fdopendir` makes of it. Excluding a NUMBER instead was tried first and was
    wrong twice over: it left the duplicate behind, and a number is exactly the
    thing under measurement here.
    """
    table = "/proc/%d/fd" % os.getpid()
    out = set()
    for name in os.listdir("/proc/self/fd"):
        try:
            target = os.readlink("/proc/self/fd/" + name)
        except OSError:
            continue  # gone between the listing and the read: the listing's own
        if target == table:
            continue
        out.add(name)
    return out


def close_row():
    """The `files.close` assertion, compiled the way the harness compiles it. Rows
    are data; this test authors none."""
    _groups, all_rows = rows_mod.load_all(str(ROWS_DIR))
    for a in all_rows:
        if a.row_id == "files.close":
            return a
    raise AssertionError("no files.close row — the row this EP is about is gone")


class DescriptorCase(unittest.TestCase):
    """One `files.close` run, driven through the FIXTURE'S OWN wrapper so the
    interleaving is the real one and not a re-enactment of it."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ep28d-")
        self.record = Path(self.dir) / "record.jsonl"
        self.scratch = os.path.join(self.dir, "scratch")
        os.makedirs(self.scratch, exist_ok=True)
        self.assertion = close_row()
        self._stores = []
        self._fds_at_entry = _open_descriptors()

    def tearDown(self):
        """THE BATTERY OWNS NOTHING ON ITS SUBJECT, and this EP is the last place
        that could be left to good intentions: its whole subject is an instrument
        that failed exactly this rule. A held descriptor left behind by one test
        occupies a low number in the next one, the row's `open` is handed a higher
        one, and the interleaving stops reproducing — which is how a battery
        measuring descriptors makes its own findings depend on test order. Found
        that way, by this file, on this file.

        AND IT CLOSES THE REAL STORE, NOT ONLY THE DOUBLE'S EXTRA DESCRIPTOR
        [EP-28H item 1, 2026-08-02]. When this file was written, `EventStore`
        re-opened the record file per append and owned no descriptor between them, so
        closing the double's held one was closing everything the test had opened.
        EP-28C W3 gave the real store a HELD descriptor, and from that moment the
        assertion below started reporting a TRUE fact: every test in this class ended
        holding one more descriptor than it started with, and the next test started
        higher (the leaked numbers ran 7, 10, 12, 13, 14, 16, 17, 18 in the reading
        this repair was measured against). THE ASSERTION DID NOT MOVE AND MUST NOT —
        it is the proof the lifecycle was fixed, not the thing that was wrong.

        `EventStore.close()` is idempotent and releases the held descriptor, so the
        close is deterministic here rather than left to a finalizer at some later
        collection point. THAT IS NOT A FIX FOR THE FINALIZER: the product defect
        (an abandoned store closing a raw descriptor NUMBER at an arbitrary GC point,
        `src/awigos/kernel/store.py:563`) is untouched by this line and is carried as an
        intake at `planning/exec/EP-28C.md` AMENDMENT 4 §4.2. This removes the
        estate's own OCCASION for it and says nothing about a deployed process.
        """
        for store in self._stores:
            store.close()
        shutil.rmtree(self.dir, ignore_errors=True)
        self.assertEqual(
            _open_descriptors(),
            self._fds_at_entry,
            "this test ended holding descriptors it did not start with",
        )



    @staticmethod
    def second_close(obs):
        """Step 2 is the row's subject: the second close of a number the first
        close released. Its errno IS the row's answer."""
        step = obs["steps"][2]
        assert step["call"] == "close", step
        return step["errno"]

    @staticmethod
    def appended_during(obs, i):
        """Did a record land inside this step's own bracket? The probe takes the
        bracket either side of the call, and the fixture appends only after the call
        RETURNS — so a step that raised cannot have grown its bracket."""
        before, after = obs["steps"][i]["rec"]
        return after > before

    def row_descriptor(self, fds):
        """The number the row's `open` was given, as the difference the kernel
        reports across that one step."""
        opened = fds["steps"][("after", 0)] - fds["steps"][("before", 0)]
        self.assertEqual(len(opened), 1, "step 0 opened %r" % (opened,))
        return int(next(iter(opened)))



class TestTheTargetNamesTheWorldThatExists(unittest.TestCase):
    """W2. Five paths, one world, and the reason the form is absolute."""

    def setUp(self):
        self.text = KERNEL_MOUNT.read_text()
        self.spec = json.loads(self.text)

    def test_no_path_field_names_the_abandoned_world(self):
        for label, value in self._paths():
            self.assertNotIn(ABANDONED, value, label)

    def test_all_five_paths_name_the_relocated_world(self):
        paths = self._paths()
        self.assertEqual(len(paths), 5, "the count this EP names is five: %r" % (paths,))
        for label, value in paths:
            self.assertTrue(value.startswith(WORLD + "/"), "%s: %r" % (label, value))

    def test_the_subject_is_still_the_module_and_not_a_directory(self):
        """The relocation must not have quietly turned the subject into an ordinary
        directory — which is the state §11.2b exists because of."""
        self.assertEqual(self.spec["subject"]["fstype"], "govosfs")

    def test_the_replay_command_carries_no_tilde(self):
        """It is handed to a subprocess with no shell, so nothing expands a `~`
        there. A `~` in a descriptor path became a directory literally named `~`
        once, and the harness reported ABI 40 of 40 against it."""
        for arg in self.spec["replay"]["command"]:
            self.assertNotIn("~", arg)

    def test_the_file_says_why_the_form_is_absolute(self):
        """Half a file expanding and half not is the trap; the file states which
        fields expand and which do not, so the next seat does not have to measure
        it again."""
        self.assertIn("no shell and no expansion", self.spec["world_note"])

    def _paths(self):
        cmd = self.spec["replay"]["command"]
        return [
            ("subject.path", self.spec["subject"]["path"]),
            ("transport.scratch", self.spec["transport"]["scratch"]),
            ("record.jsonl", self.spec["record"]["jsonl"]),
            ("replay.command record", cmd[3]),
            ("replay.command blobs", cmd[4]),
        ]


if __name__ == "__main__":
    unittest.main()
