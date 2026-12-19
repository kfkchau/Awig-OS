#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (the exhaustive check of
# design/81 section 6 kind (g): every case of a small bounded lattice is answered by the foundation module and by a SECOND definition
# written apart from it from dot sets alone, and every case where the two answers differ is listed with both answers; nothing is fixed
# on either side). NON-GOAL: no offensive capability. Validated by running its module. Full declaration: SCOPE-STATEMENT.md.
"""run_lattice.py - THE EXHAUSTIVE CHECK OVER A BOUNDED LATTICE (AWIG-RN1B, design/81 section 6 kind (g), mtr :8705).

    python3 tools/foundation/run_lattice.py --family SEG|CLASS|BOX|BREAKDOWN|REGION --out DIR   run one family, write DIR/<FAMILY>.cases
                                                                                                (every case), .diff (the differing cases), .sum
    python3 tools/foundation/run_lattice.py --counts                                            the bound's case count per family, no module call
    python3 tools/foundation/run_lattice.py --report RUN1 RUN2 --evidence DIR                   write DIR/CASES.txt and DIR/DIFFERENCES.txt
    --second PATH --plant      compare against a second-definition file other than the hashed one (a plant on a scratch copy only)
    --module PATH              the module file (default tools/foundation/words.py)

EXIT  0 every case agrees and the case count equals A0's figure   1 a difference, listed   2 a count differs from A0's, the second file is
not the hashed one without --plant, or bad arguments.

THE BOUND was fixed in the A0 census (planning/evidence/AWIG-RN1B-.../A0-census.txt) from design/79's text before the module was read:
  SEG        a line of 8 dots: every ordered pair of its 36 segments (word 9)
  CLASS      the range S(0, 6) at measure 1: at each interior mark 1..5 no cut (N) or a cut whose split dot is owned left (L), right (R),
             both (B, a dot in two classes) or neither (H, a hole); the first class starts at 0 (F), 1 (S) or -1 (O), the last stops at 6 (F),
             5 (S) or 7 (O); a writing that makes an empty class is no cut (word 10, C03): the conflict check and the value check for -1..7
  BOX        a 4 by 4 grid: every multiset of 3 of its 100 boxes, one segment per dimension: the box rule on the 6 ordered pairs and the
             computed nesting of each entity (word 13)
  BREAKDOWN  every parent box with every one child and every multiset of two children, read by cells (C06)
  REGION     every region (100 boxes, 10 one-axis classes on x, 10 on y) against every point of -1..4 squared (C11)

THE MODULE IS CALLED BY NAME ONLY: nested (W09), dimension (W10) and its value(), world (W13) with its returned box rule, mece_breakdown
(C06), region (C11), with Ref and entity to build the inputs. The second file is loaded from its path and never edited here.
C03, THE WAY OF WRITING A SPLIT DOT, is read by the module three ways per cut: the stored runs (A); the split dots written shared and
owned by 'first' or 'second', the owned entries in increasing mark order (UP) and in decreasing mark order (DOWN). The second definition
reads the stored runs, since ownership is a way of writing the same runs (design/79 word 10).
THE BOX RULE OF THE MODULE is read once per distinct ordered pair of boxes (it is a function of the two extents and the reference);
world() is called for every entity of every world, so the nesting is the module's own on every case.
"""
import argparse
import hashlib
import importlib.util
import itertools
import os
import re
import sys
import time as _clock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SECOND_PATH = os.path.join(HERE, "lattice_second.py")
MODULE_PATH = os.path.join(REPO, "tools", "constitution", "words.py")
SECOND_SHA = "c01ce70e639e5c240e4d18cde524320738af009a0acc605c7063c40a1a164340"     # SECOND-HASH.txt, written before the module was read
A0_COUNTS = {"SEG": 1296, "CLASS": 10946, "BOX": 171700, "BREAKDOWN": 515000, "REGION": 4320}
FAMILIES = ("SEG", "CLASS", "BOX", "BREAKDOWN", "REGION")
SAMPLE_EVERY = {"SEG": 1, "CLASS": 73, "BOX": 1145, "BREAKDOWN": 3433, "REGION": 29}
LIST_IN_FULL_UP_TO = 20000          # a family's differing cases are written to DIFFERENCES.txt one per line up to this many


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------------------------------------------------
# THE BOUND (the A0 census), enumerated in a fixed order
# ---------------------------------------------------------------------------------------------------------------------

def segments8():
    return [(j, k) for j in range(8) for k in range(j, 8)]


def seg_cases():
    s = segments8()
    return [(a, b) for a in s for b in s]


START = {"F": 0, "S": 1, "O": -1}
STOP = {"F": 6, "S": 5, "O": 7}


def cut_pieces(opts, s, e):
    """The stored runs of a cut: [(start, stop)] per class, left to right; None when a class would be empty."""
    cuts = [m for m in range(1, 6) if opts[m - 1] != "N"]
    starts = [START[s]] + [(m if opts[m - 1] in "RB" else m + 1) for m in cuts]
    stops = [(m if opts[m - 1] in "LB" else m - 1) for m in cuts] + [STOP[e]]
    pieces = list(zip(starts, stops))
    return None if any(a > b for a, b in pieces) else pieces


def cut_written(opts, s, e):
    """C03: the same cut with each L or R split dot WRITTEN SHARED by both classes, and the owned entries {mark: 'first'|'second'}."""
    cuts = [m for m in range(1, 6) if opts[m - 1] != "N"]
    starts = [START[s]] + [(m if opts[m - 1] in "LRB" else m + 1) for m in cuts]
    stops = [(m if opts[m - 1] in "LRB" else m - 1) for m in cuts] + [STOP[e]]
    owned = [(m, "first" if opts[m - 1] == "L" else "second") for m in cuts if opts[m - 1] in "LR"]
    return list(zip(starts, stops)), owned


def class_cases():
    out = []
    for opts in itertools.product("NLRBH", repeat=5):
        for s in "FSO":
            for e in "FSO":
                p = cut_pieces(opts, s, e)
                if p is not None:
                    out.append(("".join(opts), s, e, p))
    return out


def boxes4():
    """The 100 boxes of the 4 by 4 grid, (x1, x2, y1, y2), in a fixed order."""
    side = [(j, k) for j in range(4) for k in range(j, 4)]
    return [(x[0], x[1], y[0], y[1]) for x in side for y in side]


def box_name(b):
    return "x%d-%dy%d-%d" % b


def box_worlds():
    return itertools.combinations_with_replacement(range(100), 3)


def breakdown_cases():
    for p in range(100):
        for c in range(100):
            yield (p, (c,))
        for c1, c2 in itertools.combinations_with_replacement(range(100), 2):
            yield (p, (c1, c2))


def regions():
    """120 regions: the 100 boxes over x and y, then the 10 classes over x alone, then the 10 over y alone; each {dim: (lo, hi)}."""
    side = [(j, k) for j in range(4) for k in range(j, 4)]
    out = [{"x": (b[0], b[1]), "y": (b[2], b[3])} for b in boxes4()]
    out += [{"x": s} for s in side] + [{"y": s} for s in side]
    return out


def region_name(r):
    return "".join("%s%d-%d" % (n, r[n][0], r[n][1]) for n in sorted(r))


def region_cases():
    pts = [(p, q) for p in range(-1, 5) for q in range(-1, 5)]
    return [(i, pt) for i in range(120) for pt in pts]


def count_family(name):
    if name == "SEG":
        return len(seg_cases())
    if name == "CLASS":
        return len(class_cases())
    if name == "BOX":
        return sum(1 for _ in box_worlds())
    if name == "BREAKDOWN":
        return sum(1 for _ in breakdown_cases())
    if name == "REGION":
        return len(region_cases())
    raise ValueError(name)


# ---------------------------------------------------------------------------------------------------------------------
# THE TWO READINGS AND THEIR COMMON FORM
# ---------------------------------------------------------------------------------------------------------------------

class Lattice:
    def __init__(self, second_path=SECOND_PATH, module_path=MODULE_PATH):
        self.second_path, self.module_path = second_path, module_path
        self.second_sha, self.module_sha = sha256_file(second_path), sha256_file(module_path)
        self.S = load(second_path, "rn1b_second")
        self.M = load(module_path, "rn1b_module")
        M = self.M
        self.ref = M.Ref("a", "b", lambda d: 1 if d == "a" else 0, measure=1, ticks=(0,), universe=("A", "e0", "e1", "e2"))
        self.anchor = M.entity(self.ref, "A", {}, {"E": {0: 1}, "X": {0: {"x": (0, 3), "y": (0, 3)}}})
        self.box_rule = M.world(self.ref, self.anchor, [], 0)["box"]
        self.boxes = boxes4()
        self._ents = {}
        self._modbox = {}

    # ---- SEG -------------------------------------------------------------------------------------------------------
    def seg_second(self, a, b):
        S = self.S
        return S.ds_w9(S.ds_dots(*a), S.ds_dots(*b))

    def seg_module(self, a, b):
        try:
            w = self.M.nested(self.ref, a, b)
        except ValueError as exc:
            return "REFUSED" if "two or more dots" in str(exc) else "ERROR:ValueError:%s" % str(exc)[:80]
        except Exception as exc:
            return "ERROR:%s:%s" % (type(exc).__name__, str(exc)[:80])
        return "SAME" if w == "ONE" else w

    def seg_line(self, case):
        a, b = case
        sd, md = self.seg_second(a, b), self.seg_module(a, b)
        return "SEG %d-%d %d-%d | SD %s | MOD %s" % (a[0], a[1], b[0], b[1], sd, md), sd == md

    # ---- CLASS -----------------------------------------------------------------------------------------------------
    @staticmethod
    def _value_sd(ans):
        if ans[0] == "CLASS":
            return "C%d" % ans[1]
        if ans[0] == "REFUSED-NONE":
            return "NONE"
        if ans[0] == "REFUSED-TWO":
            return "TWO%d" % (len(ans) - 1)
        if ans[0] == "NOT-ATTACHED":
            return "NA"
        return "?%r" % (ans,)

    @staticmethod
    def _conf(verdict, outside, two, holes):
        if verdict == "PASS":
            return "PASS"
        return "REFUSED o=%s t=%s h=%s" % (",".join(str(i) for i in outside) or "-", ",".join(str(x) for x in two) or "-",
                                           ",".join(str(x) for x in holes) or "-")

    def class_second(self, pieces):
        S = self.S
        cls = [S.ds_dots(a, b) for a, b in pieces]
        v, o, t, h = S.ds_class_check(0, 6, cls)
        vals = [self._value_sd(S.ds_value_check(0, 6, cls, x)) for x in range(-1, 8)]
        return self._conf(v, o, t, h), ";".join(vals)

    @staticmethod
    def _parse_dimension_refusal(msg):
        outside = sorted({int(c[1:]) for c in re.findall(r"class (c\d+) has a dot outside the range", msg)})
        m2 = re.search(r"the dots (.*?) are each in two classes", msg)
        mh = re.search(r"the hole dots (.*?) are in no class", msg)
        two = [int(float(x)) for x in re.findall(r"(-?\d+(?:\.\d+)?) \(", m2.group(1))] if m2 else []
        holes = [int(float(x)) for x in re.findall(r"-?\d+(?:\.\d+)?", mh.group(1))] if mh else []
        if not (outside or m2 or mh):
            return "OTHER %s" % msg.replace("|", "/")[:160]
        return "REFUSED o=%s t=%s h=%s" % (",".join(str(i) for i in outside) or "-", ",".join(str(x) for x in sorted(two)) or "-",
                                           ",".join(str(x) for x in sorted(holes)) or "-")

    def _class_module_once(self, classes, owned=None):
        setup = {"range": (0, 6), "measure": 1, "classes": classes}
        if owned:
            setup["owned"] = owned
        try:
            D = self.M.dimension(self.ref, "c", "classes", setup)
        except ValueError as exc:
            return self._parse_dimension_refusal(str(exc)), ";".join(["NA"] * 9)
        except Exception as exc:
            return "ERROR:%s:%s" % (type(exc).__name__, str(exc)[:80]), ";".join(["NA"] * 9)
        vals = []
        for x in range(-1, 8):
            try:
                got = D["value"](x)
                vals.append("C%d" % int(got[1:]))
            except ValueError as exc:
                m = re.search(r"is in (\d+) classes", str(exc))
                n = int(m.group(1)) if m else -1
                vals.append("NONE" if n == 0 else ("TWO%d" % n if n >= 2 else "ERR"))
        return "PASS", ";".join(vals)

    def class_module(self, opts, s, e, pieces):
        stored = {"c%d" % i: (a, b) for i, (a, b) in enumerate(pieces)}
        written, owned = cut_written(opts, s, e)
        wclasses = {"c%d" % i: (a, b) for i, (a, b) in enumerate(written)}
        up = {m: w for m, w in sorted(owned)}
        down = {m: w for m, w in sorted(owned, reverse=True)}
        return (self._class_module_once(stored), self._class_module_once(wclasses, up), self._class_module_once(wclasses, down))

    def class_line(self, case):
        opts, s, e, pieces = case
        sd = self.class_second(pieces)
        a, up, down = self.class_module(opts, s, e, pieces)
        parts = [name for name, got in (("A", a), ("UP", up), ("DOWN", down)) if got != sd]
        text = "CLASS %s/%s%s pieces %s | SD %s V %s | MOD-A %s V %s | MOD-UP %s V %s | MOD-DOWN %s V %s" % (
            opts, s, e, " ".join("%d-%d" % p for p in pieces), sd[0], sd[1], a[0], a[1], up[0], up[1], down[0], down[1])
        if parts:
            text += " | DIFFER IN %s" % ",".join(parts)
        return text, not parts

    # ---- BOX -------------------------------------------------------------------------------------------------------
    def _sd_box(self, i):
        b = self.boxes[i]
        S = self.S
        return {"x": S.ds_dots(b[0], b[1]), "y": S.ds_dots(b[2], b[3])}

    def _ext(self, i):
        b = self.boxes[i]
        return {"x": (b[0], b[1]), "y": (b[2], b[3])}

    def _ent(self, slot, i):
        key = (slot, i)
        if key not in self._ents:
            self._ents[key] = self.M.entity(self.ref, "e%d" % slot, {}, {"E": {0: 1}, "X": {0: self._ext(i)}})
        return self._ents[key]

    def module_box_word(self, i, j):
        key = (i, j)
        if key not in self._modbox:
            try:
                w = self.box_rule(self._ext(i), self._ext(j))
                w = "SAME" if w == "ONE" else ("LISTED" if w is None else w)
            except Exception as exc:
                w = "ERROR:%s" % type(exc).__name__
            self._modbox[key] = w
        return self._modbox[key]

    def second_box_word(self, i, j):
        return self.S.ds_box_word(self._sd_box(i), self._sd_box(j))

    def box_line(self, world):
        S = self.S
        zw, zheld = S.ds_world_nesting([self._sd_box(i) for i in world])
        sd = " ".join("p%d%d=%s" % (a, b, zw[(a, b)]) for a in range(3) for b in range(3) if a != b)
        sd += " " + " ".join("n%d=(%s)" % (j, ",".join(str(x) for x in zheld[j])) for j in range(3))
        mw = " ".join("p%d%d=%s" % (a, b, self.module_box_word(world[a], world[b])) for a in range(3) for b in range(3) if a != b)
        nests = []
        for j in range(3):
            try:
                got = self.M.world(self.ref, self._ent(j, world[j]), [self._ent(i, world[i]) for i in range(3) if i != j], 0)["Nested"]
                nests.append("n%d=(%s)" % (j, ",".join(str(int(x[1:])) for x in sorted(got))))
            except Exception as exc:
                nests.append("n%d=ERROR:%s" % (j, type(exc).__name__))
        md = mw + " " + " ".join(nests)
        text = "BOX %d.%d.%d [%s %s %s] | SD %s | MOD %s" % (world + tuple(box_name(self.boxes[i]) for i in world) + (sd, md))
        return text, sd == md

    # ---- BREAKDOWN ---------------------------------------------------------------------------------------------------
    @staticmethod
    def _cells_text(cells):
        return ",".join("%d.%d" % c for c in sorted(cells)) or "-"

    def breakdown_second(self, p, children):
        v, two, holes, outside = self.S.ds_breakdown(self._sd_box(p), [self._sd_box(c) for c in children])
        flat = lambda cs: [(dict(c)["x"], dict(c)["y"]) for c in cs]
        if v == "MECE":
            return "MECE"
        return "NOT t=%s h=%s o=%s" % (self._cells_text(flat(two)), self._cells_text(flat(holes)), self._cells_text(flat(outside)))

    @staticmethod
    def _expand_cell(text):
        span = {}
        for part in text.split(", "):
            m = re.fullmatch(r"(x|y) (-?\d+)(?: to (-?\d+))?", part)
            if not m:
                return None
            lo = int(m.group(2))
            hi = int(m.group(3)) if m.group(3) is not None else lo
            span[m.group(1)] = range(lo, hi + 1)
        if set(span) != {"x", "y"}:
            return None
        return {(x, y) for x in span["x"] for y in span["y"]}

    def breakdown_module(self, p, children):
        try:
            self.M.mece_breakdown(self.ref, self.anchor, self._ext(p), [self._ext(c) for c in children], {"x": 1, "y": 1}, 0)
            return "MECE"
        except ValueError as exc:
            msg = str(exc)
            head = "mece_breakdown: refused by name: "
            if not msg.startswith(head):
                return "OTHER %s" % msg[:160]
            two, holes, outside = set(), set(), set()
            for prob in msg[len(head):].split("; "):
                m = re.fullmatch(r"(ME|CE) at the cell (.*?): (in \d+ children \(.*\)|a cell of child .* outside the parent|in no child, a hole)", prob)
                cells = self._expand_cell(m.group(2)) if m else None
                if cells is None:
                    return "OTHER %s" % prob[:160]
                if m.group(1) == "ME":
                    two |= cells
                elif m.group(3).endswith("a hole"):
                    holes |= cells
                else:
                    outside |= cells
            return "NOT t=%s h=%s o=%s" % (self._cells_text(two), self._cells_text(holes), self._cells_text(outside))
        except Exception as exc:
            return "ERROR:%s:%s" % (type(exc).__name__, str(exc)[:120])

    def breakdown_line(self, case):
        p, children = case
        sd, md = self.breakdown_second(p, children), self.breakdown_module(p, children)
        text = "BREAKDOWN parent %d [%s] children %s [%s] | SD %s | MOD %s" % (
            p, box_name(self.boxes[p]), ".".join(str(c) for c in children), " ".join(box_name(self.boxes[c]) for c in children), sd, md)
        return text, sd == md

    # ---- REGION ------------------------------------------------------------------------------------------------------
    def region_line(self, case, _regions=regions()):
        i, (p, q) = case
        r = _regions[i]
        sd = self.S.ds_region_holds({n: self.S.ds_dots(*r[n]) for n in r}, {"x": p, "y": q})
        try:
            md = "MEMBER" if self.M.region(self.ref, {n: {"seg": r[n]} for n in r}, {"x": p, "y": q})["holds"] else "NONMEMBER"
        except Exception as exc:
            md = "ERROR:%s" % type(exc).__name__
        return "REGION %d [%s] point %d,%d | SD %s | MOD %s" % (i, region_name(r), p, q, sd, md), sd == md

    def cases_and_reader(self, family):
        return {"SEG": (seg_cases(), self.seg_line), "CLASS": (class_cases(), self.class_line), "BOX": (box_worlds(), self.box_line),
                "BREAKDOWN": (breakdown_cases(), self.breakdown_line), "REGION": (region_cases(), self.region_line)}[family]


def run_family(lat, family, out_dir):
    """Run every case of one family; write <FAMILY>.cases, .diff and .sum in out_dir AS IT GOES. Returns (count, differ)."""
    os.makedirs(out_dir, exist_ok=True)
    cases, reader = lat.cases_and_reader(family)
    started = _clock.strftime("%H:%M:%S")
    n = differ = 0
    hasher = hashlib.sha256()
    with open(os.path.join(out_dir, family + ".cases"), "w", encoding="utf-8") as fc, \
            open(os.path.join(out_dir, family + ".diff"), "w", encoding="utf-8") as fd:
        for case in cases:
            text, same = reader(case)
            line = text + (" | AGREE" if same else " | DIFFER") + "\n"
            fc.write(line)
            hasher.update(line.encode("utf-8"))
            n += 1
            if not same:
                differ += 1
                fd.write(line)
            if n % 5000 == 0:
                fc.flush()
                fd.flush()
                with open(os.path.join(out_dir, family + ".progress"), "w", encoding="utf-8") as fp:
                    fp.write("%s %d cases, %d differ, at %s\n" % (family, n, differ, _clock.strftime("%H:%M:%S")))
    summary = ("%s cases %d A0 %d %s | agree %d differ %d | cases sha256 %s | second %s sha256 %s | module %s sha256 %s | started %s ended %s\n" % (
        family, n, A0_COUNTS[family], "EQUAL" if n == A0_COUNTS[family] else "NOT-EQUAL", n - differ, differ, hasher.hexdigest(),
        os.path.relpath(lat.second_path, REPO) if lat.second_path.startswith(REPO) else lat.second_path, lat.second_sha,
        os.path.relpath(lat.module_path, REPO), lat.module_sha, started, _clock.strftime("%H:%M:%S")))
    with open(os.path.join(out_dir, family + ".sum"), "w", encoding="utf-8") as fs:
        fs.write(summary)
    sys.stdout.write(summary)
    return n, differ


# ---------------------------------------------------------------------------------------------------------------------
# THE REPORT: CASES.txt and DIFFERENCES.txt in the evidence folder
# ---------------------------------------------------------------------------------------------------------------------

def _read_sum(run_dir, family):
    with open(os.path.join(run_dir, family + ".sum"), encoding="utf-8") as fh:
        line = fh.read().strip()
    m = re.match(r"(\S+) cases (\d+) A0 (\d+) (\S+) \| agree (\d+) differ (\d+) \| cases sha256 ([0-9a-f]{64})", line)
    return line, {"cases": int(m.group(2)), "a0": int(m.group(3)), "agree": int(m.group(5)), "differ": int(m.group(6)), "sha": m.group(7)}


def box_pair_root(lat):
    """The differing ordered box PAIRS (the root of every BOX world difference): [(i, j, second word, module word)]."""
    out = []
    for i in range(100):
        for j in range(100):
            sd, md = lat.second_box_word(i, j), lat.module_box_word(i, j)
            if sd != md:
                out.append((i, j, sd, md))
    return out


def _class_parts(ln):
    """(case text, {SD|A|UP|DOWN: (conflict answer, values)}) of one CLASS case line."""
    parts = [p.strip() for p in ln.split(" | ")]
    got = {}
    for p in parts[1:5]:
        label, rest = p.split(" ", 1)
        conf, vals = rest.split(" V ")
        got[label.replace("MOD-", "")] = (conf, vals)
    return parts[0], got


def compact_class(ln):
    case, got = _class_parts(ln)
    out = ["%s | SD %s V %s" % (case, got["SD"][0], got["SD"][1])]
    for w in ("A", "UP", "DOWN"):
        if got[w] == got["SD"]:
            out.append("%s =SD" % w)
        else:
            out.append("%s %s%s" % (w, got[w][0], "" if got[w][1] == got["SD"][1] else " V " + got[w][1]))
    return " | ".join(out)


def class_kinds(dl):
    """The CLASS differences counted by kind, by command over the differing lines."""
    n_a = n_a_skip = 0
    other = {"UP": 0, "DOWN": 0}
    both = only_up = only_down = 0
    verdict_differs = 0
    for ln in dl:
        _case, got = _class_parts(ln)
        sd = got["SD"][0]
        if got["A"] != got["SD"]:
            n_a += 1
            m_sd, m_a = re.search(r"o=(\S+) t=(\S+) h=(\S+)", sd), re.search(r"o=(\S+) t=(\S+) h=(\S+)", got["A"][0])
            if m_sd and m_a and m_sd.group(1) == m_a.group(1) != "-" and m_a.group(2) == m_a.group(3) == "-":
                n_a_skip += 1
        up_o, down_o = got["UP"][0].startswith("OTHER"), got["DOWN"][0].startswith("OTHER")
        other["UP"] += up_o
        other["DOWN"] += down_o
        both += up_o and down_o
        only_up += up_o and not down_o
        only_down += down_o and not up_o
        for w in ("A", "UP", "DOWN"):
            if not got[w][0].startswith("OTHER") and got[w][0].split()[0] != sd.split()[0]:
                verdict_differs += 1
    return ["KINDS, COUNTED BY COMMAND OVER THE LINES BELOW (the builder's reading of the module's code beside each, INFERRED from words.py):",
            "  (1) the stored runs (writing A) differ on %d cuts; on %d of them both sides refuse, name the same classes outside the range, and "
            "the module names no dot in two classes and no hole (words.py:484 'if not problems:' skips the count once a class is outside)" % (n_a, n_a_skip),
            "  (2) the owned writing is refused 'no two classes share the dot' on %d cuts in increasing order (UP) and %d in decreasing order "
            "(DOWN): %d in both orders, %d in UP only, %d in DOWN only (words.py:469-478: a run ending at the dot must start before it and a "
            "run starting there must stop after it, read on the runs as already moved by the entries before)" % (other["UP"], other["DOWN"], both, only_up, only_down),
            "  (3) a module writing whose verdict (PASS against REFUSED) differs from the second definition's, other than (2): %d" % verdict_differs]


def report(run1, run2, evidence, lat):
    cases_out = ["CASES — AWIG-RN1B. Every case of the bound was run by tools/foundation/run_lattice.py, twice (run 1 and run 2, from "
                 "scratch); each family's full case file is named by its sha256 and regenerates byte-equal by `python3 "
                 "tools/foundation/run_lattice.py --family <F> --out DIR`. Each case line: the case | SD the second definition's answer | "
                 "MOD the module's answer | AGREE or DIFFER. Written at %s." % _clock.strftime("%H:%M:%S"), ""]
    diff_out = ["DIFFERENCES — AWIG-RN1B. Every case where the module's answer differs from the second definition's, with both answers. "
                "NOTHING IS FIXED ON EITHER SIDE (plan stop (c)); the list goes to the board for archi after the pause. Written at %s." %
                _clock.strftime("%H:%M:%S"), ""]
    for fam in FAMILIES:
        l1, s1 = _read_sum(run1, fam)
        l2, s2 = _read_sum(run2, fam)
        cases_out.append("== FAMILY %s: cases run %d, A0 figure %d, %s; agree %d, differ %d" % (
            fam, s1["cases"], s1["a0"], "EQUAL" if s1["cases"] == s1["a0"] else "NOT-EQUAL", s1["agree"], s1["differ"]))
        cases_out.append("   run 1 cases sha256 %s ; run 2 cases sha256 %s ; %s" % (s1["sha"], s2["sha"], "BYTE-EQUAL" if s1["sha"] == s2["sha"] else "NOT-EQUAL"))
        cases_out.append("   run 1 summary: " + l1)
        every = SAMPLE_EVERY[fam]
        cases_out.append("   %s (line 1 and every %d-th line after it, and the last line):" % ("EVERY CASE LINE" if every == 1 else "A FIXED SAMPLE", every))
        with open(os.path.join(run1, fam + ".cases"), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        picked = [ln for k, ln in enumerate(lines) if k % every == 0]
        if (len(lines) - 1) % every:
            picked.append(lines[-1])
        cases_out.extend("   " + ln for ln in picked)
        cases_out.append("")
        with open(os.path.join(run1, fam + ".diff"), encoding="utf-8") as fh:
            dl = fh.read().splitlines()
        diff_out.append("== FAMILY %s: %d differing cases of %d" % (fam, len(dl), s1["cases"]))
        if fam == "BOX" and len(dl) > LIST_IN_FULL_UP_TO:
            root = box_pair_root(lat)
            onedot = lambda i: lat.boxes[i][0] == lat.boxes[i][1] or lat.boxes[i][2] == lat.boxes[i][3]
            exact_pairs = all(onedot(i) or onedot(j) for i, j, _s, _m in root) and len(root) == sum(
                1 for i in range(100) for j in range(100) if onedot(i) or onedot(j))
            worlds = [tuple(int(x) for x in ln.split()[1].split(".")) for ln in dl]
            pred = [w for w in box_worlds() if any(onedot(i) for i in w)]
            exact_worlds = worlds == pred
            agree_wide = [ln for ln in dl if not any(onedot(int(x)) for x in ln.split()[1].split("."))]
            diff_out.append("   THE ROOT, BY COMMAND: of the 10000 ordered box pairs, %d differ; every differing pair has a one-cell-wide box "
                            "and every pair with a one-cell-wide box differs: %s." % (len(root), "TRUE" if exact_pairs else "FALSE"))
            diff_out.append("   THE WORLDS, BY COMMAND: the %d differing worlds are exactly the worlds that hold a one-cell-wide box (%d of "
                            "them): %s; differing worlds of three wide boxes: %d." % (len(dl), len(pred), "TRUE" if exact_worlds else "FALSE",
                                                                                        len(agree_wide)))
            diff_out.append("   SO EVERY DIFFERING WORLD IS NAMED BY THAT PREDICATE, its answers being its pairs' answers below and its "
                            "nesting; every differing ordered pair is listed with both answers, then every differing world of three wide "
                            "boxes in full, then the first 60 differing worlds in full:")
            for i, j, sd, md in root:
                diff_out.append("   PAIR %d %d [%s %s] | SD %s | MOD %s" % (i, j, box_name(lat.boxes[i]), box_name(lat.boxes[j]), sd, md))
            diff_out.extend("   " + ln for ln in agree_wide)
            diff_out.extend("   " + ln for ln in dl[:60])
        elif fam == "CLASS":
            diff_out.extend("   " + ln for ln in class_kinds(dl))
            diff_out.append("   EVERY DIFFERING CUT, one per line: the second definition's answer in full, then each module writing as '=SD' "
                            "where it gives the same answer, else its answer (its values only where they differ):")
            diff_out.extend("   " + compact_class(ln) for ln in dl[:LIST_IN_FULL_UP_TO])
        elif len(dl) > LIST_IN_FULL_UP_TO:
            diff_out.append("   MORE THAN %d: the first %d in full, the count above is the whole:" % (LIST_IN_FULL_UP_TO, LIST_IN_FULL_UP_TO))
            diff_out.extend("   " + ln for ln in dl[:LIST_IN_FULL_UP_TO])
        else:
            diff_out.extend("   " + ln for ln in dl)
        diff_out.append("")
    with open(os.path.join(evidence, "CASES.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(cases_out) + "\n")
    with open(os.path.join(evidence, "DIFFERENCES.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(diff_out) + "\n")
    return 0


def main(argv):
    ap = argparse.ArgumentParser(prog="run_lattice.py")
    ap.add_argument("--family", choices=FAMILIES)
    ap.add_argument("--out")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--report", nargs=2, metavar=("RUN1", "RUN2"))
    ap.add_argument("--evidence")
    ap.add_argument("--second", default=SECOND_PATH)
    ap.add_argument("--module", default=MODULE_PATH)
    ap.add_argument("--plant", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 2
    if args.counts:
        bad = 0
        for fam in FAMILIES:
            n = count_family(fam)
            bad += n != A0_COUNTS[fam]
            print("%s cases %d A0 %d %s" % (fam, n, A0_COUNTS[fam], "EQUAL" if n == A0_COUNTS[fam] else "NOT-EQUAL"))
        return 2 if bad else 0
    second = os.path.abspath(args.second)
    sha = sha256_file(second)
    if sha != SECOND_SHA and not args.plant:
        print("REFUSED: %s is not the second definition hashed in SECOND-HASH.txt (%s, not %s); a plant says --plant" % (second, sha, SECOND_SHA))
        return 2
    if args.plant:
        print("PLANT: comparing against %s sha256 %s (the hashed second definition is %s)" % (second, sha, SECOND_SHA))
    lat = Lattice(second, os.path.abspath(args.module))
    if args.report:
        if not args.evidence:
            return 2
        return report(args.report[0], args.report[1], args.evidence, lat)
    if not (args.family and args.out):
        ap.print_usage()
        return 2
    n, differ = run_family(lat, args.family, args.out)
    if n != A0_COUNTS[args.family]:
        return 2
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
