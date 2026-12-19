#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (the comparison of the two deciders as a kept tool: the old gate's own recorded acts, each laid on the kept copy as the old gate wrote them, each asked
# of the new decider, the two answers put side by side; it reads the kept copy, the recorder's files and the round tables, and writes only the folder it is asked to write; no row is added by hand).
# NON-GOAL: no offensive capability.
# Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md
"""sw6e_comparison.py - THE COMPARISON OF THE TWO DECIDERS AS A KEPT TOOL (AWIG-SW6E PART II; archi :11778 (E) (O) (C), :11798, :11808, :11822; mtr's third text with its marked line [M1]).

    python3 -I tools/constitution/sw6e_comparison.py a0     --copy DIR --recorded DIR --out DIR      # the census of the creating operations and the kind classes
    python3 -I tools/constitution/sw6e_comparison.py first  --copy DIR --recorded DIR --out DIR [--only g003,g022]
    python3 -I tools/constitution/sw6e_comparison.py later  --copy DIR --recorded DIR --out DIR [--limit N]

--copy      the kept copy (a chain's out4: candidate-founding.lines and candidate-names.tsv); its sibling run/COMBINED-TABLE.txt is the round table the translator reads (--combined names another)
--recorded  the folder the recorder (sw6e_recorder.py) wrote: rec-*.tsv and pay-*.jsonl (payload stays there: CONST-SECRETS)
--work      scratch for the translator's own runs (default: <out>/../scratch-sw6e-work)
--h1, --ky1 (optional) the H1 world table and the KY1 table that the run kept; without them the tool makes both at first use by the table tool's own flags, at the ids that follow its own G1 (held_tables); no stored evidence table is read

WHAT IT DOES. For each first act of the old gate's own record (the act that came at the founding's own row count, 276, or at the booted base's, 292) and for each later class (the act of the class in its shortest whole world, the world's earlier acts laid first),
the old rows are translated (the round tables, then the lift), laid on the kept copy AS THE OLD GATE WROTE THEM (a creating act is ONE row, its object the new thing), and the act is asked of the new decider (tools/constitution/loop.py decide) at the next line.
  (E) a name that no row of the store has born is born by ONE function, birth_scaffold(): a CREATE-INFO row before the act's row, and a kind link into class:<kind> ONLY WHERE THE COPY HOLDS THAT CLASS (the kind of a founding operation's new thing is read from its
      definition's founding word, mints or mints_from). The scaffold is the lift's, not the record's: the part that makes a creating row bear its own object turns this one function. NO PLACEMENT is laid by the tool.
  (O) the old row's origin (observer, window, device) is written as DETAILS of the act's own result, never laid as a nesting link of the object (split_origin; check_no_origin_link refuses a lay that holds one).
  (C) a refused act is asked by its DRAFT on its own things: the object the thing its own inputs name by the operation's definition (object_param, object_derive), the target the thing its target input names where the definition names one, else the object
      (R14); never a class term. An operation that no founding declares is LISTED AS SAME IN KIND, not compared.
  PART III: the value of each prior-act axis that a rule in force names (require_prior, live_present, ON THE OBJECT) is READ from the act rows of the world below the act's line (tools/constitution/prior_act_reader.py, through scenarios.read_prior_axes), never stated here;
  a situation axis the act does not carry still WAITS FOR THE READER BY FORM, and a carried axis that reads 'fails' is a refusal.
  PART II-A, FOUR MENDINGS (archi :11881, :11885, :11888; mtr's marked line [M1]):
  (a) a birth by a FRAME CREATING OPERATION (an operation no founding declares, whose births the copy holds, CREATE-VIEW, CREATE-OP) is laid as the birth row and ONE kind link into the class that the kind links of the COPY's OWN births by that operation enter (frame_kind_class,
      read from the copy, never typed); none or several classes: LISTED, no link;
  (b) the draft of a code operation's act takes its object (and its target) as PART I's reader gives it (code_reg, from tools/constitution/code_registrations.py): where the pack's definition names no object;
  (c) where an input that the definition's object needs is empty or absent, the draft is the act WITH THAT COORDINATE MISSING (no name is written for it), asked so: the decider's own answer beside the old rule;
  (d) for an ALLOWED act the asked operation is the row's action word where that word is a thing of the operation line at the act's line; else the executed operation's name where that is one; else, as before, the row's word (asked_operation).
There is NO MODE that adds a row by hand. The answer classes: SAME (counted as BOTH ALLOW and BOTH REFUSE, the old rule and the new refusal's name side by side), DEPARTURE, HOLE, WAITS FOR THE READER BY FORM, NOT COMPARED (each with its step)."""
import sys, os, re, json, ast, gzip, glob, time, shutil, hashlib, collections, importlib

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HELD_FILE = os.path.join(REPO, "planning", "method", "AWIG-HELD-WORLD-COPY-govos-w4-rec-2026-09-10.jsonl")          # [SW6E-P5I] the chain's own in-repo inputs of the held world's two parts H1 and KY1 (the flags file's step 1a: the held world's copy and the observation stream); no stored table of either part is read
STREAM_FILE = os.path.join(REPO, "planning", "evidence", "C9-P5c0-THE-COPIER-WALK-SPIKE", "Q1-hash-acts.txt")
SIDE_FILE = os.path.join(REPO, "planning", "method", "AWIG-RULES-AS-REGIONS-v0.1-2026-11-06.tsv")
PACK_FILE = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
PROD, BOOT = "0ca9e5f56b5581d0", "7d58d4e823045f4f"          # the production founding's signature (276 rows) and the booted base's (292 rows): the recorder's
CLASSES = ("SAME", "DEPARTURE", "HOLE", "WAITS FOR THE READER, BY FORM", "NOT COMPARED")
NOT_LISTED_PAIR = "BOTH REFUSE, PAIR NOT LISTED"          # [SW6E-P0B R1] the same_kind of a both-REFUSE pair that no list names as one law: NOT COMPARED, grouped by its key in BOTH-REFUSE-PAIRS.tsv
# [SW6E-P0C] the 15 keys of the head of archi's file (planning/method/AWIG-THE-ACTS-THAT-BOTH-DECIDERS-REFUSE-JUDGED-BY-THE-OLD-SITE-AND-THE-NEW-CITE-2026-12-11.tsv, board :13373, :13374), copied by command.
# A KEY IS (the old gate's site, the new cite, the axis that the new refusal names; '-' where it names none), never the old rule's name. A listed key is SAME, BOTH REFUSE.
LISTED_PAIRS = (
    ("border.py:1003", "form:not-a-thing-of-the-axis", "object"),
    ("border.py:215", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:1916", "form:missing-coordinate", "object"),
    ("gate.py:2438", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:2530", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:2611", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:2633", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:2687", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:561", "form:missing-coordinate", "object"),
    ("gate.py:584", "L4", "-"),
    ("gate.py:726", "form:not-a-thing-of-the-axis", "object"),
    ("gate.py:782", "L4", "-"),
    ("gate.py:958", "L4", "-"),
    ("opdefs.py:3787", "form:not-a-thing-of-the-axis", "object"),
    ("opdefs.py:3853", "form:not-a-thing-of-the-axis", "object"),
)
NO_BIRTH_ACTOR = "an actor with no birth in the recording"          # [SW6E-P0B D1] the cause of a NOT COMPARED act whose named test actor the recording never births: listed, never given a class
MANY_KINDS = "the record holds more than one kind"          # [SW6E-P0B R2, variant B] two kind sets hold the same thing at the line: the ruling says one; listed, not compared
PLACEMENT_A = ("engine", "READ", "BLOCK", "CONSUME", "ATTEST-ENGINE", "HANDOVER-CUSTODY", "RECOVER-TO-CHECKPOINT", "gate-steps", "OBSERVE-PROCESS", "system-signer-ceremony", "wake-checklist", "genesis-pair")
REASON_A = "placement (A): a name the kernel declares and the founding never births"
PLACE = re.compile(r"^(observer|window|device):[A-Za-z0-9._-]+$")          # the old row's origin: where the report came from
HASH = re.compile(r"sha256:[0-9a-f]{16,}")
HEXHASH = re.compile(r"^[0-9a-f]{16,64}$")
NAMEQ = re.compile(r"'([^']*)'")
KIND_WORD = "NS"          # the copy's own word of a link into a kind class (96 rows into class:rule)
PLACE_WORD = "lies_in"          # [SW6E-PIV-C] the attribute word of a definition's place row (PART IV-B, board :12085): the law's word, named here as loop.py names the founding words; the INPUT that a place row names is never named in this file
DEFAULT_WORD = "field-default"          # the field word of the chain's row that gives an operation's input its default (tools/refound/lift.py DEFAULT_FIELD)
ACTOR_CLASS_INPUT, ACTOR_CLASS_PREFIX = "actor_class", "CAT."          # [SW6E-PVII-A] the input that an actor-making act names its class by, and the spelling of the class term on the actor line that the generator gives each category (rules_as_regions.py:1147); a class is laid only where the copy holds the term
CLASS_KEY = "_class"          # the private key that carries an actor-making act's class (a term of the actor line) on a row from its translation to its lay; lay() turns it into ONE kind link by birth_scaffold and no row leaves lay() with it
PLACE_KEY = "_place"          # the private key that carries an act's place (a name) on a row from its translation to its lay; lay() turns it into the object's one detail and no row leaves lay() with it
INPUTS_KEY = "_inputs"          # [SW6E-P5A] the private key that carries an allowed act's inputs [(name, field, value)] on its row from its translation to its lay; lay() turns them into restating rows, ONE detail a row, with the ids of the final table, and no row leaves lay() with it
INPUTS_LOG = []          # [SW6E-P5A] one entry for each input that lay() laid or listed on an earlier act's row: ("laid", operation, name) / ("listed", operation, name, why)
PLACE_LOG = []          # [SW6E-PIV-C] one entry for each place that lay() laid, listed or refused: ("laid", operation, place) / ("listed", operation, place, why) / ("collision", operation, place, why)
CFG = {}
S = {}          # the loaded state: the copy, the bases, the side file, the tables


def _load():
    """The modules of the translation and of the decider, imported once, on first use (the module imports nothing at start: the package's one-load test imports every file of the package)."""
    if "loaded" in S:
        return
    if REPO not in sys.path:
        sys.path.insert(0, REPO)
    g = globals()
    g["nf"] = importlib.import_module("tools.refound.new_founding")
    g["tg"], g["L"] = g["nf"].tg, g["nf"].L
    g["sc"] = importlib.import_module("tools.constitution.scenarios")
    g["loop"] = importlib.import_module("tools.constitution.loop")
    g["lf"] = importlib.import_module("tools.refound.line_form")
    g["rs"] = importlib.import_module("tools.constitution.rules_as_regions")
    g["bic"] = importlib.import_module("tools.constitution.born_in_candidate")          # AWIG-SW6E PART LT-F: the copy's own spelling rule (_spelled, prefix_kept), CALLED and never copied
    g["TIMES"] = [g["sc"].TIME] * 3
    S["loaded"] = 1


# ================================================================================================================ the recorder's files
def _lines(p):
    with open(p, encoding="utf-8") as fh:
        return fh.readlines()


def blocks(rec_path):
    out, cur = [], None
    for l in _lines(rec_path):
        f = l.rstrip("\n").split("\t")
        if f[0] == "P":
            cur = []
            out.append(cur)
        elif cur is not None:
            cur.append(f)
    return out


def pay_blocks(pay_path):
    out, cur = [], None
    for l in _lines(pay_path):
        d = json.loads(l)
        if "P" in d and "op" not in d:
            cur = []
            out.append(cur)
        elif cur is not None:
            cur.append(l)
    return out


def iter_blocks(recorded):
    """yield (module, block no, A rows, payload lines, W, W2) for each process block of each module the recorder wrote"""
    for rp in sorted(glob.glob(os.path.join(recorded, "rec-*.tsv"))):
        mod = os.path.basename(rp)[4:-4]
        pp = os.path.join(recorded, "pay-" + mod + ".jsonl")
        if not os.path.exists(pp):
            continue
        for bi, (rb, pb) in enumerate(zip(blocks(rp), pay_blocks(pp))):
            A = [r for r in rb if r[0] == "A"]
            assert len(A) == len(pb), (mod, bi, len(A), len(pb))
            yield mod, bi, A, pb, {r[1]: (int(r[2]), r[3]) for r in rb if r[0] == "W"}, {r[1]: (int(r[2]), r[3]) for r in rb if r[0] == "W2"}


def iter_first_acts(recorded):
    """yield (base, module, block no, A row, payload line): a depth-0 act of a world first seen at 276 rows with the production signature (base I), or at 292 rows with the booted signature (base II)"""
    for mod, bi, A, pb, W, W2 in iter_blocks(recorded):
        for a, pl in zip(A, pb):
            if a[1] != "0":
                continue
            world, count = a[7], int(a[8])
            if count == 276 and W.get(world) == (276, PROD):
                yield "I", mod, bi, a, pl
            elif count == 292 and W2.get(world, (0, ""))[1] == BOOT and W2[world][0] == 292:
                yield "II", mod, bi, a, pl


def class_key(a):
    return (a[3], a[4], a[6].rsplit("/", 1)[-1] if a[6] else "")


DROP = ("record_id", "seq", "occurrence_time", "record_time", "submission_time")


def canon(rows):
    return json.dumps([{k: v for k, v in r.items() if k not in DROP} for r in rows], sort_keys=True)


def group_first(recorded):
    """the first acts grouped by (base, op, actor, answer, rule, site, canonical old rows); the count rides; one representative payload line each (payload stays in scratch)"""
    G = collections.OrderedDict()
    for base, mod, bi, a, pl in iter_first_acts(recorded):
        d = json.loads(pl)
        site = a[6].rsplit("/", 1)[-1] if a[6] else ""
        k = (base, d["op"], d["actor"], a[4], a[5], site, canon(d["rows"]))
        g = G.get(k)
        if g is None:
            g = G[k] = {"base": base, "op": d["op"], "actor": d["actor"], "answer": a[4], "rule": a[5], "site": site, "count": 0, "rep": pl, "rep_mod": mod}
        g["count"] += 1
    out = []
    for i, (k, g) in enumerate(G.items()):
        g["gid"] = "g%03d" % i
        out.append(g)
    return out


def later_class_worlds(recorded):
    """for each class (operation, old answer, site) at depth 0 that no first act covers, THE SHORTEST WORLD of the class that has a whole chain (every row the record holds was appended by a recorded act, no payload cut): the eligible act of the class with the fewest rows at the act.
    ELIGIBLE: a world first seen at 276 rows with the production signature; its acts are the depth-0 acts of its block in file order; the base is the booted one (292) where the world is booted and the act's count is 292 or more. -> (classes with a world, classes with none [(key, has a gapped world)])"""
    allc, first = collections.Counter(), set()
    for base, mod, bi, a, pl in iter_first_acts(recorded):
        first.add(class_key(a))
    best, strict, order = {}, {}, 0
    for mod, bi, A, pb, W, W2 in iter_blocks(recorded):
        byw = collections.defaultdict(list)
        for a, pl in zip(A, pb):
            if a[1] == "0":
                byw[a[7]].append((a, pl))
        for w, lst in byw.items():
            for a, _ in lst:
                allc[class_key(a)] += 1
            if W.get(w) != (276, PROD):
                continue
            booted = W2.get(w) == (292, BOOT)
            ds = [json.loads(pl) for _, pl in lst]
            for start, kind in ((276, "I"), (292, "II")):
                if kind == "II" and not booted:
                    continue
                exp, whole, prior, pmeta = start, True, [], []
                for (a, _), d in zip(lst, ds):
                    c = int(a[8])
                    if c < start:
                        continue
                    if c != exp:
                        whole = False
                    k = class_key(a)
                    if k not in first and (kind == "II" or not (booted and c >= 292)):
                        if k not in strict or c < strict[k][0]:
                            strict[k] = (c, whole and ("rows" in d))
                        if whole and ("rows" in d):
                            if k not in best or c < best[k][0]:
                                order += 1
                                best[k] = (c, order, {"base": kind, "mod": mod, "bi": bi, "world": w, "count": c, "op": a[3], "answer": a[4], "rule": a[5], "site": k[2], "n_prior": len(prior), "earlier": list(prior), "earlier_meta": list(pmeta), "act": d})
                    if "rows" not in d:
                        whole = False
                    else:
                        prior.append(d["rows"])
                        pmeta.append({"op": a[3], "actor": d.get("actor"), "params": d.get("params"), "answer": a[4], "rule": a[5]})
                        exp = c + len(d["rows"])
    out, none = [], []
    for k in sorted(set(allc) - first):
        if k in best:
            r = best[k][2]
            r["class_acts"] = allc[k]
            out.append(r)
        else:
            none.append((k, k in strict))
    return out, none


# ================================================================================================================ the old rows -> the lifted rows
class _Unproxy(ast.NodeTransformer):
    def visit_Call(self, n):
        self.generic_visit(n)
        if isinstance(n.func, ast.Name) and n.func.id == "mappingproxy" and len(n.args) == 1:
            return n.args[0]
        raise ValueError("a call other than mappingproxy in a recorded repr")


def unrepr(s):
    if not isinstance(s, str):
        return s
    return ast.literal_eval(ast.fix_missing_locations(_Unproxy().visit(ast.parse(s, mode="eval"))))


def old_row(r):
    d = dict(r)
    for k in ("payload", "provenance", "origin"):
        d[k] = unrepr(d[k])
    return d


def jsonable(x):
    return json.loads(json.dumps(x, default=lambda o: list(o) if isinstance(o, (tuple, set)) else str(o)))


def _text(p):
    with open(p) as fh:
        return fh.read()


def held_tables():
    """-> (H1's world table file, KY1's table file) OF THIS RUN [SW6E-P5I; mtr's ruling (A), board :13622]. The chain's combined table holds neither part: its ranges stand free between G1 and V1 (H1) and between V1 and IW1 (KY1), and the driver
    makes the two tables on its own flags, reads them and removes them (heldrun, new_founding.py). They are made here the way the driver's held_world_table makes them in a round run: the table tool's own flags --h1 and --ky1 over the repository's pack,
    held world and observation stream (copies in the work folder: the tool refuses a pack under src/), the round constants on. The tool numbers each part from the last id of the G1 it computes, so a part that grows (G1 grew by 3 lines in part 5)
    moves them and no id of a stored file goes stale. CFG['h1'] and CFG['ky1'] (--h1 FILE, --ky1 FILE) name tables that a run kept: then nothing is made. The pack table is not passed to the driver's function: table_text() holds the one overlap check."""
    if CFG.get("h1") and CFG.get("ky1"):
        return CFG["h1"], CFG["ky1"]
    _load()
    d = os.path.join(CFG["work"], "own-held")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    ins = [os.path.join(d, n) for n in ("pack-copy.json", "held-copy.jsonl", "stream-copy.txt")]
    for src, dst in zip((PACK_FILE, HELD_FILE, STREAM_FILE), ins):
        shutil.copyfile(src, dst)
    a = nf.parse_args(["--pack", ins[0], "--held-world", ins[1], "--obs-stream", ins[2], "--out", os.path.join(d, "out"), "--skip-own-checks"])
    ctx = nf.Context(a)
    with nf.round_on(True):
        nf.held_world_table(ctx, a, d, "")
    CFG["h1"] = CFG.get("h1") or os.path.join(d, "heldrun", "H1", "WORLD-TABLE.txt")
    CFG["ky1"] = CFG.get("ky1") or os.path.join(d, "heldrun", "KY1", "TABLE.txt")
    return CFG["h1"], CFG["ky1"]


def table_text():
    t, h, k = (_text(p) for p in (CFG["combined"],) + held_tables())
    lines = [l for txt in (t, h, k) for l in txt.split("\n") if re.match(r"R\d+ ", l)]
    lines.sort(key=lambda l: int(re.match(r"R(\d+) ", l).group(1)))
    ids = [int(re.match(r"R(\d+) ", l).group(1)) for l in lines]
    assert len(ids) == len(set(ids)), "ids overlap"
    return "\n".join(lines) + "\n"


def part_ranges():
    cur, spans = None, {}
    for l in _text(CFG["combined"]).split("\n"):
        m = re.match(r"# AWIG-REFOUND-(\S+) ", l)
        if m:
            cur = m.group(1)
            continue
        m = re.match(r"R(\d+) ", l)
        if m and cur:
            n = int(m.group(1))
            if n >= 9000:
                continue
            lo, hi = spans.get(cur, (n, n))
            spans[cur] = (min(lo, n), max(hi, n))
    out = [(lo, hi, p) for p, (lo, hi) in spans.items()]
    for f, name in zip(held_tables(), ("H1", "KY1")):
        ids = [int(m.group(1)) for m in re.finditer(r"(?m)^R(\d+) ", _text(f)) if int(m.group(1)) < 9000]
        out.append((min(ids), max(ids), name))
    return sorted(out)


def is_hash(v):
    return isinstance(v, str) and (v.startswith("sha256:") or bool(HEXHASH.match(v)))


def strip_row(r):
    """the lift's row -> a plain row: payload dropped; the by-reference hash a detail carries (the payload's slot, not a name) stripped (pilot point 2)"""
    r = dict(r)
    r.pop("payload", None)
    for k, v in list(r.items()):
        if type(v).__name__ == "Detailed":
            r[k] = v.value if is_hash(v.extra) else lf.Detailed(v.value, v.extra)
    return r


def plain(v):
    return v.value if hasattr(v, "value") and hasattr(v, "extra") else v


SENTINEL = {"actor": "SYSTEM", "action": "zz-sentinel", "object": "zz-sentinel", "target": None, "rule_cited": None, "payload": {"zz": 1}, "refs": [], "origin": {}, "provenance": {}}


def _drop_none_slots(rows):
    out = []
    for r in rows:
        r = json.loads(json.dumps(r))
        p = r.get("payload")
        if isinstance(p, dict):
            r["payload"] = {k: v for k, v in p.items() if v is not None}
        out.append(r)
    return out


def translate(orows, tag):
    """old rows (store row form, jsonable) -> (lifted rows plain, the old index of each, log). The translator, then the lift; no N1 moves. A first try as the rows stand; if the translator or the lift refuses, a second with the null payload slots dropped, a third with an inert
    sentinel row after the rows (the translator refuses a pack whose input names no payload path); the variant used is logged."""
    if "tt" not in S:
        S["tt"], S["pr"] = table_text(), tuple(part_ranges())
    errs = []
    for variant, rows, sent in (("as-is", orows, False), ("null-slots-dropped", _drop_none_slots(orows), False), ("sentinel", orows, True), ("null-slots-dropped+sentinel", _drop_none_slots(orows), True)):
        tg_ = tag + variant[:3]
        wd = os.path.join(CFG["work"], "run-" + tg_)
        try:
            n = len(rows)
            rows_in = rows + [dict(SENTINEL)] if sent else rows
            wdoc = tg.h1_wrap(rows_in, "cmp-" + tg_)
            with nf.round_on(True), nf.switches(True):
                rep, trail, out = tg.h1_run(wdoc, S["tt"], wd, tg_)
            six = [L.to_six(r) for r in tg.all_rows(out)]
            with nf.round_on(True), nf.switches(True):
                origin = L.origins_from_trail(trail, len(six), [])
                lifted = L.lift_rows(six, origin, S["pr"], [L.to_six(r) for r in rows_in], "SW6E-CMP")
            assert len(lifted.rows) == len(origin), (len(lifted.rows), len(origin))
            keep = len(origin)
            if sent:
                keep = next(i for i, o in enumerate(origin) if o["old"] == n + 1)
            return [strip_row(r) for r in lifted.rows[:keep]], [o["old"] for o in origin[:keep]], {"variant": variant, "rows_in": n, "rows_out": keep}
        except Exception as e:
            errs.append("%s: %s %s" % (variant, type(e).__name__, str(e)[:100]))
        finally:
            shutil.rmtree(wd, ignore_errors=True)
    raise RuntimeError(" | ".join(errs))


# ================================================================================================================ (O) the origin: details, never a nesting link
def split_origin(rows):
    """-> (rows without the link rows that place a thing in an origin (observer:, window:, device:), the origins as {thing: [origin names]}): (O) archi :11778, the ledger T-A-014 and T-A-022: the origin is where the REPORT came from, a detail of the act's own row."""
    keep, origin = [], {}
    for r in rows:
        t = plain(r.get("target"))
        if plain(r.get("action")) == "CREATE-RELATIONSHIP" and isinstance(t, str) and PLACE.match(t):
            origin.setdefault(str(plain(r.get("object"))), []).append(t)
        else:
            keep.append(r)
    return keep, origin


def check_no_origin_link(rows):
    """raise when a row to be laid is a link that places a thing in an origin (the plant of A3: the origin laid as a nesting link)"""
    for r in rows:
        t = plain(r.get("target"))
        if plain(r.get("action")) == "CREATE-RELATIONSHIP" and isinstance(t, str) and PLACE.match(t):
            raise ValueError("the origin %r is laid as a link of %r: a detail of the act's row, never a nesting link" % (t, plain(r.get("object"))))


# ================================================================================================================ (P) the place of a founded thing: the object's one detail
class PlaceCollision(ValueError):
    """the object of a founding row already holds a detail: a second detail is never laid (archi :12059: a STOP to archi, the owner's law of 26 Oct)"""


def bare(op):
    """an operation's name without its kind prefix"""
    s = op if isinstance(op, str) else ""
    for p in lf.KIND_PREFIXES:
        if s.startswith(p):
            return s[len(p):]
    return s


def place_rows():
    """{operation: (the input word its place row names, the default of that input or None)}, READ FROM THE ROWS OF THE COPY (PART IV-B): a row of the act CREATE-OP whose object carries the detail <the place word's id>-<an input's id> is a place row; a row of the same act whose target is the
    field word of a default and whose detail is <the input's id>-<the default's id> gives the input its default. No operation and no input is named here; a copy that holds no place word has none."""
    if "places" in S:
        return S["places"]
    c = S["copy"]
    t = c.table
    out, dflt = {}, {}
    if PLACE_WORD in t.births and "CREATE-OP" in t.births:
        co = t.id_of("CREATE-OP")
        for ln in c.lines:
            if ln.split(" ", 2)[1] != co:
                continue
            row = lf.decode_line(ln, t)[0]
            o = row.get("object")
            if not (isinstance(o, lf.Detailed) and lf.JOIN in o.extra):
                continue
            a, b = o.extra.split(lf.JOIN, 1)
            try:
                wa, wb = t.names[lf.parse_id(a)], t.names[lf.parse_id(b)]
            except (KeyError, ValueError, IndexError, TypeError):
                continue
            if wa == PLACE_WORD:
                out[bare(o.value)] = wb
            elif plain(row.get("target")) == DEFAULT_WORD:
                dflt[(bare(o.value), wa)] = wb
    S["places"] = dict((op, (w, dflt.get((op, w)))) for op, w in out.items())
    return S["places"]


def mother_space():
    """[PL-1] the mother space: read from the founding pack's records by the lift's own function (authority.py mother_space's reading), once; never typed."""
    if "mother" not in S:
        _load()
        S["mother"] = L.mother_space(L._read_rows(PACK_FILE))
    return S["mother"]


def place_of(op, params):
    """-> (the place of the act, why not): the place of an act of an operation that has a place row, by THE ONE READING of the lift (tools/refound/lift.py place_reading, archi's [A1] of board :12779; PART PL-1): the value of the input that the operation's place row names, from the act's params; the definition's default where the act gives none; THE MOTHER SPACE where it gives
    neither (an act that names no place lies in the mother space: the old law's fold, authority.py space_of). None only for an operation that has no place row. A value that is not one name is no place: listed with its reason. No reading of a place stands in this file but that call."""
    _load()
    row = place_rows().get(bare(op))
    if row is None:
        return None, ""
    given = (params or {}).get(row[0])
    if not (given is None or given == "" or isinstance(given, str)):
        return None, "the input %r holds %s, not one name" % (row[0], type(given).__name__)
    return L.place_reading(row, params, None, mother_space()), ""


def with_place(row, op, params, note=True):
    """the translated row of an act, carrying the act's place (PLACE_KEY) when the row is the founding row of the operation `op` (its action is the operation's own word) and the act names a place. Where the translation writes the act as a row of ANOTHER word (GRANT's grant is a rule's
    draft row, 'draft-rule'), no row of the operation's own word is laid, no detail is laid, and the place is LISTED with that word (note: the entry is made only for an act that is laid)."""
    if plain(row.get("action")) != op:
        if note and place_of(op, params)[0] is not None:
            PLACE_LOG.append(("listed", op, place_of(op, params)[0], "the act is laid as a row of the word %r, no row of its own word" % plain(row.get("action"))))
        return row
    v, why = place_of(op, params)
    if v is None:
        if why:
            PLACE_LOG.append(("listed", op, "", why))
        return row
    return dict(row, **{PLACE_KEY: v})


def lay_place(table, r, note=True):
    """the row as lay() writes it: the place that the row carries (PLACE_KEY) becomes the ONE detail of its object, <the place word's id>-<the place's id>; no row leaves with the key. A place that the table does not hold is LISTED and the row is laid with none;
    an object that already holds a detail is a collision and raises (never a second detail). [SW6E-PIV-D] note=False: the call that lays the detail on the row the decider is ASKED (the same function, the same detail; its entries are not counted a second time in PLACE_LOG)."""
    if PLACE_KEY not in r:
        return r
    v = r[PLACE_KEY]
    r = dict((k, x) for k, x in r.items() if k != PLACE_KEY)
    op = plain(r.get("action"))
    if not isinstance(r.get("object"), str):
        if note:
            PLACE_LOG.append(("collision", op, v, "the object already holds a detail or is no name"))
        raise PlaceCollision("the object of the founding row of %s holds a detail already: a second detail is never laid" % op)
    try:
        wid = table.id_of(PLACE_WORD)
        vid = table.id_of(table.names[table.resolve("object", v)])
    except (lf.LineFormRefused, KeyError, ValueError, IndexError) as e:
        if note:
            PLACE_LOG.append(("listed", op, v, "the place is no thing of the table (%s)" % type(e).__name__))
        return r
    if note:
        PLACE_LOG.append(("laid", op, v))
    return dict(r, object=lf.Detailed(r["object"], "%s%s%s" % (wid, lf.JOIN, vid)))


def place_report(n0):
    """({operation: rows laid with a place}, [listed or refused entries]) of the PLACE_LOG entries from n0 on"""
    laid, other = collections.Counter(), []
    for e in PLACE_LOG[n0:]:
        if e[0] == "laid":
            laid[e[1]] += 1
        else:
            other.append(" ".join(str(x) for x in e))
    return dict(laid), other


def attach_places(lrows, olds, acts, act=None):
    """the translated rows of a later class with the place of each act carried on its founding row: `acts` = [(rows of the act as recorded, its operation, its params)] in order; the first row of each act is the translated row whose old index is the act's first (the act row, as process_first reads it).
    `act` = (operation, params) of the act asked after them (its row is laid by no one, but is carried the same way). `acts` holds only acts that were allowed: a refused act's row is no founding row."""
    out, s = list(lrows), 1
    for rows, op, params, ok in acts + ([] if act is None else [(None, act[0], act[1], False)]):
        i = next((i for i, o in enumerate(olds) if o == s), None)
        if i is not None and (ok or rows is None):
            out[i] = with_place(out[i], op, params, note=bool(ok))
        s += len(rows) if rows is not None else 0
    return out


def actor_class_of(record, op, params, at=None):
    """[SW6E-PVII-A] (archi :11911 (c)) the class term that an actor-making act (the decider's own list: loop.BIRTH_LINES) names by its input: the term of the actor line that holds the input's value, where the record holds it at the line; None where the act names none or the record holds no such term.
    A reader, never a writer of a row."""
    if loop.BIRTH_LINES.get(bare(op)) != "actor":
        return None
    v = (params or {}).get(ACTOR_CLASS_INPUT)
    if not isinstance(v, str) or not v:
        return None
    cls = ACTOR_CLASS_PREFIX + v
    return cls if record.term_set("actor", cls, at) is not None else None


def attach_classes(lrows, olds, acts, record, at=None):
    """the translated rows of a later class with the class of each actor-making act carried on its birth row (CLASS_KEY): `acts` = [(rows of the act as recorded, its operation, its params, allowed)] in order. Only an allowed act's row is a birth row."""
    out, s = list(lrows), 1
    for rows, op, params, ok in acts:
        i = next((i for i, o in enumerate(olds) if o == s), None)
        cls = actor_class_of(record, op, params, at) if ok else None
        if i is not None and cls is not None and plain(out[i].get("action")) == op:
            out[i] = dict(out[i], **{CLASS_KEY: cls})
        s += len(rows)
    return out


def input_list(op, params, payload=None):
    """[SW6E-P5A] the inputs of an allowed act as the detail rows will carry them: [(name, field, value)] for each declared name (the record's declare-input rows, the pack's params first) that the call carries, or that the old row's payload carries for a defaulted name, whose landing is a detail (lift.input_field)."""
    land, pack = landings(), (S["defs"].get(op) or {}).get("params") or {}
    P, PL, out = (params if isinstance(params, dict) else {}), (payload if isinstance(payload, dict) else {}), []
    for k in list(pack) + [k for k in (land.get(op) or {}) if k not in pack]:
        if k in P:
            v = P[k]
        elif k not in pack and PL.get(k) is not None:
            v = PL[k]
        else:
            continue
        field = L.input_field(land.get(op, {}).get(k) or [])
        if field is not None:
            out.append((k, field, v))
    return out


def attach_inputs(lrows, olds, acts):
    """[SW6E-P5A] the translated rows of a later class with the inputs of each allowed act carried on its row (INPUTS_KEY): `acts` = [(rows of the act as recorded, its operation, its params, allowed, the old row's payload)] in order. lay() lays each as the one detail of a restating row: an act's inputs are rows."""
    out, s = list(lrows), 1
    for rows, op, params, ok, payload in acts:
        i = next((i for i, o in enumerate(olds) if o == s), None)
        ins = input_list(op, params, payload) if ok else []
        if i is not None and ins and plain(out[i].get("action")) == op:
            out[i] = dict(out[i], **{INPUTS_KEY: ins})
        s += len(rows)
    return out


def lay_input_rows(table, r, inputs, at):
    """[SW6E-P5A] the restating rows of an act row `r` (laid at the line `at`, the line of the first of them): one for each input, the one detail of its field, by lift.input_detail_text (the chain's one fold) over `table`.
    -> (rows, notes, laid): the rows, [("laid", name) / ("listed", name, why)], and the inputs [(name, field, value)] that the rows lay. lay() asks it twice over the same names: first over the table of the names that the lay gives its things, to count the rows that a later row's line must make room for, then over the final table to write them; the two must lay the same inputs."""
    rows, notes, laid = [], [], []
    for k, field, v in inputs:
        line = at + len(rows)
        born = lambda n, line=line: (lambda c: len(c) == 1 and table.births[c[0]] < line)(table._candidates(n)) if isinstance(n, str) else False
        if not born(k):
            notes.append(("listed", k, "the input's name has no one birth row before the line"))
            continue
        text, why = L.input_detail_text(k, v, lambda n, born=born: n if born(n) else None, table)
        if why:
            notes.append(("listed", k, why))
            continue
        base = dict(r, object=plain(r["object"]))
        if field == "target" and base.get("target") is None:
            notes.append(("listed", k, "the act has no target to carry a detail"))
            continue
        base[field] = lf.Detailed(plain(base[field]), text)
        rows.append(base)
        notes.append(("laid", k))
        laid.append((k, field, v))
    return rows, notes, laid


# ================================================================================================================ (E) the birth scaffold, and the lay
def scaffold_act(table):
    return next(n for n in ("CREATE-INFO", "CREATE-OP", sc.CREATE) if n in table.births)


def birth_scaffold(maker, act0, names, kind_links=(), founding=None):
    """THE BIRTH SCAFFOLD (archi :11808; mtr's third text A2 (E)): THE ONE FUNCTION of this tool that writes a birth row. A name that no row of the store has born is born by ONE CREATE-INFO row before the act's row (the lift's scaffold, scenarios.py:673); a kind link
    (CREATE-RELATIONSHIP, the thing to its kind class, the copy's word NS) is written only for a (thing, class) pair the caller names, and the caller names a pair only where the copy holds the class. No placement. PART IV turns this function so that a creating row bears its own object: `founding` = (the act's operation word, its object) when the record's own definition rows mark the operation as founding (loop.Record.is_founding_word):
    that object is born by the act's own row (the row's action is the operation, no CREATE-INFO scaffold row for it), and the decider reads that row as the thing's birth (loop.Record.own_links, own_founded)."""
    rows = [{"actor": maker, "action": founding[0], "object": founding[1]}] if founding is not None and founding[1] in names else []          # the founding operation's own row bears its object
    rows += [{"actor": maker, "action": act0, "object": n} for n in names if founding is None or n != founding[1]]
    rows += [{"actor": maker, "action": "CREATE-RELATIONSHIP", "object": t, "target": lf.Detailed(k, KIND_WORD)} for t, k in kind_links]
    return rows


def is_birth_row(r, record=None):
    """a row that is the birth of its object: the CREATE- spelling (the reading that stood before PART IV), AND, where the record is given, a founding row READ AS THE DECIDER READS IT: loop.Record.own_founded, the one reading (SW6E-PIV remainder, mtr :12040 (4)): an operation whose definition
    in the record holds a founding word (mints or mints_from), and an object that no row of the record has born. This function holds no list and no second rule of its own."""
    a = r.get("action")
    if isinstance(a, str) and a.startswith("CREATE-") and a != "CREATE-RELATIONSHIP" and isinstance(r.get("object"), str):
        return True
    return record is not None and bool(record.own_founded([r]))


def new_names(table, rows):
    new = []
    for r in rows:
        wanted = [n for _, n in lf.row_names(r)]
        for col in ("action", "object", "target"):
            v = r.get(col)
            if isinstance(v, lf.Detailed):
                wanted.append(v.extra)
        for n in wanted:
            if isinstance(n, str) and n not in table.births and n not in new:
                new.append(n)
    return new


def to_lf(v):
    """a field of a lifted row in this module's wrappers: the lift has its own Not, Detailed and Kind classes; the lift's PD (the by-reference link) is its value"""
    n = type(v).__name__
    if v is None or isinstance(v, str):
        return v
    if isinstance(v, (list, tuple)):
        return [to_lf(x) for x in v]
    if n == "Not":
        return lf.Not(to_lf(v.value))
    if n == "PD":
        return to_lf(v.value)
    if n == "Detailed":
        return lf.Detailed(to_lf(v.value), v.extra)
    if n == "Kind":
        return lf.Kind(v.extra, to_lf(v.value))
    return v


def rename(v, m):
    if v is None:
        return None
    if isinstance(v, str):
        return m.get(v, v)
    if isinstance(v, list):
        return [rename(x, m) for x in v]
    if isinstance(v, lf.Not):
        return lf.Not(rename(v.value, m))
    if isinstance(v, lf.Detailed):
        return lf.Detailed(rename(v.value, m), v.extra)
    if isinstance(v, lf.Kind):
        return lf.Kind(rename(v.extra, m), rename(v.value, m))
    return v


def fix_rows(table, rows):
    """the rows in the copy's own naming: the lift's wrappers rebuilt as the form's own; a thing born with a kind prefix written by the copy's rule (without the prefix where no other birth holds the name; where the plain name is held, a use after the birth row
    names the new thing by its prefixed spelling) -> (rows, the renames {old: new})"""
    rows = [dict((k, to_lf(v)) if k in lf.COLUMNS else (k, v) for k, v in r.items() if k != "_second") for r in rows]
    births = [(i, r["object"]) for i, r in enumerate(rows) if is_birth_row(r)]
    held = set(table.births) | set(n for _, n in births)
    m, late = {}, {}
    for i, n in births:
        if n in m or n in [x[0] for x in late.values()]:
            continue
        for p in lf.KIND_PREFIXES:
            if n.startswith(p):
                key = n[len(p):]
                if key and key not in held and key not in m.values():
                    m[n] = key
                elif key in table.births:
                    late[key] = (n, i)
                break
    if m or late:
        out = []
        for i, r in enumerate(rows):
            mm = dict(m)
            for key, (n, bi) in late.items():
                if i > bi:
                    mm[key] = n
            out.append(dict((k, rename(v, mm)) if k in lf.COLUMNS or k == PLACE_KEY else (k, v) for k, v in r.items()))
        rows = out
    mp = dict(m)
    for key, (n, bi) in late.items():
        mp[key] = n
    return rows, mp


def lay(lines, table, maker, rows, kind_links=(), skip=False, build=True, record=None):
    """lay `rows` (the old acts' rows as the old gate wrote them) after `lines`: a name the table does not hold and that no row of `rows` births itself is born by birth_scaffold; a name a row births gets the id of that row's own line; ids from the table SUPPLEMENTED.
    -> (Record or None, lines, table, the names the scaffold bore, first line of the rows, [(index, name) of the rows that cannot be written], the renames). skip=True lays the rows that can be written and lists the others."""
    check_no_origin_link(rows)
    rows, mp = fix_rows(table, rows)
    rec0 = record if record is not None else loop.Record(list(lines), table, axis_ids=True)          # the record the rows are laid after: its definition rows say which operations found a thing (the decider's reading; `record` spares the build)
    wanted = new_names(table, rows)
    by_row = sc.founded_by_row(rec0, rows, wanted)          # NOTE[SW6E-PIV remainder] {name: index of the founding row that births it}: the scenario tool's one function (scenarios.Copy.lay reads the same), no second rule here
    def births_here(i, r):
        return is_birth_row(r) or (is_birth_row(r, rec0) and by_row.get(r["object"]) == i)
    self_born = set(r["object"] for i, r in enumerate(rows) if births_here(i, r))
    new = [n for n in wanted if n not in self_born]
    mapped = lambda ins: [(k, f, mp.get(v, v) if isinstance(v, str) else v) for k, f, v in ins]
    for r in rows:          # [SW6E-P5C] R22: the words that the acts' inputs carry and that no birth row holds are born as labels, after the other births and before the first row that uses them (lift.free_words, the one function)
        for w in (L.free_words(table, mapped(r[INPUTS_KEY])) if r.get(INPUTS_KEY) else ()):
            if w not in new and w not in self_born and w not in wanted:
                new.append(w)
    kind_links = list(kind_links) + [x for x in row_kind_links(rows, new, rec0) if x[0] not in [t for t, _ in kind_links]]          # [SW6E-KL-1] every thing that an earlier act names is born with its kind, read from the act's operation's definition
    first = len(lines) + 1
    scaf_n = len(new) + len([1 for t, k in kind_links if t in new])
    row_first = first + scaf_n
    ids = dict((n, first + k) for k, n in enumerate(new))
    laid_inputs = {}          # [SW6E-P5A] {row index: the inputs that its restating rows lay}: decided over the table of a first numbering (the restating rows are none), the lines after them numbered with room for them
    for rnd in (0, 1):
        ids = dict((n, first + k) for k, n in enumerate(new))
        extra = 0          # [SW6E-PVII-A] the kind links laid after the rows that carry a class (CLASS_KEY) shift the lines of the rows after them; [SW6E-P5A] so do the restating rows of an act's inputs
        for i, r in enumerate(rows):
            if births_here(i, r) and r["object"] not in table.births and r["object"] not in ids:
                ids[r["object"]] = row_first + i + extra
            if r.get(CLASS_KEY) is not None and isinstance(r.get("object"), str):
                extra += 1
            if r.get(INPUTS_KEY):
                if rnd == 0:
                    laid_inputs[i] = lay_input_rows(table.supplemented(ids), dict((k, v) for k, v in r.items() if k not in (CLASS_KEY, INPUTS_KEY)), mapped(r[INPUTS_KEY]), row_first + i + extra + 1)[2]          # the first restating row stands on the line after the row (and its kind link)
                extra += len(laid_inputs[i])
    table2 = table.supplemented(ids)
    scaf = birth_scaffold(maker, scaffold_act(table2), new, [(t, k) for t, k in kind_links if t in new])
    out = list(lines) + [lf.encode_row(r, table2, TIMES) for r in scaf]
    skipped = []
    for i, r in enumerate(rows):
        cls, ins = r.get(CLASS_KEY), r.get(INPUTS_KEY)
        r = lay_place(table2, dict((k, v) for k, v in r.items() if k not in (CLASS_KEY, INPUTS_KEY)))          # [SW6E-PIV-C] a founding row is laid with the act's place as its object's one detail (the ids come from the final table)
        try:
            out.append(lf.encode_row(r, table2, TIMES))
            if cls is not None and isinstance(r.get("object"), (str, lf.Detailed)):          # [SW6E-PVII-A] the actor that the row births is a member of the class its act names: the birth row and ONE kind link, laid by the one function (never a member row)
                out += [lf.encode_row(x, table2, TIMES) for x in birth_scaffold(maker, scaffold_act(table2), [], [(r["object"].value if isinstance(r["object"], lf.Detailed) else r["object"], cls)])]
            if ins:          # [SW6E-P5A] the act's inputs: ONE detail a restating row, after the row and its kind link, the ids of the final table
                irows, notes, _laid = lay_input_rows(table2, r, mapped(ins), len(out) + 1)
                INPUTS_LOG.extend((n[0], plain(r["action"])) + n[1:] for n in notes)
                if len(irows) != len(laid_inputs[i]):
                    raise ValueError("the lay of the inputs of %s differs from its prediction: %d laid, %d predicted" % (plain(r["action"]), len(irows), len(laid_inputs[i])))
                out += [lf.encode_row(x, table2, TIMES) for x in irows]
        except lf.LineFormRefused as e:
            if not skip:
                raise
            skipped.append((i, e.name))
    rec = loop.Record(out, table2, axis_ids=True) if build else None
    if rec is not None:
        rec.laid_from = first          # [SW6E-PV-G] the rows laid from this line on are acts' births: a thing that one births and no row places lies in the root (loop.Record.steps), and a class that lists a world holds it (loop.Record.holds_by_world)
    return rec, out, table2, new, row_first, skipped, mp


# ================================================================================================================ the kept copy, the bases, the side file, the definitions
def copy_state(boot=True):
    """the kept copy, its base I (the founding's 276 rows) and, with boot, base II (the 16 boot rows translated and laid after it: it needs the round tables), the side file and the definitions"""
    if "copy" in S:
        return
    _load()
    t0 = time.time()
    c = sc.Copy(CFG["copy"])
    S["copy"] = c
    S["BASE"] = {"I": {"record": c.base, "lines": list(c.lines), "table": c.table, "at": len(c.lines) + 1}}
    if boot:
        S["BASE"]["II"] = boot_base()
    S["things"], S["classes"], S["members"], S["scopes"] = load_side()
    S["defs"] = definitions()
    S["founding"] = founding_kinds()
    S["time_copy"] = round(time.time() - t0)


def boot_rows():
    """the 16 boot rows (rows 277 to 292 of the old part's boot over a scratch folder), read from CFG['bootrows'], the KEPT file (--bootrows): the old part that made them left the tree
    (AWIG-SW6E PART 6 sitting 2, mtr :13754 (b) (3)), so a run with no kept file REFUSES by name and makes nothing"""
    p = CFG.get("bootrows")
    if p and os.path.exists(p):
        with open(p) as fh:
            return json.load(fh)
    raise RuntimeError("REFUSED: the comparison needs the KEPT bootrows file (--bootrows FILE: the 16 boot rows, rows 277 to 292 of the old part's boot, kept when the old part left the tree); %s"
                       % ("none is named" if not p else "the named file is not there: " + str(p)))


def boot_base():
    c = S["copy"]
    raw = boot_rows()
    assert len(raw) == 16
    orows = [jsonable(old_row({k: (v if isinstance(v, str) or k not in ("payload", "provenance", "origin") else repr(v)) for k, v in r.items()})) for r in raw]
    lrows, olds, log = translate(orows, "boot")
    lrows, _origin = split_origin(lrows)
    rec, lines, table, births, first, skipped, mp = lay(c.lines, c.table, c.maker, lrows, record=c.base)
    return {"record": rec, "lines": lines, "table": table, "at": len(lines) + 1, "rows_in": len(orows), "rows_out": len(lrows), "births": len(births)}


def load_side():
    things, classes, members, scopes = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(list))
    for ln in _lines(SIDE_FILE):
        if ln.startswith("#") or ln.startswith("kind\t"):
            continue
        c = ln.rstrip("\n").split("\t")
        if c[0] == "thing":
            things[c[2]].add(c[1])
        elif c[0] == "class":
            classes[c[2]].add(c[1])
            things[c[2]].add(c[1])
        elif c[0] == "member":
            members[(c[2], c[1])].append(c[3])
        elif c[0] == "scope":
            scopes[c[1]][c[2]].append(c[3])
    return things, classes, members, scopes


def definitions():
    """{operation: definition} as the generator states it: the founding pack's definitions, the operations side file's, and the body's own operations as the code registers them (rules_as_regions.Pack: PART I)"""
    _load()
    return dict((o.name, o.defn) for o in rs.Pack().ops)


def founding_kinds():
    """{operation: (kind of its new thing, founding word)} for each operation whose definition holds `mints` or `mints_from` (the law's own word for 'this act founds a thing': archi :11822 (9)); the kind is the generator's own reading of the definition (Op.obj_kind).
    An operation with a name template (object_derive) and no founding word is not here: LISTED APART by a0."""
    _load()
    out = {}
    for n, d in S.get("defs", definitions()).items():
        if "mints" in d or "mints_from" in d:
            out[n] = (rs.Op(n, d, 0, 0).obj_kind, "mints" if "mints" in d else "mints_from")
    return out


def op_kinds():
    """{operation: (kind of its object where the definition STATES one else None, kind of its target or None)} AS THE GENERATOR READS EACH DEFINITION (rules_as_regions.Op.obj_kind where Op.states_obj_kind, and Op.tgt_kind, over the Pack's operations: the pack's, the side file's and the body's own), the ONE reading of a thing's kind in this tool. An operation whose definition names no object has the frame's reading beside it (frame_kind_class). [SW6E-KL-1]"""
    if "op_kinds" not in S:
        _load()
        S["op_kinds"] = dict((o.name, (o.obj_kind if o.states_obj_kind() else None, o.tgt_kind)) for o in rs.Pack().ops)
    return S["op_kinds"]


def thing_kinds(op, obj, tgt):
    """[SW6E-KL-1] -> [(name, kind)] each thing that an act of the operation `op` names on the object and target axes with the kind its definition states: the object by Op.obj_kind; the target, where it is another thing than the object, by Op.tgt_kind where the definition states one.
    An operation that no definition holds, or a thing the definition states no kind for, is not here (the actor and the operation axis are never read from an operation's definition)."""
    k = op_kinds().get(op) or op_kinds().get(bare(op))
    if k is None:
        return []
    out = []
    if isinstance(obj, str) and k[0]:
        out.append((obj, k[0]))
    if isinstance(tgt, str) and tgt != obj and k[1]:
        out.append((tgt, k[1]))
    return out


def row_kind_links(rows, new, rec, at=None):
    """[SW6E-KL-1] -> [(name, kind class)] the kind link of each name of `new` that a row of `rows` names as the object or the target of its act, by thing_kinds, where the record holds the kind class (kind_class_of); one link for a name, the first row that names it."""
    out, seen = [], set()
    for r in rows:
        for name, kind in thing_kinds(plain(r.get("action")), plain(r.get("object")), plain_target(plain(r.get("target")))):
            if name in new and name not in seen:
                kc = kind_class_of(kind, rec, at)
                if kc:
                    out.append((name, kc))
                seen.add(name)
    return out


def kind_class_of(kind, rec, at=None):
    """the kind class of a kind where the copy holds it: class:<kind> among the record's kind classes (the things with a link into the mark class:kind); else None"""
    c = "class:" + str(kind)
    return c if c in rec.kind_classes(at) else None


def kind_member(name, cls, axis, rec, at=None):
    """[SW6E-P0B R2] whether `name` is a member of the kind set `cls` on `axis` at the line: listed in the set, or a thing of the axis whose chain reaches a listed thing. This is the test Record.kind_members applies to each thing, read for the one name: kind_members scans every thing of the axis per query, too slow for every act of a class. A pin holds the two readings equal on the copy."""
    listed = rec.term_set(axis, cls, at)
    if name in listed:
        return True
    return name in rec.things(axis, at) and not rec.chain(name, axis, (), at).isdisjoint(listed)


def kind_held(name, axis, rec, at=None):
    """[SW6E-P0B R2] -> [kind class] the kind classes that hold `name` on `axis` at the line: for each kind class class:<k> of the record at the line, the kind set OBJ.<k> (object axis) or TGT.<k> (target axis) that lists it (Record.kind_set_of), and whose whole holds the name (kind_member). The ruling says ONE: the caller reads the count."""
    prefix = loop.KIND_AXIS_PREFIX[axis]
    out = []
    for kc in sorted(rec.kind_classes(at)):
        if not kc.startswith(loop.KIND_CLASS_PREFIX):
            continue
        cls = prefix + kc[len(loop.KIND_CLASS_PREFIX):]
        if rec.kind_set_of(cls, axis, at) is not None and kind_member(name, cls, axis, rec, at):
            out.append(kc)
    return out


def frame_classes():
    """(a) {creating action word: ({kind class: births that link into it}, births, births with a kind link)} READ FROM THE COPY'S OWN ROWS, never typed: each row of the copy whose action is a CREATE- word (the kind link's own word excepted) and whose object is a name is a birth by that
    operation; a kind link is a link row of that name into a class that is a kind class of the copy."""
    if "frame" in S:
        return S["frame"]
    c = S["copy"]
    kc = c.base.kind_classes()
    births, links = collections.defaultdict(list), collections.defaultdict(set)
    for ln in c.lines:
        r = lf.decode_line(ln, c.table)[0]
        a, o, t = plain(r["action"]), r.get("object"), r.get("target")
        if a == "CREATE-RELATIONSHIP":
            if isinstance(o, str) and isinstance(t, lf.Detailed) and t.value in kc:
                links[o].add(t.value)
        elif isinstance(a, str) and a.startswith("CREATE-") and isinstance(o, str):
            births[a].append(o)
    S["frame"] = dict((op, (dict(collections.Counter(k for o in objs for k in links.get(o, ()))), len(objs), sum(1 for o in objs if o in links))) for op, objs in births.items())
    return S["frame"]


def frame_kind_class(op, rec, at=None):
    """(a) -> (the class of the kind link of a birth by the frame creating operation `op`, why): the ONE class that the kind links of the copy's own births by `op` enter, where the record holds it at the line; none or several: (None, the LISTED reason)"""
    info = frame_classes().get(op)
    if info is None:
        return None, "LISTED: the copy holds no birth by the operation"
    cl, n, linked = info
    if len(cl) != 1:
        return None, "LISTED: the kind links of the copy's %d births by %s (%d with a link) enter %s" % (n, op, linked, "no class" if not cl else "%d classes (%s)" % (len(cl), ", ".join(sorted(cl))))
    k = next(iter(cl))
    return (k, "") if k in rec.kind_classes(at) else (None, "LISTED: the class %s is not a kind class of the record at the line" % k)


def asked_operation(bd, word, executed):
    """(d) -> (the operation to ask for an ALLOWED act, the basis): the row's action word where that word is a thing of the operation line at the act's line; else the EXECUTED operation's name (the operation that the old gate executed: archi :11783 (5)) where that is one; else, as before, the row's word"""
    rec, at = bd["record"], bd["at"]

    def thing(n):
        return isinstance(n, str) and bool(rec.is_placed("operation", n, at=at))
    if thing(word):
        return word, "the row's word"
    if thing(executed):
        return executed, "the executed operation"
    return word, "neither: as before"


def draft_basis(op):
    """(b) where an operation's draft takes its object from: the pack's definition, or PART I's reader (the pack names none and the code registers the operation)"""
    d = S["defs"].get(op) or {}
    if d.get("object_const") or d.get("object_param") or d.get("object_derive"):
        return "pack"
    return "reader" if code_reg(op) is not None else "pack"


# ================================================================================================================ (IN) the inputs of an act: AWIG-SW6E PART IN-1 (design/87 [L1] to [L5], [L8], [L9])
LAND_WORD = re.compile(r"^[a-z][a-z-]*$")          # a landing word of a declare-input row: the detail that the record's own row of an input holds on its target ('object', 'content', 'payload', 'kind'; an id or a typed value is no word)
HASH_VALUE = re.compile(r"^sha256:")


def landings(copy=None):
    """{operation: {input: [landing words]}} READ FROM THE COPY'S OWN ROWS (design/87 [L5]): each row that links an operation (the object of a CREATE-OP row) to a name of that operation's declared inputs (the pack's definition `params`) with a landing WORD as the one detail of its target is the record's declare-input row of that input.
    Read once for a copy; never typed. An input that no such row names has no landing."""
    c = copy or S["copy"]
    key = "landings:" + str(c.dir)
    if key in S:
        return S[key]
    rows = [lf.decode_line(l, c.table)[0] for l in c.lines]
    ops = set(plain(r["object"]) for r in rows if r["action"] == "CREATE-OP" and isinstance(plain(r.get("object")), str))
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        t, o = r.get("target"), plain(r.get("object"))
        if r["action"] == "CREATE-RELATIONSHIP" and o in ops and isinstance(t, lf.Detailed) and isinstance(t.value, str) and isinstance(t.extra, str) and LAND_WORD.match(t.extra):
            name = t.value.split("#")[0]
            if t.extra not in out[o][name]:          # NOTE[SW6E-P5A] every name that the record's declare-input rows give the operation (the lift's declared set, PART P6), the pack's params and the defaulted names (holder, prot) alike
                out[o][name].append(t.extra)
    S[key] = out
    return out


def input_value_text(v):
    """the value as the detail's fold says it back (a yes or no is the born word of it): what a reader must recover"""
    return ("yes" if v else "no") if isinstance(v, bool) else v


def lay_inputs(op, params, actor, obj, tgt, table, at, copy=None, act_row_full=False, payload=None, label_from=None):
    """THE ROWS OF ONE ACT (design/87 [L1], [L2], [L3], [L8], [L9]; ADDENDUM 3 K1 and K2): the act row and its restating rows, laid for the act `op` called with `params` at the line `at` of the world whose names are `table`.
    A DECLARED input is a name that the record's declare-input rows give the operation (landings), the pack's params and the names that the lift declares beside them (a defaulted name: a call that does not carry it takes the value of the old row's own `payload`, the effective call).
    Its landing words say where it stands (lift.input_field, the ONE function of the measure and the writer): a COORDINATE input (the object, the target: K1) is the one detail of that field; a QUALIFYING input (content, payload, detail: K2) is the one detail of the ACTION. Its value is folded by THE CHAIN'S OWN FOLD, never a second one
    (lift.input_detail_text: lift.value_pieces for the value, lift.DETAIL_JOIN and lift.Ref and lift.ref_id for the text: the name of the input, the join, the value). The first laid input is the one detail of the act row, each further one the one detail of a restating row with the same actor, action, object and target (act_row_full: the act row holds a detail already, so every input restates it).
    LISTED, never laid and never folded by another form: an input whose landing is no detail (the occurrence time, the kind), a value the fold cannot write (a list, a text with no birth row, a null, a name born at or after this line), a key of the call that no definition declares ([L9]).
    -> a dict: laid [(input, field, detail text, value)], listed [(input, why)], undeclared [keys], missing [required inputs the call lacks: the old gate refuses them], carried [declared inputs the call carries], rows (the lf rows), readback (see read_back)."""
    d = S["defs"].get(op) or {}
    pack = d.get("params") or {}
    land = landings(copy)
    decl = list(pack) + [k for k in (land.get(op) or {}) if k not in pack]
    P = params if isinstance(params, dict) else {}
    PL = payload if isinstance(payload, dict) else {}
    out = {"op": op, "declared": decl, "required": [k for k, v in pack.items() if v == "required"], "carried": [], "laid": [], "listed": [], "undeclared": sorted(str(k) for k in P if k not in decl),
           "missing": [k for k, v in pack.items() if v == "required" and P.get(k) in (None, "")], "rows": [], "readback": {"ok": True, "defects": []}}
    born0 = lambda n: (lambda c: len(c) == 1 and table.births[c[0]] < at)(table._candidates(n)) if isinstance(n, str) else False
    carried = []          # [SW6E-P5C] R22: (input, value) of each declared input that the call carries, in the declaration's order
    for k in decl:
        if k in P:
            carried.append((k, P[k]))
        elif k not in pack and k in PL and PL[k] is not None:          # a defaulted name: the old row's payload holds the value that the old gate stamped
            carried.append((k, PL[k]))
    labelled = [(k, L.input_field(land.get(op, {}).get(k) or []), v) for k, v in carried if (land.get(op, {}).get(k) or []) and born0(k)]
    labels = L.free_words(table, labelled)          # [SW6E-P5C] R22: the words that the act's inputs carry and that no birth row holds: born as labels at the lines from `label_from` (the lines after the act's own scaffold births), before the act's row
    base = at if label_from is None else label_from
    tl = table.supplemented(dict((w, base + i) for i, w in enumerate(labels))) if labels else table
    line = base + len(labels) if labels else at          # the line of the act's own row: a label stands below it (with no label the line is the act's, as it was)
    out["labels"] = labels
    born = lambda n: (lambda c: len(c) == 1 and tl.births[c[0]] < line)(tl._candidates(n)) if isinstance(n, str) else False

    def resolve(n):
        return n if born(n) else None
    for k, v in carried:
        out["carried"].append(k)
        words = land.get(op, {}).get(k) or []
        field = L.input_field(words)
        if not words:
            out["listed"].append((k, "no declare-input row of the record names a landing"))
            continue
        if field is None:
            out["listed"].append((k, "lands in %s: no detail (the occurrence time is the row's third time piece, a made name is the code's)" % "/".join(words)))
            continue
        if not born(k):
            out["listed"].append((k, "the input's name has no one birth row before the line"))
            continue
        text, why = L.input_detail_text(k, v, resolve, tl)
        if why:
            out["listed"].append((k, why))
            continue
        out["laid"].append((k, field, text, v))
    if isinstance(obj, str) and isinstance(tgt, str) and isinstance(actor, str):
        base = {"actor": actor, "action": op, "object": obj, "target": tgt}
        rows = [dict(base)]
        for i, (k, field, text, v) in enumerate(out["laid"]):
            if i == 0 and not act_row_full:
                rows[0][field] = lf.Detailed(base[field], text)
            else:
                rows.append(dict(base, **{field: lf.Detailed(base[field], text)}))
        out["rows"] = rows
        if out["laid"]:
            out["readback"] = read_back(rows, out["laid"], tl, line)
    elif out["laid"]:
        out["readback"] = {"ok": False, "defects": ["the act names no object or target: its inputs are laid on no row"]}
        out["listed"] += [(k, "the act has no object or target to carry a detail") for k, *_ in out["laid"]]
        out["laid"] = []
    return out


def read_back(rows, laid, table, at):
    """THE READ-BACK, BY THE CHAIN'S OWN READER (design/87 B4, I1, I2, L1): each row is written as a line of the written form (line_form.encode_row) and read as one (decode_line); the details that the lines hold must be EXACTLY the laid inputs, each with its value, each row holding at most one detail,
    the rows holding one actor, action, object and target, every id of a detail naming a thing born before the line. -> {"ok", "defects"}"""
    bad = []
    standin = False
    for attempt in (0, 1):
        if attempt:          # a name of the act that the table cannot write by itself (two births share the spelling, or none stands): the rows are probed under stand-in names for the four fields; the details are ids and do not change
            standin = True
            rows = [dict((c, (lf.Detailed("in1-" + c, v.extra) if isinstance(v, lf.Detailed) else "in1-" + c)) if c in ("actor", "action", "object", "target") and v is not None else (c, v) for c, v in r.items()) for r in rows]
        names = [n for r in rows for _, n in lf.row_names(r)]
        new = list(dict.fromkeys(n for n in names if n not in table.births))
        t2 = table.supplemented(dict((n, at + k) for k, n in enumerate(new)))
        try:
            lines = [lf.encode_row(r, t2, TIMES) for r in rows]
            back = [lf.decode_line(l, t2)[0] for l in lines]
            break
        except lf.LineFormRefused as e:
            if attempt == 0 and e.name in ("unborn-name", "ambiguous-name"):
                continue
            return {"ok": False, "defects": ["the written form refuses the rows: %s %s" % (e.name, str(e)[:100])], "standin": standin}
    five = set()
    got = []
    for r in back:
        five.add(tuple(plain(r.get(c)) for c in ("actor", "action", "object", "target")))
        det = [(c, r[c].extra) for c in L.FIELDS if isinstance(r.get(c), lf.Detailed)]
        if len(det) > 1:
            bad.append("a row holds %d details (I1)" % len(det))
        got += det
    if len(five) != 1:
        bad.append("the rows of the act do not hold one actor, action, object and target (L1): %d" % len(five))
    want = sorted((f, t) for _k, f, t, _v in laid)
    if sorted(got) != want:
        bad.append("the details read back differ from the laid inputs: %d read, %d laid" % (len(got), len(want)))
    for (field, text), (k, f, t, v) in zip(sorted(got), sorted(laid, key=lambda x: (x[1], x[2]))):
        name_id, rest = text.split(L.DETAIL_JOIN, 1)
        try:
            nm = t2.names[lf.parse_id(name_id)]
            if nm.split(":")[-1] != k and nm != k:
                bad.append("the detail names the input %r, the call's input is %r" % (nm, k))
            if HASH_VALUE.match(rest):
                back_v = rest
            elif any(rest.startswith(f) for f in lf.ID_FAMILIES):
                pos = lf.parse_id(rest)
                if pos >= at:
                    bad.append("the detail of %s names a thing born at or after the line (I2)" % k)
                back_v = t2.names[pos]
            else:
                neg = rest.startswith("-")
                n = 0
                for ch in (rest[1:] if neg else rest):
                    n = n * lf.BASE + lf.ALPHABET.index(ch)
                back_v = -n if neg else n
            if pos_ok(name_id, at) is False:
                bad.append("the input's name is born at or after the line (I2)")
            want_v = input_value_text(v)
            ok = (back_v == want_v) or (isinstance(want_v, str) and isinstance(back_v, str) and back_v.split(":")[-1] == want_v.split(":")[-1])
            if not ok:
                bad.append("the value of %s reads back as %r, the call carried %r" % (k, back_v, want_v))
        except (lf.LineFormRefused, KeyError, ValueError, IndexError) as e:
            bad.append("the detail of %s cannot be read back: %s" % (k, type(e).__name__))
    return {"ok": not bad, "defects": bad, "standin": standin}


def pos_ok(idtext, at):
    """False when the id names a position at or after the line"""
    return lf.parse_id(idtext) < at


def inputs_entry(res, g, bd, op, actor, obj, tgt, params, old, payload=None, births=0):
    """the one entry of INPUTS_LOG for an act that the measure asks (a first act's group, a later class's act): the rows of the act with every declared input (lay_inputs), counted, and the act's details [(field, detail text)] as its rows hold them (key `details`: the ask hands them to the decider's readers of the operation's own checks, AWIG-SW6E PART 5: an act's inputs are rows). It writes no key of the result.
    `payload` = the old row's own payload where the act was allowed: a defaulted name that the call does not carry takes its value there."""
    try:
        r = lay_inputs(g["op"], params, actor, obj if isinstance(obj, str) else None, tgt if isinstance(tgt, str) else None, bd["table"], bd["at"], act_row_full=bool(old == "OK" and res.get("asked_place")), payload=payload, label_from=bd["at"] + births)          # [SW6E-P5C] R22: the labels are born after the act's own scaffold births (`births` of them)
        return {"gid": g["gid"], "base": res["base"], "op": g["op"], "old": old, "count": res["count"], "carried": len(r["carried"]), "laid": len(r["laid"]), "listed": r["listed"], "undeclared": r["undeclared"], "missing": r["missing"],
                "rows": len(r["rows"]), "readback": r["readback"]["ok"], "defects": r["readback"]["defects"], "error": "", "labels": r["labels"] if r["readback"]["ok"] else [], "details": [(f, t) for _k, f, t, _v in r["laid"]] if r["readback"]["ok"] else []}
    except Exception as e:          # a failure here is a defect of this part, never an answer: counted and written
        return {"gid": g["gid"], "base": res["base"], "op": g["op"], "old": old, "count": res["count"], "carried": 0, "laid": 0, "listed": [], "undeclared": [], "missing": [], "rows": 0, "readback": False, "defects": [], "error": "%s %s" % (type(e).__name__, str(e)[:100]), "labels": [], "details": []}


def write_inputs(out, tag):
    """INPUTS-LAID-<tag>.tsv: one line for each act asked, and the totals (laid, listed by reason, undeclared keys, missing required inputs, read-back failures, errors)"""
    log = S.get("inputs_log", [])
    os.makedirs(out, exist_ok=True)
    why = collections.Counter(re.sub(r"\d+", "N", w)[:70] for e in log for _k, w in e["listed"])
    with open(os.path.join(out, "INPUTS-LAID-%s.tsv" % tag), "w") as fh:
        fh.write("# every declared input of each act asked of the decider, laid as the one detail of a row (PART IN-1). The decider is not handed them: no answer moves.\n")
        fh.write("# acts %d; carried declared inputs %d; laid %d; listed %d; undeclared keys %d; acts missing a required input %d; read-back failures %d; errors %d\n" % (
            sum(e["count"] for e in log), sum(e["count"] * e["carried"] for e in log), sum(e["count"] * e["laid"] for e in log), sum(e["count"] * len(e["listed"]) for e in log),
            sum(e["count"] * len(e["undeclared"]) for e in log), sum(e["count"] for e in log if e["missing"]), sum(1 for e in log if not e["readback"]), sum(1 for e in log if e["error"])))
        for w, n in why.most_common():
            fh.write("# listed: %5d  %s\n" % (n, w))
        fh.write("gid\tbase\toperation\told\tacts\tcarried\tlaid\tlisted\tundeclared\tmissing required\trows\tread-back\tdefects/error\n")
        for e in log:
            fh.write("\t".join(str(x) for x in (e["gid"], e["base"], e["op"], e["old"], e["count"], e["carried"], e["laid"], ";".join("%s: %s" % kv for kv in e["listed"]), ",".join(e["undeclared"]), ",".join(e["missing"]), e["rows"], "ok" if e["readback"] else "FAILED", "; ".join(e["defects"]) or e["error"])).replace("\n", " ") + "\n")


# ================================================================================================================ (C) the draft of a refused act
def code_reg(op):
    """(b) the body's own registration of an operation as PART I's reader gives it (tools/constitution/code_registrations.py read(): the object and the target slot of the handler's returned record); the first registration in file order stands, as the generator takes it. None for an operation the code does not register."""
    if "code" not in S:
        _load()
        S["code"] = {}
        for reg in rs.codereg.read():
            if reg["op"] is not None and reg["op"] not in S["code"]:
                S["code"][reg["op"]] = reg
    return S["code"].get(op)


SLOT_KINDS = ("input", "constant", "constructed")


def slot_value(slot, params):
    """the name a reader's slot gives over the act's inputs: ('input', n) the input n (None when absent); ('constant', v) v; ('constructed', tpl) the template over the inputs (KeyError when an input the template names is absent)"""
    if slot[0] == "input":
        return params.get(slot[1])
    if slot[0] == "constant":
        return slot[1]
    return slot[1].format(**params)


def draft_things(op, params):
    """-> (object, target, why): the thing the act's own inputs name by the operation's definition: object_param -> that input's value; object_derive -> its template over the inputs; the target the input target_param names where the definition names one, else the object (R14).
    (b) Where the pack's definition names no object and the code registers the operation, the object and the target are the reader's slots (code_reg). Never a class term. why is the reason when no draft can be made.
    (c) An object input that is absent, None or empty makes the draft the act WITH THAT COORDINATE MISSING: (None, None, '') - why empty and the object None: no name is written for it."""
    d = S["defs"].get(op)
    reg = code_reg(op)
    if d is None and reg is None:
        return None, None, "the pack holds no definition of the operation (no founding declares it)"
    d = d or {}
    params = params if isinstance(params, dict) else {}
    from_pack = bool(d.get("object_const") or d.get("object_param") or d.get("object_derive"))
    try:
        if d.get("object_const"):
            o = d["object_const"]
        elif d.get("object_param"):
            o = params.get(d["object_param"])
        elif d.get("object_derive"):
            o = d["object_derive"]["tpl"].format(**params)
        elif reg is not None:
            if reg["object"][0] not in SLOT_KINDS:
                return None, None, "the reader states no object for the operation (%s): LISTED, not drafted" % reg["object"][0]
            o = slot_value(reg["object"], params)
        else:
            return None, None, "the definition names no object input"
    except KeyError:
        return None, None, ""          # (c) an input that the object needs is absent: the coordinate is missing
    except Exception as e:
        return None, None, "the act's inputs do not make the object (%s)" % type(e).__name__
    if o is None or o == "":
        return None, None, ""          # (c) the input is empty
    if not isinstance(o, str):
        return None, None, "the object input holds no name (a %s)" % type(o).__name__
    t = o
    try:
        if d.get("target_param"):
            t = params.get(d["target_param"])
        elif d.get("target_const"):
            t = d["target_const"]
        elif d.get("target_derive"):
            t = d["target_derive"]["tpl"].format(**params)
        elif not from_pack and reg is not None and reg["target"][0] in SLOT_KINDS:
            t = slot_value(reg["target"], params)
    except Exception as e:
        return None, None, "the act's inputs do not make the target (%s)" % type(e).__name__
    if not isinstance(t, str) or not t:
        return None, None, "the target input holds no one name (a %s)" % type(t).__name__
    for n in (o, t):
        why = class_term(n)
        if why:
            return None, None, why
    return copy_spelling(o), copy_spelling(t), ""          # AWIG-SW6E PART LT-F: the name as the copy spells the thing, never the template's spelling


def copy_spelling(name):
    """AWIG-SW6E PART LT-F: the name as the kept copy spells it, so that the decider is asked the thing and not the template's spelling of it (the pack derives 'system:root-authority'; the copy holds the thing as 'root-authority'). THE COPY'S OWN RULE, CALLED: born_in_candidate._spelled with
    born_in_candidate.prefix_kept over the copy's lines and names (a name the copy keeps whole, 'system:clock', stays whole); no second rule is written here. A name is changed only where the copy holds the spelled name as a thing; a name whose spelling the copy does not hold is asked as it was. With no copy loaded (the scenario tool reads constant objects before any copy: scenarios.spelled_in spells those over its own record) the name is returned as it is."""
    c = S.get("copy")
    if c is None or not isinstance(name, str):
        return name
    if "keep" not in S:
        S["keep"] = bic.prefix_kept(c.lines, sc.read_copy(c.dir)[1])
    spelled = bic._spelled(name, S["keep"])
    return spelled if spelled in c.table.births else name


def class_term(name):
    """a reason when `name` is a class term of the regions side file (a class of the object or target axis): a draft is asked on its own things, never on a class term (C); else ''"""
    cl = S["classes"]
    if name in cl["object"] or name in cl["target"]:
        return "the input names %r, a class term of the side file, not a thing" % name
    return ""


def declared(op):
    """True when the operation is one the regions side file holds (a founding declares it); False: both gates refuse it by form, LISTED AS SAME IN KIND"""
    return op in S["things"]["operation"]


# ================================================================================================================ the ask and the classes
def mask(s):
    return HASH.sub("sha256:..", str(s))


def known(n, base):
    if "names" not in S:
        S["names"] = set(x for v in S["things"].values() for x in v)
    return n in S["BASE"][base]["table"].births or n in S["names"] or n in PLACEMENT_A


def shown(n, base):
    n = mask(n)
    return n if known(n, base) else "<a name the copy does not hold>"


def mask_text(t, base):
    t = mask(t)
    return re.sub(r"0x[0-9a-f]+", "0x..", NAMEQ.sub(lambda m: "'" + (m.group(1) if known(m.group(1), base) else "<a name the copy does not hold>") + "'", t))


def ask(bd, act, births, kind_links=(), place=None, details=None, labels=()):
    """the act asked of the decider at the next line of its world. AWIG-SW6E PART III: each prior-act axis that a rule in force names and that the form existence reads (scenarios.read_prior_axes: prior_act_reader.py) is READ from the act rows of the world below the line and put on the act;
    the tool states no value of its own on those axes. The verdict carries them as `prior_axes`."""
    op, obj = act.get("operation"), act.get("object")
    rows = birth_scaffold(S["copy"].maker, scaffold_act(bd["table"]), list(births) + [w for w in labels if w not in births], kind_links, (op, obj) if isinstance(obj, str) and obj in births and bd["record"].is_founding_word(op) else None)          # [SW6E-P5C] R22: the labels of the act's inputs are born after its other births, as its own rows
    if place:          # [SW6E-PIV-D] mtr :12094 (1): the row that the decider is asked for a founding act IS that act's birth row: it carries the same one detail, laid by lay_place (the one function of PART IV-C), never a second
        rows = [lay_place(bd["table"], dict(r, **{PLACE_KEY: place}), note=False) if r.get("action") == op and r.get("object") == obj and bd["record"].is_founding_word(op) else r for r in rows]
    axes = sc.read_prior_axes(bd["record"], act["operation"], act.get("object"), bd["at"], tgt=act.get("target")) if isinstance(act.get("object"), str) else {}
    v = loop.decide(dict(act, at=bd["at"], **axes), bd["record"], rows=rows, **({"details": details} if details else {}))          # AWIG-SW6E PART 5: the act's inputs are rows, and the readers of its operation's own checks read them where the act carries them (an act that lays none is asked as it was)
    v["prior_axes"] = axes
    return v


def waits_of(v):
    """the rules in force that hold the act on the four act axes and name a situation axis the act did NOT carry (PART III: an axis the act carries, read from the act rows, is read: a 'fails' on it is a refusal, not a wait)"""
    out, carried = [], set(v.get("axes") or [])
    for rule, ans in v["read"]:
        if len([a for a in loop.ACT_AXES if a in ans]) == len(loop.ACT_AXES) and all(ans.get(a) for a in loop.ACT_AXES if a in ans) and any((not ok) for ax, ok in ans.items() if ax.startswith(loop.SITUATION) and ax not in carried):
            out.append(rule)
    return out


def near_miss(v):
    rows = [(r, ans) for r, ans in v["read"] if ans.get("operation")]
    both = [(r, ans) for r, ans in rows if ans.get("actor")]
    use = both or rows
    if not use:
        return "no rule in force holds the operation"
    parts = ["%s fails %s" % (r, "+".join(a for a, ok in ans.items() if not ok) or "-") for r, ans in use[:4]]
    return ("%d rule(s) in force hold the operation%s: " % (len(use), " and the actor" if both else "")) + "; ".join(parts) + (", ..." if len(use) > 4 else "")


def pair_key(old_site, v):
    """[SW6E-P0C] the key of a both-REFUSE pair: (the old gate's site, the new cite, the axis that the new refusal names). A form names its one axis; L4 names none, so its axis is '-'. Never the old rule's name."""
    cite = v["cite"]
    axis = ",".join(v.get("axes") or []) if cite.startswith("form:") else ""
    return (old_site or "", cite, axis or "-")


def classify(old, v, forced_a, old_site="", old_rule=""):
    """-> (class, reason, kind of SAME or '') for the old answer (OK or REFUSED), the old gate's site, the old rule's name and the new decider's verdict. [SW6E-P0B R1, keyed by SW6E-P0C] an old REFUSED with a new REFUSE is SAME only where its pair_key is one that LISTED_PAIRS holds; any other pair is NOT COMPARED, with the new refusal's detail (NOT_LISTED_PAIR)."""
    new, cite = v["verdict"], v["cite"]
    axes = ",".join(v.get("axes") or [])
    if new == "REFUSE" and cite == loop.LAW_DEFAULT:
        w = waits_of(v)
        if w:
            return "WAITS FOR THE READER, BY FORM", "a rule in force that holds the act on the four act axes (%s%s) names a situation axis the act cannot state: the situation has no declared reading" % (", ".join(w[:3]), ", ..." if len(w) > 3 else ""), ""
    if old == "OK" and forced_a:
        return "DEPARTURE", REASON_A + " (" + ", ".join(forced_a) + ")", ""
    if old == "OK" and new == "ALLOW":
        return "SAME", "old OK, new ALLOW citing %s" % cite, "BOTH ALLOW"
    if old == "REFUSED" and new == "REFUSE":
        key = pair_key(old_site, v)
        if key in LISTED_PAIRS:
            return "SAME", "old REFUSED, new REFUSE citing %s%s" % (cite, " on %s: %s" % (axes, mask(v.get("detail", ""))[:160]) if cite.startswith("form:") else ""), "BOTH REFUSE"
        return "NOT COMPARED", "both refuse, and the pair is not listed as one law: old site %s (rule %s), new cite %s (axis %s); the new refusal: %s" % (key[0] or "(none)", old_rule or "(none)", cite, key[2], mask(v.get("detail", ""))[:200]), NOT_LISTED_PAIR
    if old == "OK" and new == "REFUSE":
        if cite.startswith("form:"):
            return "DEPARTURE", "new REFUSE by form (%s) on the %s axis: %s" % (cite[5:], axes, mask(v.get("detail", ""))[:200]), ""
        return "HOLE", "new REFUSE citing %s: no allowed region in force holds the act's point (%d rules in force read; %s)" % (cite, len(v["read"]), near_miss(v)), ""
    return "DEPARTURE", "old REFUSED, new ALLOW citing %s" % cite, ""


def actor_kind(a):
    return "SYSTEM" if a == "SYSTEM" else ("owner" if a == "owner" else "named-test-actor")


def plain_target(t):
    if isinstance(t, (list, tuple)):
        return t[0] if len(t) == 1 else None
    return t


def new_result(g, base, count=1):
    return {"gid": g["gid"], "base": base, "operation": g["op"], "actor_kind": actor_kind(g["actor"]), "old_answer": g["answer"], "old_rule": g["rule"], "old_site": g["site"], "count": count, "new_answer": "-", "new_cite": "-", "class": "NOT COMPARED", "reason": "",
            "step": "", "asked_op": "-", "asked_object": "-", "asked_target": "-", "variant": "-", "scaffold_names": 0, "scaffold_bore_object": False, "kind_link": "", "founding_op": g["op"] in S["founding"], "same_kind": "", "origin_details": [],
            "frame_birth": False, "kind_link_listed": "", "draft_source": "", "draft_missing": False, "asked_op_basis": "", "prior_axes": {}, "asked_place": "", "places_laid": {}, "places_other": []}


def kind_links_of(op, obj, tgt, lr_names, bd, res, kinds):
    """[SW6E-KL-1; SW6E-LR-2 made it a function that the live reading calls: the block that ask_and_classify held, unchanged] -> [(name, kind class)] every thing the act names that the scaffold bears has its kind link, the kind READ FROM THE OPERATION'S OWN DEFINITION (thing_kinds), into the kind class where the copy holds it; the founding operation's new thing and the frame creating operation's new thing are the same reading.
    `op` = the operation executed; `kinds` = dict(thing_kinds(op, obj, tgt)), read by the caller; `res` = the dict that the reading's notes go to (the comparison's result, or a throwaway of the caller's)."""
    links = []
    for name in [x for x in dict.fromkeys((obj, tgt)) if isinstance(x, str) and x in lr_names]:
        kind = kinds.get(name)
        kc = kind_class_of(kind, bd["record"], bd["at"]) if kind else None
        if name == obj and op in S["founding"]:
            res["kind_of_new_thing"], res["kind_class_built"] = str(kind), bool(kc)
        if kc is None and kind is None and name == obj and op in frame_classes():          # the definition states no kind for the object: the one class that the copy's own births by this frame creating operation enter
            kc, why = frame_kind_class(op, bd["record"], bd["at"])
            res["frame_birth"], res["kind_link_listed"], res["kind_class_built"] = True, why, bool(kc)
        if kc:
            links.append((name, kc))
            if name == obj:
                res["kind_link"] = kc
    return links


def account_fresh_name(gid, table):
    """[SW6E-P0B D2] the fresh spelling of a CREATE-ACCOUNT act's object: a name that the table holds no birth of, made of the act's gid (the act's own birth). Never the recorded name, which may be a detail of another act (COMPARE's input a)."""
    name, k = "account-" + str(gid), 0
    while name in table.births:
        k += 1
        name = "account-%s-%d" % (gid, k)
    return name


def account_rows(op, rows, name, fresh):
    """[SW6E-P0B D2] the rows of a CREATE-ACCOUNT act with the account's name spelled `fresh`: each plain object or target field that holds `name` (the act's own rows and the later references to the account). A detail (a Detailed value: another act's input, the COMPARE detail a) keeps its spelling; nothing else changes."""
    if op != "CREATE-ACCOUNT" or not isinstance(name, str) or name == fresh:
        return rows
    out = []
    for r in rows:
        r2 = dict(r)
        for k in ("object", "target"):
            if isinstance(r2.get(k), str) and r2[k] == name:
                r2[k] = fresh
        out.append(r2)
    return out


def kind_set_names(held, axis):
    """[SW6E-P0C] the names of the kind sets that hold a thing on an axis (OBJ.<k> or TGT.<k>), from the kind classes kind_held returns: the set's own name, as kind_held reads it."""
    return [loop.KIND_AXIS_PREFIX[axis] + kc[len(loop.KIND_CLASS_PREFIX):] for kc in held]


def kind_check(obj, tgt, bd):
    """[SW6E-P0B R2, variant B] -> (cause, read). The record's kind sets are read at the act's line (kind_held). A thing that two kind sets hold is the cause MANY_KINDS (listed, not compared). A thing that no kind set holds is read by the CURRENT reading (thing_kinds and the frame reading, exactly as at the base) and listed in `read` as 'object:<name>' or 'target:<name>': the count for archi's kind rows. A thing that is not a string is not read here."""
    rec, at = bd["record"], bd["at"]
    read = []
    for name, axis in ((obj, "object"), (tgt, "target")):
        if not isinstance(name, str) or (axis == "target" and name == obj):
            continue
        held = kind_held(name, axis, rec, at)
        if len(held) > 1:
            return "%s (the %s): the kind sets that hold it are %s" % (MANY_KINDS, axis, ", ".join(kind_set_names(held, axis))), read
        if not held:
            read.append("%s:%s" % (axis, name))
    return "", read


def ask_and_classify(res, g, base, bd, actor, opx, obj, tgt, names, lr_names, old, params=None, payload=None):
    """the one ask of an act and its classification, for a first act and a later one alike; fills res. [SW6E-P0B variant B] the base's ask and classes, with four changes: a named test actor that no birth of the recording holds is NOT COMPARED (D1); a thing that no kind set holds is read by the current reading and listed (kind_check); a thing that two kind sets hold is NOT COMPARED, listed; a both-REFUSE pair that no list names as one law is NOT COMPARED apart (R1)."""
    if old == "OK":          # (d) the asked operation of an allowed act
        opx, res["asked_op_basis"] = asked_operation(bd, opx, g["op"])
    res["asked_op"], res["asked_object"], res["asked_target"] = shown(opx, base), shown(obj, base) if obj is not None else "-", shown(tgt, base) if tgt is not None else "-"
    res["scaffold_names"] = len(lr_names)
    if actor_kind(actor) == "named-test-actor" and actor not in bd["table"].births:          # [SW6E-P0B D1] a named test actor the recording never births: listed, never given a class
        res["class"], res["step"], res["reason"] = "NOT COMPARED", "actor", mask_text("%s: the act's actor is not born in the recording" % NO_BIRTH_ACTOR, base)
        return res
    cause, read = kind_check(obj, tgt, bd)          # [SW6E-P0B R2, variant B]
    if cause:
        res["class"], res["step"], res["reason"] = "NOT COMPARED", "kind", mask_text("%s: %s" % (MANY_KINDS, cause), base)
        return res
    if read:
        res["kind_read"] = ";".join(read)          # the act names a thing no kind set holds: read by the current reading, counted
    links = kind_links_of(g["op"], obj, tgt, lr_names, bd, res, dict(thing_kinds(g["op"], obj, tgt))) if old == "OK" else []
    res["scaffold_bore_object"] = bool(old == "OK" and obj in lr_names and not (isinstance(obj, str) and bd["record"].is_founding_word(opx)))          # [SW6E-PIV, a mechanical edit outside the birth scaffold function, raised in the close] a founding operation's object is born by the act's own row, not by the scaffold
    act = {"actor": actor, "operation": opx, "object": obj, "target": tgt}
    ent = inputs_entry(res, g, bd, opx, actor, obj, tgt, params, old, payload, births=len(lr_names) if old == "OK" else 0)
    S.setdefault("inputs_log", []).append(ent)          # PART IN-1: the act's inputs laid beside the ask; AWIG-SW6E PART 5: the ask hands the act's details
    try:
        v = ask(bd, act, lr_names if old == "OK" else [], links, place=res.get("asked_place") if old == "OK" else None, details=ent.get("details"), labels=ent.get("labels") or ())
    except Exception as e:
        res["class"], res["new_answer"], res["new_cite"] = "HOLE", "CANNOT-ASK", type(e).__name__
        res["reason"], res["step"] = "the decider could not be asked: %s" % mask_text(str(e), base)[:200], "ask"
        return res
    res["new_answer"], res["new_cite"] = v["verdict"], v["cite"]
    res["prior_axes"] = dict(v.get("prior_axes") or {})
    forced = [n for n in dict.fromkeys(names) if n in PLACEMENT_A and n not in bd["table"].births]
    res["new_axis"] = pair_key(res["old_site"], v)[2]          # [SW6E-P0C] the axis that the new refusal names: the third part of the pair's key
    res["class"], res["reason"], res["same_kind"] = classify(old, v, forced, res["old_site"], g["rule"])
    res["step"] = "pair not listed" if res["same_kind"] == NOT_LISTED_PAIR else ("" if res["class"] != "NOT COMPARED" else "ask")
    res["reason"] = mask_text(res["reason"], base)
    return res


def process_first(g):
    """-> the result of a group of first acts"""
    d = json.loads(g["rep"])
    base = g["base"]
    bd = S["BASE"][base]
    res = new_result(g, base, g["count"])
    old = "OK" if g["answer"] == "OK" else "REFUSED"
    if old == "OK":
        orows = [jsonable(old_row(r)) for r in d["rows"]]
        try:
            lrows, olds, log = translate(orows, g["gid"])
        except Exception as e:
            res["reason"], res["step"] = "the translator or the lift refused the old rows: %s" % mask_text(str(e), base)[:200], "translate"
            return res
        res["variant"] = log["variant"]
        if g["op"] == "CREATE-ACCOUNT":          # [SW6E-P0B D2] the account's name spelled fresh in the act's own rows and later references; a detail keeps its spelling
            ai0 = next((i for i, o in enumerate(olds) if o == 1), None)
            if ai0 is not None:
                lrows = account_rows(g["op"], lrows, plain(lrows[ai0].get("object")), account_fresh_name(g["gid"], bd["table"]))
        act_i = next((i for i, o in enumerate(olds) if o == 1), None)
        if act_i is None:
            res["reason"], res["step"] = "the act row is not in the translated rows", "act row"
            return res
        n0 = len(PLACE_LOG)
        lrows[act_i] = with_place(lrows[act_i], g["op"], d.get("params"))          # [SW6E-PIV-C] the act's place rides on its founding row to the lay
        r0 = lrows[act_i]
        res["asked_place"] = r0.get(PLACE_KEY, "")
        lrows, origin = split_origin(lrows)
        res["origin_details"] = sorted(set(x for v in origin.values() for x in v))
        try:
            _r, _l, _t, _n, _f, skipped, _m = lay(bd["lines"], bd["table"], S["copy"].maker, lrows, skip=True, build=False, record=bd["record"])
        except Exception as e:
            res["places_laid"], res["places_other"] = place_report(n0)
            res["reason"], res["step"] = "the lay of the old rows refused: %s" % mask_text(str(e)[:150], base), "lay"
            return res
        res["places_laid"], res["places_other"] = place_report(n0)
        res["unwritable_rows"] = ",".join(sorted(set(n for _, n in skipped))) if skipped else ""
        actor, opx, obj, tgt = r0["actor"], plain(r0["action"]), plain(r0.get("object")), plain_target(plain(r0.get("target")))
        if obj is None:
            res["reason"], res["step"] = "the act row of the translated rows carries no object", "act row"
            return res
        if tgt is None and r0.get("target") is not None and isinstance(plain(r0.get("target")), (list, tuple)):
            res["reason"], res["step"] = "the old target is a list of several things: no one target", "act row"
            return res
        tgt = tgt if tgt else obj          # R14: no third thing, the target is the object itself
        names = [g["op"], opx, obj, tgt]
        lr_names = new_names(bd["table"], lrows)
    else:
        if not declared(g["op"]):
            res["reason"], res["step"] = "no founding declares the operation: both gates refuse it by form (LISTED AS SAME IN KIND, not compared)", "listed same in kind"
            return res
        o, t, why = draft_things(g["op"], d.get("params"))
        if why:
            res["reason"], res["step"] = "the draft cannot be made: " + why, "draft"
            return res
        res["draft_source"], res["draft_missing"] = draft_basis(g["op"]), o is None          # (b) (c)
        actor, opx, obj, tgt = g["actor"], g["op"], o, t
        names, lr_names, res["variant"] = [opx, obj, tgt], [], "draft"
    return ask_and_classify(res, g, base, bd, actor, opx, obj, tgt, names, lr_names, old, params=d.get("params"), payload=old_payload(d, old))


def old_payload(d, old):
    """the old row's own payload of an act that the old gate allowed: {input: value}, where the old gate stamped what the call did not carry (a default). {} for a refused act or a payload that cannot be read."""
    try:
        return dict(unrepr(d["rows"][0].get("payload")) or {}) if old == "OK" and d.get("rows") else {}
    except Exception:
        return {}


def fill(olds):
    out, cur = [], 0
    for o in olds:          # a link row the lift adds after an old row has no old index of its own: it belongs to the old row before it
        cur = o if o is not None else cur
        out.append(cur)
    return out


def act_row_fixed(r, mp):
    """the act's own translated row in the same wrappers and spelling as the earlier rows laid (the renames mp)"""
    return dict((k, rename(to_lf(v), mp)) if k in lf.COLUMNS else (k, v) for k, v in r.items() if k != "_second")


def old_ok(g):
    return g["answer"] == "OK"


def process_later(gid, r, tr):
    """-> the result of a later class: its world's earlier rows laid after the base, the act asked at the next line"""
    base = r["base"]
    g = {"gid": gid, "op": r["op"], "actor": r["act"]["actor"], "answer": r["answer"], "rule": r["rule"], "site": r["site"]}
    res = new_result(g, base)
    res.update(earlier_rows=tr[3], earlier_acts=r["n_prior"], class_acts=r["class_acts"])
    if tr[0] != "ok":
        res["reason"], res["step"] = ("the draft of an earlier refused act cannot be built: " + mask_text(tr[1][29:], base)[:200], "draft of an earlier refusal") if tr[1].startswith("DRAFT-OF-AN-EARLIER-REFUSAL: ") else ("the translator or the lift refused the earlier rows: " + mask_text(tr[1], base)[:200], "translate")
        return res
    lrows, olds, n_prior = tr[1], tr[2], tr[3]
    if r["op"] == "CREATE-ACCOUNT":          # [SW6E-P0B D2] the account's name spelled fresh in the class's own rows and later references; a detail keeps its spelling
        ai0 = next((i for i, o in enumerate(olds) if o == n_prior + 1), None)
        if ai0 is not None:
            lrows = account_rows(r["op"], lrows, plain(lrows[ai0].get("object")), account_fresh_name(gid, S["BASE"][base]["table"]))
    n0 = len(PLACE_LOG)
    lrows = attach_places(lrows, olds, [(rows, m["op"], m["params"], m["answer"] == "OK") for rows, m in zip(r["earlier"], r["earlier_meta"])], (r["op"], r["act"].get("params")) if old_ok(g) else None)          # [SW6E-PIV-C] each act's place rides on its founding row to the lay
    lrows = attach_classes(lrows, olds, [(rows, m["op"], m["params"], m["answer"] == "OK") for rows, m in zip(r["earlier"], r["earlier_meta"])], S["BASE"][base]["record"])          # [SW6E-PVII-A] each actor-making act's class rides on its birth row to the lay
    lrows = attach_inputs(lrows, olds, [(rows, m["op"], m["params"], m["answer"] == "OK", old_payload({"rows": rows}, "OK" if m["answer"] == "OK" else "REFUSED")) for rows, m in zip(r["earlier"], r["earlier_meta"])])          # [SW6E-P5A] each allowed act's inputs ride on its row to the lay: ONE detail a restating row
    res["variant"] = tr[4]["variant"]
    fl = fill(olds)
    earlier = [lrows[i] for i, o in enumerate(fl) if o <= n_prior]
    actl = [lrows[i] for i, o in enumerate(fl) if o > n_prior]
    earlier, origin_e = split_origin(earlier)
    actl, origin_a = split_origin(actl)
    res["origin_details"] = sorted(set(x for v in list(origin_e.values()) + list(origin_a.values()) for x in v))
    bd0 = S["BASE"][base]
    try:
        rec, lines, table, births, row_first, _sk, mp = lay(bd0["lines"], bd0["table"], S["copy"].maker, earlier, record=bd0["record"])
    except Exception as e:
        res["places_laid"], res["places_other"] = place_report(n0)
        res["reason"], res["step"] = "the lay of the earlier rows refused: %s %s" % (getattr(e, "name", type(e).__name__), mask_text(str(e.args[0]) if e.args else "", base)[:150]), "lay"
        return res
    res["places_laid"], res["places_other"] = place_report(n0)
    res["earlier_births"] = len(births)
    bd = {"record": rec, "lines": lines, "table": table, "at": len(lines) + 1}
    S["BASE"]["L"] = bd
    old = "OK" if g["answer"] == "OK" else "REFUSED"
    if old == "OK":
        ai = next((i for i, o in enumerate(olds) if o == n_prior + 1), None)
        act_rows = [x for x in [lrows[ai]] if ai is not None]
        if not act_rows:
            res["reason"], res["step"] = "the act row is not in the translated rows", "act row"
            return res
        r0 = act_row_fixed(act_rows[0], mp)
        res["asked_place"] = r0.get(PLACE_KEY, "")
        actor, opx, obj, tgt = r0["actor"], plain(r0["action"]), plain(r0.get("object")), plain_target(plain(r0.get("target")))
        if obj is None:
            res["reason"], res["step"] = "the act row of the translated rows carries no object", "act row"
            return res
        if tgt is None and r0.get("target") is not None and isinstance(plain(r0.get("target")), (list, tuple)):
            res["reason"], res["step"] = "the old target is a list of several things: no one target", "act row"
            return res
        tgt = tgt if tgt else obj
        names, lr_names = [g["op"], opx, obj, tgt], new_names(table, [act_row_fixed(x, mp) for x in actl])
    else:
        if not declared(g["op"]):
            res["reason"], res["step"] = "no founding declares the operation: both gates refuse it by form (LISTED AS SAME IN KIND, not compared)", "listed same in kind"
            return res
        o, t, why = draft_things(g["op"], r["act"].get("params"))
        if why:
            res["reason"], res["step"] = "the draft cannot be made: " + why, "draft"
            return res
        res["draft_source"], res["draft_missing"] = draft_basis(g["op"]), o is None          # (b) (c)
        actor, opx, obj, tgt = g["actor"], g["op"], o, t
        names, lr_names, res["variant"] = [opx, obj, tgt], [], "draft"
    out = ask_and_classify(res, g, "L", bd, actor, opx, obj, tgt, names, lr_names, old, params=r["act"].get("params"), payload=old_payload(r["act"], old))
    return out


def translate_later(C):
    """each later class's earlier rows and its own rows translated once; an earlier refused act's refusal row that holds no draft is given its draft (C), built from the act's own inputs: ('ok', lrows, olds, n_earlier_rows, log) or ('refused', reason)"""
    TR = {}
    for i, r in enumerate(C):
        gid = "c%03d" % i
        earlier = [row for rows in r["earlier"] for row in rows]
        try:
            orows = [jsonable(old_row(x)) for x in earlier + (r["act"]["rows"] if r["answer"] == "OK" else [])]
            k = 0
            for m, rows in zip(r["earlier_meta"], r["earlier"]):
                if m["answer"] != "OK" and rows and rows[0].get("action") == "op-refused" and "draft" not in (orows[k].get("payload") or {}):
                    if not declared(m["op"]):
                        raise RuntimeError("DRAFT-OF-AN-EARLIER-REFUSAL: no founding declares the operation %s" % m["op"])
                    o, t, why = draft_things(m["op"], m["params"])
                    if why:
                        raise RuntimeError("DRAFT-OF-AN-EARLIER-REFUSAL: " + why)
                    if o is None:
                        raise RuntimeError("DRAFT-OF-AN-EARLIER-REFUSAL: the act names no object (a coordinate missing): not laid as a draft row")
                    d = {"actor": m["actor"], "action": m["op"], "object": o}
                    if orows[k].get("rule_cited") is not None:
                        d["rule_cited"] = orows[k]["rule_cited"]
                    orows[k].setdefault("payload", {})["draft"] = d
                k += len(rows)
            lrows, olds, log = translate(orows, gid)
            TR[gid] = ("ok", lrows, olds, len(earlier), log)
        except Exception as e:
            TR[gid] = ("refused", str(e)[:300], None, len(earlier), None)
        if i % 50 == 0:
            print("translated %d of %d later classes" % (i, len(C)), flush=True)
    return TR


# ================================================================================================================ the runs and the reports
def gap_kind(r):
    """the KIND of a gap, by the result's class, step and reason (the kinds the first acts showed and each later one)"""
    c, why, st = r["class"], r.get("reason", ""), r.get("step", "")
    if c == "SAME":
        return None
    if c == "WAITS FOR THE READER, BY FORM":
        return "situation: a situation axis with no reading (waits for the reader)"
    if c == "NOT COMPARED":
        if st == "listed same in kind":
            return "listed: no founding declares the operation (SAME IN KIND, not compared)"
        return "not compared at step %s: %s" % (st or "?", why[:60])
    if c == "DEPARTURE":
        if why.startswith("placement (A)"):
            return "A: a name the kernel declares and the founding never births"
        if "old REFUSED, new ALLOW" in why:
            return "old REFUSED and new ALLOW"
        if "not-a-thing-of-the-axis" in why:
            ax = "actor" if "on the actor axis" in why else ("operation" if "on the operation axis" in why else "thing")
            return "no place: the %s is no thing of its axis (no placement: pre-flight ADD3 section 3)" % ax
        return "departure other: " + why[:60]
    if c == "HOLE":
        if r.get("founding_op") and r.get("scaffold_bore_object") and not r.get("kind_class_built", True):
            return "kind with no built class: the founding operation's new thing has no class (%s)" % r.get("kind_of_new_thing")
        return "D: no allowed region in force holds the act's point"
    return "other " + c


def counts_of(results, weight=True):
    c = collections.Counter()
    for r in results:
        c[r["class"]] += r["count"] if weight else 1
    return c


def same_two(results):
    c = collections.Counter()
    for r in results:
        if r["class"] == "SAME":
            c[r["same_kind"]] += r["count"]
    return c


def mending_lines(results, weight):
    """the four mendings of PART II-A counted, by operation (the acts of the groups of the first acts, or the classes of the later ones): (a) frame births and their kind link, (b) drafts by the reader, (c) drafts with the object missing, (d) the asked operation"""
    def n(r):
        return r["count"] if weight else 1

    def tally(rows, key):
        c = collections.Counter()
        for r in rows:
            c[key(r)] += n(r)
        return c
    unit = "acts" if weight else "classes"
    out = []
    fb = [r for r in results if r.get("frame_birth")]
    out.append("(a) FRAME BIRTHS (%s of an operation no founding declares whose births the copy holds, new thing born by the scaffold): %d; kind link laid / LISTED, by operation and class (old OK):" % (unit, sum(n(r) for r in fb)))
    for (op, kl, why, cl), v in sorted(tally(fb, lambda r: (r["operation"], r["kind_link"] or "-", r["kind_link_listed"][:90], r["class"])).items()):
        out.append("    %-14s link %-14s %-90s %-13s %d" % (op, kl, why or "", cl, v))
    rd = [r for r in results if r.get("draft_source") == "reader"]
    out.append("(b) DRAFTS OF A CODE OPERATION'S ACT BY PART I's READER (%s): %d, by operation and class:" % (unit, sum(n(r) for r in rd)))
    for (op, cl, st), v in sorted(tally(rd, lambda r: (r["operation"], r["class"], r["step"])).items()):
        out.append("    %-22s %-14s %-8s %d" % (op, cl, st, v))
    ms = [r for r in results if r.get("draft_missing")]
    out.append("(c) DRAFTS WITH THE OBJECT MISSING (%s): %d, by group, the old rule and the new answer side by side:" % (unit, sum(n(r) for r in ms)))
    for r in sorted(ms, key=lambda r: r["gid"]):
        out.append("    %s %-16s %s old %s %s | new %s %s | %s" % (r["gid"], r["operation"], ("acts %d" % r["count"]) if weight else "class", r["old_answer"], r["old_rule"] or "-", r["new_answer"], r["new_cite"], r["class"]))
    dd = [r for r in results if r.get("asked_op_basis") and r["asked_op_basis"] != "the row's word"]
    out.append("(d) THE ASKED OPERATION OF AN ALLOWED ACT where it is not the row's word (%s): %d, by executed operation and basis; 'neither' is LISTED:" % (unit, sum(n(r) for r in dd)))
    for (op, b, ao, cl), v in sorted(tally(dd, lambda r: (r["operation"], r["asked_op_basis"], r["asked_op"], r["class"])).items()):
        out.append("    %-22s %-24s asked %-26s %-13s %d" % (op, b, ao, cl, v))
    pa = [r for r in results if r.get("prior_axes")]
    out.append("(e) THE PRIOR-ACT AXES READ FROM THE ACT ROWS (PART III; %s with at least one axis read): %d; by axis, value read and class (the acts that read no such axis are not counted):" % (unit, sum(n(r) for r in pa)))
    for (ax, val, cl), v in sorted(tally([dict(r, _k=(ax, val)) for r in pa for ax, val in r["prior_axes"].items()], lambda r: (r["_k"][0], r["_k"][1], r["class"])).items()):
        out.append("    %-46s %-7s %-13s %d" % (ax, val, cl, v))
    return out


def place_lines(results, unit):
    """[SW6E-PIV-C] the places laid: the founding rows laid with a place detail by operation (rows, never acts), the places listed and refused, and the acts asked that name a place (carried on the result, not on the row that the decider is asked: loop.decide's own rows read an object as a name)"""
    laid = collections.Counter()
    other = collections.Counter()
    asked = collections.Counter()
    for r in results:
        for op, n in (r.get("places_laid") or {}).items():
            laid[op] += n
        for e in (r.get("places_other") or []):
            other[e.split(" ", 1)[0] + " " + e.split(" ")[1]] += 1
        if r.get("asked_place"):
            asked[r["operation"]] += 1
    return ["THE PLACE LAID (founding rows laid with the act's place as their object's one detail, rows by operation, over %s): %s" % (unit, ", ".join("%s %d" % kv for kv in sorted(laid.items())) or "none"),
            "  places listed or refused by the lay (entries by kind and operation): %s" % (", ".join("%s %d" % kv for kv in sorted(other.items())) or "none"),
            "  %s whose asked act names a place (carried on the result): %s" % (unit, ", ".join("%s %d" % kv for kv in sorted(asked.items())) or "none")]


def write_reports(out, first, later, none_later=()):
    os.makedirs(out, exist_ok=True)
    lines = []

    def P(s=""):
        lines.append(s)
    if first is not None:
        cf = counts_of(first)
        P("FIRST ACTS (%d groups, %d acts): " % (len(first), sum(cf.values())) + ", ".join("%s %d" % (k, cf[k]) for k in CLASSES))
        s2 = same_two(first)
        P("SAME AS TWO COUNTS: BOTH ALLOW %d, BOTH REFUSE %d" % (s2["BOTH ALLOW"], s2["BOTH REFUSE"]))
        for b in ("I", "II"):
            cb = counts_of([r for r in first if r["base"] == b])
            P("  base %s: " % b + ", ".join("%s %d" % (k, cb[k]) for k in CLASSES))
        P("BOTH REFUSE, the old rule and the new refusal's name side by side (groups):")
        for r in first:
            if r["class"] == "SAME" and r["same_kind"] == "BOTH REFUSE":
                P("  %s %-26s acts %4d  old %s %s | new %s %s" % (r["gid"], r["operation"], r["count"], r["old_answer"], r["old_rule"] or "-", r["new_answer"], r["new_cite"]))
        ref = [r for r in first if r["old_answer"] != "OK"]
        P("THE REFUSED FIRST ACTS ASKED BY THEIR DRAFT: %d groups, %d acts: " % (len(ref), sum(r["count"] for r in ref)) + ", ".join("%s %d" % (k, v) for k, v in sorted(counts_of(ref).items())))
        P("THE BIRTH SCAFFOLD (first acts), TWO COUNTS: (1) the acts of the %d founding operations whose object the scaffold bore: %d; (2) the other acts whose object the scaffold bore, by operation: %s" % (
            len(S.get("founding", {})), sum(r["count"] for r in first if r["founding_op"] and r["scaffold_bore_object"]),
            ", ".join("%s %d" % (k, v) for k, v in sorted(collections.Counter({r["operation"]: r["count"] for r in first if (not r["founding_op"]) and r["scaffold_bore_object"]}).items())) or "none"))
        P("kind links laid (founding operation, kind class built): " + (", ".join("%s %d" % (k, v) for k, v in sorted(collections.Counter({r["operation"]: r["count"] for r in first if r["kind_link"]}).items())) or "none"))
        for l in place_lines(first, "groups"):
            P(l)
        for l in mending_lines(first, True):
            P(l)
        P("THE FIRST ACTS NOT SAME, BY KIND:")
        kc = collections.Counter()
        for r in first:
            k = gap_kind(r)
            if k:
                kc[k] += r["count"]
        for k, n in kc.most_common():
            P("  %5d  %s" % (n, k))
        P("NOT COMPARED BY STEP (acts): " + "; ".join("%s %d" % (st or "-", n) for st, n in sorted(collections.Counter({st: sum(r["count"] for r in first if r["class"] == "NOT COMPARED" and r["step"] == st) for st in set(r["step"] for r in first if r["class"] == "NOT COMPARED")}).items())))
        with gzip.open(os.path.join(out, "RESULTS-FIRST.json.gz"), "wt") as fh:
            json.dump(first, fh)
        with open(os.path.join(out, "GAPS-FIRST.tsv"), "w") as fh:
            fh.write("gid\toperation\tbase\tacts\told answer\told rule\tclass\tkind\treason\n")
            for r in first:
                k = gap_kind(r)
                if k:
                    fh.write("\t".join(str(x).replace("\t", " ") for x in (r["gid"], r["operation"], r["base"], r["count"], r["old_answer"], r["old_rule"], r["class"], k, r["reason"])) + "\n")
    if later is not None:
        cl = counts_of(later, weight=False)
        nw = len(none_later)
        P("LATER CLASSES (%d with a world, %d with none): " % (len(later), nw) + ", ".join("%s %d" % (k, cl[k] + (nw if k == "NOT COMPARED" else 0)) for k in CLASSES))
        P("  SAME as two counts (classes): BOTH ALLOW %d, BOTH REFUSE %d" % (sum(1 for r in later if r["same_kind"] == "BOTH ALLOW"), sum(1 for r in later if r["same_kind"] == "BOTH REFUSE")))
        P("  NOT COMPARED BY STEP (classes): " + "; ".join("%s %d" % (st or "-", n) for st, n in sorted(collections.Counter(r["step"] for r in later if r["class"] == "NOT COMPARED").items())) + "; no world %d" % nw)
        P("THE BIRTH SCAFFOLD (later classes), TWO COUNTS: (1) classes of the founding operations whose object the scaffold bore: %d; (2) the other classes whose act object the scaffold bore, by operation: %s" % (
            sum(1 for r in later if r["founding_op"] and r["scaffold_bore_object"]), ", ".join("%s %d" % (k, v) for k, v in sorted(collections.Counter(r["operation"] for r in later if (not r["founding_op"]) and r["scaffold_bore_object"]).items())) or "none"))
        kc = collections.Counter(gap_kind(r) for r in later if gap_kind(r))
        kc["no world: no world of the class is first seen at 276 rows on the production founding, or every world has a gap"] += nw
        for l in place_lines(later, "classes"):
            P(l)
        for l in mending_lines(later, False):
            P(l)
        P("THE LATER CLASSES NOT SAME, BY KIND:")
        for k, n in kc.most_common():
            P("  %5d  %s" % (n, k))
        P("THE LATER ACTS ON A NEW THING THAT READ 'NOT A THING OF THE AXIS' (no placement), counted apart: %d classes" % sum(1 for r in later if (gap_kind(r) or "").startswith("no place")))
        with open(os.path.join(out, "GAPS-LATER.tsv"), "w") as fh:
            fh.write("gid\toperation\tbase\told answer\told site\tclass\tkind\tstep\treason\n")
            for r in later:
                k = gap_kind(r)
                if k:
                    fh.write("\t".join(str(x).replace("\t", " ") for x in (r["gid"], r["operation"], r["base"], r["old_answer"], r["old_site"], r["class"], k, r["step"], r["reason"])) + "\n")
            for i, (k, gapped) in enumerate(none_later):
                fh.write("\t".join(("n%03d" % i, k[0], "-", k[1], k[2], "NOT COMPARED", "no world", "no world", "every world of the class has a gap or a cut payload" if gapped else "no world of the class is first seen at 276 rows on the production founding")) + "\n")
        with gzip.open(os.path.join(out, "RESULTS-LATER.json.gz"), "wt") as fh:
            json.dump(later, fh)
    with open(os.path.join(out, "COUNTS.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def a0_census(out):
    """A0: for each creating operation (founding word mints or mints_from), the kind of its new thing, that kind's class in the copy, whether the two sets OBJ.<kind> and TGT.<kind> list the kind class; the operations with a name template and no founding word, LISTED APART"""
    copy_state()
    rec = S["copy"].base
    kc = rec.kind_classes()
    idx = S["copy"].index()
    lines = ["A0 census: the creating operations of the pack by their definitions' founding word (mints, mints_from: archi :11822 (9)); the kind classes of the copy (%d): %s" % (len(kc), ", ".join(sorted(kc))), ""]
    lines.append("operation\tfounding word\tkind of the new thing\tkind class in the copy\tOBJ.<kind> lists it\tTGT.<kind> lists it")
    for op, (kind, word) in sorted(S["founding"].items()):
        cls = kind_class_of(kind, rec)
        lists = {}
        for pre in ("OBJ", "TGT"):
            lists[pre] = any(t[0] == "member" and t[1].startswith("%s.%s" % (pre, kind)) and t[3] == cls for t in idx) if cls else False
        lines.append("%s\t%s\t%s\t%s\t%s\t%s" % (op, word, kind, cls or "NONE: LISTED by kind", lists["OBJ"], lists["TGT"]))
    apart = [n for n, d in sorted(S["defs"].items()) if d.get("object_derive") and "mints" not in d and "mints_from" not in d]
    lines += ["", "LISTED APART (a name template, object_derive, and no founding word): %d operations: %s" % (len(apart), " ".join(apart))]
    lines += ["", "operations that found a thing: %d (mints %d, mints_from %d)" % (len(S["founding"]), sum(1 for v in S["founding"].values() if v[1] == "mints"), sum(1 for v in S["founding"].values() if v[1] == "mints_from"))]
    lines += ["", "(a) THE FRAME CREATING OPERATIONS: the copy's own births by each CREATE- word that no founding declares, and the class their kind links enter (read from the copy):", "operation\tbirths\twith a kind link\tclasses entered\tthe class a frame birth is laid into"]
    rec0 = S["copy"].base
    for op, (cl, n, linked) in sorted(frame_classes().items()):
        if op in S["founding"] or op == "CREATE-RELATIONSHIP":
            continue
        k, why = frame_kind_class(op, rec0)
        lines.append("%s\t%d\t%d\t%s\t%s" % (op, n, linked, ", ".join("%s %d" % kv for kv in sorted(cl.items())) or "none", k or why))
    lines += ["", "(b) THE CODE OPERATIONS AS PART I's READER GIVES THEM (first registration in file order), the object and the target slot, and whether the pack's definition names an object:", "operation\tobject slot\ttarget slot\tpack names an object"]
    _load()
    for reg in rs.codereg.read():
        first = code_reg(reg["op"]) if reg["op"] is not None else None
        if first is None or (first["file"], first["line"]) != (reg["file"], reg["line"]):
            continue
        dd = S["defs"].get(reg["op"]) or {}
        lines.append("%s\t%s\t%s\t%s" % (reg["op"], reg["object"], reg["target"][:2], bool(dd.get("object_const") or dd.get("object_param") or dd.get("object_derive"))))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "A0-census-creating.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def inputs_census(out):
    """A0 and A1 (i), (ii), (iv) of PART IN-1 over EVERY recorded act of the kept recording (all depths): (1) the call's keys against the definition's declared inputs, and the old rows' payload keys against both (declared / carried but undeclared / the old gate's own bookkeeping);
    (2) the required inputs by definition, and the acts that lack one with the old gate's answer; (3) every act's rows laid against the BASE I table, read back by the chain's reader: laid, listed by reason, read-back failures. Writes A0-census-inputs.txt, A1-inputs-census.txt and A1-undeclared-by-operation.tsv."""
    copy_state(boot=False)
    tab, at = S["BASE"]["I"]["table"], S["BASE"]["I"]["at"]
    D = S["defs"]
    key_n, row_n = collections.Counter(), collections.Counter()
    per = collections.defaultdict(lambda: collections.Counter())
    undecl = collections.defaultdict(collections.Counter)
    miss = collections.Counter()
    why = collections.Counter()
    acts = laid_n = carried_n = listed_n = rb_bad = unreadable = 0
    rb_ex = []
    for mod, bi, A, pb, W, W2 in iter_blocks(CFG["recorded"]):
        for a, pl in zip(A, pb):
            d = json.loads(pl)
            op, P = d["op"], d.get("params")
            acts += 1
            P = P if isinstance(P, dict) else {}
            decl = (D.get(op) or {}).get("params") or {}
            for k in P:
                key_n["call keys of an operation that has a definition" if op in D else "call keys of an operation with no definition"] += 1
                if op in D:
                    key_n["  declared (a key of the definition's params)" if k in decl else "  undeclared"] += 1
            for r in d.get("rows") or []:
                try:
                    pay = unrepr(r.get("payload"))
                except Exception:
                    unreadable += 1
                    continue
                for k in (pay if isinstance(pay, dict) else {}):
                    row_n["declared input of the operation" if k in decl else ("carried by the call, no declared input" if k in P else "the old gate's own bookkeeping")] += 1
            r = lay_inputs(op, P, d.get("actor") or "x", "obj-x", "obj-x", tab, at)
            carried_n += len(r["carried"])
            laid_n += len(r["laid"])
            listed_n += len(r["listed"])
            for _k, w in r["listed"]:
                why[re.sub(r"\d+", "N", w)[:80]] += 1
            for k in r["undeclared"]:
                undecl[op][k] += 1
            if r["missing"]:
                miss[(op, a[4], a[5] or "-", (a[6] or "-").rsplit("/", 1)[-1])] += 1
            if not r["readback"]["ok"]:
                rb_bad += 1
                if len(rb_ex) < 5:
                    rb_ex.append((op, r["readback"]["defects"][:2]))
    req_defs = {o: [k for k, v in (d.get("params") or {}).items() if v == "required"] for o, d in D.items() if d.get("params")}
    opt = sum(1 for d in D.values() for v in (d.get("params") or {}).values() if v != "required")
    a0 = ["A0 census (PART IN-1), by command over the kept recording %s and the copy %s" % (CFG["recorded"], CFG["copy"]), "",
          "THE ACTS: %d recorded acts (every depth); definitions in the pack: %d; definitions that hold params: %d" % (acts, len(D), len(req_defs)), "",
          "THE KEYS OF THE CALLS, against each definition's declared inputs (a key of its params; the record's declare-input rows name the same set, read by landings()):"] + ["  %7d  %s" % (n, k) for k, n in sorted(key_n.items())] + [
          "", "THE KEYS OF THE OLD ROWS' PAYLOADS (%d payloads unreadable):" % unreadable] + ["  %7d  %s" % (n, k) for k, n in sorted(row_n.items())] + [
          "", "THE REQUIRED INPUTS: %d definitions hold params; %d of them hold a required input; %d required inputs; %d other (optional) inputs" % (len(req_defs), sum(1 for v in req_defs.values() if v), sum(len(v) for v in req_defs.values()), opt),
          "THE OLD GATE'S SITE THAT REFUSES A REQUIRED INPUT MISSING (read by command): src/awigos/kernel/gate.py:1908-1916: for each declared param marked required, a value of None or '' is refused AR-2, 'nonconforming call: parameter ... required for <op>', BEFORE the handler runs; src/awigos/kernel/opdefs.py:1664-1665 (a comment on _param_is_supplied) says the same.",
          "THE ACTS THAT LACK A REQUIRED INPUT (value None, empty or absent), by operation, old answer, old rule, old site: %d acts" % sum(miss.values())] + ["  %5d  %s" % (n, " | ".join(k)) for k, n in miss.most_common(40)]
    with open(os.path.join(out, "A0-census-inputs.txt"), "w") as fh:
        fh.write("\n".join(a0) + "\n")
    a1 = ["A1 (i), (ii), (iv): every recorded act, its rows laid against the base I table (the names it needs: the copy's), read back by the written form's own reader", "",
          "acts %d; declared inputs carried by the calls %d; LAID as the one detail of a row %d; LISTED, not laid %d (laid + listed = carried: %s); read-back failures %d" % (acts, carried_n, laid_n, listed_n, "yes" if laid_n + listed_n == carried_n else "NO", rb_bad),
          "examples of read-back failures: %s" % (rb_ex or "none"), "", "WHY LISTED (counts of inputs):"] + ["  %7d  %s" % (n, w) for w, n in why.most_common()] + ["", "undeclared keys: %d in %d operations (the file A1-undeclared-by-operation.tsv)" % (sum(sum(c.values()) for c in undecl.values()), len(undecl))]
    with open(os.path.join(out, "A1-inputs-census.txt"), "w") as fh:
        fh.write("\n".join(a1) + "\n")
    with open(os.path.join(out, "A1-undeclared-by-operation.tsv"), "w") as fh:
        fh.write("operation\tundeclared key\tacts\n")
        for op in sorted(undecl):
            for k, n in sorted(undecl[op].items(), key=lambda kv: (-kv[1], kv[0])):
                fh.write("%s\t%s\t%d\n" % (op, k, n))
    print("\n".join(a0[:12] + [""] + a1[:4]))


def write_pairs(out, first, later):
    """[SW6E-P0C, re-keyed from SW6E-P0B R1] BOTH-REFUSE-PAIRS.tsv: the both-REFUSE acts that no list names as one law, grouped by the pair's key (the old gate's site, the new cite, the axis that the new refusal names) with the count of each; the first run and the later run apart. The new refusal's detail stays on each act's own line. archi accepts a key by one entry of LISTED_PAIRS."""
    rows = collections.OrderedDict()
    for run, res in (("FIRST", first or []), ("LATER", later or [])):
        for r in res:
            if r.get("same_kind") == NOT_LISTED_PAIR:
                k = (run, r.get("old_site") or "(none)", r.get("new_cite") or "", r.get("new_axis") or "-")
                rows[k] = rows.get(k, 0) + r["count"]
    with open(os.path.join(out, "BOTH-REFUSE-PAIRS.tsv"), "w", encoding="utf-8") as fh:
        fh.write("run\told site\tnew cite\tnew axis\tacts\n")
        for (run, s, c, a), n in sorted(rows.items(), key=lambda kv: (kv[0][0], -kv[1], kv[0][1], kv[0][2], kv[0][3])):
            fh.write("%s\t%s\t%s\t%s\t%d\n" % (run, s, c, a, n))
    return rows


def write_kind_reads(out, first, later):
    """[SW6E-P0B R2, variant B] KIND-READ-FROM-GENERATOR.tsv: the acts whose object or target no kind set holds at the line, read by the current reading (thing_kinds, exactly as at the base), grouped by run, operation and thing (axis:name): the count for archi's kind rows."""
    rows = collections.OrderedDict()
    for run, res in (("FIRST", first or []), ("LATER", later or [])):
        for r in res:
            for item in (r.get("kind_read") or "").split(";"):
                if item:
                    k = (run, r.get("operation") or "", item)
                    rows[k] = rows.get(k, 0) + r["count"]
    with open(os.path.join(out, "KIND-READ-FROM-GENERATOR.tsv"), "w", encoding="utf-8") as fh:
        fh.write("run\toperation\tthing (axis:name)\tacts\n")
        for (run, op, item), n in sorted(rows.items(), key=lambda kv: (kv[0][0], -kv[1], kv[0][1], kv[0][2])):
            fh.write("%s\t%s\t%s\t%d\n" % (run, op, item, n))
    return rows


def run_first(out, only=None):
    copy_state()
    G = group_first(CFG["recorded"])
    if only:
        G = [g for g in G if g["gid"] in only]
    t0 = time.time()
    R = [process_first(g) for g in G]
    R = [{k: v for k, v in r.items()} for r in R]
    print("first acts: %d groups in %d s" % (len(R), time.time() - t0), flush=True)
    write_reports(out, R, None)
    write_inputs(out, "FIRST")
    write_pairs(out, R, [])
    write_kind_reads(out, R, [])
    return R


def run_later(out, limit=None):
    copy_state()
    C, none = later_class_worlds(CFG["recorded"])
    if limit:
        C = C[:limit]
    TR = translate_later(C)
    R = []
    for i, r in enumerate(C):
        gid = "c%03d" % i
        try:
            R.append(process_later(gid, r, TR[gid]))
        except Exception as e:
            R.append(dict(new_result({"gid": gid, "op": r["op"], "actor": "-", "answer": r["answer"], "rule": r["rule"], "site": r["site"]}, r["base"]), reason="the pass failed on this class: %s %s" % (type(e).__name__, str(e)[:120]), step="pass"))
        S["BASE"].pop("L", None)
    write_reports(out, None, R, none)
    write_inputs(out, "LATER")
    write_pairs(out, [], R)
    write_kind_reads(out, [], R)
    return R


def configure(a):
    out = a["out"]
    CFG.update(copy=a["copy"], recorded=a.get("recorded"), out=out, work=a.get("work") or os.path.join(os.path.dirname(os.path.abspath(out)), "scratch-sw6e-work"),
               combined=a.get("combined") or os.path.join(os.path.dirname(os.path.abspath(a["copy"])), "run", "COMBINED-TABLE.txt"),
               h1=a.get("h1"), ky1=a.get("ky1"), bootrows=a.get("bootrows"))          # [SW6E-P5I] None: held_tables() makes the run's own H1 and KY1 tables at first use
    os.makedirs(CFG["work"], exist_ok=True)


# PART IN-1 adds the mode `inputs` (the census of the declared inputs of every recorded act, laid and read back): python3 -I tools/constitution/sw6e_comparison.py inputs --copy DIR --recorded DIR --out DIR. It is not in the module's usage text: the pin of
# tests/test_awigos_sw6e_the_comparison_as_a_kept_tool.py reads the usage for the three commands a0, first and later.
def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, a, i = argv[1], {}, 2
    while i < len(argv):
        a[argv[i].lstrip("-")] = argv[i + 1]
        i += 2
    configure(a)
    _load()
    if cmd == "a0":
        a0_census(a["out"])
    elif cmd == "inputs":
        inputs_census(a["out"])
    elif cmd == "first":
        run_first(a["out"], set(a["only"].split(",")) if a.get("only") else None)
    elif cmd == "later":
        run_later(a["out"], int(a["limit"]) if a.get("limit") else None)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
