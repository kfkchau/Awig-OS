#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E STICK SEGMENT, CUT ON THE NEW CONSTITUTION (findings: planning/evidence/AWIG-SW6E-THE-STICKS-SEGMENT-ON-THE-NEW-CONSTITUTION-STEP-1-2026-12-14/FINDINGS.md, section 5).
# Takes a KEPT segment (GOVSEGM1 form, tools/probe/mkseg.py) and three built files. Writes a new segment in which every member is the kept member
# EXCEPT `artifacts` (the three files' sha256, exact form of the kept file) and `digest` (canonical_hash over `sealed` and `artifacts`, the one rule of
# region.bundle_digest, which the body's walker in src/awigos/body/kmain.c re-computes). Writes the four-line sidecar beside it: core, sealed, probetree, segment.
# Imports ONLY tools/refound/canonical_form.py (loaded by path) and the standard library. It never cuts rows and never reads the old part.
# NON-GOAL: no offensive capability. Validated by running its test module. Full declaration: SCOPE-STATEMENT.md.
#
# Usage (from the repo root):
#   python3 -I tools/probe/cutseg.py --kept <segment> --core <f> --sealed <f> --probetree <f> --out <segment>
"""tools/probe/cutseg.py - re-cut the probe segment's artifacts and digest over a kept segment, on the new constitution's canonical form."""

import argparse
import hashlib
import importlib.util
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_CANON = os.path.join(_HERE, os.pardir, "refound", "canonical_form.py")
_spec = importlib.util.spec_from_file_location("_canonical_form_for_cutseg", _CANON)
_cf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cf)
canonical_bytes = _cf.canonical_bytes
canonical_hash = _cf.canonical_hash

MAGIC = b"GOVSEGM1"
ARTIFACT_NAMES = ("core", "interpreter", "tree")      # the body requires exactly these three (kmain.c:749-752)
SIDECAR_KEYS = ("core", "sealed", "probetree", "segment")
_SHA_PREFIXED = re.compile(r"sha256:[0-9a-f]{64}\Z")


class CutRefused(ValueError):
    """A kept segment or an input that the cut will not accept. Raised, never approximated."""


def _until(b, i, term):
    j = b.find(term, i)
    if j < 0:
        raise CutRefused("no %r terminator from byte %d" % (term, i))
    return b[i:j], j + 1


def _read(b, i):
    """Decode one canonical value from b at offset i. Returns (value, next offset)."""
    if i >= len(b):
        raise CutRefused("truncated at byte %d" % i)
    t = b[i:i + 1]
    if t == b"n":
        return None, i + 1
    if t == b"b":
        v = b[i + 1:i + 2]
        if v == b"1":
            return True, i + 2
        if v == b"0":
            return False, i + 2
        raise CutRefused("bad bool at byte %d" % i)
    if t in (b"i", b"f"):
        raw, j = _until(b, i + 1, b";")
        text = raw.decode("ascii")
        return (int(text) if t == b"i" else float(text)), j
    if t in (b"s", b"y"):
        n_raw, j = _until(b, i + 1, b":")
        n = int(n_raw.decode("ascii"))
        raw = b[j:j + n]
        if len(raw) != n:
            raise CutRefused("string at byte %d runs past the end" % i)
        return (raw.decode("utf-8") if t == b"s" else raw), j + n
    if t in (b"l", b"d"):
        n_raw, j = _until(b, i + 1, b":")
        n = int(n_raw.decode("ascii"))
        if t == b"l":
            items = []
            for _ in range(n):
                v, j = _read(b, j)
                items.append(v)
            return items, j
        out = {}
        for _ in range(n):
            k, j = _read(b, j)
            v, j = _read(b, j)
            out[k] = v
        return out, j
    raise CutRefused("unknown tag %r at byte %d" % (t, i))


def _decode_whole(body):
    """Decode one canonical value that must fill the body exactly and re-encode to the same bytes."""
    value, end = _read(body, 0)
    if end != len(body):
        raise CutRefused("%d trailing bytes after the canonical value" % (len(body) - end))
    if canonical_bytes(value) != body:
        raise CutRefused("the body is not in the canonical form (re-encoding differs)")
    return value


def decode_segment(kept):
    """The members of a GOVSEGM1 segment, as a dict. Refuses a wrong magic or a non-canonical body."""
    kept = bytes(kept)
    if kept[:len(MAGIC)] != MAGIC:
        raise CutRefused("not a GOVSEGM1 segment (magic is %r)" % kept[:len(MAGIC)])
    seg = _decode_whole(kept[len(MAGIC):])
    if not isinstance(seg, dict):
        raise CutRefused("the segment's canonical value is not a mapping")
    return seg


def kept_artifacts(kept):
    """The artifacts member of a kept segment (the three shas, `sha256:<hex>` form)."""
    return dict(decode_segment(kept)["artifacts"])


def cut_bytes(kept, artifacts):
    """The new segment bytes: the kept segment with `artifacts` replaced and `digest` re-made.
    `artifacts` maps the three names in ARTIFACT_NAMES to `sha256:<hex>` strings. Every other member is kept as it was."""
    seg = decode_segment(kept)
    for name in ("sealed", "artifacts", "digest"):
        if name not in seg:
            raise CutRefused("kept segment has no %r member" % name)
    kept_art = seg["artifacts"]
    if not isinstance(kept_art, dict) or sorted(kept_art) != sorted(ARTIFACT_NAMES):
        raise CutRefused("kept artifacts are not exactly %s" % (ARTIFACT_NAMES,))
    if seg["digest"] != canonical_hash({"sealed": seg["sealed"], "artifacts": kept_art}):
        raise CutRefused("the kept segment's own digest does not follow the rule; it is not a segment to cut from")
    if not isinstance(artifacts, dict) or sorted(artifacts) != sorted(ARTIFACT_NAMES):
        raise CutRefused("artifacts must name exactly %s" % (ARTIFACT_NAMES,))
    new_art = {}
    for name in ARTIFACT_NAMES:
        sha = artifacts[name]
        if not isinstance(sha, str) or not _SHA_PREFIXED.match(sha):
            raise CutRefused("artifact %s is not a sha256:<64 hex> string: %r" % (name, sha))
        new_art[name] = sha
    seg["artifacts"] = new_art
    seg["digest"] = canonical_hash({"sealed": seg["sealed"], "artifacts": new_art})
    return MAGIC + canonical_bytes(seg)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sidecar_text(core_hex, sealed_hex, probetree_hex, segment_hex):
    return ("core %s\nsealed %s\nprobetree %s\nsegment %s\n"
            % (core_hex, sealed_hex, probetree_hex, segment_hex))


def main(argv):
    ap = argparse.ArgumentParser(description="Re-cut the probe segment's artifacts and digest over a kept segment.")
    ap.add_argument("--kept", required=True)
    ap.add_argument("--core", required=True)
    ap.add_argument("--sealed", required=True)
    ap.add_argument("--probetree", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if os.path.exists(args.out):
        sys.stderr.write("refused: %s exists; a pinned segment is never overwritten\n" % args.out)
        return 1
    if os.path.realpath(args.out) == os.path.realpath(args.kept):
        sys.stderr.write("refused: --out is the kept segment itself\n")
        return 1
    with open(args.kept, "rb") as fh:
        kept = fh.read()
    cores, sealed_h, tree_h = sha_file(args.core), sha_file(args.sealed), sha_file(args.probetree)
    artifacts = {"core": "sha256:" + cores, "interpreter": "sha256:" + sealed_h, "tree": "sha256:" + tree_h}
    try:
        data = cut_bytes(kept, artifacts)
    except CutRefused as e:
        sys.stderr.write("refused: %s\n" % e)
        return 1
    seg_hex = hashlib.sha256(data).hexdigest()
    with open(args.out, "wb") as fh:
        fh.write(data)
    with open(args.out + ".sidecar", "wb") as fh:
        fh.write(sidecar_text(cores, sealed_h, tree_h, seg_hex).encode("ascii"))
    print("wrote %s: %d bytes, digest %s" % (args.out, len(data), decode_segment(data)["digest"]))
    print("wrote %s.sidecar: core, sealed, probetree, segment" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
