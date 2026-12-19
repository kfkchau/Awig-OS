#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling ·
# Vocabulary is OS-architecture and reading tooling (a read-only script that counts, in a filed copy of the public kernel source,
# the lines that touch a port or a device register, and prints how many of them a graded expectation row of the contract store
# explains). NON-GOAL: no offensive capability of any kind. The instrument reads and never gates. Full declaration: SCOPE-STATEMENT.md.
"""C9-IP4 A2b / F5 (design/74 part P2) — THE TIP CENSUS: the coverage denominator, counted before any row exists to fit it.

  python3 tools/contract/tipcensus.py --group seed|A|B [--src DIR]            the sites table, the counts, the wrappers
  python3 tools/contract/tipcensus.py --group A --coverage [--store DIR]      the same, then EXPLAINED over the counted whole

A SITE is a line, outside comments and string literals, that CALLS a port or register touch primitive in one of a group's filed
files. The primitive list is the constant PRIMITIVES below, printed on every run: the port family, the memory-mapped family, the
PCI configuration family, and rdmsr/wrmsr; PLUS ONE LEVEL OF WRAPPERS, found by the script: a function DEFINED in the group's filed
files whose body calls a listed primitive joins the list (its callers in the group's files are sites), and the wrappers are printed.
A declaration or a definition of a primitive's name is not a call. One line is one site (a line with two primitives is one site, and
counts in each of its families).

WHAT THE WHOLE IS, STATED SO IT IS NOT READ FOR MORE: the SITES in the files filed, not the acts a boot performs (one site may be many
acts or none). NOT COUNTED (printed on every run): a site reached through an ops table, a macro off the list, a wrapper two levels
deep, a file not filed (arch/x86/include, include/asm-generic and the xhci header files at this writing), Ubuntu's patches.

COVERAGE: a site is EXPLAINED if some KERNEL row of the store cites its file with a line range that contains the site; the grade
rides beside it (how many of the explained are CONFIRMED); the unexplained are listed in full; a seed row that the drift test
(srccheck.py) flags `pin-drift`, or any row that fails srccheck, explains nothing until it is re-read.

THE INSTRUMENT READS AND NEVER GATES: it writes nothing, it is called from no close, sweep or gate step.
"""
import argparse
import os
import re
import sys

try:
    from . import store as S
    from . import srccheck as C
except ImportError:  # run as a script: tools/contract is sys.path[0]
    import store as S
    import srccheck as C

TAG = "6.8.12"

# the primitive list: family -> regex alternatives matching a whole identifier
PRIMITIVES = {
    "port": ["inb", "outb", "inw", "outw", "inl", "outl", "inb_p", "outb_p", "inw_p", "outw_p", "inl_p", "outl_p",
             "insb", "insw", "insl", "outsb", "outsw", "outsl"],
    "mmio": ["readb", "readw", "readl", "readq", "writeb", "writew", "writel", "writeq",
             "readb_relaxed", "readw_relaxed", "readl_relaxed", "readq_relaxed",
             "writeb_relaxed", "writew_relaxed", "writel_relaxed", "writeq_relaxed",
             "ioread8", "ioread16", "ioread32", "ioread64", "iowrite8", "iowrite16", "iowrite32", "iowrite64",
             "xhci_readl", "xhci_writel", "xhci_read_64", "xhci_write_64"],
    "pcicfg": ["pci_read_config_byte", "pci_read_config_word", "pci_read_config_dword",
               "pci_write_config_byte", "pci_write_config_word", "pci_write_config_dword",
               "pci_bus_read_config_byte", "pci_bus_read_config_word", "pci_bus_read_config_dword",
               "pci_bus_write_config_byte", "pci_bus_write_config_word", "pci_bus_write_config_dword",
               "raw_pci_read", "raw_pci_write"],
    "msr": ["rdmsr", "wrmsr"],
}
FAMILY_OF = {name: fam for fam, names in PRIMITIVES.items() for name in names}

NOT_COUNTED = ("NOT COUNTED: sites reached through an ops table (a function pointer); a macro off the list; a wrapper two levels deep; "
               "a file not filed (arch/x86/include, include/asm-generic, the xhci header files); Ubuntu's patches on top of the tag; and "
               "acts: the whole is SITES, one site may be many acts or none.")

# the groups of filed files (relative to source-v6.8.12/) a census runs over
GROUPS = {
    "seed": ["arch/x86/kernel/tsc.c", "arch/x86/pci/direct.c", "arch/x86/kernel/i8259.c", "drivers/usb/host/pci-quirks.c",
             "drivers/usb/host/xhci-ext-caps.h"],
    "A": ["drivers/usb/host/xhci-pci.c", "drivers/usb/core/hcd-pci.c", "drivers/usb/host/xhci.c", "drivers/usb/host/xhci-mem.c",
          "drivers/usb/host/xhci-ring.c", "drivers/usb/core/hub.c", "drivers/usb/storage/usb.c", "drivers/usb/storage/transport.c",
          "drivers/usb/storage/scsiglue.c", "drivers/scsi/sd.c", "drivers/hid/usbhid/hid-core.c", "drivers/hid/hid-generic.c",
          "drivers/hid/hid-input.c", "drivers/input/evdev.c"],
    "B": ["arch/x86/kernel/i8259.c", "arch/x86/kernel/irqinit.c", "arch/x86/pci/irq.c", "arch/x86/pci/common.c",
          "arch/x86/kernel/e820.c", "arch/x86/kernel/setup.c", "arch/x86/realmode/init.c", "kernel/dma/direct.c", "kernel/dma/mapping.c"],
}
# the store families by the files they read: every family of the store prints its coverage the same way
STORE_FAMILIES = {
    "LX68-CLK": ["arch/x86/kernel/tsc.c"],
    "LX68-PCI": ["arch/x86/pci/direct.c"],
    "LX68-PIC": ["arch/x86/kernel/i8259.c"],
    "LX68-USB": ["drivers/usb/host/pci-quirks.c", "drivers/usb/host/xhci-ext-caps.h"],
    "LX6812-XHCI": ["drivers/usb/host/xhci-pci.c", "drivers/usb/core/hcd-pci.c", "drivers/usb/host/xhci.c",
                    "drivers/usb/host/xhci-mem.c", "drivers/usb/host/xhci-ring.c"],
    "LX6812-USBC": ["drivers/usb/core/hub.c"],
    "LX6812-UST": ["drivers/usb/storage/usb.c", "drivers/usb/storage/transport.c", "drivers/usb/storage/scsiglue.c"],
    "LX6812-SD": ["drivers/scsi/sd.c"],
    "LX6812-HID": ["drivers/hid/usbhid/hid-core.c", "drivers/hid/hid-generic.c", "drivers/hid/hid-input.c", "drivers/input/evdev.c"],
    "LX6812-IRQ": ["arch/x86/kernel/i8259.c", "arch/x86/kernel/irqinit.c", "arch/x86/pci/irq.c", "arch/x86/pci/common.c"],
    "LX6812-MEM": ["arch/x86/kernel/e820.c", "arch/x86/kernel/setup.c", "arch/x86/realmode/init.c"],
    "LX6812-DMA": ["kernel/dma/direct.c", "kernel/dma/mapping.c"],
}

_KEYWORDS = {"return", "else", "goto", "case", "if", "while", "for", "do", "sizeof", "defined", "switch"}


def blank_comments(text):
    """The text with every C comment, string literal and character literal replaced by spaces (newlines kept), so line numbers
    and columns hold and nothing inside a comment or a string can be read as code."""
    out = []
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if c == "/" and nxt == "*":
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:j]))
            i = j
        elif c == "/" and nxt == "/":
            j = text.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i))
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and text[j] != c and text[j] != "\n":
                j += 2 if text[j] == "\\" else 1
            j = min(j + 1, n)
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:j]))
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def read_code(path):
    """(raw lines, code lines): the file split on newline only, and the same lines with comments and literals blanked."""
    with open(path, "rb") as fh:
        text = fh.read().decode("utf-8", errors="replace")
    raw = text.split("\n")
    if raw and raw[-1] == "":
        raw.pop()
    code = blank_comments("\n".join(raw)).split("\n")
    return raw, code


def _call_rx(name):
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"\s*\(")


def _def_rx(name):
    """A declaration or definition of `name`: a type (or modifiers and a type) directly before the name, which a call has not."""
    return re.compile(r"^\s*(?:(?:static|extern|inline|noinline|__always_inline|__init|__maybe_unused|const|unsigned|signed)\s+)*"
                      r"(?P<ty>(?:struct\s+\w+\s*\*?|[A-Za-z_]\w*)[\s\*]+)" + re.escape(name) + r"\s*\(")


def calls_in_line(code_line, names):
    """The names of `names` this code line CALLS (not declares or defines)."""
    out = []
    for nm in names:
        if not _call_rx(nm).search(code_line):
            continue
        m = _def_rx(nm).match(code_line)
        if m:
            ty = m.group("ty").split()
            if not ty or ty[0] not in _KEYWORDS:
                continue                     # a type before the name: a declaration or a definition, not a call
        out.append(nm)
    return out


def find_wrappers(files_code):
    """One level of wrappers: {name: (file, def line)} for every function DEFINED in the group whose body calls a listed primitive.
    files_code: {file: code lines}."""
    prim = list(FAMILY_OF)
    found = {}
    for f, code in files_code.items():
        for name, lo, hi in C.functions(code):
            if name in FAMILY_OF or name in found:
                continue
            if any(calls_in_line(code[i], prim) for i in range(lo, hi)):   # the body, after the signature line(s)
                found[name] = (f, lo)
    return found


def census(src_dir, files):
    """The sites of a group: ([site dict], wrappers). A site: file, line, primitive, family, text, wrapper (bool)."""
    files_code = {}
    files_raw = {}
    for f in files:
        p = os.path.join(src_dir, f)
        files_raw[f], files_code[f] = read_code(p)
    wrappers = find_wrappers(files_code)
    names = list(FAMILY_OF) + [w for w in wrappers if w not in FAMILY_OF]
    sites = []
    for f in files:
        for i, cl in enumerate(files_code[f], 1):
            hit = calls_in_line(cl, names)
            hit = [h for h in hit if not (h in wrappers and wrappers[h] == (f, i))]
            if hit:
                sites.append({"file": f, "line": i, "primitive": ",".join(hit), "family": sorted({FAMILY_OF.get(h, "wrapper") for h in hit}),
                              "text": files_raw[f][i - 1].strip(), "wrapper": any(h in wrappers for h in hit)})
    return sites, wrappers


def counts(sites):
    c = {"sites": len(sites), "port": 0, "mmio": 0, "pcicfg": 0, "msr": 0, "wrapper": 0}
    for s in sites:
        for fam in s["family"]:
            c[fam] += 1
    return c


def explained(sites, store, src_root):
    """For each site: (explained?, confirmed?) from the store's KERNEL rows. `src_root` is the folder that HOLDS source-v<tag>/ (as
    srccheck's --src). A row that fails srccheck, or a seed row flagged pin-drift, explains nothing."""
    results = {r["id"]: r for r in C.check_store(store, src_root)}
    grades = {f["id"]: f["grade"] for f in S.fold(store)}
    spans = []   # (file, lo, hi, row id, grade)
    for r in C.kernel_rows(store):
        res = results.get(r["id"])
        if not res or res["status"] != "OK":
            continue
        for tf, lo, hi in res["ranges"]:
            spans.append((tf, lo, hi, r["id"], grades.get(r["id"], "UNTESTED")))
    out = []
    for s in sites:
        hits = [(rid, g) for tf, lo, hi, rid, g in spans if tf == s["file"] and lo <= s["line"] <= hi]
        out.append((bool(hits), any(g == "CONFIRMED" for _r, g in hits), [h[0] for h in hits]))
    return out, results


def coverage_by_family(sites, exp, families=None):
    """[(family, sites, explained, explained and CONFIRMED, [unexplained sites])] over STORE_FAMILIES (or `families`)."""
    rows = []
    for fam, files in (families or STORE_FAMILIES).items():
        idx = [i for i, s in enumerate(sites) if s["file"] in files]
        if not idx:
            continue
        ex = [i for i in idx if exp[i][0]]
        cf = [i for i in idx if exp[i][1]]
        rows.append((fam, len(idx), len(ex), len(cf), [sites[i] for i in idx if not exp[i][0]]))
    return rows


def print_primitives(out):
    out.append("PRIMITIVES (a constant of tools/contract/tipcensus.py; a call, outside comments and string literals):")
    for fam, names in PRIMITIVES.items():
        out.append("  %-7s %s" % (fam, " ".join(names)))


def report(group, src_dir, store=None, coverage=False):
    files = GROUPS[group]
    sites, wrappers = census(src_dir, files)
    out = ["TIP CENSUS group %s (v%s filed copy, %d files)" % (group, TAG, len(files))]
    print_primitives(out)
    out.append("WRAPPERS FOUND (one level: a function defined in the group whose body calls a listed primitive; %d):" % len(wrappers))
    for nm, (f, ln) in sorted(wrappers.items()):
        out.append("  %-34s %s:%d" % (nm, f, ln))
    out.append("SITES TABLE (file:line, primitive, source text):")
    for s in sites:
        out.append("  %s:%d  %s  %s" % (s["file"], s["line"], s["primitive"], s["text"]))
    c = counts(sites)
    out.append("COUNTS: %d sites (port %d, mmio %d, pcicfg %d, msr %d, wrapper-call %d); per file:" % (
        c["sites"], c["port"], c["mmio"], c["pcicfg"], c["msr"], c["wrapper"]))
    for f in files:
        out.append("  %5d  %s" % (sum(1 for s in sites if s["file"] == f), f))
    out.append(NOT_COUNTED)
    if coverage:
        exp, _res = explained(sites, store, os.path.dirname(os.path.abspath(src_dir)))   # srccheck's root holds source-v<tag>/
        out.append("COVERAGE per store family (explained = a KERNEL row, OK at srccheck and not pin-drift, cites the file with a range holding the site):")
        out.append("  %-12s %6s %10s %10s" % ("family", "sites", "explained", "confirmed"))
        cov = coverage_by_family(sites, exp, {k: v for k, v in STORE_FAMILIES.items() if any(f in files for f in v)})
        for fam, n, ex, cf, un in cov:
            out.append("  %-12s %6d %10d %10d" % (fam, n, ex, cf))
        for fam, n, ex, cf, un in cov:
            out.append("UNEXPLAINED SITES of %s (%d):" % (fam, len(un)))
            for s in un:
                out.append("  %s:%d  %s  %s" % (s["file"], s["line"], s["primitive"], s["text"]))
        out.append(NOT_COUNTED)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="C9-IP4 A2b: the tip census of a group of filed kernel files.")
    ap.add_argument("--group", required=True, choices=sorted(GROUPS))
    ap.add_argument("--src", default=os.path.join(C.DEFAULT_SRC, "source-v%s" % TAG), help="the filed copy's folder (default: the unit's evidence folder)")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--store", default=S.DEFAULT_STORE)
    a = ap.parse_args(argv)
    st = S.load(a.store) if a.coverage else None
    for ln in report(a.group, a.src, st, a.coverage):
        print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main())
