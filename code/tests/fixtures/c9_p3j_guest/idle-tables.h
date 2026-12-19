/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-MAINT-15: the TABLE ARITHMETIC of the tiny measuring guest (idle.c), kept apart so a host test can run it. Every address here is an OFFSET into the
 * guest's RAM, added to `delta` (the run-time distance of the guest from the address it was linked at, which is where its RAM sits: the box tells a
 * guest its RAM at the host-physical base it prints at load). Nothing here names an absolute address. Pure: no instruction that touches a device. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;

#define IDT_OFF 0x240000u            /* the interrupt table, at delta + this */
#define GDT_OFF 0x241000u            /* the descriptor table, at delta + this */
#define STACK_OFF 0x180000u          /* the stack's top, at delta + this (the entry stub in idle.c) */
#define CMDLINE_OFF 0x20000u         /* the command line the box wrote, at delta + this (cmd_line_ptr of the boot parameters) */

static inline u32 idt_at(u32 delta) { return delta + IDT_OFF; }
static inline u32 gdt_at(u32 delta) { return delta + GDT_OFF; }

/* one 32-bit interrupt gate to the handler at the RUN-TIME address `off`: selector 0x08, present, DPL 0, type 0xE */
static void fill_gate(volatile u32 *g, u32 off) {
    g[0] = (0x08u << 16) | (off & 0xFFFFu);
    g[1] = (off & 0xFFFF0000u) | 0x8E00u;
}
/* all 256 vectors to the stray handler, vector 0x20 (the timer's line 0) to the timer's */
static void fill_idt(volatile u32 *idt, u32 fault_off, u32 timer_off) {
    for (u32 v = 0; v < 256u; v++) { fill_gate(idt + v * 2u, fault_off); }
    fill_gate(idt + 0x20u * 2u, timer_off);
}
static void fill_gdt(volatile u32 *g) {
    g[0] = 0; g[1] = 0;
    g[2] = 0x0000FFFFu; g[3] = 0x00CF9A00u;     /* 0x08: flat 32-bit code */
    g[4] = 0x0000FFFFu; g[5] = 0x00CF9200u;     /* 0x10: flat data */
}
/* the six bytes lgdt and lidt read: limit then base */
static void descr_ptr(u8 *p, u32 limit, u32 base) {
    p[0] = (u8)limit; p[1] = (u8)(limit >> 8);
    p[2] = (u8)base; p[3] = (u8)(base >> 8); p[4] = (u8)(base >> 16); p[5] = (u8)(base >> 24);
}
