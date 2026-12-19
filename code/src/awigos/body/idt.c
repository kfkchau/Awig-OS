/* SPDX-License-Identifier: GPL-3.0-or-later
 * Awig OS freestanding body. Copyright (C) Kelvin Chau.
 * Licensed under the GNU General Public License, version 3 or later.
 * See LICENSE and LICENSING.md at the public repository root. */
/* Awig OS body — the GDT, the IDT, the 8259 PIC and the PIT timer (C7 P3b-3; RE-BASED to x86_64
 * long mode, C7 P3b-4L).
 *
 * The C half of the interrupt path, now for long mode. gdt_install lays a flat 64-bit GDT (null /
 * 64-bit code 0x08 with the L bit / data 0x10) and reloads the segments (via isr.S: gdt_flush, a far
 * return that reloads CS in 64-bit) so the body owns its own descriptors rather than the temporary
 * trampoline GDT. idt_install fills 256 SIXTEEN-BYTE long-mode gates — the exception stubs (0..31) and
 * the remapped IRQ stubs (32..47) from isr.S's isr_stub_table (64-bit stub addresses) — and loads the
 * IDT. pic_remap moves the legacy 8259 vectors clear of the CPU exceptions and masks every line but
 * IRQ0 (the timer). pit_init programs the 8254 PIT to raise IRQ0 at a chosen rate. isr_dispatch is the
 * one C entry every vector reaches: the timer advances a tick counter and feeds interrupt-timing
 * jitter to the entropy pool; any other exception during bring-up is announced and HALTED (so the
 * nested qemu's gdb stub can read the state — never a silent triple-fault, archi :4023). Read whole;
 * guest-only (every port access is the guest's).
 *
 * A2/A5 near-misses (build.sh -D flags — a check that cannot fail is not a check):
 *   PLANT_BAD_GATE   — install the timer's gate pointing at the WRONG stub (IRQ1's), so the timer IRQ
 *                      is misrouted, no tick advances, and the interrupt self-check FAILs
 *   PLANT_TIMER_DEAD — never program the PIT and leave IRQ0 masked, so the timer never ticks and the
 *                      interrupt self-check FAILs
 */
#include "body.h"
#include "clock.h"
#include "enclosure.h"   /* C7 P3b-4a: a ring-3 worker fault recovers to the enclosure driver, not a halt */

/* ── port I/O ──────────────────────────────────────────────────────────────────────────────────*/
static inline void outb(uint16_t port, uint8_t val) {
    __asm__ volatile("outb %0, %1" : : "a"(val), "Nd"(port));
}
static inline uint8_t inb(uint16_t port) {
    uint8_t r;
    __asm__ volatile("inb %1, %0" : "=a"(r) : "Nd"(port));
    return r;
}
static inline void io_wait(void) { outb(0x80, 0); }   /* a short I/O delay on an unused port */

/* ── the GDT: three flat entries, the code segment a 64-bit (L-bit) segment ────────────────────*/
struct gdt_entry {
    uint16_t limit_low;
    uint16_t base_low;
    uint8_t  base_mid;
    uint8_t  access;
    uint8_t  gran;          /* limit high nibble + flags (L bit lives here for the code segment) */
    uint8_t  base_high;
} __attribute__((packed));

struct dt_ptr {
    uint16_t limit;
    uint64_t base;          /* 64-bit table base — the lgdt/lidt operand is 10 bytes in long mode */
} __attribute__((packed));

static struct gdt_entry g_gdt[3];
static struct dt_ptr    g_gdtp;

static void gdt_set(int i, uint32_t base, uint32_t limit, uint8_t access, uint8_t flags) {
    g_gdt[i].limit_low = (uint16_t)(limit & 0xFFFF);
    g_gdt[i].base_low  = (uint16_t)(base & 0xFFFF);
    g_gdt[i].base_mid  = (uint8_t)((base >> 16) & 0xFF);
    g_gdt[i].access    = access;
    g_gdt[i].gran      = (uint8_t)(((limit >> 16) & 0x0F) | (flags & 0xF0));
    g_gdt[i].base_high = (uint8_t)((base >> 24) & 0xFF);
}

void gdt_install(void) {
    gdt_set(0, 0, 0, 0, 0);                       /* the null descriptor                        */
    gdt_set(1, 0, 0, 0x9A, 0xA0);                 /* code: ring 0, exec/read, L=1 (64-bit)      */
    gdt_set(2, 0, 0, 0x92, 0xC0);                 /* data: ring 0, read/write (base/limit ignored)*/
    g_gdtp.limit = (uint16_t)(sizeof(g_gdt) - 1);
    g_gdtp.base  = (uint64_t)(uintptr_t)&g_gdt[0];
    gdt_flush((uint64_t)(uintptr_t)&g_gdtp);
}

/* ── the IDT: 256 sixteen-byte long-mode interrupt gates ───────────────────────────────────────*/
struct idt_gate {
    uint16_t off_low;
    uint16_t selector;
    uint8_t  ist;           /* interrupt-stack-table index (0 = use the current stack) */
    uint8_t  type_attr;     /* present, ring 0, 64-bit interrupt gate                  */
    uint16_t off_mid;
    uint32_t off_high;      /* bits 32..63 of the handler offset                       */
    uint32_t zero;
} __attribute__((packed));

static struct idt_gate g_idt[256];
static struct dt_ptr   g_idtp;

extern uint64_t isr_stub_table[48];   /* from isr.S — the 64-bit stub address for each vector 0..47 */

/* C9-P3m4b BEGIN: the message vector and the local APIC's spurious vector. Their stubs are isr.S's irq16 and irq17 (outside the 48-entry table, which is unchanged).
 * The numbers are the builder's within the free range (the clone of C9-P3m4a proved 0x60 and 0xFF): vectors 0 to 47 are the exceptions and the 8259's lines, every
 * other gate stays absent, and 0xFF is the vector the lab's spurious-vector register names (0x1ff). The free-range proof is a host test over isr.S and this file. */
#define P3M4B_VEC_MSG  0x60u
#define P3M4B_VEC_SPUR 0xFFu
extern void irq16(void);
extern void irq17(void);
/* C9-P3m4b END */

static void idt_set(int n, uint64_t handler) {
    g_idt[n].off_low   = (uint16_t)(handler & 0xFFFF);
    g_idt[n].selector  = 0x08;              /* the flat 64-bit code selector          */
    g_idt[n].ist       = 0;
    g_idt[n].type_attr = 0x8E;              /* present, ring 0, 64-bit interrupt gate */
    g_idt[n].off_mid   = (uint16_t)((handler >> 16) & 0xFFFF);
    g_idt[n].off_high  = (uint32_t)((handler >> 32) & 0xFFFFFFFF);
    g_idt[n].zero      = 0;
}

void idt_install(void) {
    for (int i = 0; i < 256; i++) {
        idt_set(i, 0);                      /* absent-by-default; a stray vector faults, not runs */
    }
    for (int i = 0; i < 48; i++) {
        idt_set(i, isr_stub_table[i]);
    }
    idt_set((int)P3M4B_VEC_MSG, (uint64_t)(uintptr_t)irq16);      /* C9-P3m4b: the message vector's gate */
    idt_set((int)P3M4B_VEC_SPUR, (uint64_t)(uintptr_t)irq17);     /* C9-P3m4b: the local APIC's spurious-vector gate */

#ifdef PLANT_BAD_GATE
    /* A2 near-miss: point the timer's gate (vector 32) at the WRONG stub (IRQ1, vector 33). The timer
     * IRQ is then delivered to the wrong handler — the dispatcher sees int_no 33, EOIs IRQ1, and never
     * advances the tick counter, so the interrupt self-check FAILs (and no wedge: the wrong handler
     * still returns). A gate pointing at the wrong handler is exactly the fault archi named (:4023). */
    idt_set(32, isr_stub_table[33]);
#endif

    g_idtp.limit = (uint16_t)(sizeof(g_idt) - 1);
    g_idtp.base  = (uint64_t)(uintptr_t)&g_idt[0];
    idt_flush((uint64_t)(uintptr_t)&g_idtp);
}

/* ── the 8259 PIC: remap and mask ──────────────────────────────────────────────────────────────*/
#define PIC1_CMD  0x20
#define PIC1_DATA 0x21
#define PIC2_CMD  0xA0
#define PIC2_DATA 0xA1
#define PIC_EOI   0x20

void pic_remap(void) {
    outb(PIC1_CMD, 0x11); io_wait();     /* ICW1: begin init, expect ICW4 */
    outb(PIC2_CMD, 0x11); io_wait();
    outb(PIC1_DATA, 0x20); io_wait();    /* ICW2: master vector base -> 32 */
    outb(PIC2_DATA, 0x28); io_wait();    /* ICW2: slave  vector base -> 40 */
    outb(PIC1_DATA, 0x04); io_wait();    /* ICW3: slave on master IRQ2 */
    outb(PIC2_DATA, 0x02); io_wait();
    outb(PIC1_DATA, 0x01); io_wait();    /* ICW4: 8086 mode */
    outb(PIC2_DATA, 0x01); io_wait();
#ifdef PLANT_TIMER_DEAD
    /* A2 near-miss: mask EVERY line, IRQ0 included, so no timer IRQ ever reaches the CPU (qemu's PIT
     * still free-runs after reset, so merely skipping pit_init would NOT kill the timer — masking
     * IRQ0 is what makes it genuinely dead). The tick counter never advances; the interrupt self-check
     * FAILs. A timer that never ticks is exactly the fault archi named (:4023). */
    outb(PIC1_DATA, 0xFF);
    outb(PIC2_DATA, 0xFF);
#else
    /* mask everything but IRQ0 (the timer) on the master; mask the whole slave. */
    outb(PIC1_DATA, 0xFE);
    outb(PIC2_DATA, 0xFF);
#endif
}

static void pic_eoi(uint32_t irq) {
    if (irq >= 8) {
        outb(PIC2_CMD, PIC_EOI);
    }
    outb(PIC1_CMD, PIC_EOI);
}

/* ── the PIT (8254): the timer source on IRQ0 ─────────────────────────────────────────────────*/
#define PIT_CH0  0x40
#define PIT_CMD  0x43
#define PIT_HZ   1193182u

void pit_init(uint32_t hz) {
    uint32_t divisor = PIT_HZ / hz;
    outb(PIT_CMD, 0x36);                          /* channel 0, lo/hi byte, mode 3 (square wave) */
    outb(PIT_CH0, (uint8_t)(divisor & 0xFF));
    outb(PIT_CH0, (uint8_t)((divisor >> 8) & 0xFF));
}

void interrupts_enable(void)  { __asm__ volatile("sti"); }
void interrupts_disable(void) { __asm__ volatile("cli"); }

/* ── the tick counter + the one C dispatcher ──────────────────────────────────────────────────*/
static volatile uint32_t g_ticks;

uint32_t ticks_get(void) { return g_ticks; }

/* C9-IP6b BEGIN: THE CONTROLLER'S LEGACY INTERRUPT LINE, taken by the host and handed to the box (src/awigos/body/vmx.c).
 * For the box's duration the host's slave opens ONE line (the controller's, 8 to 15) and the master opens the cascade (hostirq_open); a line is
 * LEVEL-triggered, so the handler below holds it masked at the slave the moment the host takes it (the device keeps asserting until the guest has
 * cleared its cause) and flags it for the box; the box raises its virtual slave's line, and re-opens the host's line (hostirq_unmask) only when the
 * guest is done with it. Nothing here is touched while no line is open (g_hostirq_line is 0): every other boot is as it was. */
volatile uint32_t g_hostirq_count;                /* interrupts the host's line raised since hostirq_open */
volatile uint32_t g_hostirq_flag;                 /* one raised and not yet taken by the box */
static volatile uint32_t g_hostirq_line;          /* 0: no line open; else the legacy line (8 to 15) */
static uint8_t g_hostirq_save;                    /* the slave's mask byte before hostirq_open */

/* the chipset's trigger register (ports 0x4d0, 0x4d1): bit n set when line n is held LEVEL-triggered */
uint32_t hostirq_elcr(void) { return (uint32_t)inb(0x4D0) | ((uint32_t)inb(0x4D1) << 8); }
uint32_t hostirq_open(uint32_t line) {
    if (line < 8u || line > 15u) { return 0; }
    g_hostirq_save = inb(PIC2_DATA);
    g_hostirq_count = 0; g_hostirq_flag = 0; g_hostirq_line = line;
    outb(PIC2_DATA, (uint8_t)(0xFFu & ~(1u << (line - 8u))));      /* only the controller's line at the slave */
    outb(PIC1_DATA, 0xFB);                                         /* only the cascade at the master */
    return 1;
}
void hostirq_close(void) {
    if (g_hostirq_line == 0) { return; }
    outb(PIC2_DATA, g_hostirq_save);
    g_hostirq_line = 0;
}
void hostirq_unmask(void) {
    if (g_hostirq_line != 0) { outb(PIC2_DATA, (uint8_t)(inb(PIC2_DATA) & ~(1u << (g_hostirq_line - 8u)))); }
}
/* let a pending host interrupt run its handler (the box runs with interrupts off) */
void hostirq_poll(void) { __asm__ volatile("sti; nop; nop; cli"); }
/* test and clear the flag the handler sets */
uint32_t hostirq_take(void) {
    if (!g_hostirq_flag) { return 0; }
    g_hostirq_flag = 0;
    return 1;
}
/* the host slave's request register (OCW3 read-IRR is the default read register) and mask, for the end report */
uint32_t hostirq_state(void) {
    outb(PIC2_CMD, 0x0A);
    return (uint32_t)inb(PIC2_CMD) | ((uint32_t)inb(PIC2_DATA) << 8);
}
/* C9-IP6b END */

/* C9-P3m4b BEGIN ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════
 * THE BODY'S OWN LOCAL APIC, READ AT BRING-UP, AND ONE MESSAGE VECTOR WITH ITS END-OF-INTERRUPT (C9-P3m4b; the lead unit of the C9-P3m4 family; archi :7491).
 *   F1  The entered state is READ, never assumed and never written: IA32_APIC_BASE (a model-specific-register read), and the spurious-vector register and LINT0
 *       (loads from the local APIC's page, reached by the one device map below, or register reads when the host entered x2APIC mode). p3m4b_derive, a PURE function of
 *       those three values, gives ok-xapic, ok-x2apic, or a refusal with its reason (globally disabled; software-disabled; LINT0 masked or not ExtINT). A refusal is
 *       printed as ONE line and nothing is written to make the state usable; a success prints no line in the product build.
 *   F2  One message vector (P3M4B_VEC_MSG) and the spurious vector (P3M4B_VEC_SPUR): the handler counts the vector and writes the local APIC's end-of-interrupt, which is
 *       the unit's ONE product write and runs only on a vector that arrived; the spurious vector is counted and gets no end-of-interrupt.
 *   The lab's message source (a self-interrupt, one interrupt-command write) exists only under SCENARIO_P3M4B_SELF_IRQ and is not in the product build. */
/* P3M4B-PURE:BEGIN — the entered state, derived: no body symbol and no memory access (the host test compiles THIS span with the host's compiler). */
#define P3M4B_V_NOT_READ   0u
#define P3M4B_V_OK_XAPIC   1u
#define P3M4B_V_OK_X2APIC  2u
#define P3M4B_V_GLOBAL_OFF 3u
#define P3M4B_V_SOFT_OFF   4u
#define P3M4B_V_LINT0      5u
static inline uint32_t p3m4b_derive(uint64_t apic_base, uint32_t svr, uint32_t lint0) {
    if (!((apic_base >> 11) & 1u)) { return P3M4B_V_GLOBAL_OFF; }                    /* IA32_APIC_BASE bit 11 clear: the local APIC is globally disabled */
    if (!((svr >> 8) & 1u)) { return P3M4B_V_SOFT_OFF; }                             /* spurious-vector register bit 8 clear: software-disabled */
#ifndef PLANT_P3M4B_LINT0_NOT_CHECKED
    if ((lint0 >> 16) & 1u) { return P3M4B_V_LINT0; }                                /* LINT0 bit 16: masked, so the 8259 no longer reaches the processor */
    if (((lint0 >> 8) & 7u) != 7u) { return P3M4B_V_LINT0; }                         /* LINT0 delivery mode (bits 10:8) is not 7, ExtINT */
#else
    (void)lint0;                                                                     /* PLANT: LINT0 is not looked at */
#endif
    return ((apic_base >> 10) & 1u) ? P3M4B_V_OK_X2APIC : P3M4B_V_OK_XAPIC;         /* IA32_APIC_BASE bit 10: x2APIC mode */
}
static inline const char *p3m4b_word(uint32_t v) {
    switch (v) {
    case P3M4B_V_OK_XAPIC:   return "ok-xapic";
    case P3M4B_V_OK_X2APIC:  return "ok-x2apic";
    case P3M4B_V_GLOBAL_OFF: return "the local APIC is globally disabled (IA32_APIC_BASE bit 11 clear)";
    case P3M4B_V_SOFT_OFF:   return "the local APIC is software-disabled (spurious-vector register bit 8 clear)";
    case P3M4B_V_LINT0:      return "LINT0 is masked or does not carry ExtINT (the 8259 would stop reaching the processor)";
    default:                 return "not read";
    }
}
/* P3M4B-PURE:END */

volatile uint32_t g_p3m4b_count;                  /* message vectors the body took (P3M4B_VEC_MSG) */
volatile uint32_t g_p3m4b_spur;                   /* spurious-vector entries (P3M4B_VEC_SPUR) */
volatile uint32_t g_p3m4b_eoi;                    /* end-of-interrupt writes: one per message vector taken, none for a spurious one */
static volatile uint8_t *g_p3m4b_va;              /* xAPIC: the body's uncached reach of the local APIC's page (0 when not mapped) */
static uint32_t g_p3m4b_state;                    /* 0: not read or refused; 1: ok-xapic; 2: ok-x2apic */

static inline uint64_t p3m4b_rdmsr(uint32_t m) {
    uint32_t lo, hi;
    __asm__ volatile("rdmsr" : "=a"(lo), "=d"(hi) : "c"(m));
    return ((uint64_t)hi << 32) | lo;
}
static inline void p3m4b_wrmsr(uint32_t m, uint64_t v) {
    __asm__ volatile("wrmsr" : : "c"(m), "a"((uint32_t)v), "d"((uint32_t)(v >> 32)));
}

/* THE VERDICT FUNCTION: the unit's one device map, the three reads, the derivation, the one refusal line. Returns 0 on a refusal, else the state (1 xAPIC, 2 x2APIC). */
uint32_t p3m4b_lapic_verdict(void) {
    uint64_t base = p3m4b_rdmsr(0x1Bu);
    uint32_t svr = 0, lint0 = 0;
    if ((base >> 11) & 1u) {                                                        /* a disabled unit is not read (its registers are not defined) */
        if ((base >> 10) & 1u) {
            svr = (uint32_t)p3m4b_rdmsr(0x80Fu);                                    /* x2APIC: the spurious-vector register and LINT0 by their register numbers */
            lint0 = (uint32_t)p3m4b_rdmsr(0x835u);
        } else {
            uint64_t va = vmm_map_device(base & 0xFFFFFFFFFF000ull, 0x1000ull, DEV_UC);
            if (va == 0) {
                serial_puts("P3M4B-LAPIC: refused: the local APIC's page could not be reached (see the DEVMAP line)\n");
                return 0;
            }
            g_p3m4b_va = (volatile uint8_t *)(uintptr_t)va;
            svr = *(volatile uint32_t *)(g_p3m4b_va + 0xF0u);                       /* loads only */
            lint0 = *(volatile uint32_t *)(g_p3m4b_va + 0x350u);
        }
    }
#ifdef PLANT_P3M4B_READ_LINT0_MASKED
    lint0 |= 0x10000u;                                                              /* PLANT: the value read is taken as masked, so the refusal path runs on a real boot */
#endif
    uint32_t v = p3m4b_derive(base, svr, lint0);
    if (v != P3M4B_V_OK_XAPIC && v != P3M4B_V_OK_X2APIC) {
        serial_puts("P3M4B-LAPIC: refused: "); serial_puts(p3m4b_word(v));
        serial_puts(" (IA32_APIC_BASE=0x"); serial_puthex64(base); serial_puts(" SVR=0x"); serial_puthex32(svr);
        serial_puts(" LINT0=0x"); serial_puthex32(lint0); serial_puts("); nothing is written\n");
        return 0;
    }
    g_p3m4b_state = v;
#ifdef SCENARIO_P3M4B_SELF_IRQ
    serial_puts("P3M4B-LAPIC: "); serial_puts(p3m4b_word(v));
    serial_puts(" IA32_APIC_BASE=0x"); serial_puthex64(base); serial_puts(" SVR=0x"); serial_puthex32(svr);
    serial_puts(" LINT0=0x"); serial_puthex32(lint0); serial_puts("\n");
#endif
    return v;
}

/* THE UNIT'S ONE PRODUCT WRITE: the end-of-interrupt to the CPU's own local APIC, on a message vector that arrived */
static void p3m4b_eoi(void) {
    if (g_p3m4b_state == 1u && g_p3m4b_va) {
#ifdef SCENARIO_P3M4B_SELF_IRQ
        serial_puts("P3M4B-LAPICW off=0x00000000000000b0 size=4 val=0x0000000000000000 (end-of-interrupt)\n");
#endif
        *(volatile uint32_t *)(g_p3m4b_va + 0xB0u) = 0u;
        g_p3m4b_eoi++;
    } else if (g_p3m4b_state == 2u) {
#ifdef SCENARIO_P3M4B_SELF_IRQ
        serial_puts("P3M4B-LAPICW msr=0x000000000000080b size=8 val=0x0000000000000000 (end-of-interrupt)\n");
#endif
        p3m4b_wrmsr(0x80Bu, 0ull);
        g_p3m4b_eoi++;
    }
}

#ifdef SCENARIO_P3M4B_SELF_IRQ
/* THE LAB'S MESSAGE SOURCE: one self-interrupt at the message vector (fixed delivery, the self shorthand). The only interrupt-command write in the tree, built only under this
 * flag; the product build has none. Returns 1 when sent. */
uint32_t p3m4b_self_ipi(void) {
    if (g_p3m4b_state == 1u && g_p3m4b_va) {
        serial_puts("P3M4B-LAPICW off=0x0000000000000300 size=4 val=0x0000000000040060 (interrupt command: fixed, self shorthand, message vector)\n");
        *(volatile uint32_t *)(g_p3m4b_va + 0x300u) = P3M4B_VEC_MSG | (1u << 18);
        return 1;
    }
    if (g_p3m4b_state == 2u) {
        serial_puts("P3M4B-LAPICW msr=0x0000000000000830 size=8 val=0x0000000000040060 (interrupt command: fixed, self shorthand, message vector)\n");
        p3m4b_wrmsr(0x830u, (uint64_t)P3M4B_VEC_MSG | (1ull << 18));
        return 1;
    }
    return 0;
}
#endif
/* C9-P3m4b END */

void isr_dispatch(struct isr_frame *f) {
    if (f->int_no == 32) {                        /* IRQ0 — the timer */
        g_ticks++;
        entropy_feed_jitter((uint32_t)rdtsc());   /* the exact tsc at delivery is real jitter */
        pic_eoi(0);                               /* ack the PIC BEFORE any context switch */
        /* C7 P3b-4f-ii: the preemptive scheduler's tick — expire timed waits, and if a ring-3 context was
         * preempted and another thread is runnable, take a turn (never inside a ring-0 act). Inert until
         * the concurrency floor sets g_sched_on. */
        sched_timer_tick(f);
    } else if (g_hostirq_line != 0 && f->int_no == 32u + g_hostirq_line) {     /* C9-IP6b: the controller's line, held masked until the box re-opens it */
        g_hostirq_count++;
        outb(PIC2_DATA, (uint8_t)(inb(PIC2_DATA) | (1u << (g_hostirq_line - 8u))));
        g_hostirq_flag = 1;
        pic_eoi(g_hostirq_line);
    } else if (f->int_no == P3M4B_VEC_MSG) {      /* C9-P3m4b: a message vector: counted, then the local APIC's end-of-interrupt */
        g_p3m4b_count++;                          /* C9-P3m4b */
        p3m4b_eoi();                              /* C9-P3m4b */
    } else if (f->int_no == P3M4B_VEC_SPUR) {     /* C9-P3m4b: the local APIC's spurious vector: counted, and no end-of-interrupt (the unit gives none for it) */
        g_p3m4b_spur++;                           /* C9-P3m4b */
    } else if (f->int_no >= 32 && f->int_no < 48) {
        pic_eoi(f->int_no - 32);                  /* any other IRQ: acknowledge it and move on */
    } else {
        /* A WORKER FAULT (C7 P3b-4a): a ring-3 exception (f->cs RPL == 3) while a worker runs is the
         * hardware ENFORCING the enclosure — a #PF on the body's memory (the direct reach faulted), a #UD
         * from a disabled SYSCALL, a #GP from a privileged op. The body RECORDS it and RECOVERS to the
         * enclosure driver (body_longjmp), never a halt; the enclosure self-check reads what the machine
         * did (L18: enclosure is a hardware fact). A body-side (ring 0) fault still halts loudly below. */
        if (g_in_worker && (f->cs & 3u) == 3u) {
            uint64_t cr2;
            __asm__ volatile("mov %%cr2, %0" : "=r"(cr2));
            g_worker_fault   = f->int_no;
            g_worker_cr2     = cr2;
            g_worker_faultcs = f->cs;
            g_worker_rip     = f->rip;
            g_worker_rsp     = f->rsp;
            g_worker_rbp     = f->rbp;
            g_in_worker      = 0;
            body_longjmp(g_active_ctx, 2);
            /* unreachable */
        }
        /* a CPU exception during bring-up. Announce it (64-bit rip) and HALT (interrupts off) so the
         * nested qemu's gdb stub can read the faulted state — never a silent triple-fault (archi :4023). */
        sh1_s3b_hold_end();   /* sh1_s3b */
        serial_puts("EXC: vector=0x");
        serial_puthex32((uint32_t)f->int_no);
        serial_puts(" err=0x");
        serial_puthex32((uint32_t)f->err_code);
        serial_puts(" rip=0x");
        serial_puthex64(f->rip);
        serial_puts("\n");
        for (;;) {
            __asm__ volatile("cli; hlt");
        }
    }
}
