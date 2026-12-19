#!/usr/bin/env python3
# Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · OS-architecture vocabulary
# (THE SECOND DEFINITION of AWIG-RN1B: design/79 v0.27 W9, W10, W13, C03, C06 and C11 read as SETS OF DOTS,
# written from the TEXT ALONE and apart from the module it is compared with, so a shared error cannot pass both).
# NON-GOAL: no offensive capability. Validated by running its module. Full declaration: SCOPE-STATEMENT.md.
"""THE SECOND DEFINITION (AWIG-RN1B, design/81 section 6 kind (g), mtr :8705).

SOURCE: design/79-THE-FOUNDATION-AS-FORMULAS.md v0.27, sha256
dd13f977ed3764e5d2d3805e0e10f4a7fb8a6592b6b633259ace89d3657c5103, its TEXT of W6 (SEGMENT, ORDER,
RUNS), W9, W10, W13, C03, C06 and C11, and nothing else. This file was written and hashed (SECOND-HASH.txt in
the RN1B evidence folder) BEFORE the module was opened. It imports nothing.

NAMING RULE OF THIS FILE: every function and constant starts with ds_ or DS_ and every local name starts with z,
so that no name here can equal a name of the module, which this file was written without seeing.

THE FORMS:
  A DOT SET is a frozenset of whole-number LINE POSITIONS of one line; BEFORE is the smaller position (W6).
  A BOX is a dict {DIMENSION NAME: DOT SET}, one SEGMENT per position DIMENSION (W13).
  A CLASS is a DOT SET (a DOT, a SEGMENT, or RUNS named as one CLASS) at the MEASURE (W10).
  A POINT is a dict {DIMENSION NAME: POSITION}.

READINGS THE TEXT LEAVES OPEN, AND THE ONE THIS FILE TAKES (each is a place a difference may be listed):
  R1 W13: a common DIMENSION on which W9 REFUSES (a one-dot side) makes the BOX RULE answer REFUSED, whatever the
     other DIMENSIONS read (C06: "a child one cell wide is read by its cells, since 9 refuses a one-dot side").
  R2 W13: two BOXES the SAME on every DIMENSION are ONE BOX, so neither is NESTED in the other.
  R3 W10: the CONFLICT CHECK names all three findings (CLASSES with a DOT outside G, DOTS in two CLASSES, HOLES);
     the text reads the outside finding first ("then for every dot x of G") and either refuses.
  R4 W10: a DEFINITION the CONFLICT CHECK REFUSES is NOT ATTACHED, so the VALUE CHECK answers NOT-ATTACHED for it.
"""

DS_SOURCE = "design/79 v0.27 sha256 dd13f977ed3764e5d2d3805e0e10f4a7fb8a6592b6b633259ace89d3657c5103"

DS_W9_ANSWERS = ("UR", "AD", "IN", "NS", "EM", "NSi", "EMi", "SAME", "REFUSED")


def ds_dots(zj, zk):
    """W6: THE SEGMENT S(j, k) AS ITS DOT SET, the DOTS from position j to position k, j BEFORE OR SAME AS k."""
    if zj > zk:
        raise ValueError("DS-NOT-A-SEGMENT: start after stop")
    return frozenset(range(zj, zk + 1))


def ds_is_run(zs):
    """W6: a DOT SET is ONE SEGMENT when no DOT lies between its first and last DOT outside it."""
    if not zs:
        return False
    zlo = min(zs)
    zhi = max(zs)
    for zp in range(zlo, zhi + 1):
        if zp not in zs:
            return False
    return True


def ds_w9(za, zb):
    """W9 FOR za AGAINST zb, two DOT SETS of one line, each ONE SEGMENT; READ BY THE PROCEDURE, NEVER BY THE TABLE.

    A one-dot side is REFUSED (W9: never a DOT and never a one-dot SEGMENT; they are read by membership, W10).
    (0) the SAME DOTS: SAME, not a W9 word, ONE SEGMENT.
    (1) za INSIDE zb (every DOT of za a DOT of zb): NS if an END of za is an END of zb, else EM;
        zb INSIDE za: NSi or EMi.
    (2) else no common DOT: UR.
    (3) else exactly one common DOT and it is an END of each: AD.
    (4) else IN.
    """
    if not (ds_is_run(za) and ds_is_run(zb)):
        raise ValueError("DS-NOT-A-SEGMENT: outside the bound (W9 reads such a set as its runs)")
    if len(za) < 2 or len(zb) < 2:
        return "REFUSED"
    zea = frozenset((min(za), max(za)))
    zeb = frozenset((min(zb), max(zb)))
    if za == zb:
        return "SAME"
    if za <= zb:
        return "NS" if (zea & zeb) else "EM"
    if zb <= za:
        return "NSi" if (zeb & zea) else "EMi"
    zcommon = za & zb
    if not zcommon:
        return "UR"
    if len(zcommon) == 1:
        zx = min(zcommon)
        if zx in zea and zx in zeb:
            return "AD"
    return "IN"


def ds_box_word(zbox_a, zbox_b):
    """W13 THE BOX RULE FOR zbox_a AGAINST zbox_b.

    W9 is read on each position DIMENSION both declare; a DIMENSION with the SAME DOTS reads as INSIDE in both
    directions and at the edge. UR if UR on any; else AD if AD on any; else INSIDE if, in one direction, INSIDE or
    SAME on every DIMENSION: NS if NS or SAME on any and EM if EM on every one, the direction given by the
    DIMENSIONS that are not SAME; else IN. SAME on every DIMENSION: ONE BOX (R2). Declared on no common DIMENSION:
    LISTED. A W9 REFUSAL on any common DIMENSION: REFUSED (R1).
    """
    zcommon_dims = sorted(set(zbox_a) & set(zbox_b))
    if not zcommon_dims:
        return "LISTED"
    zwords = [ds_w9(zbox_a[zn], zbox_b[zn]) for zn in zcommon_dims]
    if "REFUSED" in zwords:
        return "REFUSED"
    if all(zw == "SAME" for zw in zwords):
        return "SAME"
    if "UR" in zwords:
        return "UR"
    if "AD" in zwords:
        return "AD"
    if all(zw in ("NS", "EM", "SAME") for zw in zwords):
        return "NS" if any(zw in ("NS", "SAME") for zw in zwords) else "EM"
    if all(zw in ("NSi", "EMi", "SAME") for zw in zwords):
        return "NSi" if any(zw in ("NSi", "SAME") for zw in zwords) else "EMi"
    return "IN"


def ds_world_nesting(zboxes):
    """W13 COMPUTED NESTING over a WORLD of ENTITIES 0..n-1, entity i given the BOX zboxes[i].

    Entity i is NESTED in entity j when the BOX of i is INSIDE the BOX of j by THE BOX RULE (NS or EM, i against j);
    NESTING IS TRANSITIVE, so the TRANSITIVE CLOSURE is taken. Returns (the BOX RULE word for every ordered pair
    (i, j), i != j, as a dict; for each j the sorted tuple of the i NESTED in j).
    """
    zn = len(zboxes)
    zword = {}
    for zi in range(zn):
        for zj in range(zn):
            if zi != zj:
                zword[(zi, zj)] = ds_box_word(zboxes[zi], zboxes[zj])
    zheld = {}
    for zj in range(zn):
        zheld[zj] = set()
        for zi in range(zn):
            if zi != zj and zword[(zi, zj)] in ("NS", "EM"):
                zheld[zj].add(zi)
    zgrew = True
    while zgrew:
        zgrew = False
        for zj in range(zn):
            for zi in list(zheld[zj]):
                for zk in list(zheld[zi]):
                    if zk not in zheld[zj]:
                        zheld[zj].add(zk)
                        zgrew = True
    return zword, {zj: tuple(sorted(zheld[zj])) for zj in range(zn)}


def ds_cells(zbox):
    """C06: THE CELLS OF A BOX, every POINT whose value on each DIMENSION is a DOT of the BOX's SEGMENT there,
    written as a tuple of (DIMENSION NAME, POSITION) pairs in DIMENSION-name order."""
    zout = [()]
    for zname in sorted(zbox):
        zout = [zp + ((zname, zv),) for zp in zout for zv in sorted(zbox[zname])]
    return frozenset(zout)


def ds_breakdown(zparent, zchildren):
    """C06 A MECE BREAKDOWN, READ BY CELLS: a parent and its children, each a BOX; the children pairwise separate
    (no CELL in two children), together the parent's CELLS (no parent CELL in no child, no child CELL outside the
    parent). A child one cell wide is read by its CELLS, since W9 refuses a one-dot side; every child is so read.

    Returns ("MECE" or "NOT-MECE", the CELLS in two or more children, the parent's CELLS in no child,
    the children's CELLS outside the parent), each a sorted tuple.
    """
    zparent_cells = ds_cells(zparent)
    zheld_by = {}
    for zchild in zchildren:
        for zc in ds_cells(zchild):
            zheld_by[zc] = zheld_by.get(zc, 0) + 1
    ztwo = tuple(sorted(zc for zc in zheld_by if zheld_by[zc] >= 2))
    zholes = tuple(sorted(zc for zc in zparent_cells if zc not in zheld_by))
    zoutside = tuple(sorted(zc for zc in zheld_by if zc not in zparent_cells))
    zverdict = "MECE" if not (ztwo or zholes or zoutside) else "NOT-MECE"
    return (zverdict, ztwo, zholes, zoutside)


def ds_region_holds(zregion, zpoint):
    """C11 A SCOPE, A REGION: a set of named DIMENSIONS with one CLASS on each; a POINT is in the REGION when its value
    is a member of the CLASS on every DIMENSION (W10: x is in a CLASS when it is a DOT of it). A REGION over one
    DIMENSION is a CLASS. A POINT with no value on a DIMENSION of the REGION: LISTED (outside the bound)."""
    for zname in sorted(zregion):
        if zname not in zpoint:
            return "LISTED"
        if zpoint[zname] not in zregion[zname]:
            return "NONMEMBER"
    return "MEMBER"


def ds_class_check(zg_lo, zg_hi, zclasses):
    """W10 THE CONFLICT CHECK, when the DEFINITION is declared, over the range G = S(g_lo, g_hi) at the MEASURE.

    zclasses: a sequence of CLASSES, each a non-empty DOT SET, named by their place 0..n-1.
    First a CLASS with a DOT outside G is refused by name; then for every DOT x of G, count the CLASSES holding it:
    two or more is a DOT in two CLASSES, zero is a HOLE; either refuses the DEFINITION by name (R3).
    Returns ("PASS" or "REFUSED", the CLASSES outside G, the DOTS in two CLASSES, the HOLES), each a sorted tuple.
    """
    zrange = ds_dots(zg_lo, zg_hi)
    for zc in zclasses:
        if not zc:
            raise ValueError("DS-EMPTY-CLASS: outside the bound (a class is a dot, a segment or runs)")
    zoutside = tuple(zi for zi in range(len(zclasses)) if not (zclasses[zi] <= zrange))
    ztwo = []
    zholes = []
    for zx in sorted(zrange):
        zheld = 0
        for zc in zclasses:
            if zx in zc:
                zheld += 1
        if zheld >= 2:
            ztwo.append(zx)
        elif zheld == 0:
            zholes.append(zx)
    zverdict = "PASS" if not (zoutside or ztwo or zholes) else "REFUSED"
    return (zverdict, zoutside, tuple(ztwo), tuple(zholes))


def ds_value_check(zg_lo, zg_hi, zclasses, zvalue):
    """W10 THE VALUE CHECK: a value falls in the CLASS it is a member of; in none, or in two, it is refused by name.

    A DEFINITION the CONFLICT CHECK refuses is NOT ATTACHED and holds no value (R4).
    Returns ("CLASS", i), ("REFUSED-NONE",), ("REFUSED-TWO", i, j, ...) or ("NOT-ATTACHED",).
    """
    if ds_class_check(zg_lo, zg_hi, zclasses)[0] != "PASS":
        return ("NOT-ATTACHED",)
    zin = tuple(zi for zi in range(len(zclasses)) if zvalue in zclasses[zi])
    if len(zin) == 1:
        return ("CLASS", zin[0])
    if not zin:
        return ("REFUSED-NONE",)
    return ("REFUSED-TWO",) + zin
