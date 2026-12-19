#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and reading tooling (a read-only script that reads the module tables of the lab's own kernel from its
# guest image and writes them as measured expectation rows of the contract store). NON-GOAL: no offensive capability of any kind.
# The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP4 A3 / batch C (design/74 part P2: scripts first) — THE MODULE TABLES AS MEASURED ROWS, no model head.

  python3 tools/contract/modtables.py --live --raw RAW.txt --events EVENTS.jsonl     read the guest, file the raw, write the events
  python3 tools/contract/modtables.py --from-raw RAW.txt --events EVENTS.jsonl       re-derive the events from a filed raw (no guest)

The only thing run on the guest is the constant REMOTE below: `cd`, `modinfo` (a reader), `grep` over modules.dep, modules.alias and
modules.builtin (reads), and `echo`. Nothing is written on the guest, nothing is booted, no module is loaded. If a name of the module
list is in neither modules.dep nor modules.builtin the run REDS naming it. A module that is built into the lab kernel (xhci_hcd:
CONFIG_USB_XHCI_HCD=y) has no .ko and no modules.dep line, and is written as a BUILT-IN row from modules.builtin.

The events file is the batch writer's input (`store.py --append-batch`): lines `{"file", "event"}`: the family's PIN, its MEASURED
ROW events (provenance SCRIPT) and one UNTESTED GRADE per row (graded by SCRIPT: the rows are what the guest's tables say; no held
boot record separates a table line from the behavior it implies). A re-run on the same guest, or a re-derivation from the same raw,
gives the same bytes.

THE INSTRUMENT READS AND NEVER GATES: it is called from no close, sweep or gate step.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))

KERNEL = "6.8.0-134-generic"
MODULES = ("xhci-pci", "xhci-pci-renesas", "xhci_hcd", "usb-storage", "uas", "usbhid", "hid", "hid-generic",
           "ahci", "libahci", "nvme", "nvme-core")
FAMILY = "LX6812-MOD"
STORE_FILE = "linux-6.8.12-modules.jsonl"
RUN_TREE = "ubuntu-6.8.0-134-lab"
DAY = "2026-10-10"
RAW_REPO_PATH = ("planning/evidence/C9-IP4-THE-HARVEST-FILLS-THE-STORE-FOR-THE-MINIMAL-SETS-FAMILIES-IN-LARGE-BATCHES-AND-THE-CHEAP-ROWS-ARE-REVIEWED/"
                 "raw-module-tables.txt")


def _norm(name):
    return name.replace("-", "_")


def _alt(names):
    return "|".join(sorted({n for m in names for n in (m, _norm(m), m.replace("_", "-"))}))


# THE ONE COMMAND RUN ON THE GUEST (a constant; read-only: cd, modinfo, grep, echo)
REMOTE = ("K=%s; cd /lib/modules/$K || exit 3; "
          "for m in %s; do echo \"@@MOD $m\"; modinfo -k $K -F filename $m 2>&1; echo \"@@DEPENDS $m\"; modinfo -k $K -F depends $m 2>&1; done; "
          "echo \"@@MODULES.DEP\"; grep -E '(^|/)(%s)\\.ko[^/]*:' modules.dep; "
          "echo \"@@MODULES.BUILTIN\"; grep -E '(^|/)(%s)\\.ko$' modules.builtin; "
          "echo \"@@MODULES.ALIAS\"; grep -E ' (%s)$' modules.alias; "
          "echo \"@@END\"") % (KERNEL, " ".join(MODULES), _alt(MODULES), _alt(MODULES), "|".join(sorted({_norm(m) for m in MODULES})))
SSH = ["<SSH-INVOCATION>", "-i", os.path.expanduser("<KEYPATH>"), "-o", "StrictHostKeyChecking=no",
       "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes",
       "<GUEST>"]

DEP_LINE = re.compile(r"^(?P<mod>[^:\s]+):\s*(?P<deps>.*)$")


class ModError(Exception):
    pass


def _modname_of_path(p):
    base = os.path.basename(p)
    return re.sub(r"\.ko(\..*)?$", "", base)


def read_live(runner=subprocess.run):
    """The raw text of the one remote command. Raises ModError if the guest cannot be read."""
    r = runner(SSH + [REMOTE], capture_output=True, timeout=120)
    if r.returncode != 0:
        raise ModError("the guest read failed (rc %d): %s" % (r.returncode, r.stderr.decode("utf-8", "replace").strip()[:200]))
    return r.stdout.decode("utf-8")


def parse_raw(raw, modules=MODULES):
    """The tables from a raw: {module: dict(kind 'MODULE' or 'BUILTIN', dep_line, dep_text, chain, direct, alias_first_line,
    aliases[list], builtin_line)}. Raises ModError naming a module that is in neither modules.dep nor modules.builtin."""
    lines = raw.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    section = None
    dep, builtin, alias, direct = {}, {}, {}, {}
    cur = None
    for i, ln in enumerate(lines, 1):
        if ln.startswith("@@MOD "):
            section, cur = "mod", ln[len("@@MOD "):].strip()
            continue
        if ln.startswith("@@DEPENDS "):
            section, cur = "depends", ln[len("@@DEPENDS "):].strip()
            continue
        if ln.startswith("@@MODULES.DEP"):
            section = "dep"
            continue
        if ln.startswith("@@MODULES.BUILTIN"):
            section = "builtin"
            continue
        if ln.startswith("@@MODULES.ALIAS"):
            section = "alias"
            continue
        if ln.startswith("@@END"):
            section = None
            continue
        if section == "depends" and ln.strip() and not ln.startswith("modinfo: ERROR"):
            direct[cur] = [x for x in ln.strip().split(",") if x]
        elif section == "dep":
            m = DEP_LINE.match(ln)
            if m:
                dep[_norm(_modname_of_path(m.group("mod")))] = (i, ln, [_modname_of_path(x) for x in m.group("deps").split() if x])
        elif section == "builtin":
            if ln.strip():
                builtin[_norm(_modname_of_path(ln.strip()))] = (i, ln.strip())
        elif section == "alias":
            m = re.match(r"^alias (\S+) (\S+)$", ln)
            if m:
                a = alias.setdefault(_norm(m.group(2)), [None, []])
                if a[0] is None:
                    a[0] = i
                a[1].append(m.group(1))
    out = {}
    for name in modules:
        n = _norm(name)
        if n in dep:
            i, text, chain = dep[n]
            out[name] = {"kind": "MODULE", "dep_line": i, "dep_text": text, "chain": chain, "direct": direct.get(name, []),
                         "alias_first_line": alias.get(n, [None, []])[0], "aliases": alias.get(n, [None, []])[1]}
        elif n in builtin:
            i, text = builtin[n]
            out[name] = {"kind": "BUILTIN", "builtin_line": i, "builtin_text": text,
                         "alias_first_line": None, "aliases": []}
        else:
            raise ModError("module %r is in neither modules.dep nor modules.builtin of %s: nothing to write for it" % (name, KERNEL))
    return out


class _Ids:
    """Row ids in the shape the premises reader recognises (family-M<n>), numbered in the order the rows are written."""

    def __init__(self):
        self.n = 0

    def next(self):
        self.n += 1
        return "%s-M%d" % (FAMILY, self.n)


def events(tables, raw_path=RAW_REPO_PATH, modules=MODULES):
    """The events (list of {"file", "event"}): the PIN, per module its ROW(s) and the UNTESTED SCRIPT GRADEs."""
    ev = []
    ids = _Ids()
    pin = {"ev": "PIN", "family": FAMILY, "day": DAY,
           "read_tree": "none: batch C reads no source; its rows are MEASURED from the lab guest's own module tables",
           "read_detail": "no kernel source is read for this family; each row cites a line of the raw table read from the guest by read-only ssh",
           "run_tree": RUN_TREE,
           "run_detail": "the lab guest's /lib/modules/%s (modules.dep, modules.alias, modules.builtin and modinfo), read by read-only ssh; "
                         "/boot/config-%s line 2 names upstream 6.8.12" % (KERNEL, KERNEL),
           "hole": "the tables are the guest image's as of the read; the guest also holds 6.8.0-136, whose tables are its own and are not read here"}
    ev.append({"file": STORE_FILE, "event": pin})
    for name in modules:
        t = tables[name]
        if t["kind"] == "BUILTIN":
            rid = ids.next()
            ev.append({"file": STORE_FILE, "event": {
                "ev": "ROW", "id": rid, "family": FAMILY,
                "source": {"kind": "MEASURED", "tree": RUN_TREE, "serial": raw_path, "line": t["builtin_line"]},
                "path": "module table: %s" % name,
                "act": "%s is BUILT INTO the lab kernel: modules.builtin lists %s; it has no .ko and no modules.dep line." % (name, t["builtin_text"]),
                "condition": "The lab guest's /lib/modules/%s tables." % KERNEL,
                "prediction": "No module load of %s appears in any boot; its code is in the kernel image." % name,
                "check": None, "provenance": {"class": "SCRIPT"}, "nondeterministic": False, "note": ""}})
            ev.append({"file": STORE_FILE, "event": _grade(rid)})
            continue
        chain = t["chain"]
        rid = ids.next()
        order = ", ".join(chain) if chain else "none"
        ev.append({"file": STORE_FILE, "event": {
            "ev": "ROW", "id": rid, "family": FAMILY,
            "source": {"kind": "MEASURED", "tree": RUN_TREE, "serial": raw_path, "line": t["dep_line"]},
            "path": "module table: %s -> modules.dep" % name,
            "act": "modules.dep: %s loads after, in this order: %s (modinfo depends, direct: %s)." % (
                name, order, ", ".join(t["direct"]) if t["direct"] else "none"),
            "condition": "The lab guest's /lib/modules/%s tables." % KERNEL,
            "prediction": "A modprobe of %s loads %s first, then %s, and no other module." % (name, order, name) if chain
            else "A modprobe of %s loads %s alone." % (name, name),
            "check": None, "provenance": {"class": "SCRIPT"}, "nondeterministic": False, "note": ""}})
        ev.append({"file": STORE_FILE, "event": _grade(rid)})
        if t["aliases"]:
            rid = ids.next()
            cls = [a for a in t["aliases"] if a.startswith("pci:") and "bc" in a and "sc" in a and "v*d*" in a]
            ev.append({"file": STORE_FILE, "event": {
                "ev": "ROW", "id": rid, "family": FAMILY,
                "source": {"kind": "MEASURED", "tree": RUN_TREE, "serial": raw_path, "line": t["alias_first_line"]},
                "path": "module table: %s <- modules.alias" % name,
                "act": "modules.alias maps %d pattern(s) to %s; the first is %s%s." % (
                    len(t["aliases"]), name, t["aliases"][0], ("; a device-class pattern: %s" % cls[0]) if cls else ""),
                "condition": "The lab guest's /lib/modules/%s tables." % KERNEL,
                "prediction": "A device whose modalias matches one of these %d pattern(s) makes modprobe-by-alias load %s." % (len(t["aliases"]), name),
                "check": None, "provenance": {"class": "SCRIPT"}, "nondeterministic": False, "note": ""}})
            ev.append({"file": STORE_FILE, "event": _grade(rid)})
    return ev


def _grade(rid):
    return {"ev": "GRADE", "row": rid, "against": "C9-IP4-guest-tables", "grade": "UNTESTED", "record": None, "also": [],
            "day": DAY, "graded_by": "SCRIPT", "head": None, "unreviewed": False, "strength": None,
            "note": "measured from the guest's tables by script; no held boot record separates this table line from the load behavior it implies"}


def dumps(ev):
    """The events as the bytes written: one JSON object a line, keys in the order built (deterministic)."""
    return "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in ev)


def main(argv=None):
    ap = argparse.ArgumentParser(description="C9-IP4 batch C: the lab guest's module tables as MEASURED rows (no model head).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", action="store_true", help="read the guest by read-only ssh (the constant REMOTE) and file the raw")
    g.add_argument("--from-raw", metavar="RAW", help="re-derive the events from a filed raw; no guest")
    ap.add_argument("--raw", metavar="RAW", help="with --live: where the raw is written")
    ap.add_argument("--events", metavar="EVENTS.jsonl", required=True)
    ap.add_argument("--modules", help="comma list overriding the module list (the plant names a module the guest lacks)")
    a = ap.parse_args(argv)
    mods = tuple(x for x in a.modules.split(",") if x) if a.modules else MODULES
    try:
        if a.live:
            if not a.raw:
                print("RED USAGE: --live needs --raw RAW")
                return 2
            raw = read_live()
            with open(a.raw, "w", encoding="utf-8") as fh:
                fh.write(raw)
        else:
            with open(a.from_raw, encoding="utf-8") as fh:
                raw = fh.read()
        tables = parse_raw(raw, mods)
    except ModError as e:
        print("RED MODTABLES: %s" % e)
        return 1
    ev = events(tables, RAW_REPO_PATH, mods)
    with open(a.events, "w", encoding="utf-8") as fh:
        fh.write(dumps(ev))
    rows = sum(1 for e in ev if e["event"]["ev"] == "ROW")
    print("MODTABLES: %d module(s), %d ROW(s), %d event line(s) -> %s" % (len(mods), rows, len(ev), a.events))
    return 0


if __name__ == "__main__":
    sys.exit(main())
