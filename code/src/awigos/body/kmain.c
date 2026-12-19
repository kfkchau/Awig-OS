/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the C entry: bring up memory, self-check, announce the digest (C7 P3b-1).
 *
 * boot.S hands us (magic, multiboot-info). We bring up the three memory pieces in order —
 * physical frames (PMM), virtual memory (VMM/paging), the heap — then run a self-check that
 * proves each is FUNCTIONAL, not merely present: the PMM allocates and frees a frame; the VMM
 * maps a virtual page to a frame and proves the write reached that frame; the heap allocates,
 * writes a pattern, reads it back, frees, and hands out two non-overlapping blocks. Each PASS/FAIL
 * goes on the serial line. AFTER memory is up, the body prints the twelve rows' digest — the
 * boot -> memory -> serial path holds, with no Linux beneath. A planted fault (PLANT_VMM_WRONG /
 * PLANT_HEAP_OVERLAP) turns the matching check to FAIL: the self-check can fail (A2).
 */
#include "body.h"
#include "disk.h"
#include "clock.h"
#include "enclosure.h"

/* C7 P3b-4c — the ONE sealed image carried as the first multiboot module (0/0 when none attached). */
uint64_t g_sealed_module_phys;
uint64_t g_sealed_module_len;

/* C7 P5 — the CORE image (the body's own released image) carried as a SECOND multiboot module beside the
 * sealed interpreter (0/0 when none attached — every existing 0/1-module boot). The sealed-artifact emitter
 * hashes it on the metal and names it by hash in a record row (design/54 §3 B6). C9 P1d: "second" now means
 * "the second module that is NOT the tree module" (content, not position) — unchanged on every boot that
 * carries no tree module (A1). */
uint64_t g_core_module_phys;
uint64_t g_core_module_len;

/* C9 P1d (archi :5872/:5875) — the TREE module: a module carrying mkdisk.py's PROBETREE_MAGIC as its own
 * leading bytes, in ANY position after mods[0] (recognised BY CONTENT, never by position — A3). 0/0 when no
 * module carries the magic, so a boot with no tree module is byte-identical to today (A1/A4). A module
 * carrying the magic is NEVER taken as the core image (O01B's law still fires exactly as before: see the
 * "second non-tree module" rule above). Serving this module's bytes is the pen unit's, not this one's. */
uint64_t g_tree_module_phys;
uint64_t g_tree_module_len;

/* C9 P1d — mirrors mkdisk.py's PROBETREE_MAGIC (src/awigos/body/mkdisk.py) byte-for-byte: the probe module's own
 * leading 8 bytes, "GOVPROB1". Compared against the module's first bytes through the direct map, never
 * against a path or a position. */
static const uint8_t TREE_MODULE_MAGIC[8] = { 'G', 'O', 'V', 'P', 'R', 'O', 'B', '1' };

/* C9-P1g (archi :5887/:5894/:5910) — THE SEGMENT MODULE: a module carrying tools/probe/mkseg.py's own
 * leading magic, "GOVSEGM1" — the carried bundle segment (region.bundle_segment's canonical bytes,
 * region.ARTIFACT_NAMES = core/interpreter/tree) that lets a no-disk boot prove a record to decide
 * against (the waking law's SECOND case, beside O01B's mounted-record case). Recognised BY CONTENT in
 * ANY position after mods[0], exactly as the tree module is — never taken as the core image (the core
 * rule below skips BOTH magics). 0/0 when no module carries this magic (every boot before this unit,
 * and every A5 boot: a carried record or nothing, never a segment). */
uint64_t g_segment_module_phys;
uint64_t g_segment_module_len;
static const uint8_t SEGMENT_MODULE_MAGIC[8] = { 'G', 'O', 'V', 'S', 'E', 'G', 'M', '1' };

/* C9 P3c — THE GUEST MODULE: a module carrying GUEST_MODULE_MAGIC ("GOVGUES1") as its own leading bytes, in ANY
 * position (recognised BY CONTENT, never by position). 0/0 when no module carries it, so a boot with no guest
 * module is unchanged but for one `BOX: none (no guest module)` line (box_run, vmx.c). The core rule below skips
 * it, as it skips the tree and segment magics, and a guest at mods[0] is never taken as the sealed image. */
/* (g_guest_module_phys / g_guest_module_len are DEFINED in vmx.c, beside the box that reads them, so vmx.c links
 * on its own; kmain.c only sets them.) */
static const uint8_t GUEST_MODULE_MAGIC_ARR[8] = { GUEST_MODULE_MAGIC_BYTES };

#ifdef WORKER_MODULE
/* C9-MAINT-4 (archi :6236 (c)) — THE WORKER MODULE, GRANT build only: the sealed lwIP worker rides as a boot
 * module (worker.img = WORKER_MODULE_MAGIC "GOVWORK1", then the unchanged prover.elf bytes), recognised BY
 * CONTENT in any position after mods[0], never taken as the core image. 0/0 when no module carries the magic;
 * enclosure.c's floor_load_prover then refuses by name. Read by enclosure.c (extern there). */
uint64_t g_worker_module_phys;
uint64_t g_worker_module_len;
static const uint8_t WORKER_MODULE_MAGIC_ARR[8] = { WORKER_MODULE_MAGIC_BYTES };
#endif

/* C9-P1g (:5841, plan point 4 "with the tree module PROVEN") — set the one time this boot's segment
 * verification (below) SUCCEEDS, before enclosure_run. serve.c's RAM source for govtree/runmod/
 * probe-segment is gated on THIS flag, never on g_tree_module_phys alone — a tree module can be present
 * on a boot the waking law does NOT let proceed on (P1d's own A4: sealed+probetree, no core, no segment,
 * which proceeds today by the EXISTING "no core handed" rule, not this unit's), and that boot must keep
 * serving NOTHING from the tree ("a tree module alone serves nothing yet", P1d's own invariant) — serving
 * by mere presence would be exactly the check-that-cannot-fail shape this family exists to refuse. */
int g_pen_segment_proven;
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
/* sw6_t2 BEGIN: THE RECORD DISK IN MEMORY: the module that carries the body's own disk form, recognised BY CONTENT (its superblock
 * magic BODYFS02, disk.h BFS_MAGIC) in any position after mods[0] and never taken as the core image. 0/0 when none is carried.
 * Read by ata.c (extern in disk.h). */
uint64_t g_recdisk_module_phys;
uint64_t g_recdisk_module_len;
/* sw6_t2 END */

#endif   /* sw6_t2 */

/* C9-P1k — THE BOOT FACTS BUFFER, served as "boot-facts" by serve.c's RAM source (gated exactly like
 * runmod/probe-segment, on g_pen_segment_proven through tree_source_ready()) — a pure export, read-only
 * from first byte, never touched by a write path. <=768 bytes covers the disk path's own 256-byte-per-row
 * bound (diskcheck.c) for all three rows plus two '\n' separators. */
#define BOOT_FACTS_BUF_MAX 768u
uint8_t g_boot_facts_buf[BOOT_FACTS_BUF_MAX];
uint32_t g_boot_facts_len;

/* C7 P3b-6a — OUR virtio-net NIC driver + the ring-0 wire self-check (src/awigos/body/net.c). Declared here
 * (kmain calls it beside the other ring-0 self-checks); net.c is a single new attested source file. */
extern int net_wire_selfcheck(void);
extern void p3g0c_note_map(const struct mb_info *mbi); extern void p3g0c_finish(void);   /* C9-P3g0c (diskcheck.c) */

/* C7 P7b — the device-discovery emitter (src/awigos/body/diskcheck.c, beside check_record_pen). kmain gathers
 * the REAL probe results (block/network/clock) and hands them to the emitter, which records ONE
 * discovery row per device over the settled three-device list, each riding record-pen. Declared here
 * (edit-in-place, no disk.h touch — mirrors serve_ns_selfcheck's declaration in diskcheck.c).
 * C8 P19b (i): the block row's identity traits (struct ata_traits, disk.h) are handed through as a
 * fourth-from-the-left parameter, NULL/invalid when IDENTIFY was not read. */
extern int disk_record_device_discovery(int block_present, const struct ata_traits *bt, int net_class,
                                        const uint8_t net_mac[6], int net_mac_valid,
                                        int clock_present, uint64_t clock_epoch);

/* C7 P5 — the sealed-artifact emitter (src/awigos/body/diskcheck.c, beside disk_record_device_discovery). kmain
 * hands it the CORE and INTERPRETER module ranges; at bring-up it names each by hash in a record-pen row,
 * and at every later boot re-hashes each and compares to its row (a tampered byte reds). Declared here
 * (edit-in-place, no disk.h touch — mirrors disk_record_device_discovery's declaration). */
extern int disk_record_sealed_artifacts(uint64_t core_phys, uint64_t core_len,
                                        uint64_t interp_phys, uint64_t interp_len);

/* C9-P1k — THE BOOT FACTS, BUILT WITH NO DISK WRITE (src/awigos/body/diskcheck.c, beside the two declarations
 * above): the SAME three row-text builders the disk path uses, called by the pen branch below with no
 * fs_record_append. Writes up to `out_max` bytes into `out`, '\n'-separated (block, network, clock);
 * returns the byte length written. */
extern uint32_t pen_build_boot_facts_text(uint8_t *out, uint32_t out_max, int block_present,
                                          const struct ata_traits *bt, int net_class,
                                          const uint8_t net_mac[6], int net_mac_valid,
                                          int clock_present, uint64_t clock_epoch);

/* C9-P1k — THE COLLISION CHECK, EXPLICIT (src/awigos/body/serve.c): a READ-ONLY peek at a sealed image's own
 * entry table (never touching g_img/g_entries/g_entry_count/g_dyn_fs_on/g_fds — a later real
 * serve_fs_set_image call, inside enclosure.c's floor path, unmodified, sees an UNCHANGED state), tested
 * against the four RAM names (govtree, runmod, probe-segment, boot-facts), bare and "/rec/"-prefixed.
 * Prints NS-COLLISION: NONE or names the colliding entry; returns 1 iff none collide. */
extern int serve_fs_ns_collision_precheck(const uint8_t *img, uint32_t len);

/* O01 — THE START IS REFUSED BEFORE ANY GOVERNED ACT (board :4808; the standing waking law, founding text
 * since 1.55.0: the running kernel is checked against its definition rows at every waking "or the first act
 * is refused", kernel/boot.py check_kernel_against_rows). When both sealed released artifacts are handed and
 * the sealed-artifact verdict is FAIL, the body does not know it runs on what its record names, so it does not
 * start: it names the refusal on the serial line and halts with interrupts off. It performs NO act — no record
 * write, no enclosure, no served request, no interpreter floor, no digest announcement follows. The reference
 * stays the artifact's own record row (diskcheck.c sa_recheck_row); nothing here holds an expected digest. */
#define BOOT_REFUSE_SEALED "SEALED-ARTIFACT (a handed sealed artifact is not confirmed by its record row; " \
                           "the start is refused before any governed act)"

/* O01B (archi :4899 R2) — the same refusal when BOTH sealed released artifacts are handed but no record is
 * mounted (no block device, or one whose BODYFS does not mount): the verdict cannot run and nothing could hold
 * the acts that would follow, so the worker is never loaded and nothing is served. A 0- or 1-module boot with
 * no record hands no pair to trust or distrust and starts exactly as before. */
#define BOOT_REFUSE_NO_RECORD "NO-RECORD (both sealed artifacts are handed but no record is mounted: there is " \
                              "no record to hold the acts; the start is refused before any governed act)"

/* C9-P1g (archi :5887/:5894) — the waking law's SECOND case: a carried bundle segment counts as a record to
 * decide against ONLY when it proves itself (its own bytes hash to its own digest, P1f's ONE rule) AND the
 * three handed modules (core, interpreter, tree) each re-hash to the sha the proven digest names. Mere
 * PRESENCE of a segment module is never enough (the check-that-cannot-fail shape this family exists to
 * cure) — every other outcome (no digest proof, a missing or mismatched artifact, fewer than three named)
 * refuses here, before enclosure_run, exactly like NO-RECORD above. */
#define BOOT_REFUSE_SEGMENT "SEGMENT (a carried bundle segment does not prove itself against its own digest, " \
                            "or the three handed modules do not match the shas it proves; the start is " \
                            "refused before any governed act)"

/* C9-P1k (:5946/:5953, archi :5937 "a check that can FAIL") — a pen boot's sealed table (the interpreter
 * module, already PROVEN by pen_boot_segment_verify) is tested against the RAM-served names before any
 * governed act; a bare-name or "/rec/"-prefixed collision refuses here, exactly like SEGMENT/NO-RECORD. */
#define BOOT_REFUSE_COLLISION "COLLISION (a sealed entry resolves as a RAM-served name or a /rec/ path; " \
                              "the start is refused before any governed act)"

/* SLOT0-GUARD:BEGIN (C9-MAINT-8: the one marked region the C9-MAINT-4 gating test sets aside by name; the
 * macro, the worker magic literal, the helper below and the guard block in kmain are the whole of it) */
/* C9-MAINT-4 A3 (d) (archi raise (4), :6289) — THE MODULE SCAN'S ONE POSITIONAL SLOT, GUARDED: mods[0] is taken
 * as the sealed image BY POSITION, so a module whose own leading bytes are a content magic standing at mods[0]
 * is refused by name here, before it can be taken as the sealed image and before any governed act. C9-MAINT-4
 * wrote it for the GRANT image only; C9-MAINT-8 (archi :6455 F1 (A), countersign :6503) lifts it to EVERY image:
 * the worker, tree and segment magics are refused at slot 0 on any image, and the guest magic is refused only
 * when a core module is also handed (a guest ALONE at slot 0 stays lawful: the P3e and P3f boots). The macro
 * text is unchanged, so the GRANT image's four refusal lines are byte-identical. */
#define BOOT_REFUSE_SLOT0(m) "MODULE-SLOT-0 (a " m " module sits where the sealed image belongs; " \
                             "the start is refused before any governed act)"
/* The worker's own leading magic, written out here for the guard alone: the worker MODULE exists only in the
 * GRANT image (body.h WORKER_MODULE_MAGIC_BYTES), but a wrong-order list handed to ANY image can carry one at
 * slot 0. Pinned equal to body.h's bytes by tests/test_c9_maint8_the_first_module_slot_refuses_on_every_image.py. */
static const uint8_t SLOT0_WORKER_MAGIC[8] = { 'G', 'O', 'V', 'W', 'O', 'R', 'K', '1' };
/* 1 iff, with a module standing at slot 0, the scan below would find a CORE module: the same recognition it
 * makes after mods[0] (the FIRST tree, the FIRST segment and, in the GRANT image, the FIRST worker module are set
 * aside by content; the first module beyond those is the core image). Read only by the guard, before any module
 * is taken; it writes nothing. */
static int slot0_core_handed(const struct mb_mod *mods, uint32_t count) __attribute__((unused));
static int slot0_core_handed(const struct mb_mod *mods, uint32_t count) {
    int tree_seen = 0, seg_seen = 0;
#ifdef WORKER_MODULE
    int worker_seen = 0;
#endif
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
    int rec_seen = 0;   /* sw6_t2 */
#endif   /* sw6_t2 */
    for (uint32_t i = 1; i < count; i++) {
        uint64_t len = (uint64_t)mods[i].mod_end - (uint64_t)mods[i].mod_start;
        const uint8_t *b = (const uint8_t *)phys_to_virt(mods[i].mod_start);
        if (!tree_seen && len >= sizeof(TREE_MODULE_MAGIC) && mem_eq(b, TREE_MODULE_MAGIC, 8u)) { tree_seen = 1; continue; }
        if (!seg_seen && len >= sizeof(SEGMENT_MODULE_MAGIC) && mem_eq(b, SEGMENT_MODULE_MAGIC, 8u)) { seg_seen = 1; continue; }
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
        if (!rec_seen && len >= 8u && mem_eq(b, (const uint8_t *)BFS_MAGIC, 8u)) { rec_seen = 1; continue; }   /* sw6_t2 */
#endif   /* sw6_t2 */
#ifdef WORKER_MODULE
        if (!worker_seen && len > sizeof(WORKER_MODULE_MAGIC_ARR) && mem_eq(b, WORKER_MODULE_MAGIC_ARR, 8u)) { worker_seen = 1; continue; }
#endif
        return 1;
    }
    return 0;
}
/* SLOT0-GUARD:END */

static void boot_refuse_start(const char *why) __attribute__((noreturn, unused));
static void boot_refuse_start(const char *why) {
    serial_puts("BOOT-REFUSED: ");
    serial_puts(why);
    serial_puts("\n");
    serial_puts("BODY-REFUSED-HALT\n");
    for (;;) {
        __asm__ volatile("cli; hlt");
    }
}

/* sh1_k13 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BODY CHECKS A MODULE'S PLACE BEFORE IT READS THE MODULE (AWIG-SH1 K13; the stick's build only). The body reads a module through its own map of the first gigabyte (DIRECT_MAP_MAX), and the list of
 * modules through the boot's own identity map before that, which is the same first gigabyte (SH1_K13_BOOT_MAP: boot.S fills 512 huge pages of 2 MiB). A loader may place a module, or the list, past that
 * reach; a read there faults before the fault handler stands and the screen shows no line. So: before the first read of the list its span [mods_addr, mods_addr + count entries) is checked against the lesser of the two
 * reaches, and before the first read of any module's bytes each module's span [mod_start, mod_end) is checked against DIRECT_MAP_MAX. A span lies inside where its start is below its end and its end is at or below
 * the edge. Where one does not, the body stops by its own early refusal (boot_refuse_start): 'BOOT-REFUSED: module <n> lies at 0x<start> to 0x<end>, past the body's map at 0x<edge>: the body cannot read it' (or
 * 'BOOT-REFUSED: the module list lies at ..., past the map at ...') and 'BODY-REFUSED-HALT'. The check reads the list's own fields only; it maps nothing and changes no reader of a module. The module's refusal
 * stands after vmm_init, so it reaches an RGB screen and an EGA text screen; the list's stands before it, so it reaches an EGA text screen and the serial, an RGB screen not yet drawn (a LIMIT).
 * PLANT_SH1_K13_OFF leaves every line of the part out. PLANT_SH1_K13_EDGE, a lab word, sets the modules' edge to the first module's own start, so that module lies past it. */
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K13_OFF)
#define SH1_K13_BOOT_MAP (512ull * 0x200000ull)    /* the boot's identity map: 512 huge pages of 2 MiB (boot.S, the loop that fills scaffold_pd) */
#define SH1_K13_CAP 192u
static char sh1_k13_text[SH1_K13_CAP];

static uint32_t sh1_k13_cat(uint32_t at, const char *s) {
    while (*s != 0 && at < SH1_K13_CAP - 1u) { sh1_k13_text[at++] = *s++; }
    sh1_k13_text[at] = 0;
    return at;
}

static uint32_t sh1_k13_hex(uint32_t at, uint64_t v) {
    char b[19];
    b[0] = '0'; b[1] = 'x';
    for (uint32_t k = 0; k < 16u; k++) { b[2u + k] = "0123456789abcdef"[(v >> (60u - 4u * k)) & 15u]; }
    b[18] = 0;
    return sh1_k13_cat(at, b);
}

static uint32_t sh1_k13_dec(uint32_t at, uint32_t v) {
    char b[11], o[11];
    uint32_t n = 0;
    do { b[n++] = (char)('0' + (v % 10u)); v /= 10u; } while (v != 0 && n < 10u);
    for (uint32_t k = 0; k < n; k++) { o[k] = b[n - 1u - k]; }
    o[n] = 0;
    return sh1_k13_cat(at, o);
}

/* a span lies inside where its start is below its end and its end is at or below the edge */
static int sh1_k13_inside(uint64_t start, uint64_t end, uint64_t edge) {
    return start < end && end <= edge;
}

/* the one line of a refusal, in its one form: for the list (list != 0) or for module n */
static const char *sh1_k13_say(int list, uint32_t n, uint64_t start, uint64_t end, uint64_t edge) {
    uint32_t at = 0;
    if (list) {
        at = sh1_k13_cat(at, "the module list lies at ");
    } else {
        at = sh1_k13_cat(at, "module ");
        at = sh1_k13_dec(at, n);
        at = sh1_k13_cat(at, " lies at ");
    }
    at = sh1_k13_hex(at, start);
    at = sh1_k13_cat(at, " to ");
    at = sh1_k13_hex(at, end);
    at = sh1_k13_cat(at, list ? ", past the map at " : ", past the body's map at ");
    at = sh1_k13_hex(at, edge);
    if (!list) { (void)sh1_k13_cat(at, ": the body cannot read it"); }
    return sh1_k13_text;
}

/* before pmm_init: the list's own span, against the lesser of the boot's map and the direct map */
static void sh1_k13_check_list(const struct mb_info *mbi) {
    if (!(mbi->flags & MB_FLAG_MODS) || mbi->mods_count == 0) { return; }
    uint64_t start = mbi->mods_addr;
    uint64_t end   = start + (uint64_t)mbi->mods_count * (uint64_t)sizeof(struct mb_mod);
    uint64_t edge  = SH1_K13_BOOT_MAP < DIRECT_MAP_MAX ? SH1_K13_BOOT_MAP : DIRECT_MAP_MAX;
    if (!sh1_k13_inside(start, end, edge)) { boot_refuse_start(sh1_k13_say(1, 0, start, end, edge)); }
}

/* before the first read of any module's bytes: every module's span, against the direct map's edge */
static void sh1_k13_check_modules(const struct mb_mod *mods, uint32_t count) {
    uint64_t edge = DIRECT_MAP_MAX;
#if defined(PLANT_SH1_K13_EDGE)
    edge = mods[0].mod_start;
#endif
    for (uint32_t i = 0; i < count; i++) {
        uint64_t start = mods[i].mod_start;
        uint64_t end   = mods[i].mod_end;
        if (!sh1_k13_inside(start, end, edge)) { boot_refuse_start(sh1_k13_say(0, i, start, end, edge)); }
    }
}
#endif
/* sh1_k13 END */

/* sh1_p5i BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE STICK'S WORKER IS STARTED ONLY WHEN ITS BYTES ARE THE DECLARED ONES (AWIG-SH1 P5I; the keys' road, part B). The loader hands each module a string (struct mb_mod's cmdline): the path first, then the words.
 * A guest module whose string carries the whole word `standing` is DECLARED STANDING; it must then carry one `sha256=<64 hex>` word, and the sha256 this body computes of the whole module must equal it, or the start is
 * refused here by boot_refuse_start, in the one form of every refused start. A guest not declared standing starts as today and prints nothing new. The declared digest is the stick's, in its loader line: this body holds
 * none and no row names one. The strings are copied into the body's own memory before vmm_init takes its first frame (the loader's string frames are not reserved), by the plain identity address, as pmm_init reads the
 * descriptors; every module's string is copied, because the guest is known only by the scan after vmm_init. THE BOUNDS, named once: a module past the first SH1_P5I_MODS, a string past SH1_P5I_BYTES, a string
 * pointer of 0 or one the identity map does not cover keeps no words and is never declared standing. */
#define BOOT_REFUSE_GUEST_DIGEST "GUEST-DIGEST (a guest module declared standing does not carry the sha256 of its own bytes, " \
                                 "or its bytes do not hash to it; the start is refused before any governed act)"
#define SH1_P5I_MODS  8u      /* the count of modules whose words are kept: the images of today carry six at most */
#define SH1_P5I_BYTES 320u    /* the bytes kept of one module's string, its closing zero included */

int g_guest_standing;         /* 1 only when the guest is declared standing and its bytes hash to the declared digest; read by part A. Defined here, declared in body.h. */
static char    sh1_p5i_words[SH1_P5I_MODS][SH1_P5I_BYTES];
static uint8_t sh1_p5i_kept[SH1_P5I_MODS];

static void sh1_p5i_copy_words(const struct mb_info *mbi) {
    g_guest_standing = 0;
    for (uint32_t i = 0; i < SH1_P5I_MODS; i++) { sh1_p5i_kept[i] = 0; }
    if (!(mbi->flags & MB_FLAG_MODS) || mbi->mods_count == 0) { return; }
    const struct mb_mod *mods = (const struct mb_mod *)(uintptr_t)mbi->mods_addr;
    for (uint32_t i = 0; i < mbi->mods_count && i < SH1_P5I_MODS; i++) {
        uint32_t p = mods[i].cmdline;
        if (p == 0 || (uint64_t)p >= DIRECT_MAP_MAX) { continue; }
        const char *s = (const char *)(uintptr_t)p;
        uint32_t n = 0;
        while (n < SH1_P5I_BYTES && s[n] != 0) { sh1_p5i_words[i][n] = s[n]; n++; }
        if (n >= SH1_P5I_BYTES) { continue; }
        sh1_p5i_words[i][n] = 0;
        sh1_p5i_kept[i] = 1;
    }
}

/* the words of one kept string, after the path (the first word is never read for words): 0 = not declared standing; 1 = declared standing with one well-formed sha256 word, its 64 hex in `want`;
 * 2 = declared standing with no well-formed sha256 word. `standing` counts only as a WHOLE word, so a path that holds it declares nothing. */
static int sh1_p5i_declared(const char *s, char want[65]) {
    int standing = 0, have = 0;
    while (*s != 0 && *s != ' ') { s++; }
    while (*s != 0) {
        while (*s == ' ') { s++; }
        if (*s == 0) { break; }
        uint32_t n = 0;
        while (s[n] != 0 && s[n] != ' ') { n++; }
        if (n == 8u && s[0] == 's' && s[1] == 't' && s[2] == 'a' && s[3] == 'n' && s[4] == 'd' && s[5] == 'i' && s[6] == 'n' && s[7] == 'g') {
            standing = 1;
        } else if (n == 71u && !have && s[0] == 's' && s[1] == 'h' && s[2] == 'a' && s[3] == '2' && s[4] == '5' && s[5] == '6' && s[6] == '=') {
            int ok = 1;
            for (uint32_t k = 0; k < 64u; k++) {
                char c = s[7u + k];
                if (!((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))) { ok = 0; break; }
                want[k] = c;
            }
            if (ok) { want[64] = 0; have = 1; }
        }
        s += n;
    }
    if (!standing) { return 0; }
    return have ? 1 : 2;
}

static void sh1_p5i_check_guest(int idx, const uint8_t *dig) {
    if (idx < 0 || (uint32_t)idx >= SH1_P5I_MODS || !sh1_p5i_kept[idx]) { return; }
    char want[65], have[65];
    int d = sh1_p5i_declared(sh1_p5i_words[idx], want);
    if (d == 0) { return; }
    if (d == 2) { boot_refuse_start(BOOT_REFUSE_GUEST_DIGEST); }
    for (uint32_t k = 0; k < 32u; k++) {
        have[2u * k]      = "0123456789abcdef"[dig[k] >> 4];
        have[2u * k + 1u] = "0123456789abcdef"[dig[k] & 15u];
    }
    have[64] = 0;
    for (uint32_t k = 0; k < 64u; k++) {
        if (want[k] != have[k]) { boot_refuse_start(BOOT_REFUSE_GUEST_DIGEST); }
    }
    g_guest_standing = 1;
    serial_puts("GUEST-DECLARED: standing sha256=");
    serial_puts(have);
    serial_puts(" equal\n");
}
/* sh1_p5i END */

/* sh1_p5t BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE RATE OF A STANDING GUEST (AWIG-SH1 P5T; the keys' road, part A). A guest declared standing is not run at the box's place below: it is brought up inside the interpreter floor, where interrupts are off and the
 * host's tick cannot be read. So its clock's TSC rate is measured HERE, where the body's tick runs (after clock_selfcheck), kept in these two figures beside the flag, and read by box_run at the bring-up. */
uint64_t g_sh1_p5t_hz;        /* the TSC rate, in Hz; 0 when it could not be measured (box_run then ends with its own line) */
uint64_t g_sh1_p5t_span;      /* the TSC span of that measure, the figure BOX-TSC prints */
/* sh1_p5t END */

/* O01B (archi :4899 R4) — append the three device-discovery rows from values already measured. kmain calls this
 * AFTER the sealed-artifact verdict passes (or when no pair is handed and no verdict runs), so a refused boot
 * writes nothing to the record it refused to trust. The payloads are diskcheck.c's, unchanged. */
static void boot_append_discovery(int disk_here, const struct ata_traits *bt, int net, const uint8_t dmac[6],
                                  int net_mac_valid, int clock_present, uint64_t clock_epoch) {
    int dd = disk_record_device_discovery(disk_here, bt, net, dmac, net_mac_valid,
                                          clock_present, clock_epoch);
    serial_puts(dd ? "DEVICE-DISCOVERY-ACTS: PASS\n" : "DEVICE-DISCOVERY-ACTS: FAIL\n");
}

/* Read a model-specific register (ring 0). Used to read EFER.LMA — a MACHINE fact that the
 * trampoline sets, so the body reports its mode from the machine, never from a compile-time fact
 * (sizeof(void*) is 8 the moment -m64 is passed, whether or not the trampoline ran — precision 1). */
static inline uint64_t rdmsr(uint32_t msr) {
    uint32_t lo, hi;
    __asm__ volatile("rdmsr" : "=a"(lo), "=d"(hi) : "c"(msr));
    return ((uint64_t)hi << 32) | lo;
}

static int check_pmm(void) {
    uint32_t f1 = pmm_alloc();
    if (f1 == 0) {
        return 0;
    }
    uint32_t before = pmm_free_count();
    pmm_free(f1);
    if (pmm_free_count() != before + 1) {
        return 0;
    }
    uint32_t f2 = pmm_alloc();   /* the freed frame is reclaimable */
    if (f2 == 0) {
        return 0;
    }
    pmm_free(f2);
    return 1;
}

static int check_vmm(void) {
    uint32_t frame = pmm_alloc();
    if (frame == 0) {
        return 0;
    }
    /* 1 GiB — an unmapped region OUTSIDE the body's identity map (which covers only the low 1 GiB),
     * so vmm_map genuinely walks and installs a PD+PT on the body's OWN four-level tables here — not
     * the trampoline scaffold's identity map (precision 2, archi :4082). */
    const uint64_t va = 0x40000000ull;
    if (vmm_map(va, frame) != 0) {
        pmm_free(frame);
        return 0;
    }

#ifdef PLANT_VMM_WRONG
    /* A2 near-miss: remap the same VA to a DIFFERENT frame (on the body's own tables), so the write
     * below does NOT reach `frame` — the physical read-back must then disagree and the check FAILs. */
    {
        uint32_t bad = pmm_alloc();
        if (bad) {
            vmm_map(va, bad);
        }
    }
#endif

    volatile uint32_t *vp = (volatile uint32_t *)va;
    *vp = 0xDEADBEEFu;
    volatile uint32_t *pp = (volatile uint32_t *)phys_to_virt(frame);   /* the frame, through the direct map */
    int ok = (*pp == 0xDEADBEEFu) && (*vp == 0xDEADBEEFu);

    vmm_unmap(va);
    pmm_free(frame);
    return ok;
}

/* C7 P3b-4m (L20) — the address space laid out for the program. Two facts, each a self-check that can
 * fail (the PLANT_IDENTITY_NOT_WITHDRAWN near-miss reds both):
 *   check_layout    — the body reaches a frame through its OWN higher-half direct map (the write lands
 *                     and the view is above DIRECT_MAP_BASE), AND the supervisor identity map is
 *                     WITHDRAWN from the program's range (no identity huge page over [0x400000, 1 GiB)).
 *   check_user_base — a USER page is mappable at the canonical base 0x400000 (vmm_map_user could not do
 *                     this while the low gigabyte was a supervisor huge page): the PTE is PRESENT + USER
 *                     at the expected frame, and the frame is reachable through the direct map. */
static int check_layout(void) {
    uint32_t frame = pmm_alloc();
    if (frame == 0) {
        return 0;
    }
    volatile uint32_t *dm = (volatile uint32_t *)phys_to_virt(frame);
    int higher_half = ((uint64_t)(uintptr_t)dm >= DIRECT_MAP_BASE);
    *dm = 0xD124EC70u;                       /* a sentinel written through the direct map */
    int reached = (*dm == 0xD124EC70u);
    pmm_free(frame);
    int withdrawn = vmm_program_range_identity_withdrawn();
    return higher_half && reached && withdrawn;
}

static int check_user_base(void) {
    uint32_t frame = pmm_alloc();
    if (frame == 0) {
        return 0;
    }
    /* the canonical base is user-mappable now (before the withdrawal it was a supervisor huge page). */
    if (vmm_map_user(CANONICAL_BASE, (uint64_t)frame) != 0) {
        pmm_free(frame);
        return 0;
    }
    uint64_t pte = vmm_query(CANONICAL_BASE);
    *(volatile uint32_t *)phys_to_virt(frame) = 0xCA5E6A5Eu;   /* the body reaches the frame up high */
    int present = (pte & 0x1ull) != 0;
    int user    = (pte & 0x4ull) != 0;
    int to_frame = ((pte & 0x000FFFFFFFFFF000ull) == ((uint64_t)frame & 0x000FFFFFFFFFF000ull));
    int reached  = (*(volatile uint32_t *)phys_to_virt(frame) == 0xCA5E6A5Eu);
    vmm_unmap(CANONICAL_BASE);
    pmm_free(frame);
    return present && user && to_frame && reached;
}

static int check_heap(void) {
    uint8_t *a = (uint8_t *)kmalloc(64);
    uint8_t *b = (uint8_t *)kmalloc(64);
    if (a == 0 || b == 0) {
        return 0;
    }
    for (int i = 0; i < 64; i++) {
        a[i] = 0xAB;
    }
    for (int i = 0; i < 64; i++) {
        if (a[i] != 0xAB) {
            return 0;
        }
    }
    uintptr_t ua = (uintptr_t)a;
    uintptr_t ub = (uintptr_t)b;
    int non_overlap = (ua + 64u <= ub) || (ub + 64u <= ua);
    kfree(a);
    kfree(b);
    return non_overlap;
}

/* C9 P1d — print `n` bytes of `b` as lowercase hex on the serial line (mirrors enclosure.c's own
 * put_hex_digest, which is static there and not reachable from here; kept local rather than exported,
 * since kmain is its only caller). */
static void kmain_put_hex_digest(const uint8_t *b, uint32_t n) {
    static const char h[] = "0123456789abcdef";
    for (uint32_t i = 0; i < n; i++) {
        serial_putc(h[(b[i] >> 4) & 0xF]);
        serial_putc(h[b[i] & 0xF]);
    }
}

/* ══ C9-P1g — THE SEGMENT WALKER (archi :5887 "a C walker over the length-prefixed bytes locates the
 * sealed, artifacts and digest values without a decoder", :5891/:5894) ════════════════════════════════
 * kernel/canonical.py's grammar is length-prefixed and TYPE-TAGGED (n / b0 / b1 / i<dec>; / f<repr>; /
 * s<len>:<bytes> / y<len>:<bytes> / d<count>:<key><value>... / l<count>:<item>...), so a nested value's
 * encoded bytes appear VERBATIM inside its parent's — a walker can locate a named member's span by
 * structurally SKIPPING every value it is not looking for, never decoding one. This walker does exactly
 * that: it never builds a Python-shaped value, it only finds byte spans and compares raw bytes. */
#define SEG_WALK_BAD ((uint32_t)0xFFFFFFFFu)

/* just past the decimal digits + ':' starting at `pos` (the byte right after a 's'/'y'/'d'/'l' tag);
 * *out_len gets the parsed count/length. SEG_WALK_BAD on overrun, a non-digit, or an absurd field (more
 * than 10 digits — no canonical length in this estate is remotely that large; refuse rather than loop). */
static uint32_t seg_read_len_field(const uint8_t *d, uint32_t len, uint32_t pos, uint32_t *out_len) {
    uint32_t v = 0, p = pos;
    int any = 0;
    while (p < len && d[p] != ':') {
        if (d[p] < '0' || d[p] > '9') { return SEG_WALK_BAD; }
        v = v * 10u + (uint32_t)(d[p] - '0');
        p++; any = 1;
        if (p - pos > 10u) { return SEG_WALK_BAD; }
    }
    if (!any || p >= len) { return SEG_WALK_BAD; }
    *out_len = v;
    return p + 1u;
}

/* the offset just past ONE canonically-encoded value starting at `pos` (the exact grammar canonical.py's
 * _encode writes), or SEG_WALK_BAD on anything this grammar cannot parse. Recursive over d/l — never
 * interprets a value's CONTENT beyond the tag/length headers it must read to skip past it. */
static uint32_t seg_skip_value(const uint8_t *d, uint32_t len, uint32_t pos) {
    if (pos >= len) { return SEG_WALK_BAD; }
    uint8_t tag = d[pos];
    if (tag == 'n') { return pos + 1u; }
    if (tag == 'b') {
        if (pos + 1u >= len || (d[pos + 1u] != '0' && d[pos + 1u] != '1')) { return SEG_WALK_BAD; }
        return pos + 2u;
    }
    if (tag == 'i' || tag == 'f') {
        uint32_t p = pos + 1u;
        while (p < len && d[p] != ';') { p++; }
        if (p >= len) { return SEG_WALK_BAD; }
        return p + 1u;
    }
    if (tag == 's' || tag == 'y') {
        uint32_t slen;
        uint32_t p = seg_read_len_field(d, len, pos + 1u, &slen);
        if (p == SEG_WALK_BAD || len - p < slen) { return SEG_WALK_BAD; }
        return p + slen;
    }
    if (tag == 'd') {
        uint32_t count;
        uint32_t p = seg_read_len_field(d, len, pos + 1u, &count);
        if (p == SEG_WALK_BAD) { return SEG_WALK_BAD; }
        for (uint32_t i = 0; i < count; i++) {
            p = seg_skip_value(d, len, p);          /* the key   */
            if (p == SEG_WALK_BAD) { return SEG_WALK_BAD; }
            p = seg_skip_value(d, len, p);          /* the value */
            if (p == SEG_WALK_BAD) { return SEG_WALK_BAD; }
        }
        return p;
    }
    if (tag == 'l') {
        uint32_t count;
        uint32_t p = seg_read_len_field(d, len, pos + 1u, &count);
        if (p == SEG_WALK_BAD) { return SEG_WALK_BAD; }
        for (uint32_t i = 0; i < count; i++) {
            p = seg_skip_value(d, len, p);
            if (p == SEG_WALK_BAD) { return SEG_WALK_BAD; }
        }
        return p;
    }
    return SEG_WALK_BAD;
}

/* find, within the canonically-encoded DICT at `dict_pos` (must be tag 'd'), the VALUE SPAN [*vstart,
 * *vend) of the member named `key` (a nul-terminated ASCII name — every member this walker looks for is
 * always keyed by a plain string). 1 on a hit, 0 if the key is absent or the bytes are malformed. */
static int seg_find_member(const uint8_t *d, uint32_t len, uint32_t dict_pos,
                           const char *key, uint32_t *vstart, uint32_t *vend) {
    if (dict_pos >= len || d[dict_pos] != 'd') { return 0; }
    uint32_t count;
    uint32_t p = seg_read_len_field(d, len, dict_pos + 1u, &count);
    if (p == SEG_WALK_BAD) { return 0; }
    uint32_t klen = 0; while (key[klen]) { klen++; }
    for (uint32_t i = 0; i < count; i++) {
        if (p >= len || d[p] != 's') { return 0; }              /* every key here is a plain string */
        uint32_t slen;
        uint32_t sp = seg_read_len_field(d, len, p + 1u, &slen);
        if (sp == SEG_WALK_BAD || len - sp < slen) { return 0; }
        int hit = (slen == klen) && mem_eq(d + sp, (const uint8_t *)key, klen);
        uint32_t vpos = sp + slen;
        uint32_t vend_ = seg_skip_value(d, len, vpos);
        if (vend_ == SEG_WALK_BAD) { return 0; }
        if (hit) { *vstart = vpos; *vend = vend_; return 1; }
        p = vend_;
    }
    return 0;
}

/* the CONTENT span [*cstart, *cstart+*clen) of a canonically-encoded STRING value spanning [vstart,vend).
 * 0 if the span is not a string, or does not exactly fill [vstart,vend) (malformed, never guessed). */
static int seg_str_content(const uint8_t *d, uint32_t len, uint32_t vstart, uint32_t vend,
                           uint32_t *cstart, uint32_t *clen) {
    if (vstart >= vend || vstart >= len || d[vstart] != 's') { return 0; }
    uint32_t slen;
    uint32_t p = seg_read_len_field(d, len, vstart + 1u, &slen);
    if (p == SEG_WALK_BAD || p + slen != vend) { return 0; }
    *cstart = p; *clen = slen;
    return 1;
}

/* 1 iff `bin`'s 32 bytes, printed lowercase hex, equal the 64 ASCII hex bytes at `hex64`. */
static int seg_hash_hex_eq(const uint8_t bin[32], const uint8_t *hex64) {
    static const char h[] = "0123456789abcdef";
    for (uint32_t i = 0; i < 32u; i++) {
        if (hex64[2u * i] != (uint8_t)h[(bin[i] >> 4) & 0xF]) { return 0; }
        if (hex64[2u * i + 1u] != (uint8_t)h[bin[i] & 0xF]) { return 0; }
    }
    return 1;
}

/* region.bundle_digest's ONE rule (archi :5894), re-driven here in C against the SAME two spans the
 * Python reader would decode (A3 "one rule, two readers"): with no artifacts, the digest is sha256 of
 * the "sealed" member's own encoded bytes DIRECTLY (canonical_hash(sealed) == sha256(canonical_bytes
 * (sealed)), and canonical_bytes(sealed) is exactly the verbatim nested span this walker already found —
 * no re-encoding needed). With artifacts, the digest is sha256 over a FRESH 2-member dict {"sealed":
 * sealed, "artifacts": artifacts} built from those SAME two spans: canonical.py sorts a mapping's pairs
 * by the KEY'S OWN ENCODED BYTES, and "s6:sealed" < "s9:artifacts" at the second byte ('6' < '9') for
 * EVERY possible body these two fixed key strings could ever encode — so "sealed" always sorts first,
 * a fact about the two literal key strings, not an assumption about their values. */
static int seg_compute_digest(const uint8_t *d, int have_artifacts,
                              uint32_t s_start, uint32_t s_end,
                              uint32_t a_start, uint32_t a_end,
                              uint8_t out_hash[32]) {
    if (!have_artifacts) {
        sha256(d + s_start, s_end - s_start, out_hash);
        return 1;
    }
    static const uint8_t KEY_SEALED[9]    = "s6:sealed";       /* canonical.py's encoded key for "sealed"    */
    static const uint8_t KEY_ARTIFACTS[12] = "s9:artifacts";   /* canonical.py's encoded key for "artifacts" */
    uint32_t slen = s_end - s_start, alen = a_end - a_start;
    uint32_t total = 3u + 9u + slen + 12u + alen;
    uint8_t *buf = (uint8_t *)kmalloc(total);
    if (!buf) { return 0; }
    uint32_t p = 0;
    buf[p++] = 'd'; buf[p++] = '2'; buf[p++] = ':';
    for (uint32_t i = 0; i < 9u; i++)  { buf[p++] = KEY_SEALED[i]; }
    for (uint32_t i = 0; i < slen; i++) { buf[p++] = d[s_start + i]; }
    for (uint32_t i = 0; i < 12u; i++) { buf[p++] = KEY_ARTIFACTS[i]; }
    for (uint32_t i = 0; i < alen; i++) { buf[p++] = d[a_start + i]; }
    sha256(buf, total, out_hash);
    kfree(buf);
    return 1;
}

/* C9-P1g — THE PEN BOOT'S VERIFICATION (archi :5887's order): (a) the segment proves ITSELF against its
 * own digest; (b) the three handed modules (core, interpreter, tree) each re-hash to the sha the proven
 * artifacts name; (c) only when (a) is OK and all three MATCH does the caller let the start proceed with
 * no mounted record. Returns 1 to proceed, 0 to refuse (BOOT_REFUSE_SEGMENT). Prints SEGMENT-DIGEST and
 * ARTIFACT lines on serial exactly as :5887/A2-A4 require, in every case — the refusal names WHY on
 * serial even though boot_refuse_start's own line is the same for every SEGMENT refusal. */
#if defined(PLANT_C9P1G_PRESENCE_ONLY)
static int pen_boot_segment_verify(void) {
    /* C9-P1g PLANT (L19, test_c9_p1g_pen_boot A5): mere PRESENCE of a segment module is accepted with NO
     * digest or artifact check at all — the check-that-cannot-fail shape A5's plant exists to show reds:
     * every one of A4's corrupted-module boots still "passes" here, because nothing is ever compared. */
    serial_puts("SEGMENT-DIGEST: PLANT-PRESENCE-ONLY OK\n");
    return (g_segment_module_phys != 0);
}
#else
static int pen_boot_segment_verify(void) {
    if (g_segment_module_phys == 0 || g_segment_module_len <= (uint64_t)sizeof(SEGMENT_MODULE_MAGIC)) {
        return 0;
    }
    const uint8_t *mod = (const uint8_t *)phys_to_virt(g_segment_module_phys);
    const uint8_t *d = mod + sizeof(SEGMENT_MODULE_MAGIC);     /* the canonical bytes begin right after the magic */
    uint32_t len = (uint32_t)(g_segment_module_len - (uint64_t)sizeof(SEGMENT_MODULE_MAGIC));

    uint32_t s_start, s_end, a_start = 0, a_end = 0, dg_start, dg_end;
    if (!seg_find_member(d, len, 0, "sealed", &s_start, &s_end)) { return 0; }
    int have_artifacts = seg_find_member(d, len, 0, "artifacts", &a_start, &a_end);
    if (!seg_find_member(d, len, 0, "digest", &dg_start, &dg_end)) { return 0; }

    uint32_t dcontent, dclen;
    if (!seg_str_content(d, len, dg_start, dg_end, &dcontent, &dclen)) { return 0; }
    if (dclen != 71u || !mem_eq(d + dcontent, (const uint8_t *)"sha256:", 7u)) { return 0; }
    const uint8_t *digest_hex = d + dcontent + 7u;             /* the 64 ascii hex chars */

    uint8_t computed[32];
    if (!seg_compute_digest(d, have_artifacts, s_start, s_end, a_start, a_end, computed)) { return 0; }
    int digest_ok = seg_hash_hex_eq(computed, digest_hex);
    serial_puts("SEGMENT-DIGEST: ");
    kmain_put_hex_digest(computed, 32);
    serial_puts(digest_ok ? " OK\n" : " MISMATCH\n");
    if (!digest_ok) { return 0; }

    if (!have_artifacts) {
        return 0;   /* :5887's (c): a proven segment naming none is STILL a refusal */
    }

    struct { const char *name; uint64_t phys; uint64_t mlen; } mods3[3] = {
        { "core",        g_core_module_phys,   g_core_module_len   },
        { "interpreter", g_sealed_module_phys, g_sealed_module_len },
        { "tree",        g_tree_module_phys,   g_tree_module_len   },
    };
    int all_match = 1;
    for (int i = 0; i < 3; i++) {
        uint32_t vstart, vend, cstart, clen;
        int named = seg_find_member(d, len, a_start, mods3[i].name, &vstart, &vend)
                 && seg_str_content(d, len, vstart, vend, &cstart, &clen)
                 && clen == 71u && mem_eq(d + cstart, (const uint8_t *)"sha256:", 7u);
        int match = 0;
        if (named && mods3[i].phys != 0) {
            uint8_t got[32];
            sha256((const uint8_t *)phys_to_virt(mods3[i].phys), (uint32_t)mods3[i].mlen, got);
            match = seg_hash_hex_eq(got, d + cstart + 7u);
            serial_puts("ARTIFACT "); serial_puts(mods3[i].name); serial_puts(": ");
            kmain_put_hex_digest(got, 32);
            serial_puts(match ? " MATCH\n" : " MISMATCH\n");
        } else {
            serial_puts("ARTIFACT "); serial_puts(mods3[i].name); serial_puts(": MISSING MISMATCH\n");
        }
        if (!match) { all_match = 0; }
    }
    return all_match;
}
#endif /* PLANT_C9P1G_PRESENCE_ONLY */

void kmain(uint32_t magic, const struct mb_info *mbi) {
    serial_init();
    console_init(magic, mbi);   /* C9 P2b: the screen the loader described, mirrored from the first line */
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K25_OFF)   /* sh1_k25 */
    serial_puts("Awig OS body: memory bring-up (no Linux beneath)\n");   /* sh1_k25 */
#else   /* sh1_k25 */
    serial_puts("Awig OS body: memory bring-up (nested guest, no Linux beneath)\n");
#endif   /* sh1_k25 */
    serial_puts((magic == MULTIBOOT_BOOTLOADER_MAGIC) ? "MULTIBOOT: OK\n"
                                                      : "MULTIBOOT: FAIL (bad magic)\n");

    /* THE MODE, READ FROM THE MACHINE (precision 1, archi :4082): EFER.LMA (bit 10) is 1 iff long
     * mode is ACTIVE — a machine fact the trampoline set, not a compile-time constant. Reaching this
     * 64-bit code at all means the trampoline was taken; reading LMA confirms it from the CPU. The
     * PLANT_NO_LONGMODE build never reaches here — it announces "still 32-bit" from boot.S, so this
     * long-mode line is absent and the machine-read mode check reds (a check that can fail). */
    {
        uint64_t efer = rdmsr(0xC0000080u);
        unsigned lma = (unsigned)((efer >> 10) & 1u);
        if (lma) {
            serial_puts("LONGMODE: OK (EFER.LMA=1, ptr=0x");
            serial_puthex32((uint32_t)sizeof(void *));
            serial_puts(")\n");
        } else {
            serial_puts("LONGMODE: FAIL (EFER.LMA=0, still 32-bit)\n");
        }
    }

    /* C9 P3b — THE BODY SEES VMX (archi :6032, form (b)). Two machine facts READ and printed, nothing
     * entered: CPUID.01H:ECX[5] (VMX offered by this CPU), and IA32_FEATURE_CONTROL (MSR 0x3A, bit 0 lock,
     * bit 2 VMX outside SMX) read ONLY when cpuid=1, because the MSR may not exist on a CPU without VMX.
     * Read-only: no MSR is written, no mode is entered, no refusal is added. PLANT_VMX_CONSTANT (L19)
     * prints cpuid=1 without executing CPUID, so a TCG boot (no +vmx on its qemu line) reds the check
     * that compares the printed bit with the qemu line (tests/test_c9_p3b_body_sees_vmx.py). */
    {
#ifdef PLANT_VMX_CONSTANT
        unsigned vmx = 1u;
#else
        uint32_t ecx1;
        __asm__ volatile("cpuid" : "=c"(ecx1) : "a"(1u), "c"(0u) : "ebx", "edx");
        unsigned vmx = (unsigned)((ecx1 >> 5) & 1u);
#endif
        if (vmx) {
            serial_puts("VMX: cpuid=1 featctl=0x");
            serial_puthex64(rdmsr(0x3Au));
            serial_puts("\n");
        } else {
            serial_puts("VMX: cpuid=0 featctl=none\n");
        }
    }

#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K13_OFF)   /* sh1_k13 */
    sh1_k13_check_list(mbi);   /* sh1_k13 */
#endif   /* sh1_k13 */
    pmm_init(mbi);
    p3g0c_note_map(mbi);   /* C9-P3g0c: the loader memory map, kept for the firmware-table scan */
    sh1_p5i_copy_words(mbi);   /* sh1_p5i */
    serial_puts("PMM: init, free frames=0x");
    serial_puthex32(pmm_free_count());
    serial_puts("\n");

    vmm_init();
    serial_puts("VMM: paging enabled\n");
#ifdef P3I_DEVMAP_CHECK
    p3i_devmap_check();   /* C9 P3i: a BUILD FLAG; absent from the product build */
#endif

    /* C7 P3b-4c — capture the first multiboot module (the sealed image): the loader's descriptor array
     * and the module bytes are physical; read them through the direct map now that paging is up. */
    g_sealed_module_phys = 0;
    g_sealed_module_len  = 0;
    g_core_module_phys   = 0;
    g_core_module_len    = 0;
    g_tree_module_phys   = 0;
    g_tree_module_len    = 0;
    g_segment_module_phys = 0;
    g_segment_module_len  = 0;
    g_pen_segment_proven  = 0;
    g_guest_module_phys   = 0;
    g_guest_module_len    = 0;
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
    g_recdisk_module_phys = 0;   /* sw6_t2 */
    g_recdisk_module_len  = 0;   /* sw6_t2 */
#endif   /* sw6_t2 */
#ifdef WORKER_MODULE
    g_worker_module_phys  = 0;
    g_worker_module_len   = 0;
#endif
    if ((mbi->flags & MB_FLAG_MODS) && mbi->mods_count > 0) {
        const struct mb_mod *mods = (const struct mb_mod *)phys_to_virt(mbi->mods_addr);
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K13_OFF)   /* sh1_k13 */
        sh1_k13_check_modules(mods, mbi->mods_count);   /* sh1_k13 */
#endif   /* sh1_k13 */
        /* SLOT0-GUARD:BEGIN */
#ifndef PLANT_SLOT0_UNGUARDED
        /* C9-MAINT-4 A3 (d), lifted to every image by C9-MAINT-8: before mods[0] is taken as the sealed image BY
         * POSITION, a module at mods[0] carrying the worker, tree or segment magic is refused by name
         * (boot_refuse_start), and one carrying the guest magic is refused when a core module is also handed
         * (slot0_core_handed). PLANT_SLOT0_UNGUARDED (L19) removes this guard from every image so the check is
         * shown able to fail; PLANT_SLOT0_GUEST_ALONE_REFUSED (L19) widens the guest condition so a guest
         * ALONE is refused, and the guest-alone boot reds. */
        {
            const uint8_t *m0 = (const uint8_t *)phys_to_virt(mods[0].mod_start);
            uint64_t m0len = (uint64_t)mods[0].mod_end - (uint64_t)mods[0].mod_start;
            if (m0len >= 8u) {
                if (mem_eq(m0, SLOT0_WORKER_MAGIC, 8u))      { boot_refuse_start(BOOT_REFUSE_SLOT0("GOVWORK1")); }
#ifdef PLANT_SLOT0_GUEST_ALONE_REFUSED
                if (mem_eq(m0, GUEST_MODULE_MAGIC_ARR, 8u))  { boot_refuse_start(BOOT_REFUSE_SLOT0("GOVGUES1")); }
#else
                if (mem_eq(m0, GUEST_MODULE_MAGIC_ARR, 8u) && slot0_core_handed(mods, mbi->mods_count)) {
                    boot_refuse_start(BOOT_REFUSE_SLOT0("GOVGUES1"));
                }
#endif
                if (mem_eq(m0, TREE_MODULE_MAGIC, 8u))       { boot_refuse_start(BOOT_REFUSE_SLOT0("GOVPROB1")); }
                if (mem_eq(m0, SEGMENT_MODULE_MAGIC, 8u))    { boot_refuse_start(BOOT_REFUSE_SLOT0("GOVSEGM1")); }
            }
        }
#endif
        /* SLOT0-GUARD:END */
        g_sealed_module_phys = mods[0].mod_start;
        g_sealed_module_len  = (uint64_t)mods[0].mod_end - (uint64_t)mods[0].mod_start;
        serial_puts("MODULE: count=0x");  serial_puthex32(mbi->mods_count);
        serial_puts(" phys=0x");          serial_puthex64(g_sealed_module_phys);
        serial_puts(" len=0x");           serial_puthex64(g_sealed_module_len); serial_puts("\n");

        /* C9 P1d (archi :5872/:5875) — scan every module AFTER mods[0] for the tree module's OWN leading
         * magic, BY CONTENT, never by position (A3: the tree can stand at mods[1] with the core handed
         * after it). The FIRST module carrying the magic is the tree; its address/length are recorded and
         * hashed on serial, but the body never takes it as the core image (below) and never mounts or
         * serves it here (the pen unit's to serve). O01B's law (below, unchanged) still reads
         * g_core_module_phys exactly as before. */
        /* C9 P3c — the guest module, by content, in ANY position (mods[0] included): the first module carrying
         * GUEST_MODULE_MAGIC. A guest at mods[0] is not the sealed image. */
        int guest_idx = -1;
        for (uint32_t i = 0; i < mbi->mods_count; i++) {
            uint64_t gstart = mods[i].mod_start;
            uint64_t glen   = (uint64_t)mods[i].mod_end - (uint64_t)mods[i].mod_start;
            if (guest_idx < 0 && glen >= sizeof(GUEST_MODULE_MAGIC_ARR)
                && mem_eq((const uint8_t *)phys_to_virt(gstart), GUEST_MODULE_MAGIC_ARR,
                          (uint32_t)sizeof(GUEST_MODULE_MAGIC_ARR))) {
                guest_idx = (int)i;
                g_guest_module_phys = gstart;
                g_guest_module_len  = glen;
            }
        }
        if (guest_idx == 0) {
            g_sealed_module_phys = 0;
            g_sealed_module_len  = 0;
        }
        int tree_idx = -1;
        int seg_idx = -1;
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
        int rec_idx = -1;   /* sw6_t2 */
#endif   /* sw6_t2 */
#ifdef WORKER_MODULE
        int worker_idx = -1;
#endif
        for (uint32_t i = 1; i < mbi->mods_count; i++) {
            if ((int)i == guest_idx) { continue; }
            uint64_t mstart = mods[i].mod_start;
            uint64_t mlen   = (uint64_t)mods[i].mod_end - (uint64_t)mods[i].mod_start;
            const uint8_t *mbytes = (const uint8_t *)phys_to_virt(mstart);
            if (tree_idx < 0 && mlen >= sizeof(TREE_MODULE_MAGIC)
                && mem_eq(mbytes, TREE_MODULE_MAGIC, (uint32_t)sizeof(TREE_MODULE_MAGIC))) {
                tree_idx = (int)i;
                g_tree_module_phys = mstart;
                g_tree_module_len  = mlen;
            } else if (seg_idx < 0 && mlen >= sizeof(SEGMENT_MODULE_MAGIC)
                && mem_eq(mbytes, SEGMENT_MODULE_MAGIC, (uint32_t)sizeof(SEGMENT_MODULE_MAGIC))) {
                /* C9-P1g: recognised BY CONTENT in any position after mods[0], exactly like the tree
                 * module above (A6: sealed, probeseg, probetree, core — any order). */
                seg_idx = (int)i;
                g_segment_module_phys = mstart;
                g_segment_module_len  = mlen;
            }
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
/* sw6_t2 BEGIN: the record disk's image, BY CONTENT (BODYFS02 at byte 0), in any position after mods[0]. */
            else if (rec_idx < 0 && mlen >= 8u && mem_eq(mbytes, (const uint8_t *)BFS_MAGIC, 8u)) {
                rec_idx = (int)i;
                g_recdisk_module_phys = mstart;
                g_recdisk_module_len  = mlen;
            }
/* sw6_t2 END */

#endif   /* sw6_t2 */
#ifdef WORKER_MODULE
            else if (worker_idx < 0 && mlen > sizeof(WORKER_MODULE_MAGIC_ARR)
                && mem_eq(mbytes, WORKER_MODULE_MAGIC_ARR, (uint32_t)sizeof(WORKER_MODULE_MAGIC_ARR))) {
                /* C9-MAINT-4: the worker module, BY CONTENT in any position after mods[0] (A2). */
                worker_idx = (int)i;
                g_worker_module_phys = mstart;
                g_worker_module_len  = mlen;
            }
#endif
        }
        if (tree_idx >= 0) {
            uint8_t tree_dig[32];
            sha256((const uint8_t *)phys_to_virt(g_tree_module_phys), (uint32_t)g_tree_module_len, tree_dig);
            serial_puts("TREE-MODULE: len=0x"); serial_puthex64(g_tree_module_len);
            serial_puts(" sha256="); kmain_put_hex_digest(tree_dig, 32); serial_puts("\n");
        }
        if (guest_idx >= 0) {
            uint8_t guest_dig[32];
            sha256((const uint8_t *)phys_to_virt(g_guest_module_phys), (uint32_t)g_guest_module_len, guest_dig);
            serial_puts("GUEST-MODULE: len=0x"); serial_puthex64(g_guest_module_len);
            serial_puts(" sha256="); kmain_put_hex_digest(guest_dig, 32); serial_puts("\n");
            sh1_p5i_check_guest(guest_idx, guest_dig);   /* sh1_p5i */
        }
        if (seg_idx >= 0) {
            uint8_t seg_dig[32];
            sha256((const uint8_t *)phys_to_virt(g_segment_module_phys), (uint32_t)g_segment_module_len, seg_dig);
            serial_puts("SEGMENT-MODULE: len=0x"); serial_puthex64(g_segment_module_len);
            serial_puts(" sha256="); kmain_put_hex_digest(seg_dig, 32); serial_puts("\n");
        }
#ifdef WORKER_MODULE
        if (worker_idx >= 0) {
            /* len and sha256 name the SAME bytes: the ELF after the 8-byte magic (the sealed prover.elf). */
            uint8_t wk_dig[32];
            uint64_t wk_len = g_worker_module_len - (uint64_t)sizeof(WORKER_MODULE_MAGIC_ARR);
            sha256((const uint8_t *)phys_to_virt(g_worker_module_phys) + sizeof(WORKER_MODULE_MAGIC_ARR),
                   (uint32_t)wk_len, wk_dig);
            serial_puts("WORKER-MODULE: len=0x"); serial_puthex64(wk_len);
            serial_puts(" sha256="); kmain_put_hex_digest(wk_dig, 32); serial_puts("\n");
        }
#endif

        /* C7 P5 — the CORE image is the first module that carries NEITHER magic (C9 P1d: content, not
         * position; C9-P1g mtr :5905's carried note: the rule widens to skip the segment's magic too, so
         * a segment handed before core.img is never mistaken for it). Captured through the direct map
         * exactly as the sealed image is. Absent on every existing 0/1-module boot, and absent on a
         * tree-alone boot (A4: sealed + tree only). */
#ifndef PLANT_C9P1D_POSITION_CORE
        for (uint32_t i = 1; i < mbi->mods_count; i++) {
            if ((int)i == tree_idx || (int)i == seg_idx || (int)i == guest_idx) { continue; }
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
            if ((int)i == rec_idx) { continue; }   /* sw6_t2: the record disk's image is never the core */
#endif   /* sw6_t2 */
#ifdef WORKER_MODULE
#ifndef PLANT_WORKER_AS_CORE
            /* C9-MAINT-4 A3 (c): the worker module is never the core image. PLANT_WORKER_AS_CORE (L19) drops
             * this entry so the check is shown able to fail (a CORE-MODULE line prints for the worker). */
            if ((int)i == worker_idx) { continue; }
#endif
#endif
            g_core_module_phys = mods[i].mod_start;
            g_core_module_len  = (uint64_t)mods[i].mod_end - (uint64_t)mods[i].mod_start;
            serial_puts("CORE-MODULE: phys=0x"); serial_puthex64(g_core_module_phys);
            serial_puts(" len=0x");              serial_puthex64(g_core_module_len); serial_puts("\n");
            break;
        }
#else
        /* C9 P1d PLANT (L19, test_c9_p1d_tree_module A3): the OLD positional rule restored — mods[1] is
         * ALWAYS taken as the core, even when it is the tree module — so a boot with the tree at mods[1]
         * and the real core after it reports CORE-MODULE with the TREE's length: the position check (A3)
         * can fail, and this plant is how it is shown to. */
        if (mbi->mods_count > 1) {
            g_core_module_phys = mods[1].mod_start;
            g_core_module_len  = (uint64_t)mods[1].mod_end - (uint64_t)mods[1].mod_start;
            serial_puts("CORE-MODULE: phys=0x"); serial_puthex64(g_core_module_phys);
            serial_puts(" len=0x");              serial_puthex64(g_core_module_len); serial_puts("\n");
        }
#endif
    }

    heap_init();
    serial_puts("HEAP: init\n");

    int p = check_pmm();
    int v = check_vmm();
    int h = check_heap();
    serial_puts(p ? "CHECK PMM: PASS\n"  : "CHECK PMM: FAIL\n");
    serial_puts(v ? "CHECK VMM: PASS\n"  : "CHECK VMM: FAIL\n");
    serial_puts(h ? "CHECK HEAP: PASS\n" : "CHECK HEAP: FAIL\n");
    serial_puts((p && v && h) ? "MEMORY: PASS\n" : "MEMORY: FAIL\n");

    /* ── The address space laid out for the program (C7 P3b-4m, L20) ──────────────────────────────
     * The body is a higher-half kernel now: it reaches physical memory through its own direct map above
     * the user range, the supervisor identity map is withdrawn from the program's range, and the
     * canonical base 0x400000 is user-mappable. First: the direct map covers all physical RAM the loader
     * reports — a guest with more RAM than DIRECT_MAP_MAX faults this check (precision 1, a check that can
     * fail; boot a bigger nested guest and DIRECTMAP reds). */
    {
        uint64_t rmax = pmm_reported_max();
        if (rmax <= DIRECT_MAP_MAX) {
            serial_puts("DIRECTMAP: COVERS (reported_max=0x"); serial_puthex64(rmax);
            serial_puts(" <= cap=0x"); serial_puthex64(DIRECT_MAP_MAX); serial_puts(")\n");
        } else {
            serial_puts("DIRECTMAP: FAIL (reported_max=0x"); serial_puthex64(rmax);
            serial_puts(" > cap=0x"); serial_puthex64(DIRECT_MAP_MAX);
            serial_puts(" — the direct map does not cover all physical RAM)\n");
        }
    }
    int lay = check_layout();
    int ub  = check_user_base();
    serial_puts(lay ? "CHECK LAYOUT: PASS\n"    : "CHECK LAYOUT: FAIL\n");
    serial_puts(ub  ? "CHECK USER-BASE: PASS\n" : "CHECK USER-BASE: FAIL\n");
    serial_puts((lay && ub) ? "LAYOUT: PASS\n" : "LAYOUT: FAIL\n");

    /* ── The disk slice (C7 P3b-2): a block device + the body's own filesystem, and the five
     * record acts performed on the body's OWN disk. If no disk is attached (P3b-1's memory boot
     * runs the same body with no -drive), say so and skip — the body still announces its digest.
     * A FRESH disk runs the five-act self-check; a disk that already carries a record (a reboot on
     * the same image) runs the persistence verification instead (durability across a reboot). */
    /* C7-MAINT-LOST-ROW-FOLLOW-ON-ERR-AND-PROBE: the probe answers three ways. A present disk still busy past the
     * time bound is BUSY, a stated failure (ata.c's expiry line precedes this one), never ABSENT; it is never
     * mounted, so no record act and no discovery row follows. The seconds printed are ATA_BUSY_BOUND_S itself,
     * exported by ata.c, never a literal (archi :5088). */
    int disk_probe = ata_probe();
    int disk_here = (disk_probe == ATA_PRESENT);   /* C7 P7b — captured once; the block device's discovered verdict */
    int disk_mounted = 0;              /* set iff BODYFS mounted (the discovery rows need the record) */
    if (disk_probe == ATA_BUSY) {
        char secs[10];
        int nd = 0;
        uint32_t v = ata_busy_bound_s;
        do { secs[nd++] = (char)('0' + v % 10u); v /= 10u; } while (v != 0 && nd < 10);
        serial_puts("DISK: BUSY (present, still busy past the ");
        while (nd > 0) { serial_putc(secs[--nd]); }
        serial_puts(" s bound; the record acts are skipped)\n");
    } else if (!disk_here) {
        serial_puts("DISK: ABSENT (no block device; the record acts are skipped)\n");
    } else if (fs_mount() != 0) {
        serial_puts("DISK: FS-FAIL (no BODYFS on the block device)\n");
    } else {
        serial_puts("DISK: OK\n");
        disk_mounted = 1;
        struct bfs_entry *rec = fs_find("record");
        if (rec != 0 && rec->length == 0) {
            int acts = disk_selfcheck();
            serial_puts(acts ? "ACTS: PASS\n" : "ACTS: FAIL\n");
        } else {
            int persisted = disk_verify_persisted();
            serial_puts(persisted ? "ACTS: PERSISTED\n" : "ACTS: PERSIST-FAIL\n");
        }
    }
#if defined(SHELL_ON_STICK)   /* sw6_t2 */
/* sw6_t2 BEGIN: the image names itself; it is no device of the computer, so the verdict above (disk_here, the boot facts'
 * block) stands as it is and nothing is mounted by the boot. */
    if (ata_present()) {
        char isz[10];
        int ni = 0;
        uint32_t iv = ata_image_sectors();
        do { isz[ni++] = (char)('0' + iv % 10u); iv /= 10u; } while (iv != 0 && ni < 10);
        serial_puts("DISK: MEMORY IMAGE ");
        while (ni > 0) { serial_putc(isz[--ni]); }
        serial_puts(" sectors (no device is read or written)\n");
    }
/* sw6_t2 END */

#endif   /* sw6_t2 */

    /* ── The clock/interrupt/entropy slice (C7 P3b-3): interrupts, the two clock acts (a wall clock
     * and a monotonic window) and a seeded source of chance, performed on the metal. The self-check
     * shows a timer IRQ firing and being handled, the two clocks reading sanely, and the source of
     * chance producing unpredictable output — all with the nested qemu's gdb stub attached from the
     * first line, so a fault during bring-up is read from the debugger rather than hanging silently. */
    int clk = clock_selfcheck();
    serial_puts(clk ? "CLOCK-ACTS: PASS\n" : "CLOCK-ACTS: FAIL\n");

    /* ── The box (C9 P3c, vmx.c): AFTER clock_selfcheck, so the body's own WALLCLOCK line is already printed.
     * With a guest module and a usable VMX the body runs the guest in the machine's own hardware
     * virtualisation and prints its trail; otherwise one `BOX: none (<reason>)` line and nothing else moves. */
    if (g_guest_standing) { g_sh1_p5t_hz = box_rate_p5t(&g_sh1_p5t_span); }   /* sh1_p5t */
    if (!g_guest_standing)   /* sh1_p5t */
    box_run();

    /* ── The one connection on the metal (C7 P3b-6a): the body's OWN virtio-net driver drives the
     * network device as its transport and proves it ON THE WIRE — it transmits an address-resolution
     * request and receives the guest gateway's reply off the receive ring (a real round trip answered
     * by qemu's SLIRP gateway, never a loopback of our own bytes). It runs ONCE, prints its verdict, and
     * STOPS kicking; it adds NO served shape (serve.c untouched — the frame-crossing to a worker is 6b's).
     * When no virtio-net device is attached (every other P3b boot runs this same body with no NIC) it
     * prints NET: ABSENT and returns, so the standing body suite stays green. */
    int net = net_wire_selfcheck();
    serial_puts(net == 0 ? "NET-ACTS: PASS\n"
              : net == 2 ? "NET-ACTS: ABSENT (no virtio-net device attached)\n"
                         : "NET-ACTS: FAIL\n");

    /* ── The device-discovery rows (C7 P7b): AFTER the block / network / clock probes, the body records
     * ONE discovery row per device it performs over the settled three-device list, each an append riding
     * record-pen, its payload the identity the body EXPORTS at bring-up — the block verdict (disk_here),
     * the network self-check class (net) + the MAC net_nic_bringup exports, the clock's presence + epoch.
     * Only when a record disk is mounted (the rows land in the record). The device DRIVERS are untouched:
     * this reads their EXPORTED results (rtc_read / net_nic_bringup are the body's own exported performers,
     * idempotent — a later NIC consumer re-brings-up) and appends. Never the file-static PCI id (precision
     * archi :4605). The observe device window (src/awigos/observe) re-sources from these rows (B10). */
    if (disk_mounted) {
        struct wallclock dw;
        rtc_read(&dw);
        int clock_present = (dw.year >= 2020 && dw.year <= 2100 && dw.month >= 1 && dw.month <= 12
                             && dw.day >= 1 && dw.day <= 31 && dw.hour <= 23 && dw.minute <= 59
                             && dw.second <= 60);
        uint64_t clock_epoch = clock_epoch_seconds(&dw);
        uint8_t dmac[6];
        int net_mac_valid = (net_nic_bringup(dmac) == 0);   /* the MAC the body exports (net.c:239/290) */
        /* C8 P19b (i): read the disk's identity ONCE, here, after the probe (disk_here is already true —
         * disk_mounted implies it) and hand the traits to the emitter beside the other measured values.
         * ata_identify is read-only (data-in) and never touches ata_present/ata_probe's own verdict. */
        struct ata_traits bt;
        (void)ata_identify(&bt);
        /* O01B (archi :4899 R4): the values above are MEASURED here; the rows are APPENDED only after the
         * sealed-artifact verdict below passes (or when no pair is handed), so a refused boot leaves the record
         * exactly as it found it. PLANT_O01B_DISCOVERY_FIRST restores the early append (a check that can fail). */
#ifdef PLANT_O01B_DISCOVERY_FIRST
        boot_append_discovery(disk_here, &bt, net, dmac, net_mac_valid, clock_present, clock_epoch);
#endif

        /* ── The sealed-artifact rows (C7 P5, design/54 §3 B6): when the body runs with BOTH sealed released
         * artifacts present (a core image module beside the sealed interpreter), it names each by hash in a
         * record-pen row at bring-up and re-hashes each against its row at every later boot — a planted byte
         * in EITHER reds the boot attestation. Gated on a CORE module being present, so every existing
         * 0/1-module boot is inert here (A5). The interpreter's existing LOAD-time seal check is unchanged.
         * O01: a FAIL verdict here REFUSES the start before enclosure_run() and everything after it (the
         * standing waking law, board :4808). The verdict is FAIL when a re-hash disagrees with its row, when a
         * record past its first boot lacks a row, or when a first boot cannot record and read back its rows.
         * A fresh record's first boot that records both rows returns PASS and proceeds (first use). */
        if (g_core_module_phys != 0) {
            int sa = disk_record_sealed_artifacts(g_core_module_phys, g_core_module_len,
                                                  g_sealed_module_phys, g_sealed_module_len);
            serial_puts(sa ? "SEALED-ARTIFACT-ACTS: PASS\n" : "SEALED-ARTIFACT-ACTS: FAIL\n");
#ifndef PLANT_O01_ATTEST_CONTINUES
            if (!sa) {
                boot_refuse_start(BOOT_REFUSE_SEALED);
            }
#endif
        }
#ifdef PLANT_O01_REFUSE_ABSENT
        else {
            /* O01 A4 PLANT: an absent-artifact boot (no core module handed) refused — a check that can fail. */
            boot_refuse_start(BOOT_REFUSE_SEALED);
        }
#endif
#ifndef PLANT_O01B_DISCOVERY_FIRST
        boot_append_discovery(disk_here, &bt, net, dmac, net_mac_valid, clock_present, clock_epoch);
#endif
    }
#ifndef PLANT_O01B_NO_RECORD_SKIPS
    else if (g_segment_module_phys != 0) {
        /* C9-P1g (archi :5887/:5894) — the waking law's SECOND case, ADDED BESIDE the NO-RECORD branch
         * below (which stays byte-unchanged and still fires exactly as before for a boot with no segment,
         * A5): a carried bundle segment that proves itself and whose named shas match all three handed
         * modules counts as a record to decide against, so the start may proceed with no mounted BODYFS.
         * Any other outcome refuses here, before enclosure_run(), exactly like NO-RECORD. */
        if (!pen_boot_segment_verify()) {
            boot_refuse_start(BOOT_REFUSE_SEGMENT);
        }
        g_pen_segment_proven = 1;      /* only now may serve.c answer govtree/runmod/probe-segment from RAM */

        /* C9-P1k — THE COLLISION CHECK, EXPLICIT: the sealed table (the interpreter module, already
         * proven above) tested against the RAM names, BEFORE enclosure_run — a read-only peek that
         * disturbs no global dyn-fs state, so the floor path's OWN later serve_fs_set_image call
         * (enclosure.c, unmodified) is byte-unchanged either way. */
        if (!serve_fs_ns_collision_precheck((const uint8_t *)phys_to_virt(g_sealed_module_phys),
                                            (uint32_t)g_sealed_module_len)) {
            boot_refuse_start(BOOT_REFUSE_COLLISION);
        }

        /* C9-P1k — THE BOOT FACTS, SERVED: the SAME three measurements the disk path takes (disk_mounted
         * branch below, byte-unchanged), taken here too — the pen branch never ran them before this
         * unit (Q4's own finding). disk_here/net are already measured unconditionally above (kmain.c's
         * own disk_probe/net_wire_selfcheck calls, lines 661-662/704); rtc_read/net_nic_bringup(mac)/
         * ata_identify are each idempotent (their own comments) and safe to call here too. */
        {
            struct wallclock dw;
            rtc_read(&dw);
            int clock_present = (dw.year >= 2020 && dw.year <= 2100 && dw.month >= 1 && dw.month <= 12
                                 && dw.day >= 1 && dw.day <= 31 && dw.hour <= 23 && dw.minute <= 59
                                 && dw.second <= 60);
            uint64_t clock_epoch = clock_epoch_seconds(&dw);
            uint8_t dmac[6];
            int net_mac_valid = (net_nic_bringup(dmac) == 0);
            struct ata_traits bt;
            (void)ata_identify(&bt);

            g_boot_facts_len = pen_build_boot_facts_text(g_boot_facts_buf, BOOT_FACTS_BUF_MAX,
                                                         disk_here, &bt, net, dmac, net_mac_valid,
                                                         clock_present, clock_epoch);
            uint8_t dig[32];
            sha256(g_boot_facts_buf, g_boot_facts_len, dig);
            serial_puts("BOOT-FACTS: sha256=");
            kmain_put_hex_digest(dig, 32);
            serial_puts("\n");
        }
    }
    else if (g_core_module_phys != 0) {
        /* O01B (archi :4899 R2): a handed pair with no mounted record — the verdict cannot run and no record
         * could hold the acts, so the start is refused here, before enclosure_run(). PLANT_O01B_NO_RECORD_SKIPS
         * restores the skip (the worker runs with no record — a check that can fail). */
        boot_refuse_start(BOOT_REFUSE_NO_RECORD);
    }
#endif

    /* ── The worker's enclosure (C7 P3b-4a): the body hosts OUR small test worker BENEATH THE SEAM at
     * user privilege, loaded by the body's OWN ELF64 loader from a SEALED (digest-checked) image; the
     * worker runs UNPRIVILEGED (ring 3) and its handful of requests cross by the machine's OWN call
     * crossing (SYSCALL/SYSRET), each recorded as a ROW of the body's own append-only crossing trail; an
     * out-of-set request is refused as the worker's OWN native failure (-ENOSYS) and recorded; a direct
     * reach at the body's memory is FAULTED by the hardware (enclosure is a hardware fact, L18). The body
     * still announces the twelve rows' digest below. */
    int enc = enclosure_run();
    serial_puts(enc == 0 ? "ENCLOSURE-ACTS: PASS\n" : "ENCLOSURE-ACTS: FAIL\n");

    /* ── The forty-nine served (C7 P3b-4b): after the enclosure MECHANISM is proven, the body SERVES the
     * measured requests in their measured x86_64 shapes — the twelve acts' share by the act machinery, the
     * hard floor realized on the metal, the designed refusal (module bytes from the sealed image, no
     * filesystem walk), the stubs degrading, entropy at bring-up, the network-socket share refused as the
     * native failure — each witnessed as one UNSIGNED row of the body's own serve trail (the body holds no
     * key; the signed act row is the gate's, ABOVE the seam, deferred to P3b-4c). Runs only when the
     * enclosure passed (a loaded worker to re-enter); the twelve rows' digest still follows. */
    if (enc == 0) {
        int serve = enclosure_serve_run();
        serial_puts(serve == 0 ? "SERVE-ACTS: PASS\n" : "SERVE-ACTS: FAIL\n");
    } else {
        serial_puts("SERVE-ACTS: SKIPPED (the enclosure did not pass — no loaded worker to re-enter)\n");
    }

    /* ── The static single-thread floor (C7 P3b-4f-i, L19): after the enclosure MECHANISM (P3b-4a) and the
     * forty-nine SERVED (P3b-4b) are proven with OUR worker, the body becomes a real home for an ORDINARY
     * gcc -static single-threaded glibc program — laying its initial stack + auxiliary vector, backing
     * mmap/munmap/mprotect/brk with a real address-space manager, installing the main-thread %fs base, and
     * enabling the machine's SSE state — and PROVES the floor by running the program to completion (it
     * reaches main, malloc/free and distinct maps work, the thread-local and SSE run, it reads its own
     * AT_RANDOM). Compiled in only when build.sh sealed a prover (PROVER_PRESENT); the worker-only builds
     * are byte-for-byte unchanged. The twelve rows' digest still follows. */
#ifdef PROVER_PRESENT
#ifdef SOCKET_ACT
    /* C7 P3b-6c slice (iii) — THE SOCKET ACT (design/54 §5 L18/L19/I3, §7 P3b-6c slice iii; countersign archi
     * :4561): the body boots the sealed interpreter (P3b-4c) AND the enclosed lwIP op-server worker RESIDENT
     * TOGETHER with 6a's live NIC; the interpreter drives a whole client connection, and the body relays the
     * socket-family shapes across the slice-(ii) bridge to the worker (a PERSISTENT coroutine), which opens
     * ONE guest-local connection over nested SLIRP. SOCKET_ACT implies INTERP_FLOOR + NET_WORKER; NO new act. */
    int floor = floor_socket_act_run();
    serial_puts(floor == 0 ? "SOCKET-ACT-ACTS: PASS\n" : "SOCKET-ACT-ACTS: FAIL\n");
#elif defined(BRIDGE)
    /* C7 P3b-6c slice (ii) — THE COMBINED BUILD + THE COROUTINE BRIDGE (design/54 §5 L18/L19, §7 P3b-6c slice
     * ii; countersign archi :4550): the body boots the sealed interpreter (P3b-4c) AND the enclosed lwIP
     * worker (P3b-6b) RESIDENT TOGETHER, each in its own slice-(i) map; a ring-0 coroutine bridge relays ONE
     * operation interpreter->worker->back across the map swap, the worker's answer its OWN execution
     * witnessed (L19). BRIDGE implies INTERP_FLOOR + NET_WORKER; it runs INSTEAD of either single floor. NO
     * new act (ACT_KINDS stays twelve). The twelve rows' digest still follows. */
    int floor = floor_bridge_run();
    serial_puts(floor == 0 ? "BRIDGE-ACTS: PASS\n" : "BRIDGE-ACTS: FAIL\n");
#elif defined(INTERP_FLOOR)
    /* C7 P3b-4c — THE INTERPRETER RUNS ON THE BODY (design/54 §5 L19, §7 P3b-4c): the body's own dynamic
     * loader loads the REAL unmodified /usr/bin/python3.12 from the ONE sealed image (the interpreter + its
     * C library + the loader-visible pieces + its standard library as real files, served by path AND by
     * listing, digest-checked before load) through the real linker (P3b-4d) on the real floor (P3b-4f);
     * the interpreter runs UNPRIVILEGED and UNMODIFIED as an ENCLOSED WORKER and IS THE PROVER — print(2+2)
     * and a thread run for real. A plant makes the REAL interpreter fail, never a flag. */
    int floor = floor3_interp_run();
    serial_puts(floor == 0 ? "FLOOR3C-ACTS: PASS\n" : "FLOOR3C-ACTS: FAIL\n");
#elif defined(DYNAMIC_FLOOR)
    /* C7 P3b-4d — THE DYNAMIC LOADER + THE SEALED IMAGE: the sealed image as a read-only filesystem of
     * ld.so + libc (digest-checked, served by path+offset+listing), the program's PT_INTERP honoured and
     * the handover to the linker, the P3b-2 record FS mounted beside — proven by an ordinary gcc -pthread
     * -no-pie dynamically-linked glibc program whose start-up goes through the real linker (L19). Built on
     * the concurrency floor (real threads), not re-running it. */
    int floor = floor3_run();
    serial_puts(floor == 0 ? "FLOOR3-ACTS: PASS\n" : "FLOOR3-ACTS: FAIL\n");
#elif defined(CONCURRENCY_FLOOR)
    /* C7 P3b-4f-ii — THE CONCURRENCY FLOOR: real threads (clone3), a preemptive scheduler on the P3b-3
     * timer, a real futex wait queue, a thread's own end (SYS_exit) — proven by an ordinary gcc -static
     * -pthread glibc program (L19). The static single-thread floor (4f-i) is built on, not re-run. */
    int floor = floor2_run();
    serial_puts(floor == 0 ? "FLOOR2-ACTS: PASS\n" : "FLOOR2-ACTS: FAIL\n");
#elif defined(NET_WORKER)
    /* C7 P3b-6b — THE BORROWED TCP ENCLOSED: a SECOND enclosed worker — lwIP 2.2.0, the static NO_SYS build
     * from the guest archive's SOURCE, UNMODIFIED — whose OWN per-enclosure served set is its whole-process
     * measured set (declared as data, never the eight); the stack's OWN lwiperf client opens ONE guest-local
     * connection OUTBOUND through 6a's NIC over nested SLIRP and completes a real exchange; every frame a
     * row (L18/L5/L19/I3). No new act (ACT_KINDS stays twelve). */
    int floor = floor_net_run();
    serial_puts(floor == 0 ? "NET-WORKER-ACTS: PASS\n" : "NET-WORKER-ACTS: FAIL\n");
#else
    int floor = floor_run();
    serial_puts(floor == 0 ? "FLOOR-ACTS: PASS\n" : "FLOOR-ACTS: FAIL\n");
#endif
#endif

#ifdef MAPS_PROVER
    /* C7 P3b-6c (i) — PER-ENCLOSURE ADDRESS MAPS: two enclosed programs made RESIDENT AT ONCE, each in its
     * OWN page-table hierarchy that SHARES the kernel half (the low identity + the higher-half direct map,
     * L20) and has a PRIVATE user half — so two enclosures at base 0x400000 coexist with no aliasing; the
     * map is swapped at the coroutine hand-off, and a ring-3 fault under a worker's own map is recovered PER
     * MAP (L18). The maps prover is a tests/ fixture (ATTESTED stays 88); no new act (ACT_KINDS stays
     * twelve); founds nothing. Runs after the enclosure mechanism (P3b-4a) is proven. */
    int mfloor = floor_maps_run();
    serial_puts(mfloor == 0 ? "MAPS-ACTS: PASS\n" : "MAPS-ACTS: FAIL\n");
#endif

    /* AFTER memory is up: the twelve rows' digest, tying the body to its definition. */
    serial_puts("ROWS-DIGEST: ");
    serial_puts(ROWS_DIGEST);
    serial_puts("\n");
    serial_puts("ROWS-COUNT: ");
    serial_puthex32(ROWS_ACT_COUNT);
    serial_puts("\n");

    p3g0c_finish();   /* C9-P3g0c: the scan summary, the last thing printed */
    serial_puts("BODY-HALT\n");
    for (;;) {
        __asm__ volatile("hlt");
    }
}
