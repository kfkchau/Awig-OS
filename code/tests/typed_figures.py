# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-helper · machine register. Vocabulary is OS-architecture and governed records: a host-side helper that reads every
# test file by its syntax tree, counts the typed figures a test holds (a typed hash, a typed size, a pin typed again, a switch tuple), and keeps the count of each file in one committed list
# that may only fall. It runs no test, reads no record and edits no file but the list it is told to write. NON-GOAL: no offensive capability. Validate by reading. Full declaration: SCOPE-STATEMENT.md.
"""tests/typed_figures.py - THE ONE CHECK OF THE TEST RULE: THE COUNTER AND ITS ONE COMMAND (AWIG-TW1 part 4).

THE RULE (planning/method/AWIG-BUILD-METHOD-UNDER-A-PROVEN-CALCULUS-2026-11-06.md, the addendum that replaces rule B): a test asserts a property; it holds no typed size and no typed hash of a made
output; what an output was is held once, in the committed baseline, and moves only by its one command; an input pin is typed once; a proof of one moment lives in its unit's evidence.

THE COUNT, by the syntax tree of each tests/*.py (tests/archive/ never). A HIT is one of five kinds, named by file, line and kind:
  a   a string constant (never a docstring) that is 32 or 64 lowercase hex and is no value of tests/baselines/INPUT-PINS.tsv: a made output's hash, or a hash of no known home
  b   a len(...) compared with an integer constant of 10 or more: assertEqual, assertEquals, assertNotEqual, assertNotEquals, or == and != of a Compare node, either argument order;
      a constant side that is a sum or a difference of constants (1294 + 10, 306 - 4) is read at its value
  c   a difference of two figures (neither side a constant) compared with an integer constant of 10 or more, in the same forms as b
  d   a tuple or a list of three or more strings that are switch names of the baseline's round_switches, less the named allowances (LEFT_TYPED)
  e   a pin typed again: a string constant equal to a value of tests/baselines/INPUT-PINS.tsv (never a made output); a test reads a pin by pin(name)
A name on the constant side is no hit; a hash in a comment has no node and is no hit.

THE LIST tests/baselines/TYPED-FIGURES-PER-FILE.tsv (path override AWIGOS_TYPED_FIGURES): a header, then one row for each file of tests/*.py: file, the count of a, b, c, d, e, and the total (tab separated,
sorted by file name; awk -F'\\t' 'NR>1{t+=$7}END{print t}' totals it). A file absent from the list counts 0. A count may only FALL.

THE ONE COMMAND
  python3 tests/typed_figures.py                  the totals by kind and the declared difference against the committed list; exit 1 when a count rose
  python3 tests/typed_figures.py --hits           each hit: file:line kind text
  python3 tests/typed_figures.py --write          regenerate the list; a rise or an unreadable file refuses it and nothing is written; falls, added rows and removed rows are printed, counted
  --dir DIR / --list FILE                         a folder of scratch test files and a scratch list (the plants)
The pins are read from AWIGOS_INPUT_PINS or tests/baselines/INPUT-PINS.tsv; the baseline's switch names from AWIGOS_RR1O_BASELINE or tests/baselines/DRIVER-OUTPUT-FIGURES.tsv (the two names driver_runs reads).
"""
import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("a", "b", "c", "d", "e")
HEADER = "file\t" + "\t".join(KINDS) + "\ttotal"
LIST_PATH = os.path.join(HERE, "baselines", "TYPED-FIGURES-PER-FILE.tsv")
PINS_PATH = os.path.join(HERE, "baselines", "INPUT-PINS.tsv")
BASELINE_PATH = os.path.join(HERE, "baselines", "DRIVER-OUTPUT-FIGURES.tsv")
HEX = re.compile(r"[0-9a-f]{32}|[0-9a-f]{64}")
EQUALS = ("assertEqual", "assertEquals", "assertNotEqual", "assertNotEquals")

# THE NAMED ALLOWANCES: each entry is one thing typed exactly as it stands in one module, with its why. An entry with "names" is a tuple of switch names (kind d), exact in file and order; an entry with
# "value" is one 32- or 64-hex string of a true input (kind a, for example a UUID). An allowed entry is not counted; a changed or another one is.
LEFT_TYPED = [
    {"file": "test_awigos_th1_the_round_table_rows.py", "names": tuple("TH1_DIM TH1_LINK_FIELD TH1_SLOT".split()),          # built, not typed as a tuple: the entry is no hit of its own file
     "why": "the names of switches set for one call by TH1's own context manager: the test's input, no figure of a made output (mtr :10561)"},
]


def list_path():
    return os.environ.get("AWIGOS_TYPED_FIGURES") or LIST_PATH


def read_pins(path=None):
    """The values of the pins file, the whole file read."""
    with open(path or os.environ.get("AWIGOS_INPUT_PINS") or PINS_PATH, encoding="utf-8") as fh:
        return set(r.split("\t")[1] for r in fh.read().split("\n")[1:] if r.count("\t") >= 2)


def read_switches(path=None):
    """The switch names the baseline records for its round runs (the figure round_switches)."""
    out = set()
    with open(path or os.environ.get("AWIGOS_RR1O_BASELINE") or BASELINE_PATH, encoding="utf-8") as fh:
        for ln in fh.read().split("\n")[1:]:
            p = ln.split("\t")
            if len(p) >= 7 and p[5] == "round_switches":
                out.update(p[6].split(","))
    return out


def context():
    return read_pins(), read_switches()


def _docstrings(tree):
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant) and isinstance(b.value.value, str):
                ids.add(id(b.value))
    return ids


def _int_of(n):
    """The integer a constant side stands for: a constant, a sum or a difference of constants; None for anything else (a name is no constant)."""
    if isinstance(n, ast.Constant) and type(n.value) is int:
        return n.value
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        v = _int_of(n.operand)
        return None if v is None else -v
    if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub)):
        a, b = _int_of(n.left), _int_of(n.right)
        if a is not None and b is not None:
            return a + b if isinstance(n.op, ast.Add) else a - b
    return None


def _is_len(n):
    return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "len"


def _is_difference(n):
    return isinstance(n, ast.BinOp) and isinstance(n.op, ast.Sub) and _int_of(n.left) is None and _int_of(n.right) is None


def _pair_kind(x, y):
    """b or c when one of the two sides is a constant of 10 or more and the other is a len() or a difference of two figures; else None. Either order."""
    for a, b in ((x, y), (y, x)):
        v = _int_of(b)
        if v is not None and v >= 10:
            if _is_len(a):
                return "b"
            if _is_difference(a):
                return "c"
    return None


def switch_tuple(node, switches, allowed_names=()):
    """The strings of a tuple or list node that is a switch tuple (three or more recorded switch names) and no allowed tuple, else None."""
    if isinstance(node, (ast.Tuple, ast.List)):
        els = [e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        if len([e for e in els if e in switches]) >= 3 and tuple(els) not in allowed_names:
            return els
    return None


def hits_in_source(fn, src, pins, switches):
    """[(kind, line, text)] the module source `src` (named fn) holds, in line order. Raises SyntaxError for a source that does not parse."""
    tree = ast.parse(src)
    docs = _docstrings(tree)
    allowed_names = set(e["names"] for e in LEFT_TYPED if e["file"] == fn and "names" in e)
    allowed_values = set(e["value"] for e in LEFT_TYPED if e["file"] == fn and "value" in e)
    out = []

    def seg(n):
        t = ast.get_source_segment(src if isinstance(src, str) else src.decode("utf-8"), n) or ""
        return " ".join(t.split())[:70]

    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs:
            if n.value in pins:
                out.append(("e", n.lineno, n.value[:16]))
            elif HEX.fullmatch(n.value) and n.value not in allowed_values:
                out.append(("a", n.lineno, n.value[:16]))
        elif isinstance(n, (ast.Tuple, ast.List)):
            els = switch_tuple(n, switches, allowed_names)
            if els is not None:
                out.append(("d", n.lineno, ",".join(els)[:60]))
        elif isinstance(n, ast.Compare):
            sides = [n.left] + list(n.comparators)
            for i, op in enumerate(n.ops):
                if isinstance(op, (ast.Eq, ast.NotEq)):
                    k = _pair_kind(sides[i], sides[i + 1])
                    if k:
                        out.append((k, n.lineno, seg(n)))
        elif isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else None)
            if name in EQUALS and len(n.args) >= 2:
                k = _pair_kind(n.args[0], n.args[1])
                if k:
                    out.append((k, n.lineno, seg(n)))
    return sorted(out, key=lambda h: (h[1], h[0]))


def count_tree(folder=None, ctx=None):
    """(counts {file: {kind: n}}, hits {file: [(kind, line, text)]}, unreadable [file]) over every *.py directly under the folder (default tests/)."""
    folder = folder or HERE
    pins, switches = ctx or context()
    counts, hits, bad = {}, {}, []
    for fn in sorted(os.listdir(folder)):
        p = os.path.join(folder, fn)
        if not fn.endswith(".py") or not os.path.isfile(p):
            continue
        try:
            with open(p, "rb") as fh:
                src = fh.read()
            h = hits_in_source(fn, src, pins, switches)
        except (SyntaxError, ValueError, UnicodeDecodeError):
            bad.append(fn)
            continue
        hits[fn] = h
        counts[fn] = dict((k, len([x for x in h if x[0] == k])) for k in KINDS)
    return counts, hits, bad


def render(counts):
    lines = [HEADER]
    for fn in sorted(counts):
        c = counts[fn]
        lines.append("%s\t%s\t%d" % (fn, "\t".join(str(c[k]) for k in KINDS), sum(c[k] for k in KINDS)))
    return "\n".join(lines) + "\n"


def read_list(path):
    """{file: {kind: n}} from the list; ValueError when it is not well formed (header, six numbers, total equal to the sum, one row per file)."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lines = text.split("\n")
    if not text.endswith("\n") or lines[0] != HEADER:
        raise ValueError("%s: the header or the closing newline is wrong" % path)
    out = {}
    for ln in lines[1:-1]:
        p = ln.split("\t")
        if len(p) != 7 or not all(x.isdigit() for x in p[1:]):
            raise ValueError("%s: a row is not a file and six numbers: %r" % (path, ln[:80]))
        c = dict(zip(KINDS, (int(x) for x in p[1:6])))
        if sum(c.values()) != int(p[6]) or p[0] in out:
            raise ValueError("%s: the total is not the sum, or the file is listed twice: %s" % (path, p[0]))
        out[p[0]] = c
    return out


def compare(today, listed):
    """The declared difference of today's counts against the list: rose and fell as (file, kind, old, new); added files (not listed, zero hits) and removed files (listed, gone). A file absent from the list counts 0."""
    rose, fell = [], []
    for fn in sorted(today):
        for k in KINDS:
            old, new = listed.get(fn, {}).get(k, 0), today[fn][k]
            if new > old:
                rose.append((fn, k, old, new))
    for fn in sorted(listed):
        for k in KINDS:
            old, new = listed[fn][k], today.get(fn, {}).get(k, 0)
            if new < old:
                fell.append((fn, k, old, new))
    added = [fn for fn in sorted(today) if fn not in listed and not any(today[fn].values())]
    removed = [fn for fn in sorted(listed) if fn not in today]
    return rose, fell, added, removed


def totals(counts):
    t = dict((k, sum(c[k] for c in counts.values())) for k in KINDS)
    t["all"] = sum(t[k] for k in KINDS)
    return t


def check(folder=None, path=None, ctx=None):
    """THE CHECK: the counts of today against the committed list. Returns a dict: today, hits, bad, listed, rose, fell, added, removed."""
    counts, hits, bad = count_tree(folder, ctx)
    listed = read_list(path or list_path())
    rose, fell, added, removed = compare(counts, listed)
    return {"today": counts, "hits": hits, "bad": bad, "listed": listed, "rose": rose, "fell": fell, "added": added, "removed": removed}


def declared_difference(r):
    lines = []
    for fn, k, old, new in r["rose"]:
        lines.append("DIFF\tROSE\t%s\t%s\t%d\t%d" % (fn, k, old, new))
    for fn, k, old, new in r["fell"]:
        lines.append("DIFF\tFELL\t%s\t%s\t%d\t%d" % (fn, k, old, new))
    for fn in r["added"]:
        lines.append("DIFF\tADDED\t%s" % fn)
    for fn in r["removed"]:
        lines.append("DIFF\tREMOVED\t%s" % fn)
    lines.append("DIFF-COUNTS\trose=%d fell=%d added=%d removed=%d unreadable=%d" % (len(r["rose"]), len(r["fell"]), len(r["added"]), len(r["removed"]), len(r["bad"])))
    return lines


def main(argv):
    folder, path, mode = None, None, "report"
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--dir":
            folder = argv[i + 1]
            i += 1
        elif a == "--list":
            path = argv[i + 1]
            i += 1
        elif a == "--hits":
            mode = "hits"
        elif a == "--write":
            mode = "write"
        else:
            sys.stderr.write("unknown argument %s\n" % a)
            return 2
        i += 1
    path = path or list_path()
    counts, hits, bad = count_tree(folder)
    if mode == "hits":
        for fn in sorted(hits):
            for k, ln, t in hits[fn]:
                print("%s:%d\t%s\t%s" % (fn, ln, k, t))
        return 1 if bad else 0
    t = totals(counts)
    print("TOTAL\t" + "\t".join("%s=%d" % (k, t[k]) for k in KINDS + ("all",)) + "\tfiles=%d" % len(counts))
    for fn in bad:
        print("UNREADABLE\t%s" % fn)
    if not os.path.exists(path):
        if mode != "write":
            print("NO LIST at %s" % path)
            return 1
        r = {"rose": [], "fell": [], "added": [], "removed": [], "bad": bad}
        print("NEW LIST\t%s\tfiles=%d" % (path, len(counts)))
    else:
        listed = read_list(path)
        rose, fell, added, removed = compare(counts, listed)
        r = {"rose": rose, "fell": fell, "added": added, "removed": removed, "bad": bad}
        print("\n".join(declared_difference(r)))
        if rose or bad:
            print("REFUSED: a count rose or a file cannot be read; nothing is written" if mode == "write" else "A COUNT ROSE" if rose else "A FILE CANNOT BE READ")
            return 1
    if mode == "write":
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(render(counts))
        os.replace(tmp, path)
        print("WRITTEN\t%s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
