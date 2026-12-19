#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary (a standard-library post-step that reads the reordered copy of a candidate (its row lines, its names table and the ORDER.txt that states the cut between the creator's rows and the writer's), writes a COPY with ONE row inserted at the cut,
# the oath row (the end seal), by which the creator ends installation and the OS's body takes the recording office, carrying the hash of the whole creator's block, renumbers every later id by one map (a thing's id is the position of its birth row) and changes no other byte of any row; it opens no file of the record, edits no driver, no checker and no other build's tool, builds no chain and signs nothing). NON-GOAL: no offensive capability. Validate by reading and by running its module. Full declaration: SCOPE-STATEMENT.md.
"""oath_row.py - THE END SEAL BORN AT THE CUT (AWIG-OR1; design/79 v0.35 section 4 step 6, L1, L3, L5, L6; archi's countersign of CC4 :9556 (1) and :9585 (4); mtr :9590 (2)).

    python3 -I tools/refound/oath_row.py DIR --out OUT [--rowcheck] [--plants] [--pack PATH] [--ledger PATH] [--op NAME] [--office NAME] [--body NAME] [--creator NAME] [--blobs DIR ...] [--actor-map NAME] [--owner-name NAME] [--z-actors NAME,...] [--cite-map]

DIR is the OUT folder of tools/refound/genesis_order.py (CC4): candidate-founding.lines, candidate-names.tsv, blobs/ and ORDER.txt. OUT gets the COPY (candidate-founding.lines, candidate-names.tsv, blobs/) and OATH.txt, MAP.tsv, COUNT.txt, CHECKS.txt, INPUTS.txt. The input is never written. --blobs names a folder where the start seal's payload file stands when the candidate copy does not carry it (the driver run's own blobs/); it may be given more than once.

THE ROW. One row is inserted at the cut ORDER.txt states (after the last z row, before the first y row; the words 'no oath row in the input'). It is the END SEAL: the creator's one act, which ends its own power (L6) and by which the writer takes office (L5).
It is written in the form of the copy's other creator rows (8 pieces: actor, action, object, target, rule cited, then the three times; no payload), every piece an id or a time read off the copy, one hash, no word of text:
    actor    the CREATOR: the actor of the creator's rows as CC4 reads them (the actor that holds most of the z rows; the census is written to OATH.txt); --creator names another
    action   the operation the copy declares for a creator's assertion of a thing (default CREATE-INFO); the copy declares no operation 'take the recording office' (RAISED), so the tool names the one it finds; --op names another
    object   the recording office: a NEW thing born by this row, its id the row's own line position (K04 single-writer-lock counts the entities that hold it); its one name is added to the names table.
             The object's one DETAIL is the BLOCK'S HASH, sha256:<hex>, in the form of the blob rows (an object with a sha256 detail)
    target   the body: the thing named SYSTEM (the pack's SYSTEM, one thing, mtr :9539 (2)), which takes the office (R14: the third involved thing)
    cite     the sealing row's form (L3): the thing named event-store
    times    the three marks of the row just before the cut (the copy's form), unchanged
THE HASH (L1). The hash is over the WHOLE creator's block: the rows from the start seal (line 1) to the row before the end seal, each row as written in the copy (its head, and a tab and its payload slot when it has one, no new line), as a LIST of those strings,
under the START SEAL'S hash scheme: the tool reads the scheme from the start seal's payload (digest sha256, encoding canonical-bytes-v1, form sha256:<hex>), runs the scheme's known answer through src/awigos/kernel/canonical.py (the estate's one serializer, loaded by path, never edited) and refuses by name when it fails.
The owner's key over the end seal is his own order, a one-way door, and is not written. The body's reading of the hash at waking is not this tool's.
THE ACTOR MAP (option --actor-map, default OFF; off, every byte of every file is as without it; archi :9630 (2) (3), mtr :9632 (4)). --actor-map PC_RUNTIME maps ONE actor to the owner over EVERY row of the copy, z and y: the creator is ONE actor, the first owner, the human who runs the installation, and the installer program is its instrument and no actor of the record.
The owner's id is the actor of the sealing row (the first row names its asserter). Only the ACTOR column (piece 1) changes, only where it holds the old id; the era is read by position (before the cut the creator's assertions, after it the owner's acts). The map is written whole as DEPARTURE.tsv (design/81 section 7), the old name on no row as an actor.
A row whose actor is neither the old actor nor the owner is LISTED (NOT-MAPPED-ACTORS.tsv) and never mapped. The end seal's actor is then the owner (the creator), and its hash is over the block AFTER the map. Z-HELD-PACK-DRAFTS.tsv lists the old pack's own drafts that stay in z and the install-time rows that name them (mtr :9662).
With the map on and --rowcheck, the row checker is run over the input and over the copy; every refusal over the copy is a line of LISTED-REFUSALS.tsv (those the input has too are CC4's declared exceptions; the others are for mtr's word, owned by RG1 or CC4), never a third actor.
TWO MORE OPTIONS ON THE MAP (default OFF, each needs --actor-map; off, the files are byte-equal to the tool without them; mtr :9667 (2), :9672 (4); archi :9630 (2), L3):
  --z-actors SYSTEM,...   the actors whose rows BEFORE THE CUT become the creator too (every z row's actor is the creator, :9630 (2)); the same actors' rows after the cut stay as they are.
  --cite-map              ONE CITE MAP, the era read by POSITION (mtr :9700, RAISE-12; L3): every row before the cut cites the sealing row's written form and nothing else; a row AFTER the cut that cites the sealing form (the 69 old drafts' own rows, moved into y by CC4) cites CAP-IS-LAW, the decided rule in force over drafting, as RG1 writes the owner's drafts' rows. The old cite of each row is a column of DEPARTURE.tsv. Every other cite after the cut is kept.
With either option DEPARTURE.tsv gains the columns kind, old_cite and new_cite and lists every row any map changed, written whole; with them the last column is old_actor_id, the id of the row's old actor as the input writes it (two things can carry one name). The kinds: actor, cite (before the cut), cite-law (after the cut: the sealing form to CAP-IS-LAW), family-resolve (the actor field named an INFORMATION thing that carries the owner's name; see below), joined by '+'.
  FAMILY RESOLVE (mtr :9700; W22, A01, word 24; with --z-actors or --cite-map): an actor field resolves in the ACTOR family only. A thing named like the owner that is not an actor (born by something other than CREATE-ACTOR, e.g. CREATE-INFO) is no actor and no second identity of the owner: every row that uses it as its ACTOR, before or after the cut, gets the owner actor and is listed (kind family-resolve, the old id in the last column). The thing itself stays as information; no row about the thing changes.
  --z-actors ALL          the position-keyed form (mtr :9687, archi :9630 (2), L6): EVERY row before the cut gets the creator as its actor, whatever its old actor and whatever that actor is named; no name is read. ALL stands alone (not with other names). The rows after the cut keep their actors.
  THE SYSTEM's ACTS (with --actor-map, no option; SW6E-PG4, archi board :12213 (3), :12224): a row AFTER THE CUT whose operation the law VIEWS-ARE-THE-SYSTEMS gives to the SYSTEM alone, and whose actor the maps above made the owner, acts as the thing SYSTEM (the body, the oath row's target) and not as the owner: no user, the owner included, writes a view; the founding's view rows are the system's acts. The operations are READ from the law's text in the pack (--pack): the operation names the text states that the copy's rows carry as their action; never a typed list, so a law that names another operation gives another set. Only the actor column changes, never a row of another actor (it stays LISTED), never a row before the cut (the creator's assertions; counted in the report). DEPARTURE.tsv lists them (kind system-act with --z-actors or --cite-map). The block hash is over rows before the cut and is unchanged.
SECOND-OWNER.tsv (with --actor-map): every thing that carries the owner's NAME other than the owner (the owner is the actor of the sealing row, never read from the name): its id, its birth row (old and new line), what the birth row makes it, and the rows it acts on.
THE MAP OF IDS. A thing's id is the position of its birth row, so one inserted row moves the id of every thing born at or after the cut by one. ONE map, old id to new id, written whole to MAP.tsv; every id in pieces 1 to 5 of every row is replaced by it and nothing else in any row changes. A row of the block names no id born at or after the cut (L24), so the block's rows, and so the hash, are the same in the input and in the copy.

THE CHECKS (each can fail; the plants prove it; exit 0 when (i) to (v) hold, 1 when one fails, 2 when it cannot run, 3 bad arguments):
  (i)   THE ONE ROW: exactly one oath row, at the cut; its actor the creator, its cite the sealing row's form, its object born by it, named and carrying the hash, its target the body; a second oath row is refused by name before any copy is made;
  (ii)  THE SAME ROWS: under the inverse of the map, the copy less its oath row equals the input row for row; the map is injective; the names equal under it, plus the one;
  (iii) THE CUT READ: the input's z rows and y rows are told apart by an INDEPENDENT reading (genesis_order.analyse run over the input, never edited) and that reading agrees with the cut of ORDER.txt; in the copy every row before the oath row is a z row and every row after it a y row;
        no row after the oath row cites the sealing form or no rule; the row checker (tools/foundation/row_check.py, RUN only, with --rowcheck) over the copy refuses the very rows it refuses over the input (moved by the cut), reads the same worked region cases (0 red), and reads the oath row as a creator's assertion that refuses nothing;
  (iv)  THE INPUT UNCHANGED: sha256 of the input rows, names and ORDER.txt before and after;
  (v)   THE BLOCK HASH: the hash in the oath row equals the hash recomputed from the first rows of the copy as written to disk, under the scheme read from the start seal.
  PLANTS (with --plants, each on a copy in memory): 1 the oath row placed one row early (before the last z row); 2 a second oath row (the tool run over its own output); 3 one reference left un-remapped; 4 one row of the block changed after the hash was taken. Each must be named red.
"""

import sys

sys.dont_write_bytecode = True

import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


LF = _load("awigos_or1_line_form", os.path.join(HERE, "line_form.py"))
if REPO not in sys.path:                    # loaded by its path under the isolated switch: the repository root on the path (as tools/refound/df1_value_check.py does)
    sys.path.insert(0, REPO)
from tools.constitution import births as BR          # AWIG-SW6E PART M1A: the births of a record, their era and their place, are the one module's (design/88 [L2], [L4])
GENESIS_PATH = os.path.join(HERE, "genesis_order.py")
ROWCHECK_PATH = os.path.join(REPO, "tools", "constitution", "row_check.py")
CANONICAL_PATH = os.path.join(HERE, "canonical_form.py")          # BUILD 3A PART 2: the serializer as a module of the new constitution (its output bytes are the old module's)
PACK_DEFAULT = os.path.join(REPO, "src", "awigos", "founding", "founding-pack.json")
LEDGER_DEFAULT = os.path.join(REPO, "planning", "method", "AWIG-DERIVATION-LEDGER-v0.20-2026-11-06.tsv")

ID_RE = re.compile(LF.ID_PATTERN)
SEAL_NAME = "event-store"        # NOTE[OR1] the sealing row is the event-store row (archi :9556 (2); row_check SEAL_NAME)
BODY_NAME = "SYSTEM"             # NOTE[OR1] the body is the pack's SYSTEM, one thing (mtr :9539 (2)); it is the row's TARGET, the thing that takes the office (mtr :9590 (2), archi :9585 (4))
HASH_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
SCHEME_DIGEST, SCHEME_ENCODING = "sha256", "canonical-bytes-v1"          # NOTE[OR1] the start seal's hash scheme as the pack's sealing row declares it; any other is refused by name
OP_NAME = "CREATE-INFO"          # NOTE[OR1] the copy declares no operation 'take the recording office': the creator's assertion of a thing is CREATE-INFO; RAISED, --op changes it, no code changes
OFFICE_NAME = "recording-office"  # NOTE[OR1] the one name the oath row adds; RAISED, --office changes it
LAW_NAME = "CAP-IS-LAW"          # NOTE[OR1] mtr :9700 (RAISE-12): the decided rule in force over drafting; a drafting row after the cut cites it (L3, RG1's READ-BACK form)
CUT_RE = re.compile(r"THE CUT: after new line (\d+) \(the last z row\) and before new line (\d+) \(the first y row\)\. no oath row in the input")


class Refused(ValueError):
    """The tool cannot run or a plant is refused: .name is the check's name, the message the reason."""

    def __init__(self, name, msg):
        ValueError.__init__(self, "%s: %s" % (name, msg))
        self.name = name


def base(piece):
    return piece.partition(":")[0]


def sha_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- reading
class Cand:
    """Rows as pieces and payload slot, line order; names id -> name."""

    def __init__(self, heads, slots, names):
        self.heads, self.slots, self.names = heads, slots, names
        self.n = len(heads)


def read_candidate(d):
    with open(os.path.join(d, "candidate-founding.lines"), encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    heads, slots = [], []
    for n, ln in enumerate(lines, 1):
        head, tab, slot = ln.partition("\t")
        p = head.split(" ")
        if len(p) != 8:
            raise Refused("form-not-8-pieces", "line %d holds %d pieces: the creator's form is 8 (a sealed row of 12 is the writer's)" % (n, len(p)))
        heads.append(p)
        slots.append(slot if tab else None)
    names = {}
    with open(os.path.join(d, "candidate-names.tsv"), encoding="utf-8") as fh:
        for ln in fh.read().split("\n"):
            if ln:
                i, _, nm = ln.partition("\t")
                names[i] = nm
    return Cand(heads, slots, names)


def read_cut(order_text):
    """-> N, the number of rows before the cut (the last z row's new line). NOTE[OR1] the cut is READ from ORDER.txt, never a literal."""
    m = CUT_RE.search(order_text)
    if not m:
        raise Refused("cut-unreadable", "ORDER.txt does not hold 'THE CUT: after new line N (the last z row) and before new line N+1 (the first y row). no oath row in the input'")
    a, b = int(m.group(1)), int(m.group(2))
    if b != a + 1:
        raise Refused("cut-unreadable", "ORDER.txt's cut names lines %d and %d, which are not next to each other" % (a, b))
    return a


def births(cand):
    """id -> index of the first row whose object (before its detail) is the id: the one module's reading (tools/constitution/births.py)."""
    return BR.first_births(BR.object_of(p[2]) for p in cand.heads)


def resolve(cand, born, name, cut, what):
    """The one id of a name, born before the cut. A name with no id, two ids or a birth at or after the cut is refused by name."""
    ids = [i for i, nm in cand.names.items() if nm == name]
    if not ids:
        raise Refused("name-unresolved", "%s: no thing is named %s" % (what, name))
    if len(ids) > 1:
        raise Refused("name-ambiguous", "%s: %d things are named %s (%s)" % (what, len(ids), name, ", ".join(ids)))
    i = ids[0]
    if i not in born:
        raise Refused("name-unborn", "%s: %s (%s) has no birth row" % (what, name, i))
    if BR.era(born[i], cut) == BR.ERA_Y:
        raise Refused("name-unborn", "%s: %s (%s) is born at line %d, not before the cut (line %d)" % (what, name, i, BR.position(born[i]), BR.position(cut)))
    return i


class Spec:
    """The ids the oath row is made of, read from the copy."""


def creator_census(cand, cut):
    """-> [(actor id, rows)] over the z rows (the rows before the cut), most rows first. NOTE[OR1] the creator is the actor of the creator's rows as CC4 reads them: the actor that holds most of them."""
    cnt = {}
    for k in BR.era_rows(cand.n, cut, BR.ERA_Z):
        cnt[cand.heads[k][0]] = cnt.get(cand.heads[k][0], 0) + 1
    return sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))


def read_spec(cand, born, cut, op=OP_NAME, office=OFFICE_NAME, body=BODY_NAME, creator=None, creator_id=None):
    if any(nm == office for nm in cand.names.values()):
        # PLANT 2 / A2 (i): the copy already holds the thing the oath row births
        k = next(BR.position(born[i]) for i, nm in cand.names.items() if nm == office and i in born)
        raise Refused("oath-row-stands-already", "the thing %s is born at line %d: the copy holds an oath row, and a second is refused" % (office, k))
    S = Spec()
    S.body = resolve(cand, born, body, cut, "the body")
    S.op = resolve(cand, born, op, cut, "the operation")
    S.seal = resolve(cand, born, SEAL_NAME, cut, "the sealing row's form")
    S.census = creator_census(cand, cut)
    S.how = "the creator, the actor that holds most of the z rows"
    if creator_id is not None:          # NOTE[OR1] with the actor map the creator is the owner, the actor of the sealing row (archi :9630 (1), mtr :9632 (4))
        if creator_id not in born or BR.era(born[creator_id], cut) == BR.ERA_Y:
            raise Refused("name-unborn", "the creator (%s) is not born before the cut" % creator_id)
        S.creator = creator_id
        S.how = "the owner: the actor of the sealing row (the creator is one actor, the first owner; the installer program is its instrument)"
    elif creator is not None:
        S.creator = resolve(cand, born, creator, cut, "the creator")
    else:
        if not S.census:
            raise Refused("creator-unreadable", "no row stands before the cut: the creator cannot be read")
        if len(S.census) > 1 and S.census[0][1] == S.census[1][1]:
            raise Refused("creator-ambiguous", "two actors hold the same number of z rows (%s, %s): name the creator with --creator" % (S.census[0][0], S.census[1][0]))
        S.creator = S.census[0][0]
    S.office, S.opname, S.bodyname = office, op, body
    S.creatorname = cand.names.get(S.creator, S.creator)
    if cut < 1:
        raise Refused("cut-unreadable", "the cut stands before the first row")
    S.times = cand.heads[cut - 1][5:8]          # NOTE[OR1] the times are those of the row just before the cut: the form read off the copy, never a time by hand
    return S


# ---------------------------------------------------------------- the hash (L1): the start seal's scheme over the whole creator's block
def load_canonical():
    """The estate's one serializer (the encoder half, tools/refound/canonical_form.py: its output bytes are the old module's), loaded by path and never edited. NOTE[OR1] a second serializer anywhere is a defect (design/37 section 4)."""
    try:
        return _load("awigos_or1_canonical", CANONICAL_PATH)
    except Exception as e:
        raise Refused("scheme-unreadable", "the estate's canonical serializer cannot be loaded: %s" % e)


def read_scheme(cand, born, in_dir, cut, canon=None, blob_dirs=()):
    """The start seal's hash scheme, read from the sealing row's payload (a sha256 slot naming a file of blobs/), its known answer run through the serializer. -> the scheme dict."""
    canon = canon or load_canonical()
    seal_id = next((i for i, nm in cand.names.items() if nm == SEAL_NAME), None)
    k = born.get(seal_id)
    if k is None or BR.era(k, cut) == BR.ERA_Y:
        raise Refused("scheme-unreadable", "the start seal (the row whose object is %s) is not a row before the cut" % SEAL_NAME)
    slot = cand.slots[k]
    if not slot or not HASH_RE.match(slot):
        raise Refused("scheme-unreadable", "the start seal at line %d holds no sha256 payload slot, so it carries no hash scheme" % BR.position(k))
    # NOTE[OR1] the candidate copies (RG1's, CC4's) carry only the definition blobs; the start seal's payload file stands in the driver run's own blobs/, so --blobs names that folder
    raw = None
    for d in [os.path.join(in_dir, "blobs")] + list(blob_dirs):
        path = os.path.join(d, slot[len("sha256:"):])
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                raw = fh.read()
            break
    if raw is None:
        raise Refused("scheme-unreadable", "the start seal's payload %s is no file of blobs/ in the input or in the folders named by --blobs" % slot)
    if hashlib.sha256(raw).hexdigest() != slot[len("sha256:"):]:
        raise Refused("scheme-unreadable", "the start seal's payload file is not the content its slot names")
    try:
        scheme = json.loads(raw.decode("utf-8"))["hash_scheme"]
        digest, enc, form, ka = scheme["digest"], scheme["encoding"], scheme["form"], scheme["known_answer"]
    except (ValueError, KeyError, TypeError) as e:
        raise Refused("scheme-unreadable", "the start seal's payload holds no readable hash_scheme: %s" % e)
    if digest != SCHEME_DIGEST or enc != SCHEME_ENCODING or form != "sha256:<hex>":
        raise Refused("scheme-unreadable", "the start seal's scheme is %s/%s/%s, not %s/%s/sha256:<hex>, which this tool can run" % (digest, enc, form, SCHEME_DIGEST, SCHEME_ENCODING))
    if canon.canonical_hash(ka["value"]) != ka["hash"]:
        raise Refused("scheme-known-answer-failed", "the serializer does not give the scheme's known answer %s" % ka["hash"])
    return scheme


def block_lines(cand, cut):
    """The creator's block as written: the rows from the start seal to the row before the cut, each as a string with no new line (its head, and a tab and its payload slot when it has one)."""
    return [" ".join(cand.heads[k]) + ("\t" + cand.slots[k] if cand.slots[k] is not None else "") for k in BR.era_rows(cand.n, cut, BR.ERA_Z)]


def block_hash(lines, canon):
    """sha256:<hex> over the canonical bytes of the LIST of the block's rows (the start seal's scheme)."""
    return canon.canonical_hash(list(lines))


# ---------------------------------------------------------------- the actor map (default OFF): ONE actor to the owner over every row (archi :9630, mtr :9632 (4))
def read_owner(cand, born, cut, owner_name="owner"):
    """The owner's id: the actor of the sealing row (the first row names its asserter, archi :9630 (1)). NOTE[OR1] three things carry the name 'owner' in the copy, so the id is read from the sealing row and never from the name."""
    seal_id = next((i for i, nm in cand.names.items() if nm == SEAL_NAME), None)
    k = born.get(seal_id)
    if k is None or BR.era(k, cut) == BR.ERA_Y:
        raise Refused("owner-unreadable", "the sealing row (the row whose object is %s) is not a row before the cut" % SEAL_NAME)
    oid_ = cand.heads[k][0]
    if cand.names.get(oid_) != owner_name:
        raise Refused("owner-unreadable", "the actor of the sealing row is %s (%s), not the thing named %s" % (cand.names.get(oid_, oid_), oid_, owner_name))
    if oid_ not in born or BR.era(born[oid_], cut) == BR.ERA_Y:
        raise Refused("owner-unreadable", "the owner (%s) is not born before the cut" % oid_)
    return oid_


def apply_actor_map(cand, old_id, new_id):
    """-> (a copy of cand whose ACTOR column holds new_id wherever it held old_id, [indices changed]). Nothing else changes."""
    if old_id == new_id:
        raise Refused("actor-map-identity", "the old actor and the owner are one thing (%s)" % old_id)
    heads = [list(p) for p in cand.heads]
    changed = []
    for k, p in enumerate(heads):
        if p[0] == old_id:
            p[0] = new_id
            changed.append(k)
    return Cand(heads, list(cand.slots), dict(cand.names)), changed


SYSTEM_ACTS_LAW = "VIEWS-ARE-THE-SYSTEMS"          # NOTE[SW6E-PG4] the law that gives every view write to the SYSTEM alone (the pack's rule id; archi :12213 (2), board :12224). The ONE name typed here is the law's; the operations it gives are READ from its text (read_system_only_ops), never listed.
OP_TOKEN_RE = re.compile(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+")


def law_text(pack):
    """The text of the law SYSTEM_ACTS_LAW as the pack holds it (a rule record whose payload names the rule). A law that is absent, or whose text does not give a power to the SYSTEM only, is refused by name. -> str"""
    for st in pack.get("steps", []):
        for rec in st.get("records", []):
            pl = rec.get("payload")
            if rec.get("action") == "CREATE-RULE" and isinstance(pl, dict) and pl.get("rule_id") == SYSTEM_ACTS_LAW:
                txt = pl.get("text")
                if not isinstance(txt, str) or "SYSTEM" not in txt or "ONLY" not in txt:
                    raise Refused("system-law-unreadable", "the law %s holds no text that gives a power to the SYSTEM only" % SYSTEM_ACTS_LAW)
                return txt
    raise Refused("system-law-unreadable", "the pack holds no rule %s" % SYSTEM_ACTS_LAW)


def read_system_only_ops(pack, cand):
    """The operations the law gives to the SYSTEM alone: the operation names the law's own text states, that the copy's rows carry as their ACTION (never a typed list; a law whose text names another operation gives another set). NOTE[SW6E-PG4]. -> {action id: name}"""
    named = set(OP_TOKEN_RE.findall(law_text(pack)))
    acts = {base(p[1]) for p in cand.heads}
    return {i: cand.names[i] for i in sorted(acts) if cand.names.get(i) in named}


def load_law_pack(pack_path):
    try:
        with open(pack_path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError) as e:
        raise Refused("system-law-unreadable", "the pack %s cannot be read: %s" % (pack_path, e))


def apply_system_acts(cand, ops, owner_id, sys_id, cut):
    """The rows AFTER THE CUT whose operation is one of ops and whose actor (after the other maps) is the owner now hold the SYSTEM as the actor: the founding's view rows are the system's acts, told so and not as the owner's. Only the actor column changes; a row of another actor is never touched (it stays LISTED). -> (a new Cand, [indices changed])"""
    heads = [list(p) for p in cand.heads]
    idx = []
    for k in BR.era_rows(len(heads), cut, BR.ERA_Y):
        if base(heads[k][1]) in ops and heads[k][0] == owner_id:
            heads[k][0] = sys_id
            idx.append(k)
    return Cand(heads, list(cand.slots), dict(cand.names)), idx


def check_system_ops(used, pack, cand):
    """The operations the map used against the law READ AGAIN from the pack: equal, else the map holds a list the law does not state. -> (ok, problems)"""
    want = read_system_only_ops(pack, cand)
    if set(used) != set(want):
        return False, ["the map used the operations %s, the law %s states %s" % (sorted(used.values() if isinstance(used, dict) else used), SYSTEM_ACTS_LAW, sorted(want.values()))]
    return True, []


def check_actor_map(orig, mapped, old_id, new_id, changed, sysact=None, cut=0):
    """(vi). The mapped candidate against the original: only the actor column differs, only on the rows that held the old id, which now hold the owner; the old id is the actor of no row. With sysact (the operations the law gives to the SYSTEM alone, the SYSTEM's id) a row after the cut of such an operation whose actor is the owner after the map holds the SYSTEM. -> (ok, problems)"""
    problems = []
    if orig.n != mapped.n:
        return False, ["the mapped candidate holds %d rows, the original %d" % (mapped.n, orig.n)]
    cs = set(changed)
    sops, sid = sysact if sysact else (frozenset(), None)
    for k in range(orig.n):
        a, b = orig.heads[k], mapped.heads[k]
        is_sys = sid is not None and BR.era(k, cut) == BR.ERA_Y and base(a[1]) in sops and a[0] in (old_id, new_id)
        want_new = sid if is_sys else new_id
        if k in cs:
            if a[0] != old_id or b[0] != want_new or a[1:] != b[1:]:
                problems.append("line %d: a mapped row differs in more than its actor" % (k + 1))
        elif is_sys:
            if b[0] != sid or a[1:] != b[1:]:
                problems.append("line %d: a view row of the system's is not the system's" % (k + 1))
        elif a != b:
            problems.append("line %d: a row that held another actor changed" % (k + 1))
        if orig.slots[k] != mapped.slots[k]:
            problems.append("line %d: the payload slot changed" % (k + 1))
    left = [k + 1 for k in range(mapped.n) if mapped.heads[k][0] == old_id]
    if left:
        problems.append("the old actor still acts on %d rows (first line %d)" % (len(left), left[0]))
    if len(cs) != sum(1 for p in orig.heads if p[0] == old_id):
        problems.append("the rows mapped are not the rows that held the old actor")
    return (not problems), problems[:20]


def family_ids(cand, born, owner_id, owner_name="owner"):
    """The ids of the things that carry the owner's NAME, are not the owner and are not ACTORS (their birth row is not CREATE-ACTOR). NOTE[OR1] mtr :9700: an actor field resolves in the ACTOR family only (identity is per family, word 24); such a thing is information, no actor and no second identity of the owner. What a thing is, is read from its birth row's action, never from its name alone."""
    nm = lambda piece: ID_RE.sub(lambda m: cand.names.get(m.group(0), m.group(0)), piece)
    return sorted(i for i, n in cand.names.items() if n == owner_name and i != owner_id and i in born and nm(cand.heads[born[i]][1]) != "CREATE-ACTOR")


def apply_extra_maps(cand, owner_id, z_ids, seal_id, cut, cite_map, fam_ids=(), law_id=None):
    """The z-actor map, the cite map and the family resolve over a candidate that already holds the actor map (default OFF each). -> a new Cand. NOTE[OR1] the actor column of rows before the cut whose actor is in z_ids; the actor column of any row whose actor is in fam_ids (an information thing named like the owner); with cite_map the cite column of rows before the cut (the sealing form) and, after the cut, a cite that is the sealing form becomes law_id (CAP-IS-LAW; mtr :9700), the era read by position."""
    heads = [list(p) for p in cand.heads]
    for k in range(len(heads)):
        if BR.era(k, cut) == BR.ERA_Z and heads[k][0] in z_ids:
            heads[k][0] = owner_id
        if heads[k][0] in fam_ids:
            heads[k][0] = owner_id
        if cite_map:
            if BR.era(k, cut) == BR.ERA_Z:
                heads[k][4] = seal_id
            elif law_id is not None and heads[k][4] == seal_id:
                heads[k][4] = law_id
    return Cand(heads, list(cand.slots), dict(cand.names))


def check_maps(orig, final, old_id, owner_id, z_ids, seal_id, cut, cite_map, fam_ids=(), law_id=None, sysact=None):
    """(vi) with the extra maps. Row by row: the final row equals the original with its actor mapped (the old actor everywhere, a z actor before the cut, an information thing named like the owner anywhere) and, with the cite map, its cite set to the sealing form before the cut and, after the cut, a sealing-form cite set to the law's cite; nothing else differs; the old actor acts on no row. -> (ok, problems)"""
    problems = []
    if orig.n != final.n:
        return False, ["the mapped candidate holds %d rows, the original %d" % (final.n, orig.n)]
    sops, sid = sysact if sysact else (frozenset(), None)          # NOTE[SW6E-PG4] the operations the law gives to the SYSTEM alone, and the SYSTEM
    for k in range(orig.n):
        a, b = orig.heads[k], final.heads[k]
        want = list(a)
        if a[0] == old_id or (BR.era(k, cut) == BR.ERA_Z and a[0] in z_ids) or a[0] in fam_ids:
            want[0] = owner_id
        if sid is not None and BR.era(k, cut) == BR.ERA_Y and base(a[1]) in sops and want[0] == owner_id:
            want[0] = sid
        if cite_map and BR.era(k, cut) == BR.ERA_Z:
            want[4] = seal_id
        elif cite_map and law_id is not None and a[4] == seal_id:
            want[4] = law_id
        if b != want:
            problems.append("line %d: the row is %s, not the original under the maps %s" % (k + 1, " ".join(b), " ".join(want)))
        if orig.slots[k] != final.slots[k]:
            problems.append("line %d: the payload slot changed" % (k + 1))
    left = [k + 1 for k in range(final.n) if final.heads[k][0] == old_id]
    if left:
        problems.append("the old actor still acts on %d rows (first line %d)" % (len(left), left[0]))
    stay = [k + 1 for k in range(final.n) if final.heads[k][0] in fam_ids]
    if stay:
        problems.append("an information thing named like the owner is still the actor of %d rows (first line %d)" % (len(stay), stay[0]))
    if cite_map and law_id is not None:
        late = [k + 1 for k in BR.era_rows(final.n, cut, BR.ERA_Y) if final.heads[k][4] == seal_id]
        if late:
            problems.append("%d rows after the cut still cite the sealing form (first line %d)" % (len(late), late[0]))
    return (not problems), problems[:20]


def departure_rows_ext(orig, final, cut, new_line, fam_ids=(), sys_idx=()):
    """DEPARTURE.tsv with the extra maps: every row any map changed: the copy's line, the era by position, the kind (actor, cite, cite-law, family-resolve), the old and new actor, the old and new cite, the action and the object by name."""
    nm = lambda piece: ID_RE.sub(lambda m: orig.names.get(m.group(0), m.group(0)), piece)
    out = []
    sys_set = set(sys_idx)
    for k in range(orig.n):
        a, b = orig.heads[k], final.heads[k]
        kinds = ([("system-act" if k in sys_set else ("family-resolve" if a[0] in fam_ids else "actor"))] if a[0] != b[0] else []) + ([("cite-law" if BR.era(k, cut) == BR.ERA_Y else "cite")] if a[4] != b[4] else [])          # NOTE[OR1] mtr :9700: the two new kinds
        if kinds:
            out.append((new_line(k), "creator-assertion" if BR.era(k, cut) == BR.ERA_Z else "law-act", "+".join(kinds), nm(a[0]), nm(b[0]), nm(a[4]), nm(b[4]), nm(a[1]), nm(a[2]), a[0]))          # NOTE[OR1] mtr :9687: the old actor's ID is the last column (the second thing named owner has the owner's name)
    return out


def departure_rows(cand, mapped, changed, cut, new_line):
    """DEPARTURE.tsv: one line per mapped row: the copy's line, the era by position, the old actor, the new actor, the action and the object by name."""
    nm = lambda piece: ID_RE.sub(lambda m: cand.names.get(m.group(0), m.group(0)), piece)
    return [(new_line(k), "creator-assertion" if BR.era(k, cut) == BR.ERA_Z else "law-act", cand.names.get(cand.heads[k][0], cand.heads[k][0]), cand.names.get(mapped.heads[k][0], mapped.heads[k][0]), nm(cand.heads[k][1]), nm(cand.heads[k][2])) for k in changed]


def not_mapped_actors(mapped, old_id, new_id, cut, new_line, sys_idx=()):
    """Rows whose actor is neither the old actor nor the owner (after the map, none holds the old): LISTED, never mapped. -> [(line, era, actor id, actor name, action, object)]"""
    nm = lambda piece: ID_RE.sub(lambda m: mapped.names.get(m.group(0), m.group(0)), piece)
    sys_set = set(sys_idx)          # NOTE[SW6E-PG4] a view row told as the system's was mapped, not left alone
    return [(new_line(k), "creator-assertion" if BR.era(k, cut) == BR.ERA_Z else "law-act", p[0], mapped.names.get(p[0], p[0]), nm(p[1]), nm(p[2])) for k, p in enumerate(mapped.heads) if p[0] not in (old_id, new_id) and k not in sys_set]


def same_name_things(orig, born, owner_id, name, new_line, cut, idmap):
    """SECOND-OWNER.tsv (mtr :9687): every thing that carries the owner's NAME, the owner first (it is the actor of the sealing row, never read from the name), then the others in birth order. NOTE[OR1] what a thing is, is read from its birth row's action, not from its name.
    -> [(role, id, name, old line, new line, new id, birth row by names, what, rows it acts on before the cut, rows it acts on after it)]"""
    nm = lambda piece: ID_RE.sub(lambda m: orig.names.get(m.group(0), m.group(0)), piece)
    ids = sorted((i for i, n in orig.names.items() if n == name and i in born), key=lambda i: born[i])
    ids.sort(key=lambda i: i != owner_id)
    out = []
    for r, i in enumerate(ids):
        k = born[i]
        p = orig.heads[k]
        act = nm(p[1])
        what = ("an actor (born by CREATE-ACTOR)" if act == "CREATE-ACTOR" else "not an actor: a thing born by %s" % act)
        pre = sum(1 for j in BR.era_rows(orig.n, cut, BR.ERA_Z) if orig.heads[j][0] == i)
        post = sum(1 for j in BR.era_rows(orig.n, cut, BR.ERA_Y) if orig.heads[j][0] == i)
        role = "the owner (actor of the sealing row)" if i == owner_id else ("second thing named %s" % name if r == 1 else "thing %d named %s" % (r + 1, name))
        out.append((role, i, name, BR.position(k), new_line(k), idmap.get(i, i), nm(" ".join(p[:5])), what, pre, post))
    return out


def mentions_left(orig, old_id, new_line):
    """Rows that name the old actor in a column other than the actor (as object, target or rule): a mention is no act and is left as it is. -> [(line, piece number)]"""
    out = []
    for k, p in enumerate(orig.heads):
        for c in range(1, 5):
            if old_id in ID_RE.findall(p[c]):
                out.append((new_line(k), c + 1, orig.names.get(base(p[2]), p[2]) if c != 2 else "(its own object)"))
    return out


def held_pack_drafts(cand, cut, root_names):
    """Z-HELD-PACK-DRAFTS.tsv (mtr :9662): the drafts that stand BEFORE the cut and are not constitutional (the old pack's own drafts, a plain birth by draft-rule), and the rows before the cut that name them, by kind.
    -> (draft rows [(line, name, id)], naming rows [(line, draft name, kind, action, actor name)], counts by kind)"""
    nm0 = lambda i: cand.names.get(i, i)
    drafts = {}
    for k in BR.era_rows(cand.n, cut, BR.ERA_Z):
        p = cand.heads[k]
        if nm0(p[1]) == "draft-rule" and ":" not in p[2] and p[2] != "_" and nm0(p[2]) not in root_names and p[2] not in drafts:
            drafts[p[2]] = k
    naming, seen, counts = [], set(), {}
    for k in BR.era_rows(cand.n, cut, BR.ERA_Z):
        p = cand.heads[k]
        act = nm0(p[1].partition(":")[0])
        for c in range(0, 5):
            for t in ID_RE.findall(p[c]):
                if t in drafts and k != drafts[t] and (k, t) not in seen:
                    seen.add((k, t))
                    kind = "holds" if act == "holds" else ("region" if act == "region" else ("operation" if act == "CREATE-OP" else "other"))
                    counts[kind] = counts.get(kind, 0) + 1
                    naming.append((k + 1, nm0(t), kind, act, nm0(p[0])))
    return [(k + 1, nm0(i), i) for i, k in sorted(drafts.items(), key=lambda kv: kv[1])], naming, counts


# ---------------------------------------------------------------- the map and the copy
def make_map(cand, born, at):
    """-> idmap {old id: new id} for a row inserted at 0-based index `at`: a thing born at or after the cut moves by one. Every input birth id must be its own line position."""
    idmap = {}
    for i, b in born.items():
        if ID_RE.fullmatch(i) and BR.alias_position(i) != BR.position(b):
            raise Refused("birth-id-not-position", "the birth of %s stands at line %d and its id says %d: not a copy this tool can renumber" % (i, BR.position(b), BR.alias_position(i)))
        idmap[i] = LF.id_text(BR.position(b, inserted_at=at), LF.parse_family(i)[0] if ID_RE.fullmatch(i) else LF.ID_FAMILY)
    return idmap


def remap_piece(piece, idmap):
    def sub(m):
        t = m.group(0)
        if t not in idmap:
            raise Refused("no-birth-row", "the id %s has no birth row: it cannot be renumbered" % t)
        return idmap[t]
    return ID_RE.sub(sub, piece)


def oath_text(S, oid, h):
    """The end seal as written: the object carries the block's hash as its one detail (the form of the blob rows)."""
    return " ".join([S.creator, S.op, oid + ":" + h, S.body, S.seal] + list(S.times))


def build_copy(cand, S, at, idmap, h, skip_remap=None):
    """-> (lines of the copy as text, names as [(id, name)], the oath id). `h` is the block's hash. `skip_remap` (a plant) leaves ONE reference un-remapped: (row index, piece index)."""
    oid = LF.id_text(at + 1)
    out = []
    for k, p in enumerate(cand.heads):
        if k == at:
            out.append(oath_text(S, oid, h) + "\n")
        q = list(p)
        for c in range(5):
            if skip_remap == (k, c):
                continue
            q[c] = remap_piece(q[c], idmap)
        out.append(" ".join(q) + ("\t" + cand.slots[k] if cand.slots[k] is not None else "") + "\n")
    if at == cand.n:
        out.append(oath_text(S, oid, h) + "\n")
    named = []
    for i, nm in cand.names.items():
        if i not in idmap:
            raise Refused("no-birth-row", "the name %s (%s) has no birth row: it cannot be renumbered" % (i, nm))
        named.append((idmap[i], nm))
    named.append((oid, S.office))
    return out, named, oid


def invert(idmap):
    inv = {}
    for o, n in idmap.items():
        if n in inv:
            raise Refused("map-not-injective", "the ids %s and %s both become %s" % (inv[n], o, n))
        inv[n] = o
    return inv


# ---------------------------------------------------------------- the checks (pure)
def check_one_row(lines, named, S, oid, at, h):
    """(i). -> (ok, problems). `h` is the block's hash the row must carry as its object's one detail."""
    problems = []
    idx = [j for j, ln in enumerate(lines) if base(ln.split(" ", 3)[2].partition("\t")[0]) == oid]
    if len(idx) != 1:
        problems.append("%d rows have the oath thing %s as object, not one" % (len(idx), oid))
    elif idx[0] != at:
        problems.append("the oath row stands at line %d, not at the cut (line %d)" % (idx[0] + 1, at + 1))
    if at < len(lines):
        p = lines[at].rstrip("\n").partition("\t")[0].split(" ")
        if len(p) != 8:
            problems.append("the oath row holds %d pieces, not 8" % len(p))
        else:
            if p[0] != S.creator:
                problems.append("the oath row's actor is %s, not the creator %s (%s)" % (p[0], S.creatorname, S.creator))
            if p[1] != S.op:
                problems.append("the oath row's action is %s, not %s (%s)" % (p[1], S.opname, S.op))
            if base(p[2]) != oid:
                problems.append("the oath row's object is %s, not the office it births %s" % (base(p[2]), oid))
            if p[2] != oid + ":" + h:
                problems.append("the oath row's object detail is %s, not the block's hash %s" % (p[2].partition(":")[2] or "none", h))
            if p[3] != S.body:
                problems.append("the oath row's target is %s, not the body %s (%s)" % (p[3], S.bodyname, S.body))
            if p[4] != S.seal:
                problems.append("the oath row's cite is %s, not the sealing row's form %s (%s)" % (p[4], SEAL_NAME, S.seal))
            if "\t" in lines[at]:
                problems.append("the oath row carries a payload: no text beyond ids, numbers, times and hash references")
    if (oid, S.office) not in named:
        problems.append("the names table does not hold %s as %s" % (oid, S.office))
    return (not problems), problems


def check_block_hash(lines, at, h, canon):
    """(v). The hash in the oath row against the hash recomputed from the first `at` rows of the copy AS WRITTEN. -> (ok, problems)."""
    got = block_hash([l.rstrip("\n") for l in lines[:at]], canon)
    if got != h:
        return False, ["the oath row carries %s, the recomputation over the copy's first %d rows gives %s" % (h, at, got)]
    return True, []


def check_same_rows(cand, lines, named, idmap, oid, at):
    """(ii). The copy less its oath row, under the inverse of the map, equals the input row for row; the names too."""
    problems = []
    try:
        inv = invert(idmap)
    except Refused as e:
        return False, [str(e)]
    if len(lines) != cand.n + 1:
        problems.append("the copy holds %d rows, the input %d: rows in plus one must equal rows out" % (len(lines), cand.n))
    rest = lines[:at] + lines[at + 1:]
    for k in range(min(len(rest), cand.n)):
        head, tab, slot = rest[k].rstrip("\n").partition("\t")
        p = head.split(" ")
        for c in range(5):
            try:
                p[c] = ID_RE.sub(lambda m: inv[m.group(0)], p[c])
            except KeyError as e:
                problems.append("copy row (input line %d): a reference %s is no id of the map" % (k + 1, e))
        if p != cand.heads[k]:
            problems.append("input line %d (copy line %d): the row under the inverse map is %s, not %s" % (k + 1, BR.position(k, inserted_at=at), " ".join(p), " ".join(cand.heads[k])))
        if (slot if tab else None) != cand.slots[k]:
            problems.append("input line %d: the payload slot changed" % (k + 1))
    rest_names = sorted((inv.get(i, i), nm) for i, nm in named if i != oid)
    if rest_names != sorted(cand.names.items()):
        problems.append("the names table under the inverse map is not the input's")
    return (not problems), problems[:50]


def check_births(lines):
    """Every birth row's id is its own line position (row_check check 7, read here on the copy)."""
    problems = []
    first = BR.first_births((BR.object_of(ln.split(" ", 3)[2]) for ln in lines), start=1)          # AWIG-SW6E PART M1A: the one module's births, the position counted from 1
    for o, j in first.items():
        if ID_RE.fullmatch(o) and BR.alias_position(o) != j:
            problems.append("line %d: the birth of %s says position %s" % (j, o, BR.alias_position(o)))
    return (not problems), problems[:50]


def check_cut(is_z, at):
    """(iii) the cut. is_z[k] is the INDEPENDENT reading of input row k (True: a z row). The oath row stands before input row `at`: every input row before it must be z and every row from it on y."""
    problems = []
    for k, z in enumerate(is_z):
        if BR.era(k, at) == BR.ERA_Z and not z:
            problems.append("the y row at input line %d stands before the oath row" % BR.position(k))
        if BR.era(k, at) == BR.ERA_Y and z:
            problems.append("the z row at input line %d stands after the oath row" % BR.position(k))
    return (not problems), problems[:20]


def check_writer_rows(lines, at, S):
    """(iii) the cut read by the cite: no row after the oath row cites the sealing form or no rule (a writer's row names a decided rule, L3)."""
    problems = []
    for j in BR.era_rows(len(lines), at, BR.ERA_Y)[1:]:          # the rows after the oath row (the oath row itself is the first of its era)
        c = lines[j].split(" ", 5)[4]
        if c == S.seal or c == "_":
            problems.append("line %d, after the oath row, cites %s" % (j + 1, "no rule" if c == "_" else "the sealing form"))
    return (not problems), problems[:20]


def zy_reading(in_dir, cand, cut, pack_path=PACK_DEFAULT, ledger_path=LEDGER_DEFAULT):
    """The INDEPENDENT reading of z and y: tools/refound/genesis_order.py's analyse run (not edited) over the input. -> [bool z per row]. NOTE[OR1] stop (b): a cut the reading does not agree with is refused."""
    try:
        go = _load("awigos_or1_genesis_order", GENESIS_PATH)
        with open(pack_path, encoding="utf-8") as fh:
            pack = json.load(fh)
        root, _tier, tier_only = go.pack_roots(pack)
        layers = go.read_ledger_layers(ledger_path)
        gc = go.read_candidate(in_dir)
        P = go.analyse(gc, root, tier_only, layers, pack.get("mother_space", "space:root"))
    except Refused:
        raise
    except Exception as e:                                   # the reading cannot run: the z and y rows cannot be told apart by command
        raise Refused("zy-unreadable", "the z and y rows cannot be told apart by command: %s" % e)
    flags = [P.rank[k] <= go.Z_MAX for k in range(gc.n)]
    return flags


def agree_cut(flags, cut):
    ok, problems = check_cut(flags, cut)
    if not ok:
        raise Refused("zy-disagree", "the independent reading of z and y disagrees with the cut of ORDER.txt (line %d): %s" % (cut, "; ".join(problems[:3])))


# ---------------------------------------------------------------- the row checker, run only
def run_rowcheck(dir_, out_dir):
    """tools/foundation/row_check.py over a copy (a subprocess; it writes only into out_dir). -> (exit code, REDS [(line, check, object, reason)], per-row cells {line: tuple})."""
    cp = subprocess.run([sys.executable, "-I", ROWCHECK_PATH, dir_, "--out", out_dir], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    # NOTE[G-2] the sibling as zy_reading reaches it (the same listed line): genesis_order.red_line is the one reading of a red's line cell
    go = _load("awigos_or1_genesis_order", GENESIS_PATH)
    reds, cells = [], {}
    p = os.path.join(out_dir, "REDS.tsv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for k, ln in enumerate(fh.read().split("\n")):
                if k and ln:
                    c = ln.split("\t")
                    if len(c) > 3:          # NOTE[OR1] a reason that spans lines leaves a continuation line: it is not a row
                        reds.append((go.red_line(c[0]), c[1], c[2], c[3]))          # NOTE[G-2] a red labelled 'case <name>' or 'region rows' keeps its label; the reading is genesis_order.red_line (PART G-1's), never a copy
    p = os.path.join(out_dir, "CHECKS.tsv")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for k, ln in enumerate(fh.read().split("\n")):
                if k and ln:
                    c = ln.split("\t")
                    if c[0].isdigit():
                        cells[int(c[0])] = tuple(c[1:])
    cases = (None, None, ())          # NOTE[OR1] the worked region cases are read by the checker BY ACT since DF1's resume (mtr :9578 (5b)), so they run on a reordered copy: (cases read, cases red, the rows of REGION-CASES.tsv)
    p = os.path.join(out_dir, "SUMMARY.txt")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            m = re.search(r"(\d+) cases, (\d+) red", fh.read())
        rows = ()
        q = os.path.join(out_dir, "REGION-CASES.tsv")
        if os.path.exists(q):
            with open(q, encoding="utf-8") as fh:
                rows = tuple(tuple(l.split("\t")) for l in fh.read().split("\n")[1:] if l)
        if m:
            with open(p, encoding="utf-8") as fh:
                rr = re.search(r"the region rows of the copy are refused by the rule book: ([^\n]*)", fh.read())
            cases = (int(m.group(1)), int(m.group(2)), rows, rr.group(1)[:160] if rr else "")
    return cp.returncode, reds, cells, cp.stdout, cases


def compare_cases(ci, co, same=True):
    """(iii) the worked region cases over the copy against those over the input: the same rows, none red. -> (ok, problems)."""
    problems = []
    if ci[0] is None or co[0] is None:
        problems.append("the checker's summary holds no worked region cases (over the input: %s, over the copy: %s)" % (ci[0], co[0]))
    else:
        if same and ci[2] != co[2]:
            problems.append("the worked region cases differ between the input and the copy")
        if co[1] != 0:
            problems.append("%d of %d worked region cases are red over the copy" % (co[1], co[0]))
        unread = sum(1 for r in co[2] if len(r) > 5 and r[5] == "not read")
        if unread:          # NOTE[OR1] a case not read is no pass: a check that read nothing cannot fail
            problems.append("%d of %d worked region cases are NOT READ over the copy%s" % (unread, co[0], (": " + co[3]) if len(co) > 3 and co[3] else ""))
    return (not problems), problems


def compare_checker(reds_in, reds_out, cells_in, cells_out, at):
    """(iii) the checker over the copy against the checker over the input, the cut moving every line after it by one. -> (ok, problems, oath cells)."""
    mv = lambda n: n if n <= at else n + 1
    problems = []
    a = sorted((mv(r[0]), r[1], r[2]) for r in reds_in)
    b = sorted((r[0], r[1], r[2]) for r in reds_out if r[0] != at + 1)
    if a != b:
        sa, sb = set(a), set(b)
        for x in sorted(sa - sb)[:5]:
            problems.append("refused over the input, not over the copy: line %d %s %s" % x)
        for x in sorted(sb - sa)[:5]:
            problems.append("refused over the copy, not over the input: line %d %s %s" % x)
        if not problems:
            problems.append("the same refusals in a different count (%d over the input, %d over the copy)" % (len(a), len(b)))
    oath = [r for r in reds_out if r[0] == at + 1]
    for r in oath:
        problems.append("the oath row (line %d) is refused: %s %s" % (r[0], r[1], r[3]))
    diff = 0
    for n, c in cells_in.items():
        m = cells_out.get(mv(n))
        if m != c:
            diff += 1
    return (not problems), problems, cells_out.get(at + 1), diff


# ---------------------------------------------------------------- the whole run
def describe(cand, names, k, idmap=None):
    p = cand.heads[k]
    nm = lambda piece: ";".join(ID_RE.sub(lambda m: names.get(m.group(0), m.group(0)), x) for x in piece.split(";"))
    return " | ".join(nm(x) for x in p[:5])


def row_text_named(line, names):
    p = line.rstrip("\n").partition("\t")[0].split(" ")
    return " | ".join(ID_RE.sub(lambda m: names.get(m.group(0), m.group(0)), x) for x in p[:5])


def tsv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("\t".join(header) + "\n")
        for r in rows:
            fh.write("\t".join(str(x) for x in r) + "\n")


def plants(cand, S, at, idmap, is_z, order_text_, h, canon, amap=None):
    """Each plant on a copy in memory. -> [(name, red, how)]."""
    res = []
    # PLANT 1: the oath row placed one row early (before the last z row): the cut is read against the independent z and y reading
    ok, pr = check_cut(is_z, at - 1)
    res.append(("PLANT 1 the oath row placed one row early (before the z row at input line %d)" % at, not ok, pr[0] if pr else "NOT REFUSED"))
    # PLANT 2: a second oath row: the tool run over its own output
    try:
        lines, named, oid = build_copy(cand, S, at, idmap, h)
        cand2 = Cand([l.rstrip("\n").partition("\t")[0].split(" ") for l in lines], [(l.rstrip("\n").partition("\t")[2] if "\t" in l else None) for l in lines], dict(named))
        read_spec(cand2, births(cand2), at + 1, S.opname, S.office, S.bodyname)
        res.append(("PLANT 2 a second oath row", False, "NOT REFUSED"))
    except Refused as e:
        res.append(("PLANT 2 a second oath row", e.name == "oath-row-stands-already", str(e)))
    # PLANT 3: one reference left un-remapped (the first reference after the cut that moves)
    hit = next(((k, c) for k in range(at, cand.n) for c in range(5) if any(idmap.get(t) != t for t in ID_RE.findall(cand.heads[k][c]))), None)
    if hit is None:
        res.append(("PLANT 3 one reference left un-remapped", False, "no reference after the cut moves: the plant cannot be made"))
    else:
        lines, named, oid = build_copy(cand, S, at, idmap, h, skip_remap=hit)
        ok, pr = check_same_rows(cand, lines, named, idmap, oid, at)
        res.append(("PLANT 3 one reference left un-remapped (input line %d, piece %d)" % (hit[0] + 1, hit[1] + 1), not ok, pr[0] if pr else "NOT REFUSED"))
    # PLANT 4: one row of the block changed after the hash was taken (the last z row's time mark)
    lines, named, oid = build_copy(cand, S, at, idmap, h)
    q = lines[at - 1].split(" ")
    q[5] = q[5][:-1] + ("1" if q[5][-1] != "1" else "2")
    lines[at - 1] = " ".join(q)
    ok, pr = check_block_hash(lines, at, h, canon)
    res.append(("PLANT 4 one row of the block changed after the hash was taken (line %d)" % at, not ok, pr[0] if pr else "NOT REFUSED"))
    if amap:
        orig, old_id, new_id, changed, z_ids, seal_id, cite_map = amap[:7]
        fam, law_id = (amap[7], amap[8]) if len(amap) > 7 else ((), None)
        sysact, sys_idx, sys_pack = (amap[9], amap[10], amap[11]) if len(amap) > 9 else (None, [], None)          # NOTE[SW6E-PG4]
        # PLANT 5: one row left unmapped (it still holds the old actor)
        if changed:
            heads = [list(q) for q in cand.heads]
            heads[changed[0]][0] = old_id
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 5 one row left with the old actor (input line %d)" % (changed[0] + 1), not ok, pr[0] if pr else "NOT REFUSED"))
        # PLANT 7: a z row of another actor (reached by the z-actor map) left with its own actor
        zk = next((k for k in range(at) if orig.heads[k][0] in z_ids and orig.heads[k][0] not in (old_id, new_id)), None)
        if zk is not None:
            heads = [list(q) for q in cand.heads]
            heads[zk][0] = orig.heads[zk][0]
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 7 one z row left with the actor it held, not the creator (input line %d)" % (zk + 1), not ok, pr[0] if pr else "NOT REFUSED"))
        # PLANT 6: a row that held another actor mapped to the owner as well
        other = next((k for k, q in enumerate(cand.heads) if q[0] not in (old_id, new_id)), None)
        if other is not None:
            heads = [list(q) for q in cand.heads]
            heads[other][0] = new_id
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 6 a row of another actor mapped to the owner (input line %d)" % (other + 1), not ok, pr[0] if pr else "NOT REFUSED"))
        # PLANT 8 (mtr :9700, RAISE-12): a drafting row after the cut left citing the sealing form (L3: a writer's row names a decided rule)
        dk = next((k for k in range(at, cand.n) if law_id is not None and cite_map and orig.heads[k][4] == seal_id), None)
        if dk is not None:
            heads = [list(q) for q in cand.heads]
            heads[dk][4] = seal_id
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 8 one drafting row after the cut left citing the sealing form, not the law (input line %d)" % (dk + 1), not ok, pr[0] if pr else "NOT REFUSED"))
        # PLANT 9 (mtr :9700): the rows after the cut whose actor was the information thing named like the owner left on that thing (the family rule not applied)
        fks = [k for k in range(at, cand.n) if orig.heads[k][0] in fam and orig.heads[k][0] != cand.heads[k][0]]
        if fks:
            heads = [list(q) for q in cand.heads]
            for k in fks:
                heads[k][0] = orig.heads[k][0]
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 9 the %d rows after the cut whose actor was the information thing named like the owner left on that thing (first input line %d)" % (len(fks), fks[0] + 1), not ok, pr[0] if pr else "NOT REFUSED"))
        if sysact and sys_idx:
            # PLANT 10 (SW6E-PG4, A2): a view row of the system's left the owner's
            heads = [list(q) for q in cand.heads]
            heads[sys_idx[0]][0] = new_id
            ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
            res.append(("PLANT 10 one view row of the system's left the owner's (input line %d)" % (sys_idx[0] + 1), not ok, pr[0] if pr else "NOT REFUSED"))
            # PLANT 11 (SW6E-PG4, A2): a row of another operation mapped to the SYSTEM
            ok_k = next((k for k in range(at, cand.n) if base(orig.heads[k][1]) not in sysact[0] and cand.heads[k][0] == new_id), None)
            if ok_k is None:
                res.append(("PLANT 11 a row of another operation mapped to the SYSTEM", False, "no owner row of another operation after the cut: the plant cannot be made"))
            else:
                heads = [list(q) for q in cand.heads]
                heads[ok_k][0] = sysact[1]
                ok, pr = check_maps(orig, Cand(heads, cand.slots, cand.names), old_id, new_id, z_ids, seal_id, at, cite_map, fam, law_id, sysact)
                res.append(("PLANT 11 one row of another operation mapped to the SYSTEM (input line %d)" % (ok_k + 1), not ok, pr[0] if pr else "NOT REFUSED"))
            # PLANT 12 (SW6E-PG4, A2): a typed list of operations in the map: the law's text names one more operation than the typed list holds
            typed = dict(sysact[0])
            other_op = next((cand.names[base(q[1])] for q in cand.heads if base(q[1]) not in typed and cand.names.get(base(q[1])) and OP_TOKEN_RE.fullmatch(cand.names[base(q[1])])), None)
            if other_op is None or sys_pack is None:
                res.append(("PLANT 12 a typed list of operations in the map", False, "no second operation in the copy: the plant cannot be made"))
            else:
                import copy as _copy
                pk = _copy.deepcopy(sys_pack)
                for st in pk["steps"]:
                    for rec in st["records"]:
                        pl = rec.get("payload")
                        if rec.get("action") == "CREATE-RULE" and isinstance(pl, dict) and pl.get("rule_id") == SYSTEM_ACTS_LAW:
                            pl["text"] = pl["text"] + " Also " + other_op + "."
                ok, pr = check_system_ops(typed, pk, cand)
                res.append(("PLANT 12 a typed list of operations in the map, while the law's text names %s as well" % other_op, not ok, pr[0] if pr else "NOT REFUSED"))
    return res


def write_outputs(cand, S, lines, named, oid, idmap, at, out, in_dir, report_extra, h):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "candidate-founding.lines"), "w", encoding="utf-8", newline="") as fh:
        fh.writelines(lines)
    named_sorted = sorted(named, key=lambda t: BR.alias_position(t[0]))
    with open(os.path.join(out, "candidate-names.tsv"), "w", encoding="utf-8", newline="") as fh:
        for i, nm in named_sorted:
            fh.write("%s\t%s\n" % (i, nm))
    src, dst = os.path.join(in_dir, "blobs"), os.path.join(out, "blobs")
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    if os.path.isdir(src):
        shutil.copytree(src, dst)
    else:
        os.makedirs(dst)
    born = births(cand)
    rows = [(o, n, cand.names.get(o, ""), BR.position(born[o]), BR.alias_position(n)) for o, n in sorted(idmap.items(), key=lambda kv: born[kv[0]])]
    rows.append(("-", oid, S.office, "-", at + 1))          # the one new id; the map is written in new line order
    rows.sort(key=lambda r: r[4])
    tsv(os.path.join(out, "MAP.tsv"), ("old_id", "new_id", "name", "old_line", "new_line"), rows)
    moved = sum(1 for o, n in idmap.items() if o != n)
    names_by_id = dict(named)
    last_z = lines[at - 1] if at >= 1 else ""
    first_y = lines[at + 1] if at + 1 < len(lines) else ""
    txt = []
    txt.append("THE END SEAL OF THE COPY (AWIG-OR1; design/79 v0.35 section 4 step 6, L1, L5, L6). Read by eye: ONE row, at the cut; the creator's last act; the body takes the recording office; it carries the hash of the whole creator's block; every row before it is a z row, every row after it a y row.")
    txt.append("")
    txt.append("rows in %d, rows out %d (rows in plus one equal rows out under the map); ids %d, moved by one %d (every thing born at or after the cut), unchanged %d; names in %d, names out %d" % (cand.n, len(lines), len(idmap), moved, len(idmap) - moved, len(cand.names), len(named)))
    txt.append("")
    txt.append("THE OATH ROW: new line %d  (the cut stands between new lines %d and %d)" % (at + 1, at, at + 2))
    txt.append("    written : %s" % lines[at].rstrip("\n"))
    txt.append("    by names: %s" % row_text_named(lines[at], names_by_id))
    txt.append("    actor   : %s  (%s, born at line %d): %s; census (actor: rows) %s" % (S.creatorname, S.creator, BR.alias_position(S.creator), S.how, ", ".join("%s: %d" % (cand.names.get(a, a), n) for a, n in S.census[:4])))
    txt.append("    action  : %s  (%s, born at line %d)  [the copy declares no operation 'take the recording office'; RAISED]" % (S.opname, S.op, BR.alias_position(S.op)))
    txt.append("    object  : %s  (%s, born by this row); its one detail is the block's hash %s" % (S.office, oid, h))
    txt.append("    target  : %s  (%s, the body, born at line %d): the thing that takes the office" % (S.bodyname, S.body, BR.alias_position(S.body)))
    txt.append("    cite    : %s  (%s, the sealing row's form)" % (SEAL_NAME, S.seal))
    txt.append("    times   : %s (the three marks of the row just before the cut)" % " ".join(S.times))
    txt.append("    the hash: over the %d rows of lines 1 to %d, each row as written, as a list, under the start seal's scheme (%s over %s, form sha256:<hex>), read from the start seal's payload" % (at, at, SCHEME_DIGEST, SCHEME_ENCODING))
    txt.append("")
    txt.append("THE LAST z ROW (new line %d): %s" % (at, row_text_named(last_z, names_by_id)))
    txt.append("THE FIRST y ROW (new line %d): %s" % (at + 2, row_text_named(first_y, names_by_id)))
    txt.append("")
    for k in sorted(report_extra):
        txt.append("%s: %s" % (k, report_extra[k]))
    with open(os.path.join(out, "OATH.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(txt) + "\n")


def run(in_dir, out_dir, pack_path=PACK_DEFAULT, ledger_path=LEDGER_DEFAULT, rowcheck=False, do_plants=False, op=OP_NAME, office=OFFICE_NAME, body=BODY_NAME, creator=None, blobs=(), actor_map=None, owner_name="owner", z_actors=(), cite_map=False, say=print, is_z=None):
    """-> (exit code, report lines). The input is read before and after and never written. `is_z` (tests) replaces the independent reading with a given one."""
    report = []
    emit = lambda s: (report.append(s), say(s))
    files = ("candidate-founding.lines", "candidate-names.tsv", "ORDER.txt")
    try:
        before = tuple(sha_of(os.path.join(in_dir, f)) for f in files)
    except OSError as e:
        emit("cannot run: %s" % e)
        return 2, report
    try:
        cand = read_candidate(in_dir)
        with open(os.path.join(in_dir, "ORDER.txt"), encoding="utf-8") as fh:
            order_text_ = fh.read()
        cut = read_cut(order_text_)
        if cut > cand.n:
            raise Refused("cut-unreadable", "ORDER.txt's cut (after line %d) lies beyond the %d rows" % (cut, cand.n))
        born = births(cand)
        orig, amap_old, amap_new, changed = None, None, None, []
        fam, law_id = (), None
        sys_pack, sys_ops, sys_idx, sys_id, nz = None, {}, [], None, 0
        if actor_map:          # NOTE[OR1] --actor-map: ONE actor to the owner over every row, before anything is hashed or checked (default OFF; off, nothing below changes)
            amap_old = resolve(cand, born, actor_map, cut, "the installer program")
            amap_new = read_owner(cand, born, cut, owner_name)
            orig = cand
            cand, changed = apply_actor_map(orig, amap_old, amap_new)
            if "ALL" in z_actors:          # NOTE[OR1] mtr :9687: ALL = every row before the cut, keyed on POSITION, never on an actor's name (L6; archi :9630 (2)): the ids are those the rows before the cut hold, read off the rows
                if len(z_actors) > 1:
                    raise Refused("z-actors-all-alone", "--z-actors ALL stands alone: it maps every row before the cut, so no name may be listed beside it")
                z_ids = sorted({orig.heads[k][0] for k in BR.era_rows(orig.n, cut, BR.ERA_Z)})
            else:
                z_ids = [resolve(orig, born, nmz, cut, "the z actor") for nmz in z_actors]
            seal0 = resolve(orig, born, SEAL_NAME, cut, "the sealing row's form")
            if z_ids or cite_map:
                fam = family_ids(orig, born, amap_new, owner_name)          # NOTE[OR1] mtr :9700: an actor field resolves in the ACTOR family only; the information things named like the owner are no actors
                if cite_map and any(orig.heads[k][4] == seal0 for k in BR.era_rows(orig.n, cut, BR.ERA_Y)):          # NOTE[OR1] mtr :9700 (RAISE-12): a drafting row after the cut cites CAP-IS-LAW; the name is resolved only when a row after the cut cites the sealing form
                    law_id = resolve(orig, born, LAW_NAME, cut, "the law's cite for a drafting row after the cut")
                cand = apply_extra_maps(cand, amap_new, z_ids, seal0, cut, cite_map, fam, law_id)
            sys_pack = load_law_pack(pack_path)          # NOTE[SW6E-PG4] the oath step tells the founding's view rows (the rows of an operation the law gives to the SYSTEM alone) as the SYSTEM's acts: the operations are READ from the law's text, never listed
            sys_ops = read_system_only_ops(sys_pack, orig)
            sys_idx, sys_id = [], None
            if sys_ops:
                nz = sum(1 for k in BR.era_rows(orig.n, cut, BR.ERA_Z) if base(orig.heads[k][1]) in sys_ops)          # rows before the cut of such an operation: the creator's assertions, left as the maps made them
                if any(BR.era(k, cut) == BR.ERA_Y and base(orig.heads[k][1]) in sys_ops for k in range(orig.n)):
                    sys_id = resolve(orig, born, body, cut, "the SYSTEM, the actor of a view row")
                    cand, sys_idx = apply_system_acts(cand, sys_ops, amap_new, sys_id, cut)
            else:
                nz = 0
        elif z_actors or cite_map:
            raise Refused("map-needs-actor-map", "--z-actors and --cite-map need --actor-map")
        S = read_spec(cand, born, cut, op, office, body, creator, creator_id=amap_new)
        canon = load_canonical()
        scheme = read_scheme(cand, born, in_dir, cut, canon, blobs)
        h = block_hash(block_lines(cand, cut), canon)
        injected = is_z
        if is_z is None:
            is_z = zy_reading(in_dir, cand, cut, pack_path, ledger_path)
        if len(is_z) != cand.n:
            raise Refused("zy-unreadable", "the reading holds %d rows, the input %d" % (len(is_z), cand.n))
        agree_cut(is_z, cut)
        idmap = make_map(cand, born, cut)
        lines, named, oid = build_copy(cand, S, cut, idmap, h)
    except Refused as e:
        emit("cannot run: %s" % e)
        return 2, report
    emit("input: %d rows, %d names; the cut after line %d (ORDER.txt), z rows %d and y rows %d by the independent reading (genesis_order.analyse)" % (cand.n, len(cand.names), cut, sum(is_z), cand.n - sum(is_z)))
    code = 0
    ok1, p1 = check_one_row(lines, named, S, oid, cut, h)
    ok5, p5 = check_block_hash(lines, cut, h, canon)
    ok2, p2 = check_same_rows(cand, lines, named, idmap, oid, cut)
    ok7, p7 = check_births(lines)
    # the copy's own z and y reading: the input's, laid over the copy (rows equal under the map, check (ii))
    ok3, p3 = check_cut(is_z, cut)
    ok3b, p3b = check_writer_rows(lines, cut, S)
    extra = {"the cut read": "yes: the %d rows before the oath row are z rows and the %d rows after it y rows by the independent reading; no row after it cites the sealing form or no rule" % (cut, cand.n - cut) if (ok3 and ok3b) else "NO"}
    extra["the hash"] = "%s over %d rows (lines 1 to %d); recomputed from the copy as written: %s" % (h, cut, cut, "equal" if ok5 else "NOT EQUAL")
    write_outputs(cand, S, lines, named, oid, idmap, cut, out_dir, in_dir, extra, h)
    ok6 = True
    if actor_map:
        sysact = (sys_ops, sys_id) if sys_ops and sys_id is not None else None          # NOTE[SW6E-PG4]
        okS, pS = check_system_ops(sys_ops, sys_pack, orig)          # the operations the map used, against the law read again
        new_line = lambda k: BR.position(k, inserted_at=cut)
        extra_maps = bool(z_ids or cite_map)
        if extra_maps:
            ok6, p6 = check_maps(orig, cand, amap_old, amap_new, z_ids, seal0, cut, cite_map, fam, law_id, sysact)
            dep = departure_rows_ext(orig, cand, cut, new_line, fam, sys_idx)
            tsv(os.path.join(out_dir, "DEPARTURE.tsv"), ("new_line", "era", "kind", "old_actor", "new_actor", "old_cite", "new_cite", "action", "object", "old_actor_id"), dep)
        else:
            ok6, p6 = check_actor_map(orig, cand, amap_old, amap_new, changed, sysact, cut)
            dep = departure_rows(orig, cand, sorted(set(changed) | set(sys_idx)), cut, new_line)
            tsv(os.path.join(out_dir, "DEPARTURE.tsv"), ("new_line", "era", "old_actor", "new_actor", "action", "object"), dep)
        if not okS:
            ok6, p6 = False, pS + (p6 if not ok6 else [])
        nm_rows = not_mapped_actors(cand, amap_old, amap_new, cut, new_line, sys_idx)
        tsv(os.path.join(out_dir, "NOT-MAPPED-ACTORS.tsv"), ("new_line", "era", "actor_id", "actor", "action", "object"), nm_rows)
        so_rows = same_name_things(orig, born, amap_new, owner_name, new_line, cut, idmap)
        tsv(os.path.join(out_dir, "SECOND-OWNER.tsv"), ("role", "id", "name", "old_line", "new_line", "new_id", "birth_row", "what", "rows_as_actor_before_cut", "rows_as_actor_after_cut"), so_rows)
        ments = mentions_left(orig, amap_old, new_line)
        tsv(os.path.join(out_dir, "OLD-ACTOR-MENTIONS-LEFT.tsv"), ("new_line", "piece", "row_object"), ments)
        with open(pack_path, encoding="utf-8") as fh:
            roots = set(_load("awigos_or1_genesis_order_roots", GENESIS_PATH).pack_roots(json.load(fh))[0])
        dr, nrows, nc = held_pack_drafts(cand, cut, roots)
        tsv(os.path.join(out_dir, "Z-HELD-PACK-DRAFTS.tsv"), ("kind", "new_line", "draft", "class", "action", "actor"), [("DRAFT", a, b, "draft", "draft-rule", cand.names.get(cand.heads[a - 1][0], "")) for a, b, c in dr] + [("NAMING", a, b, c, d, e) for a, b, c, d, e in nrows])
        era_ct = {"creator-assertion": 0, "law-act": 0}
        for r in dep:
            era_ct[r[1]] += 1
        census_after = {}
        for r in nm_rows:
            census_after[r[3]] = census_after.get(r[3], 0) + 1
    emit("(i) THE ONE ROW %s" % ("yes: one oath row at new line %d, actor %s (the creator), cite %s (the sealing row's form), object %s born by it and carrying the block's hash, target %s (the body)" % (cut + 1, S.creatorname, SEAL_NAME, S.office, S.bodyname) if ok1 else "NO: " + "; ".join(p1[:5])))
    emit("(ii) THE SAME ROWS %s" % ("yes: the copy less its oath row under the inverse of one map equals the input row for row; %d ids (%d moved by one), %d names plus one" % (len(idmap), sum(1 for o, n in idmap.items() if o != n), len(cand.names)) if ok2 else "NO: " + "; ".join(p2[:5])))
    emit("     BIRTH IDS %s" % ("yes: every birth row's id is its own line position" if ok7 else "NO: " + "; ".join(p7[:5])))
    # the copy read AGAIN by the independent reading: the oath row is the last z row, every row after it a y row (NOTE[OR1] skipped when a test hands in its own reading)
    ok3c, p3c = True, []
    if injected is None and not cite_map:          # NOTE[OR1] the independent reading ranks a row by its cite, which the cite map moves; under the cite map the copy equals the input row for row but the cite (check (vi)), so the input's reading stands
        try:
            again = zy_reading(out_dir, read_candidate(out_dir), cut, pack_path, ledger_path)
            want = [True] * (cut + 1) + [False] * (cand.n - cut)
            if again != want:
                ok3c, p3c = False, ["the independent reading of the copy places the oath row or a row beside it on the wrong side of the cut (first at copy line %d)" % (next(k for k in range(len(want)) if k >= len(again) or again[k] != want[k]) + 1)]
        except Refused as e:
            ok3c, p3c = False, [str(e)]
    emit("(iii) THE CUT READ %s" % ("yes: every row before the oath row is a z row and every row after it a y row, read from the input%s; no writer's row cites the sealing form or no rule" % ("" if cite_map else " and again from the copy") if (ok3 and ok3b and ok3c) else "NO: " + "; ".join((p3 + p3b + p3c)[:5])))
    if actor_map:
        if extra_maps:
            n_pcz = sum(1 for k in changed if BR.era(k, cut) == BR.ERA_Z)
            n_pcy = len(changed) - n_pcz
            n_sys = sum(1 for k in BR.era_rows(orig.n, cut, BR.ERA_Z) if orig.heads[k][0] in z_ids and orig.heads[k][0] not in (amap_old, amap_new))          # the z rows of every other actor the z map reached
            n_cite = sum(1 for k in range(min(cut, orig.n)) if orig.heads[k][4] != cand.heads[k][4])
            n_law = sum(1 for k in BR.era_rows(orig.n, cut, BR.ERA_Y) if orig.heads[k][4] != cand.heads[k][4])
            n_fam = sum(1 for k in range(orig.n) if orig.heads[k][0] in fam)
            kind_ct = {}
            for r in dep:
                kind_ct[r[2]] = kind_ct.get(r[2], 0) + 1
            emit("(vi) THE MAPS %s" % ("yes: actor %s (%s) to the owner (%s) on %d rows (%d creator's assertions, %d acts of law); %s z rows to the owner on %d rows; cite map %s: %d rows before the cut now cite the sealing row's form (%s), %d rows after the cut now cite the law (%s, %s; the sealing form on a y row breaks L3), the old cite of each in DEPARTURE.tsv; family resolve: %d rows whose actor was an information thing named like the owner (%s) now act as the owner actor; only the actor and cite columns changed; the old actor acts on 0 rows; DEPARTURE.tsv holds the %d changed rows whole (by kind %s)" % (
                cand.names.get(amap_old), amap_old, amap_new, len(changed), n_pcz, n_pcy, ("ALL (every row before the cut, by position)" if "ALL" in z_actors else ",".join(orig.names.get(z, z) for z in z_ids)) or "no", n_sys, "ON" if cite_map else "off", n_cite, seal0, n_law, LAW_NAME, law_id or "none", n_fam, ",".join(fam) or "none", len(dep), ", ".join("%s %d" % kv for kv in sorted(kind_ct.items()))) if ok6 else "NO: " + "; ".join(p6[:5])))
        else:
            emit("(vi) THE ACTOR MAP %s" % ("yes: %s (%s) to the owner (%s) on %d rows of %d (%d before the cut, creator's assertions; %d after it, the owner's acts of law); only the actor column changed; the old actor acts on 0 rows; DEPARTURE.tsv holds the %d rows whole" % (
            cand.names.get(amap_old), amap_old, amap_new, len(changed), cand.n, era_ct["creator-assertion"], era_ct["law-act"], len(dep)) if ok6 else "NO: " + "; ".join(p6[:5])))
        emit("     THE SYSTEM's ACTS %s" % ("yes: %d rows after the cut of an operation the law %s gives to the SYSTEM alone (%s, read from the law's text, no list) now act as the SYSTEM (%s), not as the owner; %d rows of such an operation stand before the cut as the creator's assertions; DEPARTURE.tsv holds them (kind system-act)" % (len(sys_idx), SYSTEM_ACTS_LAW, ", ".join(sorted(sys_ops.values())) or "none", sys_id or "none", nz) if okS else "NO: " + "; ".join(pS[:5])))
        emit("     rows left alone: %d rows by another actor (%s), LISTED in NOT-MAPPED-ACTORS.tsv, never mapped; %d rows name the old actor as object or target (no act), LISTED in OLD-ACTOR-MENTIONS-LEFT.tsv" % (len(nm_rows), ", ".join("%s %d" % kv for kv in sorted(census_after.items(), key=lambda kv: -kv[1])), len(ments)))
        emit("     Z-HELD-PACK-DRAFTS.tsv: %d drafts of the old pack stay in z; %d rows before the cut name them (%s)" % (len(dr), len(nrows), ", ".join("%s %d" % kv for kv in sorted(nc.items(), key=lambda kv: -kv[1]))))
    emit("(v) THE BLOCK HASH %s" % ("yes: %s over lines 1 to %d, recomputed from the copy as written under the start seal's scheme (%s over %s)" % (h, cut, SCHEME_DIGEST, SCHEME_ENCODING) if ok5 else "NO: " + "; ".join(p5)))
    code = 0 if (ok1 and ok2 and ok7 and ok3 and ok3b and ok3c and ok5 and ok6) else 1
    if rowcheck:
        rc_in, reds_in, cells_in, _, cases_in = run_rowcheck(in_dir, os.path.join(out_dir, "row-check-input"))
        rc_out, reds_out, cells_out, _, cases_out = run_rowcheck(out_dir, os.path.join(out_dir, "row-check"))
        labelled = [("input", r) for r in reds_in if not isinstance(r[0], int)] + [("copy", r) for r in reds_out if not isinstance(r[0], int)]          # NOTE[G-2] a labelled red holds no row to move: the step refuses it by name and compares the numbered reds only
        for where, r in labelled:
            emit("     REFUSED BY NAME: the checker over the %s holds a red labelled '%s' (%s %s): %s" % (where, r[0], r[1], r[2], r[3]))
        if labelled:
            code = 1
        reds_in = [r for r in reds_in if isinstance(r[0], int)]
        reds_out = [r for r in reds_out if isinstance(r[0], int)]
        okk, pk = compare_cases(cases_in, cases_out, same=not actor_map)
        named_cases = {c[0]: c for c in cases_out[2]}
        emit("(iii) THE WORKED REGION CASES over the input: %s read, %s red; over the copy: %s read, %s red; the same rows %s; %s%s" % (
            cases_in[0], cases_in[1], cases_out[0], cases_out[1], "yes" if cases_in[2] == cases_out[2] else "NO",
            " ".join("%s %s" % (c, "REFUSED by %s, agrees %s" % (named_cases[c][4], named_cases[c][5]) if c in named_cases else "not read") for c in ("C03b", "C12b", "C15b", "C16b")), "" if okk else " (RED: " + "; ".join(pk) + ")"))
        if not okk:
            code = 1
        if actor_map:
            # NOTE[OR1] under the map the refusals of the checker MOVE by design (an owner act after the cut must lie in a region in force): the sets are not compared; every refusal over the copy is LISTED, those the input has too are CC4's declared exceptions, the rest are for mtr's word
            mv = lambda n: n if n <= cut else n + 1
            before_set = {(mv(r[0]), r[1], r[2]) for r in reds_in}
            rows_l, kinds = [], {}
            for r in reds_out:
                if r[1] == "c5region":          # NOTE[OR1] a gate act that lies in no region in force is never a declared exception: it is for mtr's word, owned by RG1 or CC4, whether or not the input has it too
                    cls = "REGION: the act lies in no region in force (check 5): for mtr's word, owned by RG1 or CC4"
                else:
                    cls = "DECLARED (also over the input, CC4's exception)" if (r[0], r[1], r[2]) in before_set else "NEW UNDER THE MAP: for mtr's word, owned by RG1 or CC4"
                rows_l.append((r[0], "creator-assertion" if r[0] <= cut else ("end-seal" if r[0] == cut + 1 else "law-act"), r[1], r[2], r[3], cls))
                kinds[(r[1], cls.split(" ")[0])] = kinds.get((r[1], cls.split(" ")[0]), 0) + 1
            tsv(os.path.join(out_dir, "LISTED-REFUSALS.tsv"), ("new_line", "era", "check", "object", "refusal", "class"), rows_l)
            oath_red = [r for r in reds_out if r[0] == cut + 1]
            emit("(iii) THE CHECKER over the copy UNDER THE MAP: %d refusals (over the input %d); by kind %s; every one a line of LISTED-REFUSALS.tsv, UNLISTED 0; the end seal's cells (c1 c2 c3 c4 c5cite c5region c6 c7 l25 c06) %s%s" % (
                len(reds_out), len(reds_in), ", ".join("%s %s %d" % (k[0], k[1], v) for k, v in sorted(kinds.items())), " ".join(cells_out[cut + 1][3:]) if (cut + 1) in cells_out else "none",
                " (RED: the end seal itself is refused: %s)" % oath_red[0][3] if oath_red else ""))
            if oath_red:
                code = 1
        else:
            okc, pc, oath_cells, diff = compare_checker(reds_in, reds_out, cells_in, cells_out, cut)
            emit("(iii) THE CHECKER over the input: %d refusals; over the copy: %d refusals; the oath row's cells (c1 c2 c3 c4 c5cite c5region c6 c7 l25 c06) %s; rows whose cells differ under the cut: %d %s" % (
                len(reds_in), len(reds_out), " ".join(oath_cells[3:]) if oath_cells else "none", diff, "" if okc else "(RED: " + "; ".join(pc[:5]) + ")"))
            if not okc:
                code = 1
    after = tuple(sha_of(os.path.join(in_dir, f)) for f in files)
    ok4 = before == after
    emit("(iv) THE INPUT UNCHANGED %s (rows %s, names %s, ORDER.txt %s)" % ("yes" if ok4 else "NO", after[0][:8], after[1][:8], after[2][:8]))
    if not ok4:
        code = 1
    if do_plants:
        for name, red, how in plants(cand, S, cut, idmap, is_z, order_text_, h, canon, (orig, amap_old, amap_new, changed, z_ids, seal0, cite_map, fam, law_id, sysact, sys_idx, sys_pack) if actor_map else None):
            emit("%s: %s (%s)" % (name, "RED as it must be" if red else "NOT REFUSED: the check cannot fail", how))
            if not red:
                code = 1
    with open(os.path.join(out_dir, "CHECKS.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    with open(os.path.join(out_dir, "COUNT.txt"), "w", encoding="utf-8") as fh:
        fh.write("rows in %d, rows out %d; z %d (lines 1 to %d), the oath row line %d, y %d (lines %d to %d); ids %d, moved by one %d; names in %d, out %d\n" % (
            cand.n, len(lines), cut, cut, cut + 1, cand.n - cut, cut + 2, len(lines), len(idmap), sum(1 for o, n in idmap.items() if o != n), len(cand.names), len(named)))
    with open(os.path.join(out_dir, "INPUTS.txt"), "w", encoding="utf-8") as fh:
        fh.write("%s  candidate-founding.lines (input)\n%s  candidate-names.tsv (input)\n%s  ORDER.txt (input)\n%s  oath_row.py\n" % (after[0], after[1], after[2], sha_of(os.path.abspath(__file__))))
    return code, report


def main(argv):
    args = list(argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 3
    kw = {"cite_map": False, "z_actors": (), "actor_map": None, "owner_name": "owner", "pack_path": PACK_DEFAULT, "ledger_path": LEDGER_DEFAULT, "rowcheck": False, "do_plants": False, "op": OP_NAME, "office": OFFICE_NAME, "body": BODY_NAME, "creator": None, "blobs": []}
    in_dir, out = None, None
    val = {"--pack": "pack_path", "--ledger": "ledger_path", "--op": "op", "--office": "office", "--body": "body", "--creator": "creator", "--actor-map": "actor_map", "--owner-name": "owner_name", "--z-actors": "z_actors"}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--out" and i + 1 < len(args):
            out = args[i + 1]
            i += 2
        elif a in val and i + 1 < len(args):
            kw[val[a]] = args[i + 1]
            i += 2
        elif a == "--blobs" and i + 1 < len(args):
            kw["blobs"].append(args[i + 1])
            i += 2
        elif a == "--cite-map":
            kw["cite_map"] = True
            i += 1
        elif a == "--rowcheck":
            kw["rowcheck"] = True
            i += 1
        elif a == "--plants":
            kw["do_plants"] = True
            i += 1
        elif not a.startswith("--") and in_dir is None:
            in_dir = a
            i += 1
        else:
            print("bad argument: %s" % a)
            return 3
    if not in_dir or not out:
        print("usage: oath_row.py DIR --out OUT [--rowcheck] [--plants] [--pack PATH] [--ledger PATH] [--op NAME] [--office NAME] [--body NAME] [--creator NAME] [--blobs DIR ...] [--actor-map NAME] [--owner-name NAME] [--z-actors NAME,...] [--cite-map]")
        return 3
    if os.path.abspath(out) == os.path.abspath(in_dir):
        print("the output folder is the input folder: the input is never written")
        return 3
    if isinstance(kw["z_actors"], str):
        kw["z_actors"] = [x for x in kw["z_actors"].split(",") if x]
    code, _ = run(in_dir, out, **kw)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
