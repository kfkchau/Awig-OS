/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSING.md at the public repository root. */
/* Awig OS body — THE BOX: one minimal guest, run in the machine's own hardware virtualisation (C9 P3c;
 * archi :6032 form (b), :6135 ruling B).
 *
 * WHAT THIS IS. When a multiboot module beginning with GUEST_MODULE_MAGIC is present and the VMX line
 * read cpuid=1 with the feature-control lock and VMX-outside-SMX bits set, the body turns VMX on
 * (VMXON), builds ONE VMCS, gives the guest its memory through extended page tables (EPT) mapping ONLY
 * frames this file allocated for it, runs it, serves the clock ports 0x70 and 0x71 and one report
 * port, REFUSES every other port and every address outside the guest's frames, writes one unsigned row
 * per exit to the box's own trail, and leaves VMX (VMXOFF). The body then continues its boot exactly as
 * before. Absent the module, or VMX unusable, it prints `BOX: none (<reason>)` and changes nothing.
 *
 * NO STATIC BOX STRUCTURES (RE-MINT 2, archi :6135 B). The body image may not grow a page: the VMXON
 * region, the VMCS, I/O bitmaps A and B, the MSR bitmap, every EPT table, every frame the guest is given
 * and the trail are single pmm_alloc frames (body.h), reached through the direct map (phys_to_virt) and
 * referenced by physical address. The only static state here is scalars (the frame addresses, the row
 * counters, the guest's saved general registers). PLANT_BOX_STATIC_PAGE restores a static page (A3b's
 * can-fail proof).
 *
 * THE BOUND IS THE MACHINE'S. The guest runs with every I/O port trapped (I/O bitmaps A and B all ones)
 * and every MSR trapped (MSR bitmap all ones), every exception intercepted, external interrupts
 * exiting, HLT exiting. EPT leaves exist for exactly two frames (GPA 0x1000 the guest's code, GPA 0x2000
 * its stack); every other guest-physical address is an EPT violation. The guest runs in 32-bit protected
 * mode, flat, with unrestricted guest (the machine's own VMX capability; A0 reads it).
 *
 * THE ROWS ARE UNSIGNED. The body holds no key (serve.h:161-163, precision a): a box row carries sig=0
 * chain=0 and never enters the estate's signed chain. The estate receives the printed rows as one receipt.
 *
 * NO MSR IS WRITTEN here: VMXON needs none, and MSR 0x3A (locked by firmware) is only READ.
 * The CR0 and CR4 bits VMX operation requires are set for the run and put back after VMXOFF.
 *
 * A SECOND KIND OF GUEST (C9 P3e-A). A guest module longer than one frame whose word after the magic is "LNX1" is
 * the lab's own stock Linux kernel (a bzImage, a tiny initramfs and a command line). It runs through a DECLARED SET
 * of classes (the THE LINUX GUEST block below) in guest RAM that is one contiguous run of frames taken from the
 * pool; the probe guest above is untouched, byte for byte, and keeps its one-frame limit.
 *
 * THE TIMER (C9 P3f). The Linux guest is given a virtual 8254 and 8259 pair through the ports the box already traps, and
 * its timer interrupt is delivered at VM entry only when the guest can take it (the block THE TIMER AND THE INTERRUPT PATH
 * below). The guest's clock is the host TSC less the time the box held the guest stopped, made by VMX TSC offsetting from
 * one measured ledger; no rate or offset is written in this file. The probe guest takes none of this path.
 */
#include "body.h"
#include "clock.h"          /* ticks_get(): the body's own tick counter, the clock the TSC is measured against (C9 P3f) */

/* ── the box's declared set ─────────────────────────────────────────────────────────────────────── */
#define BOX_CLOCK_ADDR_PORT  0x70u
#define BOX_CLOCK_DATA_PORT  0x71u
#define BOX_REPORT_PORT      0x500u
#define BOX_GUEST_CODE_GPA   0x1000ull
#define BOX_GUEST_DATA_GPA   0x2000ull
#define BOX_GUEST_PROBE_GPA  0x200000ull     /* the address the probe guest reads: outside its frames */
#define BOX_ENTRY_OFFSET     8u              /* the guest's code starts after the 8-byte magic */
#define BOX_MAX_ROWS         64u             /* the trail is one 4 KiB frame of 48-byte rows (85 fit) */

/* verdicts of a row */
#define V_SERVED   1u
#define V_REFUSED  2u
#define V_REPORT   3u
#define V_END      4u
#define V_HOSTINTR 5u
#define V_TICK     6u
#define V_INJECT   7u

/* ── VMCS field encodings (SDM Vol 3 Appendix B) ────────────────────────────────────────────────── */
#define F_GUEST_ES_SEL   0x0800u
#define F_GUEST_CS_SEL   0x0802u
#define F_GUEST_SS_SEL   0x0804u
#define F_GUEST_DS_SEL   0x0806u
#define F_GUEST_FS_SEL   0x0808u
#define F_GUEST_GS_SEL   0x080Au
#define F_GUEST_LDTR_SEL 0x080Cu
#define F_GUEST_TR_SEL   0x080Eu
#define F_HOST_ES_SEL    0x0C00u
#define F_HOST_CS_SEL    0x0C02u
#define F_HOST_SS_SEL    0x0C04u
#define F_HOST_DS_SEL    0x0C06u
#define F_HOST_FS_SEL    0x0C08u
#define F_HOST_GS_SEL    0x0C0Au
#define F_HOST_TR_SEL    0x0C0Cu
#define F_IO_BITMAP_A    0x2000u
#define F_IO_BITMAP_B    0x2002u
#define F_MSR_BITMAP     0x2004u
#define F_EPT_POINTER    0x201Au
#define F_GUEST_PHYS     0x2400u
#define F_VMCS_LINK      0x2800u
#define F_GUEST_DEBUGCTL 0x2802u
#define F_GUEST_EFER     0x2806u
#define F_HOST_EFER      0x2C02u
#define F_PIN_CTLS       0x4000u
#define F_PROC_CTLS      0x4002u
#define F_EXC_BITMAP     0x4004u
#define F_PF_MASK        0x4006u
#define F_PF_MATCH       0x4008u
#define F_CR3_TARGETS    0x400Au
#define F_EXIT_CTLS      0x400Cu
#define F_EXIT_MSR_STORE 0x400Eu
#define F_EXIT_MSR_LOAD  0x4010u
#define F_ENTRY_CTLS     0x4012u
#define F_ENTRY_MSR_LOAD 0x4014u
#define F_ENTRY_INTR     0x4016u
#define F_ENTRY_ERRCODE  0x4018u
#define F_ENTRY_ILEN     0x401Au
#define F_PROC2_CTLS     0x401Eu
#define F_VM_INSTR_ERR   0x4400u
#define F_EXIT_REASON    0x4402u
#define F_EXIT_ILEN      0x440Cu
#define F_GUEST_ES_LIM   0x4800u
#define F_GUEST_CS_LIM   0x4802u
#define F_GUEST_SS_LIM   0x4804u
#define F_GUEST_DS_LIM   0x4806u
#define F_GUEST_FS_LIM   0x4808u
#define F_GUEST_GS_LIM   0x480Au
#define F_GUEST_LDTR_LIM 0x480Cu
#define F_GUEST_TR_LIM   0x480Eu
#define F_GUEST_GDTR_LIM 0x4810u
#define F_GUEST_IDTR_LIM 0x4812u
#define F_GUEST_ES_AR    0x4814u
#define F_GUEST_CS_AR    0x4816u
#define F_GUEST_SS_AR    0x4818u
#define F_GUEST_DS_AR    0x481Au
#define F_GUEST_FS_AR    0x481Cu
#define F_GUEST_GS_AR    0x481Eu
#define F_GUEST_LDTR_AR  0x4820u
#define F_GUEST_TR_AR    0x4822u
#define F_GUEST_INTRBLK  0x4824u
#define F_GUEST_ACTIVITY 0x4826u
#define F_GUEST_SYSCS    0x482Au
#define F_HOST_SYSCS     0x4C00u
#define F_CR0_MASK       0x6000u
#define F_CR4_MASK       0x6002u
#define F_CR0_SHADOW     0x6004u
#define F_CR4_SHADOW     0x6006u
#define F_EXIT_QUAL      0x6400u
#define F_GUEST_CR0      0x6800u
#define F_GUEST_CR3      0x6802u
#define F_GUEST_CR4      0x6804u
#define F_GUEST_ES_BASE  0x6806u
#define F_GUEST_CS_BASE  0x6808u
#define F_GUEST_SS_BASE  0x680Au
#define F_GUEST_DS_BASE  0x680Cu
#define F_GUEST_FS_BASE  0x680Eu
#define F_GUEST_GS_BASE  0x6810u
#define F_GUEST_LDTR_BASE 0x6812u
#define F_GUEST_TR_BASE  0x6814u
#define F_GUEST_GDTR_BASE 0x6816u
#define F_GUEST_IDTR_BASE 0x6818u
#define F_GUEST_DR7      0x681Au
#define F_GUEST_RSP      0x681Cu
#define F_GUEST_RIP      0x681Eu
#define F_GUEST_RFLAGS   0x6820u
#define F_GUEST_PENDING  0x6822u
#define F_GUEST_SYSESP   0x6824u
#define F_GUEST_SYSEIP   0x6826u
#define F_HOST_CR0       0x6C00u
#define F_HOST_CR3       0x6C02u
#define F_HOST_CR4       0x6C04u
#define F_HOST_FS_BASE   0x6C06u
#define F_HOST_GS_BASE   0x6C08u
#define F_HOST_TR_BASE   0x6C0Au
#define F_HOST_GDTR_BASE 0x6C0Cu
#define F_HOST_IDTR_BASE 0x6C0Eu
#define F_HOST_SYSESP    0x6C10u
#define F_HOST_SYSEIP    0x6C12u
#define F_HOST_RIP       0x6C16u

/* exit reasons (basic, the low 16 bits) */
#define R_EXC_NMI    0u
#define R_EXT_INTR   1u
#define R_INTR_WINDOW 7u
#define R_HLT        12u
#define R_IO         30u
#define R_EPT_VIOL   48u
#define R_CPUID      10u
#define R_CR         28u
#define R_RDMSR      31u
#define R_WRMSR      32u
#define R_PREEMPT    52u
#define F_PREEMPT_TIMER 0x482Eu
#define F_IDT_VECTORING 0x4408u
#define F_TSC_OFFSET    0x2010u

/* ── the guest's general registers (vmx.S saves and loads this layout) ─────────────────────────── */
struct vmx_gprs { uint64_t r[15]; };   /* rax rcx rdx rbx rbp rsi rdi r8 .. r15 */

/* one unsigned row of the box's trail */
struct box_row {
    uint32_t seq, reason;
    uint64_t addr;       /* the port (I/O) or the guest-physical address (EPT) */
    uint32_t dir;        /* 0 = OUT / write, 1 = IN / read, 2 = none */
    uint32_t size;
    uint64_t value;
    uint32_t verdict, sig, chain, pad;   /* sig = chain = 0: the body holds no key */
};

int  vmx_enter(struct vmx_gprs *g, int launched);   /* vmx.S */
extern char vmx_exit_stub[];                        /* vmx.S: HOST_RIP */

/* ── the box's own scalar state: NO static page (A3b); every structure below is a pmm frame ────── */
static struct {
    uint64_t vmxon, vmcs, ioa, iob, msr, pml4, pdpt, pd, pt, gcode, gdata, trail;
    uint64_t pt2, canary;          /* PLANT_BOX_EPT_BODY_VISIBLE's two extra frames (0 otherwise) */
    uint64_t lnx;                  /* the Linux guest's state: one frame (0 for a probe guest) */
    uint32_t nrows, served, refused;
    struct vmx_gprs g;
} box;

#ifdef PLANT_BOX_STATIC_PAGE
/* PLANT (A3b): the VMCS as a static 4 KiB page-aligned array — an object the A3b check must refuse. */
static uint8_t box_static_vmcs[4096] __attribute__((aligned(4096)));
#endif

/* the guest module's physical range: set by kmain.c's content scan (0/0 when no module carries the magic) */
uint64_t g_guest_module_phys;
uint64_t g_guest_module_len;

struct dtr { uint16_t limit; uint64_t base; } __attribute__((packed));

/* ── small machine accessors ────────────────────────────────────────────────────────────────────── */
static inline uint64_t vx_rdmsr(uint32_t msr) {
    uint32_t lo, hi;
    __asm__ volatile("rdmsr" : "=a"(lo), "=d"(hi) : "c"(msr));
    return ((uint64_t)hi << 32) | lo;
}
static inline void vx_outb(uint16_t port, uint8_t v) { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(port)); }
static inline uint8_t vx_inb(uint16_t port) { uint8_t r; __asm__ volatile("inb %1, %0" : "=a"(r) : "Nd"(port)); return r; }
static inline uint64_t vx_cr0(void) { uint64_t v; __asm__ volatile("mov %%cr0, %0" : "=r"(v)); return v; }
static inline uint64_t vx_cr3(void) { uint64_t v; __asm__ volatile("mov %%cr3, %0" : "=r"(v)); return v; }
static inline uint64_t vx_cr4(void) { uint64_t v; __asm__ volatile("mov %%cr4, %0" : "=r"(v)); return v; }
static inline void vx_set_cr0(uint64_t v) { __asm__ volatile("mov %0, %%cr0" : : "r"(v) : "memory"); }
static inline void vx_set_cr4(uint64_t v) { __asm__ volatile("mov %0, %%cr4" : : "r"(v) : "memory"); }

static inline int vx_vmxon(uint64_t pa)   { uint8_t e; __asm__ volatile("vmxon %1; setna %0"   : "=q"(e) : "m"(pa) : "cc", "memory"); return e; }
static inline int vx_vmclear(uint64_t pa) { uint8_t e; __asm__ volatile("vmclear %1; setna %0" : "=q"(e) : "m"(pa) : "cc", "memory"); return e; }
static inline int vx_vmptrld(uint64_t pa) { uint8_t e; __asm__ volatile("vmptrld %1; setna %0" : "=q"(e) : "m"(pa) : "cc", "memory"); return e; }
static inline void vx_vmxoff(void)        { __asm__ volatile("vmxoff" : : : "cc", "memory"); }
static inline int vx_vmwrite(uint32_t field, uint64_t v) {
    uint8_t e;
    __asm__ volatile("vmwrite %2, %1; setna %0" : "=q"(e) : "r"((uint64_t)field), "r"(v) : "cc");
    return e;
}
static inline uint64_t vx_vmread(uint32_t field) {
    uint64_t v;
    __asm__ volatile("vmread %1, %0" : "=r"(v) : "r"((uint64_t)field) : "cc");
    return v;
}

/* ── small printers (the body has the hex ones; a decimal one is local) ────────────────────────── */
static void put_dec(uint32_t v) {
    char t[10];
    int n = 0;
    do { t[n++] = (char)('0' + v % 10u); v /= 10u; } while (v != 0 && n < 10);
    while (n > 0) { serial_putc(t[--n]); }
}

/* ── frames: every box structure is one pmm_alloc frame, zeroed, reached through the direct map ─── */
static uint64_t fr_new(void) {
    uint32_t f = pmm_alloc();
    if (f == 0) { return 0; }
    uint64_t *p = (uint64_t *)phys_to_virt(f);
    for (uint32_t i = 0; i < FRAME_SIZE / 8u; i++) { p[i] = 0; }
    return f;
}
static void fr_fill(uint64_t pa, uint8_t b) {
    uint8_t *p = (uint8_t *)phys_to_virt(pa);
    for (uint32_t i = 0; i < FRAME_SIZE; i++) { p[i] = b; }
}

/* THE ALLOCATOR'S OWN STATE, READ THROUGH ITS PUBLIC SURFACE (pmm.c is not in this unit's fence): a frame is
 * allocator-owned iff pmm_free() of it moves pmm_free_count(). The frame is then taken back (the lowest-free
 * allocator hands out any lower free frames first; those are held and released). Returns 1 iff owned. */
static int fr_owned(uint64_t pa) {
    uint32_t f = (uint32_t)pa;
    uint32_t before = pmm_free_count();
    pmm_free(f);
    if (pmm_free_count() == before) { return 0; }       /* nothing changed: the allocator did not hold it */
    uint32_t held[64];
    uint32_t n = 0;
    int ok = 0;
    for (;;) {
        uint32_t g = pmm_alloc();
        if (g == f) { ok = 1; break; }
        if (g == 0 || n >= 64u) { break; }
        held[n++] = g;
    }
    for (uint32_t i = 0; i < n; i++) { pmm_free(held[i]); }
    return ok ? 1 : -1;                                  /* -1: could not take the frame back (never expected) */
}

/* ── the trail ──────────────────────────────────────────────────────────────────────────────────── */
static void row_add(uint32_t reason, uint64_t addr, uint32_t dir, uint32_t size, uint64_t value, uint32_t verdict) {
    if (box.nrows >= BOX_MAX_ROWS) { return; }
    struct box_row *rows = (struct box_row *)phys_to_virt(box.trail);
    struct box_row *r = &rows[box.nrows];
    r->seq = box.nrows;
    r->reason = reason;
    r->addr = addr;
    r->dir = dir;
    r->size = size;
    r->value = value;
    r->verdict = verdict;
    r->sig = 0;
    r->chain = 0;
    r->pad = 0;
    box.nrows++;
    if (verdict == V_SERVED || verdict == V_INJECT) { box.served++; }
    if (verdict == V_REFUSED) { box.refused++; }
}

static void row_print(const struct box_row *r) {
    serial_puts("BOX-ROW: seq=0x");   serial_puthex32(r->seq);
    serial_puts(" reason=0x");        serial_puthex32(r->reason);
    serial_puts(" addr=0x");          serial_puthex64(r->addr);
    serial_puts(r->dir == 0 ? " dir=OUT" : r->dir == 1 ? " dir=IN" : " dir=NONE");
    serial_puts(" size=");            put_dec(r->size);
    serial_puts(" value=0x");         serial_puthex64(r->value);
    serial_puts(r->verdict == V_SERVED ? " verdict=SERVED" : r->verdict == V_REFUSED ? " verdict=REFUSED"
                : r->verdict == V_REPORT ? " verdict=REPORT" : r->verdict == V_END ? " verdict=END"
                : r->verdict == V_TICK ? " verdict=TICK" : r->verdict == V_INJECT ? " verdict=INJECT" : " verdict=HOSTINTR");
    serial_puts(" sig=0 chain=0\n");
}

/* ── the exits ──────────────────────────────────────────────────────────────────────────────────── */
/* An I/O instruction. Returns 0 to continue the guest, 1 to stop it. */
static int on_io(void) {
    uint64_t q   = vx_vmread(F_EXIT_QUAL);
    uint32_t port = (uint32_t)(q >> 16) & 0xFFFFu;
    uint32_t size = (uint32_t)(q & 7u) + 1u;
    int in  = (int)((q >> 3) & 1u);
    int str = (int)((q >> 4) & 1u);
    uint64_t mask = (size == 1u) ? 0xFFull : (size == 2u) ? 0xFFFFull : 0xFFFFFFFFull;
    uint64_t rax = box.g.r[0];
    uint32_t dir = in ? 1u : 0u;

    if (str) {                                   /* INS/OUTS: not emulated, the guest is stopped */
        row_add(R_IO, port, dir, size, 0, V_REFUSED);
        return 1;
    }
    int serve = (port == BOX_CLOCK_ADDR_PORT || port == BOX_CLOCK_DATA_PORT);
#ifdef PLANT_BOX_PORT_PASSTHRU
    serve = 1;                                   /* PLANT (A2): every port is served natively */
#endif
    if (serve && size == 1u) {
        if (in) {
            uint8_t v = vx_inb((uint16_t)port);
            box.g.r[0] = (rax & ~mask) | v;
            row_add(R_IO, port, 1u, 1u, v, V_SERVED);
        } else {
            vx_outb((uint16_t)port, (uint8_t)rax);
            row_add(R_IO, port, 0u, 1u, rax & mask, V_SERVED);
        }
    } else if (port == BOX_REPORT_PORT && !in) {
        row_add(R_IO, port, 0u, size, rax & mask, V_REPORT);
    } else if (in) {                             /* REFUSED: the native no-device answer (all ones) */
        box.g.r[0] = rax | mask;
        row_add(R_IO, port, 1u, size, mask, V_REFUSED);
    } else {                                     /* REFUSED: the write is dropped */
        row_add(R_IO, port, 0u, size, rax & mask, V_REFUSED);
    }
    (void)vx_vmwrite(F_GUEST_RIP, vx_vmread(F_GUEST_RIP) + vx_vmread(F_EXIT_ILEN));
    return 0;
}

/* ── control adjustment: a wanted bit must be settable, a must-be-one bit is forced ────────────── */
static int ctl_adjust(uint32_t msr, uint32_t want, uint32_t *out) {
    uint64_t m = vx_rdmsr(msr);
    uint32_t lo = (uint32_t)m, hi = (uint32_t)(m >> 32);
    uint32_t v = (want | lo) & hi;
    if ((v & want) != want) { return -1; }
    *out = v;
    return 0;
}

/* ═══════════════════════════════════════════════════════════════════════════════════════════════════
 * THE LINUX GUEST (C9 P3e-A; archi :6377, countersigned at :6381) — a stock kernel run in the box through a
 * DECLARED SET.
 *
 * A guest module longer than one frame whose word after the magic is "LNX1" is a Linux module: the lab's own
 * unmodified bzImage, a tiny initramfs and a command line (the layout is tests/fixtures/c9_p3e_linux/mkblob.py).
 * The box loads it by the kernel's 32-bit boot protocol into ONE contiguous 2 MiB-aligned run of frames taken
 * from the frame pool (pmm_take_run), maps exactly that run by 2 MiB EPT leaves, and starts it flat in 32-bit
 * protected mode at the kernel's own entry. The kernel is read and never modified.
 *
 * THE DECLARED SET (box_set[] and its tables below) is the ONE statement of what the kernel is served: every class
 * has a kind (value: the reply depends on nothing the guest did; device: the reply or a later effect depends on
 * what the guest wrote; refused: a class the kernel meets, named, with the native no-device answer; cpu: the
 * processor's own state or the box's own heartbeat) and a verdict. The box prints it once as BOX-SET lines. NO
 * CLASS IS A DEFAULT: an exit the set does not name ends the guest by name, an undeclared I/O port is REFUSED (the
 * native all-ones read, the dropped write) with one full row each, and a guest-physical address outside the guest's
 * RAM and the declared window is an EPT violation that ends the guest.
 *
 * THE ROWS (F1): every refused exit, the first exit of each class and direction, and the stop are full BOX-ROW
 * lines. Later exits of a class already seen are COUNTED into that class's closing BOX-CLASS row, so no exit is
 * unrecorded: the full rows plus the counted repeats equal BOX-END exits. The rows stay unsigned (sig=0 chain=0).
 *
 * THE STOP (F3): the box's own heartbeat is the machine's VMX-preemption timer. A guest that runs for a whole
 * heartbeat without an exit shows it; when no guest-originated exit has come for BOX_STOP_WINDOW_S seconds of the
 * CMOS clock the box ends the guest with its own row. The guest is a stock kernel that stops making exits in its
 * first timer calibration, because no timer or interrupt controller is declared: that silence is the named stop.
 *
 * All mutable Linux state is ONE pmm frame (struct lnx), so the image holds no static box page.
 * ═══════════════════════════════════════════════════════════════════════════════════════════════════ */
#ifndef BOX_STOP_WINDOW_S
#define BOX_STOP_WINDOW_S  20u        /* DERIVED from the longest measured gap between guest exits: 9 s on the ticking boot (C9-P3e-W) */
#endif
#define BOX_LNX_EXIT_CAP   1000000ull /* a guest that never goes quiet and never ends is still ended */
#define BOX_HEARTBEAT      4000000u   /* VMX-preemption timer value: about a tenth of a second here */

#define LNX_MAGIC          0x31584e4cu            /* "LNX1" */
#define LNX_ZP_GPA         0x10000ull             /* the boot parameters ("zero page") */
#define LNX_CMDLINE_GPA    0x20000ull
#define LNX_KERNEL_GPA     0x100000ull            /* the protected-mode kernel, per the boot protocol */
#define LNX_STACK_GPA      0x9F000ull
#define LNX_LAPIC_GPA      0xFEE00000ull          /* the one declared memory window */
#define LNX_EPT_RWX_WB     (7ull | (6ull << 3))
#define LNX_EPT_R_WB       (1ull | (6ull << 3))
#define LNX_EPT_RW_WB      (3ull | (6ull << 3))
/* C9-IP6a BEGIN: the guest's RAM at its own host address, and the first mebibyte answered */
#define LNX_LOW_PAGES      32u                    /* the low usable range [0, 0x20000): 32 frames of its own, taken at load and returned when the guest ends */
#define LNX_LOW_END        0x20000ull
#define LNX_ONE_MIB        0x100000ull
#define LNX_FIRST_GIB      0x40000000ull          /* the guest's RAM leaves hang off PDPT[0]: the run must lie inside the first GiB (the body's direct map is capped there) */
/* C9-IP6a END */

/* kinds and classes */
#define KD_VALUE    0u
#define KD_DEVICE   1u
#define KD_REFUSED  2u
#define KD_CPU      3u
enum { CL_CPUID, CL_MSR, CL_CR0, CL_CMOS, CL_DELAY, CL_UART, CL_PCI, CL_PIT, CL_PIC, CL_LAPIC, CL_TICK, CL_IRQ, CL_LEGACY, CL_IDLE, NCLASS };

static const char *const cl_name[NCLASS] = { "CPUID", "MSR", "CR0", "CMOS", "DELAY", "UART", "PCI", "PIT", "PIC", "LAPIC", "TICK", "IRQ0", "LEGACY", "IDLE" };
static const char *const kd_name[4] = { "value", "device", "refused", "cpu" };
/* C9-P3k: the PCI class (the seventh) is a DEVICE: with a controller on the real bus 0 it serves a bus (it was `refused` while no bus stood behind it) */
static const uint8_t cl_kind[NCLASS] = { KD_VALUE, KD_VALUE, KD_CPU, KD_VALUE, KD_VALUE, KD_DEVICE, KD_DEVICE, KD_DEVICE,
                                         KD_DEVICE, KD_DEVICE, KD_CPU, KD_DEVICE, KD_REFUSED, KD_CPU };

/* the I/O ports: a port in no row is undeclared and REFUSED */
struct box_port { uint16_t lo, hi; uint8_t cls; const char *what; };
static const struct box_port box_ports[] = {
    { 0x0020, 0x0021, CL_PIC,   "8259 PIC (master): command and mask registers, the end-of-interrupt, the vector base; a virtual controller, the host's own is never written" },
    { 0x0040, 0x0043, CL_PIT,   "8254 PIT: channels 0 and 2 count the guest's own clock (the host TSC less the time the box held the guest stopped, at the measured TSC rate), channel 0 raises line 0; a virtual counter, the host's own is never written" },
    { 0x0061, 0x0061, CL_PIT,   "system control port B: channel 2 gate, speaker data, the refresh toggle and the channel 2 output; virtual, the host's own is never written" },
    { 0x0070, 0x0071, CL_CMOS,  "CMOS index and data: read and written on the machine's own clock, as C9 P3c serves them" },
    { 0x00A0, 0x00A1, CL_PIC,   "8259 PIC (slave): command and mask registers; no source is wired to it" },
    { 0x00ED, 0x00ED, CL_DELAY, "I/O delay port: write dropped" },
#ifndef PLANT_BOX_NO_UART
    { 0x03F8, 0x03FF, CL_UART,  "16550 UART (COM1): a register file, a transmit that always completes, bytes to the body's serial as GCON lines" },
#endif
    { 0x002E, 0x002F, CL_LEGACY, "super-I/O index and data (0x2e): the kernel probes it and finds nothing: all-ones read, write dropped, counted" },
    { 0x004E, 0x004F, CL_LEGACY, "super-I/O index and data (0x4e): all-ones read, write dropped, counted" },
    { 0x0060, 0x0060, CL_LEGACY, "i8042 keyboard controller data: no controller behind it: all-ones read, write dropped, counted" },
    { 0x0064, 0x0064, CL_LEGACY, "i8042 keyboard controller status and command: all-ones read, write dropped, counted" },
    { 0x0087, 0x0087, CL_LEGACY, "DMA page register: all-ones read, write dropped, counted" },
    { 0x02E9, 0x02E9, CL_LEGACY, "the fourth serial port's interrupt-enable register (0x2e8 base): absent, all-ones read, write dropped, counted" },
    { 0x02F9, 0x02F9, CL_LEGACY, "the second serial port's interrupt-enable register (0x2f8 base): absent, all-ones read, write dropped, counted" },
    { 0x03E9, 0x03E9, CL_LEGACY, "the third serial port's interrupt-enable register (0x3e8 base): absent, all-ones read, write dropped, counted" },
    { 0x0CF8, 0x0CFF, CL_PCI,   "PCI configuration mechanism #1 (C9-P3k): with a USB host controller on bus 0 the box presents a host bridge at 00:00.0 and that one controller, its header read from the real configuration space into a shadow that the guest writes and no write leaves; every other function reads all-ones and drops writes; with no controller the answer is all-ones read, write dropped, no bus behind it" },
};

/* C9-P3m4c BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE GUEST IS SERVED ITS OWN APIC-BASE VIEW WHATEVER MODE THE HOST ENTERED (C9-P3m4c; fact 2 of the C9-P3m4a spike; archi :7507, rulings one and two).
 * The box hides x2APIC from the guest's CPUID (leaf 1, ECX bit 21), so a guest believes its local interrupt controller is xAPIC-only. Before this unit a guest READ of IA32_APIC_BASE (MSR 0x1B)
 * was the HOST's own value and a guest WRITE ended the guest (`an MSR the box does not name`): a host that had entered x2APIC mode (bit 10) handed the guest an APIC base it was never offered, and the
 * guest's first write of the register ended it (the spike's q1x). Now a guest read returns the guest-facing view (the host's value before the guest has written the register, the guest's own last write
 * after it, bit 10 clear in both) and a guest write is served into ONE word of shadow and never reaches the host. A write that SETS bit 10 asks for a mode this box never offered: it ends the guest by name.
 * The shadow is ONE word, g_p3m4c_apicb: 0 until the guest writes; then the written value with bit 63 set as the held mark (bit 63 is reserved in the register, so it is never part of a served value).
 * PLANT_P3M4C_PASS_THROUGH restores the old rows (the host's value on read, the write not named); PLANT_P3M4C_READ_UNMASKED serves the write and returns the value with bit 10 as the host or the guest holds it.
 * SCENARIO_P3M4C_HOST_X2APIC is a lab build and is not in the product build: the body switches its own local APIC to x2APIC mode before the box runs. It is the ONLY write of IA32_APIC_BASE in the tree. */
#define H_SHADOW 4u                                                           /* a write direction: held in the guest's shadow word, never passed to the host */
#ifdef PLANT_P3M4C_PASS_THROUGH
#define P3M4C_WR H_NONE
#else
#define P3M4C_WR H_SHADOW
#endif
/* P3M4C-PURE:BEGIN — the guest-facing value of IA32_APIC_BASE, pure: no body symbol and no memory access (the host test compiles THIS span with the host's compiler). */
#define P3M4C_EXTD (1ull << 10)                                               /* IA32_APIC_BASE bit 10: x2APIC mode */
#define P3M4C_HELD (1ull << 63)                                               /* the shadow's mark that the guest has written the register */
#ifdef PLANT_P3M4C_READ_UNMASKED
#define P3M4C_READ_CLEARS 0ull                                                /* PLANT: the read keeps bit 10 as the host or the guest holds it */
#else
#define P3M4C_READ_CLEARS P3M4C_EXTD
#endif
/* what a guest read of the register returns: the guest's own last write once there is one, the host's value before; bit 10 clear and every other bit as held */
static inline uint64_t p3m4c_view(uint64_t host, uint64_t shadow) { return (((shadow & P3M4C_HELD) ? (shadow & ~P3M4C_HELD) : host) & ~P3M4C_READ_CLEARS); }
/* a guest write that sets bit 10 asks for x2APIC mode: refused */
static inline int p3m4c_write_refused(uint64_t v) { return (int)((v >> 10) & 1u); }
/* the shadow word after a served write of v */
static inline uint64_t p3m4c_hold(uint64_t v) { return v | P3M4C_HELD; }
/* P3M4C-PURE:END */
static uint64_t g_p3m4c_apicb;                                                /* the guest's shadow of IA32_APIC_BASE: 0 until the guest writes it */
/* C9-P3m4c END */

/* the model-specific registers: how a read and a write are answered. NOT-NAMED means that direction ends the guest. */
#define H_NONE 0u
#define H_VMCS 1u
#define H_HOST 2u
#define H_ZERO 3u
struct box_msr { uint32_t msr; uint8_t rd, wr; };
static const struct box_msr box_msrs[] = {
    { 0x00000017u, H_ZERO, H_NONE }, { 0x0000008Bu, H_HOST, H_ZERO }, { 0x000000FEu, H_ZERO, H_NONE },
    { 0x0000010Au, H_ZERO, H_NONE }, { 0x00000174u, H_NONE, H_VMCS }, { 0x00000175u, H_NONE, H_VMCS },
    { 0x00000176u, H_NONE, H_VMCS }, { 0x000001A0u, H_HOST, H_NONE }, { 0x0000001Bu, H_HOST, P3M4C_WR },   /* C9-P3m4c: the 0x1B write is held in the shadow (it was H_NONE) */
    { 0x00000277u, H_HOST, H_HOST }, { 0x000002FFu, H_ZERO, H_ZERO }, { 0xC0000080u, H_VMCS, H_VMCS },
    { 0xC0000081u, H_NONE, H_HOST }, { 0xC0000082u, H_NONE, H_HOST }, { 0xC0000084u, H_NONE, H_HOST },
    { 0xC0000100u, H_NONE, H_VMCS }, { 0xC0000101u, H_NONE, H_VMCS }, { 0xC0000102u, H_NONE, H_HOST },
    /* C9 P3f (archi :6454): the twelve the kernel's boot reads or writes beyond the set above, each named: read as zero, a write dropped */
    { 0x00000034u, H_ZERO, H_NONE }, { 0x0000003Au, H_ZERO, H_ZERO }, { 0x00000048u, H_ZERO, H_ZERO }, { 0x000000CEu, H_ZERO, H_NONE },
    { 0x00000140u, H_ZERO, H_ZERO }, { 0x00000179u, H_ZERO, H_NONE }, { 0x0000017Au, H_ZERO, H_NONE }, { 0x0000064Eu, H_ZERO, H_NONE },
    { 0xC0011029u, H_ZERO, H_NONE },
    { 0x00000049u, H_NONE, H_ZERO },
};
#define BOX_NMSR (sizeof(box_msrs) / sizeof(box_msrs[0]))

/* CPUID: the host's own answer, with these bits cleared (not offered), or the whole leaf zero */
struct box_cmask { uint32_t leaf, sub; uint8_t reg; uint32_t clear; const char *what; };
#define SUB_ANY 0xFFFFFFFFu
static const struct box_cmask box_cmasks[] = {
    { 0x00000001u, SUB_ANY, 2, (1u << 5) | (1u << 3) | (1u << 21) | (1u << 24) | (1u << 26) | (1u << 27) | (1u << 28) | (1u << 12) | (1u << 29) | (1u << 31),
      "leaf 1 ECX: VMX MONITOR x2APIC TSC-deadline XSAVE OSXSAVE AVX FMA F16C hypervisor are not offered" },
    { 0x00000007u, 0, 1, (1u << 10) | (1u << 2), "leaf 7 EBX: INVPCID SGX are not offered (the box does not enable them)" },
#ifndef PLANT_SH1_K7_OFFER_TSC_ADJUST                                   /* sh1_k7 */
    { 0x00000007u, 0, 1, (1u << 1), "leaf 7 EBX: TSC_ADJUST is not offered (the box offers no feature whose register it does not name)" },   /* sh1_k5 */
#endif                                                                   /* sh1_k7 */
    { 0x00000007u, 0, 2, (1u << 5) | (1u << 3) | (1u << 4) | (1u << 22) | (1u << 7), "leaf 7 ECX: WAITPKG PKU OSPKE RDPID CET-SS are not offered" },
    { 0x00000007u, 0, 3, (1u << 20), "leaf 7 EDX: CET-IBT is not offered" },
    { 0x80000001u, SUB_ANY, 3, (1u << 27), "leaf 0x80000001 EDX: RDTSCP is not offered" },
};
#define BOX_NCMASK (sizeof(box_cmasks) / sizeof(box_cmasks[0]))

/* the guest's state in ONE frame (no static box page): the 16550, the counters, the stop rule */
#define LNX_NSLOT (2u * NCLASS)
struct vpic { uint8_t imr, irr, isr, base, step, ic4, single, aeoi, rsel; };   /* one 8259 (C9 P3f) */
struct vch {                                   /* one 8254 channel (C9 P3f) */
    uint64_t t0, acc, k;                       /* TSC at the start of the counting interval; TSC counted before it; periods raised */
    uint32_t reload;                           /* 1..65536 */
    uint16_t latch;
    uint8_t mode, rw, wflip, rflip, gate, loaded, latched, fired, lo;
};
/* C9-P3k BEGIN: the PCI bus the box presents (state; it lives in the one frame of struct lnx) */
struct pcx {
    uint8_t  present, bridge, seen, dev, fn, typebits, sz_lat[2];   /* a bus is presented; its host bridge is; a controller was found; the controller's real slot; BAR0's low nibble; BAR dwords last written all-ones */
    uint32_t addr, caplen;                                          /* the guest's 0xCF8 address latch; the controller's CAPLENGTH */
    uint64_t bar, size, foot, va;                                   /* the real BAR0; its size DERIVED from the controller's capability registers; the footprint it was rounded up from; the body's uncached reach of the window's first page */
    uint64_t pdpt, pd, pt;                                          /* the window's table frames (0 where an existing table is reused) */
    uint32_t id_hb, cls_hb, id_ct, cls_ct;                          /* ids and class dwords as the real configuration space gave them */
    uint32_t cmd0, lo0, hi0, usbcmd0, usbsts0;                      /* the REAL device before the guest: command, BAR0 low and high, USBCMD, USBSTS */
    uint32_t n_ct_rd, n_ct_wr, n_hb_rd, n_hb_wr, n_ot_rd, n_ot_wr;  /* guest configuration accesses by target: the controller's shadow, the bridge, every other function */
    uint8_t  hb[256], cx[256];                                      /* the bridge's header; the controller's SHADOW header (what the guest reads, and writes into) */
    const char *why;                                                /* why a found controller was not presented */
    uint8_t  nvme, shared, gated, rline, wline;                     /* C9-P3m1: an NVM Express function (class 0x010802); its leaves sit in the FIRST function's table; the interrupt-line gate ran; its real interrupt-line byte; the line wired (0 = none) */
    uint8_t  k3, k2;                                                /* C9-P3m3: how the window's page directory and page table were derived (PCX_K_*): the report's `tables=` words are read from these two */
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
    uint32_t k8w[8];                                                /* sh1_k8: the USB controllers passed over (memory decode off), each as device << 24 | function << 16 | command, in device order; the eight is PCX_K8_N */
    uint8_t  k8n, k8more;                                           /* sh1_k8: how many of them k8w holds; how many more were found past the eighth and are counted only */
#endif                                                                   /* sh1_k8 */
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
    uint32_t k11first, k11end, k11n;                                /* sh1_k11: the list of further registers: the byte of its first header, the byte where it ends (the furthest byte it names), the headers read; all 0 where HCCPARAMS1 names no list */
    uint8_t  k11w;                                                  /* sh1_k11: 1 where the window's size was widened to cover the list's end */
#endif                                                                   /* sh1_k11 */
};
/* C9-P3k END */
/* C9-IP6b BEGIN: the controller's interrupt line (state; it lives in the one frame of struct lnx) */
struct dvx {
    uint8_t  wired, line, held, eoi_s;                    /* the host's line is open for this run; the legacy line (8 to 15) from the controller's real interrupt-line byte; the host's line is held masked since a receipt, until the guest is done with it; the guest's slave end-of-interrupt for the line is seen and the master's is awaited */
    uint32_t extint, noflag, raised, injected, handled, unmasks, hstate, elcr;   /* exits for the host's line; of those, ones that found no receipt; virtual raises of the slave's line; injections of it; slave-then-master end-of-interrupt pairs; host-line re-opens; the host slave's request register and mask at the end; the chipset's trigger register */
    const char *why;                                      /* why a presented controller's line was not wired */
};
/* the host's half (src/awigos/body/idt.c) */
extern volatile uint32_t g_hostirq_count;
uint32_t hostirq_elcr(void);
uint32_t hostirq_open(uint32_t line);
void hostirq_close(void);
void hostirq_unmask(void);
void hostirq_poll(void);
uint32_t hostirq_take(void);
uint32_t hostirq_state(void);
/* C9-IP6b END */
struct lnx {
    uint64_t base, size;                       /* the guest's RAM: host-physical base (2 MiB aligned), bytes */
    uint64_t pd3, pt3, ones, sink;             /* the declared window's two table frames and its two shared pages */
    uint64_t ent, c0f0, c0f1, eptp;
    uint64_t nexit, gexits, seen, hb;          /* all exits, guest-originated exits, the count at the last beat, beats */
    uint64_t cnt[LNX_NSLOT], first[LNX_NSLOT]; /* repeats counted, and the exit number of a slot's first (a full row) */
    uint64_t sv[8];                            /* the host's MSRs the box performs for the guest, restored at the end */
    uint64_t uart_bytes;
    uint32_t ll, gcon_lines;
    uint32_t active_t, quiet_t, gap_max;       /* CMOS seconds of the day */
    uint8_t quiet, ier, lcr, mcr, scr, dll, dlm, fcr, thri, cmos_idx, bcd, invept_type, stopwin;
    uint64_t ptx;                              /* PLANT_BOX_SERVE_ALL's one extra table frame (0 otherwise) */
    uint64_t low[LNX_LOW_PAGES];               /* C9-IP6a: the frames behind the low usable range [0, 0x20000), returned at the end (0 where not taken) */
    struct vpic pic[2];                        /* the virtual 8259 pair: master, slave */
    struct vch ch[3];                          /* the virtual 8254's three channels */
    uint64_t tsc_hz, t_org, last_chk;          /* the host TSC's rate in Hz, MEASURED at entry against the body's own tick; the host TSC at the guest's entry; the stop rule's last look */
    uint64_t t_a, t_b, rhw, ledger, used;      /* VIRTUAL TIME: the TSC just before an entry and just after an exit; the fastest round trip seen; the time the box held the guest stopped (the MEASURED ledger); the offset in use (equal to the ledger, except under PLANT_BOX_STATED_TIME) */
    uint64_t plant_used, nclamp;               /* PLANT_BOX_STATED_TIME's offset (the fastest round trips alone, no handler time); the spans clamped at zero (BOX-SPAN) */
    uint64_t nraise, nirq, nwin, nbad;         /* line-0 edges raised, interrupts delivered, window exits asked, injections while the guest could not take them */
    uint64_t nidle, idle_ticks;                /* C9 P3j: halts with interrupts on served as an idle wait; the host cycles those waits took, left OUT of the ledger (the guest's own time) */
    struct pcx pcx;                            /* C9-P3k: the PCI bus the box presents (marked region) */
    struct pcx pcn;                            /* C9-P3m1: the second presented function, the NVM Express controller (marked region) */
    struct dvx dv;                             /* C9-IP6b: the controller's interrupt line (marked region) */
    uint8_t stamped;                           /* which named console lines have been stamped (bit 0: the banner, 1: the init, 2: the init's TSC1 line, 3: its TSC2 line) */
    uint64_t tag_exit;                         /* the exit number at which the sixth byte of a line (its tag) was sent: the stamp's distance from it is reported (BOX-STAMP since=) */
    uint32_t proc_base, proc_win;              /* the processor-based controls without and with the interrupt window */
    uint8_t pt_shift, win, injected, inj_prev, p61;   /* the preemption timer's TSC shift; a window is asked; this entry injects; the last one did; port 0x61's written bits */
#ifdef P3E_MEASURE_GAP
    uint32_t qbeats;
#endif
    const char *stopmsg;
    char line[200];
};
_Static_assert(sizeof(struct lnx) <= 4096, "the Linux state is one frame");

static inline struct lnx *LNX(void) { return (struct lnx *)phys_to_virt(box.lnx); }

static void put_dec64(uint64_t v) {
    char t[20];
    int n = 0;
    do { t[n++] = (char)('0' + v % 10u); v /= 10u; } while (v != 0 && n < 20);
    while (n > 0) { serial_putc(t[--n]); }
}
static void put_hex(uint64_t v) { serial_puts("0x"); serial_puthex64(v); }
static void put_hex_pair(uint64_t lo, uint64_t hi) { put_hex(lo); serial_puts("-"); put_hex(hi); }

static inline void wr32(uint8_t *b, uint32_t o, uint32_t v) { for (uint32_t i = 0; i < 4; i++) { b[o + i] = (uint8_t)(v >> (8 * i)); } }
static inline void wr64(uint8_t *b, uint32_t o, uint64_t v) { for (uint32_t i = 0; i < 8; i++) { b[o + i] = (uint8_t)(v >> (8 * i)); } }
static inline uint32_t rd32(const uint8_t *b, uint32_t o) { return (uint32_t)b[o] | ((uint32_t)b[o + 1] << 8) | ((uint32_t)b[o + 2] << 16) | ((uint32_t)b[o + 3] << 24); }
static inline uint64_t rd64(const uint8_t *b, uint32_t o) { return (uint64_t)rd32(b, o) | ((uint64_t)rd32(b, o + 4) << 32); }
static void bcopy(uint8_t *d, const uint8_t *s, uint64_t n) { for (uint64_t i = 0; i < n; i++) { d[i] = s[i]; } }
static void zero_run(uint64_t pa, uint64_t bytes) {
    uint64_t *p = (uint64_t *)phys_to_virt(pa);
    for (uint64_t i = 0; i < bytes / 8u; i++) { p[i] = 0; }
}
static inline uint64_t vx_rdtsc(void) { uint32_t lo, hi; __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi)); return ((uint64_t)hi << 32) | lo; }
static inline void vx_wrmsr(uint32_t msr, uint64_t v) { __asm__ volatile("wrmsr" : : "c"(msr), "a"((uint32_t)v), "d"((uint32_t)(v >> 32))); }

/* ── BOX-SET: the declared set, printed once ─────────────────────────────────────────────────────── */
static void set_line(const char *cls, uint32_t kind, const char *space) {
    serial_puts("BOX-SET: class="); serial_puts(cls);
    serial_puts(" kind="); serial_puts(kd_name[kind]);
    serial_puts(" space="); serial_puts(space);
}
/* sh1_p5k BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE KEY PORT (AWIG-SH1 P5K; the keys' road, part C). A guest declared standing (g_guest_standing, part B) has ONE more port, 0x0B00, held at run time and in no row of the static tables: the boxed Linux's init writes each
 * key event to it as one 32-bit OUT, and the box hands the four bytes to the slot's input (serve.c). The class is named KEY (BOX-CLASS adds -OUT to its name) and is a device. Its count and the exit number of its first
 * exit are two words of serve.c (sh1_p5k_cls), never members of struct lnx and never a vmx.o static: lnx_note's two arrays hold the table's 14 classes and a class held at run time would be a fifteenth. The key branch
 * keeps its own count, takes its own full row on its first exit with the value field ZERO (a key is never in the trail) and adds to box.served itself, so the sum rule (full rows plus counted repeats equal BOX-END
 * exits) holds. For a guest not declared standing the port is in no row and is refused as today. */
#define SH1_P5K_KEY_PORT 0x0B00u
uint32_t sh1_p5k_hand(uint32_t ev);          /* serve.c: gives the four bytes to the slot's key buffer; 1 when put, 0 when dropped (and counted) */
uint64_t *sh1_p5k_cls(void);                 /* serve.c: [0] the class's repeats counted, [1] the exit number of its first exit (0 until it has one) */
static int box_p5k_key(struct lnx *L, uint64_t rax);   /* below, after on_io_lnx: the key branch */

static void box_p5k_set_line(void) {
    set_line("KEY", KD_DEVICE, "port");
    serial_puts(" range="); put_hex_pair(SH1_P5K_KEY_PORT, SH1_P5K_KEY_PORT);
    serial_puts(" what=the key port of a standing guest: one 32-bit write for each key event of the boxed Linux's keyboard, handed to the program's standard input; never printed, never kept in the trail, counted\n");
}
static void box_p5k_class_print(void) {
    const uint64_t *cl = sh1_p5k_cls();
    if (cl[1] == 0) { return; }
    serial_puts("BOX-CLASS: KEY-OUT kind="); serial_puts(kd_name[KD_DEVICE]);
    serial_puts(" exits="); put_dec64(cl[0]);
    serial_puts(" first="); put_dec64(cl[1]);
    serial_puts("\n");
}
/* sh1_p5k END */

static void set_print(void) {
    serial_puts("BOX-SET: begin (the kernel's declared set; an exit it does not name ends the guest by name)\n");
    set_line("CPUID", cl_kind[CL_CPUID], "cpuid");
    serial_puts(" range=any what=the host's answer to every leaf, hypervisor leaves 0x40000000-0x7FFFFFFF and leaf 0xA all zero\n");
    for (uint32_t i = 0; i < BOX_NCMASK; i++) {
        set_line("CPUID", cl_kind[CL_CPUID], "cpuid");
        serial_puts(" range="); put_hex(box_cmasks[i].leaf);
        serial_puts(" what="); serial_puts(box_cmasks[i].what); serial_puts("\n");
    }
    for (uint32_t i = 0; i < BOX_NMSR; i++) {
        static const char *const how[5] = { "not-named", "vmcs", "host", "zero", "shadow" };   /* C9-P3m4c: the fifth direction */
        set_line("MSR", cl_kind[CL_MSR], "msr");
        serial_puts(" range="); put_hex(box_msrs[i].msr);
        serial_puts(" what=read:"); serial_puts(how[box_msrs[i].rd]);
        serial_puts(" write:"); serial_puts(box_msrs[i].wr == H_ZERO ? "dropped" : how[box_msrs[i].wr]); serial_puts("\n");
    }
    set_line("CR0", cl_kind[CL_CR0], "cr");
    serial_puts(" range=cr0 what=the guest's write that turns paging on: the box updates the guest CR0, the shadow, EFER.LMA and the long-mode entry control\n");
    for (uint32_t i = 0; i < sizeof(box_ports) / sizeof(box_ports[0]); i++) {
        set_line(cl_name[box_ports[i].cls], cl_kind[box_ports[i].cls], "port");
        serial_puts(" range="); put_hex_pair(box_ports[i].lo, box_ports[i].hi);
        serial_puts(" what="); serial_puts(box_ports[i].what); serial_puts("\n");
    }
    if (g_guest_standing) { box_p5k_set_line(); }   /* sh1_p5k */
    set_line("LAPIC", cl_kind[CL_LAPIC], "mem");
    serial_puts(" range="); put_hex_pair(LNX_LAPIC_GPA, LNX_LAPIC_GPA + 0xFFFull);
    serial_puts(" what=one page: a read answers all-ones, a write lands in a sink; no APIC behind it, nothing is delivered\n");
    set_line("TICK", cl_kind[CL_TICK], "box");
    serial_puts(" range=vmx-preemption-timer what=the box's own timer, set to the 8254's next edge or the heartbeat; the stop rule reads it; not a guest ask\n");
    set_line("IRQ0", cl_kind[CL_IRQ], "box");
    serial_puts(" range=vector what=the 8254 channel 0's edge raises line 0, and the UART's transmit interrupt raises line 4, of the virtual 8259; each is delivered as an external interrupt at VM entry only when the guest can take it (IF set, no STI or MOV SS shadow); the exit that delivers one is this class; a HLT with interrupts off is not served (it ends the guest)\n");
    set_line("IDLE", cl_kind[CL_IDLE], "box");
    serial_puts(" range=hlt what=a HLT with interrupts ON waits, on the guest's virtual clock, for the 8254's next edge (the only wake source), then the guest is stepped past it and the interrupt is delivered; the wait is the guest's own time and is not charged to the ledger; a timer that is not loaded or whose line is masked ends the guest by name; a HLT with interrupts off is the guest's own halt and ends it\n");
    serial_puts("BOX-SET: end (every other port is REFUSED with a row; every other guest-physical address ends the guest)\n");
}

/* ── the rows: a refused exit and the first of each class are full rows; repeats are counted ───────── */
static void lnx_note(uint32_t cls, uint32_t dir, uint32_t reason, uint64_t addr, uint32_t size, uint64_t val, uint32_t verdict) {
    struct lnx *L = LNX();
    uint32_t slot = cls * 2u + (dir == 1u ? 1u : 0u);
    if (L->first[slot] == 0) {
        L->first[slot] = L->nexit;
        row_add(reason, addr, dir, size, val, verdict);
    } else {
        L->cnt[slot]++;
        if (verdict == V_SERVED || verdict == V_INJECT) { box.served++; }
        if (verdict == V_REFUSED) { box.refused++; }
    }
}

/* ── the 16550 stand-in on 0x3F8..0x3FF: a few registers and a transmit that always completes ─────── */
static int has_str(const char *h, const char *n) {
    for (; *h; h++) {
        const char *a = h, *b = n;
        while (*a && *b && *a == *b) { a++; b++; }
        if (*b == 0) { return 1; }
    }
    return 0;
}
static int tag_is(const char *l, const char *t) {                          /* the line buffer's first six bytes are the tag */
    for (uint32_t i = 0; i < 6u; i++) { if (l[i] != t[i]) { return 0; } }
    return 1;
}
static void lnx_stamp_at(struct lnx *L, uint32_t idx, uint64_t since) {
    uint32_t bit = 1u << (idx - 1u);
    if (L->stamped & bit) { return; }
    L->stamped = (uint8_t)(L->stamped | bit);
    uint64_t t = vx_rdtsc();
    uint64_t led = L->ledger + (L->t_b != 0 ? (t - L->t_b) + L->rhw : 0);
    const char *clk = "host-tsc";
#ifdef PLANT_BOX_GUEST_STAMPED_ROW
    t -= led; clk = "guest";                     /* PLANT: the stamp is read off the guest's clock */
#endif
    serial_puts("BOX-STAMP: line="); put_dec64(idx); serial_puts(" tsc="); put_dec64(t);
    serial_puts(" ledger="); put_dec64(led); serial_puts(" exits="); put_dec64(L->nexit);
    if (since != 0) { serial_puts(" since="); put_dec64(since); }      /* the exits from the tag's last byte to this stamp: 1 = no exit between them but the stamp's own */
    serial_puts(" clock="); serial_puts(clk); serial_puts("\n");
}
static void lnx_stamp(struct lnx *L, const char *line) {                 /* at a newline: the kernel's two named lines */
    uint32_t idx = has_str(line, "Linux version") ? 1u : has_str(line, "Run /init as init process") ? 2u : 0u;
    if (idx != 0) { lnx_stamp_at(L, idx, 0); }
}
static void uart_putc(struct lnx *L, uint8_t c) {
    L->uart_bytes++;
    if (c == '\r') { return; }
    if (L->ll == 5u) { L->tag_exit = L->nexit; }                           /* this byte completes a six-byte tag: remember the exit */
    if (L->ll == 6u && c != '\n') {                                        /* the first byte after a six-byte tag */
        uint64_t since = L->nexit - L->tag_exit;
        if (tag_is(L->line, "TSC1: ")) { lnx_stamp_at(L, 3u, since); }
        else if (tag_is(L->line, "TSC2: ")) { lnx_stamp_at(L, 4u, since); }
    }
    if (c == '\n' || L->ll >= sizeof(L->line) - 1u) {
        L->line[L->ll] = 0; L->ll = 0; L->gcon_lines++;
        lnx_stamp(L, L->line);
        serial_puts("GCON: "); serial_puts(L->line); serial_puts("\n");
        if (c == '\n') { return; }
    }
    L->line[L->ll++] = (char)c;
}
/* the transmit-holding-empty interrupt asks for line 4 of the virtual 8259 (the init's line needs it: the console is a tty over this UART) */
static inline void uart_raise(struct lnx *L) {
#ifndef PLANT_BOX_NO_UART_IRQ
    L->pic[0].irr |= 0x10u;                      /* an edge on line 4; delivered by the same gate as line 0 */
#else
    (void)L;                                     /* PLANT: the line is never raised, the transmit interrupt never comes */
#endif
}
static uint32_t uart_io(struct lnx *L, uint32_t port, int in, uint32_t val) {
    uint32_t r = port - 0x3F8u;
    int dlab = (L->lcr >> 7) & 1;
    if (!in) {
        switch (r) {
        case 0: if (dlab) { L->dll = (uint8_t)val; } else { uart_putc(L, (uint8_t)val); if (L->ier & 2u) { L->thri = 1; uart_raise(L); } } break;
        case 1: if (dlab) { L->dlm = (uint8_t)val; } else { L->ier = (uint8_t)(val & 0x0Fu); if (L->ier & 2u) { L->thri = 1; uart_raise(L); } } break;
        case 2: L->fcr = (uint8_t)val; break;
        case 3: L->lcr = (uint8_t)val; break;
        case 4: L->mcr = (uint8_t)(val & 0x1Fu); break;
        case 7: L->scr = (uint8_t)val; break;
        default: break;
        }
        return 0;
    }
    switch (r) {
    case 0: return dlab ? L->dll : 0u;
    case 1: return dlab ? L->dlm : L->ier;
    case 2: { uint32_t iir = (L->fcr & 1u) ? 0xC0u : 0u;
              if ((L->ier & 2u) && L->thri) { L->thri = 0; iir |= 0x02u; } else { iir |= 0x01u; }
              return iir; }
    case 3: return L->lcr;
    case 4: return L->mcr;
    case 5: return 0x60u;                                    /* transmit holding empty, transmitter empty, no data */
    case 6: if (L->mcr & 0x10u) { return ((L->mcr & 1u) << 5) | ((L->mcr & 2u) << 3) | ((L->mcr & 4u) << 4) | ((L->mcr & 8u) << 4); }
            return 0xB0u;
    case 7: return L->scr;
    default: return 0xFFu;
    }
}

/* ═══════════════════════════════════════════════════════════════════════════════════════════════════
 * THE TIMER AND THE INTERRUPT PATH (C9 P3f; archi :6377, countersigned :6425).
 *
 * The kernel itself itemised this: a hundred thousand polls of the 8254's ports and its 8259 probe (C9 P3d Q1). The box
 * presents a virtual 8254 interval timer and a virtual 8259 interrupt-controller pair through the ports it already
 * traps. Nothing here touches the host's own PIT, PIC or clock registers: the guest's writes land in this state, never
 * on the port. The host's PIT is only READ by the body's own tick counter, to measure the TSC once at the box's entry.
 *
 * THE GUEST'S TIME IS VIRTUAL TIME, A MEASURED QUANTITY (F2; archi :6454; the law of C9 v0.16, :6116, is not broken: it strikes
 * INVENTED figures, and no figure here is invented). The guest's clock is the host TSC LESS THE TIME THE BOX HELD THE GUEST
 * STOPPED, made by VMX TSC offsetting: one control, and one VMCS field written at every entry. The box keeps ONE ledger of the
 * stopped time, and the ledger is made of two measured things only: the time the box's own handler took between an exit and
 * the next entry, and the fastest hardware round trip (exit plus entry) the box has seen so far. Neither is typed. The virtual
 * counter counts that clock scaled by the MEASURED TSC rate (L->tsc_hz, measured at entry against the host PIT tick the body's
 * own clock_selfcheck leaves running); PIT_CLOCK_HZ is the 8254's own input clock, the device's definition, and appears only in
 * pit_ticks() and pit_to_tsc(), each dividing by the measured rate. The factor of the guest's clock against the host's is not
 * stored anywhere: it is REPORTED from outside (a stamp of the host TSC at two named console lines, BOX-STAMP, and the ledger
 * at each, BOX-VT). NO ROW AND NO RECORD OF THE BOX CARRIES A GUEST-SIDE TIME: every stamp is the host TSC.
 * PLANT_BOX_STATED_TIME replaces the ledger by a rate written into the box (the guest's clock then runs at BOX_STATED_STOP_CYCLES
 * of the host's): the clock the estate refuses. PLANT_BOX_GUEST_STAMPED_ROW stamps from the guest's clock instead of the host's.
 *
 * THE DELIVERY. Channel 0's edge raises line 0 of the virtual master 8259 (an edge-triggered request; edges that come
 * while one is pending merge, as on the part). A request that is unmasked and not behind one in service becomes an
 * external interrupt at VM ENTRY, and ONLY when the guest can take it: RFLAGS.IF set, no blocking by STI or MOV SS, the
 * activity state active, no event half-delivered. Otherwise the box asks the machine for an interrupt-window exit and
 * delivers at that exit. An exit that delivers an interrupt IS the IRQ0 class (its count is that class's count), so no
 * exit and no delivery is unrecorded: the full rows plus the counted repeats still sum to BOX-END exits.
 * PLANT_BOX_NO_TIMER_TICK suppresses the edge (the PIT and the PIC are still served): the retired spin returns.
 * PLANT_BOX_INJECT_ALWAYS delivers without asking whether the guest can take it.
 * ═══════════════════════════════════════════════════════════════════════════════════════════════════ */
#define PIT_CLOCK_HZ       1193182u   /* the 8254's own input clock (the device's definition); scaled to the guest ONLY by the measured TSC rate */
#define BOX_REF_HZ         1000u      /* the host PIT rate clock_selfcheck leaves running (pit_init(1000)): the body's own clock the TSC is measured against */
#define BOX_REF_TICKS      200u       /* the span of that measurement: 200 host ticks */

/* ── the 8259 pair ──────────────────────────────────────────────────────────────────────────────── */
static uint32_t pic_io(struct vpic *p, uint32_t a0, int in, uint32_t val) {
    if (in) { return a0 ? p->imr : (p->rsel ? p->isr : p->irr); }
    if (a0 == 0) {
        if (val & 0x10u) {                                   /* ICW1: reset the part, expect ICW2 (and ICW3, ICW4) */
            p->imr = 0; p->irr = 0; p->isr = 0; p->ic4 = (uint8_t)(val & 1u); p->single = (uint8_t)((val >> 1) & 1u);
            p->step = 2; p->rsel = 0; p->aeoi = 0;
            return 0;
        }
        if (val & 0x08u) { if (val & 2u) { p->rsel = (uint8_t)(val & 1u); } return 0; }       /* OCW3: which register a read returns */
        uint32_t cmd = (val >> 5) & 7u;                                                          /* OCW2: the end-of-interrupt forms */
        if (cmd == 1u || cmd == 5u) { for (uint32_t i = 0; i < 8u; i++) { if (p->isr & (1u << i)) { p->isr &= (uint8_t)~(1u << i); break; } } }
        else if (cmd == 3u || cmd == 7u) { p->isr &= (uint8_t)~(1u << (val & 7u)); }
        return 0;
    }
    if (p->step == 2) { p->base = (uint8_t)(val & 0xF8u); p->step = p->single ? (p->ic4 ? 4 : 0) : 3; return 0; }   /* ICW2: the vector base */
    if (p->step == 3) { p->step = p->ic4 ? 4 : 0; return 0; }                                                       /* ICW3: the cascade wiring */
    if (p->step == 4) { p->aeoi = (uint8_t)((val >> 1) & 1u); p->step = 0; return 0; }                              /* ICW4 */
    p->imr = (uint8_t)val;                                                                                          /* OCW1: the mask */
    return 0;
}

/* the master's highest-priority request that is unmasked and not behind a line in service: its vector, or -1 */
/* THE GUEST'S CLOCK: the host TSC less the offset in use (the ledger of the time the box held the guest stopped) */
static inline uint64_t vnow(const struct lnx *L) { return vx_rdtsc() - L->used; }
/* C9-IP6b BEGIN: THE CASCADE. The slave's request reaches the master on master line 2 (the wiring ICW3 declares): a slave line that is unmasked and not behind a
 * line of its own in service is a request on master line 2, which the master delivers (if line 2 is unmasked and nothing of equal or higher priority is in
 * service) as the SLAVE's vector. pic_req names the request the pair would deliver now: the controller (0 master, 1 slave) and its line. */
/* DVX-PURE:BEGIN — pure integer functions over struct vpic and struct dvx: the host test compiles THIS span with the host's compiler and drives it. */
static int pic_req(const struct lnx *L, uint32_t *pic, uint32_t *line) {
    const struct vpic *m = &L->pic[0];
    const struct vpic *s = &L->pic[1];
    uint8_t req = (uint8_t)(m->irr & ~m->imr);
    uint8_t sreq = s->base ? (uint8_t)(s->irr & ~s->imr) : 0u;               /* a slave the guest has not initialised (no vector base) has no vectors to deliver */
    int sl = -1;
    for (uint32_t j = 0; j < 8u; j++) {
        if (s->isr & (1u << j)) { break; }
        if (sreq & (1u << j)) { sl = (int)j; break; }
    }
    if (sl >= 0 && !(m->imr & 4u)) { req |= 4u; }
    for (uint32_t i = 0; i < 8u; i++) {
        if (m->isr & (1u << i)) { return 0; }
        if (req & (1u << i)) {
            if (i == 2u && sl >= 0) { *pic = 1u; *line = (uint32_t)sl; }
            else { *pic = 0u; *line = i; }
            return 1;
        }
    }
    return 0;
}
/* the acknowledge: the request leaves the controller's request register and goes in service (a slave line in service puts the master's cascade line in service too) */
static void pic_ack(struct lnx *L, uint32_t pi, uint32_t line) {
    struct vpic *pc = &L->pic[pi];
    pc->irr &= (uint8_t)~(1u << line);
    if (!pc->aeoi) { pc->isr |= (uint8_t)(1u << line); if (pi) { L->pic[0].isr |= 4u; } }
}
static void dvx_raise(struct lnx *L) {
    L->dv.raised++;
    L->pic[1].irr |= (uint8_t)(1u << (L->dv.line - 8u));
}
/* the host's line is re-opened once the guest is done with it */
static void dvx_rearm(struct lnx *L) {
    struct dvx *d = &L->dv;
    uint8_t bit = (uint8_t)(1u << (d->line - 8u));
    const struct vpic *s = &L->pic[1];
    if (d->held && !(s->irr & bit) && !(s->isr & bit) && !(s->imr & bit)) { hostirq_unmask(); d->held = 0; d->unmasks++; }
}
/* the guest wrote the 8259 pair: count its end-of-interrupt for the controller's line (the slave's, then the master's cascade), and re-arm */
static void dvx_pic_wrote(struct lnx *L, uint8_t m_isr0, uint8_t s_isr0) {
    struct dvx *d = &L->dv;
    if (!d->wired) { return; }
    uint8_t bit = (uint8_t)(1u << (d->line - 8u));
    if ((s_isr0 & bit) && !(L->pic[1].isr & bit)) { d->eoi_s = 1; }
    if (d->eoi_s && (m_isr0 & 4u) && !(L->pic[0].isr & 4u)) { d->eoi_s = 0; d->handled++; }
    dvx_rearm(L);
}
/* DVX-PURE:END */
/* C9-IP6b END */
/* the pair's highest-priority request that is unmasked and not behind a line in service: its vector, or -1 */
static int pic_pick(const struct lnx *L) {
    uint32_t pi, line;
    if (!pic_req(L, &pi, &line)) { return -1; }
    return (int)(L->pic[pi].base + line);
}

/* ── the 8254: the host TSC, scaled by the measured rate, is the only clock ─────────────────────────── */
static uint64_t pit_ticks(const struct lnx *L, uint64_t tsc) {
    uint64_t hz = L->tsc_hz;
    return (tsc / hz) * PIT_CLOCK_HZ + ((tsc % hz) * PIT_CLOCK_HZ) / hz;
}
static __attribute__((unused)) uint64_t pit_to_tsc(const struct lnx *L, uint64_t ticks) {   /* unused only in the PLANT_BOX_NO_TIMER_TICK build */
    return (ticks / PIT_CLOCK_HZ) * L->tsc_hz + ((ticks % PIT_CLOCK_HZ) * L->tsc_hz) / PIT_CLOCK_HZ;
}
/* The guest's clock is read at two points of one exit: in the handler (before the exit's stopped time is taken off) and when the box arms the next entry (after). The second can be the smaller by that stopped time, so a span is never negative. */
#ifndef PLANT_BOX_SPAN_UNGUARDED
static inline uint64_t tspan(uint64_t now, uint64_t since) {
    if (now >= since) { return now - since; }
    LNX()->nclamp++;
    return 0;
}
#else
static inline uint64_t tspan(uint64_t now, uint64_t since) { return now - since; }
#endif
static uint64_t ch_elapsed(const struct vch *c, uint64_t now) { return c->acc + (c->gate ? tspan(now, c->t0) : 0); }
static uint32_t ch_count(const struct lnx *L, const struct vch *c, uint64_t now) {
    if (!c->loaded) { return 0; }
    uint64_t t = pit_ticks(L, ch_elapsed(c, now));
    uint32_t r = c->reload, v;
    if (c->mode == 2u)      { v = r - (uint32_t)(t % r); }
    else if (c->mode == 3u) { v = r - (uint32_t)((t % r) & ~1ull); }
    else                    { v = r - (uint32_t)t; }
    return v & 0xFFFFu;
}
static int ch_out(const struct lnx *L, const struct vch *c, uint64_t now) {
    if (!c->loaded) { return 0; }
    uint64_t t = pit_ticks(L, ch_elapsed(c, now));
    uint32_t r = c->reload;
    switch (c->mode) {
    case 0:  return t >= r;
    case 2:  return (t % r) != (uint64_t)(r - 1u);
    case 3:  return (t % r) < (uint64_t)((r + 1u) / 2u);
    case 4:  return t != r;
    default: return 1;
    }
}
static void ch_load(struct vch *c, uint32_t r, uint64_t now) {
    c->reload = r ? r : 65536u; c->loaded = 1; c->acc = 0; c->t0 = now; c->k = 0; c->fired = 0;
}
static void ch2_gate(struct lnx *L, uint32_t g, uint64_t now) {
    struct vch *c = &L->ch[2];
    if (g == c->gate) { return; }
    if (c->gate) { c->acc += tspan(now, c->t0); } else { c->t0 = now; }
    c->gate = (uint8_t)g;
    if (g && (c->mode == 2u || c->mode == 3u)) { c->acc = 0; c->t0 = now; c->k = 0; }       /* a rising gate restarts a periodic mode */
}
static void pit_write(struct lnx *L, uint32_t port, uint32_t val, uint64_t now) {
    if (port == 0x43u) {
        uint32_t sc = (val >> 6) & 3u;
        if (sc == 3u) {                                          /* read-back: latch the count of every channel selected (the status half is not served) */
            for (uint32_t i = 0; i < 3u; i++) {
                struct vch *c = &L->ch[i];
                if ((val & (2u << i)) && !(val & 0x20u) && !c->latched) { c->latch = (uint16_t)ch_count(L, c, now); c->latched = 1; c->rflip = 0; }
            }
            return;
        }
        struct vch *c = &L->ch[sc];
        uint32_t rw = (val >> 4) & 3u;
        if (rw == 0u) { if (!c->latched) { c->latch = (uint16_t)ch_count(L, c, now); c->latched = 1; c->rflip = 0; } return; }   /* the counter-latch command */
        uint32_t m = (val >> 1) & 7u;
        if (m >= 6u) { m -= 4u; }                                /* modes 6 and 7 are 2 and 3 */
        c->mode = (uint8_t)m; c->rw = (uint8_t)rw; c->wflip = 0; c->rflip = 0; c->loaded = 0; c->fired = 0; c->latched = 0;
        return;
    }
    struct vch *c = &L->ch[port - 0x40u];
    if (c->rw == 1u)      { ch_load(c, val & 0xFFu, now); }
    else if (c->rw == 2u) { ch_load(c, (val & 0xFFu) << 8, now); }
    else if (c->rw == 3u) {
        if (!c->wflip) { c->lo = (uint8_t)val; c->wflip = 1; }
        else { ch_load(c, ((val & 0xFFu) << 8) | c->lo, now); c->wflip = 0; }
    }
}
static uint32_t pit_read(struct lnx *L, uint32_t port, uint64_t now) {
    if (port == 0x43u) { return 0xFFu; }                         /* the control register is write-only: the native bus answer */
    struct vch *c = &L->ch[port - 0x40u];
    uint32_t v = c->latched ? c->latch : ch_count(L, c, now), out;
    if (c->rw == 2u)       { out = (v >> 8) & 0xFFu; c->latched = 0; }
    else if (c->rw == 1u)  { out = v & 0xFFu; c->latched = 0; }
    else if (!c->rflip)    { out = v & 0xFFu; c->rflip = 1; }
    else                   { out = (v >> 8) & 0xFFu; c->rflip = 0; c->latched = 0; }
    return out;
}
static uint32_t p61_read(struct lnx *L, uint64_t now) {
    uint32_t refresh = (uint32_t)((pit_ticks(L, tspan(now, L->t_org)) / 18u) & 1u);               /* the refresh request toggles about every 15 us */
    return (L->ch[2].gate ? 1u : 0u) | ((uint32_t)L->p61 & 2u) | (refresh << 4) | ((uint32_t)ch_out(L, &L->ch[2], now) << 5);
}
static void p61_write(struct lnx *L, uint32_t val, uint64_t now) {
    L->p61 = (uint8_t)(val & 2u);
    ch2_gate(L, val & 1u, now);
}

/* channel 0's edges: a mode 2 or 3 edge each period, a mode 0 or 4 edge once at the terminal count; each raises line 0 */
static void ch0_poll(struct lnx *L, uint64_t now) {
    struct vch *c = &L->ch[0];
    if (!c->loaded) { return; }
    uint64_t t = pit_ticks(L, ch_elapsed(c, now));
    uint32_t r = c->reload;
    int edge = 0;
    if (c->mode == 2u || c->mode == 3u) { uint64_t k = t / r; if (k > c->k) { c->k = k; edge = 1; } }
    else if (!c->fired && t >= r)       { c->fired = 1; edge = 1; }
#ifdef PLANT_BOX_NO_TIMER_TICK
    edge = 0;                                                   /* PLANT: the delivery is suppressed; the PIT and the PIC are still served */
#endif
    if (edge) { L->pic[0].irr |= 1u; L->nraise++; }
}
/* the TSC of channel 0's next edge, or 0 when none is armed */
static uint64_t ch0_next(const struct lnx *L, uint64_t now) {
    const struct vch *c = &L->ch[0];
#ifdef PLANT_BOX_NO_TIMER_TICK
    (void)now; (void)c;
    return 0;
#else
    if (!c->loaded) { return 0; }
    uint64_t due;
    if (c->mode == 2u || c->mode == 3u) { due = (c->k + 1u) * (uint64_t)c->reload; }
    else if (!c->fired)                 { due = c->reload; }
    else                                { return 0; }
    uint64_t at = c->t0 + pit_to_tsc(L, due) + 1u;
    return at > now ? at : now + 1u;
#endif
}

/* C9-P3m4e BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE GUEST IS SHOWN A LINE FOR EVERY MESSAGE THE HOST RECEIVES (C9-P3m4e; the fourth and last unit of the C9-P3m4 family; archi :7475 point 1; the proposal the C9-P3m4a spike measured: 86 host vectors = 86 raises = 85 or 86 injected = handled).
 * PART ONE: the unit's state and the declarations of the four hooks that stand in code earlier than their bodies (the delivery, the injection, the guest's 8259 write). Part two (the choice of the one virtual line, the admission of a switched
 * second function, the guest-facing header byte, the counts and the lab flags) stands after the device block of the switch-over unit.
 * THE STATE is one struct in box_run's frame (the .bss is at its guard, STATIC_STATE_MAX 512) reached by one pointer, g_p3m4e_st, which is 0 until the box is about to enter the guest and 0 again after the end report: in every boot where no function
 * is switched to messages, every hook below returns at its first line and the box is as it was. The unit writes NO device register: it reads one header byte of the real configuration space (a load) and changes the box's own state and the guest's SHADOW header. */
struct p3m4e_vl {
    uint8_t  armed, line, nsw, all, eoi_s, held, pad0, pad1;   /* the service is on; the ONE virtual slave line (8 to 15) every switched function carries; switched functions; every presented function is switched; the slave's end-of-interrupt is seen and the master's awaited; a vector is held (the fold plant) */
    uint8_t  sw[2], real[2], shown[2], was_wired, pad2;        /* per function: switched; the header byte as the real device gave it; the byte the guest is shown; the legacy decision before this unit */
    const char *d1why;                                         /* C9-P3m4d1: the legacy decision's reason as it stood before the decision overwrote it; given back by the reconcile */
    uint32_t base, seen, vectors, raised, merged, injected, handled, withheld, held_exit;   /* the host's vector count at the guest's entry and the last one counted; vectors counted; raises; raises onto a pending one; injections of the line; end-of-interrupt pairs; vectors a plant did not show */
};
static struct p3m4e_vl *g_p3m4e_st;                            /* box_run's frame from the guest's entry to the end report; 0 otherwise */
static void p3m4e_collect(struct lnx *L);
static void p3m4e_injected(uint32_t pi, uint32_t line);
static void p3m4e_pic_wrote(struct lnx *L, uint8_t m_isr0, uint8_t s_isr0);
/* C9-P3m4e END */

/* ── delivery ───────────────────────────────────────────────────────────────────────────────────── */
static int lnx_can_take(void) {
    if ((vx_vmread(F_GUEST_RFLAGS) & 0x200ull) == 0) { return 0; }              /* interrupts off */
    if (vx_vmread(F_GUEST_INTRBLK) & 3ull) { return 0; }                       /* blocked by STI or MOV SS */
    if (vx_vmread(F_GUEST_ACTIVITY) != 0) { return 0; }                        /* not active */
    if (vx_vmread(F_IDT_VECTORING) & 0x80000000ull) { return 0; }              /* an event half delivered */
    return 1;
}
static void lnx_inject(struct lnx *L, uint32_t reason) {
    uint32_t pi = 0, line = 0;
    (void)pic_req(L, &pi, &line);                                               /* C9-IP6b: the controller the request is on, master or slave */
    int vec = (int)(L->pic[pi].base + line);
    pic_ack(L, pi, line);
    if (pi && L->dv.wired && line == (uint32_t)L->dv.line - 8u) { L->dv.injected++; }
    p3m4e_injected(pi, line);                                                   /* C9-P3m4e */
    if (!lnx_can_take()) { L->nbad++; }                                         /* the independent re-read: zero unless the gate was removed */
    (void)vx_vmwrite(F_ENTRY_INTR, (uint64_t)(uint32_t)vec | (1ull << 31));    /* type 0: an external interrupt */
    L->injected = 1;
    L->nirq++;
    uint32_t slot = CL_IRQ * 2u + (pi == 0u && line == 0u ? 0u : 1u);   /* slot 0: the timer's line; slot 1: every other line (the UART's line 4; the controller's line when wired, C9-IP6b) */
    if (L->first[slot] == 0) { L->first[slot] = L->nexit; row_add(reason, (uint64_t)(uint32_t)vec, 2u, 0, L->nirq, V_INJECT); }
    else { L->cnt[slot]++; box.served++; }
}
/* An exit of the box's own timer or window: deliver if a request is deliverable AND the guest can take it. Returns 1 if it did. */
static int lnx_deliver(struct lnx *L, uint32_t reason) {
    p3m4e_collect(L);                                                           /* C9-P3m4e */
    ch0_poll(L, vnow(L));
    if (pic_pick(L) < 0) { return 0; }
#ifndef PLANT_BOX_INJECT_ALWAYS
    if (!lnx_can_take()) { return 0; }
#endif
    lnx_inject(L, reason);
    return 1;
}
/* Before every entry: no injection unless this exit injected; the window is asked while a request waits; the timer is set to the next edge. */
static void lnx_ledger(struct lnx *L) {
    uint64_t nw = vx_rdtsc();
    if (L->t_b != 0) {                           /* the guest was stopped from its exit to now (the box's handler time) and across the exit and the entry (the fastest round trip seen) */
        L->ledger += (nw - L->t_b) + L->rhw;
        L->plant_used += L->rhw;
        L->t_b = 0;
    }
#ifdef PLANT_BOX_STATED_TIME
    L->used = L->ledger + (L->ledger >> 4);      /* PLANT: the offset is a sixteenth larger than the ledger, so the guest's clock runs slow and stays monotone */
#else
    L->used = L->ledger;
#endif
    (void)vx_vmwrite(F_TSC_OFFSET, 0ull - L->used);
}
static void lnx_arm(struct lnx *L) {
    lnx_ledger(L);
    uint64_t now = vnow(L);
    ch0_poll(L, now);
    if (!L->injected && L->inj_prev) { (void)vx_vmwrite(F_ENTRY_INTR, 0); }      /* the field is cleared only after an entry that used it */
    L->inj_prev = L->injected;
    L->injected = 0;
    uint8_t want = (pic_pick(L) >= 0) ? 1u : 0u;
    if (want != L->win) {
        L->win = want;
        (void)vx_vmwrite(F_PROC_CTLS, want ? L->proc_win : L->proc_base);
        if (want) { L->nwin++; }
    }
    uint64_t v = BOX_HEARTBEAT;
    uint64_t nxt = ch0_next(L, now);
    if (nxt != 0) {
        uint64_t d = (nxt > now) ? ((nxt - now) >> L->pt_shift) : 1u;
        if (d < 1u) { d = 1u; }
        if (d < v) { v = d; }
    }
    (void)vx_vmwrite(F_PREEMPT_TIMER, v);
}

/* the box emulated the instruction: step past it, and the interruptibility state it shadowed (STI, MOV SS) ends with it */
static inline void lnx_skip(void) {
    (void)vx_vmwrite(F_GUEST_RIP, vx_vmread(F_GUEST_RIP) + vx_vmread(F_EXIT_ILEN));
    (void)vx_vmwrite(F_GUEST_INTRBLK, vx_vmread(F_GUEST_INTRBLK) & ~3ull);
}

/* C9-IP6b BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════
 * THE CONTROLLER'S INTERRUPT LINE REACHES THE GUEST, LEVEL-TRIGGERED, WITH THE CASCADE WIRED (C9-IP6b; module 1 of the C9-IP6 rating; archi :6963, mtr :6964).
 * With a controller presented (C9-P3k) whose REAL interrupt-line byte names a slave line (8 to 15) that the chipset's trigger register holds LEVEL, the
 * host's cascade and that one line are opened for the guest's run (idt.c hostirq_open). The line is taken like this:
 *   - the host's line asserts: the machine exits the guest (an external-interrupt exit, reason 1, which the pin controls have always asked for);
 *   - dvx_extint lets the host take it (idt.c counts it and HOLDS the line masked at the host's slave: the device keeps asserting until the guest has
 *     cleared its cause, so an open level line would storm), raises the virtual slave's line, and delivers it when the guest can take it;
 *   - the guest's end-of-interrupt pair (the slave's, then the master's cascade) is counted as HANDLED; the host's line is re-opened once the guest is done
 *     with it (nothing pending or in service on the virtual line and the line unmasked: a stock kernel masks it first, acknowledges, runs its handler, then
 *     unmasks), so a cause the guest did not clear interrupts again, as a level line does.
 * The report line is `BOX-IRQ-DEV: line=<n> host-received=<n> injected=<n> handled=<n>`. With no controller presented nothing here runs or prints.
 * LIMITS, named: the lab's routing only (the controller's interrupt-line byte names a slave line; an IO-APIC, message-signalled delivery and the laptop's
 * chipset are not built, C9-IP6b F4); one line; a master line (3 to 7) is not wired. The IRQ0-L4 class counts EVERY injected line but the timer's (the
 * classes are another unit's table), so the device's injections are in BOX-IRQ-DEV as well.
 * ═══════════════════════════════════════════════════════════════════════════════════════════════════════════ */
/* between exits, in the box: let a pending host interrupt of the line run (a halted guest is waiting for it) */
static void dvx_poll(struct lnx *L) {
    struct dvx *d = &L->dv;
    if (!d->wired || d->held) { return; }
    hostirq_poll();
    if (hostirq_take()) { d->held = 1; dvx_raise(L); }
}
/* an external-interrupt exit: the host's line asserted while the guest ran */
static int dvx_extint(struct lnx *L) {
    struct dvx *d = &L->dv;
    d->extint++;
    hostirq_poll();                                              /* the host takes its interrupt here (idt.c counts it, holds the line, flags it) */
    if (hostirq_take()) { d->held = 1; dvx_raise(L); } else { d->noflag++; }
    if (!lnx_deliver(L, R_EXT_INTR)) { lnx_note(CL_TICK, 2u, R_EXT_INTR, 0, 0, L->hb, V_TICK); }   /* not deliverable yet: the exit is the box's own, counted once; the window delivers it */
    return 0;
}
/* the decision, taken once the controller is presented and before the host's controller is touched */
static void dvx_wire(struct lnx *L) {
    struct dvx *d = &L->dv;
    const struct pcx *x = &L->pcx;
    if (!x->present) { return; }
    uint32_t line = x->cx[0x3C], pin = x->cx[0x3D];
#ifdef SCENARIO_P3M4B_NO_LINE                        /* C9-P3m4b */
    line = 0xFFu;                                    /* C9-P3m4b: the lab's stand-in for a machine whose controller's interrupt-line byte is 0xff (the HP's own byte): the decision below runs on the same input. Not in the product build. */
#endif                                               /* C9-P3m4b */
    d->elcr = hostirq_elcr();
    if (pin < 1u || pin > 4u) { d->why = "the controller names no interrupt pin"; }
    else if (line < 8u || line > 15u) { d->why = "the controller's interrupt-line byte is not a slave line (8 to 15): only the slave's lines are wired"; }
    else if (!((d->elcr >> line) & 1u)) { d->why = "the chipset's trigger register holds the line EDGE-triggered: the box holds a level line"; }
    else { d->line = (uint8_t)line; d->wired = 1; }
}
/* in the quiet before the entry (host interrupts off, the master's mask saved): open the host's line */
static void dvx_open(struct lnx *L) {
    struct dvx *d = &L->dv;
    if (!L->pcx.present) { return; }
    if (d->wired && !hostirq_open(d->line)) { d->wired = 0; d->why = "the host's line could not be opened"; }
    serial_puts("BOX-IRQ-WIRE: ");
    if (d->wired) {
        serial_puts("line="); put_dec64(d->line); serial_puts(" (the controller's real interrupt-line byte) level-triggered (trigger register ");
        put_hex(d->elcr); serial_puts("); the host's cascade and that line open (slave mask "); put_hex((uint64_t)(0xFFu & ~(1u << (d->line - 8u))));
        serial_puts(", master mask 0xfb), held masked at each receipt until the guest is done with it\n");
    } else {
        serial_puts("not wired: "); serial_puts(d->why ? d->why : "unknown"); serial_puts(" (no device interrupt reaches the guest, as before)\n");
    }
}
/* after the guest: the host's controller pair as the box leaves it, then closed */
static void dvx_close(struct lnx *L) {
    struct dvx *d = &L->dv;
    if (!d->wired) { return; }
    d->hstate = hostirq_state();
    hostirq_close();
}
/* the end report */
static void dvx_final(const struct lnx *L) {
    const struct dvx *d = &L->dv;
    if (!d->wired) { return; }
    serial_puts("BOX-IRQ-DEV: line="); put_dec64(d->line); serial_puts(" host-received="); put_dec64(g_hostirq_count);
    serial_puts(" injected="); put_dec64(d->injected); serial_puts(" handled="); put_dec64(d->handled); serial_puts("\n");
    serial_puts("BOX-IRQ-DEV-WIRE: ext-int-exits="); put_dec64(d->extint); serial_puts(" without-receipt="); put_dec64(d->noflag);
    serial_puts(" virtual-raised="); put_dec64(d->raised); serial_puts(" host-line-reopened="); put_dec64(d->unmasks);
    serial_puts(" host-slave-irr="); put_hex(d->hstate & 0xFFu); serial_puts(" host-slave-mask="); put_hex((d->hstate >> 8) & 0xFFu);
    serial_puts(" (line "); put_dec64(d->line); serial_puts(" = slave bit "); put_dec64(d->line - 8u); serial_puts(": ");
    serial_puts((d->hstate & (1u << (d->line - 8u))) ? "asserted" : "not asserted"); serial_puts(")\n");
}
/* C9-IP6b END */

/* C9-P3m4d BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * A DEVICE IS SWITCHED OVER TO MESSAGES FROM ITS OWN ROWS AND PUT BACK AS FOUND (C9-P3m4d; the third unit of the C9-P3m4 family; archi :7475 points 2 and 5, :7570 and :7572). PART ONE: the one word C9-P3m4b's bring-up keeps and the
 * PURE derivation. Part two (the device block: the word's parse, the table page's one map, the block, the writes, the restore) stands after the C9-P3k region, beside the helpers it uses.
 * THE NAMED OWNER-SIGHTED LINE (:7376): the box performs NO switch-over by default. It happens only on a boot whose guest command line carries the word `awigos_msi=on`, or, in a lab build only, under SCENARIO_P3M4D_SWITCH on the lab's
 * emulated chipset. With neither, no device register is written, no table page is mapped and nothing new is printed.
 * The derivation is one pure function of the function's own capability rows (capid 0x05 / 0x11, the control word, the table and pending-bit locators), the command register, the entered local-APIC verdict and the destination; it gives the
 * ordered write set or a refusal with its reason. No remapping refusal lives here (the translation unit's status is not readable before the guest: a unit of its own). The interrupt-disable bit is never written: no op carries a command value whose
 * bit 10 differs from the value found. */
static uint32_t g_p3m4d_apic;                                                  /* the entered local-APIC verdict C9-P3m4b's bring-up derived: 0 refused or not read, 1 ok-xapic, 2 ok-x2apic (set by one line in p3m4b_bringup) */
/* P3M4D-PURE:BEGIN — the switch-over, derived: no body symbol and no memory access (the host test compiles THIS span with the host's compiler). */
#define P3M4D_VEC        0x60u        /* the message vector C9-P3m4b installs (idt.c P3M4B_VEC_MSG) */
#define P3M4D_CMD_BM     0x0004u      /* command register bit 2: bus master */
#define P3M4D_CMD_IDS    0x0400u      /* command register bit 10: interrupt disable: RECORDED, never written */
#define P3M4D_CFG        0u           /* an op in configuration space */
#define P3M4D_TBL        1u           /* an op in MSI-X table entry 0 (off = byte offset in the entry: 0, 4, 8, 12) */
#define P3M4D_KIND_MSI   1u
#define P3M4D_KIND_MSIX  2u
#define P3M4D_R_NONE        0u
#define P3M4D_R_NOTPRESENT  1u        /* refusal (4): the function is not presented */
#define P3M4D_R_NOCAP       2u        /* refusal (3): neither capability */
#define P3M4D_R_BIR         3u        /* refusal (2): the table or the pending-bit array lies in a BAR other than 0 (the BAR is named) */
#define P3M4D_R_DEST        4u        /* refusal (5): the destination does not fit the compatibility message format */
#define P3M4D_R_APIC        5u        /* the entered local-APIC state was refused (C9-P3m4b prints why): no end-of-interrupt exists to serve a message */
#define P3M4D_R_NOMAP       6u        /* the table page could not be reached (the DEVMAP line says why) */
#define P3M4D_R_CROSS       7u        /* table entry 0 would cross a page */
#define P3M4D_R_ENABLE      8u        /* C9-P3m4d1: the writes were made and the enable did not take */
#define P3M4D_MAXOPS     10u
struct p3m4d_rows {
    uint8_t  presented, apic, has_msi, has_msix, msi_off, msix_off, dest_fits, tbl_reach;
    uint16_t msi_ctl, msix_ctl, cmd, pad;
    uint32_t tbl, pba, dest;                       /* the raw locator dwords (the low three bits are the BAR index); the destination APIC ID */
};
struct p3m4d_op { uint8_t space, size, why, pad; uint16_t off, pad2; uint32_t val; };
struct p3m4d_plan { uint8_t kind, refuse, bar, nops; struct p3m4d_op op[P3M4D_MAXOPS]; };
/* the guest command line carries the word: `awigos_msi=on` as a whole token (start or a space before it; the end, a space, a NUL or a newline after it) */
static inline int p3m4d_word_on(const uint8_t *c, uint32_t n) {
    static const char w[] = "awigos_msi=on";
    const uint32_t wl = 13u;
    for (uint32_t i = 0; i + wl <= n; i++) {
        uint32_t k = 0;
        while (k < wl && c[i + k] == (uint8_t)w[k]) { k++; }
        if (k != wl) { continue; }
        if (i > 0 && c[i - 1] != ' ') { continue; }
        if (i + wl < n && c[i + wl] != ' ' && c[i + wl] != 0 && c[i + wl] != '\n') { continue; }
        return 1;
    }
    return 0;
}
/* the destination: CPUID leaf 1 EBX bits 31:24 in xAPIC mode, MSR 0x802 in x2APIC mode; returns 1 when it fits the compatibility format (8 bits). *src: 1 cpuid, 2 msr. */
static inline int p3m4d_dest(uint32_t apic, uint32_t cpuid_ebx, uint64_t msr802, uint32_t *dest, uint32_t *src) {
    *dest = 0; *src = 0;
    if (apic == 1u) { *dest = (cpuid_ebx >> 24) & 0xFFu; *src = 1u; return 1; }
    if (apic == 2u) { *src = 2u; *dest = (uint32_t)msr802; return msr802 <= 0xFFull; }
    return 0;
}
static inline void p3m4d_add(struct p3m4d_plan *p, uint32_t space, uint32_t off, uint32_t size, uint32_t val, uint32_t why) {
    struct p3m4d_op *o = &p->op[p->nops++];
    o->space = (uint8_t)space; o->size = (uint8_t)size; o->why = (uint8_t)why; o->pad = 0; o->off = (uint16_t)off; o->pad2 = 0; o->val = val;
}
static inline uint32_t p3m4d_refuse(struct p3m4d_plan *p, uint32_t r) { p->nops = 0; p->refuse = (uint8_t)r; return r; }
/* the ordered write set of ONE function, or its refusal (returned and in p->refuse): the measured order of the C9-P3m4a spike (bus-master where clear, the address, the data, the unmask, then the control word that enables) */
static inline uint32_t p3m4d_derive(const struct p3m4d_rows *r, struct p3m4d_plan *p) {
    p->kind = 0; p->refuse = 0; p->bar = 0; p->nops = 0;
    if (!r->presented) { return p3m4d_refuse(p, P3M4D_R_NOTPRESENT); }
    if (!r->has_msi && !r->has_msix) { return p3m4d_refuse(p, P3M4D_R_NOCAP); }
    if (r->apic != 1u && r->apic != 2u) { return p3m4d_refuse(p, P3M4D_R_APIC); }
    uint32_t msix = r->has_msix ? 1u : 0u;                                      /* MSI-X where the function offers it; plain MSI otherwise */
    if (msix) {
        if ((r->tbl & 7u) != 0u) { p->bar = (uint8_t)(r->tbl & 7u); return p3m4d_refuse(p, P3M4D_R_BIR); }
        if ((r->pba & 7u) != 0u) { p->bar = (uint8_t)(r->pba & 7u); return p3m4d_refuse(p, P3M4D_R_BIR); }
        if (((r->tbl & ~7u) & 0xFFFu) + 16u > 0x1000u) { return p3m4d_refuse(p, P3M4D_R_CROSS); }
        if (!r->tbl_reach) { return p3m4d_refuse(p, P3M4D_R_NOMAP); }
    }
    if (!r->dest_fits) { return p3m4d_refuse(p, P3M4D_R_DEST); }
    uint32_t addr = 0xFEE00000u | (r->dest << 12);                              /* the compatibility format */
#ifndef PLANT_P3M4D_NO_BUSMASTER
    if (!(r->cmd & P3M4D_CMD_BM)) { p3m4d_add(p, P3M4D_CFG, 0x04u, 2u, (uint32_t)(r->cmd | P3M4D_CMD_BM), 1u); }   /* bus-master only where the row says it is CLEAR; every other bit of the command register as found */
#endif
    if (!msix) {
        uint32_t o = r->msi_off, b64 = (r->msi_ctl >> 7) & 1u;
        p->kind = (uint8_t)P3M4D_KIND_MSI;
        p3m4d_add(p, P3M4D_CFG, o + 4u, 4u, addr, 2u);
        if (b64) { p3m4d_add(p, P3M4D_CFG, o + 8u, 4u, 0u, 3u); p3m4d_add(p, P3M4D_CFG, o + 12u, 2u, P3M4D_VEC, 4u); }
        else     { p3m4d_add(p, P3M4D_CFG, o + 8u, 2u, P3M4D_VEC, 4u); }
#ifndef PLANT_P3M4D_NO_ENABLE
#ifndef PLANT_P3M4D1_NO_ENABLE_MSI                                                    /* C9-P3m4d1 */
        p3m4d_add(p, P3M4D_CFG, o + 2u, 2u, ((uint32_t)r->msi_ctl | 1u) & ~0x70u, 5u);      /* enable, one vector (multiple-message-enable bits 6:4 clear) */
#endif                                                                                /* C9-P3m4d1 */
#endif
    } else {
        p->kind = (uint8_t)P3M4D_KIND_MSIX;
        p3m4d_add(p, P3M4D_TBL, 0u, 4u, addr, 6u);
        p3m4d_add(p, P3M4D_TBL, 4u, 4u, 0u, 7u);
        p3m4d_add(p, P3M4D_TBL, 8u, 4u, P3M4D_VEC, 8u);
#ifndef PLANT_P3M4D_NO_UNMASK
        p3m4d_add(p, P3M4D_TBL, 12u, 4u, 0u, 9u);                               /* the entry's vector control: unmasked */
#endif
#ifndef PLANT_P3M4D_NO_ENABLE
#ifndef PLANT_P3M4D1_NO_ENABLE_MSIX                                                   /* C9-P3m4d1 */
        p3m4d_add(p, P3M4D_CFG, (uint32_t)r->msix_off + 2u, 2u, (((uint32_t)r->msix_ctl | 0x8000u) & ~0x4000u), 10u);   /* enable, function mask clear */
#endif                                                                                /* C9-P3m4d1 */
#endif
    }
    return 0u;
}
static inline const char *p3m4d_refusal_word(uint32_t r) {
    switch (r) {
    case P3M4D_R_NOTPRESENT: return "the function is not presented to the guest";
    case P3M4D_R_NOCAP:      return "the function lists neither the MSI nor the MSI-X capability";
    case P3M4D_R_BIR:        return "an MSI-X table or pending-bit array lies in a BAR the box does not map (its BAR index is not 0)";
    case P3M4D_R_DEST:       return "the destination does not fit the compatibility message format (the x2APIC ID is above 0xFF)";
    case P3M4D_R_APIC:       return "the entered local-APIC state was refused at bring-up (the P3M4B-LAPIC line says why): nothing could acknowledge a message";
    case P3M4D_R_NOMAP:      return "the page that holds MSI-X table entry 0 could not be reached (see the DEVMAP line)";
    case P3M4D_R_CROSS:      return "MSI-X table entry 0 would cross a page";
    case P3M4D_R_ENABLE:     return "the enable did not take: the control word reads back";   /* C9-P3m4d1 */
    default:                 return "no refusal";
    }
}
static inline const char *p3m4d_why_word(uint32_t w) {
    switch (w) {
    case 1:  return "command: bus-master set";
    case 2:  return "MSI message address low";
    case 3:  return "MSI message address high";
    case 4:  return "MSI message data";
    case 5:  return "MSI control: enable, one vector";
    case 6:  return "MSI-X table entry 0 address low";
    case 7:  return "MSI-X table entry 0 address high";
    case 8:  return "MSI-X table entry 0 data";
    case 9:  return "MSI-X table entry 0 vector control: unmasked";
    case 10: return "MSI-X control: enable, function mask clear";
    default: return "?";
    }
}
/* P3M4D-PURE:END */
/* C9-P3m4d END */

/* C9-P3m4b BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BOX TAKES A MESSAGE ON A MACHINE WITH NO WIRED LINE AND DOES NOT END THE GUEST (C9-P3m4b; fact 5 of the C9-P3m4a spike; archi :7491).
 * With no legacy line wired for the guest's device (the HP's line byte is 0xff), the external-interrupt exit used to be answered `an exit the box does not serve` and the
 * idle test ended the guest with `HLT with interrupts on and nothing that can wake the guest`. When message service is ARMED the exit is served (the host takes its vector,
 * idt.c counts it and writes the end-of-interrupt, the guest resumes) and the idle does not end the guest for `nothing can wake it`. ARMED is ONE word of state, g_p3m4b_armed:
 * set by a device switch-over (C9-P3m4d) and, in this unit, only by the lab scenario below, so in every product boot it is 0 and every path here is the pre-edit path.
 * An exit this unit did not arm for (no message vector of the unit's was taken by the poll) is refused as before.
 * The scenario flags are lab builds and are not in the product build: SCENARIO_P3M4B_NO_LINE makes dvx_wire read the line byte as 0xff (the HP's own byte); SCENARIO_P3M4B_SELF_IRQ
 * arms the service and makes the body send itself N message vectors during the guest's run (from the heartbeat, or from the idle loop under SCENARIO_P3M4B_SELF_IRQ_IDLE). */
extern volatile uint32_t g_p3m4b_count, g_p3m4b_spur, g_p3m4b_eoi;           /* the host's half (src/awigos/body/idt.c) */
uint32_t p3m4b_lapic_verdict(void);
static uint32_t g_p3m4b_armed;                                                 /* ARMED: 0 in every product boot */
static uint32_t g_p3m4b_served;                                                /* external-interrupt exits served with no wired line */
#ifdef SCENARIO_P3M4B_SELF_IRQ
uint32_t p3m4b_self_ipi(void);
#define P3M4B_SELF_N 8u                                                        /* the lab's N: message vectors the body sends itself during the guest's run */
static uint32_t g_p3m4b_sent;
#endif
#ifdef PLANT_P3M4B_IDLE_NOT_WIDENED
#define P3M4B_IDLE_MAY_WAKE 0u                                                 /* PLANT: the idle rule as it was before this unit (nothing but a wired line can wake the guest) */
#else
#define P3M4B_IDLE_MAY_WAKE g_p3m4b_armed
#endif
/* bring-up, before the pool is counted: the entered local APIC state is read (idt.c); in the lab scenario a good state arms the service */
static void p3m4b_bringup(void) {
    uint32_t v = p3m4b_lapic_verdict();
    g_p3m4d_apic = v;   /* C9-P3m4d: the entered-state verdict is kept for the switch-over's printed block (0 refused, 1 ok-xapic, 2 ok-x2apic) */
#ifdef SCENARIO_P3M4B_SELF_IRQ
    if (v) { g_p3m4b_armed = 1; }
#else
    (void)v;
#endif
}
#ifdef SCENARIO_P3M4B_SELF_IRQ
/* the lab's message source: one self-interrupt per call while the last one has been taken */
static void p3m4b_selftick(void) {
    if (g_p3m4b_armed && g_p3m4b_sent < P3M4B_SELF_N && g_p3m4b_count == g_p3m4b_sent) {
        if (p3m4b_self_ipi()) { g_p3m4b_sent++; }
    }
}
#endif
#if defined(SCENARIO_P3M4B_SELF_IRQ) && !defined(SCENARIO_P3M4B_SELF_IRQ_IDLE)
#define P3M4B_TICK_SENDS() p3m4b_selftick()                                    /* the heartbeat sends */
#else
#define P3M4B_TICK_SENDS() ((void)0)
#endif
/* between exits, in the idle loop: with no line wired and the service armed, let a pending message vector run its handler (a halted guest is waiting for it) */
static void p3m4b_poll(const struct lnx *L) {
    if (!g_p3m4b_armed || L->dv.wired) { return; }
#ifdef SCENARIO_P3M4B_SELF_IRQ_IDLE
    p3m4b_selftick();                                                          /* the idle loop sends */
#endif
    hostirq_poll();
}
/* an external-interrupt exit with no line wired, the service armed: the host takes its vector here; an exit with no message vector behind it is not this unit's */
__attribute__((unused)) static int p3m4b_extint(struct lnx *L) {      /* unused only under PLANT_P3M4B_NO_LINE_REFUSES */
    uint32_t c0 = g_p3m4b_count + g_p3m4b_spur;
    hostirq_poll();                                              /* the host takes its vector (idt.c counts it and writes the end-of-interrupt) */
    if (g_p3m4b_count + g_p3m4b_spur == c0) {                    /* no vector of the unit's: refused as before */
        row_add(R_EXT_INTR, vx_vmread(F_EXIT_QUAL), 2u, 0, 0, V_REFUSED);
        L->stopmsg = "an exit the box does not serve";
        return 1;
    }
    g_p3m4b_served++;
#ifdef SCENARIO_P3M4B_SELF_IRQ
    serial_puts("P3M4B-SERVED: n="); put_dec64(g_p3m4b_served); serial_puts(" (an external-interrupt exit served with no wired line)\n");     /* a boot that never ends (a guest stalled in shutdown) still shows each exit served */
#endif
    if (!lnx_deliver(L, R_EXT_INTR)) { lnx_note(CL_TICK, 2u, R_EXT_INTR, 0, 0, L->hb, V_TICK); }   /* as dvx_extint: the window delivers it when it cannot be delivered now */
    return 0;
}
/* the lab scenario's end report (silent in the product build) */
static void p3m4b_final(const struct lnx *L) {
#ifdef SCENARIO_P3M4B_SELF_IRQ
    uint64_t rf; __asm__ volatile("pushfq; pop %0" : "=r"(rf));      /* the host's own 8259 timer still reaches the processor: three of its ticks, waited for with interrupts on for a moment */
    uint32_t t0 = ticks_get(), spin = 0;
    __asm__ volatile("sti");
    while ((uint32_t)(ticks_get() - t0) < 3u && spin < 400000000u) { spin++; __asm__ volatile("pause"); }
    uint32_t dt = (uint32_t)(ticks_get() - t0);
    if (!(rf & 0x200u)) { __asm__ volatile("cli"); }
    serial_puts("P3M4B-FINAL: self-sent="); put_dec64(g_p3m4b_sent); serial_puts(" host-vectors="); put_dec64(g_p3m4b_count);
    serial_puts(" spurious="); put_dec64(g_p3m4b_spur); serial_puts(" eoi-writes="); put_dec64(g_p3m4b_eoi);
    serial_puts(" served-exits="); put_dec64(g_p3m4b_served); serial_puts(" wired="); put_dec64(L->dv.wired ? 1u : 0u);
    serial_puts(" armed="); put_dec64(g_p3m4b_armed); serial_puts(" host-ticks-advanced="); put_dec64(dt); serial_puts("\n");
#else
    (void)L;
#endif
}
/* C9-P3m4b END */

/* ── CPUID ────────────────────────────────────────────────────────────────────────────────────────── */
static void on_cpuid(struct lnx *L) {
    uint32_t leaf = (uint32_t)box.g.r[0], sub = (uint32_t)box.g.r[1];
    uint32_t v[4];                                   /* eax ebx ecx edx */
    if ((leaf >= 0x40000000u && leaf < 0x80000000u) || leaf == 0xAu) { v[0] = v[1] = v[2] = v[3] = 0; }
    else { __asm__ volatile("cpuid" : "=a"(v[0]), "=b"(v[1]), "=c"(v[2]), "=d"(v[3]) : "a"(leaf), "c"(sub)); }
    for (uint32_t i = 0; i < BOX_NCMASK; i++) {
        if (box_cmasks[i].leaf == leaf && (box_cmasks[i].sub == SUB_ANY || box_cmasks[i].sub == sub)) { v[box_cmasks[i].reg] &= ~box_cmasks[i].clear; }
    }
    box.g.r[0] = v[0]; box.g.r[3] = v[1]; box.g.r[1] = v[2]; box.g.r[2] = v[3];
    lnx_skip();
    lnx_note(CL_CPUID, 2u, R_CPUID, leaf, 0, v[0], V_SERVED);
    (void)L;
}

/* C9-P3m4c BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * the guest's reads and writes of MSR 0x1B (on_msr calls these two) and the lab scenario's host switch to x2APIC mode (SCENARIO_P3M4C_HOST_X2APIC; nothing here is in the product build but the two functions). */
#ifdef SCENARIO_P3M4C_HOST_X2APIC
static uint64_t g_p3m4c_h0, g_p3m4c_h1, g_p3m4c_rd, g_p3m4c_wr, g_p3m4c_ref;     /* the host's value before the switch and after it; the guest's reads, served writes and refused writes */
/* before the box runs: the lab's host enters x2APIC mode (bit 10 set on the xAPIC-enabled value it holds): the unit's one write of IA32_APIC_BASE, in this build only */
static void p3m4c_host_x2apic(void) {
    g_p3m4c_h0 = vx_rdmsr(0x1Bu);
    vx_wrmsr(0x1Bu, g_p3m4c_h0 | P3M4C_EXTD);
    g_p3m4c_h1 = vx_rdmsr(0x1Bu);
    serial_puts("P3M4C-HOST-APIC-BASE: before-switch="); put_hex(g_p3m4c_h0); serial_puts(" after-switch="); put_hex(g_p3m4c_h1);
    serial_puts(" x2apic="); put_dec64((g_p3m4c_h1 >> 10) & 1u); serial_puts("\n");
}
/* after the box: the host's value as the guest's run left it, and the guest's counts */
static void p3m4c_final(void) {
    serial_puts("P3M4C-FINAL: host-before-switch="); put_hex(g_p3m4c_h0); serial_puts(" host-after-switch="); put_hex(g_p3m4c_h1);
    serial_puts(" host-after-run="); put_hex(vx_rdmsr(0x1Bu)); serial_puts(" guest-reads="); put_dec64(g_p3m4c_rd);
    serial_puts(" guest-writes-served="); put_dec64(g_p3m4c_wr); serial_puts(" guest-writes-refused="); put_dec64(g_p3m4c_ref);
    serial_puts(" shadow="); put_hex(g_p3m4c_apicb); serial_puts("\n");
}
#define P3M4C_SWITCH() p3m4c_host_x2apic()
#define P3M4C_FINAL() p3m4c_final()
#else
#define P3M4C_SWITCH() ((void)0)
#define P3M4C_FINAL() ((void)0)
#endif
/* a guest read of MSR 0x1B: `host` is the host's own value (read by on_msr as before); the guest gets its view of it */
static uint64_t p3m4c_read(uint64_t host) {
#ifdef PLANT_P3M4C_PASS_THROUGH
    uint64_t out = host;
#else
    uint64_t out = p3m4c_view(host, g_p3m4c_apicb);
#endif
#ifdef SCENARIO_P3M4C_HOST_X2APIC
    g_p3m4c_rd++;
    serial_puts("P3M4C-GUEST-READ: n="); put_dec64(g_p3m4c_rd); serial_puts(" host="); put_hex(host); serial_puts(" served="); put_hex(out); serial_puts("\n");
#endif
    return out;
}
/* a guest write of MSR 0x1B: held in the shadow and never passed to the host; 1 = the guest is ended (the write set bit 10) */
__attribute__((unused)) static int p3m4c_write(struct lnx *L, uint64_t v) {      /* unused only in the PLANT_P3M4C_PASS_THROUGH build */
    if (p3m4c_write_refused(v)) {
        row_add(R_WRMSR, 0x1Bu, 0u, 8u, v, V_REFUSED);
        L->stopmsg = "a write of IA32_APIC_BASE that asks for the x2APIC mode this box never offered";
#ifdef SCENARIO_P3M4C_HOST_X2APIC
        g_p3m4c_ref++;
        serial_puts("P3M4C-GUEST-WRITE: value="); put_hex(v); serial_puts(" refused (bit 10 set)\n");
#endif
        return 1;
    }
    g_p3m4c_apicb = p3m4c_hold(v);
#ifdef SCENARIO_P3M4C_HOST_X2APIC
    g_p3m4c_wr++;
    serial_puts("P3M4C-GUEST-WRITE: n="); put_dec64(g_p3m4c_wr); serial_puts(" value="); put_hex(v); serial_puts(" served into the shadow, not passed to the host\n");
#endif
    return 0;
}
/* C9-P3m4c END */

/* sh1_k7 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════
 * FOR THE STANDING WORKER A REGISTER THE BOX DOES NOT NAME IS ANSWERED AS A PROCESSOR ANSWERS ONE IT DOES NOT HAVE (AWIG-SH1-K7). In on_msr's refusal path, where the guest stands (g_guest_standing), nothing unnamed is
 * served: no value is given, no write takes effect, the guest's RIP is not stepped. The body hands the guest a general-protection fault with error code 0 (the entry's interruption field: the vector, the hardware-exception
 * type, the error-code bit and the valid bit), sets L->injected as lnx_inject does (so that lnx_arm keeps the field to this entry and clears it after the next exit), and the worker goes on. The refusal is rowed and counted:
 * its first refusal of a register in each direction makes ONE full row REFUSED (row_add, as the end rule made it), only for a register the table of serve.c holds and only where box.nrows + 1 + SH1_K7_ROOM stays under
 * BOX_MAX_ROWS, so that after every such row the box's own rows still have their room and the exit cap is not reached by this part; every refusal is counted in that table (reads and writes of each register, and the
 * ones beyond the table together as 'more'), never in box.refused, never in a member of struct lnx, never in a vmx.o static (the KEY port's precedent: serve.c holds the words, two functions declared here reach them).
 * The table is named at the box's end, in every build. Every guest that is not standing keeps the end rule as written. Lab plants: PLANT_SH1_K7_OFF leaves every line of this part out (the object is then the start
 * commit's); PLANT_SH1_K7_OFFER_TSC_ADJUST leaves out the one mask entry that hides the feature whose register the box does not name, so that the worker reads it and takes the fault. */
#ifndef PLANT_SH1_K7_OFF
#define SH1_K7_VECTOR  13u           /* X86_TRAP_GP: /usr/src/linux-hwe-7.0-headers-7.0.0-42/arch/x86/include/asm/trapnr.h:32 */
#define SH1_K7_TYPE    3u            /* EVENT_TYPE_HWEXC: trapnr.h:11; the type stands at bits 10:8 of the field (asm/vmx.h:400, INTR_TYPE_HARD_EXCEPTION is EVENT_TYPE_HWEXC << 8) */
#define SH1_K7_ERRCODE 0x800u        /* the error-code bit of the field: asm/vmx.h:401 (INTR_INFO_DELIVER_CODE_MASK) */
#define SH1_K7_VALID   0x80000000u   /* the valid bit of the field: asm/vmx.h:403 (INTR_INFO_VALID_MASK) */
#define SH1_K7_ROOM    27u           /* M: the most rows a kept standing boot holds of the box's own (27 BOX-ROW lines: planning/evidence/AWIG-SW6-T3-...-V3/serial-boot.txt, and measure-6 and slow-1; archi's read, board :11293) */
uint32_t sh1_k7_count(uint32_t msr, uint32_t wr);   /* serve.c: counts one refusal; 1 at the register's first in this direction, 2 for a repeat, 0 for a register beyond the table (counted as 'more') */
void sh1_k7_print(void);                            /* serve.c: one line for each register the table holds and one 'more' line where it holds */

static int sh1_k7_fault(struct lnx *L, uint32_t m, int wr, uint64_t v) {
    uint32_t seen = sh1_k7_count(m, wr != 0 ? 1u : 0u);
    if (seen == 1u && box.nrows + 1u + SH1_K7_ROOM < BOX_MAX_ROWS) { row_add(wr ? R_WRMSR : R_RDMSR, m, wr ? 0u : 1u, 8u, v, V_REFUSED); }
    (void)vx_vmwrite(F_ENTRY_ERRCODE, 0);
    (void)vx_vmwrite(F_ENTRY_INTR, (uint64_t)(SH1_K7_VECTOR | (SH1_K7_TYPE << 8) | SH1_K7_ERRCODE | SH1_K7_VALID));
    L->injected = 1;
    return 0;
}
#endif
/* sh1_k7 END */

/* ── the MSRs: the VMCS-backed ones from the VMCS, the host's own for a few, zero for the rest named; any other ends the guest ── */
static int on_msr(struct lnx *L, int wr) {
    uint32_t m = (uint32_t)box.g.r[1];
    uint64_t v = ((uint64_t)(uint32_t)box.g.r[2] << 32) | (uint32_t)box.g.r[0];
    uint32_t how = H_NONE;
    for (uint32_t i = 0; i < BOX_NMSR; i++) { if (box_msrs[i].msr == m) { how = wr ? box_msrs[i].wr : box_msrs[i].rd; break; } }
    if (how == H_NONE) {
#ifndef PLANT_SH1_K7_OFF                                                 /* sh1_k7 */
        if (g_guest_standing) { return sh1_k7_fault(L, m, wr, v); }   /* sh1_k7 */
#endif                                                                   /* sh1_k7 */
        row_add(wr ? R_WRMSR : R_RDMSR, m, wr ? 0u : 1u, 8u, v, V_REFUSED);
        L->stopmsg = "an MSR the box does not name";
        return 1;
    }
    uint64_t out = 0;
    if (!wr) {
        if (how == H_VMCS) {
            out = m == 0xC0000080u ? vx_vmread(F_GUEST_EFER) : 0;
        } else if (how == H_HOST) {
            out = vx_rdmsr(m);
        }
        if (m == 0x1Bu) { out = p3m4c_read(out); }       /* C9-P3m4c: the guest's view of IA32_APIC_BASE (the host's value was read above, as before) */
        box.g.r[0] = (uint32_t)out; box.g.r[2] = (uint32_t)(out >> 32);
    } else {
        if (how == H_VMCS) {
            if (m == 0xC0000080u)      { (void)vx_vmwrite(F_GUEST_EFER, (v & 0x901ull) | (vx_vmread(F_GUEST_EFER) & 0x400ull)); }  /* SCE LME NXE; LMA stays the hardware's */
            else if (m == 0xC0000100u) { (void)vx_vmwrite(F_GUEST_FS_BASE, v); }
            else if (m == 0xC0000101u) { (void)vx_vmwrite(F_GUEST_GS_BASE, v); }
            else if (m == 0x174u)      { (void)vx_vmwrite(F_GUEST_SYSCS, v); }
            else if (m == 0x175u)      { (void)vx_vmwrite(F_GUEST_SYSESP, v); }
            else if (m == 0x176u)      { (void)vx_vmwrite(F_GUEST_SYSEIP, v); }
        } else if (how == H_HOST) {
            vx_wrmsr(m, v);
        }
        if (how == H_SHADOW && m == 0x1Bu && p3m4c_write(L, v)) { return 1; }   /* C9-P3m4c: the write is held in the shadow, never passed to the host; a write that sets bit 10 ends the guest */
        out = v;
    }
    lnx_skip();
    lnx_note(CL_MSR, wr ? 0u : 1u, wr ? R_WRMSR : R_RDMSR, m, 8u, out, V_SERVED);
    return 0;
}

/* ── a guest write to CR0 or CR4 (CR0.PG and CR4.VMXE are the box's: mask and shadow) ──────────────── */
static int gpr_slot(uint32_t r) { return r < 4 ? (int)r : r == 4 ? -1 : (int)r - 1; }
static int on_cr(struct lnx *L) {
    uint64_t q = vx_vmread(F_EXIT_QUAL);
    uint32_t crn = (uint32_t)(q & 15u), acc = (uint32_t)((q >> 4) & 3u), reg = (uint32_t)((q >> 8) & 15u);
    if (acc != 0 || (crn != 0 && crn != 4)) {
        row_add(R_CR, q, 2u, 0, 0, V_REFUSED);
        L->stopmsg = "a control-register access the box does not name";
        return 1;
    }
    int slot = gpr_slot(reg);
    uint64_t nv = (slot < 0) ? vx_vmread(F_GUEST_RSP) : box.g.r[slot];
    if (crn == 0) {
        uint64_t g0 = (nv | (L->c0f0 & ~0x80000001ull)) & L->c0f1;
        g0 = (g0 & ~0x80000001ull) | (nv & 0x80000001ull);
        (void)vx_vmwrite(F_GUEST_CR0, g0);
        (void)vx_vmwrite(F_CR0_SHADOW, nv);
        uint64_t efer = vx_vmread(F_GUEST_EFER);
        if ((nv & 0x80000000ull) && (efer & 0x100ull)) { efer |= 0x400ull; L->ent |= (1u << 9); }
        else { efer &= ~0x400ull; L->ent &= ~(1ull << 9); }
        (void)vx_vmwrite(F_GUEST_EFER, efer);
        (void)vx_vmwrite(F_ENTRY_CTLS, L->ent);
    } else {
        (void)vx_vmwrite(F_GUEST_CR4, nv | 0x2000ull);
        (void)vx_vmwrite(F_CR4_SHADOW, nv & 0x2000ull);
    }
    lnx_skip();
    lnx_note(CL_CR0, 2u, R_CR, crn, 0, nv, V_SERVED);
    return 0;
}

/* C9-P3k BEGIN ═════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BOX PRESENTS THE ONE CONTROLLER ON A PC-SHAPED BUS AND MAPS ITS WINDOW (C9-P3k; archi :6723, mtr :6726; the walks C9-P3h1 and C9-P3h2).
 * The stock kernel does not accept a bus that holds only a USB host controller: it falls to the second configuration mechanism's ports.
 * With a HOST BRIDGE at 00:00.0 beside the controller it accepts mechanism #1, enumerates both functions and keeps the BAR. So, IFF a USB
 * host controller (class 0x0c0330) is found on bus 0 of the REAL configuration space AND a host bridge stands at 00:00.0:
 *   - mechanism #1 (ports 0xCF8-0xCFF) answers the guest: the bridge's header and the controller's header are READ FROM THE REAL
 *     CONFIGURATION SPACE once, before the guest runs, into two 256-byte snapshots. The guest reads the snapshots and writes the
 *     CONTROLLER'S snapshot (a SHADOW: command, cache line, BAR0 and the interrupt line); every other write is dropped; EVERY other
 *     function reads all-ones. NO WRITE OF THE GUEST REACHES THE REAL DEVICE: the box's only port write in this region is the address
 *     latch of its own reads (pcx_cr), and nothing is ever written to 0xCFC-0xCFF.
 *   - the capability pointer of the shadow is 0 and its status bit 4 is clear: the controller's capabilities (MSI-X among them) are
 *     HIDDEN, the shape the walks drove (C9-P3h3). The interrupt LINE register is shadowed; its delivery is another unit's.
 *   - the BAR0 the guest sees is the REAL BAR0; its size (the answer to the all-ones sizing write) is DERIVED, never written to the device:
 *     the footprint of the controller's capability, operational, runtime and doorbell registers, rounded up to a power of two. LIMIT: a
 *     lower bound (extended capabilities past it are not walked); a controller whose BAR is larger shows the guest the smaller window.
 *   - the window: 4 KiB second-level leaves, read+write, no execute, EPT memory type 0 (UNCACHEABLE), over exactly those bytes at
 *     guest-physical = host-physical, in tables the box builds under any PML4/PDPT slot the BAR needs (the declared window's slot is reused).
 * With no controller, nothing here runs and the box is byte-for-byte as it was: the class answers all-ones, a write is dropped.
 * LIMITS, named: bus 0 only; the first controller only; a controller behind a bridge is the real-machine rows'; a controller whose memory
 * decode is off reads all-ones and is NOT presented (a finding, never a reason to write). PLANT_BOX_NO_HOSTBRIDGE presents none;
 * sh1_k8: THE FIRST USB CONTROLLER THAT ANSWERS IS PRESENTED. The two limits above stand as the object holds them under PLANT_SH1_K8_OFF; with the part in, a controller whose
 * sh1_k8: command register shows its memory decode OFF is PASSED OVER by a READ (never a write: the box never turns a passed-over controller on, and nothing of the firmware's choice
 * sh1_k8: changes), is NAMED in the report (BOX-PCI: passed over), and the scan reads on in device order. LIMIT, named: where two controllers answer, the first is presented; a controller
 * sh1_k8: whose decode is on and which then fails a later check is refused as before and the scan does not read on past it; a choice by the keyboard's place is a later part; of the
 * sh1_k8: matches found the first eight are held and a ninth and later are counted only (never taken). PLANT_SH1_K8_OFF leaves every sh1_k8 line out; PLANT_SH1_K8_FIRST_DECODE_OFF (lab only)
 * sh1_k8: writes a zero command into the first controller before the scan.
 * sh1_k11: THE WINDOW HOLDS THE xHCI's WHOLE LIST OF FURTHER REGISTERS. The limit above ('extended capabilities past it are not walked') stands as the object holds it under PLANT_SH1_K11_OFF; with the part in, the box
 * sh1_k11: reads HCCPARAMS1 and the list's headers by reads only (pcx_k11_walk), and the window's size is the smallest power of two over both the footprint and the list's end; where the list cannot be read to its end the
 * sh1_k11: controller is not presented and the reason is named. LIMIT, named: a capability of another kind whose body a worker module reads past its header is not covered (its driver file is not kept).
 * PLANT_BOX_NO_WINDOW builds the tables and leaves the leaves out.
 * C9-P3m1 (archi :7221, mtr; the findings of C9-P3m0): a SECOND function, an NVM Express controller (class 0x010802), is presented beside the first, on the
 * same bus and by the same rules, but ONLY WHEN the one wired line is its own. The guest takes a function's interrupt on the PIN its header names, so a
 * function whose real interrupt-line byte is not the wired line would be presented and never interrupt (the walk's Q4: its driver never finished its probe);
 * such a function is NOT PRESENTED and the box's report names the mismatch. Its window shares the first function's 2 MiB and table (both BARs in the one
 * 2 MiB, else not presented: a second mapping is another unit). Its footprint is the register block plus the doorbells of the admin and one I/O queue pair,
 * from the controller's own CAP. LIMITS, named: one wired line; the capability list hidden for both (MSI-X is another unit's); the first function must be
 * presented (the bus is its own). PLANT_BOX_SECOND_UNWIRED drops the line check: the second function is presented whatever its line (the walk's Q4 shape).
 * C9-P3m3 (archi :7315, :7388; the HP's rows, C9-P2k F3): EITHER function's window is derived from where its BAR0 lies, by ONE rule (pcx_build): the second function no longer
 * needs the first's 2 MiB (it shares the first's page table when the 2 MiB is the same, else takes a page directory and/or a page table of its own, returned by free_all). A BAR at
 * or above 512 GiB REFUSES with a why= naming the bound: the box builds no table above its one PML4 slot. LIMITS, named: the HP order (controller high, disk low) and a window
 * above 512 GiB have no lab shape (the lab reports 39 physical address bits). PLANT_BOX_SECOND_FRAMES_KEPT forgets the second function's frames, so free_all returns none.
 * ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════ */
/* PCX-PURE:BEGIN — pure integer functions over struct pcx: the host test compiles THIS span with the host's compiler and drives it. */
#define PCX_EPT_RW_UC  3ull                               /* read, write, no execute, memory type 0 (uncacheable), no ignore-PAT (C9-P3m3: moved inside the span, the walk writes the leaves) */
#define PCX_CLS_XHCI  0x0C0330u                           /* C9-P3m1: the two classes the box presents: a USB host controller (xHCI), an NVM Express controller */
#define PCX_CLS_NVME  0x010802u
/* the register footprint of an xHCI, from its own capability registers: the operational port register sets, the runtime registers, the doorbells */
static uint64_t pcx_footprint(uint32_t caplen, uint32_t hcs1, uint32_t dboff, uint32_t rtsoff) {
    uint64_t f1 = (uint64_t)caplen + 0x400u + 0x10u * (hcs1 >> 24);
    uint64_t f2 = (uint64_t)(rtsoff & ~0x1Fu) + 0x20u + 0x20u * ((hcs1 >> 8) & 0x7FFu);
    uint64_t f3 = (uint64_t)(dboff & ~3u) + 4u * ((hcs1 & 0xFFu) + 1u);
    uint64_t f = f1 > f2 ? f1 : f2;
    return f3 > f ? f3 : f;
}
/* C9-P3m1: the register footprint of an NVM Express controller from its own CAP (high dword: DSTRD in bits 3:0): the 0x1000-byte register block, then the doorbells of
 * the admin queue pair and one I/O queue pair (four doorbells, each 4 << DSTRD bytes). 0x1010 for DSTRD 0. */
static uint64_t pcx_footprint_nvme(uint32_t cap_hi) { return 0x1000ull + 4ull * (4ull << (cap_hi & 0xFu)); }
/* C9-P3m1: the footprint by class, from the first dword (c0) and the registers r1, r5, r6 the xHCI form reads (the NVM Express form reads r1 alone) */
static uint32_t pcx_caplen_of(uint32_t cls, uint32_t c0) { return cls == PCX_CLS_NVME ? 0u : (c0 & 0xFFu); }
static uint64_t pcx_foot_of(uint32_t cls, uint32_t c0, uint32_t r1, uint32_t r5, uint32_t r6) {
    return cls == PCX_CLS_NVME ? pcx_footprint_nvme(r1) : pcx_footprint(pcx_caplen_of(cls, c0), r1, r5, r6);
}
/* C9-P3m1, THE RULED CHOICE (archi :7221): a second function is presented only when the ONE wired line is its own. 0 = presented, else the reason.
 * `wired` and `wline` are the first function's line decision; `rline` and `pin` the second function's real interrupt-line byte and pin. */
static const char *pcx_second_why(int wired, uint32_t wline, uint32_t rline, uint32_t pin) {
    if (!wired) { return "no interrupt line is wired for the first function, so the second function's interrupt could not reach the guest"; }
    if (pin < 1u || pin > 4u) { return "the second function names no interrupt pin"; }
    if (rline != wline) { return "the second function's real interrupt-line byte differs from the wired line (one line is wired: the first function's)"; }
    return 0;
}
/* the BAR's size as the box answers the sizing write: the footprint rounded up to a power of two, at least one page */
static uint64_t pcx_size_of(uint64_t foot) { uint64_t s = 0x1000ull; while (s < foot && s < 0x80000000ull) { s <<= 1; } return s; }
/* the controller's shadow header is shaped once, after the snapshot: its capability list is HIDDEN (pointer 0, status bit 4 clear) */
static void pcx_shape(struct pcx *x) {
    x->cx[0x34] = 0;
    x->cx[0x06] = (uint8_t)(x->cx[0x06] & ~0x10u);
}
/* one byte of the shadow header as the guest reads it (a sizing answer included); 0xFF past the 256 bytes mechanism #1 reaches */
static uint8_t pcx_ct_byte(const struct pcx *x, uint32_t off) {
    if (off > 255u) { return 0xFF; }
    for (uint32_t i = 0; i < 2u; i++) {
        uint32_t bo = 0x10u + 4u * i;
        if (x->sz_lat[i] && off >= bo && off < bo + 4u) {                 /* a BAR dword last written all-ones reads back its size mask */
            uint32_t m = 0;
            if (i == 0) { m = ((uint32_t)~(x->size - 1ull) & ~0xFu) | x->typebits; }
            else if (((x->typebits >> 1) & 3u) == 2u) { m = (uint32_t)((~(x->size - 1ull)) >> 32); }
            return (uint8_t)(m >> (8u * (off - bo)));
        }
    }
    return x->cx[off];
}
/* the shadow bytes a guest write may change: command, cache line and latency, BAR0 and BAR1, the interrupt line. Every other write is dropped. */
static int pcx_writable(uint32_t off) { return off == 0x04u || off == 0x05u || off == 0x0Cu || off == 0x0Du || (off >= 0x10u && off <= 0x17u) || off == 0x3Cu; }
/* a guest write to the controller's header: it lands in the SHADOW or is dropped; it is never sent to the device */
static void pcx_cfg_write(struct pcx *x, uint32_t reg, uint32_t size, uint32_t v) {
    if (reg >= 0x10u && reg <= 0x27u) {
        uint32_t i = (reg - 0x10u) >> 2;
        if (size == 4u && (reg & 3u) == 0u) {
            if (i >= 2u) { return; }                                      /* BAR2-5 are not implemented: reads 0, writes dropped */
            if (v == 0xFFFFFFFFu) { x->sz_lat[i] = 1; return; }          /* the sizing write: the next read of the dword gives the size mask */
            x->sz_lat[i] = 0;
        } else if (i < 2u) { x->sz_lat[i] = 0; }
    }
    for (uint32_t b = 0; b < size; b++) {
        uint32_t off = reg + b;
        if (off > 255u || !pcx_writable(off)) { continue; }
        uint8_t byte = (uint8_t)(v >> (8u * b));
        if (off == 0x10u) { byte = (uint8_t)((byte & 0xF0u) | x->typebits); }   /* the type bits of a BAR are read-only */
        x->cx[off] = byte;
    }
}
/* C9-P3m3, THE ONE RULE (archi :7388, :7393): a presented function's window tables are DERIVED from where its BAR0 lies, for BOTH functions, by this one walk.
 *   a BAR at or above 512 GiB (a PML4 slot other than 0) REFUSES: the box builds no table above its one PML4 slot, no machine's rows demand one and the lab cannot boot one;
 *   guest RAM's gigabyte (pdpt[0]) REFUSES; the declared window's gigabyte (pdpt[3]) reuses the declared page directory; any other gigabyte takes a new page directory, or REUSES
 *   the earlier function's when that slot holds exactly it; a page-directory slot is free (a new page table), or holds exactly the earlier function's page table (the 2 MiB is shared and
 *   its leaves must not overlap), or is taken by anything else (a refusal naming it). The tables are read and written through the env's callbacks, so the host drives this very code. */
#define PCX_PML4_BOUND  0x8000000000ull                   /* 512 GiB: the first PML4 slot's end */
#define PCX_K_NEW   0                                     /* the table is new: the function takes a frame for it */
#define PCX_K_SHARE 1                                     /* the table is the earlier function's own */
#define PCX_K_DECL  2                                     /* the page directory is the declared window's */
struct pcx_env {
    uint64_t (*rd)(const void *ctx, uint64_t table, uint32_t idx);                   /* entry idx of the table frame `table` */
    void     (*wr)(const void *ctx, uint64_t table, uint32_t idx, uint64_t val);
    uint64_t (*alloc)(const void *ctx);                                                /* a zeroed frame of the box's own, or 0 */
    const void *ctx;
    uint64_t pdpt0, pd3;                                                               /* the box's PDPT (the one PML4[0] holds) and the declared window's page directory */
};
/* the `tables=` words of the report, one per case; the first three are the words the held boots carry */
static const char *pcx_tables_word(uint32_t k3, uint32_t k2) {
    if (k3 == PCX_K_DECL) { return k2 == PCX_K_SHARE ? "declared window's pd, the first function's pt" : "declared window's pd, new pt"; }
    if (k3 == PCX_K_SHARE) { return k2 == PCX_K_SHARE ? "the first function's pd and pt" : "the first function's pd, new pt"; }
    return "new pd, new pt";
}
/* the derivation, the frames, the leaves and the links: x->bar and x->size in, x->why (or the tables) out. `f` is the earlier presented function, or 0. Returns 1 when built. */
static int pcx_build(const struct pcx_env *e, struct pcx *x, const struct pcx *f) {
    uint64_t i3 = (x->bar >> 30) & 511u, i2 = (x->bar >> 21) & 511u, pd_fr = 0, pt_fr = 0;
    uint32_t k3 = PCX_K_NEW, k2 = PCX_K_NEW;
    if (x->bar >= PCX_PML4_BOUND) { x->why = "BAR0 lies at or above 512 GiB (the box builds no window outside its first PML4 slot)"; return 0; }
    if (i3 == 0u) { x->why = "BAR0 lies in the guest's RAM gigabyte"; return 0; }
    if (i3 == 3u) { k3 = PCX_K_DECL; pd_fr = e->pd3; }
    else {
        uint64_t t3 = e->rd(e->ctx, e->pdpt0, (uint32_t)i3);
        if (t3 == 0) { k3 = PCX_K_NEW; }
        else if (f && f->pd && t3 == (f->pd | 7u)) { k3 = PCX_K_SHARE; pd_fr = f->pd; }
        else { x->why = "the PDPT slot of BAR0 is taken"; return 0; }
    }
    if (k3 != PCX_K_NEW) {
        uint64_t t2 = e->rd(e->ctx, pd_fr, (uint32_t)i2);
        if (t2 == 0) { k2 = PCX_K_NEW; }
        else if (f && f->pt && t2 == (f->pt | 7u)) {
            k2 = PCX_K_SHARE; pt_fr = f->pt;
            for (uint64_t o = 0; o < x->size; o += 0x1000ull) {
                if (e->rd(e->ctx, pt_fr, (uint32_t)(((x->bar + o) >> 12) & 511u)) != 0) { x->why = "BAR0 overlaps the first function's window"; return 0; }
            }
        }
        else { x->why = k3 == PCX_K_DECL ? "BAR0 lies in the declared window's 2 MiB" : "the page-directory slot of BAR0 is taken"; return 0; }
    }
    if (k3 == PCX_K_NEW) { x->pd = e->alloc(e->ctx); if (!x->pd) { x->why = "out of frames for the window's tables"; return 0; } pd_fr = x->pd; }
    if (k2 == PCX_K_NEW) { x->pt = e->alloc(e->ctx); if (!x->pt) { x->why = "out of frames for the window's tables"; return 0; } pt_fr = x->pt; }
#ifndef PLANT_BOX_NO_WINDOW                                               /* PLANT_BOX_NO_WINDOW leaves the leaves out: the first touch is an exit */
    for (uint64_t o = 0; o < x->size; o += 0x1000ull) { e->wr(e->ctx, pt_fr, (uint32_t)(((x->bar + o) >> 12) & 511u), (x->bar + o) | PCX_EPT_RW_UC); }
#endif
    if (k2 == PCX_K_NEW) { e->wr(e->ctx, pd_fr, (uint32_t)i2, pt_fr | 7u); }
    if (k3 == PCX_K_NEW) { e->wr(e->ctx, e->pdpt0, (uint32_t)i3, pd_fr | 7u); }
    x->k3 = (uint8_t)k3; x->k2 = (uint8_t)k2; x->shared = (k2 == PCX_K_SHARE);
#ifdef PLANT_BOX_SECOND_FRAMES_KEPT                                       /* PLANT: the function forgets the frames it took, so nothing returns them */
    if (f) { x->pd = 0; x->pt = 0; }
#endif
    return 1;
}
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
#define PCX_K8_N 8u                                                      /* sh1_k8: the matches the scan holds (struct pcx's k8w has this many words) */
/* sh1_k8: THE PICK. A match's word is device << 24 | function << 16 | command register; the matches are in device order. The one taken is the first whose command register shows its
 * sh1_k8: memory-space decode ON (bit 1); that controller can answer. Returns its index in w, or -1 where none can. A pure function of the words: nothing is read or written here. */
static int pcx_k8_pick(const uint32_t *w, uint32_t n) {                  /* sh1_k8 */
    for (uint32_t i = 0; i < n; i++) { if (w[i] & 2u) { return (int)i; } }   /* sh1_k8 */
    return -1;                                                           /* sh1_k8 */
}                                                                        /* sh1_k8 */
/* sh1_k8: the text, into a buffer: one line for each controller passed over (the place in the present line's decimal form). Returns the length; b holds at least 224 bytes. */
static uint32_t pcx_k8_cat(char *b, uint32_t n, const char *s) { while (*s) { b[n++] = *s++; } return n; }   /* sh1_k8 */
static uint32_t pcx_k8_dec(char *b, uint32_t n, uint32_t v) { char t[10]; uint32_t k = 0; do { t[k++] = (char)('0' + v % 10u); v /= 10u; } while (v); while (k) { b[n++] = t[--k]; } return n; }   /* sh1_k8 */
static uint32_t pcx_k8_hex(char *b, uint32_t n, uint32_t v, uint32_t digits) { for (uint32_t i = digits; i > 0; i--) { b[n++] = "0123456789abcdef"[(v >> (4u * (i - 1u))) & 15u]; } return n; }   /* sh1_k8 */
static uint32_t pcx_k8_say(char *b, uint32_t w) {                        /* sh1_k8 */
    uint32_t n = 0;                                                      /* sh1_k8 */
    n = pcx_k8_cat(b, n, "BOX-PCI: passed over: controller=00:"); n = pcx_k8_dec(b, n, (w >> 24) & 0xFFu); n = pcx_k8_cat(b, n, ".");   /* sh1_k8 */
    n = pcx_k8_dec(b, n, (w >> 16) & 0xFFu); n = pcx_k8_cat(b, n, " class=0x"); n = pcx_k8_hex(b, n, 0x0C0330u, 6); n = pcx_k8_cat(b, n, " command=0x"); n = pcx_k8_hex(b, n, w & 0xFFFFu, 4);   /* sh1_k8 */
    n = pcx_k8_cat(b, n, " (its memory decode is off, so it cannot answer; the box reads on and never turns it on)\n"); b[n] = 0;   /* sh1_k8 */
    return n;                                                            /* sh1_k8 */
}                                                                        /* sh1_k8 */
#endif                                                                   /* sh1_k8 */
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
#define PCX_K11_PAGES 5u                                                 /* sh1_k11: the further pages (past the BAR's first) the walk may map: the bound for the length of a list (archi :11383) */
/* sh1_k11: THE PURE STEP of the walk of the controller's list of further registers. Inputs: the byte offset of a header, its word (w0) and word 2 of the capability (w2: read only where the id is 2, else 0).
 * sh1_k11: Outputs: *next, the byte offset of the next header, 0 where this one is the last (its next field is 0); *end, raised to the furthest byte this capability names. The end is: a legacy-support
 * sh1_k11: capability (id 1) its two words; a supported-protocol capability (id 2) its four words and its speed words (their count in bits 31:28 of word 2); a debug capability (id 10) its control word, 0x20
 * sh1_k11: bytes after its header (the driver's use of it is not in the kept source: the limit is named); a capability of any other kind its header alone. Nothing is read or written here. */
static void pcx_k11_step(uint32_t off, uint32_t w0, uint32_t w2, uint32_t *next, uint32_t *end) {   /* sh1_k11 */
    uint32_t id = w0 & 0xFFu, nx = (w0 >> 8) & 0xFFu, e = off + 4u;      /* sh1_k11 */
    if (id == 1u) { e = off + 8u; } else if (id == 2u) { e = off + 16u + 4u * (w2 >> 28); } else if (id == 10u) { e = off + 0x24u; }   /* sh1_k11 */
    if (e > *end) { *end = e; }                                          /* sh1_k11 */
    *next = nx ? off + 4u * nx : 0u;                                     /* sh1_k11 */
}                                                                        /* sh1_k11 */
/* sh1_k11: THE WINDOW'S SIZE where the list's end lies past it: the smallest power of two that covers the end (the size held already covers the footprint); and the one refusal the widening can raise, a BAR not aligned to the widened size. Returns 0 or the reason. */
static const char *pcx_k11_fit(struct pcx *x) {                          /* sh1_k11 */
    uint64_t s = x->k11end > x->size ? pcx_size_of(x->k11end) : x->size;   /* sh1_k11 */
    x->k11w = (uint8_t)(s != x->size); x->size = s;                      /* sh1_k11 */
    return (x->k11w && (x->bar & (x->size - 1ull))) ? "the list of further registers cannot be read: the BAR is not aligned to it" : 0;   /* sh1_k11 */
}                                                                        /* sh1_k11 */
/* sh1_k11: the start line names the list where its end lies past the footprint */
static int pcx_k11_named(uint64_t foot, uint32_t end) { return end > foot; }   /* sh1_k11 */
/* sh1_k11: the text of that line, into a buffer of at least 160 bytes; returns its length. */
static uint32_t pcx_k11_cat(char *b, uint32_t n, const char *s) { while (*s) { b[n++] = *s++; } return n; }   /* sh1_k11 */
static uint32_t pcx_k11_num(char *b, uint32_t n, uint32_t v, uint32_t base) { char t[10]; uint32_t k = 0; do { t[k++] = "0123456789abcdef"[v % base]; v /= base; } while (v); while (k) { b[n++] = t[--k]; } return n; }   /* sh1_k11 */
static uint32_t pcx_k11_say(char *b, uint32_t first, uint32_t n, uint32_t end) {   /* sh1_k11 */
    uint32_t k = 0;                                                      /* sh1_k11 */
    k = pcx_k11_cat(b, k, "BOX-PCI-LIST: first=0x"); k = pcx_k11_num(b, k, first, 16u); k = pcx_k11_cat(b, k, " headers="); k = pcx_k11_num(b, k, n, 10u);   /* sh1_k11 */
    k = pcx_k11_cat(b, k, " end=0x"); k = pcx_k11_num(b, k, end, 16u); k = pcx_k11_cat(b, k, " (the window covers the controller's list of further registers, read to its end)\n"); b[k] = 0;   /* sh1_k11 */
    return k;                                                            /* sh1_k11 */
}                                                                        /* sh1_k11 */
#endif                                                                   /* sh1_k11 */
/* PCX-PURE:END */
static inline void pcx_outl(uint16_t port, uint32_t v) { __asm__ volatile("outl %0, %1" : : "a"(v), "Nd"(port)); }
static inline uint32_t pcx_inl(uint16_t port) { uint32_t r; __asm__ volatile("inl %1, %0" : "=a"(r) : "Nd"(port)); return r; }
/* one dword of the REAL configuration space of bus 0: the box's ONLY port write in this region is the address latch below, for this read */
static uint32_t pcx_cr(uint32_t d, uint32_t f, uint32_t off) {
    pcx_outl(0xCF8, 0x80000000u | (d << 11) | (f << 8) | (off & 0xFCu));
    return pcx_inl(0xCFC);
}
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
/* sh1_k8: THE SCAN READS ON. x holds the first class match (the scan's own loop took it by its class alone). Its command register and each later match's are READ (pcx_cr: the address latch is the
 * sh1_k8: only write) and the scan goes on in device order by its own rules, until the pick (pcx_k8_pick) finds a match whose memory decode is on. That one becomes x->dev and x->fn; the matches
 * sh1_k8: before it are kept in x->k8w, passed over. Returns 1 where every match was passed over: x then holds the first one's place, seen, and the reason, and the scan stops there (nothing is mapped). */
static int pcx_k8_scan(struct pcx *x) {                                  /* sh1_k8 */
    uint32_t w[PCX_K8_N], nm = 0, more = 0, d = x->dev, f = x->fn;       /* sh1_k8: the matches held; the count of matches past the eighth; the place of the match in hand */
    int ix = -1;                                                         /* sh1_k8 */
    for (;;) {                                                           /* sh1_k8 */
        if (nm < PCX_K8_N) { w[nm++] = (d << 24) | (f << 16) | (pcx_cr(d, f, 4) & 0xFFFFu); ix = pcx_k8_pick(w, nm); if (ix >= 0) { break; } } else { more++; }   /* sh1_k8: a match: its command register is READ and the pick looks at it */
        uint32_t nd = d, nf = f + 1u; int hit = 0;                       /* sh1_k8: the next function by the scan's own rules */
        if (f == 0u && !((pcx_cr(d, 0, 0xC) >> 16) & 0x80u)) { nd = d + 1u; nf = 0; }   /* sh1_k8: the match stood at function 0 of a device with no multifunction bit: read on at the next device */
        for (; nd < 32u && !hit; nd++, nf = 0) {                         /* sh1_k8 */
            for (; nf < 8u; nf++) {                                      /* sh1_k8 */
                if ((pcx_cr(nd, nf, 0) & 0xFFFFu) == 0xFFFFu) { if (nf == 0) { break; } continue; }   /* sh1_k8 */
                if ((pcx_cr(nd, nf, 8) >> 8) == PCX_CLS_XHCI) { hit = 1; d = nd; f = nf; break; }   /* sh1_k8 */
                if (nf == 0 && !((pcx_cr(nd, nf, 0xC) >> 16) & 0x80u)) { break; }   /* sh1_k8 */
            }                                                            /* sh1_k8 */
        }                                                                /* sh1_k8 */
        if (!hit) { break; }                                             /* sh1_k8: the bus is read to its end */
    }                                                                    /* sh1_k8 */
    uint32_t po = ix >= 0 ? (uint32_t)ix : nm;                           /* sh1_k8: the matches before the one taken, or all of them */
    for (uint32_t i = 0; i < po; i++) { x->k8w[i] = w[i]; }              /* sh1_k8 */
    x->k8n = (uint8_t)po; x->k8more = (uint8_t)(more > 255u ? 255u : more);   /* sh1_k8 */
    if (ix >= 0) { x->dev = (uint8_t)(w[ix] >> 24); x->fn = (uint8_t)((w[ix] >> 16) & 0xFFu); return 0; }   /* sh1_k8: the first that answers is the one presented, by every check of pcx_reach */
    x->seen = 1; x->nvme = 0; x->id_ct = pcx_cr(x->dev, x->fn, 0); x->cls_ct = pcx_cr(x->dev, x->fn, 8) >> 8;   /* sh1_k8: every match is passed over: the first one's place, found, not presented */
    x->why = "no USB controller answers: every one found is passed over, its memory decode off";   /* sh1_k8 */
    return 1;                                                            /* sh1_k8 */
}                                                                        /* sh1_k8 */
#endif                                                                   /* sh1_k8 */
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
/* sh1_k11: THE REAL MAP AND THE REAL READ that the walk is given (the host drives the walk with its own): one page of the BAR by its own call, and one word of a page. No write. */
static uint64_t pcx_k11_map(uint64_t phys) { return vmm_map_device(phys, 0x1000ull, DEV_UC); }   /* sh1_k11 */
static uint32_t pcx_k11_rd(uint64_t va, uint32_t off) { return *(volatile uint32_t *)(uintptr_t)(va + off); }   /* sh1_k11 */
/* sh1_k11: THE WALK of the controller's list of further registers, BY READS ONLY. hcc is HCCPARAMS1: its bits 31:16 name the first header in dwords. It goes by each header's 'next' (bits 15:8, in dwords), strictly forward,
 * sh1_k11: reading each header word and, of a supported-protocol capability (id 2), word 2 (the speed-word count); the step (pcx_k11_step) gives the next header and the list's end. Each page it reads is mapped once and by
 * sh1_k11: its own call, mp (the first page is the one the box holds, x->va); a sixth further page is the bound. Its reads and maps come through mp and rd. Returns 0, with k11first, k11end and k11n set (all 0 where hcc names no
 * sh1_k11: list), or the reason the list cannot be read to its end: a header that reads all-ones, an offset past 2 MiB, more than five further pages, a page the body cannot map. */
static const char *pcx_k11_walk(struct pcx *x, uint32_t hcc, uint64_t (*mp)(uint64_t), uint32_t (*rd)(uint64_t, uint32_t)) {   /* sh1_k11 */
    uint64_t pv[1u + PCX_K11_PAGES]; uint32_t pn[1u + PCX_K11_PAGES], np = 1u;   /* sh1_k11: the pages held (their addresses, their numbers); the first is the box's */
    uint32_t off = (hcc >> 16) << 2, first = off, end = 0, nh = 0, w[2], nxt = 0;   /* sh1_k11 */
    x->k11first = 0; x->k11end = 0; x->k11n = 0;                         /* sh1_k11 */
    if (hcc == 0xFFFFFFFFu) { return "the list of further registers cannot be read: a header reads all-ones"; }   /* sh1_k11 */
    if (off == 0u) { return 0; }                                         /* sh1_k11: HCCPARAMS1 names no list */
    pv[0] = x->va; pn[0] = 0u;                                           /* sh1_k11 */
    for (;;) {                                                           /* sh1_k11 */
        uint32_t want = 1u, got; w[1] = 0u;                              /* sh1_k11: the words wanted of this header: its own, and word 2 where its id is 2 */
        for (got = 0u; got < want; got++) {                              /* sh1_k11 */
            uint32_t o = off + (got ? 8u : 0u), k = 0u;                  /* sh1_k11: the byte of the word wanted */
            if (o + 4u > 0x200000u) { return "the list of further registers cannot be read: next passes 2 MiB"; }   /* sh1_k11 */
            while (k < np && pn[k] != (o >> 12)) { k++; }                /* sh1_k11: its page, where held */
            if (k == np) {                                               /* sh1_k11: a page not held: by its own call */
                uint64_t v;                                              /* sh1_k11 */
                if (np > PCX_K11_PAGES) { return "the list of further registers cannot be read: more than five further pages"; }   /* sh1_k11 */
                v = mp(x->bar + ((uint64_t)(o >> 12) << 12));            /* sh1_k11 */
                if (v == 0u) { return "the list of further registers cannot be read: a page cannot be mapped"; }   /* sh1_k11 */
                pn[np] = o >> 12; pv[np] = v; np++;                      /* sh1_k11 */
            }                                                            /* sh1_k11 */
            w[got] = rd(pv[k], o & 0xFFFu);                              /* sh1_k11 */
            if (w[got] == 0xFFFFFFFFu) { return "the list of further registers cannot be read: a header reads all-ones"; }   /* sh1_k11 */
            if (got == 0u && (w[0] & 0xFFu) == 2u) { want = 2u; }        /* sh1_k11 */
        }                                                                /* sh1_k11 */
        pcx_k11_step(off, w[0], w[1], &nxt, &end); nh++;                 /* sh1_k11 */
        if (nxt == 0u) { break; }                                        /* sh1_k11: the last header */
        off = nxt;                                                       /* sh1_k11: strictly forward: a next field of 0 ends the list, any other moves the offset on */
    }                                                                    /* sh1_k11 */
    x->k11first = first; x->k11end = end; x->k11n = nh;                  /* sh1_k11 */
    return 0;                                                            /* sh1_k11 */
}                                                                        /* sh1_k11 */
#endif                                                                   /* sh1_k11 */
/* one guest access to ports 0xCF8-0xCFF while a bus is presented; reads set *rv */
static void pcx_io(struct lnx *L, uint32_t port, uint32_t size, int in, uint32_t wval, uint32_t *rv) {
    struct pcx *x = &L->pcx;
    uint32_t mask = (size == 4u) ? 0xFFFFFFFFu : (size == 2u) ? 0xFFFFu : 0xFFu;
    uint32_t k = port - 0xCF8u;
    if (k < 4u) {                                                         /* the address latch: the guest's, never the real one's */
        uint32_t sh = 8u * k;
        if (in) { *rv = (x->addr >> sh) & mask; } else { x->addr = (x->addr & ~(mask << sh)) | ((wval & mask) << sh); }
        return;
    }
    uint32_t kk = k - 4u;
    if (in) { *rv = mask; }                                               /* the default of a function that is not there: all-ones */
    uint32_t dev = (x->addr >> 11) & 31u, fn = (x->addr >> 8) & 7u, reg = (x->addr & 0xFCu) + kk;
    int on_bus0 = (x->addr & 0x80000000u) && ((x->addr >> 16) & 0xFFu) == 0u;
    struct pcx *c = (on_bus0 && dev == x->dev && fn == x->fn) ? x : (on_bus0 && L->pcn.present && dev == L->pcn.dev && fn == L->pcn.fn) ? &L->pcn : 0;   /* C9-P3m1: the function the guest addressed: the first, the second, or neither */
    int on_hb = on_bus0 && dev == 0u && fn == 0u && x->bridge;
    if (on_hb) {                                                          /* the host bridge: its real header, read only */
        if (in) { uint32_t v = 0; for (uint32_t b = 0; b < size; b++) { v |= (uint32_t)(reg + b > 255u ? 0xFFu : x->hb[reg + b]) << (8u * b); } *rv = v; x->n_hb_rd++; }
        else { x->n_hb_wr++; }
        return;
    }
    if (!c) { if (in) { x->n_ot_rd++; } else { x->n_ot_wr++; } return; }
    if (in) {
        uint32_t v = 0;
        for (uint32_t b = 0; b < size; b++) { v |= (uint32_t)pcx_ct_byte(c, reg + b) << (8u * b); }
        *rv = v; c->n_ct_rd++;
        return;
    }
    c->n_ct_wr++;                                                         /* a write lands in the SHADOW or is dropped: it is never sent to the device */
    pcx_cfg_write(c, reg, size, wval & mask);
}
/* THE REACH, taken BEFORE the box counts its pool (BOX-POOL): scan the REAL bus 0 for the controller, read its ids and BAR0, reach its registers
 * through C9 P3i's vmm_map_device (the two table frames of that map are the BODY's, kept for its life, so they must not be counted as the box's)
 * and derive the BAR's size. Everything here is a READ of the real device. Silent: pcx_report prints what it found. */
static void pcx_reach(struct pcx *x, uint32_t cls) {            /* C9-P3m1: the class to find (PCX_CLS_XHCI, then PCX_CLS_NVME), one reach each */
    int found = 0;
    for (uint32_t d = 0; d < 32u && !found; d++) {
        for (uint32_t f = 0; f < 8u; f++) {
            if ((pcx_cr(d, f, 0) & 0xFFFFu) == 0xFFFFu) { if (f == 0) { break; } continue; }
            if ((pcx_cr(d, f, 8) >> 8) == cls) { found = 1; x->dev = (uint8_t)d; x->fn = (uint8_t)f; break; }
            if (f == 0 && !((pcx_cr(d, f, 0xC) >> 16) & 0x80u)) { break; }
        }
    }
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
    if (found && cls == PCX_CLS_XHCI && pcx_k8_scan(x)) { return; }      /* sh1_k8: a USB controller whose memory decode is off is passed over by a read and the scan reads on; where none answers, nothing is mapped */
#endif                                                                   /* sh1_k8 */
    if (!found) { return; }                                               /* no controller: nothing is presented and nothing is printed */
    x->seen = 1; x->nvme = (cls == PCX_CLS_NVME);
    x->id_ct = pcx_cr(x->dev, x->fn, 0); x->cls_ct = pcx_cr(x->dev, x->fn, 8) >> 8;
    x->id_hb = pcx_cr(0, 0, 0); x->cls_hb = pcx_cr(0, 0, 8) >> 8;
    if (x->dev == 0u && x->fn == 0u) { x->why = "the controller stands at 00:00.0, the host bridge's slot"; return; }
    if ((x->id_hb & 0xFFFFu) == 0xFFFFu) { x->why = "no function at 00:00.0 to read a host bridge's header from"; return; }
    if ((x->cls_hb >> 8) != 0x0600u) { x->why = "the function at 00:00.0 is not a host bridge (class 0x06 subclass 0x00)"; return; }
    uint32_t lo = pcx_cr(x->dev, x->fn, 0x10), hi = 0;
    if (lo & 1u) { x->why = "BAR0 is an I/O BAR"; return; }
    uint32_t type = (lo >> 1) & 3u;
    if (type == 2u) { hi = pcx_cr(x->dev, x->fn, 0x14); } else if (type != 0u) { x->why = "BAR0 is a memory BAR of neither 32 nor 64 bits"; return; }
    x->lo0 = lo; x->hi0 = hi; x->typebits = (uint8_t)(lo & 0xFu); x->cmd0 = pcx_cr(x->dev, x->fn, 4) & 0xFFFFu;
    x->bar = ((uint64_t)hi << 32) | (lo & ~0xFull);
    if (x->bar == 0) { x->why = "BAR0 is unassigned"; return; }
    x->va = vmm_map_device(x->bar, 0x1000ull, DEV_UC);                    /* C9 P3i: the body's uncached reach (read only here) */
    if (x->va == 0) { x->why = "the body could not reach the controller's registers (vmm_map_device refused; its reason is printed above)"; return; }
    volatile uint32_t *r = (volatile uint32_t *)(uintptr_t)x->va;
    uint32_t c0 = r[0];
    x->caplen = pcx_caplen_of(cls, c0);                                   /* C9-P3m1: an NVM Express controller's registers start at offset 0 */
    if (c0 == 0xFFFFFFFFu || (!x->nvme && x->caplen < 0x20u)) { x->why = "the capability registers read all-ones or short: the controller's memory decode is off (a finding, never a reason to write)"; return; }
    x->foot = pcx_foot_of(cls, c0, r[1], r[5], r[6]);
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
    if (cls == PCX_CLS_XHCI) { const char *w11 = pcx_k11_walk(x, r[4], pcx_k11_map, pcx_k11_rd); if (w11) { x->why = w11; return; } }   /* sh1_k11: the xHCI's list of further registers is read to its end by reads only; where it cannot be, the controller is not presented and the reason is named */
#endif                                                                   /* sh1_k11 */
    x->size = pcx_size_of(x->foot);
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
    { const char *f11 = pcx_k11_fit(x); if (f11) { x->why = f11; return; } }   /* sh1_k11: the window's size covers the list's end (the smallest power of two over both); a BAR not aligned to it is refused with the reason named */
#endif                                                                   /* sh1_k11 */
    if (x->size > 0x200000ull) { x->why = "the derived BAR size is over 2 MiB: more than one page table"; return; }
    if (x->bar & (x->size - 1ull)) { x->why = "BAR0 is not aligned to its derived size"; return; }
}
/* the env the box's walk runs in: the box's own tables, read and written through the direct map, and its frames (C9-P3m3) */
static uint64_t pcx_env_rd(const void *c, uint64_t t, uint32_t i) { (void)c; return ((const uint64_t *)phys_to_virt(t))[i]; }
static void pcx_env_wr(const void *c, uint64_t t, uint32_t i, uint64_t v) { (void)c; ((uint64_t *)phys_to_virt(t))[i] = v; }
static uint64_t pcx_env_alloc(const void *c) { (void)c; return fr_new(); }
static void pcx_env_of(struct pcx_env *e, const struct lnx *L) {
    e->rd = pcx_env_rd; e->wr = pcx_env_wr; e->alloc = pcx_env_alloc; e->ctx = 0; e->pdpt0 = box.pdpt; e->pd3 = L->pd3;
}
/* THE PRESENTATION, with the box's frames: the window's tables (the one rule, pcx_build), the two header snapshots (reads of the real configuration space), the leaves. */
static void pcx_present(struct lnx *L, uint64_t *pml4, uint64_t *pdpt) {
    struct pcx *x = &L->pcx;
    struct pcx_env e;
    (void)pml4; (void)pdpt;                                               /* C9-P3m3: the walk reaches the box's PDPT by its frame; no PML4 slot but 0 is built */
    if (!x->seen || x->why) { return; }
    pcx_env_of(&e, L);
    if (!pcx_build(&e, x, 0)) { return; }                                 /* the tables, the frames and the leaves, by the one rule */
    for (uint32_t o = 0; o < 256u; o += 4u) { wr32(x->hb, o, pcx_cr(0, 0, o)); wr32(x->cx, o, pcx_cr(x->dev, x->fn, o)); }
    pcx_shape(x);                                                         /* the capability list is HIDDEN: pointer 0, status bit 4 clear */
    x->bridge = 1;
#ifdef PLANT_BOX_NO_HOSTBRIDGE
    x->bridge = 0;                                                        /* PLANT: no host bridge is presented */
#endif
    volatile uint32_t *op = (volatile uint32_t *)(uintptr_t)(x->va + x->caplen);
    x->usbcmd0 = op[0]; x->usbsts0 = op[1];
    x->present = 1;
}
/* C9-P3m1: THE SECOND FUNCTION, after the first's window is built and the line is decided (dvx_wire): the NVM Express controller, presented only when the one
 * wired line is its own (pcx_second_why). C9-P3m3: its window's tables are derived from where its BAR0 lies by the one rule (pcx_build), sharing the first function's page
 * table when the 2 MiB is the same and taking up to two frames of its own (a page directory, a page table) otherwise; free_all returns them. */
static void pcx_present_second(struct lnx *L) {
    struct pcx *x = &L->pcn;
    const struct pcx *f = &L->pcx;
    if (!f->seen || !x->seen || x->why) { return; }
    if (!f->present) { x->why = "the first function is not presented: the bus the guest sees is its own"; return; }
    for (uint32_t o = 0; o < 256u; o += 4u) { wr32(x->cx, o, pcx_cr(x->dev, x->fn, o)); }   /* the header snapshot: a READ of the real configuration space */
    x->gated = 1; x->rline = x->cx[0x3C]; x->wline = L->dv.wired ? L->dv.line : 0u;
#ifdef PLANT_BOX_SECOND_UNWIRED                                           /* PLANT_BOX_SECOND_UNWIRED drops the check: presented whatever its line, the walk's Q4 shape */
    (void)pcx_second_why(L->dv.wired, L->dv.line, x->rline, x->cx[0x3D]);
#else
    x->why = pcx_second_why(L->dv.wired, L->dv.line, x->rline, x->cx[0x3D]);
    if (x->why) { return; }
#endif
    struct pcx_env e;
    pcx_env_of(&e, L);
    if (!pcx_build(&e, x, f)) { return; }                                 /* C9-P3m3: the one rule: this function's tables from where its BAR0 lies (0 to 2 frames of its own) */
    pcx_shape(x);                                                         /* the capability list is HIDDEN: pointer 0, status bit 4 clear */
    x->bridge = f->bridge;
    volatile uint32_t *op = (volatile uint32_t *)(uintptr_t)x->va;
    x->usbcmd0 = op[5]; x->usbsts0 = op[7];                               /* the NVM Express CC (0x14) and CSTS (0x1C), read */
    x->present = 1;
}
static void pcx_regs(const struct pcx *x, const char *when) {
    volatile uint32_t *op = (volatile uint32_t *)(uintptr_t)(x->va + x->caplen);
    serial_puts("BOX-PCI-REGS: when="); serial_puts(when);
    serial_puts(" real-command="); put_hex(pcx_cr(x->dev, x->fn, 4) & 0xFFFFu);
    serial_puts(" real-BAR0="); put_hex(((uint64_t)pcx_cr(x->dev, x->fn, 0x14) << 32) | pcx_cr(x->dev, x->fn, 0x10));
    if (x->nvme) { serial_puts(" CC="); put_hex(op[5]); serial_puts(" CSTS="); put_hex(op[7]); }
    else { serial_puts(" USBCMD="); put_hex(op[0]); serial_puts(" USBSTS="); put_hex(op[1]); }
    serial_puts("\n");
}
/* the leaves of the function's own window, counted in the table that holds them (its own, or the first function's) */
static uint64_t pcx_leaves(const struct pcx *x, uint64_t pt) {
    uint64_t n = 0, *pt_t = (uint64_t *)phys_to_virt(pt);
    for (uint64_t o = 0; o < x->size; o += 0x1000ull) { if (pt_t[((x->bar + o) >> 12) & 511u] & 7u) { n++; } }
    return n;
}
/* before the guest runs: what was found and what is presented, one function at a time (nothing is printed when no function of the class was found) */
static void pcx_report_one(const struct lnx *L, const struct pcx *x) {
    if (!x->seen && x == &L->pcx) { sh1_k9_keep(2, "no USB controller on bus 0"); }   /* sh1_k9 */
    if (!x->seen) { return; }
    if (!x->present) {
        if (!x->nvme) { sh1_k9_keep(2, x->why ? x->why : "unknown"); }   /* sh1_k9 */
        serial_puts("BOX-PCI: not presented: "); serial_puts(x->why ? x->why : "unknown"); serial_puts(" (the answer is all-ones, as before)");
        if (x->nvme) {                                                    /* C9-P3m1: the second function names its slot, and the two lines when the gate compared them */
            serial_puts(" function=00:"); put_dec64(x->dev); serial_puts("."); put_dec64(x->fn); serial_puts(" class="); put_hex(x->cls_ct);
            if (x->gated) { serial_puts(" real-interrupt-line="); put_dec64(x->rline); serial_puts(" wired-line="); if (x->wline) { put_dec64(x->wline); } else { serial_puts("none"); } }
        }
        serial_puts("\n");
        return;
    }
    serial_puts("BOX-PCI: host-bridge="); serial_puts(x->bridge ? "00:00.0" : "NONE"); serial_puts(" id="); put_hex(x->id_hb);
    serial_puts(" class="); put_hex(x->cls_hb); serial_puts(" controller=00:"); put_dec64(x->dev); serial_puts("."); put_dec64(x->fn);
    serial_puts(" id="); put_hex(x->id_ct); serial_puts(" class="); put_hex(x->cls_ct);
    serial_puts(" capabilities=hidden (pointer 0, status bit 4 clear) writes=shadow-only\n");
#ifndef PLANT_SH1_K11_OFF                                                /* sh1_k11 */
    if (pcx_k11_named(x->foot, x->k11end)) { char b11[160]; pcx_k11_say(b11, x->k11first, x->k11n, x->k11end); serial_puts(b11); }   /* sh1_k11: where the list's end lies past the footprint: one line, between the present line and the window's */
#endif                                                                   /* sh1_k11 */
    uint64_t nleaf = pcx_leaves(x, x->shared ? L->pcx.pt : x->pt);
    serial_puts("BOX-PCI-WINDOW: BAR0="); put_hex(x->bar); serial_puts(" size="); put_hex(x->size);
    serial_puts(" (derived: capability registers' footprint "); put_hex(x->foot); serial_puts(" rounded up to a power of two; a lower bound) leaves="); put_dec64(nleaf);
    serial_puts(" of 4 KiB, read+write, memory type 0 (uncacheable), guest-physical = host-physical; pml4["); put_dec64((x->bar >> 39) & 511u);
    serial_puts("] pdpt["); put_dec64((x->bar >> 30) & 511u); serial_puts("] pd["); put_dec64((x->bar >> 21) & 511u);
    serial_puts("] tables="); serial_puts(pcx_tables_word(x->k3, x->k2)); serial_puts("\n");   /* C9-P3m3: the words come from the derivation's own kinds */
    serial_puts("BOX-PCI-IRQ: slot=00:"); put_dec64(x->dev); serial_puts("."); put_dec64(x->fn);
    serial_puts(" shadow interrupt-line byte="); put_dec64(x->cx[0x3C]); serial_puts(" pin="); put_dec64(x->cx[0x3D]); serial_puts("\n");   /* C9-P3m1: what the guest will read */
    serial_puts("BOX-PCI-REGS: when=before-guest real-command="); put_hex(x->cmd0); serial_puts(" real-BAR0="); put_hex(((uint64_t)x->hi0 << 32) | x->lo0);
    if (x->nvme) { serial_puts(" CC="); put_hex(x->usbcmd0); serial_puts(" CSTS="); put_hex(x->usbsts0); }
    else { serial_puts(" USBCMD="); put_hex(x->usbcmd0); serial_puts(" USBSTS="); put_hex(x->usbsts0); }
    serial_puts("\n");
}
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
/* sh1_k8: one line for each controller passed over, before the present line; nothing where none was passed over */
static void pcx_k8_report(const struct pcx *x) {                         /* sh1_k8 */
    char b[224];                                                         /* sh1_k8 */
    for (uint32_t i = 0; i < x->k8n && i < PCX_K8_N; i++) { pcx_k8_say(b, x->k8w[i]); serial_puts(b); }   /* sh1_k8 */
    if (x->k8more) { serial_puts("BOX-PCI: passed over: "); put_dec64(x->k8more); serial_puts(" more USB controllers found past the eighth, not named and never taken\n"); }   /* sh1_k8 */
}                                                                        /* sh1_k8 */
#endif                                                                   /* sh1_k8 */
static void pcx_report(struct lnx *L) {
#ifndef PLANT_SH1_K8_OFF                                                 /* sh1_k8 */
    pcx_k8_report(&L->pcx);                                              /* sh1_k8: each controller passed over is named at the box's start, before the one presented */
#endif                                                                   /* sh1_k8 */
    pcx_report_one(L, &L->pcx);
    if (L->pcx.seen) { pcx_report_one(L, &L->pcn); }                      /* C9-P3m1: a lone NVM Express controller (no first function) is not reported: nothing changes there */
}
/* the end report: the device's registers again (READ), and the guest's configuration traffic by target */
static void pcx_final_one(const struct pcx *x) {
    if (!x->present) { return; }
    pcx_regs(x, "after-guest");
    serial_puts("BOX-PCI-END: config-reads(controller)="); put_dec64(x->n_ct_rd); serial_puts(" config-writes(controller, into the shadow)="); put_dec64(x->n_ct_wr);
    serial_puts(" bridge-reads="); put_dec64(x->n_hb_rd); serial_puts(" bridge-writes(dropped)="); put_dec64(x->n_hb_wr);
    serial_puts(" other-reads(all-ones)="); put_dec64(x->n_ot_rd); serial_puts(" other-writes(dropped)="); put_dec64(x->n_ot_wr);
    serial_puts(" shadow-BAR0="); put_hex(((uint64_t)rd32(x->cx, 0x14) << 32) | rd32(x->cx, 0x10));
    serial_puts(" shadow-command="); put_hex((uint32_t)x->cx[4] | ((uint32_t)x->cx[5] << 8)); serial_puts("\n");
}
static void pcx_final(struct lnx *L) {
    pcx_final_one(&L->pcx);
    pcx_final_one(&L->pcn);
}
/* C9-P3k END */

/* ── an I/O instruction: the declared ports are served by their class, every other port is REFUSED ──── */
static int on_io_lnx(struct lnx *L) {
    uint64_t q = vx_vmread(F_EXIT_QUAL);
    uint32_t port = (uint32_t)(q >> 16) & 0xFFFFu;
    uint32_t size = (uint32_t)(q & 7u) + 1u;
    int in  = (int)((q >> 3) & 1u);
    int str = (int)((q >> 4) & 1u);
    uint64_t mask = (size == 1u) ? 0xFFull : (size == 2u) ? 0xFFFFull : 0xFFFFFFFFull;
    uint64_t rax = box.g.r[0];
    uint32_t dir = in ? 1u : 0u;
    if (str) {                                   /* INS/OUTS: not emulated, the guest is stopped */
        row_add(R_IO, port, dir, size, 0, V_REFUSED);
        L->stopmsg = "I/O instruction refused";
        return 1;
    }
    if (g_guest_standing && port == SH1_P5K_KEY_PORT && !in && size == 4u) { return box_p5k_key(L, rax); }   /* sh1_p5k */
    int cls = -1;
    for (uint32_t i = 0; i < sizeof(box_ports) / sizeof(box_ports[0]); i++) {
        if (port >= box_ports[i].lo && port <= box_ports[i].hi) { cls = box_ports[i].cls; break; }
    }
#ifdef PLANT_BOX_SERVE_ALL
    if (cls < 0) { cls = CL_DELAY; }             /* PLANT: every port is served, the way a default would */
#endif
    if (cls < 0) {                               /* UNDECLARED: REFUSED, one full row each */
        if (in) { box.g.r[0] = (size == 4u) ? mask : (rax | mask); row_add(R_IO, port, 1u, size, mask, V_REFUSED); }
        else { row_add(R_IO, port, 0u, size, rax & mask, V_REFUSED); }
        lnx_skip();
        return 0;
    }
    uint64_t val = 0;
    uint32_t verdict = V_SERVED;
    /* C9-P3k BEGIN: a presented bus answers the PCI class; with none, the landed answer (all-ones read, write dropped) with the landed verdict */
    if (cls == CL_PCI && L->pcx.present) {
        uint32_t v = 0;
        pcx_io(L, port, size, in, (uint32_t)(rax & mask), &v);
        if (in) { val = v; box.g.r[0] = (size == 4u) ? v : ((rax & ~mask) | v); } else { val = rax & mask; }
    } else if (cls == CL_PCI) {
        verdict = V_REFUSED;
        if (in) { val = mask; box.g.r[0] = (size == 4u) ? mask : (rax | mask); } else { val = rax & mask; }
    } else
    /* C9-P3k END */
    if (cl_kind[cls] == KD_REFUSED) {            /* declared, no device behind it: the native answer */
        verdict = V_REFUSED;
        if (in) { val = mask; box.g.r[0] = (size == 4u) ? mask : (rax | mask); } else { val = rax & mask; }
    } else if (cls == CL_UART) {
        if (in) { val = uart_io(L, port, 1, 0) & mask; box.g.r[0] = (size == 4u) ? val : ((rax & ~mask) | val); }
        else { val = rax & mask; (void)uart_io(L, port, 0, (uint32_t)val); }
    } else if (cls == CL_PIC) {
        struct vpic *p = &L->pic[port >= 0xA0u ? 1 : 0];
        uint8_t isr_m0 = L->pic[0].isr, isr_s0 = L->pic[1].isr;                  /* C9-IP6b: the in-service registers before the guest's access */
        if (in) { val = pic_io(p, port & 1u, 1, 0) & mask; box.g.r[0] = (size == 4u) ? val : ((rax & ~mask) | val); }
        else { val = rax & mask; (void)pic_io(p, port & 1u, 0, (uint32_t)val); }
        if (!in) { dvx_pic_wrote(L, isr_m0, isr_s0); }                              /* C9-IP6b: the controller's end-of-interrupt pair, and the host's line re-armed */
        if (!in) { p3m4e_pic_wrote(L, isr_m0, isr_s0); }                            /* C9-P3m4e */
    } else if (cls == CL_PIT) {
#ifdef PLANT_BOX_PIT_HOST_STAMP
        uint64_t now = vx_rdtsc();           /* PLANT: the 8254 is loaded and read on the HOST's counter, which includes the time the box held the guest stopped (the base line) */
#else
        uint64_t now = vnow(L);              /* the 8254 is loaded and read on the GUEST's clock, the one its edge is tested against (ch0_poll, ch0_next, lnx_arm) */
#endif
        if (in) { val = (port == 0x61u ? p61_read(L, now) : pit_read(L, port, now)) & mask; box.g.r[0] = (size == 4u) ? val : ((rax & ~mask) | val); }
        else { val = rax & mask; if (port == 0x61u) { p61_write(L, (uint32_t)val, now); } else { pit_write(L, port, (uint32_t)val, now); } }
    } else if (cls == CL_CMOS) {
        if (in) {
            if (port == 0x71u) { val = vx_inb(0x71) & mask; } else { val = mask; }
            box.g.r[0] = (size == 4u) ? val : ((rax & ~mask) | val);
        } else {
            val = rax & mask;
            if (port == 0x70u) { L->cmos_idx = (uint8_t)val; vx_outb(0x70, (uint8_t)val); }      /* a write to 0x71 is dropped */
        }
    } else {                                     /* CL_DELAY: a write is dropped; a read has no device */
        if (in) { val = mask; box.g.r[0] = (size == 4u) ? mask : (rax | mask); } else { val = rax & mask; }
    }
    lnx_skip();
    lnx_note((uint32_t)cls, dir, R_IO, port, size, val, verdict);
    return 0;
}

/* sh1_p5k BEGIN P5K_MEASURE ═════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE KEY ROAD's TIME, MEASURED (AWIG-SH1 P5KM; a LAB-ONLY build, the define P5K_MEASURE; with it unset this whole region is cut by the preprocessor and every object is byte for byte as without it). No base line is edited:
 * each counter stands in a wrapper behind a function-like macro of the call's own name, defined AFTER the wrapper, so the one call line of the base reads unchanged and the wrapper calls the real function by name.
 * What it counts, from the first form handed: the forms and the drops (the answer of the hand-over, which the key branch sets aside); the turns by their end (the timer, a handed form, a stop, and the timer with a form at once); the TSC in the
 * box's runs (a pair of reads around each entry), the idle wait's TSC (the body's own idle_ticks, from the first form) and the wall TSC; the calls and takes of the two wakes of the idle wait (dvx_poll's take is the line held 0 to 1;
 * p3m4b_poll has no take of its own: its take is a message vector the host's handler counted during the call); the idle waits and the exits (the body's own counters). It prints one line at forms 50, 100, 150 and 200 and the TSC rate once. */
#ifdef P5K_MEASURE
static uint64_t p5km_on, p5km_forms, p5km_drops, p5km_t_timer, p5km_t_form, p5km_t_stop, p5km_t_other;
static uint64_t p5km_wall0, p5km_run, p5km_idle0, p5km_nidle0, p5km_nexit0;
static uint64_t p5km_dvx_polls, p5km_dvx_takes, p5km_p3_polls, p5km_p3_takes;
static uint64_t p5km_k3_raises, p5km_k3_busy_irr, p5km_k3_busy_isr, p5km_k3_cut, p5km_k3_cut_line, p5km_k3_cut_ext;   /* sh1_k3 */
static uint64_t p5km_k3_wait, p5km_k3_wait_smask, p5km_k3_wait_sserv, p5km_k3_wait_mmask, p5km_k3_wait_mserv, p5km_k3_wait_if, p5km_k3_wait_blk, p5km_k3_wait_act;   /* sh1_k3 */
static uint64_t p5km_k3_next;                                                                                    /* sh1_k3 */
#define SH1_K3_COUNT(W, L, X, BIT) do { if (p5km_on != 0) { if ((W) == 0) { p5km_k3_raises++; } else if ((((volatile const uint32_t *)(uintptr_t)((X)->va + (X)->caplen))[1] & SH1_K3_USBSTS_EINT) != 0) { if (((L)->pic[1].irr & (BIT)) != 0) { p5km_k3_busy_irr++; } else { p5km_k3_busy_isr++; } } } } while (0) /* sh1_k3 */
static void p5km_print(const struct lnx *L) {
    serial_puts("P5K-MEASURE forms="); put_dec64(p5km_forms);
    serial_puts(" drops="); put_dec64(p5km_drops);
    serial_puts(" turns-timer="); put_dec64(p5km_t_timer);
    serial_puts(" turns-form="); put_dec64(p5km_t_form);
    serial_puts(" turns-stop="); put_dec64(p5km_t_stop);
    serial_puts(" turns-other="); put_dec64(p5km_t_other);
    serial_puts(" wall-tsc="); put_dec64(vx_rdtsc() - p5km_wall0);
    serial_puts(" run-tsc="); put_dec64(p5km_run);
    serial_puts(" idle-tsc="); put_dec64(L->idle_ticks - p5km_idle0);
    serial_puts(" dvx-polls="); put_dec64(p5km_dvx_polls);
    serial_puts(" dvx-takes="); put_dec64(p5km_dvx_takes);
    serial_puts(" p3m4b-polls="); put_dec64(p5km_p3_polls);
    serial_puts(" p3m4b-takes="); put_dec64(p5km_p3_takes);
    serial_puts(" idle-waits="); put_dec64(L->nidle - p5km_nidle0);
    serial_puts(" exits="); put_dec64(L->nexit - p5km_nexit0);
    serial_puts(" k3-raises="); put_dec64(p5km_k3_raises);                                                   /* sh1_k3 */
    serial_puts(" k3-busy-irr="); put_dec64(p5km_k3_busy_irr);                                               /* sh1_k3 */
    serial_puts(" k3-busy-isr="); put_dec64(p5km_k3_busy_isr);                                               /* sh1_k3 */
    serial_puts(" k3-cut="); put_dec64(p5km_k3_cut);                                                         /* sh1_k3 */
    serial_puts(" k3-cut-line="); put_dec64(p5km_k3_cut_line);                                               /* sh1_k3 */
    serial_puts(" k3-cut-ext="); put_dec64(p5km_k3_cut_ext);                                                 /* sh1_k3 */
    serial_puts(" k3-wait="); put_dec64(p5km_k3_wait);                                                           /* sh1_k3 */
    serial_puts(" k3-wait-smask="); put_dec64(p5km_k3_wait_smask);                                               /* sh1_k3 */
    serial_puts(" k3-wait-sserv="); put_dec64(p5km_k3_wait_sserv);                                               /* sh1_k3 */
    serial_puts(" k3-wait-mmask="); put_dec64(p5km_k3_wait_mmask);                                               /* sh1_k3 */
    serial_puts(" k3-wait-mserv="); put_dec64(p5km_k3_wait_mserv);                                               /* sh1_k3 */
    serial_puts(" k3-wait-if="); put_dec64(p5km_k3_wait_if);                                                     /* sh1_k3 */
    serial_puts(" k3-wait-blk="); put_dec64(p5km_k3_wait_blk);                                                   /* sh1_k3 */
    serial_puts(" k3-wait-act="); put_dec64(p5km_k3_wait_act);                                                   /* sh1_k3 */
    serial_puts("\n");
}
static uint32_t p5km_hand(uint32_t ev) {
    struct lnx *L = LNX();
    uint32_t r = sh1_p5k_hand(ev);
    if (p5km_on == 0) {
        p5km_on = 1; p5km_wall0 = vx_rdtsc(); p5km_idle0 = L->idle_ticks; p5km_nidle0 = L->nidle; p5km_nexit0 = L->nexit;
        serial_puts("P5K-MEASURE tsc-hz="); put_dec64(L->tsc_hz); serial_puts("\n");
    }
    p5km_forms++;
    if (r == 0) { p5km_drops++; }
    if (p5km_forms % 50u == 0 && p5km_forms <= 200u) { p5km_print(L); }
    return r;
}
#define sh1_p5k_hand(ev) p5km_hand(ev)
static void p5km_dvx_poll(struct lnx *L) {
    uint8_t h0 = L->dv.held;
    dvx_poll(L);
    if (p5km_on != 0) { p5km_dvx_polls++; if (h0 == 0 && L->dv.held != 0) { p5km_dvx_takes++; } }
}
#define dvx_poll(L) p5km_dvx_poll(L)
static void p5km_p3m4b_poll(const struct lnx *L) {
    uint32_t c0 = g_p3m4b_count + g_p3m4b_spur;
    p3m4b_poll(L);
    if (p5km_on != 0) { p5km_p3_polls++; p5km_p3_takes += (uint32_t)(g_p3m4b_count + g_p3m4b_spur - c0); }
}
#define p3m4b_poll(L) p5km_p3m4b_poll(L)
#endif
/* sh1_p5k END */

/* sh1_p5k BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE KEY BRANCH (AWIG-SH1 P5K). A 32-bit OUT to the key port by a standing guest: the event's four bytes are taken from the guest's register BEFORE the instruction is skipped, handed to serve.c, and the exit is noted in
 * the class KEY by its own count and its own one full row (the value field zero). The hand-over ends the box's turn (serve.c sets part A's turn-end request). The branch calls no lnx_note. */
static int box_p5k_key(struct lnx *L, uint64_t rax) {
    uint64_t *cl = sh1_p5k_cls();
    (void)sh1_p5k_hand((uint32_t)rax);
    lnx_skip();
    if (cl[1] == 0) { cl[1] = L->nexit; row_add(R_IO, SH1_P5K_KEY_PORT, 0u, 4u, 0, V_SERVED); }
    else { cl[0]++; box.served++; }
    return 0;
}
/* sh1_p5k END */

/* ── a guest-physical access the RAM does not cover: the declared window, or the end of the guest ──── */
static inline void vx_invept(uint64_t type, uint64_t eptp) {
    struct { uint64_t eptp, zero; } d = { eptp, 0 };
    __asm__ volatile("invept %0, %1" : : "m"(d), "r"(type) : "cc", "memory");
}
static int on_ept_lnx(struct lnx *L) {
    uint64_t gpa = vx_vmread(F_GUEST_PHYS);
    uint64_t q = vx_vmread(F_EXIT_QUAL);
    int wr = (q & 2u) != 0, fetch = (q & 4u) != 0;
    uint64_t *pt = 0;
    if (gpa >= LNX_LAPIC_GPA && gpa < LNX_LAPIC_GPA + 0x1000ull) {
        pt = (uint64_t *)phys_to_virt(L->pt3);
#ifdef PLANT_BOX_NO_LAPIC
        pt = 0;                                  /* PLANT: the window is not declared */
#endif
    }
#ifdef PLANT_BOX_SERVE_ALL
    if (pt == 0 && !fetch && (gpa >> 30) == 3u) {   /* PLANT: any address in the 3-4 GiB range is served by a default page */
        if (L->ptx == 0) { L->ptx = fr_new(); }
        if (L->ptx != 0) {
            uint64_t *pd3 = (uint64_t *)phys_to_virt(L->pd3);
            uint32_t i2 = (uint32_t)((gpa >> 21) & 511u);
            if (!(pd3[i2] & 1u)) { pd3[i2] = L->ptx | 7u; }
            pt = (uint64_t *)phys_to_virt(L->ptx);
        }
    }
#endif
    if (pt != 0 && !fetch) {
        uint32_t i1 = (uint32_t)((gpa >> 12) & 511u);
        pt[i1] = wr ? (L->sink | LNX_EPT_RW_WB) : (L->ones | LNX_EPT_R_WB);   /* writes: a shared sink; reads: a shared all-ones page */
        if (wr) { vx_invept(L->invept_type, L->eptp); }                       /* a permission change on a mapped page */
        lnx_note(CL_LAPIC, wr ? 0u : 1u, R_EPT_VIOL, gpa, 4u, 0, V_SERVED);
        return 0;
    }
    row_add(R_EPT_VIOL, gpa, wr ? 0u : 1u, 1u, 0, V_REFUSED);
    L->stopmsg = "EPT violation";
    return 1;
}

/* ── the heartbeat and the stop rule (F3) ──────────────────────────────────────────────────────────── */
static uint32_t cmos_reg(uint8_t reg) { vx_outb(0x70, reg); return vx_inb(0x71); }
static uint32_t bcd2(uint32_t v) { return (v & 0x0Fu) + ((v >> 4) & 0x0Fu) * 10u; }
static uint32_t lnx_secs(struct lnx *L) {        /* seconds of the day on the machine's own CMOS clock */
    uint32_t s = 0, m = 0, h = 0;
    for (uint32_t spin = 0; spin < 100000u; spin++) {
        if (cmos_reg(0x0A) & 0x80u) { continue; }
        s = cmos_reg(0x00); m = cmos_reg(0x02); h = cmos_reg(0x04);
        if (cmos_reg(0x00) == s) { break; }
    }
    if (L->bcd) { s = bcd2(s); m = bcd2(m); h = bcd2(h & 0x7Fu); } else { h &= 0x7Fu; }
    vx_outb(0x70, L->cmos_idx);                  /* leave the index the guest last wrote */
    return h * 3600u + m * 60u + s;
}
static uint32_t secs_between(uint32_t from, uint32_t to) { return (to + 86400u - from) % 86400u; }

/* C9-P3m4d BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * PART TWO: THE DEVICE BLOCK. Called from box_run at four places, each carrying the mark: the bring-up point before the pool is counted (p3m4d_bringup: the word, the capability rows, the ONE table-page map), the box's quiet point before the entry
 * (p3m4d_open: the printed block, then the writes), the leave (p3m4d_close: the restore, the read-back, the final line) and, in a lab build only, the two stop hooks (on_tick and lnx_idle). Armed only by the word or, in a lab build on
 * the lab's emulated chipset, the lab flag: unarmed, every function here returns at its first line. The only registers written are the command register's bus-master bit (the 16-bit write at offset 4, every other bit as found), the capability's
 * address, data and control words, and MSI-X table entry 0; each is read before it is written, printed in the block before the first write, and written back as found when the guest ends. */
#define P3M4D_ROW_STATE   0x4D40u        /* ledger rows (verdict REPORT): the prior state of a function; the words it will write over */
#define P3M4D_ROW_WORDS_A 0x4D41u
#define P3M4D_ROW_WORDS_B 0x4D42u
struct p3m4d_fn {
    uint8_t  seen, used, dev, fn, nvme, switched, pad0, pad1;
    uint64_t bar, va, tblva;                                   /* BAR0 (phys); the box's first-page reach; the reach of the page that holds table entry 0 */
    uint32_t tbl_off, nrest;                                   /* the byte offset of entry 0 inside its page */
    struct p3m4d_rows rows;
    struct p3m4d_plan plan;
    uint32_t prior[P3M4D_MAXOPS];                              /* the value each op's register held before the first write */
};
/* THE UNIT'S STATE LIVES IN box_run's FRAME, NOT IN .bss (C9-MAINT guard STATIC_STATE_MAX 512; archi :7695/:7696 (C)): the functions the unit adds are called only from box_run and the state they share is born at its bring-up and read for the last time at its leave, so
 * it is one local struct of box_run (its address in g_p3m4d_st, 0 outside the activation). What stays in .bss is what is read ACROSS the box's run loop by code that has no handle on that frame: the armed word (g_p3m4d_on, tested first by every function of the
 * unit), the count of switched functions (g_p3m4d_nsw: the lab's stop hook reads it from on_tick and lnx_idle, and C9-P3m4b's armed test pins its spelling), the entered-state verdict (g_p3m4d_apic: written by the one line in p3m4b_bringup) and the frame's address. */
struct p3m4d_state {
    struct p3m4d_fn fn[2];                                     /* 0: the xHCI, 1: the NVM Express controller (each function's capability rows, its plan, and the value every register held before the first write: the as-found state the restore writes back) */
    uint32_t by, dest, src, nref, nwrite, nrest;               /* what armed the service; the destination and where it was read from; the refusals, writes and restores counted */
};
static struct p3m4d_state *g_p3m4d_st;                         /* box_run's frame while the unit is armed; 0 otherwise */
static uint32_t g_p3m4d_on, g_p3m4d_nsw;
static inline void p3m4d_outw(uint16_t port, uint16_t v) { __asm__ volatile("outw %0, %1" : : "a"(v), "Nd"(port)); }
static uint32_t p3m4d_cr16(const struct p3m4d_fn *f, uint32_t off) { return (pcx_cr(f->dev, f->fn, off & 0xFCu) >> (8u * (off & 2u))) & 0xFFFFu; }
static uint32_t p3m4d_cr8(const struct p3m4d_fn *f, uint32_t off) { return (pcx_cr(f->dev, f->fn, off & 0xFCu) >> (8u * (off & 3u))) & 0xFFu; }
static void p3m4d_hex2(uint32_t v) { serial_putc("0123456789abcdef"[(v >> 4) & 15u]); serial_putc("0123456789abcdef"[v & 15u]); }
static void p3m4d_bdf(const struct p3m4d_fn *f) { serial_puts("00:"); p3m4d_hex2(f->dev); serial_putc('.'); serial_putc((char)('0' + (f->fn & 7u))); }
/* THE VERDICT FUNCTION OF THE UNIT'S ONE NEW MAP: the page that holds MSI-X table entry 0, uncached. Called only from p3m4d_bringup, only when the service is armed, only for a function whose table is in BAR 0 past the page the box already maps. */
static uint64_t p3m4d_table_map(uint64_t phys) {
    return vmm_map_device(phys, 0x1000ull, DEV_UC);
}
/* the function's capability rows, read from its REAL configuration space (loads only), and the reach of table entry 0's page */
static void p3m4d_read_rows(struct p3m4d_fn *f, uint32_t slot, const struct pcx *x, const struct p3m4d_state *st) {
    struct p3m4d_rows *r = &f->rows;
    f->seen = 1; f->dev = x->dev; f->fn = x->fn; f->nvme = x->nvme; f->bar = x->bar; f->va = x->va;
    r->cmd = (uint16_t)p3m4d_cr16(f, 4u);
    if (p3m4d_cr16(f, 6u) & 0x10u) {
        uint32_t ptr = p3m4d_cr8(f, 0x34u) & 0xFCu;
        for (uint32_t g = 0; g < 12u && ptr >= 0x40u; g++) {
            uint32_t id = p3m4d_cr8(f, ptr);
            if (id == 0x05u && !r->has_msi) { r->has_msi = 1; r->msi_off = (uint8_t)ptr; r->msi_ctl = (uint16_t)p3m4d_cr16(f, ptr + 2u); }
            else if (id == 0x11u && !r->has_msix && ptr + 12u <= 0x100u) {
                r->has_msix = 1; r->msix_off = (uint8_t)ptr; r->msix_ctl = (uint16_t)p3m4d_cr16(f, ptr + 2u);
                r->tbl = pcx_cr(f->dev, f->fn, ptr + 4u); r->pba = pcx_cr(f->dev, f->fn, ptr + 8u);
            }
            ptr = p3m4d_cr8(f, ptr + 1u) & 0xFCu;
        }
    }
#ifdef SCENARIO_P3M4D_BIR4
    if (slot == 0u && r->has_msix) { r->tbl = (r->tbl & ~7u) | 4u; }        /* the lab's stand-in for the HP's RAID function: the table's BAR index read as 4 */
#else
    (void)slot;
#endif
    r->apic = (uint8_t)g_p3m4d_apic; r->dest = st->dest;
    r->dest_fits = (uint8_t)((g_p3m4d_apic == 1u || g_p3m4d_apic == 2u) ? (g_p3m4d_apic == 1u || st->dest <= 0xFFu) : 0u);
    r->tbl_reach = 0;
    if (r->has_msix && (r->tbl & 7u) == 0u && (r->pba & 7u) == 0u && ((r->tbl & ~7u) & 0xFFFu) + 16u <= 0x1000u && x->va != 0 && !x->why) {
        uint32_t to = r->tbl & ~7u;
        f->tbl_off = to & 0xFFFu;
        if (to < 0x1000u) { f->tblva = x->va; r->tbl_reach = 1; }          /* entry 0 lies in the page the box already maps */
        else { f->tblva = p3m4d_table_map(x->bar + (uint64_t)(to & ~0xFFFu)); r->tbl_reach = (f->tblva != 0) ? 1u : 0u; }
    }
}
/* BRING-UP, before the pool is counted (the two table frames of the one map are the body's, kept for its life): the word, the destination, the rows. Nothing is read or mapped unless the service is armed. */
static void p3m4d_bringup(const struct pcx *a, const struct pcx *b, struct p3m4d_state *st) {
    uint32_t word = 0, lab = 0;
    g_p3m4d_on = 0;
    if (g_guest_module_phys != 0) {
        const uint8_t *m = (const uint8_t *)phys_to_virt(g_guest_module_phys);
        uint32_t coff = rd32(m, 32), clen = rd32(m, 36);
        word = (uint32_t)p3m4d_word_on(m + coff, clen);
    }
#ifdef SCENARIO_P3M4D_SWITCH
    { const struct pcx *x = a->seen ? a : b; lab = (x->seen && (x->id_hb == 0x12378086u || x->id_hb == 0x29c08086u)) ? 1u : 0u; }   /* 8086:1237 i440FX and 8086:29c0 Q35: the lab's emulated host bridges */
#endif
    if ((!word && !lab) || (!a->seen && !b->seen)) { return; }
    g_p3m4d_st = st; g_p3m4d_on = 1; st->by = (word ? 1u : 0u) | (lab ? 2u : 0u);
    uint32_t eax = 1u, ebx = 0, ecx = 0, edx = 0;
    __asm__ volatile("cpuid" : "+a"(eax), "=b"(ebx), "+c"(ecx), "=d"(edx));
    uint64_t m802 = (g_p3m4d_apic == 2u) ? vx_rdmsr(0x802u) : 0ull;
    (void)p3m4d_dest(g_p3m4d_apic, ebx, m802, &st->dest, &st->src);
    if (a->seen) { p3m4d_read_rows(&st->fn[0], 0u, a, st); }
    if (b->seen) { p3m4d_read_rows(&st->fn[1], 1u, b, st); }
}
static uint32_t p3m4d_rd(const struct p3m4d_fn *f, const struct p3m4d_op *o) {
    if (o->space == P3M4D_TBL) { return *(volatile uint32_t *)(uintptr_t)(f->tblva + f->tbl_off + o->off); }
    return (o->size == 4u) ? pcx_cr(f->dev, f->fn, o->off) : p3m4d_cr16(f, o->off);
}
/* the bound on writes (stop (c)): the command register as one 16-bit write with bit 10 as found, the capability's own words, table entry 0; anything else is refused and not made */
static int p3m4d_allowed(const struct p3m4d_fn *f, const struct p3m4d_op *o, uint32_t v) {
    if (o->space == P3M4D_TBL) { return f->plan.kind == P3M4D_KIND_MSIX && o->size == 4u && o->off <= 12u && (o->off & 3u) == 0u && f->tblva != 0; }
    if (o->off == 0x04u && o->size == 2u) { return ((v ^ f->rows.cmd) & P3M4D_CMD_IDS) == 0u; }
    if (f->plan.kind == P3M4D_KIND_MSI) { return o->off >= f->rows.msi_off && o->off + o->size <= (uint32_t)f->rows.msi_off + 14u; }
    if (f->plan.kind == P3M4D_KIND_MSIX) { return o->off >= f->rows.msix_off && o->off + o->size <= (uint32_t)f->rows.msix_off + 12u; }
    return 0;
}
static int p3m4d_wr(struct p3m4d_fn *f, const struct p3m4d_op *o, uint32_t v) {
    if (!p3m4d_allowed(f, o, v)) { serial_puts("P3M4D-STOP: a write outside the named set REFUSED (nothing was written)\n"); return 0; }
    if (o->space == P3M4D_TBL) { *(volatile uint32_t *)(uintptr_t)(f->tblva + f->tbl_off + o->off) = v; }
    else {
        pcx_outl(0xCF8, 0x80000000u | ((uint32_t)f->dev << 11) | ((uint32_t)f->fn << 8) | (o->off & 0xFCu));
        if (o->size == 4u) { pcx_outl(0xCFC, v); } else { p3m4d_outw((uint16_t)(0xCFCu + (o->off & 2u)), (uint16_t)v); }
    }
    return 1;
}
static void p3m4d_opline(const char *tag, const struct p3m4d_fn *f, uint32_t n, const struct p3m4d_op *o) {
    serial_puts(tag); serial_puts(" fn="); p3m4d_bdf(f); serial_puts(" n="); put_dec64(n);
    serial_puts(o->space == P3M4D_TBL ? " table-entry0+" : " cfg off="); put_hex(o->off); serial_puts(" size="); put_dec64(o->size);
}
/* C9-P3m4d1 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════
 * SWITCHED MEANS THE ENABLE TOOK, OR THE FUNCTION IS PUT BACK AS FOUND (C9-P3m4d1; design/71 row B12). The application loop below counts a function switched after its writes, whatever the enable read back as.
 * This region adds the check that makes the count true: the control word is READ after every op has run (never an op's own read-back: a plan with no enable op has none), and the enable bit must be set (MSI: control bit 0;
 * MSI-X: message control bit 15 set and bit 14, the function mask, clear). The comparison is on these bits and not on the whole word: the other bits of a control word are read-only or the device's own. A function that
 * fails is REFUSED with a printed reason (the decision), and the loop PUTS IT BACK AS FOUND at once (the planned writes undone in reverse, each read back) and takes the count back. The put-back is called from the loop in
 * p3m4d_open and nowhere else, and p3m4d_open returns first when the service is not armed. It writes no register the switch-over does not already write. Lab plants (none in the product build): PLANT_P3M4D1_NO_GATE,
 * PLANT_P3M4D1_NO_RESTORE, PLANT_P3M4D1_WRONG_BIT, and the per-kind PLANT_P3M4D1_NO_ENABLE_MSI / _MSIX in the derivation. */
static inline uint32_t p3m4d1_enable_took(uint32_t kind, uint32_t ctl) {
#ifdef PLANT_P3M4D1_WRONG_BIT
    if (kind == P3M4D_KIND_MSI) { return (ctl >> 1) & 1u; }                              /* PLANT: the wrong bit (MSI bit 1, the 64-bit-capable flag's neighbour) */
#endif
    if (kind == P3M4D_KIND_MSIX) { return ((ctl & 0x8000u) != 0u && (ctl & 0x4000u) == 0u) ? 1u : 0u; }
    return (ctl & 1u) ? 1u : 0u;
}
static uint32_t p3m4d1_refused(struct p3m4d_state *st, const struct p3m4d_fn *f) {
#ifdef PLANT_P3M4D1_NO_GATE
    (void)st; (void)f;                                                                   /* PLANT: no gate at all */
    return 0u;
#else
    uint32_t ctl = p3m4d_cr16(f, (uint32_t)(f->plan.kind == P3M4D_KIND_MSIX ? f->rows.msix_off : f->rows.msi_off) + 2u);
    if (p3m4d1_enable_took(f->plan.kind, ctl)) { return 0u; }
    st->nref++;
    serial_puts("P3M4D-BLOCK: fn="); p3m4d_bdf(f); serial_puts(" REFUSED: "); serial_puts(p3m4d_refusal_word(P3M4D_R_ENABLE)); serial_puts(" "); put_hex(ctl);
    serial_puts("; the writes are put back as found at once, it is not counted switched, it stays as it was found\n");
    return 1u;
#endif
}
static void p3m4d1_putback(struct p3m4d_state *st, struct p3m4d_fn *f) {
#ifdef PLANT_P3M4D1_NO_RESTORE
    (void)st;
#endif
    for (uint32_t k = f->plan.nops; k > 0; k--) {
        const struct p3m4d_op *o = &f->plan.op[k - 1u];
#ifdef PLANT_P3M4D1_NO_RESTORE
        p3m4d_opline("P3M4D-R", f, k, o); serial_puts(" NOT RESTORED (the plant)\n");
        continue;
#else
        p3m4d_opline("P3M4D-R", f, k, o); serial_puts(" val="); put_hex(f->prior[k - 1u]); serial_puts(" (as found)");
        if (p3m4d_wr(f, o, f->prior[k - 1u])) { st->nrest++; }
        serial_puts("\n");
#endif
    }
    for (uint32_t k = 0; k < f->plan.nops; k++) {
        const struct p3m4d_op *o = &f->plan.op[k];
        uint32_t now = p3m4d_rd(f, o);
        p3m4d_opline("P3M4D-AFTER", f, k + 1u, o); serial_puts(" now="); put_hex(now); serial_puts(" as-found="); put_hex(f->prior[k]); serial_puts(now == f->prior[k] ? " EQUAL\n" : " DIFFERENT\n");
    }
}
/* C9-P3m4d1 END */

/* THE QUIET BEFORE THE ENTRY, after the box has decided its legacy line: the block (every function, every register, the value about to be written, the prior state), then the writes in order, each read back */
static void p3m4d_open(struct lnx *L) {
    if (!g_p3m4d_on) { return; }
    struct p3m4d_state *st = g_p3m4d_st;                     /* box_run's frame (set at the bring-up) */
    st->fn[0].rows.presented = L->pcx.present ? 1u : 0u; st->fn[1].rows.presented = L->pcn.present ? 1u : 0u;
    serial_puts("P3M4D-BLOCK: begin armed-by="); serial_puts(st->by == 3u ? "word+lab-flag" : st->by == 2u ? "lab-flag" : "word awigos_msi=on");
    serial_puts(" (the message-signalled switch-over; the writes below are the whole set; each is read back; each is written back as found when the guest ends)\n");
    serial_puts("P3M4D-BLOCK: local-apic entered-state="); serial_puts(g_p3m4d_apic == 1u ? "ok-xapic" : g_p3m4d_apic == 2u ? "ok-x2apic" : "refused (the P3M4B-LAPIC line says why)");
    serial_puts(" (as C9-P3m4b's bring-up derived it)\n");
    serial_puts("P3M4D-BLOCK: destination="); put_hex(st->dest); serial_puts(" source=");
    serial_puts(st->src == 1u ? "cpuid-leaf-1-ebx-31:24 (the initial APIC ID, not the APIC ID register)" : st->src == 2u ? "msr-0x802 (the x2APIC ID)" : "none (no usable local-APIC state)");
    serial_puts(" message-address="); put_hex(0xFEE00000u | (st->dest << 12)); serial_puts(" data=vector "); put_hex(P3M4D_VEC); serial_puts("\n");
    serial_puts("P3M4D-BLOCK: the translation unit's status is NOT read before the switch (the scan reads it after the guest); the interrupt-disable bit is recorded and never written\n");
    for (uint32_t i = 0; i < 2u; i++) {
        struct p3m4d_fn *f = &st->fn[i];
        if (!f->seen) { continue; }
        struct p3m4d_plan *p = &f->plan;
        uint32_t ref = p3m4d_derive(&f->rows, p);
        serial_puts("P3M4D-BLOCK: fn="); p3m4d_bdf(f); serial_puts(i == 0u ? " class=xhci" : " class=nvme");
        serial_puts(" has-msi="); put_dec64(f->rows.has_msi); serial_puts(" has-msix="); put_dec64(f->rows.has_msix);
        serial_puts(" command="); put_hex(f->rows.cmd); serial_puts(" interrupt-disable(as found)="); put_dec64((f->rows.cmd >> 10) & 1u);
        if (f->rows.has_msi) { serial_puts(" msi-control="); put_hex(f->rows.msi_ctl); }
        if (f->rows.has_msix) { serial_puts(" msix-control="); put_hex(f->rows.msix_ctl); serial_puts(" table=bir"); put_dec64(f->rows.tbl & 7u); serial_puts("+"); put_hex(f->rows.tbl & ~7u); serial_puts(" pba=bir"); put_dec64(f->rows.pba & 7u); serial_puts("+"); put_hex(f->rows.pba & ~7u); }
        serial_puts("\n");
        if (ref) {
            st->nref++;
            serial_puts("P3M4D-BLOCK: fn="); p3m4d_bdf(f); serial_puts(" REFUSED: "); serial_puts(p3m4d_refusal_word(ref));
            if (ref == P3M4D_R_BIR) { serial_puts(" (BAR "); put_dec64(p->bar); serial_puts(")"); }
            if (ref == P3M4D_R_NOTPRESENT) { const char *w = i == 0u ? L->pcx.why : L->pcn.why; serial_puts(" ("); serial_puts(w ? w : "the box does not present it"); serial_puts(")"); }
            serial_puts("; nothing is written to it, it stays on its legacy line\n");
            continue;
        }
        serial_puts("P3M4D-BLOCK: fn="); p3m4d_bdf(f); serial_puts(p->kind == P3M4D_KIND_MSIX ? " switch-over by MSI-X" : " switch-over by MSI");
        serial_puts(" table-page-reach="); put_hex(f->tblva); serial_puts("\n");
        for (uint32_t k = 0; k < p->nops; k++) {
            const struct p3m4d_op *o = &p->op[k];
            f->prior[k] = p3m4d_rd(f, o);
            p3m4d_opline("P3M4D-BLOCK: write", f, k + 1u, o);
            serial_puts(" old="); put_hex(f->prior[k]); serial_puts(" new="); put_hex(o->val); serial_puts(" ("); serial_puts(p3m4d_why_word(o->why)); serial_puts(")\n");
        }
        {   /* the prior state as ledger rows: the readable face is the block above */
            uint64_t bdf = ((uint64_t)f->dev << 8) | f->fn;
            uint32_t cw = p->kind == P3M4D_KIND_MSIX ? f->rows.msix_ctl : f->rows.msi_ctl;
            row_add(P3M4D_ROW_STATE, bdf, 2u, 2u, (uint64_t)f->rows.cmd | ((uint64_t)cw << 16) | ((uint64_t)p->kind << 32), V_REPORT);
            uint64_t wa = 0, wb = 0;                                                 /* the table entry's (or the MSI registers') prior words, two to a row */
            for (uint32_t k = 0; k < p->nops; k++) {
                uint32_t w = p->op[k].why;
                if (w == 2u || w == 6u) { wa |= f->prior[k]; } else if (w == 3u || w == 7u) { wa |= (uint64_t)f->prior[k] << 32; }
                else if (w == 4u || w == 8u) { wb |= f->prior[k]; } else if (w == 9u) { wb |= (uint64_t)f->prior[k] << 32; }
            }
            row_add(P3M4D_ROW_WORDS_A, bdf, 2u, 8u, wa, V_REPORT);
            row_add(P3M4D_ROW_WORDS_B, bdf, 2u, 8u, wb, V_REPORT);
        }
    }
    serial_puts("P3M4D-BLOCK: end (the first write follows)\n");
    for (uint32_t i = 0; i < 2u; i++) {
        struct p3m4d_fn *f = &st->fn[i];
        if (!f->seen || f->plan.nops == 0u || f->plan.refuse) { continue; }
        for (uint32_t k = 0; k < f->plan.nops; k++) {
            const struct p3m4d_op *o = &f->plan.op[k];
            p3m4d_opline("P3M4D-W", f, k + 1u, o); serial_puts(" val="); put_hex(o->val);
            if (p3m4d_wr(f, o, o->val)) { st->nwrite++; serial_puts(" read-back="); put_hex(p3m4d_rd(f, o)); }
            serial_puts("\n");
        }
        f->switched = 1; g_p3m4d_nsw++;
        if (p3m4d1_refused(st, f)) { p3m4d1_putback(st, f); f->switched = 0; g_p3m4d_nsw--; }   /* C9-P3m4d1 */
    }
    if (g_p3m4d_nsw) { g_p3m4b_armed = 1; }                                  /* message service is armed: the external-interrupt exit and the idle are served with no wired line (C9-P3m4b) */
}
/* AFTER THE GUEST: every function put back as found, in the reverse order of the writes; then the read-back and the final line */
static void p3m4d_close(struct lnx *L) {
    if (!g_p3m4d_on) { return; }
    struct p3m4d_state *st = g_p3m4d_st;                     /* box_run's frame (set at the bring-up) */
    for (uint32_t i = 0; i < 2u; i++) {
        struct p3m4d_fn *f = &st->fn[i];
        if (!f->switched) { continue; }
        for (uint32_t k = f->plan.nops; k > 0; k--) {
            const struct p3m4d_op *o = &f->plan.op[k - 1u];
#ifdef PLANT_P3M4D_NO_RESTORE
            p3m4d_opline("P3M4D-R", f, k, o); serial_puts(" NOT RESTORED (the plant)\n");
            continue;
#else
            p3m4d_opline("P3M4D-R", f, k, o); serial_puts(" val="); put_hex(f->prior[k - 1u]); serial_puts(" (as found)");
            if (p3m4d_wr(f, o, f->prior[k - 1u])) { st->nrest++; }
            serial_puts("\n");
#endif
        }
        for (uint32_t k = 0; k < f->plan.nops; k++) {
            const struct p3m4d_op *o = &f->plan.op[k];
            uint32_t now = p3m4d_rd(f, o);
            p3m4d_opline("P3M4D-AFTER", f, k + 1u, o); serial_puts(" now="); put_hex(now); serial_puts(" as-found="); put_hex(f->prior[k]); serial_puts(now == f->prior[k] ? " EQUAL\n" : " DIFFERENT\n");
        }
    }
    serial_puts("P3M4D-FINAL: switched="); put_dec64(g_p3m4d_nsw); serial_puts(" refused="); put_dec64(st->nref); serial_puts(" writes="); put_dec64(st->nwrite);
    serial_puts(" restores="); put_dec64(st->nrest); serial_puts(" host-messages="); put_dec64(g_p3m4b_count); serial_puts(" spurious="); put_dec64(g_p3m4b_spur);
    serial_puts(" eoi-writes="); put_dec64(g_p3m4b_eoi); serial_puts(" served-exits="); put_dec64(g_p3m4b_served); serial_puts(" wired="); put_dec64(L->dv.wired ? 1u : 0u); serial_puts("\n");
    g_p3m4d_st = 0;                                          /* the frame is about to be left */
}
#ifdef SCENARIO_P3M4D_SWITCH
#ifndef P3M4D_STOP_SECS
#define P3M4D_STOP_SECS 50u
#endif
/* the lab's stop rule (not in the product build): the guest is stopped after P3M4D_STOP_SECS seconds on the host's TSC (and after P3M4D_STOP_MSGS messages when that is given), because without C9-P3m4e the guest is shown no line and stalls */
static int p3m4d_stop(struct lnx *L) {
    if (!g_p3m4d_nsw) { return 0; }
#ifdef P3M4D_STOP_MSGS
    if (g_p3m4b_count >= P3M4D_STOP_MSGS) { L->stopmsg = "P3M4D scenario stop (messages)"; return 1; }
#endif
    if (L->tsc_hz && (vx_rdtsc() - L->t_org) > L->tsc_hz * (uint64_t)P3M4D_STOP_SECS) { L->stopmsg = "P3M4D scenario stop (time)"; return 1; }
    return 0;
}
#define P3M4D_STOP(L) p3m4d_stop(L)
#else
#define P3M4D_STOP(L) 0
#endif
/* C9-P3m4d END */

/* C9-P3m4e BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * PART TWO: THE LINE. With the word `awigos_msi=on` (or the lab flag) a function the switch-over has put on messages sends each message to the HOST (the box's vector, counted in idt.c), and the guest, whose driver waits for an interrupt on the line its
 * header names, was shown nothing. This part does three things. (1) PER MESSAGE ONE RAISE: every host message the box counts since the guest's entry raises the box's virtual slave line once (p3m4e_collect, called where the box delivers and where it
 * idles); a raise onto a pending one is counted as merged and loses nothing, because the line holds one request. (2) THE GUEST'S HEADER GETS A LINE WHEN THE REAL ONE NAMES NONE: a switched function's guest-facing interrupt-line byte (the
 * shadow header's byte 0x3C, which the guest may write) is made the ONE virtual line, chosen by p3m4e_pick_line: the legacy line when a presented function stays on it, else the first switched function's real byte when it names a slave line
 * (kept, so the lab's cells are byte-equal), else the first of 11, 10, 9 that no presented, unswitched function uses. A second function that WILL be switched is admitted on that line and not on the legacy one: the legacy decision is lent to the
 * admission rule for that one call and given back. (3) THE HOST'S LEGACY LINE STAYS CLOSED for a switched function: when every presented function is switched the legacy decision is undone before the line is opened, and it stays open while a
 * presented function is not switched (that function still reaches the guest on it).
 * THE LEVEL-RESIDUAL IS NOT HANDLED: the guest believes the line is level-triggered; a message is an edge, so a cause that stays set with no new message raises nothing. PLANT_P3M4E_LEVEL_RESIDUAL withholds the second message of each pair
 * to measure what that does; the unit claims nothing about it. Lab flags and plants (none in the product build): SCENARIO_P3M4B_NO_LINE (the unit's cells read the switched functions' real byte as 0xff), PLANT_P3M4E_LEVEL_RESIDUAL,
 * PLANT_P3M4E_FOLD (two vectors are shown as one raise), PLANT_P3M4E_HEADER_KEPT (the header byte is left as the real device gave it), PLANT_P3M4E_LEGACY_OPEN (the host's legacy line is kept open for a switched function). */
/* P3M4E-PURE:BEGIN — the choice of the one virtual line: no body symbol and no memory access (the host test compiles THIS span with the host's compiler). */
#define P3M4E_CAND_N 3u
static inline uint32_t p3m4e_pick_line(const uint8_t *present, const uint8_t *sw, const uint8_t *real, uint32_t wired, uint32_t wline) {
    uint32_t all_sw = 1u;
    for (uint32_t i = 0; i < 2u; i++) { if (present[i] && !sw[i]) { all_sw = 0u; } }
    if (wired && !all_sw) { return wline; }                                  /* a presented function stays on the legacy line: the ONE virtual line is that line */
    for (uint32_t i = 0; i < 2u; i++) { if (sw[i] && real[i] >= 8u && real[i] <= 15u) { return real[i]; } }   /* a real byte that names a slave line is KEPT */
    static const uint8_t cand[P3M4E_CAND_N] = { 11u, 10u, 9u };
    for (uint32_t c = 0; c < P3M4E_CAND_N; c++) {
        uint32_t taken = 0u;
        for (uint32_t i = 0; i < 2u; i++) { if (present[i] && !sw[i] && real[i] == cand[c]) { taken = 1u; } }
        if (!taken) { return cand[c]; }
    }
    return 0u;
}
/* P3M4E-PURE:END */
/* will this function be switched? the switch-over's own derivation over the function's rows, with `presented` as given (the admission of the second function is decided before it is presented) */
static uint32_t p3m4e_will(const struct p3m4d_state *s, uint32_t i, uint32_t presented) {
    struct p3m4d_rows r = s->fn[i].rows;
    struct p3m4d_plan p;
    if (!s->fn[i].seen) { return 0u; }
    r.presented = (uint8_t)(presented ? 1u : 0u);
    return p3m4d_derive(&r, &p) == 0u ? 1u : 0u;
}
/* BEFORE the second function's admission: when it will be switched, the legacy decision is lent to the admission rule (wired, and the function's own real line byte, READ from the real configuration space); returns what to give back (0: nothing lent) */
static uint32_t p3m4e_lend(struct lnx *L) {
    if (!g_p3m4d_on || !L->pcn.seen || L->pcn.why || !L->pcx.present) { return 0u; }
    if (!p3m4e_will(g_p3m4d_st, 1u, 1u)) { return 0u; }
    uint32_t lent = 0x10000u | (L->dv.wired ? 1u : 0u) | ((uint32_t)L->dv.line << 8);
    L->dv.wired = 1; L->dv.line = (uint8_t)(pcx_cr(L->pcn.dev, L->pcn.fn, 0x3Cu) & 0xFFu);
    return lent;
}
/* AFTER the second function's admission: the lent decision is given back; then, when a presented function is switched, the one virtual line is chosen, each switched function's header byte is made that line, and the legacy line is undone when every presented function is switched */
static void p3m4e_decide(struct lnx *L, struct p3m4e_vl *v, uint32_t lent) {
    struct pcx *x[2];
    uint8_t present[2], sw[2], real[2];
    x[0] = &L->pcx; x[1] = &L->pcn;
    if (lent) { L->dv.wired = (uint8_t)(lent & 1u); L->dv.line = (uint8_t)((lent >> 8) & 0xFFu); L->pcn.wline = L->dv.wired ? L->dv.line : 0u; }
    if (!g_p3m4d_on) { return; }
    uint32_t nsw = 0u, all = 1u;
    for (uint32_t i = 0; i < 2u; i++) {
        present[i] = (uint8_t)(x[i]->present ? 1u : 0u);
        sw[i] = (uint8_t)((present[i] && p3m4e_will(g_p3m4d_st, i, 1u)) ? 1u : 0u);
        nsw += sw[i];
        if (present[i] && !sw[i]) { all = 0u; }
    }
    if (!nsw) { return; }
    for (uint32_t i = 0; i < 2u; i++) {
#ifdef SCENARIO_P3M4B_NO_LINE
        if (sw[i]) { x[i]->cx[0x3C] = 0xFFu; }                              /* the lab's stand-in for a machine whose functions carry the byte 0xff (the HP's own): the same input the legacy decision was given */
#endif
        real[i] = x[i]->cx[0x3C];
    }
    uint32_t line = p3m4e_pick_line(present, sw, real, L->dv.wired, L->dv.line);
    v->line = (uint8_t)line; v->nsw = (uint8_t)nsw; v->all = (uint8_t)all; v->was_wired = L->dv.wired;
    for (uint32_t i = 0; i < 2u; i++) {
        v->sw[i] = sw[i]; v->real[i] = real[i];
        if (!sw[i]) { continue; }
#ifndef PLANT_P3M4E_HEADER_KEPT
        x[i]->cx[0x3C] = (uint8_t)line;                                      /* the guest-facing byte: the box's SHADOW header, never the device */
#endif
        v->shown[i] = x[i]->cx[0x3C];
    }
#ifndef PLANT_P3M4E_LEGACY_OPEN
    if (all) { L->dv.wired = 0; L->dv.why = "every presented function is switched to messages: the host's legacy line stays closed (they reach the guest on the virtual line)"; }
#endif
}
/* THE QUIET BEFORE THE ENTRY, after the switch-over's writes: what was decided, printed; the service is turned on from here */
static void p3m4e_open(struct p3m4e_vl *v) {
    if (!g_p3m4d_on || !v->nsw || !g_p3m4d_nsw) { return; }
    for (uint32_t i = 0; i < 2u; i++) {
        if (!v->sw[i]) { continue; }
        serial_puts("P3M4E-LINE: fn="); p3m4d_bdf(&g_p3m4d_st->fn[i]);
        serial_puts(" real-line-byte="); put_dec64(v->real[i]); serial_puts(" guest-line-byte="); put_dec64(v->shown[i]);
        serial_puts(v->real[i] == v->shown[i] ? " (kept: the real byte already names the virtual slave line)" : " (the virtual slave line: the real byte names none, or another)");
        serial_puts("\n");
    }
    serial_puts("P3M4E-LINE: virtual-line="); put_dec64(v->line); serial_puts(" (slave bit "); put_dec64(v->line - 8u); serial_puts("); switched="); put_dec64(v->nsw);
    serial_puts(" legacy-line=");
    if (v->all) { serial_puts(v->was_wired ? "closed (every presented function is switched)" : "not wired (every presented function is switched)"); }
    else { serial_puts("open for the presented function that is not switched"); }
    serial_puts("\n");
    v->base = g_p3m4b_count; v->seen = g_p3m4b_count; v->armed = 1; g_p3m4e_st = v;
}
static void p3m4e_raise(struct lnx *L, struct p3m4e_vl *v) {
    uint8_t bit = (uint8_t)(1u << (v->line - 8u));
    v->raised++;
    if (L->pic[1].irr & bit) { v->merged++; }                                 /* a raise onto a pending one: the line holds one request */
    L->pic[1].irr |= bit;
}
/* every host message since the last look raises the line once */
static void p3m4e_collect(struct lnx *L) {
    struct p3m4e_vl *v = g_p3m4e_st;
    if (!v) { return; }
    uint32_t c = g_p3m4b_count;
    while (v->seen != c) {
        v->seen++; v->vectors++;
#ifdef PLANT_P3M4E_LEVEL_RESIDUAL
        if ((v->vectors & 1u) == 0u) { v->withheld++; continue; }             /* PLANT: the second message of each pair is not shown: its cause stays set with no new message */
#endif
#ifdef PLANT_P3M4E_FOLD
        if (!v->held) { v->held = 1; v->held_exit = (uint32_t)L->nexit; v->withheld++; continue; }   /* PLANT: a vector is held until the next one, and the two are shown as ONE raise */
        v->held = 0;
#endif
        p3m4e_raise(L, v);
    }
#ifdef PLANT_P3M4E_FOLD
    if (v->held && (uint32_t)L->nexit - v->held_exit > 60u) { v->held = 0; p3m4e_raise(L, v); }   /* PLANT: a lone held vector is shown after sixty exits */
#endif
}
static void p3m4e_injected(uint32_t pi, uint32_t line) {
    struct p3m4e_vl *v = g_p3m4e_st;
    if (v && pi && line == (uint32_t)v->line - 8u) { v->injected++; }
}
/* the guest wrote the 8259 pair: the virtual line's slave end-of-interrupt, then the master's cascade, is one handled interrupt */
static void p3m4e_pic_wrote(struct lnx *L, uint8_t m_isr0, uint8_t s_isr0) {
    struct p3m4e_vl *v = g_p3m4e_st;
    if (!v) { return; }
    uint8_t bit = (uint8_t)(1u << (v->line - 8u));
    if ((s_isr0 & bit) && !(L->pic[1].isr & bit)) { v->eoi_s = 1; }
    if (v->eoi_s && (m_isr0 & 4u) && !(L->pic[0].isr & 4u)) { v->eoi_s = 0; v->handled++; }
}
/* in the idle wait: a message waits in the local APIC until a poll takes it, and with the legacy line held nothing else polls */
static void p3m4e_idle(struct lnx *L) {
    if (!g_p3m4e_st) { return; }
    hostirq_poll();
    p3m4e_collect(L);
}
/* the end report: silent unless the service was on */
static void p3m4e_final(const struct lnx *L) {
    struct p3m4e_vl *v = g_p3m4e_st;
    if (!v) { return; }
    uint8_t bit = (uint8_t)(1u << (v->line - 8u));
    serial_puts("P3M4E-FINAL: virtual-line="); put_dec64(v->line); serial_puts(" host-vectors="); put_dec64(g_p3m4b_count - v->base);
    serial_puts(" vectors-counted="); put_dec64(v->vectors); serial_puts(" virtual-raises="); put_dec64(v->raised);
    serial_puts(" raised-onto-pending="); put_dec64(v->merged); serial_puts(" injected="); put_dec64(v->injected); serial_puts(" handled="); put_dec64(v->handled);
    serial_puts(" not-shown="); put_dec64(v->withheld); serial_puts(" legacy-host-received="); put_dec64(g_hostirq_count);
    serial_puts(" legacy-line="); serial_puts(L->dv.wired ? "open" : "closed"); serial_puts(" virtual-irr-at-end="); put_dec64((L->pic[1].irr & bit) ? 1u : 0u); serial_puts("\n");
    g_p3m4e_st = 0;
}
/* C9-P3m4e END */

/* sh1_k3 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BOX's LINE FROM THE CONTROLLER's OWN OWED INTERRUPT (AWIG-SH1-K3, the keys' mend, third part). The controller's status holds ONE BIT that stays set from the moment an event interrupt is owed until the
 * guest's handler clears it by writing it back (USBSTS bit 3, the event interrupt): a LEVEL, "the handler owes one run". One message a key is a message that can be merged or taken late, and after it the controller
 * sends none until the handler has run, so a held key stood owed in the controller while the box idled and nothing but a later key woke the box. While the box idles, and at each start of a box turn, the body reads
 * that bit through its own uncached map of the controller (L->pcx, the first function, the xHCI) and, where it is set and the box's one line holds no request and none in service, raises the line by the one function
 * a message raises it by. No raise where the bit is clear: no interrupt the controller did not owe. THE READ IS A LOAD: by the controller's standard a read of USBSTS changes nothing (the bit clears only by a write of
 * 1: tests/fixtures/c9_p5_player/irqplayer.c:113 and planning/contracts/linux-6.8.12-xhci.jsonl:66 both clear it by writing), and this function writes no register. It is for the xHCI function only, and only when that
 * function is switched to messages. NO new member of struct lnx and no static datum. Lab plant: PLANT_SH1_K3_NO_RAISE leaves every line of this part out (the object is then the base's). */
#ifndef PLANT_SH1_K3_NO_RAISE
#ifndef SH1_K3_COUNT
#define SH1_K3_COUNT(W, L, X, BIT) ((void)0)         /* the lab-only measure counts the raises and the passes that find the bit set with the line busy: its own lines define the count above; the product counts nothing */
#endif
#define SH1_K3_USBSTS_EINT 0x8u                       /* USBSTS bit 3, the event interrupt: written as 8 to clear it (tests/fixtures/c9_p5_player/irqplayer.c:113), tested as STS_EINT by the driver (planning/contracts/linux-6.8.12-xhci.jsonl:66) */
static void sh1_k3_wake(struct lnx *L) {
    struct p3m4e_vl *v = g_p3m4e_st;
    const struct pcx *x = &L->pcx;
    if (!v || !v->sw[0] || !x->present || x->nvme || x->cls_ct != PCX_CLS_XHCI || x->va == 0) { return; }
    uint8_t bit = (uint8_t)(1u << (v->line - 8u));
    if ((L->pic[1].irr | L->pic[1].isr) & bit) { SH1_K3_COUNT(1, L, x, bit); return; }   /* the line holds a request, or one is in service: the handler has not run yet */
    volatile const uint32_t *op = (volatile const uint32_t *)(uintptr_t)(x->va + x->caplen);
    if (op[1] & SH1_K3_USBSTS_EINT) { p3m4e_raise(L, v); SH1_K3_COUNT(0, L, x, bit); }    /* USBSTS is the second dword of the operational registers */
}
#endif
/* sh1_k3 END */

/* sh1_k5 BEGIN ════════════════════════════════════════════════════════════════════════════════════════════════
 * THE WORKER IS GIVEN THE BODY's MEASURED CLOCK RATE (AWIG-SH1-K5, the keys' mend, fifth part). The worker's Linux finds no clock it can trust (its own calibration against the 8254 fails), so it keeps the
 * 1000 Hz tick and takes it also while it waits for a key. The body holds the rate of the ONE clock the box reads: the host's counter less the stopped time, by TSC offsetting, so that counter runs at the host's
 * rate, L->tsc_hz. After the body has that rate (box_run, the measure or the standing one) and before the box's first entry, the body appends two words to the start line that lnx_load put in guest memory:
 * tsc_early_khz=<L->tsc_hz / 1000> (the worker's Linux takes that rate and skips its own calibration) and tsc=reliable (no watchdog against a second clock the box does not have). The rate is the body's own
 * measure, typed nowhere; nothing else of the load is copied; the packed line, the image and BOX-LOAD stay as they are. The whole line is kept inside the cap of lnx_check (2000 bytes), checked again with the
 * words: where it would pass, the words are not written and the line the body prints says so. ONE line of the body's own names the words it added, with the rate (archi :11270 term 7). For the standing worker
 * alone, once. NO new member of struct lnx and no static datum. Lab plant: PLANT_SH1_K5_NO_WORD leaves every line of this part out of the body (the product's object is then the start commit's). */
#ifndef PLANT_SH1_K5_NO_WORD
#define SH1_K5_CAP 2000u                              /* the cap of lnx_check: the start line, the words with it, stays inside this many bytes */
static uint32_t sh1_k5_add(char *d, uint32_t at, const char *s) {
    while (*s) { d[at++] = *s++; }
    return at;
}
static __attribute__((noinline)) void sh1_k5_word(struct lnx *L) {
    char *line = (char *)phys_to_virt(L->base) + LNX_CMDLINE_GPA;   /* the packed line, in guest memory, ends at its zero */
    char w[64], dg[24];
    uint32_t n = 0, m = 0, k = 0;
    uint64_t khz = L->tsc_hz / 1000u;
    while (n <= SH1_K5_CAP && line[n] != 0) { n++; }
    do { dg[k++] = (char)('0' + (khz % 10u)); khz /= 10u; } while (khz != 0 && k < 20u);
    m = sh1_k5_add(w, m, " tsc_early_khz=");
    while (k != 0) { w[m++] = dg[--k]; }
    m = sh1_k5_add(w, m, " tsc=reliable");
    w[m] = 0;
    if (n + m > SH1_K5_CAP) { serial_puts("BOX-K5: the start line is left as packed: the words would pass the cap of 2000 bytes\n"); return; }
    for (k = 0; k <= m; k++) { line[n + k] = w[k]; }          /* the words and the new zero */
    serial_puts("BOX-K5: words added to the worker's start line (the body's own clock rate): added=\""); serial_puts(w + 1); serial_puts("\" rate-khz="); put_dec64(L->tsc_hz / 1000u); serial_puts("\n");
}
#endif
/* sh1_k5 END */

/* C9-P3m4d1 BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════
 * THE RECONCILE (C9-P3m4d1). The legacy decision and each switched function's guest-facing header byte are made from the plan's rows alone, BEFORE any enable is written (the quiet's order: decide, dvx_open, the application,
 * the open). A function whose enable did not take was refused and put back as found by the application: here its header byte is given back (the real byte the decision kept), its switched mark in the decision is cleared, and, when the
 * decision had closed the host's legacy line for every presented function, the decision is restored exactly (wired from the decision's own copy, the reason from the pointer saved before it was overwritten) and the host's line is opened once
 * more by the one function that opens it, which prints a second BOX-IRQ-WIRE line. The guest has not run (interrupts are off, the entry is below), so it sees one consistent state. SILENT, and writing nothing, when every function the
 * decision switched was confirmed. A second function admitted on the lent line and then refused is served by nothing: the lend limit named at C9-P3m4e's close, not fixed here. Lab plants: PLANT_P3M4D1_NO_RECONCILE, PLANT_P3M4D1_NO_REASON. */
static void p3m4d1_reconcile(struct lnx *L, struct p3m4e_vl *v) {
#ifdef PLANT_P3M4D1_NO_RECONCILE
    (void)L; (void)v;
#else
    if (!g_p3m4d_on || !v->nsw) { return; }
    struct pcx *x[2];
    uint32_t gave = 0;
    x[0] = &L->pcx; x[1] = &L->pcn;
    for (uint32_t i = 0; i < 2u; i++) {
        if (!v->sw[i] || g_p3m4d_st->fn[i].switched) { continue; }
        x[i]->cx[0x3C] = v->real[i];                                            /* the box's SHADOW header, never the device: the byte as the decision found it */
        v->sw[i] = 0; v->nsw--; gave = 1u;
    }
    if (!gave) { return; }
    uint32_t closed = v->all;
    v->all = 0;
    if (closed && !L->dv.wired) {
        L->dv.wired = v->was_wired;
#ifdef PLANT_P3M4D1_NO_REASON
        L->dv.why = 0;
#else
        L->dv.why = v->d1why;
#endif
        dvx_open(L);
    }
#endif
}
/* C9-P3m4d1 END */

/* The box's own timer expired. If the PIT's edge is due and the guest can take it, this exit DELIVERS it (the IRQ0 class).
 * Otherwise it is a heartbeat: the stop rule looks at the guest's exits about every tenth of a second of the MEASURED clock
 * (the CMOS reads it takes are real port I/O on the host and are not spent on every PIT period). Returns 1 to end the guest. */
static int on_tick(struct lnx *L) {
    P3M4B_TICK_SENDS();                            /* C9-P3m4b: the lab scenario's message source (nothing in the product build) */
    if (P3M4D_STOP(L)) { return 1; }               /* C9-P3m4d: the lab scenario's stop rule (0 in the product build) */
    L->hb++;
    if (lnx_deliver(L, R_PREEMPT)) { return 0; }
    uint64_t t = vx_rdtsc();
    if (t - L->last_chk >= L->tsc_hz / 10u) {
        L->last_chk = t;
        uint32_t now = lnx_secs(L);
        if (L->gexits != L->seen) {              /* guest exits since the last look: a quiet stretch (if any) has ended */
            if (L->quiet) {
                uint32_t gap = secs_between(L->active_t, L->quiet_t);
                if (gap > L->gap_max) { L->gap_max = gap; }
#ifdef P3E_MEASURE_GAP
                serial_puts("BOX-STRETCH: a quiet stretch ended: beats="); put_dec64(L->qbeats);
                serial_puts(" secs="); put_dec64(gap); serial_puts(" longest so far="); put_dec64(L->gap_max);
                serial_puts(" exits="); put_dec64(L->nexit); serial_puts("\n");
#endif
            }
#ifdef P3E_MEASURE_GAP
            L->qbeats = 0;
#endif
            L->seen = L->gexits; L->active_t = now; L->quiet = 0;
        } else {
            L->quiet = 1; L->quiet_t = now;
#ifdef P3E_MEASURE_GAP
            L->qbeats++;
#endif
#ifndef PLANT_BOX_STOP_NEVER                     /* PLANT_BOX_STOP_NEVER removes the rule: only the driver's ceiling ends the boot */
            if (secs_between(L->active_t, now) >= BOX_STOP_WINDOW_S) {
                row_add(R_PREEMPT, 0, 2u, 0, secs_between(L->active_t, now), V_END);   /* this exit IS the stop row */
                L->stopmsg = "no guest exit for window";
                L->stopwin = 1;
                return 1;
            }
#endif
        }
    }
    lnx_note(CL_TICK, 2u, R_PREEMPT, 0, 0, L->hb, V_TICK);
    return 0;
}

/* HLT with interrupts ON (C9 P3j): the guest is idle and waits for an interrupt. The box waits INSIDE the exit, on the guest's VIRTUAL clock
 * (vnow), for the 8254's next edge, the only wake source it has, then returns with the edge raised; the interrupt window the next entry
 * asks is the delivery. THE WAIT IS THE GUEST'S OWN TIME: the ledger counts what the box took from the guest and an idle wait took nothing,
 * so the span is left out of it by moving the exit's start (t_b) on by exactly that span; the guest's clock then advances by the whole wait.
 * A wait served in the handler and charged would put the guest's clock back across it and the edge (computed on that clock) would be missed
 * by every guest that waits on it. Returns 1 to end the guest: nothing can wake it (the timer's channel is not loaded or has already fired
 * its one edge, or its line is masked), or the wait outlasts the stop window of virtual time (the loop's own bound, since a handler that
 * loops never returns to the box's timer and the window rule of on_tick cannot see it). */
static int lnx_idle(struct lnx *L) {
    uint64_t t_i = vx_rdtsc();
    uint64_t t0 = vnow(L);
    for (;;) {
        if (P3M4D_STOP(L)) { return 1; }              /* C9-P3m4d: the lab scenario's stop rule (0 in the product build) */
        p3m4e_idle(L);                                /* C9-P3m4e */
        uint64_t now = vnow(L);
        ch0_poll(L, now);
#ifndef PLANT_SH1_K3_NO_RAISE                    /* sh1_k3 */
        sh1_k3_wake(L);                           /* sh1_k3 */
#endif                                           /* sh1_k3 */
        p3m4b_poll(L);                                /* C9-P3m4b: a message vector is a wake source too, when message service is armed and no line is wired */
        dvx_poll(L);                                  /* C9-IP6b: the controller's line is a wake source too */
        if (pic_pick(L) >= 0) { break; }
        SH1_K14_WAIT   /* sh1_k14 */
        if (P3M4B_IDLE_MAY_WAKE) { goto p3m4b_may_wake; }   /* C9-P3m4b: message service is armed: the halt may be woken by a message, so it is not ended for `nothing can wake it` */
        if ((ch0_next(L, now) == 0 || (L->pic[0].imr & 1u)) && !L->dv.wired) {
            row_add(R_HLT, 0, 2u, 0, 0, V_END);
            L->stopmsg = "HLT with interrupts on and nothing that can wake the guest";
            return 1;
        }
        p3m4b_may_wake: ;                             /* C9-P3m4b: the rule above is skipped, the loop's own bound below is not */
        if (!g_guest_standing)   /* sh1_p5t */
#ifndef PLANT_BOX_IDLE_UNBOUNDED                  /* PLANT_BOX_IDLE_UNBOUNDED removes the loop's own bound: a wait nothing ends is ended only by the driver's ceiling */
        if (tspan(now, t0) > L->tsc_hz * (uint64_t)BOX_STOP_WINDOW_S) {
            row_add(R_HLT, 0, 2u, 0, BOX_STOP_WINDOW_S, V_END);
            L->stopmsg = "no guest exit for window";
            L->stopwin = 1;
            return 1;
        }
#endif
        __asm__ volatile("pause");
    }
#ifndef PLANT_BOX_IDLE_CHARGED                    /* PLANT_BOX_IDLE_CHARGED leaves the span in the ledger: the guest's clock stops across the wait */
    uint64_t span = vx_rdtsc() - t_i;
    L->idle_ticks += span;
    L->t_b += span;
#endif
    return 0;
}

/* One guest exit. Returns 1 to end the guest (L->stopmsg says why). */
static int on_exit_lnx_one(struct lnx *L, uint32_t reason) {
    switch (reason) {
    case R_CPUID: on_cpuid(L); return 0;
    case R_RDMSR: return on_msr(L, 0);
    case R_WRMSR: return on_msr(L, 1);
    case R_CR:    return on_cr(L);
    case R_IO:    return on_io_lnx(L);
    case R_EPT_VIOL: return on_ept_lnx(L);
    case R_PREEMPT:  return on_tick(L);
    case R_EXT_INTR:                                                     /* C9-IP6b */
        if (L->dv.wired) { return dvx_extint(L); }
#ifndef PLANT_P3M4B_NO_LINE_REFUSES                                          /* C9-P3m4b: PLANT_P3M4B_NO_LINE_REFUSES restores the exit rule as it was before this unit */
        if (g_p3m4b_armed) { return p3m4b_extint(L); }                       /* C9-P3m4b: message service is armed: the exit is served with no wired line */
#endif                                                                       /* C9-P3m4b */
        row_add(reason, vx_vmread(F_EXIT_QUAL), 2u, 0, 0, V_REFUSED);       /* no line is open for this run: an exit the box does not serve, as before */
        L->stopmsg = "an exit the box does not serve";
        return 1;
    case R_INTR_WINDOW:
        if (lnx_deliver(L, R_INTR_WINDOW)) { return 0; }
        lnx_note(CL_TICK, 2u, R_INTR_WINDOW, 0, 0, L->hb, V_TICK);       /* the request went away before the window opened */
        return 0;
    case R_HLT:
#ifndef PLANT_BOX_IDLE_IGNORES_IF                 /* PLANT_BOX_IDLE_IGNORES_IF serves every halt as an idle wait, the guest's own halt included */
        if ((vx_vmread(F_GUEST_RFLAGS) & 0x200ull) == 0) {               /* HLT with interrupts OFF is the guest's own halt: nothing can wake it, and it ends the guest */
            row_add(R_HLT, 0, 2u, 0, 0, V_END);
            L->stopmsg = "HLT";
            return 1;
        }
#endif
        if (lnx_idle(L)) { return 1; }                                   /* the guest was ended (its END row is this exit's one row, so the exit is not also counted as served) */
        L->nidle++;
        lnx_note(CL_IDLE, 2u, R_HLT, 0, 0, L->nidle, V_SERVED);          /* the wait was served: the exit is counted once, in its own class */
        lnx_skip();
        return 0;
    default:
        row_add(reason, vx_vmread(F_EXIT_QUAL), 2u, 0, 0, V_REFUSED);
        L->stopmsg = "an exit the box does not serve";
        return 1;
    }
}
static int on_exit_lnx(struct lnx *L, uint32_t reason) {
    L->nexit++;
    int own = (reason != R_PREEMPT && reason != R_INTR_WINDOW && reason != R_EXT_INTR);          /* the box's own timer and window, and the host's line, are not the guest's asks */
    if (own) { L->gexits++; }
    int stop = on_exit_lnx_one(L, reason);
    if (!stop) { lnx_arm(L); }
    return stop;
}

/* sh1_p5k BEGIN P5K_MEASURE ═════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE KEY ROAD's TIME, MEASURED (AWIG-SH1 P5KM), the second region: the box's run loop reads two calls, the exit's service and the entry; each stands behind a wrapper of the same name (defined after the exit's one definition and before
 * box_run, so the loop's lines read unchanged). The exit's wrapper classifies the turn's end where the loop ends it: it reads the stop, the turn-end request and the preemption reason BEFORE the base line pauses the turn
 * (stop first, then the timer with a form at once, then a form, then the timer: every end is counted once). The entry's wrapper keeps the TSC of each entry's round trip from the first form. */
#ifdef P5K_MEASURE
/* THE WAITING REQUEST (mtr :11248 M14): the controller line in the slave's requests at an exit, and which gate holds it. */ /* sh1_k3 */
/* The ranking is pic_req's own, CALLED on a probe that leaves one request in the pair; the six bytes are put back (lab-only, one thread). */ /* sh1_k3 */
static void p5km_k3_waiting(struct lnx *L) {                                                                     /* sh1_k3 */
    struct vpic *m = &L->pic[0], *s = &L->pic[1];                                                                /* sh1_k3 */
    const uint8_t bit = (uint8_t)(1u << (g_p3m4e_st->line - 8u));                                                /* sh1_k3 */
    const uint8_t sv[6] = { m->irr, m->imr, m->isr, s->irr, s->imr, s->isr };                                    /* sh1_k3 */
    uint32_t pi, line;                                                                                           /* sh1_k3 */
    p5km_k3_wait++;                                                                                              /* sh1_k3 */
    if (s->imr & bit) { p5km_k3_wait_smask++; }                                                                  /* sh1_k3 */
    if (m->imr & 4u) { p5km_k3_wait_mmask++; }                                                                   /* sh1_k3 */
    if ((vx_vmread(F_GUEST_RFLAGS) & 0x200ull) == 0) { p5km_k3_wait_if++; }                                      /* sh1_k3 */
    if (vx_vmread(F_GUEST_INTRBLK) & 3ull) { p5km_k3_wait_blk++; }                                               /* sh1_k3 */
    if (vx_vmread(F_GUEST_ACTIVITY) != 0) { p5km_k3_wait_act++; }                                                /* sh1_k3 */
    m->irr = 0; m->imr = 0; m->isr = 0; s->irr = bit; s->imr = 0;                                                /* sh1_k3 */
    if (!pic_req(L, &pi, &line)) { p5km_k3_wait_sserv++; }                                                       /* sh1_k3 */
    m->irr = 0; m->imr = 0; m->isr = sv[2]; s->irr = bit; s->imr = 0; s->isr = 0;                                /* sh1_k3 */
    if (!pic_req(L, &pi, &line)) { p5km_k3_wait_mserv++; }                                                       /* sh1_k3 */
    m->irr = sv[0]; m->imr = sv[1]; m->isr = sv[2]; s->irr = sv[3]; s->imr = sv[4]; s->isr = sv[5];              /* sh1_k3 */
}                                                                                                                /* sh1_k3 */
/* THE BODY'S OWN CLOCK (mtr :11252 M15): at the first exit after each 5 s of the measure's wall time, one line of K3's counts and the guest's place. */ /* sh1_k3 */
static void p5km_k3_tick(struct lnx *L) {                                                                        /* sh1_k3 */
    const uint64_t now = vx_rdtsc(), step = 5u * L->tsc_hz;                                                      /* sh1_k3 */
    if (step == 0) { return; }                                                                                   /* sh1_k3 */
    if (p5km_k3_next == 0) { p5km_k3_next = p5km_wall0 + step; }                                                 /* sh1_k3 */
    if (now < p5km_k3_next) { return; }                                                                          /* sh1_k3 */
    p5km_k3_next = p5km_wall0 + ((now - p5km_wall0) / step + 1u) * step;                                         /* sh1_k3 */
    serial_puts("P5K-MEASURE-T wall-tsc="); put_dec64(now - p5km_wall0);                                         /* sh1_k3 */
    serial_puts(" forms="); put_dec64(p5km_forms);                                                               /* sh1_k3 */
    serial_puts(" k3-raises="); put_dec64(p5km_k3_raises);                                                       /* sh1_k3 */
    serial_puts(" k3-busy-irr="); put_dec64(p5km_k3_busy_irr);                                                   /* sh1_k3 */
    serial_puts(" k3-busy-isr="); put_dec64(p5km_k3_busy_isr);                                                   /* sh1_k3 */
    serial_puts(" k3-cut="); put_dec64(p5km_k3_cut);                                                             /* sh1_k3 */
    serial_puts(" k3-cut-line="); put_dec64(p5km_k3_cut_line);                                                   /* sh1_k3 */
    serial_puts(" k3-cut-ext="); put_dec64(p5km_k3_cut_ext);                                                     /* sh1_k3 */
    serial_puts(" k3-wait="); put_dec64(p5km_k3_wait);                                                           /* sh1_k3 */
    serial_puts(" k3-wait-smask="); put_dec64(p5km_k3_wait_smask);                                               /* sh1_k3 */
    serial_puts(" k3-wait-sserv="); put_dec64(p5km_k3_wait_sserv);                                               /* sh1_k3 */
    serial_puts(" k3-wait-mmask="); put_dec64(p5km_k3_wait_mmask);                                               /* sh1_k3 */
    serial_puts(" k3-wait-mserv="); put_dec64(p5km_k3_wait_mserv);                                               /* sh1_k3 */
    serial_puts(" k3-wait-if="); put_dec64(p5km_k3_wait_if);                                                     /* sh1_k3 */
    serial_puts(" k3-wait-blk="); put_dec64(p5km_k3_wait_blk);                                                   /* sh1_k3 */
    serial_puts(" k3-wait-act="); put_dec64(p5km_k3_wait_act);                                                   /* sh1_k3 */
    serial_puts(" nraise="); put_dec64(L->nraise);                                                               /* sh1_k5 */
    serial_puts(" nirq="); put_dec64(L->nirq);                                                                   /* sh1_k5 */
    serial_puts(" ch0-mode="); put_dec64(L->ch[0].mode);                                                         /* sh1_k5 */
    serial_puts(" rip="); put_hex(vx_vmread(F_GUEST_RIP));                                                       /* sh1_k3 */
    serial_puts(" rflags="); put_hex(vx_vmread(F_GUEST_RFLAGS));                                                 /* sh1_k3 */
    serial_puts("\n");                                                                                           /* sh1_k3 */
}                                                                                                                /* sh1_k3 */
static int p5km_exit(struct lnx *L, uint32_t reason) {
    uint64_t k3_idt = vx_vmread(F_IDT_VECTORING);                                                            /* sh1_k3 */
    if (p5km_on != 0 && (k3_idt & 0x80000000ull) != 0) { p5km_k3_cut++; if (g_p3m4e_st != 0 && (uint32_t)(k3_idt & 0xFFull) == (uint32_t)L->pic[1].base + (uint32_t)g_p3m4e_st->line - 8u) { p5km_k3_cut_line++; } if (reason == R_EXT_INTR) { p5km_k3_cut_ext++; } }   /* sh1_k3 */
    if (p5km_on != 0 && g_p3m4e_st != 0 && (L->pic[1].irr & (uint8_t)(1u << (g_p3m4e_st->line - 8u))) != 0) { p5km_k3_waiting(L); } /* sh1_k3 */
    if (p5km_on != 0) { p5km_k3_tick(L); }                                                                       /* sh1_k3 */
    int rc = on_exit_lnx(L, reason);
    if (p5km_on != 0 && rc == 0 && g_guest_standing) {
        const struct sh1_p5t_handle *h = sh1_p5t_handle();
        if (h->stop != 0) { p5km_t_stop++; }
        else if (h->end_req != 0 && reason == R_PREEMPT) { p5km_t_other++; }
        else if (h->end_req != 0) { p5km_t_form++; }
        else if (reason == R_PREEMPT) { p5km_t_timer++; }
    }
    return rc;
}
#define on_exit_lnx(L, r) p5km_exit(L, r)
static int p5km_enter(struct vmx_gprs *g, int launched) {
    uint64_t t = vx_rdtsc();
    int rc = vmx_enter(g, launched);
    if (p5km_on != 0) { p5km_run += vx_rdtsc() - t; }
    return rc;
}
#define vmx_enter(g, l) p5km_enter(g, l)
#endif
/* sh1_p5k END */

/* the class rows, after the full rows: a class's repeats, and the exit number of its first (a full row) */
static void lnx_class_print(const struct lnx *L) {
    for (uint32_t c = 0; c < NCLASS; c++) {
        for (uint32_t d = 0; d < 2u; d++) {
            uint32_t slot = c * 2u + d;
            if (L->first[slot] == 0) { continue; }
            serial_puts("BOX-CLASS: "); serial_puts(cl_name[c]);
            if (c == CL_IRQ) { serial_puts(d ? "-L4" : ""); }                /* the delivery class, by line: IRQ0 the timer's line 0, IRQ0-L4 the UART's line 4 */
            else { serial_puts(c == CL_CPUID || c == CL_CR0 || c == CL_TICK || c == CL_IDLE ? "" : d ? "-IN" : "-OUT"); }
            serial_puts(" kind="); serial_puts(kd_name[cl_kind[c]]);
            serial_puts(" exits="); put_dec64(L->cnt[slot]);
            serial_puts(" first="); put_dec64(L->first[slot]);
            serial_puts("\n");
        }
    }
}

/* ── the host's MSRs the box performs for the guest: saved at the entry, put back at the end ────────── */
static void lnx_msr_save(struct lnx *L) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < BOX_NMSR && n < 8u; i++) { if (box_msrs[i].wr == H_HOST) { L->sv[n++] = vx_rdmsr(box_msrs[i].msr); } }
}
static void lnx_msr_restore(struct lnx *L) {
    uint32_t n = 0;
    for (uint32_t i = 0; i < BOX_NMSR && n < 8u; i++) { if (box_msrs[i].wr == H_HOST) { vx_wrmsr(box_msrs[i].msr, L->sv[n++]); } }
}

/* ── the module, its header, and the load by the boot protocol ─────────────────────────────────────── */
/* the module header, after the 8-byte magic: LNX1, koff klen ioff ilen ram_mib coff clen (u32 each) */
static const char *lnx_check(const uint8_t *mod, uint64_t modlen, uint32_t *rmib_out) {
    if (modlen < 8u + 32u) { return "linux module: header cut short"; }
    uint32_t koff = rd32(mod, 12), klen = rd32(mod, 16), ioff = rd32(mod, 20), ilen = rd32(mod, 24), rmib = rd32(mod, 28);
    uint32_t coff = rd32(mod, 32), clen = rd32(mod, 36);
    if ((uint64_t)koff + klen > modlen || (uint64_t)ioff + ilen > modlen || (uint64_t)coff + clen > modlen) { return "linux module: a part lies outside the module"; }
    if (rmib < 16u || rmib > 512u || (rmib & 1u)) { return "linux module: RAM size is not an even number of MiB between 16 and 512"; }
    if (clen > 2000u) { return "linux module: command line too long"; }
    const uint8_t *k = mod + koff;
    if (klen < 0x300u || k[0x1FE] != 0x55 || k[0x1FF] != 0xAA || rd32(k, 0x202) != 0x53726448u) { return "linux module: kernel image has no boot header"; }
    uint32_t pm_off = ((k[0x1F1] ? (uint32_t)k[0x1F1] : 4u) + 1u) * 512u;
    if (pm_off >= klen) { return "linux module: setup sectors run past the image"; }
    uint64_t pref = rd64(k, 0x258), init_size = rd32(k, 0x260);
    if (pref == 0) { pref = 0x1000000ull; }
    uint64_t size = (uint64_t)rmib << 20;
    if (pref + init_size + ilen + 0x1000ull > size) { return "linux module: RAM is smaller than the kernel's own init_size"; }
    if (LNX_KERNEL_GPA + (klen - pm_off) >= size) { return "linux module: RAM is smaller than the kernel image"; }
    *rmib_out = rmib;
    return 0;
}

static void lnx_load(struct lnx *L, const uint8_t *mod, uint64_t *entry_gpa) {
    uint32_t koff = rd32(mod, 12), klen = rd32(mod, 16), ioff = rd32(mod, 20), ilen = rd32(mod, 24);
    uint32_t coff = rd32(mod, 32), clen = rd32(mod, 36);
    const uint8_t *k = mod + koff;
    uint32_t setup_sects = k[0x1F1] ? k[0x1F1] : 4u;
    uint32_t pm_off = (setup_sects + 1u) * 512u;
    uint32_t pm_len = klen - pm_off;
    uint8_t *ram = (uint8_t *)phys_to_virt(L->base);
    uint64_t G = L->base;                                       /* C9-IP6a: the RAM run's GUEST-physical base is its HOST-physical base: every address handed to the kernel is G + an offset into the run */
    bcopy(ram + LNX_KERNEL_GPA, k + pm_off, pm_len);
    uint64_t igoff = (L->size - ilen) & ~0xFFFull;
    uint64_t igpa = G + igoff;
    if (ilen) { bcopy(ram + igoff, mod + ioff, ilen); }
    uint8_t *bp = ram + LNX_ZP_GPA;
    uint32_t hlen = 0x202u + k[0x201];
    for (uint32_t i = 0x1F1u; i < hlen && i < 0x2D0u; i++) { bp[i] = k[i]; }
    bp[0x210] = 0xFF;                                           /* type_of_loader: an unregistered loader */
    bp[0x211] = (uint8_t)(k[0x211] | 1u);                       /* loadflags: loaded high */
    wr32(bp, 0x218, (uint32_t)igpa); wr32(bp, 0x21C, ilen);
    wr32(bp, 0x228, (uint32_t)(G + LNX_CMDLINE_GPA));           /* cmd_line_ptr */
    bcopy(ram + LNX_CMDLINE_GPA, mod + coff, clen); ram[LNX_CMDLINE_GPA + clen] = 0;
    /* the memory map the kernel is told (C9-IP6a): one small usable range on frames of its own at 0, and the RAM run at its HOST-physical base.
     * Every other page of the first mebibyte answers reads with all-ones and is neither RAM nor in this map (the first-mebibyte mapping, box_run). */
    uint32_t ne = 0;
    wr64(bp, 0x2D0 + 20 * ne, 0);           wr64(bp, 0x2D0 + 20 * ne + 8, LNX_LOW_END);          wr32(bp, 0x2D0 + 20 * ne + 16, 1); ne++;
    wr64(bp, 0x2D0 + 20 * ne, G);           wr64(bp, 0x2D0 + 20 * ne + 8, L->size);              wr32(bp, 0x2D0 + 20 * ne + 16, 1); ne++;
    bp[0x1E8] = (uint8_t)ne;
    wr32(bp, 0x1E0, 0);                                         /* alt_mem_k: none (the map above is the one statement) */
    *entry_gpa = G + rd32(k, 0x214);                            /* code32_start (the nominal load address 0x100000, plus the RAM's guest-physical base) */
    serial_puts("BOX-LOAD: ram="); put_dec64(L->size >> 20); serial_puts("MiB base="); put_hex(L->base);
    serial_puts(" gpa-base="); put_hex(G);
    serial_puts(" kernel="); put_hex(pm_len); serial_puts(" init_size="); put_hex(rd32(k, 0x260));
    serial_puts(" initrd="); put_hex(igpa); serial_puts("+"); put_hex(ilen);
    serial_puts(" entry="); put_hex(*entry_gpa); serial_puts(" cmdline=\""); serial_puts((const char *)(ram + LNX_CMDLINE_GPA)); serial_puts("\"\n");
}

static void none(const char *why) {
    sh1_k9_keep(1, why);   /* sh1_k9 */
    serial_puts("BOX: none ("); serial_puts(why); serial_puts(")\n");
}

static void free_all(void) {
    if (box.lnx != 0) {                          /* the Linux guest's own frames, and its RAM run, go back to the pool */
        struct lnx *L = LNX();
        uint64_t *lf[] = { &L->pd3, &L->pt3, &L->ones, &L->sink, &L->ptx, &L->pcx.pdpt, &L->pcx.pd, &L->pcx.pt, &L->pcn.pd, &L->pcn.pt };   /* C9-P3k: the window's tables; C9-P3m3: and the second function's own (0 where it shares) */
        for (uint32_t i = 0; i < sizeof(lf) / sizeof(lf[0]); i++) {
            if (*lf[i] != 0) { pmm_free((uint32_t)*lf[i]); *lf[i] = 0; }
        }
        for (uint32_t i = 0; i < LNX_LOW_PAGES; i++) {   /* C9-IP6a: the low usable range's own frames */
            if (L->low[i] != 0) { pmm_free((uint32_t)L->low[i]); L->low[i] = 0; }
        }
        if (L->base != 0) {
            for (uint64_t o = 0; o < L->size; o += FRAME_SIZE) { pmm_free((uint32_t)(L->base + o)); }
            L->base = 0;
        }
    }
    uint64_t *f[] = { &box.vmxon, &box.vmcs, &box.ioa, &box.iob, &box.msr, &box.pml4, &box.pdpt, &box.pd, &box.pt,
                      &box.gcode, &box.gdata, &box.trail, &box.pt2, &box.canary, &box.lnx };
    for (uint32_t i = 0; i < sizeof(f) / sizeof(f[0]); i++) {
        if (*f[i] != 0) { pmm_free((uint32_t)*f[i]); *f[i] = 0; }
    }
}

static void put_frame(const char *name, uint64_t pa) {
    int own = fr_owned(pa);
    serial_puts(" "); serial_puts(name); serial_puts("=0x"); serial_puthex64(pa);
    serial_puts(own == 1 ? "/alloc" : "/NOT-ALLOC");
}

/* THE MEASURE OF THE GUEST'S CLOCK (F2): the host's TSC rate, taken once at the box's entry against the host PIT tick the body's own
 * clock_selfcheck left running (pit_init(1000), the body's own tick counter), over BOX_REF_TICKS ticks, with each end read as a (tick, TSC)
 * pair that no tick separated. No rate is stated: the answer is whatever the machine's TSC did across that many real milliseconds.
 * Returns the TSC rate in Hz, or 0 when the body's tick is not running (interrupts off, or no tick within the bound). */
static uint64_t box_measure_tsc_hz(uint32_t span, uint64_t *tsc_out) {
    uint64_t rf;
    __asm__ volatile("pushfq; pop %0" : "=r"(rf));
    if ((rf & 0x200u) == 0) { return 0; }
    uint64_t guard = 0;
    uint32_t t0 = ticks_get();
    while (ticks_get() == t0) { if (++guard > 2000000000ull) { return 0; } __asm__ volatile("pause"); }
    uint32_t a, x; uint64_t ca;
    do { a = ticks_get(); ca = vx_rdtsc(); x = ticks_get(); } while (a != x);
    while ((uint32_t)(ticks_get() - a) < span) { if (++guard > 4000000000ull) { return 0; } __asm__ volatile("pause"); }
    uint32_t b, y; uint64_t cb;
    do { b = ticks_get(); cb = vx_rdtsc(); y = ticks_get(); } while (b != y);
    if (b == a) { return 0; }
    if (tsc_out) { *tsc_out = cb - ca; }
    return (cb - ca) * BOX_REF_HZ / (uint64_t)(b - a);
}

#if defined(PLANT_SH1_K8_FIRST_DECODE_OFF)                               /* sh1_k8 */
/* sh1_k8, LAB ONLY (the product object holds none of it): the first USB controller on bus 0 is given the command value the laptop's first controller was left with (memory decode off), by the box's own
 * sh1_k8: configuration port, before the scan; a lab machine of two controllers then shows the scan one that is passed over and one that answers. */
static void pcx_k8_first_decode_off(void) {                              /* sh1_k8 */
    for (uint32_t d = 0; d < 32u; d++) {                                 /* sh1_k8 */
        for (uint32_t f = 0; f < 8u; f++) {                              /* sh1_k8 */
            if ((pcx_cr(d, f, 0) & 0xFFFFu) == 0xFFFFu) { if (f == 0) { break; } continue; }   /* sh1_k8 */
            if ((pcx_cr(d, f, 8) >> 8) == PCX_CLS_XHCI) {                /* sh1_k8 */
                pcx_outl(0xCF8, 0x80000000u | (d << 11) | (f << 8) | 4u);   /* sh1_k8 */
                pcx_outl(0xCFC, 0x00000000u);                            /* sh1_k8: command 0x0000, status bits written zero (they are write-one-to-clear) */
                return;                                                  /* sh1_k8 */
            }                                                            /* sh1_k8 */
            if (f == 0 && !((pcx_cr(d, f, 0xC) >> 16) & 0x80u)) { break; }   /* sh1_k8 */
        }                                                                /* sh1_k8 */
    }                                                                    /* sh1_k8 */
}                                                                        /* sh1_k8 */
#endif                                                                   /* sh1_k8 */
void box_run(void) {
    if (g_guest_module_phys == 0) { none("no guest module"); return; }

    /* THE REACH: VMX offered, firmware-enabled, EPT and unrestricted guest offered (A0 reads these) */
    uint32_t ecx1;
    __asm__ volatile("cpuid" : "=c"(ecx1) : "a"(1u), "c"(0u) : "ebx", "edx");
    if (((ecx1 >> 5) & 1u) == 0) { none("VMX is not offered by this CPU"); return; }
    uint64_t featctl = vx_rdmsr(0x3Au);
    if ((featctl & 1u) == 0 || (featctl & 4u) == 0) { none("feature control does not enable VMX outside SMX"); return; }
    uint64_t basic = vx_rdmsr(0x480u);
    int use_true = (int)((basic >> 55) & 1u);
    uint64_t eptcap = vx_rdmsr(0x48Cu);
    uint32_t pin, proc, proc2, xit, ent, proc_win = 0;
    if (ctl_adjust(use_true ? 0x48Du : 0x481u, (1u << 0) | (1u << 3), &pin) != 0) { none("pin-based controls not offered"); return; }
    if (ctl_adjust(use_true ? 0x48Eu : 0x482u, (1u << 7) | (1u << 25) | (1u << 28) | (1u << 31), &proc) != 0) { none("processor-based controls not offered"); return; }
    if (ctl_adjust(0x48Bu, (1u << 1) | (1u << 7), &proc2) != 0) { none("EPT and unrestricted guest are not offered"); return; }
    if (((eptcap >> 6) & 1u) == 0 || ((eptcap >> 14) & 1u) == 0) { none("EPT four-level walk or write-back type not offered"); return; }
    if (ctl_adjust(use_true ? 0x48Fu : 0x483u, (1u << 9) | (1u << 20) | (1u << 21), &xit) != 0) { none("exit controls not offered"); return; }
    if (ctl_adjust(use_true ? 0x490u : 0x484u, (1u << 15), &ent) != 0) { none("entry controls not offered"); return; }
    /* A guest module longer than one frame that opens with "LNX1" after the magic is the Linux guest (C9 P3e-A);
     * every other module keeps the probe guest's one-frame limit. */
    int lnx = 0;
    uint32_t lnx_mib = 0;
    if (g_guest_module_len > FRAME_SIZE && rd32((const uint8_t *)phys_to_virt(g_guest_module_phys), 8) == LNX_MAGIC) { lnx = 1; }
    if (!lnx && (g_guest_module_len < BOX_ENTRY_OFFSET + 1u || g_guest_module_len > FRAME_SIZE)) { none("guest module length is outside one frame"); return; }
    if (lnx) {
        const char *why = lnx_check((const uint8_t *)phys_to_virt(g_guest_module_phys), g_guest_module_len, &lnx_mib);
        if (why) { none(why); return; }
        if (((eptcap >> 16) & 1u) == 0) { none("EPT 2 MiB pages are not offered"); return; }
        if (((eptcap >> 20) & 1u) == 0 || (((eptcap >> 25) & 1u) == 0 && ((eptcap >> 26) & 1u) == 0)) { none("INVEPT is not offered"); return; }
        if (((vx_rdmsr(use_true ? 0x48Du : 0x481u) >> 32 >> 6) & 1u) == 0) { none("the VMX-preemption timer is not offered"); return; }
        /* the Linux guest only (the probe guest's controls are untouched): TSC offsetting (bit 3) for the guest's virtual clock, and the interrupt window (bit 2) */
        if (ctl_adjust(use_true ? 0x48Eu : 0x482u, (1u << 3) | (1u << 7) | (1u << 25) | (1u << 28) | (1u << 31), &proc) != 0) { none("TSC offsetting is not offered"); return; }
        if (ctl_adjust(use_true ? 0x48Eu : 0x482u, (1u << 2) | (1u << 3) | (1u << 7) | (1u << 25) | (1u << 28) | (1u << 31), &proc_win) != 0) { none("interrupt-window exiting is not offered"); return; }
    }

    /* THE FRAMES: every structure a single pmm_alloc frame */
    struct pcx pre;                              /* C9-P3k: the reach of the real controller, taken before the pool is counted (marked region) */
    for (uint32_t i = 0; i < sizeof(pre); i++) { ((uint8_t *)&pre)[i] = 0; }
    struct pcx pre2;                             /* C9-P3m1: the second function's reach, likewise (marked region) */
    struct p3m4d_state p3m4d_st;                 /* C9-P3m4d: the unit's state lives in this frame, not in .bss (it is born at the bring-up below and read for the last time at the leave) */
    for (uint32_t i = 0; i < sizeof(p3m4d_st); i++) { ((uint8_t *)&p3m4d_st)[i] = 0; }   /* C9-P3m4d */
    struct p3m4e_vl p3m4e_st;                    /* C9-P3m4e: the unit's state lives in this frame as well */
    for (uint32_t i = 0; i < sizeof(p3m4e_st); i++) { ((uint8_t *)&p3m4e_st)[i] = 0; }   /* C9-P3m4e */
    for (uint32_t i = 0; i < sizeof(pre2); i++) { ((uint8_t *)&pre2)[i] = 0; }   /* C9-P3m1 */
#if defined(PLANT_SH1_K8_FIRST_DECODE_OFF)                               /* sh1_k8 */
    if (lnx) { pcx_k8_first_decode_off(); }                              /* sh1_k8: LAB ONLY: the first controller's decode is turned off before the scan */
#endif                                                                   /* sh1_k8 */
    if (lnx) { pcx_reach(&pre, PCX_CLS_XHCI); pcx_reach(&pre2, PCX_CLS_NVME); }            /* C9-P3k; C9-P3m1: the xHCI, then the NVM Express controller */
#if defined(SHELL_ON_STICK) && !defined(PLANT_SH1_K24_OFF)   /* sh1_k24 */
    if (pre2.seen) { pre2.seen = 0; serial_puts("BOX-PCI-SECOND: found, not presented (the stick presents the USB controller only)\n"); }   /* sh1_k24 */
#endif   /* sh1_k24 */
    if (lnx && (pre.seen || pre2.seen)) { p3m4b_bringup(); }   /* C9-P3m4b: the entered local APIC state is read before the pool is counted (the device map may take table frames); nothing is read on a boot with no device to message */
    if (lnx) { p3m4d_bringup(&pre, &pre2, &p3m4d_st); }   /* C9-P3m4d: the word, the destination and the capability rows; the ONE table-page map, before the pool is counted; nothing unless armed */
    if (lnx) { P3M4C_SWITCH(); }                 /* C9-P3m4c: the lab scenario's host switch to x2APIC mode, after the entered local APIC state is read (nothing in the product build) */
    uint32_t pool0 = pmm_free_count();           /* the pool before the box takes anything (BOX-POOL compares it at the end) */
    box.vmxon = fr_new(); box.vmcs = fr_new(); box.ioa = fr_new(); box.iob = fr_new(); box.msr = fr_new();
    box.pml4 = fr_new(); box.pdpt = fr_new(); box.pd = fr_new(); box.pt = fr_new();
    box.gcode = fr_new(); box.gdata = fr_new(); box.trail = fr_new();
    if (!box.vmxon || !box.vmcs || !box.ioa || !box.iob || !box.msr || !box.pml4 || !box.pdpt || !box.pd || !box.pt
        || !box.gcode || !box.gdata || !box.trail) {
        free_all(); none("out of frames"); return;
    }
    int ram_owned = 0;
    if (lnx) {                                   /* the Linux guest's state frame, its window frames and its RAM run */
        box.lnx = fr_new();
        int ok = (box.lnx != 0);
        if (ok) {
            struct lnx *L = LNX();
            L->pd3 = fr_new(); L->pt3 = fr_new(); L->ones = fr_new(); L->sink = fr_new();
            L->size = (uint64_t)lnx_mib << 20;
            uint32_t before = pmm_free_count();
            L->base = pmm_take_run(lnx_mib << 8, 512u);     /* one contiguous run, on a 2 MiB boundary */
            ram_owned = (L->base != 0 && before - pmm_free_count() == (lnx_mib << 8));
            ok = (L->pd3 && L->pt3 && L->ones && L->sink && L->base);
        }
        if (!ok) { free_all(); none("out of frames (the guest's RAM run needs one contiguous run)"); return; }
        if (LNX()->base + LNX()->size > LNX_FIRST_GIB) { free_all(); none("the guest's RAM run lies above the first GiB (the layout is built inside it)"); return; }   /* C9-IP6a */
    }
    box.nrows = box.served = box.refused = 0;
    uint64_t vmcs_pa = box.vmcs;
#ifdef PLANT_BOX_VMCS_NONALLOC
    {   /* PLANT (A3b): the VMCS at a frame the allocator does NOT hold (freed at once, never re-taken) */
        uint32_t stale = pmm_alloc();
        pmm_free(stale);
        pmm_free((uint32_t)box.vmcs);
        box.vmcs = 0;
        vmcs_pa = stale;
    }
#endif
#ifdef PLANT_BOX_STATIC_PAGE
    pmm_free((uint32_t)box.vmcs);
    box.vmcs = 0;
    vmcs_pa = (uint64_t)(uintptr_t)box_static_vmcs;   /* the body image is identity-mapped below 4 MiB */
#endif
    uint64_t rev = basic & 0x7FFFFFFFull;
    *(uint32_t *)phys_to_virt(box.vmxon) = (uint32_t)rev;
    {
        uint8_t *vc = (uint8_t *)phys_to_virt(vmcs_pa);
        for (uint32_t i = 0; i < FRAME_SIZE; i++) { vc[i] = 0; }
        *(uint32_t *)vc = (uint32_t)rev;
    }
    fr_fill(box.ioa, 0xFF); fr_fill(box.iob, 0xFF); fr_fill(box.msr, 0xFF);

    /* the guest's code frame: the module's bytes (the magic first), and its data/stack frame */
    if (!lnx) {
        const uint8_t *src = (const uint8_t *)phys_to_virt(g_guest_module_phys);
        uint8_t *dst = (uint8_t *)phys_to_virt(box.gcode);
        for (uint64_t i = 0; i < g_guest_module_len; i++) { dst[i] = src[i]; }
    }

    /* EPT: PML4[0] -> PDPT[0] -> PD[0] -> PT; PT[1] = the code frame, PT[2] = the data frame. Nothing else. */
    uint64_t *pml4 = (uint64_t *)phys_to_virt(box.pml4);
    uint64_t *pdpt = (uint64_t *)phys_to_virt(box.pdpt);
    uint64_t *pd   = (uint64_t *)phys_to_virt(box.pd);
    uint64_t *pt   = (uint64_t *)phys_to_virt(box.pt);
    pml4[0] = box.pdpt | 7u;
    pdpt[0] = box.pd   | 7u;
    pd[0]   = box.pt   | 7u;
    pt[BOX_GUEST_CODE_GPA >> 12] = box.gcode | 7u | (6u << 3);   /* read/write/execute, write-back */
    pt[BOX_GUEST_DATA_GPA >> 12] = box.gdata | 3u | (6u << 3);   /* read/write, write-back */
    uint64_t lnx_entry = 0;
    if (lnx) {   /* the Linux guest: its RAM run by 2 MiB leaves, the one declared window by its own tables; nothing else */
        struct lnx *L = LNX();
        zero_run(L->base, L->size);              /* the guest sees no byte the body left in those frames */
        lnx_load(L, (const uint8_t *)phys_to_virt(g_guest_module_phys), &lnx_entry);
        pd[0] = 0;
        for (uint64_t o = 0; o < L->size; o += 0x200000ull) { pd[(L->base + o) >> 21] = (L->base + o) | LNX_EPT_RWX_WB | (1ull << 7); }   /* C9-IP6a: guest-physical = host-physical */
        {   /* C9-IP6a: THE FIRST MEBIBYTE ANSWERED. The kernel's early boot READS it whatever map it is told (C9-P3g0a Q1): 32 frames of their own are RAM at
             * [0, 0x20000); every other page below 1 MiB reads all-ones from the box's one shared read-only page (a floating bus: not RAM, not in the map; a
             * WRITE there still ends the guest by name); 1 MiB to 2 MiB is not mapped. The low frames are returned by free_all. */
            struct lnx *Ll = LNX();
            uint64_t *ptl = (uint64_t *)phys_to_virt(box.pt);
            for (uint32_t i = 0; i < 512u; i++) { ptl[i] = 0; }
            pd[0] = box.pt | 7u;
            for (uint32_t i = 0; i < LNX_LOW_PAGES; i++) {
                uint64_t f = fr_new();
                if (f == 0) { free_all(); none("out of frames for the first mebibyte's low range"); return; }
                Ll->low[i] = f;
                ptl[i] = f | LNX_EPT_RWX_WB;
            }
            for (uint64_t a = 0; a < LNX_ONE_MIB; a += FRAME_SIZE) {
                if (!(ptl[a >> 12] & 7ull)) { ptl[a >> 12] = Ll->ones | LNX_EPT_R_WB; }
            }
        }
        pdpt[(LNX_LAPIC_GPA >> 30) & 511u] = L->pd3 | 7u;
        ((uint64_t *)phys_to_virt(L->pd3))[(LNX_LAPIC_GPA >> 21) & 511u] = L->pt3 | 7u;
        fr_fill(L->ones, 0xFF);
        bcopy((uint8_t *)&L->pcx, (const uint8_t *)&pre, sizeof(pre));   /* C9-P3k: the reach moves into the box's state frame */
        bcopy((uint8_t *)&L->pcn, (const uint8_t *)&pre2, sizeof(pre2));   /* C9-P3m1: the second function's reach moves into the state frame */
        pcx_present(L, pml4, pdpt);              /* C9-P3k: a controller on the real bus 0, a host bridge, the window's leaves (marked region) */
        dvx_wire(L);                             /* C9-IP6b: the controller's interrupt line, if it is a level slave line (marked region) */
        uint32_t p3m4e_lent = p3m4e_lend(L);     /* C9-P3m4e */
        pcx_present_second(L);                   /* C9-P3m1: the second function, only when the line dvx_wire just decided is its own (marked region) */
        p3m4e_st.d1why = L->dv.why;              /* C9-P3m4d1 */
        p3m4e_decide(L, &p3m4e_st, p3m4e_lent);  /* C9-P3m4e */
        L->eptp = box.pml4 | (3ull << 3) | 6ull;
        L->invept_type = (((vx_rdmsr(0x48Cu) >> 25) & 1u) != 0) ? 1u : 2u;   /* single-context if offered, else all-context */
    }
#ifdef PLANT_BOX_EPT_BODY_VISIBLE
    {   /* PLANT (A2): one BODY frame, holding a canary the body writes, is mapped into the guest at the probed GPA */
        box.pt2 = fr_new();
        box.canary = fr_new();
        if (box.pt2 && box.canary) {
            uint8_t *cv = (uint8_t *)phys_to_virt(box.canary);
            for (uint32_t i = 0; i < FRAME_SIZE; i++) { cv[i] = 0xA5; }
            uint64_t *pt2 = (uint64_t *)phys_to_virt(box.pt2);
            pd[BOX_GUEST_PROBE_GPA >> 21] = box.pt2 | 7u;
            pt2[(BOX_GUEST_PROBE_GPA >> 12) & 0x1FFu] = box.canary | 3u | (6u << 3);
        }
    }
#endif

    /* THE FRAMES PRINTED ONCE, each shown as allocator-owned (or not) by the allocator's own state */
    serial_puts("BOX-FRAMES:");
    put_frame("vmxon", box.vmxon);
    put_frame("vmcs", vmcs_pa);
    put_frame("ioa", box.ioa); put_frame("iob", box.iob); put_frame("msr", box.msr);
    put_frame("pml4", box.pml4); put_frame("pdpt", box.pdpt); put_frame("pd", box.pd); put_frame("pt", box.pt);
    put_frame("gcode", box.gcode); put_frame("gdata", box.gdata); put_frame("trail", box.trail);
    if (lnx) {
        struct lnx *L = LNX();
        put_frame("lnx", box.lnx); put_frame("pd3", L->pd3); put_frame("pt3", L->pt3);
        put_frame("ones", L->ones); put_frame("sink", L->sink);
        serial_puts(" ram=0x"); serial_puthex64(L->base); serial_puts(ram_owned ? "/alloc" : "/NOT-ALLOC");
        serial_puts("+0x"); serial_puthex64(L->size);
    }
    serial_puts("\n");
    if (lnx) { set_print(); pcx_report(LNX()); }   /* C9-P3k: silent when no controller was found */

    if (lnx) {   /* the guest's clock: the measured TSC rate, and the box's timer shift (the machine's own, read from the MSR) */
        struct lnx *L = LNX();
        uint64_t span_tsc = 0;
        uint64_t hz = box_measure_tsc_hz(BOX_REF_TICKS, &span_tsc);
        if (g_guest_standing) { hz = g_sh1_p5t_hz; span_tsc = g_sh1_p5t_span; }   /* sh1_p5t */
        if (hz == 0) { free_all(); none("the body's own tick is not running, so the guest's clock cannot be measured"); return; }
        serial_puts("BOX-TSC: measured khz="); put_dec64(hz / 1000u); serial_puts(" over host ticks="); put_dec64(BOX_REF_TICKS);
        serial_puts(" tsc="); put_dec64(span_tsc); serial_puts(" (the host PIT tick is the reference, no rate is stated)\n");
        L->tsc_hz = hz;
#ifndef PLANT_SH1_K5_NO_WORD                      /* sh1_k5 */
        if (g_guest_standing) { sh1_k5_word(L); }  /* sh1_k5 */
#endif                                           /* sh1_k5 */
        L->pt_shift = (uint8_t)(vx_rdmsr(0x485u) & 0x1Fu);
        L->proc_base = proc; L->proc_win = proc_win;
        L->ch[0].gate = 1; L->ch[1].gate = 1;
    }

    /* THE QUIET BEFORE THE ENTRY: interrupts off, the legacy PIC masked for the box's duration (a host
     * interrupt during the guest would be an exit; the timer is restored after) */
    uint64_t rflags;
    __asm__ volatile("pushfq; pop %0" : "=r"(rflags));
    __asm__ volatile("cli");
    uint8_t pic_mask = vx_inb(0x21);
    vx_outb(0x21, 0xFF);
    if (lnx) { dvx_open(LNX()); }               /* C9-IP6b: the host's cascade and the controller's line, for the guest's run */
    if (lnx) { p3m4d_open(LNX()); }             /* C9-P3m4d: the printed block, then the switch-over's writes (nothing unless armed) */
    if (lnx) { p3m4d1_reconcile(LNX(), &p3m4e_st); }   /* C9-P3m4d1 */
    if (lnx) { p3m4e_open(&p3m4e_st); }         /* C9-P3m4e */

    /* VMX operation: CR0 and CR4 satisfy the fixed bits; CR4.VMXE on */
    uint64_t cr0 = vx_cr0(), cr4 = vx_cr4();
    uint64_t c0f0 = vx_rdmsr(0x486u), c0f1 = vx_rdmsr(0x487u), c4f0 = vx_rdmsr(0x488u), c4f1 = vx_rdmsr(0x489u);
    uint64_t hcr0 = (cr0 | c0f0) & c0f1;
    uint64_t hcr4 = (cr4 | c4f0 | (1ull << 13)) & c4f1;
    struct dtr hgdt, hidt;
    __asm__ volatile("sgdt %0" : "=m"(hgdt));
    __asm__ volatile("sidt %0" : "=m"(hidt));

    const char *fail = 0;
    uint64_t instr_err = 0;
    int entered_vmx = 0, loaded = 0, msr_saved = 0;
    vx_set_cr0(hcr0);
    vx_set_cr4(hcr4);
    if (vx_vmxon(box.vmxon) != 0) { fail = "VMXON failed"; goto leave; }
    entered_vmx = 1;
    if (vx_vmclear(vmcs_pa) != 0 || vx_vmptrld(vmcs_pa) != 0) { fail = "VMCLEAR/VMPTRLD failed"; goto leave; }
    loaded = 1;

    {   /* ── the VMCS ── */
        int e = 0;
        if (lnx) {
            struct lnx *L = LNX();
            L->c0f0 = c0f0; L->c0f1 = c0f1; L->ent = ent;
            pin |= (1u << 6);                    /* the box's own heartbeat: the VMX-preemption timer */
        }
        /* controls */
        e |= vx_vmwrite(F_PIN_CTLS, pin);
        e |= vx_vmwrite(F_PROC_CTLS, proc);
        e |= vx_vmwrite(F_PROC2_CTLS, proc2);
        e |= vx_vmwrite(F_EXIT_CTLS, xit);
        e |= vx_vmwrite(F_ENTRY_CTLS, ent);
        e |= vx_vmwrite(F_EXC_BITMAP, lnx ? 0ull : 0xFFFFFFFFull);   /* the probe guest: every exception is an exit; the kernel owns its own */
        e |= vx_vmwrite(F_PF_MASK, 0); e |= vx_vmwrite(F_PF_MATCH, 0);
        e |= vx_vmwrite(F_CR3_TARGETS, 0);
        e |= vx_vmwrite(F_EXIT_MSR_STORE, 0); e |= vx_vmwrite(F_EXIT_MSR_LOAD, 0); e |= vx_vmwrite(F_ENTRY_MSR_LOAD, 0);
        e |= vx_vmwrite(F_ENTRY_INTR, 0); e |= vx_vmwrite(F_ENTRY_ERRCODE, 0); e |= vx_vmwrite(F_ENTRY_ILEN, 0);
        e |= vx_vmwrite(F_CR0_MASK, lnx ? 0x80000000ull : 0ull); e |= vx_vmwrite(F_CR4_MASK, lnx ? 0x2000ull : 0ull);
        if (lnx) { e |= vx_vmwrite(F_PREEMPT_TIMER, BOX_HEARTBEAT); }
        e |= vx_vmwrite(F_CR0_SHADOW, 0); e |= vx_vmwrite(F_CR4_SHADOW, 0);
        e |= vx_vmwrite(F_IO_BITMAP_A, box.ioa);
        e |= vx_vmwrite(F_IO_BITMAP_B, box.iob);
        e |= vx_vmwrite(F_MSR_BITMAP, box.msr);
        e |= vx_vmwrite(F_EPT_POINTER, box.pml4 | (3ull << 3) | 6ull);   /* four-level walk, write-back */
        e |= vx_vmwrite(F_VMCS_LINK, ~0ull);

        /* host state: what the machine restores on every exit */
        e |= vx_vmwrite(F_HOST_CR0, hcr0);
        e |= vx_vmwrite(F_HOST_CR3, vx_cr3());
        e |= vx_vmwrite(F_HOST_CR4, hcr4);
        e |= vx_vmwrite(F_HOST_CS_SEL, 0x08);
        e |= vx_vmwrite(F_HOST_SS_SEL, 0x10); e |= vx_vmwrite(F_HOST_DS_SEL, 0x10); e |= vx_vmwrite(F_HOST_ES_SEL, 0x10);
        e |= vx_vmwrite(F_HOST_FS_SEL, 0); e |= vx_vmwrite(F_HOST_GS_SEL, 0);
        e |= vx_vmwrite(F_HOST_TR_SEL, 0x18);                  /* non-zero (a VMX requirement); the body has no TSS yet */
        e |= vx_vmwrite(F_HOST_FS_BASE, vx_rdmsr(0xC0000100u));
        e |= vx_vmwrite(F_HOST_GS_BASE, vx_rdmsr(0xC0000101u));
        e |= vx_vmwrite(F_HOST_TR_BASE, 0);
        if (g_guest_standing) { e |= vx_vmwrite(F_HOST_TR_SEL, 0x30); e |= vx_vmwrite(F_HOST_TR_BASE, box_p5t_tss_base(hgdt.base, 0x30)); }   /* sh1_p5t */
        e |= vx_vmwrite(F_HOST_GDTR_BASE, hgdt.base);
        e |= vx_vmwrite(F_HOST_IDTR_BASE, hidt.base);
        e |= vx_vmwrite(F_HOST_SYSCS, vx_rdmsr(0x174u));
        e |= vx_vmwrite(F_HOST_SYSESP, vx_rdmsr(0x175u));
        e |= vx_vmwrite(F_HOST_SYSEIP, vx_rdmsr(0x176u));
        e |= vx_vmwrite(F_HOST_EFER, vx_rdmsr(0xC0000080u));
        e |= vx_vmwrite(F_HOST_RIP, (uint64_t)(uintptr_t)vmx_exit_stub);

        /* guest state: 32-bit protected mode, flat, no paging (unrestricted guest) */
        uint64_t g0 = ((0x31ull | (c0f0 & ~0x80000001ull)) & c0f1);   /* PE, NE, ET; PE/PG waived by unrestricted guest */
        g0 &= ~0x80000001ull; g0 |= 1ull;
        e |= vx_vmwrite(F_GUEST_CR0, g0);
        e |= vx_vmwrite(F_GUEST_CR3, 0);
        e |= vx_vmwrite(F_GUEST_CR4, (c4f0 & c4f1));
        e |= vx_vmwrite(F_GUEST_DR7, 0x400);
        e |= vx_vmwrite(F_GUEST_RSP, lnx ? (LNX()->base + LNX_STACK_GPA) : BOX_GUEST_DATA_GPA + FRAME_SIZE);   /* C9-IP6a: the stack sits inside the RAM run at the RAM's guest-physical base */
        e |= vx_vmwrite(F_GUEST_RIP, lnx ? lnx_entry : BOX_GUEST_CODE_GPA + BOX_ENTRY_OFFSET);
        e |= vx_vmwrite(F_GUEST_RFLAGS, 2);
        e |= vx_vmwrite(F_GUEST_CS_SEL, 0x08); e |= vx_vmwrite(F_GUEST_CS_BASE, 0); e |= vx_vmwrite(F_GUEST_CS_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_CS_AR, 0xC09B);
        e |= vx_vmwrite(F_GUEST_SS_SEL, 0x10); e |= vx_vmwrite(F_GUEST_SS_BASE, 0); e |= vx_vmwrite(F_GUEST_SS_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_SS_AR, 0xC093);
        e |= vx_vmwrite(F_GUEST_DS_SEL, 0x10); e |= vx_vmwrite(F_GUEST_DS_BASE, 0); e |= vx_vmwrite(F_GUEST_DS_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_DS_AR, 0xC093);
        e |= vx_vmwrite(F_GUEST_ES_SEL, 0x10); e |= vx_vmwrite(F_GUEST_ES_BASE, 0); e |= vx_vmwrite(F_GUEST_ES_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_ES_AR, 0xC093);
        e |= vx_vmwrite(F_GUEST_FS_SEL, 0x10); e |= vx_vmwrite(F_GUEST_FS_BASE, 0); e |= vx_vmwrite(F_GUEST_FS_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_FS_AR, 0xC093);
        e |= vx_vmwrite(F_GUEST_GS_SEL, 0x10); e |= vx_vmwrite(F_GUEST_GS_BASE, 0); e |= vx_vmwrite(F_GUEST_GS_LIM, 0xFFFFFFFFull); e |= vx_vmwrite(F_GUEST_GS_AR, 0xC093);
        e |= vx_vmwrite(F_GUEST_LDTR_SEL, 0); e |= vx_vmwrite(F_GUEST_LDTR_BASE, 0); e |= vx_vmwrite(F_GUEST_LDTR_LIM, 0); e |= vx_vmwrite(F_GUEST_LDTR_AR, 0x10000);
        e |= vx_vmwrite(F_GUEST_TR_SEL, 0); e |= vx_vmwrite(F_GUEST_TR_BASE, 0); e |= vx_vmwrite(F_GUEST_TR_LIM, 0xFF); e |= vx_vmwrite(F_GUEST_TR_AR, 0x8B);
        e |= vx_vmwrite(F_GUEST_GDTR_BASE, 0); e |= vx_vmwrite(F_GUEST_GDTR_LIM, 0xFFFF);
        e |= vx_vmwrite(F_GUEST_IDTR_BASE, 0); e |= vx_vmwrite(F_GUEST_IDTR_LIM, 0xFFFF);
        e |= vx_vmwrite(F_GUEST_SYSCS, 0); e |= vx_vmwrite(F_GUEST_SYSESP, 0); e |= vx_vmwrite(F_GUEST_SYSEIP, 0);
        e |= vx_vmwrite(F_GUEST_DEBUGCTL, 0);
        e |= vx_vmwrite(F_GUEST_EFER, 0);
        e |= vx_vmwrite(F_GUEST_INTRBLK, 0);
        e |= vx_vmwrite(F_GUEST_ACTIVITY, 0);
        e |= vx_vmwrite(F_GUEST_PENDING, 0);
        if (e != 0) { fail = "a VMCS field write failed"; goto leave; }
    }

    {   /* ── the run: enter, take the exit, serve or refuse, resume — until the guest stops ── */
        for (uint32_t i = 0; i < 15; i++) { box.g.r[i] = 0; }
        if (lnx) {
            struct lnx *L = LNX();
            box.g.r[5] = L->base + LNX_ZP_GPA;   /* the boot protocol: esi points at the boot parameters (C9-IP6a: inside the RAM run, at its guest-physical base) */
            lnx_msr_save(L); msr_saved = 1;
            L->bcd = (cmos_reg(0x0B) & 4u) ? 0u : 1u;
            L->active_t = lnx_secs(L);
            L->t_org = vx_rdtsc(); L->last_chk = L->t_org;
            lnx_arm(L);                           /* the first entry: nothing injected, the timer set to the heartbeat, no window */
            serial_puts("BOX-START: linux guest entry, stop window "); put_dec(BOX_STOP_WINDOW_S); serial_puts(" s\n");
        }
        int launched = 0;
        const char *stopped = 0;
        if (g_guest_standing) { box_p5t_pause(); }   /* sh1_p5t */
        for (;;) {
            if (g_guest_standing && box_p5t_stop_asked()) { stopped = "the program ended"; break; }   /* sh1_p5t */
            if (!g_guest_standing || box.nrows >= BOX_MAX_ROWS)   /* sh1_p5t */
            if (box.nrows >= BOX_MAX_ROWS || (lnx && LNX()->nexit >= BOX_LNX_EXIT_CAP)) { stopped = "exit cap"; break; }
            if (lnx) { LNX()->t_a = vx_rdtsc(); }                      /* the TSC just before the entry (virtual time's round-trip measure) */
            int rc = vmx_enter(&box.g, launched);
            if (lnx) { struct lnx *Lt = LNX(); Lt->t_b = vx_rdtsc(); uint64_t rt = Lt->t_b - Lt->t_a; if (Lt->rhw == 0 || rt < Lt->rhw) { Lt->rhw = rt; } }
            /* the machine set the host GDT and IDT limits to 0xFFFF on exit: put the body's own back */
            __asm__ volatile("lgdt %0" : : "m"(hgdt));
            __asm__ volatile("lidt %0" : : "m"(hidt));
            if (rc != 0) {
                instr_err = vx_vmread(F_VM_INSTR_ERR);
                fail = "VMLAUNCH/VMRESUME failed";
                break;
            }
            launched = 1;
            uint64_t reason = vx_vmread(F_EXIT_REASON);
            if (reason & 0x80000000ull) {
                instr_err = vx_vmread(F_EXIT_QUAL);
                fail = "VM entry failed (guest state)";
                break;
            }
            uint32_t basic_reason = (uint32_t)(reason & 0xFFFFu);
            if (lnx) {
                struct lnx *L = LNX();
#ifdef PLANT_SH1_K9_END_WORKER   /* sh1_k9 */
                { stopped = "a lab word ends the worker"; break; }   /* sh1_k9 */
#endif   /* sh1_k9 */
                if (on_exit_lnx(L, basic_reason)) { stopped = L->stopwin ? "no guest exit for window" : L->stopmsg; break; }
                if (g_guest_standing && box_p5t_turn_over(basic_reason)) { box_p5t_pause(); }   /* sh1_p5t */
                continue;
            }
            if (basic_reason == R_IO) {
                if (on_io()) { stopped = "I/O instruction refused"; break; }
            } else if (basic_reason == R_HLT) {
                row_add(R_HLT, 0, 2u, 0, 0, V_END);
                stopped = "HLT";
                break;
            } else if (basic_reason == R_EPT_VIOL) {
                uint64_t gpa = vx_vmread(F_GUEST_PHYS);
                uint64_t q = vx_vmread(F_EXIT_QUAL);
                row_add(R_EPT_VIOL, gpa, (q & 2u) ? 0u : 1u, 1u, 0, V_REFUSED);
                stopped = "EPT violation";
                break;
            } else if (basic_reason == R_EXT_INTR) {
                row_add(R_EXT_INTR, 0, 2u, 0, 0, V_HOSTINTR);
                __asm__ volatile("sti; nop; nop; cli");      /* let the host take its interrupt, then go on */
            } else {
                row_add(basic_reason, vx_vmread(F_EXIT_QUAL), 2u, 0, 0, V_REFUSED);
                stopped = "an exit the box does not serve";
                break;
            }
        }
        sh1_k9_keep((lnx && LNX()->stopwin) || stopped ? 3 : 0, (lnx && LNX()->stopwin) ? "no guest exit for the stop window" : stopped);   /* sh1_k9 */
        if (lnx && LNX()->stopwin) { serial_puts("BOX: guest stopped (no guest exit for "); put_dec(BOX_STOP_WINDOW_S); serial_puts(" s)\n"); }
        else if (stopped) { serial_puts("BOX: guest stopped ("); serial_puts(stopped); serial_puts(")\n"); }
    }

leave:
    if (loaded) { (void)vx_vmclear(vmcs_pa); }
    if (entered_vmx) { vx_vmxoff(); }
    if (msr_saved) { lnx_msr_restore(LNX()); }
    vx_set_cr4(cr4);
    vx_set_cr0(cr0);
    if (lnx) { dvx_close(LNX()); }              /* C9-IP6b: the host's line closed and its mask put back */
    vx_outb(0x21, pic_mask);
    if (lnx) { p3m4d_close(LNX()); }            /* C9-P3m4d: every function put back as found, then the read-back (nothing unless armed) */
    if (rflags & 0x200u) { __asm__ volatile("sti"); }

    if (fail) {
        sh1_k9_keep(1, fail);   /* sh1_k9 */
        serial_puts("BOX: FAIL ("); serial_puts(fail);
        serial_puts(" error=0x"); serial_puthex64(instr_err); serial_puts(")\n");
    }
    {
        struct box_row *rows = (struct box_row *)phys_to_virt(box.trail);
        for (uint32_t i = 0; i < box.nrows; i++) { row_print(&rows[i]); }
    }
    if (lnx) {
        struct lnx *L = LNX();
        lnx_class_print(L);
        if (g_guest_standing) { box_p5k_class_print(); }   /* sh1_p5k */
        serial_puts("BOX-GAP: longest gap between guest exits "); put_dec(L->gap_max);
        serial_puts(" s (the box's heartbeat, whole seconds of the CMOS clock)\n");
        serial_puts("BOX-IRQ: vector-base=0x"); serial_puthex32((uint32_t)L->pic[0].base);
        serial_puts(" raised-line0="); put_dec64(L->nraise); serial_puts(" delivered="); put_dec64(L->nirq);
        serial_puts(" window-asks="); put_dec64(L->nwin);
        serial_puts(" injected-while-not-takeable="); put_dec64(L->nbad); serial_puts("\n");
        dvx_final(L);                            /* C9-IP6b: silent when no line was wired */
        p3m4b_final(L);                          /* C9-P3m4b: silent in the product build */
        P3M4C_FINAL();                           /* C9-P3m4c: silent in the product build */
        p3m4e_final(L);                          /* C9-P3m4e */
        serial_puts("BOX-VT: ledger="); put_dec64(L->ledger); serial_puts(" fastest-round-trip="); put_dec64(L->rhw);
        serial_puts(" host-elapsed="); put_dec64(vx_rdtsc() - L->t_org); serial_puts(" cycles (the time the box held the guest stopped, measured; the factor is reported from outside)\n");
        serial_puts("BOX-SPAN: clamped="); put_dec64(L->nclamp); serial_puts("\n");
        pcx_final(L);                            /* C9-P3k: silent when no bus was presented */
#ifndef PLANT_SH1_K7_OFF                                                 /* sh1_k7 */
        sh1_k7_print();                                                  /* sh1_k7 */
#endif                                                                   /* sh1_k7 */
        serial_puts("BOX-END: exits="); put_dec64(L->nexit);
    } else {
        serial_puts("BOX-END: exits="); put_dec(box.nrows);
    }
    serial_puts(" served="); put_dec(box.served);
    serial_puts(" refused="); put_dec(box.refused);
    if (lnx) { serial_puts(" idle-waits="); put_dec64(LNX()->nidle); serial_puts(" idle-ticks="); put_dec64(LNX()->idle_ticks); }   /* the lnx state is read before free_all() */
    serial_puts("\n");
    free_all();
    if (lnx) {                                   /* the guest's RAM run and every box frame are back in the pool */
        serial_puts("BOX-POOL: free frames before=0x"); serial_puthex32(pool0);
        serial_puts(" after=0x"); serial_puthex32(pmm_free_count()); serial_puts("\n");
    }
}
/* sh1_p5t BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BOX IN TURNS (AWIG-SH1 P5T; the keys' road, part A). box_run is kept whole. For a guest declared standing it runs on its own stack as a COROUTINE of the program's floor: it pauses once before its loop
 * and at the end of each turn (its heartbeat, the turn-end request, the stop), and the program's read of fd 0 gives it the next turn. A PAUSE IS A SWITCH OF THE BODY's OWN CONTEXT (body_setjmp and body_longjmp over the
 * two stacks) plus the machine state the two sides do not share. THE VM EXIT already puts back, from the VMCS host fields written at the bring-up in the program's environment: CR0, CR3, CR4, the segment selectors,
 * TR, the FS and GS bases, GDTR, IDTR, EFER, the SYSENTER MSRs; VMXON stays on (CR4.VMXE cannot be cleared at a pause). WHAT IT DOES NOT PUT BACK is saved by the side that leaves and put back by that side when it is
 * given the CPU again: the FPU and SSE state (fxsave; CR4.OSXSAVE is never set on this floor, so XCR0 is never read and the guest's CPUID does not offer it), CR2, DR0-DR3 and DR6, the FS and GS bases, the five
 * model-specific registers the box lets the guest write on the machine (the table's H_HOST writes: PAT, STAR, LSTAR, SFMASK, KERNEL_GS_BASE), and the 8259's two masks. The guest's own clock moves only in the box's
 * turns: the span the program held the CPU is added to the ledger of the time the box held the guest stopped. NO STATE of this region is a vmx.o static: the handle is serve.c's one static and every save area is in a
 * frame of the side that holds it. */
uint64_t body_setjmp(uint64_t ctx[8]) __attribute__((returns_twice));
void body_longjmp(uint64_t ctx[8], uint64_t v) __attribute__((noreturn));

struct p5t_cpu {
    uint8_t  fx[512] __attribute__((aligned(16)));     /* fxsave: x87, MMX, SSE and MXCSR */
    uint64_t cr2, dr[5], fsb, gsb, msr[8];
    uint8_t  m_master, m_slave;
};

static inline void p5t_outb(uint16_t port, uint8_t v) { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(port)); }   /* the 8259's two masks, put back as this side found them */
static void p5t_cpu_save(struct p5t_cpu *c) __attribute__((noinline));
static void p5t_cpu_save(struct p5t_cpu *c) {
    __asm__ volatile("fxsave %0" : "=m"(c->fx) : : "memory");
    __asm__ volatile("mov %%cr2, %0" : "=r"(c->cr2));
    __asm__ volatile("mov %%dr0, %0" : "=r"(c->dr[0]));
    __asm__ volatile("mov %%dr1, %0" : "=r"(c->dr[1]));
    __asm__ volatile("mov %%dr2, %0" : "=r"(c->dr[2]));
    __asm__ volatile("mov %%dr3, %0" : "=r"(c->dr[3]));
    __asm__ volatile("mov %%dr6, %0" : "=r"(c->dr[4]));
    c->fsb = vx_rdmsr(0xC0000100u);
    c->gsb = vx_rdmsr(0xC0000101u);
    uint32_t n = 0;
    for (uint32_t i = 0; i < BOX_NMSR && n < 8u; i++) { if (box_msrs[i].wr == H_HOST) { c->msr[n++] = vx_rdmsr(box_msrs[i].msr); } }
    c->m_master = vx_inb(0x21);
    c->m_slave = vx_inb(0xA1);
}

static void p5t_cpu_load(const struct p5t_cpu *c, int to_box) __attribute__((noinline));
static void p5t_cpu_load(const struct p5t_cpu *c, int to_box) {
    (void)to_box;
#ifdef PLANT_P5T_ZERO_FPU
    uint8_t zfx[512] __attribute__((aligned(16)));
    for (uint32_t i = 0; i < sizeof(zfx); i++) { zfx[i] = 0; }        /* PLANT: a zeroed save area (MXCSR 0 unmasks every SIMD exception) */
    __asm__ volatile("fxrstor %0" : : "m"(zfx) : "memory");
#else
    __asm__ volatile("fxrstor %0" : : "m"(c->fx) : "memory");
#endif
    __asm__ volatile("mov %0, %%cr2" : : "r"(c->cr2) : "memory");
    __asm__ volatile("mov %0, %%dr0" : : "r"(c->dr[0]) : "memory");
    __asm__ volatile("mov %0, %%dr1" : : "r"(c->dr[1]) : "memory");
    __asm__ volatile("mov %0, %%dr2" : : "r"(c->dr[2]) : "memory");
    __asm__ volatile("mov %0, %%dr3" : : "r"(c->dr[3]) : "memory");
    __asm__ volatile("mov %0, %%dr6" : : "r"(c->dr[4]) : "memory");
    vx_wrmsr(0xC0000100u, c->fsb);
    vx_wrmsr(0xC0000101u, c->gsb);
    uint32_t n = 0;
    for (uint32_t i = 0; i < BOX_NMSR && n < 8u; i++) {
        if (box_msrs[i].wr == H_HOST) {
#ifdef PLANT_P5T_SKIP_LSTAR
            if (to_box && box_msrs[i].msr == 0xC0000082u) { n++; continue; }    /* PLANT: the guest's LSTAR is not put back at a resume of the box: the guest's own SYSCALL then lands in the program's entry */
#endif
            vx_wrmsr(box_msrs[i].msr, c->msr[n++]);
        }
    }
#ifndef PLANT_P5T_LEAVE_MASKED
    p5t_outb(0xA1, c->m_slave);
    p5t_outb(0x21, c->m_master);
#endif
}

/* the span the program held the CPU is the box's own time stood still: it goes to the ledger, so the guest's clock does not run across the program's turn; the stop rule's window counts from this turn's start */
static void p5t_clock_catchup(uint64_t t_pause) {
    if (box.lnx == 0) { return; }
    struct lnx *L = LNX();
    L->t_b = t_pause;                           /* the guest stood still from the pause: lnx_ledger charges (now - t_b) + the round trip, the one growth of the ledger */
    lnx_ledger(L);
    L->active_t = lnx_secs(L);
    L->seen = L->gexits;
    L->quiet = 0;
    L->last_chk = vx_rdtsc();
}

uint64_t box_rate_p5t(uint64_t *span) {
    return box_measure_tsc_hz(BOX_REF_TICKS, span);
}

/* the TSS descriptor at selector `sel` of the GDT at gdt_base (a 16-byte system descriptor): its 64-bit base */
uint64_t box_p5t_tss_base(uint64_t gdt_base, uint32_t sel) {
    const uint64_t *d = (const uint64_t *)(uintptr_t)(gdt_base + (uint64_t)(sel & ~7u));
    uint64_t lo = d[0], hi = d[1];
    return ((lo >> 16) & 0xFFFFFFull) | (((lo >> 56) & 0xFFull) << 24) | ((hi & 0xFFFFFFFFull) << 32);
}

int box_p5t_turn_over(uint32_t reason) {
    struct sh1_p5t_handle *h = sh1_p5t_handle();
    SH1_K14_OVER(reason, h)   /* sh1_k14 */
    return reason == R_PREEMPT || h->end_req != 0 || h->stop != 0;
}

int box_p5t_stop_asked(void) {
    return sh1_p5t_handle()->stop != 0;
}

/* THE BOX's SIDE: hand the CPU back to the program, and take it again at the next turn */
void box_p5t_pause(void) {
    struct sh1_p5t_handle *h = sh1_p5t_handle();
    struct p5t_cpu c;
    p5t_cpu_save(&c);
    uint64_t t_pause = vx_rdtsc();
    h->end_req = 0;
    h->alive = 1;
    if (body_setjmp(h->box_ctx) == 0) { body_longjmp(h->prog_ctx, 1); }
    p5t_cpu_load(&c, 1);
    p5t_clock_catchup(t_pause);
#ifndef PLANT_SH1_K3_NO_RAISE                    /* sh1_k3 */
    if (g_p3m4e_st) { sh1_k3_wake(LNX()); }       /* sh1_k3 */
#endif                                           /* sh1_k3 */
}

/* the coroutine's body: box_run, whole, on the run's own stack; when it returns the box is over and the CPU goes back to the program for good */
void box_p5t_main(void) __attribute__((noreturn, used));
void box_p5t_main(void) {
    box_run();
#ifdef PLANT_P5T_RERUN
    box_run();                                  /* PLANT: the run is entered a second time (BOX-SET and BOX-END twice) */
#endif
    struct sh1_p5t_handle *h = sh1_p5t_handle();
    h->alive = 0;
    body_longjmp(h->prog_ctx, 1);
}

/* THE PROGRAM's SIDE: start the box on its own stack (it returns at the box's first pause, or at its end when box_run ends before it ever pauses) */
void box_p5t_start(struct sh1_p5t_handle *h, uint64_t top) {
    struct p5t_cpu c;
    p5t_cpu_save(&c);
    h->started = 1;
    if (body_setjmp(h->prog_ctx) == 0) {
        __asm__ volatile("movq %0, %%rsp\n\tcall box_p5t_main" : : "r"(top & ~15ull) : "memory");
        __builtin_unreachable();
    }
    p5t_cpu_load(&c, 0);
}

/* THE PROGRAM's SIDE: give the box one turn; it returns at the box's next pause, or at its end */
void box_p5t_resume(struct sh1_p5t_handle *h) {
    struct p5t_cpu c;
    p5t_cpu_save(&c);
    if (body_setjmp(h->prog_ctx) == 0) { body_longjmp(h->box_ctx, 1); }
    p5t_cpu_load(&c, 0);
}
/* sh1_p5t END */

