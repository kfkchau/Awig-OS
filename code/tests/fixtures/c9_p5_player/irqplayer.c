/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP6b's INTERRUPT PLAYER (design/74 part P4, the access kind the port, memory and timer players lack): a freestanding 32-bit protected-mode program
 * wearing the same minimal Linux boot header (hdr.S), loaded by the box's own Linux loader, in the position-independent form of memplayer.c. It does the
 * act of an interrupt-wait row and nothing else: it finds the one USB host controller by reading the PCI configuration the box presents (mechanism #1),
 * takes its register window (BAR 0) and its interrupt-line byte, builds its own descriptor tables, unmasks the controller's line in the virtual slave and
 * the master's cascade, resets and starts the controller with its rings in its own RAM, and issues N No-Op commands one at a time (N is the act table's,
 * read from the rows of family LX68-DEVIRQ by tools/contract/player.py); each completion raises the line, and the handler drains the event ring, clears
 * the controller's pending bits, queues the next command and ends the interrupt (the slave's end-of-interrupt, then the master's). It prints its own
 * counts and ends on the guest's own halt. It sees the ORDER and PRESENCE of the interrupt acts and the three equal counts; it does not see the
 * interrupt's TIME (design/74 P4's cap: acts, not time).
 *
 * IT IS POSITION INDEPENDENT (-fPIC -fvisibility=hidden, linked to an ELF and flattened): the layout of C9-IP6a puts the guest's RAM at the host-physical
 * base, so this image is entered at BASE + 0x100000 and `delta` (printed) is that base; the controller is handed host-physical = delta + each ring's
 * offset, which is the guest-physical address the program stores. Output is bytes to the UART's port 0x3F8, one line at a time; nothing is printed
 * inside the handler. A STALL (no completion for a long span of the guest's own TSC) ends the run with its counts so a box that delivers nothing ends
 * normally with handler=0. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;

struct iact { u32 n; u32 line; };                                           /* one act: how many No-Op commands, the line the rows name */
extern const struct iact IACTS[] __attribute__((visibility("hidden")));
extern const u32 NIACTS __attribute__((visibility("hidden")));

static inline void outb(u16 p, u8 v) { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(p)); }
static inline void outl(u16 p, u32 v) { __asm__ volatile("outl %0, %1" : : "a"(v), "Nd"(p)); }
static inline u32 inl(u16 p) { u32 v; __asm__ volatile("inl %1, %0" : "=a"(v) : "Nd"(p)); return v; }
static inline u64 rdtsc(void) { u32 lo, hi; __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi)); return ((u64)hi << 32) | lo; }
static inline void sti(void) { __asm__ volatile("sti" ::: "memory"); }
static inline void cli(void) { __asm__ volatile("cli" ::: "memory"); }
static inline void cpu_pause(void) { __asm__ volatile("pause" ::: "memory"); }

static void uputs(const char *s) { while (*s) { outb(0x3F8, (u8)*s++); } }
static void uhex(u64 v) { const char *hx = "0123456789abcdef"; for (int i = 15; i >= 0; i--) { outb(0x3F8, (u8)hx[(unsigned)((v >> (4 * i)) & 15u)]); } }
static void ux(u64 v) { uputs("0x"); uhex(v); }
static void udec(u32 v) { char t[12]; int n = 0; do { t[n++] = (char)('0' + v % 10u); v /= 10u; } while (v && n < 11); while (n > 0) { outb(0x3F8, (u8)t[--n]); } }

/* the layout of the guest's RAM above the image: offsets from the RAM's base (delta) */
#define DCBAA 0x200000u
#define CMDR  0x210000u
#define EVR   0x220000u
#define ERST  0x230000u
#define STALL_CYCLES 4000000000ull                                          /* the guest's own TSC: no completion for this long is a stall */

static volatile u32 dev_ints, ncomp, nother, issued, evidx, cidx, stray, faults;
static volatile u32 ccs = 1;
static u32 base, nmax, bar, op, rt, ir, db;
static u32 idt[512] __attribute__((aligned(16)));                           /* 256 gates of 8 bytes */
static u32 gdt[6] __attribute__((aligned(16)));
static u8 gdtp[6], idtp[6];

extern void isr_dev(void) __attribute__((visibility("hidden")));
extern void isr_stray(void) __attribute__((visibility("hidden")));
extern void isr_fault(void) __attribute__((visibility("hidden")));

static inline u32 mr(u32 a) { return *(volatile u32 *)a; }
static inline void mw(u32 a, u32 v) { *(volatile u32 *)a = v; }

static int waitbit(u32 a, u32 mask, u32 want) {
    u64 t0 = rdtsc();
    while ((mr(a) & mask) != want) { if (rdtsc() - t0 > STALL_CYCLES) { return -1; } cpu_pause(); }
    return 0;
}

static u32 cfg(u32 d, u32 f, u32 off) { outl(0xCF8, 0x80000000u | (d << 11) | (f << 8) | (off & 0xFCu)); return inl(0xCFC); }

static void setgate(u32 v, void (*h)(void)) {
    u32 o = (u32)(unsigned long)h;
    idt[v * 2u] = (0x08u << 16) | (o & 0xFFFFu);
    idt[v * 2u + 1u] = (o & 0xFFFF0000u) | 0x8E00u;
}
/* the descriptor tables: the segment registers the box enters with are flat and cached, so the new tables only have to answer for selectors 0x08 and
 * 0x10 when an interrupt loads CS from the gate and the iret loads it back; nothing here reloads a segment register */
static void tables(u32 vec_dev) {
    gdt[0] = 0; gdt[1] = 0;
    gdt[2] = 0x0000FFFFu; gdt[3] = 0x00CF9A00u;                             /* 0x08: flat 32-bit code */
    gdt[4] = 0x0000FFFFu; gdt[5] = 0x00CF9200u;                             /* 0x10: flat data */
    for (u32 v = 0; v < 256u; v++) { setgate(v, v < 32u ? isr_fault : isr_stray); }
    setgate(vec_dev, isr_dev);
    *(u16 *)gdtp = 23; *(u32 *)(gdtp + 2) = (u32)(unsigned long)gdt;
    *(u16 *)idtp = 256 * 8 - 1; *(u32 *)(idtp + 2) = (u32)(unsigned long)idt;
    __asm__ volatile("lgdt (%0)" : : "r"(gdtp) : "memory");
    __asm__ volatile("lidt (%0)" : : "r"(idtp) : "memory");
}
/* the virtual 8259 pair: master vectors from 0x20, slave from 0x28; the master's cascade and the controller's one line unmasked, nothing else */
static void pic_init(u32 line) {
    outb(0x20, 0x11); outb(0xA0, 0x11);
    outb(0x21, 0x20); outb(0xA1, 0x28);
    outb(0x21, 0x04); outb(0xA1, 0x02);
    outb(0x21, 0x01); outb(0xA1, 0x01);
    outb(0x21, 0xFB); outb(0xA1, (u8)(0xFFu & ~(1u << (line - 8u))));
}

static void issue(void) {
    volatile u32 *t = (volatile u32 *)(base + CMDR + cidx * 16u);
    t[0] = 0; t[1] = 0; t[2] = 0;
    __asm__ volatile("" ::: "memory");
    t[3] = (23u << 10) | 1u;                                                /* a No-Op Command TRB, cycle bit 1 */
    cidx++; issued++;
    mw(db, 0);                                                              /* doorbell 0: the command ring */
}
void dev_c(void) {
    dev_ints++;
    for (;;) {
        for (;;) {
            volatile u32 *e = (volatile u32 *)(base + EVR + evidx * 16u);
            if ((e[3] & 1u) != ccs) { break; }
            u32 type = (e[3] >> 10) & 63u;
            if (type == 33u) { ncomp++; } else { nother++; }                /* 33: a Command Completion Event */
            evidx++;
            if (evidx == 1024u) { evidx = 0; ccs ^= 1u; }
        }
        mw(ir + 0x18, (base + EVR + evidx * 16u) | 8u); mw(ir + 0x1C, 0);   /* the new dequeue pointer (host-physical), event-handler-busy cleared */
        mw(ir, 3u);                                                         /* IMAN: clear the pending bit, keep the enable */
        mw(op + 4, 8u);                                                     /* USBSTS: clear the event interrupt */
        volatile u32 *e2 = (volatile u32 *)(base + EVR + evidx * 16u);
        if ((e2[3] & 1u) != ccs) { break; }                                 /* an event that landed while the busy bit was set raises no interrupt: look again */
    }
    if (ncomp < nmax && issued == ncomp) { issue(); }                       /* one command outstanding: queue the next */
    outb(0xA0, 0x20); outb(0x20, 0x20);                                     /* end of interrupt: the slave, then the master's cascade line */
}
void stray_c(void) { stray++; outb(0xA0, 0x20); outb(0x20, 0x20); }
void fault_c(void) { cli(); uputs("IRQPLAYER-FAULT\n"); for (;;) { __asm__ volatile("hlt"); } }
__asm__(".text\n"
        ".globl isr_dev\nisr_dev: pusha\n cld\n call dev_c\n popa\n iret\n"
        ".globl isr_stray\nisr_stray: pusha\n cld\n call stray_c\n popa\n iret\n"
        ".globl isr_fault\nisr_fault: cld\n call fault_c\n 1: hlt\n jmp 1b\n"
        ".section .text.start, \"ax\"\n"
        ".globl _start\n_start: cli\n cld\n call 1f\n 1: popl %ebx\n subl $1b, %ebx\n leal 0x180000(%ebx), %esp\n pushl %ebx\n pushl %esi\n call main\n 3: cli\n hlt\n jmp 3b\n");

/* the controller: reset, rings in the guest's own RAM at host-physical = base + guest-physical (the layout of C9-IP6a) */
static int xhci_up(void) {
    op = bar + (mr(bar) & 0xFFu);
    rt = bar + mr(bar + 0x18); db = bar + mr(bar + 0x14); ir = rt + 0x20;
    mw(op, mr(op) & ~1u);
    if (waitbit(op + 4, 1u, 1u)) { return -1; }                             /* USBSTS.HCH */
    mw(op, 2u);                                                             /* USBCMD.HCRST */
    if (waitbit(op, 2u, 0u)) { return -2; }
    if (waitbit(op + 4, 0x800u, 0u)) { return -3; }                         /* USBSTS.CNR */
    mw(op + 0x38, 1u);                                                      /* CONFIG: one slot */
    mw(op + 0x30, base + DCBAA); mw(op + 0x34, 0);
    mw(op + 0x18, (base + CMDR) | 1u); mw(op + 0x1C, 0);
    volatile u32 *es = (volatile u32 *)(base + ERST);
    es[0] = base + EVR; es[1] = 0; es[2] = 1024u; es[3] = 0;
    mw(ir + 0x08, 1u);
    mw(ir + 0x18, base + EVR); mw(ir + 0x1C, 0);
    mw(ir + 0x10, base + ERST); mw(ir + 0x14, 0);
    mw(ir, 2u);                                                             /* IMAN: interrupt enable */
    mw(op, 5u);                                                             /* USBCMD.RS and INTE */
    if (waitbit(op + 4, 1u, 0u)) { return -4; }
    return 0;
}
static void xhci_down(void) { mw(op, mr(op) & ~5u); mw(ir, 3u); mw(op + 4, 8u); }

void main(u32 bp, u32 delta) {
    base = delta;
    uputs("IRQPLAYER: start acts="); udec(NIACTS); uputs(" esi="); ux(bp); uputs(" delta="); ux(delta); uputs("\n");
    u32 d, found = 0;
    for (d = 0; d < 32u && !found; d++) {
        u32 id = cfg(d, 0, 0);
        if ((id & 0xFFFFu) == 0xFFFFu) { continue; }
        if ((cfg(d, 0, 8) >> 8) == 0x0C0330u) { found = 1; break; }
    }
    if (!found) { uputs("IRQPLAYER-NOCTL\n"); uputs("IRQPLAYER-END\n"); return; }
    u32 raw = cfg(d, 0, 0x10), hi = (((raw >> 1) & 3u) == 2u) ? cfg(d, 0, 0x14) : 0u;
    u32 ic = cfg(d, 0, 0x3C), line = ic & 0xFFu, pin = (ic >> 8) & 0xFFu;
    bar = raw & ~0xFu;
    uputs("IRQPLAYER-CTL: dev="); udec(d); uputs(" bar="); ux(bar); uputs(" bar-hi="); ux(hi); uputs(" line="); udec(line); uputs(" pin="); udec(pin); uputs("\n");
    if (hi != 0 || bar == 0 || line < 8u || line > 15u) { uputs("IRQPLAYER-NOLINE\n"); uputs("IRQPLAYER-END\n"); return; }
    for (u32 i = 0; i < NIACTS; i++) {
        nmax = IACTS[i].n;
        tables(0x28u + (line - 8u));
        pic_init(line);
        int rc = xhci_up();
        if (rc) { uputs("IRQPLAYER-UPFAIL: rc="); udec((u32)(-rc)); uputs("\n"); uputs("IRQPLAYER-END\n"); return; }
        sti();
        issue();
        u32 last = 0; u64 t_last = rdtsc(); int stall = 0;
        while (ncomp < nmax) {
            if (ncomp != last) { last = ncomp; t_last = rdtsc(); }
            else if (rdtsc() - t_last > STALL_CYCLES) { stall = 1; break; }
            cpu_pause();
        }
        cli();
        xhci_down();
        uputs("IRQPLAYER-ACT: i="); udec(i); uputs(" n="); udec(nmax); uputs(" line="); udec(line); uputs(" issued="); udec(issued);
        uputs(" completions="); udec(ncomp); uputs(" handler="); udec(dev_ints); uputs(" other="); udec(nother);
        uputs(" stray="); udec(stray); uputs(" stall="); udec((u32)stall); uputs("\n");
    }
    uputs("IRQPLAYER-END\n");
}
