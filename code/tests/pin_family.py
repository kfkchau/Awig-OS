# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-helper · machine register. Vocabulary is
# OS-architecture: a host-side helper that cuts a unit's marked regions out of the box's C source before comparing it
# to a fixed base commit; the same cut kept in one module instead of five. NON-GOAL: no offensive capability.
# Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""tests/pin_family.py — THE FAMILY PIN, ONE CUT (C9-MAINT-44; archi :7561 point 4 and :7581, :7607, :7610).

The pin: "the box's source outside a unit's marked lines equals a fixed base commit". Each unit of the C9-P3m4 family marks the lines it adds
with its own mark, `C9-P3m4x`, in two forms: a region `/* C9-P3m4x BEGIN ... /* C9-P3m4x END */` followed by one blank line, and single marked lines.
This module holds the cut once, and the modules that pin a unit call it.

  FAMILY      the family's marks in LANDING ORDER (AWIG-SH1's part B, mark `sh1_p5i`, lands after the C9-P3m4 units: a marked line ends `/* sh1_p5i */`, a region opens `/* sh1_p5i BEGIN` and closes `/* sh1_p5i END */`; AWIG-SH1's part A, mark `sh1_p5t`, lands after it, in the same two forms; AWIG-SH1's part C, mark `sh1_p5k`, lands after that, in the same two forms; AWIG-SH1's part S3B, mark `sh1_s3b`, lands after that, in the same two forms). EXACTLY these, no wider class (`[bcde]`-shaped, never `[a-z]`): a mark that is not here is not cut,
              so an edit made under a foreign mark (`C9-P3m4z`, `C9-P3k`) is COMPARED and reds the pin. That is the tooth.
  beside      beside(src, own, replaced=()) cuts the regions and drops the marked lines of the `own` unit and of every LATER unit in FAMILY, and drops
              any line in `replaced`, and nothing else. A unit pinned before a later unit lands therefore does not red when the later unit's region
              appears, and no older module is edited for it: the next unit adds one name to FAMILY.
  replaced    the base lines a unit REPLACES (not adds). A caller passes them for the base side only when only the base carries them.
"""
import re
import subprocess

FAMILY = ("C9-P3m4b", "C9-P3m4c", "C9-P3m4d", "C9-P3m4e", "C9-P3m4d1", "sh1_p5i", "sh1_p5t", "sh1_p5k", "sh1_s3b", "sw6_t2", "sh1_sw6t0", "sh1_k3", "sh1_k5", "sh1_k7", "sh1_k8", "sh1_k9", "sh1_k11", "sh1_k12", "sh1_k13", "sh1_k14", "sh1_k15", "sh1_k25", "sh1_k24", "sh1_k27")


def _from(own):
    """the marks from `own` to the end of FAMILY (own and every later unit); an unknown mark is a caller error, never a silent no-op."""
    if own not in FAMILY:
        raise ValueError("%r is not a mark of the family %r" % (own, FAMILY))
    return FAMILY[FAMILY.index(own):]


def region_re(own):
    """one regex for the regions of own and later units, with the backreference form: a region must END with its own mark, and its blank line goes with it."""
    alt = "|".join(re.escape(m) for m in _from(own))
    return re.compile(r"/\* (" + alt + r") BEGIN.*?/\* \1 END \*/\n\n", re.S)


def mark_re(own):
    """a line that carries the mark of own or of a later unit (a whole mark: `C9-P3m4cx` is not C9-P3m4c)."""
    alt = "|".join(re.escape(m) for m in _from(own))
    return re.compile(r"(?:" + alt + r")\b")


def beside(src, own, replaced=()):
    """src without the regions of own and later units (and the blank line after each), without any line that carries one of those marks, and without any line in `replaced`."""
    cut = region_re(own).sub("", src)
    mark = mark_re(own)
    return "\n".join(ln for ln in cut.split("\n") if not mark.search(ln) and ln not in replaced)


def _read(path, errors=None):
    with open(path, encoding="utf-8", errors=errors) as f:
        return f.read()


def _git_show(root, commit, rel):
    """the text of rel at commit, or None when git cannot show it (a shallow tree, no .git)."""
    r = subprocess.run(["git", "-C", root, "show", "%s:%s" % (commit, rel)], capture_output=True, timeout=60)
    return r.stdout.decode("utf-8") if r.returncode == 0 else None
