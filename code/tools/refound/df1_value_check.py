#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library checker that asks the foundation module, word 10, whether a dimension's definition holds at its creation:
# for a classes definition the classes holding each dot of the range at the measure are counted by membership, and a dot in two classes, a hole, a mark that names no dot at the measure and a class outside the range are each refused by name;
# for a value it gives the class the value is in, or refuses it by name; it opens no file of the record, writes no row and decides nothing in the record). NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""df1_value_check.py - THE VALUE CHECK OF THE DEFINITION ROWS (AWIG-DF1, build b2; design/79 v0.35 word 10 and section 8 item 4).

    python3 -I tools/refound/df1_value_check.py --example        print word 10's five answers on the survey, each refusal by name (A2 iii)
    python3 -I tools/refound/df1_value_check.py --kinds          print, for each kind of word 10, whether a definition with no setup is attached and what it lacks

EVERY DECISION IS A CALL OF THE MODULE (tools/foundation/words.py, loaded by path and never edited). This file holds no copy of a word: dimension() builds the definition and counts the classes of every dot
by membership, line() makes the segments, distance(op='count') counts, nested() is the word 9 call the one-dot read must NOT make. What this file adds is only the reading of the module's one refusal text into
the separate refusals it names (a dot in two classes, a hole dot, a mark that names no dot, a class outside the range), so a row checker and the definition rows can list each by name.

THE FOUR ANSWERS FOR A CLASSES DEFINITION AT ITS CREATION (word 10, v0.35): a class with a dot outside the range is refused by name; then for every dot of the range the classes holding it are counted BY MEMBERSHIP:
two or more, the dot is in two classes; none, the dot is a hole at the measure; a mark that names no dot at the measure is refused for the mark. The answer for a VALUE is membership too: in one class, in two or in none.
A ONE-DOT CLASS IS READ BY MEMBERSHIP, NEVER BY WORD 9: word 9 refuses a one-dot side (check_word9_one_dot_side below makes the call and returns the module's refusal).
"""
import importlib.util
import os
import re
import sys

NOTE_DF1 = "NOTE[DF1] this file calls the words module for every decision and copies no word of it (plan section 7 (c))"

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
if REPO not in sys.path:                    # loaded by its path under the isolated switch: the repository root on the path
    sys.path.insert(0, REPO)
from tools.constitution import words as _words


def load_words(path=None):
    """The words module, loaded by its path under a name of this file's own, so the module is run and never edited or imported by a shared name."""
    if path is None:
        return _words
    spec = importlib.util.spec_from_file_location("awigos_df1_words", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


W = load_words()
CHOSEN_A = lambda d: 1 if d == "a" else 0
REF = W.Ref("a", "b", CHOSEN_A, measure=1, ticks=(0, 1), universe=("e",))        # the reference of the checks: the pair of dots a, b with a tagged, a measure of one for the shared time line


class Refusal:
    """One refusal, by name: kind in ('two-classes', 'hole', 'no-dot', 'outside-range', 'not-attached', 'value-in-no-class', 'value-in-two-classes', 'other'), the thing it names, and the module's own text."""
    __slots__ = ("kind", "what", "text")

    def __init__(self, kind, what, text):
        self.kind, self.what, self.text = kind, what, text

    def __repr__(self):
        return "Refusal(%s, %s)" % (self.kind, self.what)

    def named(self):
        return "%s: %s" % (self.kind, self.what)


def read_refusal(text):
    """The module's refusal text -> the list of Refusal it names. The text is the module's and is kept whole in each Refusal.text; this only separates what the module joined with '; ' by the module's own phrases."""
    body = text[len("dimension: "):] if text.startswith("dimension: ") else text
    m = re.match(r"^the mark (.+) names no dot at the measure (.+)$", body)
    if m:
        return [Refusal("no-dot", "the mark %s at the measure %s" % (m.group(1), m.group(2)), text)]
    out, rest = [], body
    for kind, pat in (("outside-range", r"class (.+?) has a dot outside the range"), ("two-classes", r"the dots (.+?) are each in two classes"), ("hole", r"the hole dots (.+?) are in no class")):
        for m in re.finditer(pat, body):
            out.append(Refusal(kind, m.group(1) if kind != "outside-range" else "class %s" % m.group(1), text))
            rest = rest.replace(m.group(0), "")
    leftover = [x for x in rest.split("; ") if x.strip()]
    for x in leftover:
        out.append(Refusal("other", x, text))
    return out


def check_classes(range_, measure, classes, owned=None, ref=REF):
    """THE CHECK AT THE CREATION of a classes definition: range_ = (mark, mark), measure, classes = {name: mark | (mark, mark) | [runs]}, owned = {mark: 'first' | 'second'} (a way of writing a split dot).
    -> {'ok': bool, 'refusals': [Refusal], 'dimension': the module's dimension or None}. One call of the module's dimension(); nothing is decided here."""
    setup = {"range": tuple(range_), "measure": measure, "classes": dict(classes)}
    if owned:
        setup["owned"] = dict(owned)
    try:
        D = W.dimension(ref, "classes-under-check", "classes", setup)
    except ValueError as e:
        return {"ok": False, "refusals": read_refusal(str(e)), "dimension": None}
    return {"ok": True, "refusals": [], "dimension": D}


def check_value(dimension, mark):
    """THE VALUE CHECK of an attached dimension: its own value(); a value in no class or in two, or a mark that names no dot, is refused by name. -> (value or None, [Refusal])."""
    try:
        return dimension["value"](mark), []
    except ValueError as e:
        t = str(e)
        if "in 0 classes" in t:
            return None, [Refusal("value-in-no-class", "the value %s" % (mark,), t)]
        if re.search(r"in [2-9]\d* classes", t):
            return None, [Refusal("value-in-two-classes", "the value %s" % (mark,), t)]
        if "names no dot" in t:
            return None, [Refusal("no-dot", "the mark %s" % (mark,), t)]
        if "is not attached" in t:
            return None, [Refusal("not-attached", "the value %s" % (mark,), t)]
        return None, [Refusal("other", "the value %s" % (mark,), t)]


def check_definition(kind, setup=None, ref=REF, kinds=None):
    """A definition of ANY kind at its creation: -> {'attached': bool, 'missing': [names the kind's setup lacks], 'refusals': [Refusal]}. A dimension not set up to its kind's basic level is NOT ATTACHED (word 10): it holds no value,
    and a value proposed in it is refused at the attachment by name (check_value). A classes setup that is complete is checked by check_classes' four answers."""
    try:
        D = W.dimension(ref, "definition-under-check", kind, setup, kinds)
    except ValueError as e:
        return {"attached": False, "missing": [], "refusals": read_refusal(str(e)), "dimension": None}
    return {"attached": D["attached"], "missing": list(D["missing"]), "refusals": [], "dimension": D}


def value_in_definition(kind, setup, value, ref=REF, kinds=None):
    """The whole path of check 4 for one value: the definition at its creation, then the value check. -> (ok, [Refusal]). A value in a dimension that is not attached is refused at the attachment by name."""
    d = check_definition(kind, setup, ref, kinds)
    if d["refusals"]:
        return False, d["refusals"]
    v, why = check_value(d["dimension"], value)
    return (not why), why


def check_word9_one_dot_side(ref=REF):
    """The call word 9 must refuse: nested() on a one-dot side. A one-dot class (Very high: the dot 3) is read by membership; reading it by word 9 is the module's own refusal, returned here as text."""
    try:
        W.nested(ref, (30, 30), (0, 30))
    except ValueError as e:
        return str(e)
    return None


SURVEY = {"range": ("0", "3"), "classes": {"Low": ("0", "1"), "Medium": ("1", "2"), "High": ("2", "2.9"), "Very high": "3"}}
PEOPLES_CUT = {"Low": ("0", "0.9"), "Medium": ("1.0", "1.9"), "High": ("2.0", "2.9"), "Very high": "3.0"}


def example():
    """WORD 10's example as design/79 v0.35 writes it: the survey, Low 0 to 1, Medium 1 to 2, High 2 to 2.9, Very high the dot 3, range 0 to 3. -> a list of (title, text) answers, five of them plus the one-dot read."""
    ans = []

    def show(title, r):
        ans.append((title, "ok" if r["ok"] else "REFUSED: " + " | ".join(x.named() for x in r["refusals"])))
    show("1. the survey at measure 0.1 (refused for the dots 1.0 and 2.0, no hole)", check_classes(SURVEY["range"], "0.1", SURVEY["classes"]))
    show("2. the survey at measure 0.01 (the same two dots and the nine hole dots 2.91 to 2.99)", check_classes(SURVEY["range"], "0.01", SURVEY["classes"]))
    show("3. the survey at measure 1 (the mark 2.9 names no dot)", check_classes(SURVEY["range"], "1", SURVEY["classes"]))
    r = check_classes(SURVEY["range"], "0.1", PEOPLES_CUT)
    show("4. the people's cut at measure 0.1 (passes)", r)
    if r["ok"]:
        got = [check_value(r["dimension"], m)[0] for m in ("0", "1.0", "1.9", "2.9", "3.0")]
        ans.append(("4b. the cut's values 0, 1.0, 1.9, 2.9, 3.0 read by membership", ", ".join(got)))
        ans.append(("4c. the value 3.5 against the cut", "REFUSED: " + " | ".join(x.named() for x in check_value(r["dimension"], "3.5")[1])))
    show("5. a class 3.5 over the range 0 to 3 (outside the range)", check_classes(SURVEY["range"], "0.1", {"All": ("0", "3.5")}))
    ans.append(("6. the one-dot class read by word 9 (the module's refusal)", check_word9_one_dot_side() or "NOT REFUSED"))
    return ans


def main(argv):
    if "--example" in argv:
        for title, text in example():
            print(title)
            print("   " + text.replace("\n", " ")[:700])
        return 0
    if "--kinds" in argv:
        for kind in sorted(W.KINDS):
            d = check_definition(kind, None)
            print("%-18s attached=%-5s lacks=%s" % (kind, d["attached"], d["missing"]))
        return 0
    print(__doc__)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
