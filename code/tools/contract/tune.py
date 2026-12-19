#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and regression tooling (a read-only comparer of two ordered lists of port accesses that a scratch
# recorder printed on the body's hypervisor: a tiny freestanding guest's, and the lab's stock Linux kernel's). NON-GOAL: no offensive
# capability of any kind. The instrument reads and never gates: its exit code reports a result and nothing calls it from a close, a
# sweep or a gate step. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP5 (design/74 parts P4 and P5 step 1) — THE TUNER: the player's recorded acts against the real kernel's, under declared masks.

  python3 tools/contract/tune.py --family timer|pci [--shape plain|controller] --player SERIAL... --target SERIAL... [--store DIR]
        Each player serial is compared with the first target serial under the masks; the targets must be EQUAL to one another under
        the same masks (the target is stable) or the comparison does not run. Prints EQUAL, or the FIRST DIVERGENCE with both sides
        cited: the act index, the PLAY act and the row it cites, the kernel recording's line.
  python3 tools/contract/tune.py --family timer|pci --targets SERIAL SERIAL...     only the stability check of A1
  python3 tools/contract/tune.py --family timer|pci --show SERIAL                  the collapsed act stream of one recording
  python3 tools/contract/tune.py --table [--runs FILE] [--store DIR]               every family: TUNED / NOT TUNED / no player, and the cap
  python3 tools/contract/tune.py --memory SERIAL [--store DIR]                     (C9-IP6a) the memory player's three conditions P-a, P-b, P-c
  python3 tools/contract/tune.py --irq SERIAL [--store DIR]                        (C9-IP6b) the interrupt player's three conditions P-a, P-b, P-c
                                                                                   on one player serial, each GREEN or RED with its reason

A RECORDED ACT is one `REC:` line (the scratch recorder's per-exit print): exit number, class, dir, size, port, value, verdict. THE
MASKS ARE CONSTANTS OF THIS FILE (F1) AND NOTHING EDITS THEM TO PASS (L19):
  - the exit number (a boot's absolute count) and the verdict are not compared (F1 keeps `seq class dir size port`: seq is the ORDER);
  - repeated identical IN accesses in a row are COLLAPSED to one run and the run LENGTH is masked (the calibration loop's polls vary
    40 to 123 a boot); the run's presence and its place in the order are compared;
  - OUT accesses are NEVER collapsed: each is one act, so a missing or extra write moves every later act and is the first divergence;
  - a value is compared ONLY for an OUT act whose PLAY event NAMES it (`named`: a row gives the value); every other value, and every
    value the box answered to an IN, is masked.
The tuner reads PLAY events through the store tool's own loader (store.current_play) and no other way.
"""
import argparse
import json
import os
import re
import sys

try:
    from . import store as S
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

# ── THE MASKS: constants, never edited to pass (L19) ───────────────────────────────────────────────────────────────────────
MASK_IN_RUN_LENGTH = True        # an IN run's length is a declared changeable field
MASK_OUT_RUN_LENGTH = False      # an OUT access is one act: counts are compared
MASK_VALUES_EXCEPT_NAMED = True  # a value is compared only where the PLAY act names it
COMPARED_FIELDS = ("class", "dir", "size", "port")
CAP = ("A player equal to the kernel's recording reproduces the recorded acts, not the kernel's behavior on every input: the masks hide "
       "run lengths and unnamed values, the recording is one kernel build in one lab, and a family the lab's kernel never exercises "
       "stays contract-grade until a real machine records it.")

REC = re.compile(r"^REC: x=(\d+) c=(PIT|PCI) d=(IN|OUT) s=([124]) p=0x([0-9a-f]{8}) v=0x([0-9a-f]{16}) k=(SERVED|REFUSED)$")


class Acc:
    """One recorded access: one REC line of one recording."""
    __slots__ = ("x", "cls", "dir", "size", "port", "val", "verdict", "line")

    def __init__(self, x, cls, d, size, port, val, verdict, line):
        self.x, self.cls, self.dir, self.size, self.port, self.val, self.verdict, self.line = x, cls, d, size, port, val, verdict, line


class Tok:
    """One act of the collapsed stream: an OUT access, or a run of identical IN accesses (count = the masked run length)."""
    __slots__ = ("kind", "cls", "size", "port", "val", "count", "first_line", "last_line", "x", "acts", "named")

    def __init__(self, kind, cls, size, port, val, first_line, x):
        self.kind, self.cls, self.size, self.port, self.val = kind, cls, size, port, val
        self.count, self.first_line, self.last_line, self.x = 1, first_line, first_line, x
        self.acts, self.named = [], False

    def key(self):
        return (self.cls, self.kind, self.size, self.port)

    def show(self):
        if self.kind == "OUT":
            return "%s OUT %d 0x%04x = 0x%x" % (self.cls, self.size, self.port, self.val if self.val is not None else 0)
        return "%s IN %d 0x%04x x%d" % (self.cls, self.size, self.port, self.count)


def class_of(port):
    if 0x40 <= port <= 0x43 or port == 0x61:
        return "PIT"
    if 0xCF8 <= port <= 0xCFF:
        return "PCI"
    return None


def in_ports(family, port):
    return any(lo <= port <= hi for lo, hi in S.FAMILY_PORTS[family])


def parse_rec(text):
    """Every REC line of one serial, in order. A line that begins `REC:` and does not parse is an error (never skipped silently)."""
    out = []
    for i, ln in enumerate(text.split("\n"), 1):
        if not ln.startswith("REC:"):
            continue
        m = REC.match(ln.rstrip("\r"))
        if not m:
            raise ValueError("line %d: a REC line that does not parse: %r" % (i, ln[:120]))
        out.append(Acc(int(m.group(1)), m.group(2), m.group(3), int(m.group(4)), int(m.group(5), 16), int(m.group(6), 16), m.group(7), i))
    return out


def read_rec(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return parse_rec(fh.read())


def family_accs(accs, family):
    return [a for a in accs if in_ports(family, a.port)]


def tokens(accs):
    """The collapsed act stream: an OUT is one token each; consecutive IN accesses of one (class, size, port) are one token whose
    count is the run length."""
    toks = []
    for a in accs:
        if a.dir == "IN":
            if toks and toks[-1].kind == "IN" and toks[-1].key() == (a.cls, "IN", a.size, a.port):
                toks[-1].count += 1
                toks[-1].last_line = a.line
                continue
            toks.append(Tok("IN", a.cls, a.size, a.port, None, a.line, a.x))
        else:
            toks.append(Tok("OUT", a.cls, a.size, a.port, a.val, a.line, a.x))
    return toks


def expected_tokens(play):
    """The collapsed stream a PLAY event promises, each token naming the act indexes it came from (and `named` for an OUT whose value
    a row names)."""
    toks = []
    for k, act in enumerate(play["acts"]):
        cls = class_of(act["port"])
        if act["op"] == "OUT":
            for _ in range(act["n"]):
                t = Tok("OUT", cls, act["size"], act["port"], act["value"], None, None)
                t.acts, t.named = [k], bool(act["named"])
                toks.append(t)
        else:
            if toks and toks[-1].kind == "IN" and toks[-1].key() == (cls, "IN", act["size"], act["port"]):
                toks[-1].acts.append(k)
                toks[-1].count += act["n"]
                continue
            t = Tok("IN", cls, act["size"], act["port"], None, None, None)
            t.acts, t.count = [k], act["n"]
            toks.append(t)
    return toks


def totals(toks):
    out = {}
    for t in toks:
        if t.kind == "OUT":
            out[t.cls] = out.get(t.cls, 0) + 1
    return out


def _act_cite(play, t):
    if not t.acts:
        return "no PLAY act"
    k = t.acts[0]
    return "PLAY act %d of %s, row %s" % (k, play["id"], play["acts"][k]["row"])


class Result:
    def __init__(self, equal, text, index=None):
        self.equal, self.text, self.index = equal, text, index


def compare_streams(a_toks, b_toks, exp=None, a_name="player", b_name="kernel", a_label="", b_label=""):
    """The FIRST divergence of two collapsed streams under the masks, or EQUAL. `exp` (the PLAY's expected tokens, aligned with the
    first stream) supplies which OUT values are named."""
    n = max(len(a_toks), len(b_toks))
    for i in range(n):
        a = a_toks[i] if i < len(a_toks) else None
        b = b_toks[i] if i < len(b_toks) else None
        if a is None or b is None:
            who = b_name if a is None else a_name
            t = b if a is None else a
            return Result(False, "DIVERGE at act %d: the %s stream ended after %d acts; the %s has more: %s (%s line %s)" % (
                i, a_name if a is None else b_name, i, who, t.show(), who, t.first_line), i)
        if a.key() != b.key():
            cite = _act_cite(exp[1], exp[0][i]) if exp and i < len(exp[0]) else "no PLAY"
            return Result(False, "DIVERGE at act %d: %s has [%s] (%s; %s line %s, exit x=%s) but %s has [%s] (%s line %s, exit x=%s)" % (
                i, a_name, a.show(), cite, a_name, a.first_line, a.x, b_name, b.show(), b_name, b.first_line, b.x), i)
        if MASK_VALUES_EXCEPT_NAMED and a.kind == "OUT" and exp and i < len(exp[0]) and exp[0][i].named and a.val != b.val:
            return Result(False, "DIVERGE at act %d: %s [%s] and %s [%s] differ in the NAMED value (%s; %s line %s, %s line %s)" % (
                i, a_name, a.show(), b_name, b.show(), _act_cite(exp[1], exp[0][i]), a_name, a.first_line, b_name, b.first_line), i)
    return Result(True, "EQUAL: %d acts, masks: exit numbers and verdicts, IN run lengths, unnamed values" % len(a_toks))


def player_ran_its_table(p_toks, exp_toks, play):
    """Before the player is compared with the kernel it is checked against its own PLAY: it must have done the acts it was given."""
    for i in range(max(len(p_toks), len(exp_toks))):
        p = p_toks[i] if i < len(p_toks) else None
        e = exp_toks[i] if i < len(exp_toks) else None
        if p is None or e is None or p.key() != e.key() or (p.kind == "OUT" and p.val != e.val):
            return Result(False, "PLAYER DID NOT RUN ITS TABLE at act %d: the recording has [%s] where %s promises [%s] (%s)" % (
                i, p.show() if p else "nothing", play["id"], e.show() if e else "nothing", _act_cite(play, e) if e else "-"), i)
    return Result(True, "the player ran its table: %d acts" % len(p_toks))


def stream_of(path, family):
    accs = family_accs(read_rec(path), family)
    return accs, tokens(accs)


def compare_files(family, play, player_path, target_path):
    """One player recording against one target recording: the table check, then the masked comparison. Returns (Result, details)."""
    p_accs, p_toks = stream_of(player_path, family)
    t_accs, t_toks = stream_of(target_path, family)
    exp = expected_tokens(play)
    own = player_ran_its_table(p_toks, exp, play)
    if not own.equal:
        return own
    r = compare_streams(p_toks, t_toks, (exp, play), "player", "kernel")
    if not r.equal:
        pt, kt = totals(p_toks), totals(t_toks)
        r.text += "\n    OUT writes by class: player %s, kernel %s" % (
            ", ".join("%s %d" % kv for kv in sorted(pt.items())) or "none", ", ".join("%s %d" % kv for kv in sorted(kt.items())) or "none")
    return r


def targets_stable(family, paths):
    """The targets agree with the first under the masks (no PLAY exists yet, so no value is named and every value is masked)."""
    base = stream_of(paths[0], family)[1]
    out = []
    for p in paths[1:]:
        r = compare_streams(base, stream_of(p, family)[1], None, "target 1", "target %d" % (paths.index(p) + 1))
        out.append((p, r))
    return out


# ── THE MEMORY PLAYER'S CONDITIONS (C9-IP6a, F2) ───────────────────────────────────────────────────────────────────────────
# A read of guest RAM does not exit, so the recorder's act stream cannot see these reads and there is NO recorded-act comparison for the
# family LX68-MEM (design/74 P4: the cap of its kind is acts, not time, and here not even acts). The conditions are serial lines the tiny
# guest prints itself (tests/fixtures/c9_p5_player/memplayer.c) and the box's own load and end lines. They are constants of this file.
#   P-a  every read of the act table (the addresses the ROWS name) completed and printed its value;
#   P-b  the memory map the guest read from its own boot parameters holds a usable range starting at the host-physical base the box
#        printed at load (BOX-LOAD base=, with its gpa-base= equal) and one usable range below 1 MiB;
#   P-c  the player reached its end line, and the box printed no `BOX: FAIL` and no EPT-violation stop.
MEM_BOX_LOAD = re.compile(r"^BOX-LOAD: ram=(\d+)MiB base=0x([0-9a-f]+)(?: gpa-base=0x([0-9a-f]+))?(?= )", re.M)
MEM_READ = re.compile(r"^GCON: MEMPLAYER-READ: i=(\d+) gpa=0x([0-9a-f]{16}) size=(\d+) value=0x([0-9a-f]{16})$", re.M)
MEM_E820 = re.compile(r"^GCON: MEMPLAYER-E820: i=(\d+) base=0x([0-9a-f]{16}) len=0x([0-9a-f]{16}) type=(\d+)$", re.M)
MEM_ONE_MIB = 0x100000


def memory_verdict(serial, acts):
    """The three conditions on one player serial: [(letter, ok, text)]. `acts` is the memory act table the player was built from
    (player.mem_acts: [{"row", "addr", "size"}]); the expected reads come from the ROWS, never from the serial."""
    text = serial.replace("\r", "")
    out = []
    reads = {int(m[0]): (int(m[1], 16), int(m[2]), int(m[3], 16)) for m in MEM_READ.findall(text)}
    miss = [(i, a) for i, a in enumerate(acts) if reads.get(i, (None, None, None))[:2] != (a["addr"], a["size"])]
    if miss:
        out.append(("P-a", False, "read(s) not completed or not printed: %s" % ", ".join("act %d gpa 0x%x (%s)" % (i, a["addr"], a["row"]) for i, a in miss)))
    elif not acts:
        out.append(("P-a", False, "the act table is empty"))
    else:
        out.append(("P-a", True, "%d reads completed: %s" % (len(acts), ", ".join("gpa 0x%x = 0x%x (%s)" % (reads[i][0], reads[i][2], a["row"]) for i, a in enumerate(acts)))))
    bl = MEM_BOX_LOAD.search(text)
    ents = [(int(m[1], 16), int(m[2], 16), int(m[3])) for m in MEM_E820.findall(text)]
    why = []
    if bl is None:
        why.append("no BOX-LOAD line")
    else:
        base = int(bl.group(2), 16)
        gpa = int(bl.group(3), 16) if bl.group(3) is not None else None
        usable = [(b, n) for b, n, t in ents if t == 1]
        if not ents:
            why.append("the player printed no map entries")
        if gpa is None:
            why.append("the BOX-LOAD line carries no gpa-base (the landed box tells no guest-physical base)")
        elif gpa != base:
            why.append("gpa-base 0x%x is not the base 0x%x" % (gpa, base))
        if ents and not any(b == base for b, _n in usable):
            why.append("no usable range starts at the base 0x%x (the usable ranges start at %s)" % (base, ", ".join("0x%x" % b for b, _n in usable) or "nothing"))
        if ents and not any(b < MEM_ONE_MIB for b, _n in usable):
            why.append("no usable range below 1 MiB")
    if why:
        out.append(("P-b", False, "; ".join(why)))
    else:
        out.append(("P-b", True, "BOX-LOAD base 0x%x gpa-base 0x%x; usable ranges %s" % (base, gpa, ", ".join("[0x%x+0x%x]" % (b, n) for b, n in usable))))
    bad = []
    if "MEMPLAYER-END" not in text:
        bad.append("no MEMPLAYER-END line")
    if "BOX: FAIL" in text:
        bad.append("the box printed BOX: FAIL")
    if "BOX: guest stopped (EPT violation)" in text:
        bad.append("the box stopped the guest on an EPT violation")
    out.append(("P-c", not bad, "; ".join(bad) if bad else "MEMPLAYER-END reached, no BOX: FAIL, no EPT-violation stop"))
    return out


# ── the interrupt player's conditions (C9-IP6b) ──────────────────────────────────────────────────────────────────────────

IRQ_REPORT = re.compile(r"^BOX-IRQ-DEV: line=(\d+) host-received=(\d+) injected=(\d+) handled=(\d+)$", re.M)
IRQ_ACTLINE = re.compile(r"^GCON: IRQPLAYER-ACT: i=(\d+) n=(\d+) line=(\d+) issued=(\d+) completions=(\d+) handler=(\d+) other=(\d+) stray=(\d+) stall=(\d+)$", re.M)
IRQ_BOXEND = re.compile(r"^BOX-END: exits=\d+ served=\d+ refused=(\d+)", re.M)


def irq_verdict(serial, acts):
    """The three conditions on one interrupt-player serial: [(letter, ok, text)]. `acts` is the interrupt act table the player was built from
    (player.irq_acts: [{"row", "n", "line"}]); the expected count and line come from the ROWS, never from the serial.
      P-a  the player's handler ran the stated number of times (and the controller completed that many commands, no stall)
      P-b  the box's report line `BOX-IRQ-DEV: line=L host-received=H injected=I handled=E` is there once, L is the rows' line, and H, I and E are
           EQUAL and NONZERO
      P-c  the player ends in its normal end line, the box prints no `BOX: FAIL`, no stop but its HLT, no undeclared access (refused=0) and no stop window"""
    text = serial.replace("\r", "")
    out = []
    lines = {int(m[0]): [int(x) for x in m[1:]] for m in IRQ_ACTLINE.findall(text)}
    bad = []
    for i, a in enumerate(acts):
        got = lines.get(i)
        if got is None:
            bad.append("act %d (%s): no IRQPLAYER-ACT line" % (i, a["row"]))
            continue
        n, line, issued, comp, handler, other, stray, stall = got
        if n != a["n"] or line != a["line"]:
            bad.append("act %d: the player ran n=%d line=%d, the rows state n=%d line=%d" % (i, n, line, a["n"], a["line"]))
        if handler != a["n"]:
            bad.append("act %d (%s): the handler ran %d times, the row states %d (completions %d, stall %d)" % (i, a["row"], handler, a["n"], comp, stall))
        elif comp != a["n"] or stall:
            bad.append("act %d (%s): completions %d, stall %d" % (i, a["row"], comp, stall))
    if not acts:
        bad.append("the act table is empty")
    out.append(("P-a", not bad, "; ".join(bad) if bad else "%d act(s): the handler ran %s time(s), as the rows state" % (len(acts), ", ".join(str(lines[i][4]) for i in range(len(acts))))))
    rep = IRQ_REPORT.findall(text)
    why = []
    if len(rep) != 1:
        why.append("%d BOX-IRQ-DEV lines (one is the report; a box that wires no line prints none)" % len(rep))
    else:
        line, h, inj, e = (int(x) for x in rep[0])
        if acts and line != acts[0]["line"]:
            why.append("the report is for line %d, the rows name line %d" % (line, acts[0]["line"]))
        if not (h == inj == e):
            why.append("host-received %d, injected %d, handled %d are not equal" % (h, inj, e))
        elif h == 0:
            why.append("host-received, injected and handled are all zero")
    if why:
        out.append(("P-b", False, "; ".join(why)))
    else:
        out.append(("P-b", True, "BOX-IRQ-DEV line=%d host-received=%d injected=%d handled=%d: equal and nonzero" % tuple(int(x) for x in rep[0])))
    bad = []
    if "IRQPLAYER-END" not in text:
        bad.append("no IRQPLAYER-END line")
    if "BOX: FAIL" in text:
        bad.append("the box printed BOX: FAIL")
    stops = re.findall(r"BOX: guest stopped \(([^)]*)\)", text)
    if stops != ["HLT"]:
        bad.append("the box's stop is %r, not the player's own HLT" % (stops,))
    m = IRQ_BOXEND.search(text)
    if m is None:
        bad.append("no BOX-END line")
    elif int(m.group(1)) != 0:
        bad.append("BOX-END refused=%s: an undeclared access" % m.group(1))
    if "no guest exit for" in text:
        bad.append("the stop window ended the guest")
    out.append(("P-c", not bad, "; ".join(bad) if bad else "IRQPLAYER-END reached, no BOX: FAIL, the one stop is HLT, refused=0, no stop window"))
    return out


# ── the family table ───────────────────────────────────────────────────────────────────────────────────────────────────────

def _sha(path):
    import hashlib
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def table(store, runs, repo=REPO):
    """The family table: each family of the store as TUNED, NOT TUNED or a named reason it has no player, recomputed from the raw
    recordings the runs file cites (each sha256-checked); the honest cap last. Returns the lines."""
    rows = {f["id"]: f for f in S.fold(store)}
    out = ["%-9s %-18s %-5s %s" % ("FAMILY", "STATUS", "ROUNDS", "DETAIL")]
    declared = runs.get("families", {})
    fams = []
    for _fn, _ln, ev in store.events:
        if ev.get("ev") == "PIN" and ev["family"] not in fams:
            fams.append(ev["family"])
    for fam in fams:
        spec = declared.get(fam)
        if spec is None or not any(S.current_play(store, fam, sh) for sh in spec.get("shapes", {})):
            n_plays = sum(1 for _f, _l, e in S.plays(store) if e.get("family") == fam)
            if n_plays:      # RE-MINT 2: TUNED is a property of BOOTS (the runs file), so a family WITH play events is never "no player"
                out.append("%-9s PLAY EVENTS %d, %s" % (fam, n_plays, "NO RUNS FILE GIVEN" if not runs else "NO RUNS LISTED FOR IT"))
                continue
            why = (spec or {}).get("reason", "no player built; rows exist (contract-grade only until a player and a recording exist)")
            if fam == "LX68-MEM":      # C9-IP6a: a player of another kind exists; it has no recorded-act comparison to be tuned by
                out.append("%-9s %-18s %-5s %s" % (fam, "MEMORY PLAYER", "-", "player.py --family mem; its conditions are P-a, P-b, P-c on a boot (tune.py --memory), "
                                                  "not a recorded-act comparison: a read of RAM does not exit, so no recorder sees it"))
                continue
            if fam == "LX68-DEVIRQ":    # C9-IP6b: a player of another kind exists; no recorded-act comparison tunes it
                out.append("%-9s %-18s %-5s %s" % (fam, "INTERRUPT PLAYER", "-", "player.py --family irq; its conditions are P-a, P-b, P-c on a boot (tune.py --irq), "
                                                  "not a recorded-act comparison: it sees the order and presence of the interrupt acts and the three equal counts, not their time"))
                continue
            out.append("%-9s %-18s %-5s %s" % (fam, "NO PLAYER YET", "-", why))
            continue
        problems, shape_lines, rounds_by = [], [], {}
        for shape, sp in sorted(spec["shapes"].items()):
            splay = S.current_play(store, fam, shape)
            rounds_by[shape] = len([e for _f, _l, e in S.plays(store) if e.get("family") == fam and e.get("shape") == shape])
            if splay is None:
                problems.append("%s: the store holds no PLAY for this shape" % shape)
                continue
            for k in ("players", "targets"):
                for rel, sha in zip(sp[k], sp[k + "_sha256"]):
                    p = os.path.join(repo, rel)
                    if not os.path.isfile(p) or _sha(p) != sha:
                        problems.append("%s %s: %s missing or its sha256 changed" % (shape, k, rel))
            if problems:
                break
            tp = [os.path.join(repo, r) for r in sp["targets"]]
            stab = targets_stable(fam, tp)
            if any(not r.equal for _p, r in stab):
                problems.append("%s: the target is not stable (%s)" % (shape, [r.text for _p, r in stab if not r.equal][0]))
                continue
            eq = 0
            for rel in sp["players"]:
                r = compare_files(fam, splay, os.path.join(repo, rel), tp[0])
                if r.equal:
                    eq += 1
                else:
                    problems.append("%s %s: %s" % (shape, rel, r.text.splitlines()[0]))
            shape_lines.append("%s: %d of %d player boots EQUAL to %d stable target boots" % (shape, eq, len(sp["players"]), len(tp)))
            if len(sp["players"]) < 3:
                problems.append("%s: fewer than three player boots" % shape)
        for shape, n in sorted(rounds_by.items()):
            if n > 6:
                problems.append("%s: %d rounds exceed the bound of six" % (shape, n))
        status = "TUNED" if not problems and spec["shapes"] else "NOT TUNED"
        out.append("%-9s %-18s %-5s %s" % (fam, status, "/".join("%s:%d" % kv for kv in sorted(rounds_by.items())) or "-",
                                           "; ".join(shape_lines) or "no comparison ran"))
        for pr in problems:
            out.append("          problem: " + pr)
        cited = {a["row"] for sh in spec["shapes"] for pl in [S.current_play(store, fam, sh)] if pl for a in pl["acts"]}
        unt = [r for r in sorted(r for r, f in rows.items() if f["family"] == fam and f["grade"] == "UNTESTED") if r not in cited]
        out.append("          CONTRACT-GRADE ONLY (rows UNTESTED and cited by no act; the probe list for a real machine): %s" % (", ".join(unt) or "none"))
    out.append("")
    out.append("THE CAP: " + CAP)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="C9-IP5: the tuner (the player's recorded acts against the real kernel's).")
    ap.add_argument("--family")
    ap.add_argument("--shape", default="plain", help="the kernel shape the PLAY is tuned to (plain or controller)")
    ap.add_argument("--player", nargs="+")
    ap.add_argument("--target", nargs="+")
    ap.add_argument("--targets", nargs="+")
    ap.add_argument("--show")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--runs")
    ap.add_argument("--memory", metavar="SERIAL", help="(C9-IP6a) the memory player's conditions P-a, P-b, P-c on one player serial")
    ap.add_argument("--irq", metavar="SERIAL", help="(C9-IP6b) the interrupt player's conditions P-a, P-b, P-c on one player serial")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    a = ap.parse_args(argv)
    fam = S.FAMILY_NAMES.get(a.family, a.family) if a.family else None
    try:
        if a.memory:
            try:
                from . import player as P
            except ImportError:
                import player as P
            with open(a.memory, encoding="utf-8", errors="replace") as fh:
                res = memory_verdict(fh.read(), P.mem_acts(a.store))
            for letter, ok, txt in res:
                print("%s %s: %s" % (letter, "GREEN" if ok else "RED", txt))
            return 0 if all(ok for _l, ok, _t in res) else 1
        if a.irq:
            try:
                from . import player as P
            except ImportError:
                import player as P
            with open(a.irq, encoding="utf-8", errors="replace") as fh:
                res = irq_verdict(fh.read(), P.irq_acts(a.store))
            for letter, ok, txt in res:
                print("%s %s: %s" % (letter, "GREEN" if ok else "RED", txt))
            return 0 if all(ok for _l, ok, _t in res) else 1
        if a.table:
            runs = {}
            if a.runs:
                with open(a.runs) as fh:
                    runs = json.load(fh)
            for ln in table(S.load(a.store), runs):
                print(ln)
            return 0
        if not fam or fam not in S.FAMILY_PORTS:
            ap.error("--family timer|pci is required")
        if a.show:
            accs, toks = stream_of(a.show, fam)
            print("%s: %d recorded accesses -> %d acts (IN runs collapsed)" % (a.show, len(accs), len(toks)))
            for i, t in enumerate(toks):
                print("  %3d  %-34s line %d%s" % (i, t.show(), t.first_line, "" if t.first_line == t.last_line else "-%d" % t.last_line))
            return 0
        if a.targets:
            bad = 0
            for p, r in targets_stable(fam, a.targets):
                print("TARGET %s vs %s: %s" % (a.targets[0], p, r.text))
                bad += 0 if r.equal else 1
            return 1 if bad else 0
        if a.player and a.target:
            for p, r in targets_stable(fam, a.target):
                if not r.equal:
                    print("THE TARGET IS NOT STABLE (%s vs %s): %s\nno comparison runs (stop condition b)" % (a.target[0], p, r.text))
                    return 1
            play = S.current_play(S.load(a.store), fam, a.shape)
            if play is None:
                print("the store %s holds no PLAY event for %s shape %s" % (a.store, fam, a.shape))
                return 2
            rc = 0
            for p in a.player:
                r = compare_files(fam, play, p, a.target[0])
                print("PLAYER %s vs KERNEL %s (play %s): %s" % (p, a.target[0], play["id"], r.text))
                rc = rc or (0 if r.equal else 1)
            return rc
        ap.print_help()
        return 2
    except (OSError, ValueError) as e:
        print("tune: cannot run: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main())
