# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: systems-architecture ·
# Vocabulary is OS-architecture per OS textbooks and the seL4/gVisor literature.
# NON-GOAL: no offensive capability of any kind. Full declaration: SCOPE-STATEMENT.md.
"""EP-28P — what IDENTITY IS: the establishment, and the pass's STOP, landed as machinery.

Every probe here is a regression test (the campaign method: a verification probe lands as
a test).

WHAT THIS PASS DID AND DID NOT DO, stated first because the file's whole shape follows
from it. EP-28P is a LAW PASS: the founding was REQUIRED to move, and it did not, because
the pass STOPPED AT ITS OWN FENCE (§A27, and W1's own instruction to stop rather than
improvise). The law it was authored to land cannot be landed by the four files D4
enumerates. So what lands here is the ESTABLISHMENT — the exhibition, the version test,
the band derivation, and the fence stop's own evidence — as rows rather than as prose in
a log, because a finding that lives only in an entry is a finding the next seat re-derives.

THE FENCE STOP, IN ONE SENTENCE. The founding and `opdefs` can DECLARE that a formal name
is the birth act's coordinate; `kernel_port` can RENDER it; but the fold that actually
DERIVES a node's identity is `src/awigos/bridge/custody.py:350`, which D4 does not name — so a
landing inside the fence moves the founding, validates a declaration nobody reads, and
leaves the collision exactly where it was. `TestAFenceOnlyLandingRepairsNOTHING` drives
that rather than asserting it, because it is the whole reason the pass stopped.

THE NAMED WRONG REFERENCE THIS PASS REFUSES, carried from the EP's own text: THE BURIAL
SHAPE — declaring the mutability defect handled by a change that never touched it. A green
suite plus a moved founding is exactly what a fence-only landing would produce, and it is
what the row above exists to make impossible to mistake for a repair.

Coverage:
  W2   THE CONFIRMATION      rename-recreate under today's law, driven, with the
                             consequences the record does not show: two lawful creates,
                             ONE node, `nlink` 2, and a chmod through one name reaching
                             the other. It REPRODUCED — the object layer is not re-priced.
  W3   THE VERSION TEST      executed, not reasoned: the SHIPPED founding, byte-unchanged,
                             LOADS under the new law past a guard proven able to refuse and
                             proven to admit the lawful value. The branch is MINOR.
  W2b  THE THREE SPACES      the separation derived against a local rendering, with §A64
                             near-misses on BOTH boundaries and the refusals driven. The
                             EP's PROPOSED shape is REFUTED and replaced: see the class.
  W1   WHERE IDENTITY LIVES  the derivation sites located structurally and cited by
                             file:line, so the citation cannot rot into prose.
  --   THE CITATIONS         `render_bind` — cited in shipped source and twice in the EP as
                             a "precedent" — RESOLVES TO NOTHING. Held mechanically.
"""
import ast
import contextlib
import json
import os
import re
import shutil
# [EP-28Z, 2026-08-12] `import subprocess` REMOVED: this file's only spawn was its copy
# of the era-pin act, which now lives at `tests/era_pin.py`. An import naming a capability
# the file no longer uses tells a later reader it spawns processes, which is false.
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(REPO, "src"))

import era_pin                                                      # noqa: E402  (the era-pin home, EP-28Z)

OWNER = "owner"
PROV = {"uid": 1000, "gid": 1000, "pid": 42, "window": "test"}

CUSTODY_PATH = os.path.join(REPO, "src", "awigos", "bridge", "custody.py")
STORE_PATH = os.path.join(REPO, "src", "awigos", "kernel", "store.py")
FOUNDING_PATH = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
EP_PATH = os.path.join(REPO, "planning", "exec", "EP-28P.md")


def _custody_apply():
    """`CustodyState.apply` — the fold body, selected BY ITS CLASS and not by its argument
    shape. `LockTable.apply` has the identical signature and also reads `p.get("inode")`,
    so a walk keyed on `(self, e)` picks whichever the tree yields first and the row would
    be about a class nobody chose."""
    with open(CUSTODY_PATH, encoding="utf-8") as f:
        src = f.read()
    tree = ast.parse(src)
    cls = next(n for n in ast.walk(tree)
               if isinstance(n, ast.ClassDef) and n.name == "CustodyState")
    fn = next(n for n in cls.body
              if isinstance(n, ast.FunctionDef) and n.name == "apply")
    return src, fn, ast.get_source_segment(src, fn)

#: THE D4 FENCE, VERBATIM FROM `planning/exec/EP-28P.md`. Data, so the row that reads it
#: is reading the enumeration rather than a reader's memory of it (§A27: the enumeration
#: binds and prose never widens it). The EP is a kept document, so its fence is the flat spelling.
D4_FENCE = (
    "src/founding/founding-pack.json",
    "src/kernel/opdefs.py",
    "src/bridge/kernel_port.py",
    "tests/test_ep28p.py",
)

#: The new law's ONE lawful formal-name source, and the declaration that carries it. Named
#: here so the version test and the fence-only probe use one spelling rather than two.
#: THE LAST FOUNDING THAT DECLARED THE OLD IDENTITY LAW — PINNED BY CONTENT, NOT BY VERSION
#: [EP-28T, 2026-08-08].
#:
#: WHY THIS FILE NEEDS A PIN AT ALL. Every exhibition in `TestTheCONFIRMATION` below was a
#: claim about the world EP-28P found: two lawful creates recording ONE identity, one node
#: under two names, a chmod bleeding through. EP-28S landed the identity law on 2026-08-08 and
#: that world no longer exists, so rows that drove against the LIVE founding started asserting
#: a defect that is gone. THE EXHIBITION IS NOT WRONG — ITS SUBJECT MOVED. Re-pointing these
#: rows at today's outcome would delete the estate's only driven record that the defect was
#: real, which is the one thing an obsolete row must never lose. So the subject is PINNED and
#: the rows keep driving the world they were written about, with today's outcome asserted
#: beside it.
#:
#: AND THE PIN IS CHOSEN BY CONTENT BECAUSE CHOOSING IT BY VERSION PICKS THE WRONG COMMIT.
#: `05f29f7` reads `founding_version: 1.17.0` AND ALREADY CARRIES `mints_from` on all three
#: minting ops — EP-28S's landing caught mid-write by the two-minute commit timer, which is
#: lawful history (EP-00 rule 8) and a trap for anyone pinning on the version string. The
#: version literal and the pack's content disagree in that commit. `d8a184b` is the last one
#: where the CONTENT is the old law: `mints: ["inode"]` on all three, no `mints_from`.
#: `_assert_is_the_pre_law_pack` re-derives that from the pack itself at run time, so the pin
#: is checked rather than trusted and a wrong commit reds instead of quietly exhibiting the
#: new law under the old law's name.
PRE_S_COMMIT = "d8a184b"

FORMAL_NAME = "formal_name"
COORDINATE = "record_coordinate"

#: The three namespace ops that MINT — the ones declaring `mints: ["inode"]` today.
MINTING_OPS = ("FILE-CREATE", "FILE-MKDIR", "FILE-SYMLINK")



def _pack_with(declaration, ops=MINTING_OPS, version=None):
    """A copy of the SHIPPED pack carrying `declaration` on `ops`. Returns (path, planted).

    `planted` is returned so every caller can assert it is non-zero BEFORE reading the
    result (item 21): a pack that planted nothing loads for reasons that have nothing to do
    with the declaration, and would report a vacuous pass as a real one."""
    with open(FOUNDING_PATH, encoding="utf-8") as f:
        pack = json.load(f)
    if version is not None:
        pack["founding_version"] = version
    planted = 0
    for step in pack["steps"]:
        for r in step["records"]:
            if r.get("action") != "CREATE-OP":
                continue
            if (r.get("payload") or {}).get("name") in ops:
                r["payload"]["definition"][FORMAL_NAME] = declaration
                planted += 1
    d = tempfile.mkdtemp(prefix="ep28p-pack-")
    path = os.path.join(d, "pack.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(pack, f)
    return path, planted, d


def _pack_at(commit):
    """The founding pack AS IT WAS at `commit`, written to a temp path. Returns (path, dir).

    [EP-28T] `git show` and nothing else — the estate's own era-pin idiom
    (`test_ep28i.pack_at`, `test_ep28n2.pack_at`), used here for the first time in this file
    because this file's subject is a world that no longer ships.

    [DOCUMENTED FLIP — EP-28Z, 2026-08-12. And this docstring is the reason the extraction
    was owed: it names two OTHER FILES as the idiom's home, which is what a mechanism with
    no home looks like from inside one of its copies. ASSERTED: a local `git show` spawn
    with `check=True`. SUPERSEDED: the same act from `tests/era_pin.py`. REMAINS TRUE: the
    failure mode — `check=True` raised `CalledProcessError` and `missing="raise"`, the
    default, is that behaviour by name. GIVEN UP: nothing; the temp-file write is the
    CALLER's business and stays exactly here, which is the separation that lets one home
    serve ten files whose post-processing shares nothing.]"""
    era_text = era_pin.text_at(commit, era_pin.PACK_PATH)
    d = tempfile.mkdtemp(prefix="ep28p-era-")
    path = os.path.join(d, "pack.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write(era_text)
    return path, d


class _Tmp(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="ep28p-")
        self._packs = []

    def pre_law_pack(self):
        """The pinned pre-EP-28S founding, CHECKED rather than trusted."""
        path, d = _pack_at(PRE_S_COMMIT)
        self._packs.append(d)
        self._assert_is_the_pre_law_pack(path)
        return path

    def _assert_is_the_pre_law_pack(self, path):
        """NON-VACUITY FOR THE PIN ITSELF (item 21), and it is what makes the commit hash a
        fact rather than a memory: the pinned pack must declare `mints` on all three minting
        ops and `mints_from` on none. A pin that had drifted onto a post-landing commit would
        exhibit the NEW law under the OLD law's name, which is the failure mode a bare hash
        cannot detect."""
        with open(path, encoding="utf-8") as f:
            pack = json.load(f)
        by_field, by_coordinate = set(), set()
        for s in pack["steps"]:
            for r in s["records"]:
                if r.get("action") != "CREATE-OP":
                    continue
                name = (r.get("payload") or {}).get("name")
                if name not in MINTING_OPS:
                    continue
                d = r["payload"]["definition"]
                if d.get("mints"):
                    by_field.add(name)
                if d.get("mints_from"):
                    by_coordinate.add(name)
        self.assertEqual(by_field, set(MINTING_OPS),
                         "the pinned pack does not declare the OLD law — the pin has drifted "
                         "onto a commit at or after EP-28S's landing")
        self.assertEqual(by_coordinate, set(),
                         "the pinned pack already carries the NEW law")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        for d in self._packs:
            shutil.rmtree(d, ignore_errors=True)


    def pack_with(self, declaration, ops=MINTING_OPS, version=None):
        path, planted, d = _pack_with(declaration, ops, version)
        self._packs.append(d)
        return path, planted



# =======================================================================================
# W2b — THE THREE SPACES. The EP's PROPOSED shape is refuted; the replacement is driven.
# =======================================================================================
SEQ_FLOOR = 1 << 61



# =======================================================================================
# W1 — WHERE IDENTITY IS DERIVED. Cited by file:line, resolved mechanically.
# =======================================================================================
class TestWhereIdentityIsDERIVED(unittest.TestCase):
    """W1's establishment carried as assertions rather than as sentences in a log entry.

    [EP-28T, 2026-08-08] Two of its rows read a founding that no longer ships, so they gained
    the same era pin `_Tmp` carries. This class is not a `_Tmp` — it needs no world — so the
    pin arrives through `pre_law_pack` below with its own cleanup.

    THE CITATIONS: identity is DERIVED from the caller's path by the founding
    (`param_defaults {"inode": "$path"}` on the three minting ops), RESOLVED by
    `opdefs._interpreter`'s `param_defaults` loop, KEYED by `custody.apply`, and RENDERED by
    `custody.render_ino`. Three of those four sites are outside D4's enumeration."""

    def pre_law_pack(self):
        """The pinned pre-EP-28S founding, with the same content check `_Tmp` applies."""
        path, d = _pack_at(PRE_S_COMMIT)
        self.addCleanup(shutil.rmtree, d, True)
        with open(path, encoding="utf-8") as f:
            pack = json.load(f)
        declaring = {r["payload"]["name"] for s in pack["steps"] for r in s["records"]
                     if r.get("action") == "CREATE-OP"
                     and (r.get("payload") or {}).get("name") in MINTING_OPS
                     and (r["payload"]["definition"].get("mints"))}
        self.assertEqual(declaring, set(MINTING_OPS),
                         "the pin has drifted off the pre-law founding")
        return path

    def test_the_founding_derives_identity_from_the_PATH_on_exactly_the_minting_ops(self):
        """[EP-28T, 2026-08-08 — `AppendNothing` PER ROW; W1's ESTABLISHMENT is a statement
        about the founding EP-28P read, so its subject is PINNED.]

        ASSERTED: the founding derives identity from the PATH — `param_defaults {"inode":
        "$path"}` with `mints: ["inode"]` — on exactly the three minting ops. This is the
        citation the whole pass rests on.
        SUPERSEDED (EP-28S): no op derives from `$path` any more, so against the live pack the
        set is empty.
        REMAINS TRUE and STILL DRIVEN against the pinned founding, because a W1 ESTABLISHMENT
        IS A HISTORICAL READING and re-pointing it would erase what EP-28P actually found.
        AND WHAT REPLACED IT IS ASSERTED BESIDE IT, so this row now carries the whole arc of
        the citation: from `$path` on three ops, to `record_coordinate` on the same three."""
        with open(self.pre_law_pack(), encoding="utf-8") as f:
            pack = json.load(f)
        derive = {}
        for s in pack["steps"]:
            for r in s["records"]:
                if r.get("action") != "CREATE-OP":
                    continue
                d = (r.get("payload") or {}).get("definition") or {}
                if (d.get("param_defaults") or {}).get("inode") == "$path":
                    derive[r["payload"]["name"]] = d.get("mints")
        self.assertEqual(sorted(derive), sorted(MINTING_OPS))
        for name, mints in derive.items():
            self.assertEqual(mints, ["inode"], "%s declares what it mints" % name)
        # AND WHAT THE SHIPPED FOUNDING SAYS NOW: the same three ops, the other source.
        with open(FOUNDING_PATH, encoding="utf-8") as f:
            live = json.load(f)
        now = {r["payload"]["name"]: ((r.get("payload") or {}).get("definition") or {})
               for s in live["steps"] for r in s["records"]
               if r.get("action") == "CREATE-OP"
               and (r.get("payload") or {}).get("name") in MINTING_OPS}
        self.assertEqual(sorted(now), sorted(MINTING_OPS))
        for name, d in now.items():
            self.assertEqual(d.get("mints_from"), "record_coordinate", name)
            self.assertIsNone((d.get("param_defaults") or {}).get("inode"), name)

    def test_the_identity_parameter_is_OPTIONAL_so_a_CALLER_may_supply_it(self):
        """The property that makes the path an ALIAS wearing a tag's costume, in the
        owner ruling's own terms: today the caller can hand the system its identity.

        [EP-28T, 2026-08-08 — `AppendNothing` PER ROW.]
        ASSERTED: the `inode` parameter is `optional` on all three minting ops, so a CALLER
        could hand the system the identity of the thing it was founding. That is the property
        the owner's ruling named as the defect's root.
        SUPERSEDED (EP-28S): the parameter is GONE. Not `required`, not refused — removed, and
        `inode` dropped from `payload_from`, so a caller's value is silently discarded on the
        way to the record.
        REMAINS TRUE and STILL DRIVEN against the pinned founding: the door WAS open, and this
        is the estate's driven record of it. AND THE CLOSURE IS ASSERTED BESIDE IT, which is
        the half that matters going forward — a caller can no longer name what an act founds,
        because there is no parameter to name it with."""
        with open(self.pre_law_pack(), encoding="utf-8") as f:
            pack = json.load(f)
        seen = 0
        for s in pack["steps"]:
            for r in s["records"]:
                if (r.get("action") == "CREATE-OP"
                        and (r.get("payload") or {}).get("name") in MINTING_OPS):
                    params = r["payload"]["definition"]["params"]
                    self.assertEqual(params.get("inode"), "optional")
                    seen += 1
        self.assertEqual(seen, 3, "non-vacuity: all three minting ops were read")
        # AND TODAY: no such parameter exists on any of the three.
        with open(FOUNDING_PATH, encoding="utf-8") as f:
            live = json.load(f)
        for s in live["steps"]:
            for r in s["records"]:
                if (r.get("action") == "CREATE-OP"
                        and (r.get("payload") or {}).get("name") in MINTING_OPS):
                    d = r["payload"]["definition"]
                    self.assertIsNone((d.get("params") or {}).get("inode"),
                                      "the caller's door is open again")
                    self.assertNotIn("inode", d.get("payload_from") or [])



class TestTheCITATIONSResolve(unittest.TestCase):
    """A CITATION IN A DOCSTRING IS PROSE AND PROSE ROTS SILENTLY, so the citations this
    pass depends on are resolved mechanically.

    THE ONE THAT DOES NOT RESOLVE: `render_bind`. It is cited in SHIPPED SOURCE
    (`custody.py:749`) and twice in `planning/exec/EP-28P.md` (`:274`, `:339`, the second
    calling it "the `render_bind` refusal precedent" and building W2b's acceptance on it).
    THERE IS NO SUCH FUNCTION ANYWHERE IN THE TREE. The refusal it names is REAL and lives
    in `custody.apply`; only the name is wrong. Held here so the next reader is not sent
    looking for a function that has never existed."""

    def test_render_bind_DOES_NOT_EXIST_anywhere_in_the_estate(self):
        found = []
        for root, dirs, files in os.walk(REPO):
            dirs[:] = [d for d in dirs if d not in
                       ("archive", "reference", ".git", "__pycache__", "node_modules")]
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                p = os.path.join(root, fn)
                # CLOSED EXPLICITLY, and it is not tidiness: a bare `open(...).read()`
                # here emits one ResourceWarning per file into a suite whose OWN named
                # hazard is ResourceWarning noise eating `Ran N`/`OK` lines. A row that
                # adds 159 of them to the arm it is measured in is a row damaging its
                # own instrument.
                try:
                    with open(p, encoding="utf-8") as fh:
                        tree = ast.parse(fh.read())
                except (SyntaxError, UnicodeDecodeError):
                    continue
                for n in ast.walk(tree):
                    if isinstance(n, ast.FunctionDef) and n.name == "render_bind":
                        found.append(os.path.relpath(p, REPO))
        self.assertEqual(found, [],
                         "if this ever reds, render_bind was WRITTEN and this row retires")



if __name__ == "__main__":
    unittest.main()
