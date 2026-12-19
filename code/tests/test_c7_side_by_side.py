# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-verification · machine register.
# Vocabulary is OS-architecture: the SAME scripted stretch of ordinary governed acts (create an actor, grant,
# decide, append — build_full_kernel + the gate) run under TWO performers, the Linux carrier and Awig OS's own
# freestanding core, and the two records compared by the estate's CANONICAL digest over their rows — EQUAL when
# the stretch agrees, a planted CONTENT divergence reddening. The comparison is over the canonical record
# CONTENT, never the raw bytes (the performers differ in incidental bytes). NON-GOAL: no offensive capability;
# this RUNS ordinary acts and COMPARES records. It changes no core (no src/awigos/kernel, no src/awigos/body, no founding);
# the switch of the real record onto the core is NOT taken here (the owner's one-way word, named once at the
# digest). Full declaration: SCOPE-STATEMENT.md.
"""C7 SIDE-BY-SIDE — the same governed acts on both performers, records compared by the canonical digest.

Plan: planning/exec/C7-SIDE-BY-SIDE.md (sha f55f4004…); the :4487 ruling + DIGEST-C7 §5/§6 rider 3 (:4634).

THREE ROLES, ONE MODULE (the C7 P8 one-module-on-both-performers form, reused not re-authored):
  * `TestBodyStretch` RUNS the scripted stretch and EMITS the canonical result as `SBS-…` markers on stdout
    (the body's serial line under LEDGER mode). It runs on BOTH performers unchanged: on the Linux carrier
    as an ordinary unittest, and on Awig OS's own core when the body-hosted interpreter runs it via LEDGER
    mode (AWIGOS_RUNMOD=test_c7_side_by_side.TestBodyStretch). The same code -> the same act set by
    construction (A1) -> the same canonical record content when the performers agree (A2).
  * `TestBodyStretchPlanted` is the SAME stretch with ONE REAL CONTENT DIVERGENCE planted (a differing
    object in one round) — the runmod for the body's plant boot; it asserts, on whichever performer runs
    it, that the plant REDS against a clean run in the same process while an incidental-only difference
    (the three per-run timestamps) STILL AGREES (A3, both arms, L19).
  * `TestCanonicalMeasure` + `TestSideBySideEvidence` are the HOST-side acceptance: the measure's plants on
    real in-process runs, the raw-bytes anti-measure NAMED and shown to be a check that always reds (stop b),
    N and its basis within the body's cap (A4), and — reading the evidence the tools/sidebyside drivers
    produce, SKIPPING where absent so it never reds on the body — the cross-performer equality, the
    identical act sets, the on-body plant reddening, determinism across runs, and A5 (no core move).

THE MEASURE (the crux, the plan's landmine class): `stretch_digest(rows)` = the estate's ONE canonical
serializer (src/awigos/kernel/canonical.canonical_hash — used, never changed) over the ORDERED list of PROJECTED
rows, where a projected row is the record row minus a CLOSED, NAMED, MEASURED set of per-run fields:
    record_time / submission_time / occurrence_time  — the recording clock, per run (two Linux runs of the
                                                        identical stretch differ in EXACTLY these three and
                                                        nothing else — measured, planning/evidence)
    seq                                               — ORDER, not state (canonical.py's ruling); the row's
                                                        POSITION is still covered, because the digest is over
                                                        the ORDERED list — a reordered record reds
Everything else (actor, action, object, target, rule_cited, payload, provenance, refs, content_form,
record_id, origin, evidence_summary) is CONTENT and enters the digest. `RAW_BYTES_ANTI_MEASURE` names the
measure this module refuses: sha256 over the raw record file — two agreeing runs already differ in it
(timestamps), so it is a check that can only red (stop b) and is shown redding on agreeing content below,
never used for the verdict.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Mapping

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.dirname(__file__))

from awigos.bridge import host_seam
from awigos.bridge.host_seam import using, ACT_KINDS                              # noqa: E402
from test_c7_p8_numbers import (ActRecorder, check_identical_act_sets,     # noqa: E402
                                machine_basis, performer)
import era_base  # noqa: E402 — AWIG-RENAME-R2: a pathspec that names nothing is refused (tests/era_base.py)


# ---------------------------------------------------------------------------------------------------
# THE STRETCH — a bounded N of ordinary governed acts, scripted, REFUSAL-FREE by construction.
# ---------------------------------------------------------------------------------------------------
ROUNDS = 100
FILE_TREE = (("a.txt", "hello world"), ("c.txt", "second file"), ("e.txt", "third here"))
# C8-P11: each round's actor is now ESTABLISHED WITH a class (human) — CREATE-ACTOR admits actor_class at
# birth (archi :5312 C1) — and, because a classed human acts only through a live session (C8-P3e/C8-P3g),
# is LOGGED IN before its CONSUME. One login row per actor, on BOTH performers (run_stretch calls
# load_row_fixture.login for it, counted below exactly like every other governed act).
ACTS_PER_ROUND = 5                       # create an actor (classed), log it in, grant (sight), decide (a consume under the grant), append
N_ACTS = ROUNDS * ACTS_PER_ROUND + len(FILE_TREE) * 2      # 506 governed acts through the gate
PLANT_ROUND = 42                         # the round whose object diverges under plant="content"
PLANT_SUFFIX = "-DIVERGENT"

# The body's measured caps (C7 P8 caps.json, :4626 / :4629) — PINNED here and CHECKED against the source
# constants on the host (TestCanonicalMeasure.test_A4_...). The stretch must sit within both.
BODY_CAP_DIR_ENTRIES = 2048              # src/awigos/body/disk.h BFS_MAX_ENTRIES = BFS_DIR_SECTORS(1024) * 2
BODY_CAP_RECORD_BYTES = 8 * 1024 * 1024  # src/awigos/body/mkdisk.py RECORD_CAPACITY_SECTORS(16384) * 512

# THE CLOSED EXCLUSION LIST — measured, not guessed (see the module docstring).
PER_RUN_FIELDS = ("record_time", "submission_time", "occurrence_time")
ORDER_FIELDS = ("seq",)
EXCLUDED_FIELDS = PER_RUN_FIELDS + ORDER_FIELDS

RAW_BYTES_ANTI_MEASURE = ("sha256 over the raw record file bytes — REFUSED as the verdict: the two performers "
                          "(and two runs of one performer) differ in incidental bytes (the recording clock), so "
                          "a raw compare can only red — a check that cannot pass is not a check (stop b, L19)")

STRETCH_BASIS = {
    "rounds": ROUNDS,
    "acts_per_round": ["CREATE-ACTOR owner (actor_class human, C8-P11)", "LOGIN actor (the load act — a "
                       "classed human acts only through a live session, C8-P3e/C8-P3g)",
                       "GRANT-READ owner->actor (sight)", "CONSUME actor (the decide "
                       "that depends on the grant fold)", "WRITE-ACTIVITY SYSTEM (an append; the actor rides the payload, C9-MAINT-6)"],
    "file_tree_acts": "FILE-CREATE + FILE-WRITE for each of %d fixed files (the checkpoint tree-state is non-empty)"
                      % len(FILE_TREE),
    "n_acts": N_ACTS,
    "refusal_free": "every act is permitted by construction (owner is the founding root; each CONSUME follows "
                    "its own GRANT-READ); a refusal would spawn two `op-refused` dual-audit mirror rows, so the "
                    "stretch is cut refusal-free and asserts no op-refused row exists",
    "mirror_rows": "GRANT-READ is in the `dual-audit-actions` pack, so each grant carries two SYSTEM mirror rows "
                   "(dual-audit-record / dual-audit-b-record) — deterministic, part of the compared content",
    "cap_basis": "the body's measured caps: %d directory entries / %d-byte fixed record (C7 P8 caps.json); the "
                 "stretch's record is measured per run and asserted under the cap" % (
                     BODY_CAP_DIR_ENTRIES, BODY_CAP_RECORD_BYTES),
}


LOGIN_MARKER = "LOGIN"   # not a gate op — run_stretch recognises this triple and logs the actor in instead


def stretch_acts(plant=None):
    """The scripted stretch as (op, actor, params) triples — DETERMINISTIC, the same on both performers.
    `plant="content"` diverges ONE round's object (a real content difference: the grant's target, the
    consume's object, and the two mirror rows' digests all change).

    C8-P11: each round's actor is established WITH a class (`actor_class: "human"`) — CREATE-ACTOR admits
    it at birth (archi :5312 C1), never left classless-and-established, which this unit's law now refuses
    at the actor's first act. A classed human acts only through a live session (C8-P3e/C8-P3g), so a
    `LOGIN_MARKER` triple follows the establishment, before the actor's own CONSUME; `run_stretch`
    recognises it and calls `load_row_fixture.login` rather than `gate.execute` (LOGIN is not a gate op)."""
    for i in range(ROUNDS):
        actor = "sbs-actor-%03d" % i
        doc = "sbs-doc-%03d" % i
        if plant == "content" and i == PLANT_ROUND:
            doc = doc + PLANT_SUFFIX
        yield ("CREATE-ACTOR", "owner", {"actor_id": actor, "actor_class": "human"})
        yield (LOGIN_MARKER, actor, None)
        yield ("GRANT-READ", "owner", {"grantee": actor, "target": doc})
        yield ("CONSUME", actor, {"target": doc})
        # C9-MAINT-6: WRITE-ACTIVITY is the system's own pen (a non-SYSTEM invoker is refused by name): the stretch's
        # activity row is invoked as SYSTEM, the actor it records riding the payload (`about`). ONE change here, so both
        # performers (run_linux, run_body) and both arms stay comparable; the committed evidence was produced by the
        # old stretch and no test regenerates it (regenerating the body arm needs a guest unit — named, not built).
        yield ("WRITE-ACTIVITY", "SYSTEM", {"about": actor, "data": {"round": i, "note": "side-by-side"}})
    for name, body in FILE_TREE:
        yield ("FILE-CREATE", "owner", {"path": "/" + name})
        yield ("FILE-WRITE", "owner", {"path": "/" + name, "content": body})


def _thaw(v):
    """Deep-copy a frozen record (mapping proxies / tuples, store._freeze) into plain dict/list — the
    canonical serializer already treats those as ONE state; this is for JSON emission only."""
    if isinstance(v, Mapping):
        return {k: _thaw(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_thaw(x) for x in v]
    return v


def project_row(row):
    """The canonical CONTENT of one record row: every field but the closed excluded set."""
    return {k: _thaw(v) for k, v in row.items() if k not in EXCLUDED_FIELDS}



def divergent_rows(digests_a, digests_b):
    """Localise a divergence: the row positions whose digests differ (plus any length difference)."""
    n = min(len(digests_a), len(digests_b))
    out = [i for i in range(n) if digests_a[i] != digests_b[i]]
    if len(digests_a) != len(digests_b):
        out.append("length %d != %d" % (len(digests_a), len(digests_b)))
    return out


def check_records_agree(result_a, result_b):
    """The agreement verdict between two stretch results: True iff their canonical stretch digests are
    EQUAL. A real content divergence on either side reds it; incidental per-run bytes cannot."""
    return result_a["stretch_digest"] == result_b["stretch_digest"]



def emit(tag, obj):
    """One single-line marker for the body serial / the host capturer to parse (the P8 `emit` shape)."""
    sys.stdout.write(tag + " " + json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def emit_result(result, with_rows):
    """SBS-BEGIN, then (optionally) one SBS-ROW line per projected row `<i> <digest> <json>`, then
    SBS-RESULT carrying everything but the rows (the host re-digests the transferred rows to the on-body
    digest — a transfer-integrity check that can fail)."""
    emit("SBS-BEGIN", {"performer": result["performer"], "plant": result["plant"], "label": result["label"],
                       "n_rows": result["n_rows"], "with_rows": bool(with_rows)})
    if with_rows:
        for i, (dg, p) in enumerate(zip(result["row_digests"], result["rows"])):
            sys.stdout.write("SBS-ROW %d %s %s\n" % (i, dg, json.dumps(p, sort_keys=True, separators=(",", ":"))))
        sys.stdout.flush()
    slim = {k: v for k, v in result.items() if k not in ("rows", "row_digests", "raw_rows")}
    emit("SBS-RESULT", slim)


def parse_markers(text):
    """Parse SBS markers out of a serial/stdout capture (the marker may sit mid-line after unittest's
    'test_x ... ' prefix). Returns the list of results in emission order, each with its rows/digests
    re-attached from the SBS-ROW lines that preceded its SBS-RESULT."""
    results = []
    rows, digests = [], []
    for line in text.splitlines():
        for tag in ("SBS-BEGIN ", "SBS-ROW ", "SBS-RESULT "):
            idx = line.find(tag)
            if idx < 0:
                continue
            payload = line[idx + len(tag):].strip()
            if tag == "SBS-BEGIN ":
                rows, digests = [], []
            elif tag == "SBS-ROW ":
                i, dg, js = payload.split(" ", 2)
                rows.append(json.loads(js))
                digests.append(dg)
            else:
                res = json.loads(payload)
                res["rows"] = rows
                res["row_digests"] = digests
                results.append(res)
            break
    return results


def _body_caps_from_source(src_dir):
    """Drive the two cap constants from the body's own source (the P8 run_caps idiom)."""
    with open(os.path.join(src_dir, "awigos", "body", "disk.h")) as f:
        disk_h = f.read()
    with open(os.path.join(src_dir, "awigos", "body", "mkdisk.py")) as f:
        mkdisk = f.read()
    sectors = int(re.search(r"BFS_DIR_SECTORS\s+(\d+)", disk_h).group(1))
    per = 2                                                      # ENTRY_SIZE 256 -> 2 entries / sector
    entries = sectors * per
    rec_sectors = int(re.search(r"RECORD_CAPACITY_SECTORS\s*=\s*(\d+)", mkdisk).group(1))
    return entries, rec_sectors * 512



# ---------------------------------------------------------------------------------------------------
EVID = os.path.join(os.path.dirname(__file__), "..", "planning", "evidence", "C7-SIDE-BY-SIDE")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


class TestSideBySideEvidence(unittest.TestCase):
    """The cross-performer acceptance, read from the evidence tools/sidebyside produces (SKIPS when absent
    so it never reds on the body, whose runmod is the stretch alone)."""

    def _need(self, *parts):
        p = os.path.join(EVID, *parts)
        if not os.path.exists(p):
            self.skipTest("SKIP BODY-BOOT: evidence not built yet: %s (run tools/sidebyside first)" % p)
        return _load(p)

    def test_A2_the_two_records_agree_over_the_stretch_by_the_canonical_digest(self):
        lin = self._need("linux", "run-1.json")
        bod = self._need("body", "agree.json")
        self.assertEqual(lin["performer"], "linux")
        self.assertEqual(bod["performer"], "body")
        self.assertTrue(check_records_agree(lin, bod), "Linux and the body AGREE by the canonical digest:\n"
                        "linux %s\nbody  %s\ndivergent rows %r" % (lin["stretch_digest"], bod["stretch_digest"],
                                                                     divergent_rows(lin["row_digests"],
                                                                                    bod["row_digests"])))
        self.assertEqual(lin["tree_root"], bod["tree_root"], "the checkpoint tree-state digest agrees")
        self.assertEqual(lin["views_digest"], bod["views_digest"], "the computed views agree")
        self.assertEqual(lin["n_rows"], bod["n_rows"])
        self.assertEqual(lin["n_acts"], bod["n_acts"])
        self.assertEqual(bod["n_acts"], N_ACTS)
        # the raw bytes DIFFER between the performers while the canonical content is equal (the anti-measure)
        self.assertNotEqual(lin["raw_sha256"], bod["raw_sha256"],
                            "the two performers' raw record bytes differ (incidental) — the measure is canonical")


    def test_A1_identical_act_sets_across_performers(self):
        lin = self._need("linux", "run-1.json")
        bod = self._need("body", "agree.json")
        self.assertTrue(check_identical_act_sets(lin["manifest"], bod["manifest"]),
                        "identical act sets: linux=%r body=%r" % (lin["manifest"], bod["manifest"]))
        self.assertNotIn("entropy", bod["manifest"])

    def test_A3_the_planted_divergence_on_the_body_reds_against_linux(self):
        lin = self._need("linux", "run-1.json")
        pl = self._need("body", "plant-content.json")
        self.assertEqual(pl["performer"], "body")
        self.assertEqual(pl["plant"], "content")
        self.assertFalse(check_records_agree(lin, pl), "the body's planted content divergence REDS against Linux")
        div = divergent_rows(lin["row_digests"], pl["row_digests"])
        self.assertEqual(len(div), 4, "localised to the planted round's rows: %r" % (div,))
        self.assertEqual(pl["rows"][div[0]]["object"], "sbs-doc-%03d%s" % (PLANT_ROUND, PLANT_SUFFIX))
        # and the same body boot's CLEAN run agreed with Linux (the plant boot's own control)
        ctl = self._need("body", "plant-boot-clean.json")
        self.assertTrue(check_records_agree(lin, ctl), "the plant boot's clean control agrees with Linux")

    def test_determinism_across_runs_on_both_performers(self):
        lin1 = self._need("linux", "run-1.json")
        lin2 = self._need("linux", "run-2.json")
        bod = self._need("body", "agree.json")
        rerun = self._need("body", "agree-rerun.json")
        ctl = self._need("body", "plant-boot-clean.json")
        self.assertTrue(check_records_agree(lin1, lin2), "Linux: two runs agree")
        self.assertTrue(check_records_agree(bod, rerun), "body: two runs in one boot agree")
        self.assertTrue(check_records_agree(bod, ctl), "body: two BOOTS agree")
        self.assertNotEqual(lin1["raw_sha256"], lin2["raw_sha256"])

    def test_A4_N_and_its_basis_are_stated_in_evidence_within_the_cap(self):
        st = self._need("STRETCH.json")
        bod = self._need("body", "agree.json")
        self.assertEqual(st["n_acts"], N_ACTS)
        self.assertEqual(st["body_cap"]["directory_entries_max"], BODY_CAP_DIR_ENTRIES)
        self.assertEqual(st["body_cap"]["fixed_record_bytes"], BODY_CAP_RECORD_BYTES)
        self.assertLess(bod["record_bytes"], BODY_CAP_RECORD_BYTES, "the body's measured record is under the cap")
        self.assertIn("refusal_free", st["basis"])



if __name__ == "__main__":
    unittest.main(verbosity=2)
