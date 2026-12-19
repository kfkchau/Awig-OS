# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-helper · machine register. Vocabulary is OS-architecture: the one
# constant that names the commit from which the renamed tree began, so every test that compares a source file with its base compares with a tree
# that already holds the new names. NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""tests/rebase_pin.py - THE REBASE COMMIT, ONE HOME (AWIG-RENAME-BULK; planning/exec/AWIG-RENAME-BULK-THE-MOVE-THE-WORDS-AND-THE-REPOINT-IN-ONE-UNIT.md D8).

This is not a test file (the suite discovers `test_*.py`); it is a library in the shape `tests/era_pin.py` established.

REBASE_COMMIT is the first commit whose `src` and `tests` tree hashes equal the hashes the scratch rehearsal of the move-and-words pass recorded
(two runs, equal), with no test run between the start of the in-place pass and that equality. From it on, the source folders live under
src/awigos/ and carry the new name. A test that once compared a source file with the commit its unit began from compares it with this commit
instead; a test that once asserted a named difference between that commit and the head asserts the born-clean property instead: since
REBASE_COMMIT nothing outside the marked regions and rows changed.
"""

REBASE_COMMIT = "cf4b2f1391960da82e8270805337ef6d3c783613"


# ---------------------------------------------------------------------------------------------------------------------------------
# THE ONE DELIBERATE CHANGE SINCE THE REBASE COMMIT (AWIG-RENAME-BULK post-rebase cure; mtr ruling). The guest gate script held in
# src/awigos/body/enclosure.c (g_gate_script, under GATE_ON_BODY) named its modules by the flat dotted names; after the move the dotted
# names carry the package folder. Two exact hunks: the module table (7 entries re-keyed under "awigos", plus the "awigos" namespace entry)
# and a two-line guard in exec_module for an entry with no source file. A test that says "every other body file is the base" compares
# src/awigos/body/enclosure.c against the base text WITH THESE TWO HUNKS APPLIED (with_post_rebase_delta); any other difference in that
# file, or in any other file, is still a difference. Each OLD text must be found exactly once in the base text or the helper refuses.
# ---------------------------------------------------------------------------------------------------------------------------------
def _c_line(body, comment=""):
    return '    "' + body + '"' + comment + "\n"


_ENC_OLD_1 = "".join(_c_line(b) for b in (
    r'    \"kernel\": (\"ker_init.py\", True),\n',
    r'    \"kernel.keys\": (\"keys.py\", False),\n',
    r'    \"kernel.crypto\": (\"crypto.py\", False),\n',
    r'    \"kernel.canonical\": (\"canonical.py\", False),\n',
    r'    \"kernel.signer\": (\"signer.py\", False),\n',
    r'    \"bridge\": (\"brg_init.py\", True),\n',
    r'    \"bridge.host_seam\": (\"host_seam.py\", False),\n'))
_ENC_NEW_1 = (_c_line(r'    \"awigos\": (None, True),\n', " " * 30 + "/* the package folder: a namespace, no source of its own */")
              + "".join(_c_line(b) for b in (
                  r'    \"awigos.kernel\": (\"ker_init.py\", True),\n',
                  r'    \"awigos.kernel.keys\": (\"keys.py\", False),\n',
                  r'    \"awigos.kernel.crypto\": (\"crypto.py\", False),\n',
                  r'    \"awigos.kernel.canonical\": (\"canonical.py\", False),\n',
                  r'    \"awigos.kernel.signer\": (\"signer.py\", False),\n',
                  r'    \"awigos.bridge\": (\"brg_init.py\", True),\n',
                  r'    \"awigos.bridge.host_seam\": (\"host_seam.py\", False),\n')))
_ENC_OLD_2 = _c_line(r'    def exec_module(self, module):\n')
_ENC_NEW_2 = (_ENC_OLD_2 + _c_line(r'        if module.__spec__._ent is None:\n') + _c_line(r'            return\n'))

POST_REBASE_DELTAS = {
    "src/awigos/body/enclosure.c": ((_ENC_OLD_1, _ENC_NEW_1), (_ENC_OLD_2, _ENC_NEW_2)),
}


def with_post_rebase_delta(rel, base_text):
    """The base text of `rel` with the deliberate post-rebase hunks applied (None stays None: no history). Only the files named in
    POST_REBASE_DELTAS change; every other file is returned as it is. A hunk whose OLD text is not found exactly once REFUSES (the base moved)."""
    if base_text is None:
        return None
    for old, new in POST_REBASE_DELTAS.get(rel, ()):
        if base_text.count(old) != 1:
            raise AssertionError("post-rebase delta for %s: the OLD text is found %d times in the base text, not once" % (rel, base_text.count(old)))
        base_text = base_text.replace(old, new)
    return base_text
