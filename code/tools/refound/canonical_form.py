# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · machine register. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
# AWIG-SW6E BUILD 3A PART 2 (the exec plan AWIG-SW6E-BUILD-3A-2-OF-2; archi's [A3], board :13008): THE CANONICAL SERIALIZER, ENCODER HALF, AS A MODULE OF THE NEW CONSTITUTION.
# The form: a length-prefixed, type-tagged byte encoding (null n; false b0, true b1; int i<decimal>;; float f<repr>; (finite only, -0.0 folds to 0.0); str s<len>:<utf-8 of NFC>; bytes y<len>:<raw>; list and tuple l<count>:<items>; mapping d<count>:<key><value> pairs sorted by the key's own encoded bytes).
# A value the encoding cannot express raises NotCanonicalizable, and two keys that fold to one key refuse. NON-GOAL: no offensive capability. Validate by running and reading. Full declaration: SCOPE-STATEMENT.md.
import hashlib
import unicodedata
from collections.abc import Mapping

# THE ONE SERIALIZER, AS CODE OF THE NEW CONSTITUTION: the encoder half of the estate's canonical serializer, one module under tools/ so that the oath row's hash of the creator's block is made with no file of the old Python part open.
# Its output bytes are the old module's, byte for byte (tests/test_awigos_sw6e_b3a_2_the_old_part_leaves_the_making_path.py runs both over a fuzz of values and compares). The decoder and strip_derivation stay with the old part: the making steps use neither.
ENGINE_SURFACE = "canonical-serializer"


class NotCanonicalizable(ValueError):
    """A value the canonical encoding cannot express. Raised rather than approximated: an
    approximate hash is a false hold or a false stale that nothing downstream can see."""


def _encode(value, path="$"):
    if value is None:
        return b"n"
    if value is True:
        return b"b1"
    if value is False:
        return b"b0"
    if isinstance(value, int):                       # bool handled above (bool is an int)
        return b"i" + str(value).encode("ascii") + b";"
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise NotCanonicalizable(
                f"{path}: {value!r} is not a finite number — a non-finite value has no canonical form")
        if value == 0.0:
            value = 0.0                              # -0.0 and 0.0 are one quantity
        return b"f" + repr(value).encode("ascii") + b";"
    if isinstance(value, str):
        raw = unicodedata.normalize("NFC", value).encode("utf-8")
        return b"s" + str(len(raw)).encode("ascii") + b":" + raw
    if isinstance(value, (bytes, bytearray)):
        raw = bytes(value)
        return b"y" + str(len(raw)).encode("ascii") + b":" + raw
    if isinstance(value, Mapping):
        pairs = []
        seen = {}
        for k, v in value.items():
            ek = _encode(k, f"{path}.<key>")
            if ek in seen:
                raise NotCanonicalizable(
                    f"{path}: keys {seen[ek]!r} and {k!r} are different but canonicalize to the same key — "
                    "one of them would be silently dropped (one hash for two states)")
            seen[ek] = k
            pairs.append((ek, _encode(v, f"{path}.{k}")))
        pairs.sort(key=lambda p: p[0])               # total order on the KEY's own bytes
        body = b"".join(ek + ev for ek, ev in pairs)
        return b"d" + str(len(pairs)).encode("ascii") + b":" + body
    if isinstance(value, (list, tuple)):
        items = [_encode(v, f"{path}[{i}]") for i, v in enumerate(value)]
        return b"l" + str(len(items)).encode("ascii") + b":" + b"".join(items)
    raise NotCanonicalizable(
        f"{path}: {type(value).__name__} has no canonical form — the record's value space is "
        "null / bool / int / float / str / bytes / list / mapping")


def canonical_bytes(value):
    """The canonical byte encoding of one value. Deterministic across processes and runs:
    ordering is by encoded bytes, never by Python's hash (no PYTHONHASHSEED dependence)."""
    return _encode(value)


def canonical_hash(value):
    """The canonical hash, in the estate's one hash form ("sha256:<hex>"): the SEAL, minted over the canonical bytes of one value."""
    return "sha256:" + hashlib.sha256(canonical_bytes(value)).hexdigest()
