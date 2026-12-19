/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — virtual memory / paging (C7 P3b-4m; RE-LAID-OUT to the higher-half model, L20).
 *
 * FOUR-LEVEL PAGING (PML4 -> PDPT -> PD -> PT) with 4 KiB pages. The trampoline (boot.S) got the body
 * into long mode on a bring-up SCAFFOLD identity map; vmm_init builds and installs the body's OWN
 * four-level tables and loads CR3, ABANDONING the scaffold. From here every mapping self-check runs on
 * the body's tables, never the scaffold's.
 *
 * THE HIGHER-HALF LAYOUT (C7 P3b-4m, L20 — the hosted program owns the standard low range). The body no
 * longer identity-maps the low gigabyte as its own supervisor memory. Instead:
 *   - it keeps a SUPERVISOR IDENTITY map ONLY for [0, CANONICAL_BASE) (two 2 MiB huge pages: the body's
 *     image at 1 MiB and low memory) — the body's code, stack, heap, bitmap and page structures keep
 *     working the instant CR3 switches, because they all live beneath the canonical base;
 *   - it installs its OWN DIRECT MAP of physical memory in the HIGHER HALF (DIRECT_MAP_BASE + phys,
 *     PML4[256]) covering [0, DIRECT_MAP_MAX) with 2 MiB huge pages — the body reaches every frame it
 *     touches (page tables, PMM frames, the enclosure's copies) through this, via phys_to_virt();
 *   - it WITHDRAWS the supervisor identity map from the program's range (CANONICAL_BASE .. 1 GiB), so an
 *     ordinary program's canonical base (0x400000) is user-mappable (vmm_map_user), which it could not
 *     be while that range was a supervisor huge page.
 *
 * The static tables themselves live in the body's image (beneath CANONICAL_BASE, so their link-time
 * address == their physical address, identity-reachable) — the values written into page-table entries
 * and CR3 are physical addresses taken as &table. A table REACHED during a walk is read through the
 * direct map (phys_to_virt), which aliases the same physical frame.
 *
 * vmm_map installs one 4 KiB page by walking the four levels, taking a fresh PMM frame for any missing
 * intermediate table (reached through the direct map); it writes the PTE and flushes the TLB for that
 * page. The self-check drives VA 1 GiB (outside the retained identity, so the walk genuinely allocates).
 */
#include "body.h"
#include "enclosure.h"   /* C7 P3b-6c (i): the per-enclosure map interface is declared beside the enclosure
                          * that holds each map handle (vmm_map_new / vmm_switch / vmm_query_in / ...). */

#define PAGE_PRESENT 0x1ull
#define PAGE_RW      0x2ull
#define PAGE_USER    0x4ull                       /* ring-3 access permitted (C7 P3b-4a — the worker) */
#define PAGE_PS      0x80ull                     /* 2 MiB huge page (in a PD entry)                */
#define ADDR_MASK    0x000FFFFFFFFFF000ull       /* the 52-bit physical address field of an entry  */

#define HUGE_2M      (2ull * 1024ull * 1024ull)  /* a 2 MiB huge page                              */

/* The body's OWN four-level tables: 512 entries each, 8-byte entries, 4 KiB-aligned.
 *   pml4[0]   -> pdpt_low   : the low canonical half (the retained identity + on-demand user/supervisor
 *                             mappings for the program's range)
 *   pml4[256] -> pdpt_high  : the body's own direct map of physical memory (the higher half)
 *   pdpt_low[0]   -> pd_low       : the low gigabyte's PD — [0, CANONICAL_BASE) as retained identity huge
 *                                   pages, the rest on-demand (the program's user pages)
 *   pdpt_high[0]  -> pd_directmap : [0, DIRECT_MAP_MAX) of physical memory as 2 MiB huge pages */
static uint64_t pml4[512]         __attribute__((aligned(4096)));
static uint64_t pdpt_low[512]     __attribute__((aligned(4096)));
static uint64_t pd_low[512]       __attribute__((aligned(4096)));
static uint64_t pdpt_high[512]    __attribute__((aligned(4096)));
static uint64_t pd_directmap[512] __attribute__((aligned(4096)));
/* C9 P2b — the boot scaffold's page directory (boot.S scaffold_pd), ABANDONED at vmm_init's CR3 switch, is
 * the ONE spare PD for a range above the direct map's cap (the framebuffer the loader hands back, e.g.
 * 0x80000000 under OVMF): no new frame is taken and the image does not grow, so the frame counts the body
 * prints stay as they were. Its physical address is read off the scaffold's own tables before the switch. */
static uint64_t g_spare_pd_phys __attribute__((section(".data")));   /* .data: shifts no page-aligned .bss table */

/* the PML4 slot the higher-half direct map lands in: (DIRECT_MAP_BASE >> 39) & 0x1FF == 256. */
#define DIRECT_MAP_PML4_INDEX ((int)((DIRECT_MAP_BASE >> 39) & 0x1FFull))

/* C7 P3b-6c (i) — THE ACTIVE USER-MAP ROOT. The PML4 vmm_map_user edits. It defaults to the body's OWN
 * static pml4 (the boot map), so a single-enclosure boot is byte-identical to today; vmm_switch re-points
 * it (and CR3) at a resident enclosure's OWN map, so the ELF loader's vmm_map_user places that enclosure's
 * user pages in ITS OWN page-table hierarchy — two enclosures at base 0x400000 land on distinct frames with
 * no aliasing (L20). The supervisor walkers (vmm_map / vmm_query / vmm_unmap) keep reading the boot map;
 * per-enclosure reads go through vmm_query_in. */
static uint64_t *g_umap = pml4;

/* C9 P3i — THE DEVICE REGION's root table: ONE fixed PML4 entry (DEVICE_MAP_PML4_INDEX, body.h) over this PDPT, a
 * static page in .bss (A0 (iv) and its finding: a frame taken from pmm_alloc at vmm_init is the LOWEST free frame,
 * which on a -kernel/-initrd boot is the one the loader's module descriptors stand on, and zeroing it empties the
 * module list). The entry is installed in vmm_init and copied BY VALUE by vmm_map_new beside the direct map's, so a
 * map made later sees every range mapped after it too (the PDPT subtree is shared, never copied). The PDs and PTs
 * under it are pmm_alloc frames taken by next_table as ranges are mapped. */
static uint64_t pdpt_dev[512] __attribute__((aligned(4096)));

void vmm_init(void) {
    {   /* the scaffold still runs: CR3 -> scaffold PML4[0] -> PDPT[0] -> PD, all in the low identity */
        uint64_t cr3;
        __asm__ volatile("mov %%cr3, %0" : "=r"(cr3));
        const uint64_t *sp4 = (const uint64_t *)(uintptr_t)(cr3 & ADDR_MASK);
        const uint64_t *sp3 = (const uint64_t *)(uintptr_t)(sp4[0] & ADDR_MASK);
        g_spare_pd_phys = sp3[0] & ADDR_MASK;
    }
    for (int i = 0; i < 512; i++) {
        pml4[i] = 0;
        pdpt_low[i] = 0;
        pd_low[i] = 0;
        pdpt_high[i] = 0;
        pd_directmap[i] = 0;
    }

    /* THE RETAINED IDENTITY — [0, CANONICAL_BASE) only (two 2 MiB huge pages): the body's image at 1 MiB
     * and low memory stay the body's, reachable at their physical address the instant CR3 switches. The
     * program's range (CANONICAL_BASE up) is left OUT of the supervisor identity map — withdrawn (L20). */
    for (uint32_t i = 0; i < (uint32_t)(CANONICAL_BASE / HUGE_2M); i++) {
        pd_low[i] = ((uint64_t)i * HUGE_2M) | PAGE_PRESENT | PAGE_RW | PAGE_PS;
    }
    pdpt_low[0] = ((uint64_t)(uintptr_t)&pd_low[0]) | PAGE_PRESENT | PAGE_RW;
    pml4[0]     = ((uint64_t)(uintptr_t)&pdpt_low[0]) | PAGE_PRESENT | PAGE_RW;

#ifdef PLANT_IDENTITY_NOT_WITHDRAWN
    /* A1/A2 near-miss (a check that cannot fail is not a check): re-install the supervisor identity map
     * over the WHOLE low gigabyte, as the body did before the re-layout — so the program's range is a
     * supervisor huge page again. Then 0x400000 is un-user-mappable (CHECK USER-BASE reds) and the
     * withdrawal check sees a supervisor identity huge page over the program's range (CHECK LAYOUT reds). */
    for (uint32_t i = (uint32_t)(CANONICAL_BASE / HUGE_2M); i < 512; i++) {
        pd_low[i] = ((uint64_t)i * HUGE_2M) | PAGE_PRESENT | PAGE_RW | PAGE_PS;
    }
#endif

    /* THE BODY'S OWN DIRECT MAP — physical memory in the higher half (DIRECT_MAP_BASE + phys), covering
     * [0, DIRECT_MAP_MAX) with 2 MiB huge pages. Every frame the body touches after this is reached here
     * (phys_to_virt), never at its withdrawn identity address. */
    for (uint32_t i = 0; i < (uint32_t)(DIRECT_MAP_MAX / HUGE_2M); i++) {
        pd_directmap[i] = ((uint64_t)i * HUGE_2M) | PAGE_PRESENT | PAGE_RW | PAGE_PS;
    }
    pdpt_high[0]                  = ((uint64_t)(uintptr_t)&pd_directmap[0]) | PAGE_PRESENT | PAGE_RW;
    pml4[DIRECT_MAP_PML4_INDEX]   = ((uint64_t)(uintptr_t)&pdpt_high[0])    | PAGE_PRESENT | PAGE_RW;

    /* C9 P3i — THE DEVICE REGION's one PML4 entry, installed BEFORE any enclosure map exists (vmm_map_new copies
     * it by value). Its PDPT starts empty: nothing is mapped until vmm_map_device is called. */
    for (int i = 0; i < 512; i++) { pdpt_dev[i] = 0; }
    pml4[DEVICE_MAP_PML4_INDEX] = ((uint64_t)(uintptr_t)&pdpt_dev[0]) | PAGE_PRESENT | PAGE_RW;

    /* install the body's own PML4 — from here the scaffold is abandoned. */
    __asm__ volatile("mov %0, %%cr3" : : "r"((uint64_t)(uintptr_t)&pml4[0]) : "memory");

    /* C9 P2b — the screen console moves onto the body's own tables (maps its framebuffer if it lies
     * above the direct map, then repaints). A no-op when the loader described no screen. */
    console_paging_ready();
}

/* C9 P2b — reach [phys, phys+len) at DIRECT_MAP_BASE + phys when it lies ABOVE the direct map's cap. The
 * range must sit inside ONE 1 GiB slot; it is mapped with 2 MiB huge pages into the spare PD (once; a
 * second slot is refused). Inside the cap it is already reachable (0). Returns -1 when the range cannot
 * be reached this way. Every map shares pml4[DIRECT_MAP_PML4_INDEX] -> pdpt_high (vmm_map_new), so the
 * range is reachable under every enclosure's map too. */
int vmm_map_high_range(uint64_t phys, uint64_t len) {
    uint64_t end = phys + len;                       /* exclusive */
    if (len == 0) { return -1; }
    if (end <= DIRECT_MAP_MAX) { return 0; }         /* already inside the direct map */
    uint64_t slot = phys >> 30;
    if (phys < DIRECT_MAP_MAX || ((end - 1) >> 30) != slot || slot >= 512 || g_spare_pd_phys == 0
        || (pdpt_high[slot] & PAGE_PRESENT)) {
        return -1;
    }
    uint64_t *pd = (uint64_t *)phys_to_virt(g_spare_pd_phys);
    for (int i = 0; i < 512; i++) { pd[i] = 0; }
    for (uint64_t p = phys & ~(HUGE_2M - 1); p < end; p += HUGE_2M) {
        pd[(p >> 21) & 0x1FF] = p | PAGE_PRESENT | PAGE_RW | PAGE_PS;
    }
    pdpt_high[slot] = g_spare_pd_phys | PAGE_PRESENT | PAGE_RW;
    g_spare_pd_phys = 0;                             /* spent */
    uint64_t cr3;
    __asm__ volatile("mov %%cr3, %0" : "=r"(cr3));
    __asm__ volatile("mov %0, %%cr3" : : "r"(cr3) : "memory");   /* flush the TLB */
    return 0;
}

/* 1 iff NO supervisor identity huge page covers the program's range [CANONICAL_BASE, 1 GiB) — i.e. the
 * identity map is withdrawn there. A user PT link (USER set, the program's own mapping) is not an
 * identity huge page and does not count. The A1/A2 plant re-installs the huge pages, redding this. */
int vmm_program_range_identity_withdrawn(void) {
    for (int i = (int)(CANONICAL_BASE / HUGE_2M); i < 512; i++) {
        if ((pd_low[i] & PAGE_PRESENT) && (pd_low[i] & PAGE_PS) && !(pd_low[i] & PAGE_USER)) {
            return 0;   /* a supervisor identity huge page still owns the program's range */
        }
    }
    return 1;
}

/* walk to (and, if `create`, allocate) the next-level table an entry points at; return its address
 * THROUGH THE DIRECT MAP (phys_to_virt), or 0 on OOM / a huge-page collision. */
static uint64_t *next_table(uint64_t *entry, int create) {
    if (*entry & PAGE_PS) {
        return 0;                                 /* a 2 MiB huge-page region — not 4 KiB-mappable */
    }
    if (!(*entry & PAGE_PRESENT)) {
        if (!create) {
            return 0;
        }
        uint32_t frame = pmm_alloc();
        if (frame == 0) {
            return 0;                             /* out of frames for a new table                 */
        }
        uint64_t *t = (uint64_t *)phys_to_virt(frame);   /* the fresh frame, through the direct map */
        for (int i = 0; i < 512; i++) {
            t[i] = 0;
        }
        *entry = ((uint64_t)frame) | PAGE_PRESENT | PAGE_RW;
    }
    return (uint64_t *)phys_to_virt(*entry & ADDR_MASK);
}

/* ════════════════════════════════════════════════════════════════════════════════════════════════════
 * C9 P3i — THE BODY MAPS A DEVICE WINDOW, UNCACHED, WHEREVER THE FIRMWARE PUT IT (archi :6514, :6645, :6702,
 * :6705, :6708). vmm_map_high_range above serves the screen (write-back, one 1 GiB slot, once, below 512 GiB)
 * and stays byte-unchanged. This is the device path: a region of the body's virtual space under its OWN PML4
 * entry, 4 KiB leaves, the cache attribute PER RANGE and derived from IA32_PAT as READ AT THE CALL.
 * ════════════════════════════════════════════════════════════════════════════════════════════════════*/
#define PAGE_PWT     0x8ull                       /* page-level write-through (leaf bit 3)                   */
#define PAGE_PCD     0x10ull                      /* page-level cache-disable (leaf bit 4)                   */
#define PAGE_PAT4K   0x80ull                      /* the PAT bit of a 4 KiB leaf (bit 7)                     */
#define P3I_PAT_UC   0x00u                        /* the IA32_PAT memory type "uncacheable"                  */
#define P3I_NOT_UC   (~0ull)                      /* p3i_uc_leaf_bits: the PAT has no uncacheable entry 3    */

/* P3I-DERIVE:BEGIN — pure integer functions: the host test compiles THIS span with the host's compiler. */
/* The memory type named by entry `idx` (0..7) of the 64-bit IA32_PAT value. */
static inline unsigned p3i_pat_entry(uint64_t pat, unsigned idx) {
    return (unsigned)((pat >> (idx * 8u)) & 0xFFu);
}
/* The 4 KiB-leaf attribute bits that select an UNCACHEABLE PAT entry, DERIVED from the PAT value: the leaf's
 * PAT bit (7), PCD (4) and PWT (3) form the entry index PAT<<2 | PCD<<1 | PWT; this body uses index 3 (PCD and
 * PWT set, PAT clear), which is uncacheable under the default PAT 0x0007040600070406. It returns PWT|PCD when
 * entry 3 of the value passed is the uncacheable type, and P3I_NOT_UC when it is not, so no leaf is ever built
 * on the assumption of the default. */
static inline uint64_t p3i_uc_leaf_bits(uint64_t pat) {
    return p3i_pat_entry(pat, 3u) == 0x00u ? (0x8ull | 0x10ull) : (~0ull);
}
/* The physical-address width in bits, from CPUID.80000008H:EAX[7:0] when the leaf exists; else the 36 bits
 * every long-mode CPU without the leaf offers. `max_ext` is CPUID.80000000H:EAX, `eax8` that leaf's EAX. */
static inline unsigned p3i_phys_width(uint32_t max_ext, uint32_t eax8) {
    return max_ext >= 0x80000008u ? (unsigned)(eax8 & 0xFFu) : 36u;
}
/* P3I-DERIVE:END */

static inline uint64_t p3i_rdmsr(uint32_t msr) {
    uint32_t lo, hi;
    __asm__ volatile("rdmsr" : "=a"(lo), "=d"(hi) : "c"(msr));
    return ((uint64_t)hi << 32) | lo;
}
static inline void p3i_cpuid(uint32_t leaf, uint32_t *a, uint32_t *b, uint32_t *c, uint32_t *d) {
    __asm__ volatile("cpuid" : "=a"(*a), "=b"(*b), "=c"(*c), "=d"(*d) : "a"(leaf), "c"(0u));
}
/* IA32_PAT (MSR 0x277) as the machine holds it now, or 0 and *ok = 0 when CPUID.1:EDX[16] says no PAT. */
static uint64_t p3i_read_pat(int *ok) {
    uint32_t a, b, c, d;
    p3i_cpuid(1u, &a, &b, &c, &d);
    if (!((d >> 16) & 1u)) { *ok = 0; return 0; }
    *ok = 1;
    return p3i_rdmsr(0x277u);
}
static unsigned p3i_width_now(void) {
    uint32_t a, b, c, d, a8 = 0;
    p3i_cpuid(0x80000000u, &a, &b, &c, &d);
    if (a >= 0x80000008u) { p3i_cpuid(0x80000008u, &a8, &b, &c, &d); }
    return p3i_phys_width(a, a8);
}

/* the ranges mapped so far: raw (phys, len) for the exact-repeat rule, the page span for the overlap rule,
 * and the virtual address of the first page. */
#define DEV_REG_MAX 32
static struct { uint64_t phys, len, pfirst, plast, va; } g_devreg[DEV_REG_MAX];
static int      g_ndev;
static uint64_t g_dev_next = DEV_BASE;            /* the next free virtual page of the region (a bump) */

static uint64_t dev_refuse(const char *why) {
    serial_puts("DEVMAP: refused: ");
    serial_puts(why);
    serial_puts("\n");
    return 0;
}

uint64_t vmm_map_device(uint64_t phys, uint64_t len, int attr) {
    if (attr != DEV_UC) { return dev_refuse("attribute not built (DEV_UC only)"); }
    if (len == 0) { return dev_refuse("len 0"); }
    uint64_t end = phys + len;                                  /* exclusive */
    if (end < phys) { return dev_refuse("range wraps 64 bits"); }
    unsigned width = p3i_width_now();
    if (width < 64u && end > (1ull << width)) { return dev_refuse("range past the physical-address width"); }
    if (phys < DIRECT_MAP_MAX) { return dev_refuse("range starts under the direct map's cap (already reachable)"); }
    int pat_ok;
    uint64_t pat = p3i_read_pat(&pat_ok);
    if (!pat_ok) { return dev_refuse("no PAT on this CPU"); }
    uint64_t bits = p3i_uc_leaf_bits(pat);
    if (bits == P3I_NOT_UC) {
        serial_puts("DEVMAP: IA32_PAT=0x"); serial_puthex64(pat); serial_puts(" entry3=0x");
        serial_puthex32(p3i_pat_entry(pat, 3u)); serial_puts("\n");
        return dev_refuse("IA32_PAT entry 3 is not uncacheable");
    }
    if (!(pml4[DEVICE_MAP_PML4_INDEX] & PAGE_PRESENT)) {
        return dev_refuse("no device region installed");
    }
    uint64_t pfirst = phys >> 12, plast = (end - 1) >> 12;
    uint64_t npages = plast - pfirst + 1;
    for (int i = 0; i < g_ndev; i++) {
        if (g_devreg[i].phys == phys && g_devreg[i].len == len) {
            return g_devreg[i].va + (phys & 0xFFFull);          /* an exact repeat: the SAME address */
        }
    }
    for (int i = 0; i < g_ndev; i++) {
        if (pfirst <= g_devreg[i].plast && g_devreg[i].pfirst <= plast) {
            return dev_refuse("range overlaps a different mapped range");
        }
    }
    if (g_ndev >= DEV_REG_MAX) { return dev_refuse("range table full"); }
    uint64_t va0 = g_dev_next;
    if (npages + 1 > (DEV_BASE + (1ull << 39) - va0) >> 12) { return dev_refuse("device region full"); }

    uint64_t leaf = PAGE_PRESENT | PAGE_RW;
#ifndef PLANT_P3I_NO_PWT_PCD
    leaf |= bits;                                               /* the attribute, derived from the PAT read above */
#endif
    uint64_t *dev = pdpt_dev;
    for (uint64_t k = 0; k < npages; k++) {
        uint64_t va = va0 + (k << 12);
        uint64_t *pd_t = next_table(&dev[(va >> 30) & 0x1FF], 1);
        uint64_t *pt_t = pd_t ? next_table(&pd_t[(va >> 21) & 0x1FF], 1) : 0;
        if (!pt_t) {
            for (uint64_t j = 0; j < k; j++) {                  /* roll this call's leaves back */
                uint64_t vj = va0 + (j << 12);
                uint64_t *pdj = next_table(&dev[(vj >> 30) & 0x1FF], 0);
                uint64_t *ptj = pdj ? next_table(&pdj[(vj >> 21) & 0x1FF], 0) : 0;
                if (ptj) { ptj[(vj >> 12) & 0x1FF] = 0; }
            }
            return dev_refuse("no frame for a table");
        }
        pt_t[(va >> 12) & 0x1FF] = ((pfirst + k) << 12) | leaf;
        __asm__ volatile("invlpg (%0)" : : "r"(va) : "memory");
    }
    g_devreg[g_ndev].phys = phys; g_devreg[g_ndev].len = len;
    g_devreg[g_ndev].pfirst = pfirst; g_devreg[g_ndev].plast = plast; g_devreg[g_ndev].va = va0;
    g_ndev++;
    g_dev_next = va0 + ((npages + 1) << 12);                    /* one unmapped guard page after each range */
    return va0 + (phys & 0xFFFull);
}

int vmm_map(uint64_t virt, uint64_t phys) {
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;

    uint64_t *pdpt_t = next_table(&pml4[i4], 1);
    if (!pdpt_t) { return -1; }
    uint64_t *pd_t = next_table(&pdpt_t[i3], 1);
    if (!pd_t) { return -1; }
    uint64_t *pt_t = next_table(&pd_t[i2], 1);
    if (!pt_t) { return -1; }

    pt_t[i1] = (phys & ADDR_MASK) | PAGE_PRESENT | PAGE_RW;
    __asm__ volatile("invlpg (%0)" : : "r"(virt) : "memory");
    return 0;
}

/* Like next_table, but for a USER mapping (C7 P3b-4a): a created intermediate PERMITS ring 3, and an
 * existing intermediate is PROMOTED to permit it. This is safe — a page is user-accessible only when
 * USER is set at EVERY level AND in the PTE, so promoting the low PD (pd_low), which also carries the
 * retained identity map for [0, CANONICAL_BASE) as supervisor huge pages (USER == 0), never exposes the
 * body's image or low memory (those PDEs keep USER == 0; the PTE gates each page). The program's range
 * (CANONICAL_BASE up) has no identity huge page after the withdrawal, so a user PT installs there. */
static uint64_t *next_table_user(uint64_t *entry, int create) {
    if (*entry & PAGE_PS) {
        return 0;
    }
    if (!(*entry & PAGE_PRESENT)) {
        if (!create) {
            return 0;
        }
        uint32_t frame = pmm_alloc();
        if (frame == 0) {
            return 0;
        }
        uint64_t *t = (uint64_t *)phys_to_virt(frame);   /* the fresh frame, through the direct map */
        for (int i = 0; i < 512; i++) {
            t[i] = 0;
        }
        *entry = ((uint64_t)frame) | PAGE_PRESENT | PAGE_RW | PAGE_USER;
    } else {
        *entry |= PAGE_USER;                      /* promote so ring 3 may reach the PTE below */
    }
    return (uint64_t *)phys_to_virt(*entry & ADDR_MASK);
}

/* Map one 4 KiB page as a USER page (ring-3 readable/writable) — the surface the ELF64 loader drives to
 * place an enclosed worker's segments and stack (C7 P3b-4a). The PTE carries USER; vmm_map (supervisor)
 * does not, so a body page stays out of the worker's reach. 0 ok, -1 if no table frame. */
int vmm_map_user(uint64_t virt, uint64_t phys) {
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;

    /* walk the ACTIVE user-map root (g_umap): the boot map by default, or the resident enclosure's own
     * map after vmm_switch — so an enclosure's user pages land in ITS OWN hierarchy (C7 P3b-6c i, L20). */
    uint64_t *pdpt_t = next_table_user(&g_umap[i4], 1);
    if (!pdpt_t) { return -1; }
    uint64_t *pd_t = next_table_user(&pdpt_t[i3], 1);
    if (!pd_t) { return -1; }
    uint64_t *pt_t = next_table_user(&pd_t[i2], 1);
    if (!pt_t) { return -1; }

    pt_t[i1] = (phys & ADDR_MASK) | PAGE_PRESENT | PAGE_RW | PAGE_USER;
    __asm__ volatile("invlpg (%0)" : : "r"(virt) : "memory");
    return 0;
}

void vmm_unmap(uint64_t virt) {
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;

    uint64_t *pdpt_t = next_table(&pml4[i4], 0);
    if (!pdpt_t) { return; }
    uint64_t *pd_t = next_table(&pdpt_t[i3], 0);
    if (!pd_t) { return; }
    uint64_t *pt_t = next_table(&pd_t[i2], 0);
    if (!pt_t) { return; }

    pt_t[i1] = 0;
    __asm__ volatile("invlpg (%0)" : : "r"(virt) : "memory");
}

/* C7 P3b-6c (iii) A4 — UNMAP one page IN the hierarchy rooted at `cr3` (the ACTIVE enclosure's map), the
 * write-side twin of vmm_query_in. serve.c's unmap acts under the bridge must clear the PTE in the WORKER's
 * OWN map (B), not the boot map, so a reclaimed frame is no longer reachable through the enclosure that
 * owned it (no stale mapping to a freed frame across repeated relays). Walks through the direct map, so it
 * may run while any map is active. A leaf huge page or an absent level is left untouched. Compiled ONLY for
 * the socket-act build so every other body (the shipped single-enclosure body included) is byte-identical. */
#ifdef SOCKET_ACT
void vmm_unmap_in(uint64_t cr3, uint64_t virt) {
    uint64_t *root = (uint64_t *)phys_to_virt(cr3);
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;
    if (!(root[i4] & PAGE_PRESENT) || (root[i4] & PAGE_PS)) { return; }
    uint64_t *pdpt_t = (uint64_t *)phys_to_virt(root[i4] & ADDR_MASK);
    if (!(pdpt_t[i3] & PAGE_PRESENT) || (pdpt_t[i3] & PAGE_PS)) { return; }
    uint64_t *pd_t = (uint64_t *)phys_to_virt(pdpt_t[i3] & ADDR_MASK);
    if (!(pd_t[i2] & PAGE_PRESENT) || (pd_t[i2] & PAGE_PS)) { return; }
    uint64_t *pt_t = (uint64_t *)phys_to_virt(pd_t[i2] & ADDR_MASK);
    pt_t[i1] = 0;
    __asm__ volatile("invlpg (%0)" : : "r"(virt) : "memory");
}
#endif /* SOCKET_ACT */

/* Read the PTE mapping `virt` (0 if any level is absent or the region is a huge page) — a read-only
 * walk through the direct map. The layout self-check reads it to prove the canonical base is mapped
 * PRESENT + USER at the expected frame. */
uint64_t vmm_query(uint64_t virt) {
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;

    uint64_t *pdpt_t = next_table(&pml4[i4], 0);
    if (!pdpt_t) { return 0; }
    uint64_t *pd_t = next_table(&pdpt_t[i3], 0);
    if (!pd_t) { return 0; }
    uint64_t *pt_t = next_table(&pd_t[i2], 0);
    if (!pt_t) { return 0; }
    return pt_t[i1];
}

/* ════════════════════════════════════════════════════════════════════════════════════════════════════
 * C7 P3b-6c (i) — PER-ENCLOSURE ADDRESS MAPS (design/54 §5 L20/L18, §9 Q11/I3). Each resident enclosure
 * gets its OWN four-level page-table hierarchy. The hierarchies SHARE the kernel half — the low identity
 * [0, CANONICAL_BASE) (the body's image, so the #PF handler and every body reach hold under any map) and
 * the higher-half direct map (PML4[256], the SAME pdpt_high, so a frame reads identically the instant CR3
 * changes) — and each has a PRIVATE user half (the program's range, CANONICAL_BASE up). Two enclosures at
 * base 0x400000 map distinct physical frames with no aliasing; the map is swapped at the coroutine hand-off
 * (vmm_switch). The body stays ONE ring-0 process — this is NOT fork (Q11): the user half is per-enclosure,
 * which makes memory MORE private, and no map is shared for writing.
 * ════════════════════════════════════════════════════════════════════════════════════════════════════*/

/* the boot map's CR3 (the body's own static pml4 — a link-time address == its physical address, beneath
 * CANONICAL_BASE and identity-reachable). vmm_init already loaded this at boot. */
uint64_t vmm_boot_cr3(void) { return (uint64_t)(uintptr_t)&pml4[0]; }

/* Allocate a fresh per-enclosure hierarchy that SHARES the kernel half and has an EMPTY private user half.
 * Built THROUGH the direct map (phys_to_virt), so it may be built while any map is active. Returns the new
 * hierarchy's CR3 (its pml4 physical address), or 0 on OOM (three frames: pml4, pdpt_low, pd_low). */
uint64_t vmm_map_new(void) {
    uint32_t pml4_f = pmm_alloc();
    if (pml4_f == 0) { return 0; }
    uint32_t pdpt_lo_f = pmm_alloc();
    if (pdpt_lo_f == 0) { pmm_free(pml4_f); return 0; }
    uint32_t pd_lo_f = pmm_alloc();
    if (pd_lo_f == 0) { pmm_free(pml4_f); pmm_free(pdpt_lo_f); return 0; }

    uint64_t *np    = (uint64_t *)phys_to_virt((uint64_t)pml4_f);
    uint64_t *npdpt = (uint64_t *)phys_to_virt((uint64_t)pdpt_lo_f);
    uint64_t *npd   = (uint64_t *)phys_to_virt((uint64_t)pd_lo_f);
    for (int i = 0; i < 512; i++) { np[i] = 0; npdpt[i] = 0; npd[i] = 0; }

    /* THE SHARED LOW IDENTITY [0, CANONICAL_BASE): copy the boot map's identity huge-page entries BY VALUE —
     * the same physical targets, byte-identical, so the body's image, stack, heap and page structures are
     * reachable identically the instant CR3 switches to this map (L20). These are leaf huge pages, so
     * copying the entry IS sharing (no lower table exists). The program's range (pd_low[K..511]) stays
     * empty — the enclosure's PRIVATE user half, filled by vmm_map_user after vmm_switch. */
    for (int i = 0; i < (int)(CANONICAL_BASE / HUGE_2M); i++) {
        npd[i] = pd_low[i];
    }
    npdpt[0] = ((uint64_t)pd_lo_f)   | PAGE_PRESENT | PAGE_RW;
    np[0]    = ((uint64_t)pdpt_lo_f) | PAGE_PRESENT | PAGE_RW;

    /* THE SHARED HIGHER-HALF DIRECT MAP: copy the boot map's PML4[256] entry — it points at the SAME
     * pdpt_high subtree, so this map and every map reach all physical memory through ONE identical direct
     * map (L20). This is the kernel half; it is NEVER made per-enclosure. */
#ifndef PLANT_MAPS_NO_KERNEL_HALF
    np[DIRECT_MAP_PML4_INDEX] = pml4[DIRECT_MAP_PML4_INDEX];
#else
    /* A4 PLANT (a map missing the kernel higher half): leave PML4[256] absent. The body faults on its own
     * direct map the instant it walks or reaches a frame under this map after a swap (a real #PF -> EXC +
     * halt) — a check that cannot fail is not a check (L19). */
    (void)0;
#endif
    /* C9 P3i — THE DEVICE REGION is kernel half too: copy its PML4 entry BY VALUE (the PDPT subtree under it is
     * the same one the boot map edits, so a range mapped after this map was made is seen by it as well). */
#ifndef PLANT_P3I_PML4_NOT_COPIED
    np[DEVICE_MAP_PML4_INDEX] = pml4[DEVICE_MAP_PML4_INDEX];
#endif
    return (uint64_t)pml4_f;   /* the new map's CR3 */
}

/* THE MAP-SWITCH (the coroutine hand-off's primitive): load `cr3` (from vmm_map_new / vmm_boot_cr3) into
 * CR3 AND point the active user-map root there, so a later vmm_map_user edits THIS map. The kernel half is
 * shared, so the body's code, stack and direct map keep working across the swap. */
void vmm_switch(uint64_t cr3) {
    g_umap = (uint64_t *)phys_to_virt(cr3);
    __asm__ volatile("mov %0, %%cr3" : : "r"(cr3) : "memory");
}

/* Read the PTE mapping `virt` IN the hierarchy rooted at `cr3` (0 if any level is absent or a huge page) —
 * a read-only walk through the direct map, independent of which map is active. floor_maps_run reads it to
 * prove two maps' user pages at the same virtual base land on DISTINCT physical frames (no aliasing, A1). */
uint64_t vmm_query_in(uint64_t cr3, uint64_t virt) {
    uint64_t *root = (uint64_t *)phys_to_virt(cr3);
    uint64_t i4 = (virt >> 39) & 0x1FF;
    uint64_t i3 = (virt >> 30) & 0x1FF;
    uint64_t i2 = (virt >> 21) & 0x1FF;
    uint64_t i1 = (virt >> 12) & 0x1FF;
    if (!(root[i4] & PAGE_PRESENT) || (root[i4] & PAGE_PS)) { return 0; }
    uint64_t *pdpt_t = (uint64_t *)phys_to_virt(root[i4] & ADDR_MASK);
    if (!(pdpt_t[i3] & PAGE_PRESENT) || (pdpt_t[i3] & PAGE_PS)) { return 0; }
    uint64_t *pd_t = (uint64_t *)phys_to_virt(pdpt_t[i3] & ADDR_MASK);
    if (!(pd_t[i2] & PAGE_PRESENT) || (pd_t[i2] & PAGE_PS)) { return 0; }
    uint64_t *pt_t = (uint64_t *)phys_to_virt(pd_t[i2] & ADDR_MASK);
    return pt_t[i1];
}

/* 1 iff the hierarchy rooted at `cr3` carries the kernel half BYTE-IDENTICAL to the boot map: the
 * higher-half direct map (PML4[256] entry equal — the SAME pdpt_high) AND the low identity
 * [0, CANONICAL_BASE) (each identity huge-page entry equal). floor_maps_run reads it for A4 (L20 — the
 * kernel half is shared, only the user half is per-enclosure). */
int vmm_map_kernel_half_matches(uint64_t cr3) {
    uint64_t *root = (uint64_t *)phys_to_virt(cr3);
    if (root[DIRECT_MAP_PML4_INDEX] != pml4[DIRECT_MAP_PML4_INDEX]) { return 0; }
    if (root[DEVICE_MAP_PML4_INDEX] != pml4[DEVICE_MAP_PML4_INDEX]) { return 0; }   /* C9 P3i: the device region too */
    if (!(root[0] & PAGE_PRESENT) || (root[0] & PAGE_PS)) { return 0; }
    uint64_t *pdpt_t = (uint64_t *)phys_to_virt(root[0] & ADDR_MASK);
    if (!(pdpt_t[0] & PAGE_PRESENT) || (pdpt_t[0] & PAGE_PS)) { return 0; }
    uint64_t *pd_t = (uint64_t *)phys_to_virt(pdpt_t[0] & ADDR_MASK);
    for (int i = 0; i < (int)(CANONICAL_BASE / HUGE_2M); i++) {
        if (pd_t[i] != pd_low[i]) { return 0; }
    }
    return 1;
}

#ifdef P3I_DEVMAP_CHECK
/* ════════════════════════════════════════════════════════════════════════════════════════════════════
 * C9 P3i — THE SELF-CHECK (a BUILD FLAG, -DP3I_DEVMAP_CHECK; either plant implies it). ABSENT FROM THE PRODUCT
 * BUILD: no boot line is added and the four transcript tests do not move. It maps the lab's emulated xHCI
 * controller wherever the firmware put it, reads its capability dword, maps a second range beside the screen's
 * slot, and proves every enclosure map sees the region. Each line is DEVMAP-CHECK ...; the last is the verdict.
 * ════════════════════════════════════════════════════════════════════════════════════════════════════*/
static inline void     p3i_outl(uint16_t port, uint32_t v) { __asm__ volatile("outl %0, %1" : : "a"(v), "Nd"(port)); }
static inline uint32_t p3i_inl(uint16_t port) { uint32_t v; __asm__ volatile("inl %1, %0" : "=a"(v) : "Nd"(port)); return v; }
static uint32_t p3i_cfg(uint32_t dev, uint32_t fn, uint32_t off) {
    p3i_outl(0xCF8, 0x80000000u | (dev << 11) | (fn << 8) | (off & 0xFCu));
    return p3i_inl(0xCFC);
}
static void p3i_kv(const char *k, uint64_t v) { serial_puts(" "); serial_puts(k); serial_puts("=0x"); serial_puthex64(v); }
static void p3i_verdict(const char *name, int ok) {
    serial_puts("DEVMAP-CHECK "); serial_puts(name); serial_puts(ok ? ": PASS\n" : ": FAIL\n");
}
/* the bus-0 function whose class dword (config 0x08 >> 8) equals `cls`; 1 and its slot on a hit */
static int p3i_find(uint32_t cls, uint32_t *dev, uint32_t *fn) {
    for (uint32_t d = 0; d < 32; d++) {
        for (uint32_t f = 0; f < 8; f++) {
            if ((p3i_cfg(d, f, 0) & 0xFFFFu) == 0xFFFFu) { continue; }
            if ((p3i_cfg(d, f, 8) >> 8) == cls) { *dev = d; *fn = f; return 1; }
        }
    }
    return 0;
}

void p3i_devmap_check(void) {
    int all = 1;
    int pat_ok;
    uint64_t pat = p3i_read_pat(&pat_ok);
    serial_puts("DEVMAP-CHECK pat"); p3i_kv("IA32_PAT", pat); p3i_kv("entry3", p3i_pat_entry(pat, 3u));
    p3i_kv("physbits", p3i_width_now()); serial_puts("\n");
    uint64_t want_bits = p3i_uc_leaf_bits(pat);

    uint32_t dev = 0, fn = 0;
    if (!p3i_find(0x0C0330u, &dev, &fn)) {
        serial_puts("DEVMAP-CHECK xhci: absent\n"); p3i_verdict("xhci-found", 0); all = 0;
    } else {
        uint32_t lo = p3i_cfg(dev, fn, 0x10), hi = ((lo >> 1) & 3u) == 2u ? p3i_cfg(dev, fn, 0x14) : 0;
        uint64_t bar0 = ((uint64_t)hi << 32) | (lo & ~0xFull);
        serial_puts("DEVMAP-CHECK xhci"); p3i_kv("dev", dev); p3i_kv("fn", fn); p3i_kv("bar0", bar0);
        p3i_kv("slot", bar0 >> 30); p3i_kv("cmd", p3i_cfg(dev, fn, 4) & 0xFFFFu); serial_puts("\n");

        uint64_t va = vmm_map_device(bar0, 0x4000, DEV_UC);
        serial_puts("DEVMAP-CHECK map-xhci"); p3i_kv("phys", bar0); p3i_kv("len", 0x4000); p3i_kv("va", va);
        serial_puts("\n");
        p3i_verdict("map-xhci", va != 0 && (va >> 39) == (DEV_BASE >> 39));
        if (va == 0) { all = 0; }
        else {
            uint32_t cap = *(volatile uint32_t *)(uintptr_t)va;
            serial_puts("DEVMAP-CHECK capability"); p3i_kv("dword", cap); p3i_kv("want", 0x01000040u);
            serial_puts("\n");
            int c_ok = (cap == 0x01000040u);
            p3i_verdict("capability", c_ok);
            if (!c_ok) { all = 0; }

            /* THE LEAF-BIT CHECK against the PAT-derived requirement: names the bit that is wrong */
            uint64_t pte = vmm_query(va & ~0xFFFull);
            uint64_t have = pte & (PAGE_PWT | PAGE_PCD | PAGE_PAT4K);
            serial_puts("DEVMAP-CHECK leaf"); p3i_kv("pte", pte); p3i_kv("want_bits", want_bits);
            p3i_kv("have_bits", have); serial_puts("\n");
            int l_ok = (pte & PAGE_PRESENT) && want_bits != P3I_NOT_UC && have == want_bits;
            if (!l_ok) {
                if (want_bits != P3I_NOT_UC) {
                    if ((want_bits & PAGE_PWT) && !(pte & PAGE_PWT)) { serial_puts("DEVMAP-CHECK leaf: bit PWT (0x8) is not set\n"); }
                    if ((want_bits & PAGE_PCD) && !(pte & PAGE_PCD)) { serial_puts("DEVMAP-CHECK leaf: bit PCD (0x10) is not set\n"); }
                } else {
                    serial_puts("DEVMAP-CHECK leaf: the PAT names no uncacheable entry 3\n");
                }
            }
            p3i_verdict("leaf-bits", l_ok);
            if (!l_ok) { all = 0; }

            /* the refusals and the repeat rule */
            uint64_t again = vmm_map_device(bar0, 0x4000, DEV_UC);
            int r_ok = (again == va);
            p3i_verdict("repeat-same-va", r_ok); if (!r_ok) { all = 0; }
            int o_ok = (vmm_map_device(bar0 + 0x1000, 0x1000, DEV_UC) == 0);      /* overlaps a different range */
            p3i_verdict("refuse-overlap", o_ok); if (!o_ok) { all = 0; }
            int z_ok = (vmm_map_device(bar0 + 0x100000, 0, DEV_UC) == 0);           /* len 0 */
            p3i_verdict("refuse-len0", z_ok); if (!z_ok) { all = 0; }
            int w_ok = (vmm_map_device(0xFFFFFFFFFFFFF000ull, 0x2000, DEV_UC) == 0); /* wraps 64 bits */
            p3i_verdict("refuse-wrap", w_ok); if (!w_ok) { all = 0; }
            unsigned wd = p3i_width_now();
            int p_ok = (wd < 64u) && (vmm_map_device(1ull << wd, 0x1000, DEV_UC) == 0);   /* past the width */
            p3i_verdict("refuse-past-width", p_ok); if (!p_ok) { all = 0; }
            int u_ok = (vmm_map_device(0x100000, 0x1000, DEV_UC) == 0);             /* under the direct map's cap */
            p3i_verdict("refuse-under-cap", u_ok); if (!u_ok) { all = 0; }

            /* A3 — EVERY ENCLOSURE MAP SEES THE REGION */
            uint64_t ncr3 = vmm_map_new();
            if (ncr3 == 0) { serial_puts("DEVMAP-CHECK maps: no frames\n"); p3i_verdict("maps", 0); all = 0; }
            else {
                uint64_t nent = ((uint64_t *)phys_to_virt(ncr3))[DEVICE_MAP_PML4_INDEX];
                serial_puts("DEVMAP-CHECK maps"); p3i_kv("newcr3", ncr3); p3i_kv("new_entry", nent);
                p3i_kv("boot_entry", pml4[DEVICE_MAP_PML4_INDEX]); serial_puts("\n");
                int e_ok = (nent == pml4[DEVICE_MAP_PML4_INDEX]);
                p3i_verdict("maps-entry-equal", e_ok); if (!e_ok) { all = 0; }
                int k_ok = vmm_map_kernel_half_matches(ncr3);
                p3i_verdict("maps-kernel-half", k_ok); if (!k_ok) { all = 0; }
                if (e_ok) {
                    vmm_switch(ncr3);
                    uint32_t cap2 = *(volatile uint32_t *)(uintptr_t)va;
                    vmm_switch(vmm_boot_cr3());
                    serial_puts("DEVMAP-CHECK maps"); p3i_kv("dword_under_new_map", cap2); serial_puts("\n");
                    int d_ok = (cap2 == cap);
                    p3i_verdict("maps-dword", d_ok); if (!d_ok) { all = 0; }
                } else {
                    serial_puts("DEVMAP-CHECK maps: dword read skipped (the entry is absent from the new map)\n");
                    p3i_verdict("maps-dword", 0); all = 0;
                }
            }
        }
    }

    /* the second range, in the SCREEN's 1 GiB slot on the gop shape: the std VGA card's BAR2 */
    uint32_t vd = 0, vf = 0;
    if (p3i_find(0x030000u, &vd, &vf)) {
        uint64_t bar2 = p3i_cfg(vd, vf, 0x18) & ~0xFull;
        uint64_t va2 = vmm_map_device(bar2, 0x1000, DEV_UC);
        serial_puts("DEVMAP-CHECK map-vga-bar2"); p3i_kv("phys", bar2); p3i_kv("slot", bar2 >> 30);
        p3i_kv("va", va2); p3i_kv("pte", va2 ? vmm_query(va2 & ~0xFFFull) : 0); serial_puts("\n");
        p3i_verdict("map-vga-bar2", va2 != 0); if (va2 == 0) { all = 0; }
    } else {
        serial_puts("DEVMAP-CHECK map-vga-bar2: no VGA function\n"); p3i_verdict("map-vga-bar2", 0); all = 0;
    }
    serial_puts("DEVMAP-CHECK pdpt_dev"); p3i_kv("pml4_entry", pml4[DEVICE_MAP_PML4_INDEX]);
    p3i_kv("pml4[256]", pml4[DIRECT_MAP_PML4_INDEX]); serial_puts("\n");
    p3i_verdict("ALL", all);
}
#endif /* P3I_DEVMAP_CHECK */
