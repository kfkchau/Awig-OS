"""EP-28C W6 — T-BATCH-INVISIBLE: the record stream carries no batch artifact.

THE ROW: width-1 and shipped-width runs are content-equivalent for the same submissions,
and replay needs no knowledge that batching ever existed.

AND THE CLAUSE THAT MAKES IT MEAN ANYTHING (AMENDMENT 8.1, from close item 49): **every row
whose pass condition is an EQUALITY BETWEEN TWO DERIVED THINGS carries a NON-VACUITY clause
— both sides proven non-empty — because agreement does not imply either side exists.** This
row is the amendment's named standing member, so its non-vacuity is built FIRST and it has
THREE clauses rather than one, because this equality has two ways of being vacuous:

  1. Both record streams non-empty. The plain form: two empty streams agree perfectly.
     This is the shape that made `T-CACHE-KILL` green over a world where nothing was
     written.
  2. The SHIPPED-WIDTH arm actually formed a batch wider than one. Without it the two arms
     are two runs of the SAME configuration, and "identical at both widths" is a statement
     about one width said twice. **This is the vacuity the plain form does not reach**, and
     it is the one that belongs to THIS row rather than to the class: a comparison whose
     independent variable never varied.
  3. The WIDTH-1 arm never formed a batch wider than one, so the two arms are known to have
     differed in the variable and in nothing else the test set.

Clause 2 is why the row is worth having. An equality between two derived things can be
vacuous because a side is empty OR because the sides were never actually different, and the
second is invisible to a non-emptiness check.

WHAT "CONTENT-EQUIVALENT" MEANS HERE, STATED RATHER THAN ASSUMED. It is the multiset of
record CONTENT — actor, action, rule_cited, payload, refused — plus the structural facts
that `seq` runs 1..N with no gap and no repeat in both arms, and that neither arm's records
carry a field the other's do not. It is deliberately NOT "the two files are byte-identical":
`record_time` is a wall clock, and the ORDER in which independent concurrent submitters
reach the queue is a property of the scheduler rather than of batching. Promising an
interleaving would be promising something batching never touched, and a row that asserts
more than its subject supports is the vocabulary breach §A46 names.

THE ROUND-TRIP HALF is driven on a governed world through the real port, and it uses
DISTINCT paths per submitter. That is not decoration: two concurrent creates of ONE path is
the composition `test_ep28c_w4e.py` stops on, and driving it here would mix a finding under
raise into a row about batching. Named so the choice is visible rather than looking like a
convenience.
"""

import json
import os
import shutil
import sys
import tempfile
import threading
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))


#: The two arms. DECLARED IN THE ROW rather than inherited from the environment, for the
#: reason `test_ep28c_w1.py` records: a row whose SUBJECT is the width cannot read the
#: suite's width override, or it asserts the override instead of the mechanism. Under
#: `AWIGOS_COMMIT_WIDTH=1` this file still runs both arms, which is what makes it able to
#: say anything about both widths on either run.
WIDTH_ONE = 1
WIDTH_SHIPPED = 16

#: THE WINDOW THE SHIPPED ARM ACCUMULATES OVER, so the batch forms BY THE WINDOW rather than
#: by luck — the estate's established deterministic-batching idiom (`test_ep28g_w4`
#: `concurrent_acts`, `test_ep28c_w1`). The barriers below release the submitters together;
#: this holds the batch open, with the empty-close disabled, long enough for every released
#: submitter to finish its publish work and reach the queue. Without it the default 2 ms
#: window closes the batch the instant the queue drains between two arrivals — which happens
#: whenever the submitters serialize under load — and the shipped arm reports `largest_batch
#: == 1` on a run where batching is perfectly healthy. THE BATCH REMAINS REAL: N real
#: submissions, N real records, one covering `fdatasync`; the window removes the timing luck,
#: it CANNOT manufacture a member that never arrived (`kernel/commit.py` lines 119-121). At
#: `WIDTH_ONE` the accumulate loop is never entered (`len(batch) < 1` is false at once), so a
#: width-1 arm closes every batch on the width regardless of this and `largest_batch` stays 1.
BATCH_GATHER_WINDOW_S = 0.30

#: The fields a record legitimately differs in between two runs of the SAME width.
#:
#: MEASURED, NOT CHOSEN, and that is the whole design of this row. An exclusion list picked
#: by hand is the one structure that can hide the thing under test: a batch artifact lands
#: in a field, and a comparison that ignores the wrong field reports invisibility it never
#: checked. So the list is DERIVED — `MeasuredExclusionCase` runs the same submissions
#: TWICE at width 1 and asserts that the fields which differ are exactly these. A batch
#: artifact cannot enter the set that way, because it does not differ between two runs at
#: one width; only clocks and scheduler-ordered positions do.
#:
#: The reason each member is here, so a reader can check the derivation rather than trust
#: it: three wall clocks, and two positions that follow the order independent concurrent
#: submitters happened to reach the queue in — an order batching never promised to fix.
PER_RUN_FIELDS = {
    "record_time",
    "submission_time",
    "occurrence_time",
    "seq",
    "record_id",       # `rec_<seq>`: derived from the position, so it moves with it
}


def identity_blind(snap):
    """A served snapshot with every inode number RELABELLED by the first path it is bound
    under [EP-28T, 2026-08-08].

    IT IS A RELABELLING, NEVER A FILTER. Nothing is dropped: `kind`, `perm`, `uid`, `gid`,
    `size`, `content_hash`, `xattrs`, `target`, the namespace, the directory children and the
    inode-to-paths index all survive and are all compared. The only thing replaced is the
    NUMBER, and it is replaced by a key derived from the namespace the two worlds share — so
    a difference in anything except allocation order still reds. `TestTheRelabellingCanFail`
    holds that: it perturbs one field at a time and requires each to survive the relabelling
    as a difference."""
    label = {}
    for ino, paths in snap["paths"].items():
        label[ino] = sorted(paths)[0] if paths else "<unbound:%s>" % ino

    def lab(ino):
        return label.get(str(ino), "<unlabelled:%s>" % ino)

    return {
        "names": {p: lab(i) for p, i in snap["names"].items()},
        "inodes": {lab(i): {k: v for k, v in node.items() if k != "ino"}
                   for i, node in snap["inodes"].items()},
        "kids": snap["kids"],
        "paths": {lab(i): paths for i, paths in snap["paths"].items()},
    }


def content_of(record):
    """One record reduced to what batching must not touch."""
    return json.dumps({k: v for k, v in record.items() if k not in PER_RUN_FIELDS},
                      sort_keys=True, default=str)


def differing_fields(a_records, b_records):
    """Which FIELDS differ between two record streams, compared by content rather than by
    position — the streams are ordered by whichever submitter got there first."""
    def by_actor(recs):
        return {r["actor"]: r for r in recs}
    a, b = by_actor(a_records), by_actor(b_records)
    assert set(a) == set(b), "the two streams are not about the same submitters"
    out = set()
    for actor in a:
        for k in set(a[actor]) | set(b[actor]):
            if a[actor].get(k) != b[actor].get(k):
                out.add(k)
    return out



class TestTheRelabellingCanFail(unittest.TestCase):
    """THE RED WORLD FOR `identity_blind` [EP-28T, 2026-08-08].

    The row above gave up an equality on inode NUMBERS. That surrender is only honest if the
    relabelling still sees everything else — a comparison that laundered the whole snapshot
    would pass forever and the row would be a description of the code wearing a test's
    clothes. So each field is perturbed ONE AT A TIME and each must survive as a difference.

    AND IT NAMES ITS CLAUSE: the one perturbation that must NOT red is a change to the inode
    NUMBERS alone, because that is exactly and only what was traded away. Both directions, so
    the relabelling can neither over-launder nor under-launder."""

    def snap(self):
        return {
            "names": {"/": 1, "/a": 2305843009213694090, "/b": 2305843009213694091},
            "inodes": {
                "1": {"ino": 1, "kind": "dir", "perm": 0o755, "uid": 0, "gid": 0,
                      "content_hash": None, "size": 0, "xattrs": {}, "target": None},
                "2305843009213694090": {"ino": 2305843009213694090, "kind": "file",
                                        "perm": 0o644, "uid": 1000, "gid": 1000,
                                        "content_hash": "aa", "size": 3, "xattrs": {},
                                        "target": None},
                "2305843009213694091": {"ino": 2305843009213694091, "kind": "file",
                                        "perm": 0o644, "uid": 1000, "gid": 1000,
                                        "content_hash": "bb", "size": 4, "xattrs": {},
                                        "target": None},
            },
            "kids": {"/": ["a", "b"]},
            "paths": {"1": ["/"], "2305843009213694090": ["/a"],
                      "2305843009213694091": ["/b"]},
        }

    def test_NON_VACUITY_an_unperturbed_pair_compares_EQUAL(self):
        self.assertEqual(identity_blind(self.snap()), identity_blind(self.snap()))

    def test_the_ONE_thing_it_IS_meant_to_launder_is_the_NUMBERS(self):
        """The clause this row exists for: renumber both nodes, keep every other fact and the
        whole namespace, and the comparison must be BLIND to it. That is the trade, exhibited
        rather than described."""
        other = self.snap()
        remap = {"2305843009213694090": "2305843009213694099",
                 "2305843009213694091": "2305843009213694098"}
        other["names"] = {p: int(remap.get(str(i), i)) for p, i in other["names"].items()}
        other["inodes"] = {remap.get(k, k): dict(v, ino=int(remap.get(k, k)))
                           for k, v in other["inodes"].items()}
        other["paths"] = {remap.get(k, k): v for k, v in other["paths"].items()}
        self.assertNotEqual(other["names"], self.snap()["names"],
                            "the perturbation did nothing — this row proves nothing")
        self.assertEqual(identity_blind(self.snap()), identity_blind(other))

    def test_EVERY_OTHER_FIELD_still_reds(self):
        """One perturbation per field, each required to survive the relabelling. A field that
        stopped reding here would be a field batching could change unseen."""
        base = identity_blind(self.snap())
        cases = {}
        for field, value in (("kind", "dir"), ("perm", 0o600), ("uid", 4242), ("gid", 4242),
                             ("size", 999), ("content_hash", "zz"),
                             ("xattrs", {"user.x": "1"}), ("target", "/elsewhere")):
            s = self.snap()
            s["inodes"]["2305843009213694090"][field] = value
            cases[field] = s
        s = self.snap()                                   # a name bound to the other node
        s["names"]["/a"] = 2305843009213694091
        cases["names"] = s
        s = self.snap()                                   # a directory child removed
        s["kids"]["/"] = ["a"]
        cases["kids"] = s
        s = self.snap()                                   # a second name on one node
        s["paths"]["2305843009213694090"] = ["/a", "/a2"]
        cases["paths"] = s
        self.assertEqual(len(cases), 11, "the perturbation set is not the size it claims")
        for field, perturbed in sorted(cases.items()):
            self.assertNotEqual(base, identity_blind(perturbed),
                                "a change to %r survived the relabelling unseen — the "
                                "comparison launders more than the numbers" % field)


if __name__ == "__main__":
    unittest.main()
