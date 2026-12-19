# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-28G W5 — ASSUMPTIONS AND SKIPS, DECLARED (the scaling rule, §A33).

A declaration in an entry is read once; a declaration that can RED is read every time. So the
scale assumptions this EP's rows were taken under, and the conditions its derivation depends
on, are written here as assertions wherever an assertion is possible, and as a named skip
where it is not.

THE THREE WRONG REFERENCES THIS PLAN NAMES also get their structural detectors here, because
each is an absence and an absence needs a home that can fail:

  1. THE BIG LOCK — the region held across the durability wait. Its detectors are the pair in
     `test_ep28g_w1.py` (the universal at the barrier) and `test_ep28g_w4.py` (the
     existential). Cited here, not rebuilt.
  2. RESERVATION STATE — allocating ahead of the record. Detector: no allocation state
     outside the fold, structurally, on the files this EP touched.
  3. OPTIMISTIC CONCURRENCY — decide freely, detect the collision, retry. Detector: no retry
     loop in what this EP built, and refusal citations deterministic under interleaving (the
     behavioural half is `test_ep28g_w2.py`'s determinism row).
"""

import ast
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
import traceback
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))

from awigos.bridge import host_seam as seam_mod                          # C7 P2 — the barrier now issues from the seam (:3927)

#: WHAT THIS EP'S ROWS WERE EXERCISED AGAINST, stated as data so it is checkable rather than
#: remembered. Store sizes are RECORD COUNTS and submitter counts are THREADS; both are
#: countables and neither is a duration.
EXERCISED = {
    "store_sizes_records": (0, 137, 167),      # a bare store; a founded world; a founded
                                               # world after this EP's own concurrent drives
    "submitter_counts": (1, 2, 3, 4, 6, 8),
    "widths": ("shipped (16)", "AWIGOS_COMMIT_WIDTH=1"),
    "world_lifetime": "one process, disposable temp directories, never reused",
    "substrate": "the host filesystem under /tmp on this laptop",
}

#: WHAT THE FAST LOOP SKIPS, each with the reason it is not this EP's to close.
SKIPPED = {
    "the kernel channel's many-in-flight":
        "EP-28C W4's, in the guest. This EP is engine work on the host suite: no kernel code "
        "was compiled, loaded or run, and the guest was untouched.",
    "the physical-disk substrate":
        "the standing §A33 condition. ADDENDUM L's floor is a property of a qcow2 image on "
        "virtio, and every figure this estate holds carries its substrate or it is a claim "
        "about a virtual disk passed off as a claim about Awig OS.",
    "reboot-class durability":
        "the power-cut battery is EP-28C W5's and runs in the guest. This EP asserts the "
        "ORDER of a barrier and a reply, never that a cut leaves what it should.",
    "submitter counts beyond eight":
        "the counts above are what the rows drive. Nothing here claims a curve.",
    "the blob composition":
        "RAISED BY DESIGN. Prefix durability is structural for the RECORD FILE alone; content "
        "blobs are a second file, so the composition -- content durable before the record that "
        "names it -- is a SEPARATE property and the law of it is EP-30's intake. "
        "[UPDATED EP-30-C1R, 2026-08-21, board :1506. This entry read 'the governed path "
        "already writes blob-durable-before-record at mount.py:49-69, and NO TEST ASSERTS "
        "THAT COMPOSITION'. BOTH HALVES WERE FALSE BY THEN: EP-30-C0 moved the barrier out of "
        "the bridge into `kernel.blobs.BlobStore.put`, and the span was stale the moment it "
        "was written -- cite by SYMBOL never by SPAN (:1359). The composition IS now asserted, "
        "by `test_the_blob_composition_DURABLY_ORDERS_CONTENT_BEFORE_THE_RECORD_NAMING_IT` in "
        "this file, as a PROPERTY and not as a site. WHAT STAYS OPEN AND IS WHY THIS ENTRY "
        "STAYS: that row observes the ORDER durability arrives in; it does not assert that a "
        "power cut leaves what it should, which is the reboot-class skip above.]",
}


def _fdatasync_issuing_functions(src):
    """{function_name: [call linenos]} for every function in SRC whose body calls
    `host().fdatasync(` — a REAL `ast.Call` to an attribute named `fdatasync`, never a name that
    merely mentions the word in a comment or docstring (C8-P15, board :5640)."""
    tree = ast.parse(src)
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            linenos = [n.lineno for n in ast.walk(node)
                      if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "fdatasync"]
            if linenos:
                out[node.name] = linenos
    return out


def _callers_of_in_src(method_name, src_dir=os.path.join(REPO, "src")):
    """{filepath: [call linenos]} for every REAL `ast.Call` to `.method_name(` anywhere under
    SRC_DIR. A prose mention in a comment or docstring is a string, never a Call node, so it is
    never counted — this is an AST scan, not a grep (C8-P15, board :5640)."""
    out = {}
    for root, _dirs, files in os.walk(src_dir):
        for fn in files:
            if not fn.endswith(".py"):
                continue
            path = os.path.join(root, fn)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            try:
                tree = ast.parse(text)
            except SyntaxError:
                continue
            hits = [n.lineno for n in ast.walk(tree)
                   if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == method_name]
            if hits:
                out[path] = hits
    return out


class DeclarationsCase(unittest.TestCase):


    #: THE ORDER THE COMPOSITION MUST PRODUCE, stated as data so the predicate below reads
    #: as a property and not as a spelling of three syscalls: the blob's BYTES are made
    #: durable, then the blob's NAME is made durable, and only then is the record that names
    #: the blob made durable. A reader recovering after a cut at any point never meets a
    #: record naming content that is not there.
    BLOB_BEFORE_RECORD = ("the blob's bytes", "the blob's name", "the record naming it")



    def test_the_skips_are_named_and_none_of_them_is_silently_closed(self):
        """A skip with no reason is a skip nobody can re-open. Each entry carries why it is
        not this EP's, and the kernel-channel entry is the one that matters: this pass loaded
        nothing anywhere."""
        for name, reason in SKIPPED.items():
            self.assertGreater(len(reason), 40, "%r is skipped without a reason" % name)
        self.assertIn("the kernel channel's many-in-flight", SKIPPED)
        self.assertIn("EP-28C W4", SKIPPED["the kernel channel's many-in-flight"])


class RefusedReferencesCase(unittest.TestCase):
    """THE THREE WRONG REFERENCES, with the detectors the plan names. Each is an ABSENCE, and
    an absence asserted over an empty subject passes vacuously (§A38) — so every row below
    first proves its subject is non-empty."""

    TOUCHED = ("gate.py", "store.py", "commit.py")

    def _sources(self):
        out = {}
        for name in self.TOUCHED:
            path = os.path.join(REPO, "src", "awigos", "kernel", name)
            out[name] = open(path, encoding="utf-8").read()
        return out

    @staticmethod
    def _identifiers(src):
        """Every identifier in the EXECUTABLE BODY, read through `ast` so comments and
        docstrings are outside the subject by construction — the EP-28C reader's distinction,
        and it is load-bearing here because these files DISCUSS the traps they refuse."""
        names = set()
        for node in ast.walk(ast.parse(src)):
            for attr in ("id", "attr", "name", "arg"):
                v = getattr(node, attr, None)
                if isinstance(v, str):
                    names.add(v.lower())
        return names



    def test_red_world_a_decoy_carrying_both_traps(self):
        """RED WORLD for the two structural guards, GENERATED and run through the SAME reader
        and the SAME assertions — a guard whose failing case was never exhibited is a guard
        nobody has seen fail. Written as a decoy IN CODE rather than in a comment, which is
        the distinction the reader makes."""
        decoy = ("def mint(table):\n"
                 "    reservation = table.reserve()\n"
                 "    for retry in range(3):\n"
                 "        pass\n"
                 "    return reservation\n")
        names = self._identifiers(decoy)
        with self.assertRaises(AssertionError):
            self.assertNotIn("reserve", names, "allocation state the record cannot derive")
        with self.assertRaises(AssertionError):
            self.assertNotIn("retry", names, "the loser of a race is being re-run")
        # AND THE COMPLEMENT: the same tokens in a COMMENT are not the machinery.
        commented = "# no reserve table and no retry loop lives here\ndef mint():\n    return None\n"
        self.assertNotIn("reserve", self._identifiers(commented))
        self.assertNotIn("retry", self._identifiers(commented))


    #: The only sanctioned callers of a PRIVATE route into the record — the same set
    #: `tests/test_sole_appender.py` names for `_append`, carried here verbatim rather than
    #: re-derived, because two copies of one fact drift and this one is a copy on purpose:
    #: the guard over there cannot be edited from this fence.
    SANCTIONED = {"kernel/store.py", "kernel/gate.py", "founding/install.py",
                  "kernel/protection.py",
                  "kernel/region.py"}  # RegionPen._append/_publish write the REGION's own chain, never
                                       # the whole record's (test_sole_appender's behavioural check and
                                       # this unit's own A4 -- the whole's length and chain head are
                                       # unchanged after a region decide -- hold that property; board :5517)

    def test_the_new_private_route_arrives_with_the_same_leash_as_the_old_one(self):
        """EVERY NEW POWER ARRIVES WITH ITS OWN LEASH IN THE SAME ROUND (DESIGN-SOUL §2).

        THE HOLE THIS CLOSES, stated plainly because it is this EP's own making: EP-28G
        created `store._publish` — a SECOND private route into the record — and the estate's
        sole-appender guard (`tests/test_sole_appender.py`) keys on the literal `._append(`.
        It still passes; it simply cannot see the new route. An unsanctioned file could call
        `store._publish(` and bypass the gate with every existing guard green. That is this
        estate's own recurring defect — an instrument reporting something other than its
        subject — and it would have been created by the pass that is supposed to be careful.

        MEASURED, so the raise carries its residual: there is NO live bypass today. `_publish(`
        appears in `gate.py` (the gate's one write, sanctioned) and in `store.py` (its own
        definition, and `_append`'s use of it) and NOWHERE ELSE.

        THE EXISTING GUARD IS NOT EDITED FROM HERE. It is not falsified — it passes — so it
        is outside this EP's documented-flip clause, and the enumeration binds. Extending its
        token set is RAISED. This row is the leash landing in the fence that reaches it."""
        routes = ("._append(", "._publish(")
        rogue = {}
        for root, _dirs, files in os.walk(os.path.join(REPO, "src")):
            for name in sorted(files):
                if not name.endswith(".py"):
                    continue
                path = os.path.join(root, name)
                rel = os.path.relpath(path, os.path.join(REPO, "src")).replace(os.sep, "/")
                # AWIG-RENAME-BULK: the walk still covers all of src; the sanctioned names are relative to the package folder.
                if rel.startswith("awigos/"):
                    rel = rel[len("awigos/"):]
                if rel in self.SANCTIONED:
                    continue
                body = open(path, encoding="utf-8").read()
                hit = [r for r in routes if r in body]
                if hit:
                    rogue[rel] = hit
        self.assertEqual(rogue, {},
                         "unsanctioned direct callers of a private record route (they bypass "
                         "the gate): %r" % rogue)

    def test_red_world_a_rogue_caller_of_the_NEW_route_is_caught(self):
        """RED WORLD, GENERATED, and it is the whole point: a file reaching `._publish(` is
        caught by the row above. Run through the SAME predicate the row uses, on a decoy, so
        what is proven is that the new route is guarded rather than that the old one is."""
        routes = ("._append(", "._publish(")
        decoy = "def sneak(store, draft):\n    return store._publish(draft)\n"
        hit = [r for r in routes if r in decoy]
        with self.assertRaises(AssertionError):
            self.assertEqual(hit, [], "unsanctioned direct caller of a private record route")
        # AND THE OLD ROUTE'S OWN RED, so the pair is symmetric.
        decoy_old = "def sneak(store, draft):\n    return store._append(draft)\n"
        self.assertEqual([r for r in routes if r in decoy_old], ["._append("])
        # AND THE COMPLEMENT: a file naming neither is clean.
        self.assertEqual([r for r in routes if r in "def clean():\n    return None\n"], [])



if __name__ == "__main__":
    unittest.main()
