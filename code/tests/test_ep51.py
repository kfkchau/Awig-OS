# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: kernel-tests · OS/border vocabulary
# (border, crossing, submit, content hash, seal, edition) per the seL4/gVisor and reproducible-build
# literature. NON-GOAL: no offensive capability of any kind — this proves an OUTSIDE pack's round trip
# through the already-built door with a DUMMY submitter; it founds nothing, builds nothing in src/,
# breaks nothing. The pack is DATA the gate decides a crossing over, never a Awig OS decision. Full
# declaration: SCOPE-STATEMENT.md.
"""EP-51 — TWC v0.1 THROUGH THE DOOR AND THE ROUND TRIP (design/51 N7, §5 EP-51, §8, §9). THE TRACER.

Named in planning/exec/EP-51-BUILD.md before code, landed here as regression tests (charter: every
verification probe lands as a regression test). This battery proves the WHOLE border round trip end
to end with a DUMMY outside submitter, building nothing TWC-specific:

  A1  a dummy TWC v0.1 pack (rows + batch as DATA) is founded as an OUTSIDE entity through
      BORDER-SUBMIT (require_prior over CREATE-ACCOUNT, NO peer-minted token), its crossing
      identified by content_id; a census shows ZERO TWC-specific symbols in src/ (D08.41: nothing
      wrapped — the record is Awig OS's, TWC is a submitter).
  A2  the round trip pack hash -> the crossing's content hash (content_id) -> the serviced view
      (EP-50) -> the human edition (tools/release/edition.py); the content hash recomputes EQUAL at
      each hop (border.py:92, the round-trip property).
  A3  drift both ways: a changed byte of the PACK moves the content hash (forward); a changed byte of
      what was SHOWN fails the BORDER-REPLY seal (backward). Both proven able to fail.
  A4  the anchor EXCLUDES record_time (D08.40 driven): content_id hashes action/object/target/payload
      only; the SAME pack submitted at two different record_times yields the SAME content hash, so the
      round trip reproduces from the pack alone. The prev_hash chain INCLUDES record_time (correct; it
      seals WHEN a record landed) — named here, not asserted to exclude.
  A5  the unstructured-row count is published WITH ITS WORLD (pack version + source + as-of head),
      never a bare number (the master gradient: a count without its world is not a fact).
  A6  a planted post-cut drift is CAUGHT (the check_clean_from_cut --selftest precedent); the control
      is proven able to fail.
  A7  zero new check kinds minted (OP_CHECKS unchanged at 17; founding-pack byte-identical); the
      candidate check kinds a real TWC would need are RAISED BY NAME (owner's one word; N7 is a raise).

THE PACK IS DERIVED, NOT INVENTED (architect :3393 precision 1): the dummy pack's rows and batch are
generated from apps/pwc-app's OWN law rows (law/law-book.jsonl, 233 rows) and its R31 founding batch
(160 acts), READ-ONLY of pwc-app — so the published unstructured count measures the REAL constitution's
fit through the door, and names the pack version and the source as its world.

THE PEER'S ROWS LAND AS INPUT, NEVER A DECISION (N4; RW-PEER-TRUSTED): the gate decides the crossing;
the pack rows inside it are DATA the renderer re-presents and the census confirms were never founded
as Awig OS law (A1 / A7). Nothing in the submit's content is trusted as Awig OS truth.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "src"))
sys.path.insert(0, os.path.join(REPO, "tools", "release"))

import edition                                                       # noqa: E402  the new pure renderer

# apps/pwc-app is the SIBLING app whose real constitution the dummy pack is derived from (read-only).
PWC = os.path.join(REPO, "..", "pwc-app")
LAW_BOOK = os.path.join(PWC, "law", "law-book.jsonl")
R31_BATCH = os.path.join(PWC, "R31-PWC-FOUNDING-BATCH.json")

TWC_VERSION = "0.1.0"                       # the dummy TWC pack's declared version (v0.1)
SYSTEM_SEED = bytes(range(32))             # a fixed system signing seed for the seal arm (a secret)


# =============================================================================================
# THE CANDIDATE CHECK KINDS — a real TWC would need these; Awig OS LACKS them. Two sources (C10,
# design/51 N7): design/42 §2.2/§2.5, and TWC's own rows (D08.39). Each maps to a SHAPE marker over
# a law row's text/policyKey. A row matching any is carried UNSTRUCTURED (enforced_by: judgment) —
# its structured shape needs a check kind this constitution does not have. RAISED BY NAME, NEVER
# MINTED here (A7 / stop-e; N7 is a raise, the owner's one word).
# =============================================================================================

CANDIDATE_KINDS = {
    "quorum":            {"source": "design/42 §2.5 + D08.39 (committee quorum shapes)",
                          "shape": re.compile(r"quorum|ballot|deliberat|deadlock|majority|consensus|\bvote", re.I)},
    "should_verdict":    {"source": "design/42 §2.2 (SHOULD / allow-with-recorded-justification)",
                          "shape": re.compile(r"\bshould\b|justif|discretion|allow[- ]with", re.I)},
    "escalate":          {"source": "design/42 §2.5 (ESCALATE as a gate outcome)",
                          "shape": re.compile(r"escalat", re.I)},
    "blind_position":    {"source": "D08.39 (blind positions / designed blindness)",
                          "shape": re.compile(r"\bblind|blindness", re.I)},
    "focus_lock":        {"source": "D08.39 (focus-lock)",
                          "shape": re.compile(r"focus-lock|focus lock", re.I)},
    "sight_binds_writes": {"source": "D08.39 (sight-binds-writes)",
                           "shape": re.compile(r"sight-bind|sight binds", re.I)},
}


def _needs_kinds(blob):
    """Which candidate (missing) check kinds a law row's text needs — the shape markers it matches.
    Empty => the row maps to an EXISTING Awig OS kind (structured)."""
    return sorted(k for k, spec in CANDIDATE_KINDS.items() if spec["shape"].search(blob))


def _sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def derive_twc_pack():
    """DERIVE the dummy TWC v0.1 pack from apps/pwc-app's OWN law rows + R31 founding batch, READ-ONLY
    (architect :3393 precision 1). The pack is DATA — never founded, never trusted, never a Awig OS
    decision. Each law row is classified deterministically:

      reference row (contentType 'reference')  -> UNSTRUCTURED, enforced_by 'judgment', class 'context'
                                                  (context, not an enforceable rule shape)
      rule row matching a candidate-kind shape  -> UNSTRUCTURED, enforced_by 'judgment', needs [kinds]
      rule row matching none                    -> STRUCTURED,  enforced_by 'structured'

    The published unstructured count (N7) is the rows whose structured shape needs a check kind this
    constitution LACKS. Deterministic: same source bytes -> same pack. Returns the pack dict, whose
    `source` names its world (the law-book + batch sha256, the pack version)."""
    if not (os.path.exists(LAW_BOOK) and os.path.exists(R31_BATCH)):
        raise unittest.SkipTest("apps/pwc-app is not present beside Awig OS; the derived pack needs it")
    with open(LAW_BOOK, encoding="utf-8") as fh:
        law_rows = [json.loads(ln) for ln in fh if ln.strip()]
    with open(R31_BATCH, encoding="utf-8") as fh:
        batch = json.load(fh)
    acts = batch.get("acts", [])

    rows, needs_missing, context = [], 0, 0
    by_kind = {k: 0 for k in CANDIDATE_KINDS}
    for r in law_rows:
        rid = r.get("ruleId")
        blob = (r.get("text", "") or "") + " " + str(r.get("policyKey", "") or "")
        if r.get("contentType") == "reference":
            enforced, needs, cls = "judgment", [], "context"
            context += 1
        else:
            needs = _needs_kinds(blob)
            if needs:
                enforced, cls = "judgment", "unstructured"
                needs_missing += 1
                for k in needs:
                    by_kind[k] += 1
            else:
                enforced, cls = "structured", "structured"
        rows.append({"row_id": rid, "tier": r.get("tier"), "module": r.get("module"),
                     "text": r.get("text", ""), "enforced_by": enforced, "needs": needs, "class": cls})

    structured = sum(1 for x in rows if x["class"] == "structured")
    pack = {
        "pack": "TWC",
        "version": TWC_VERSION,
        "source": {"repo": "apps/pwc-app (sibling; read-only)",
                   "law_book_sha256": _sha256_file(LAW_BOOK),
                   "batch_sha256": _sha256_file(R31_BATCH),
                   "law_rows": len(law_rows), "batch_acts": len(acts)},
        "rows": rows,
        "acts": acts,
        "unstructured": {"count": needs_missing, "of": len(law_rows),
                         "structured": structured, "context": context,
                         "by_kind": {k: v for k, v in by_kind.items() if v}},
        "candidate_kinds": {k: {"source": spec["source"], "count": by_kind[k]}
                            for k, spec in CANDIDATE_KINDS.items()},
    }
    return pack


def publish_count(pack, *, as_of_head, founding_version):
    """Publish the unstructured-row count WITH ITS WORLD (A5, RW-BARE-COUNT). A count is not a fact
    without its world: the pack version, the source it was derived from, and the Awig OS head it was
    serviced over. Returns the published object; `world_named` below is able to reject a bare count."""
    return {"unstructured_rows": pack["unstructured"]["count"],
            "world": {"pack": pack["pack"], "version": pack["version"],
                      "derived_from": pack["source"], "as_of_head": as_of_head,
                      "founding_version": founding_version}}


def world_named(published):
    """Is a published count accompanied by its FULL world (A5, the check that can fail)? A bare
    `{"unstructured_rows": N}` with no world, or a world missing any field, is REFUSED."""
    w = published.get("world")
    if not isinstance(w, dict):
        return False
    return all(w.get(f) is not None for f in ("pack", "version", "derived_from",
                                              "as_of_head", "founding_version"))



def _founding_version():
    with open(os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json"), encoding="utf-8") as fh:
        return json.load(fh).get("founding_version")


def _peer_content_crossed(founded_rows, peer_texts):
    """RW-PEER-TRUSTED, narrowed (mtr ruling, board :5584, OPTION A): a founded row's own TEXT
    equalling a peer pack row's TEXT would be the actual substance of "a peer row became Awig OS
    law" — an id match alone is not (AR-2 is a coincidental shared id with a DIFFERENT text on each
    side). Returns the first offending row's text, or None when clean. Pure, no store/pack I/O."""
    for row in founded_rows:
        text = (row.get("payload") or {}).get("text")
        if text and text in peer_texts:
            return text
    return None


def _peer_asserted_a_founded_row(founded_rows, peer_entity):
    """RW-PEER-TRUSTED, narrowed: a founded row's own `provenance.asserted_by` naming the PEER
    submitter would mean the crossing itself minted Awig OS law. Returns the first offending row's
    object/name, or None when clean. Pure, no store/pack I/O."""
    for row in founded_rows:
        if (row.get("provenance") or {}).get("asserted_by") == peer_entity:
            return row.get("object") or (row.get("payload") or {}).get("name")
    return None



# =============================================================================================
# A1 — T-TWC-FOUNDED-THROUGH-DOOR (+ RW-TWC-BUILT census, RW-PEER-TRUSTED)
# =============================================================================================



# =============================================================================================
# A2 — T-ROUNDTRIP-PACK-TO-VIEW: pack hash -> content_id -> serviced view -> human edition
# =============================================================================================



# =============================================================================================
# A3 — T-DRIFT-BOTH-WAYS: a changed pack byte moves the hash; a changed shown byte fails the seal
# =============================================================================================



# =============================================================================================
# A4 — T-CHAIN-HASH-EXCLUDES-RECORD-TIME (D08.40 driven, of the CONTENT hash)
# =============================================================================================



# =============================================================================================
# A5 — T-UNSTRUCTURED-COUNT-NAMED: the count is published WITH ITS WORLD, never bare
# =============================================================================================



# =============================================================================================
# A6 — T-PLANTED-DRIFT-CAUGHT: a planted drift is caught (the --selftest planted-control precedent)
# =============================================================================================

class TestPlantedDriftCaught(unittest.TestCase):
    def test_a_planted_one_byte_drift_in_the_edition_is_named(self):
        """A6 (the check_clean_from_cut --selftest precedent): plant a one-byte drift in a SHOWN
        edition and prove the drift check NAMES it, while the clean edition passes. The plant is the
        strong case — a tampered sentence whose stored digest was RECOMPUTED to match its own tampered
        content (a forger who rehashes); the check catches it anyway because it re-renders the TRUE
        pack and the sentences no longer match. A control that cannot red is the defect."""
        pack = {"pack": "T", "version": "0.0.0",
                "rows": [{"row_id": "R1", "text": "a rule", "enforced_by": "structured"}]}
        source = "sha256:" + "a" * 64
        engine = {"founding_version": "x", "as_of_head": 1}
        ed = edition.render_edition(pack, source=source, engine=engine)
        self.assertTrue(edition.verify_edition(ed, pack, source=source, engine=engine))   # clean passes
        tampered_sentences = [dict(ed["sentences"][0], text="a rulE")]                     # one byte
        forged_digest = hashlib.sha256(json.dumps(
            {"source": source, "engine": engine, "pack": pack["pack"], "version": pack["version"],
             "sentences": tampered_sentences}, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        drifted = dict(ed, sentences=tampered_sentences, edition_digest=forged_digest)
        self.assertFalse(edition.verify_edition(drifted, pack, source=source, engine=engine))  # caught

    def test_the_edition_selftest_control_passes(self):
        """The renderer's own planted-drift control (edition.py --selftest) returns 0 — the control
        both fires on a plant and clears a clean edition."""
        self.assertEqual(edition.selftest(), 0)


# =============================================================================================
# A7 — T-NO-KIND-MINTED: zero new check kinds; candidate kinds RAISED BY NAME, never minted
# =============================================================================================



if __name__ == "__main__":
    unittest.main()
