/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-MAINT-15: THIS IS THE OLD ABSOLUTE BUILD, kept as it stood before the position-independent rebuild (idle.c; the code is unchanged, this note is the one addition), and built only by
 * build-absolute.sh: it is the PLANT of tests/test_c9_maint15_the_tiny_guests_find_their_base.py (the scan of absolute addresses is shown to find it).
 * It links at 0x100000 with a stack at 0x180000, an interrupt table at 0x240000 and a descriptor table at 0x241000, so it cannot run under the layout
 * that tells the guest its RAM at the host-physical base (C9-IP6a). Do not run it in the lab and do not edit it.
 * C9 P3j's TINY MEASURING GUEST (the starting point is C9 P3g0b's tiny guest). A freestanding 32-bit protected-mode program wearing a
 * minimal Linux boot header (hdr.S), loaded by the box's own Linux loader. It does ONE thing, and the command line (guest-physical 0x20000)
 * says which variant:
 *   var=O  the one-shot: program the 8254's channel 0 ONE-SHOT (mode 0) for n counts, unmask line 0 at the 8259, read the TSC (T1) as the
 *          counter starts, `sti; hlt`; the interrupt handler reads the TSC (T2) first of all and sends the end-of-interrupt; then print
 *          n, T1, T2 through the UART and end with `cli; hlt` (the guest's own halt).
 *   var=U  the timer is never programmed (its channel is not loaded) and the guest halts with interrupts on: nothing can wake it.
 *   var=M  the one-shot is programmed and line 0 stays MASKED at the 8259, and the guest halts with interrupts on: nothing can wake it.
 *   var=P  (C9 P3j0) the same one-shot as O, then `sti` and a `pause` loop until the interrupt stub has read the TSC (T2) and returned: the guest never
 *          halts, so the box needs no idle serve to run it, and g = T2 - T1 reads only whether the one-shot's edge comes due at E on the guest's own counter.
 *   var=S  the 8254 runs PERIODIC (mode 2, n counts) with line 0 unmasked, and the handler never sends the end-of-interrupt: after the first
 *          edge the line stays in service, every later edge is undeliverable, and the second `sti; hlt` waits for a delivery that cannot come.
 *   n=<counts>  the timer's count (default 60000, about 50 ms at the 8254's 1,193,182 Hz).
 * The outside reader compares g = T2 - T1 with E = n x (the box's measured TSC Hz) / 1,193,182; n is the number the GUEST wrote to the timer, which the
 * box's books do not hold. A guest that idles for a whole programmed timeout is idle for nearly all of g. Output is bytes to the UART's port 0x3F8. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32; typedef unsigned long long u64;

static inline void outb(u16 p, u8 v) { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(p)); }
static inline u64 rdtsc(void) { u32 lo, hi; __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi)); return ((u64)hi << 32) | lo; }

#define IDT 0x240000u
#define GDT 0x241000u

volatile u32 t2lo, t2hi, nfired, noeoi;           /* written by the interrupt stub (asm below) */

static void uputs(const char *s) { while (*s) { outb(0x3F8, (u8)*s++); } }
static void uhex(u64 v, int digits) { const char *hx = "0123456789abcdef"; for (int i = digits - 1; i >= 0; i--) { outb(0x3F8, (u8)hx[(v >> (4 * i)) & 15u]); } }
static const char *kfind(const char *s, const char *k) {
    for (; *s; s++) { const char *a = s, *b = k; while (*a && *b && *a == *b) { a++; b++; } if (!*b) { return a; } }
    return 0;
}
static u32 kdec(const char *p) { u32 v = 0; while (*p >= '0' && *p <= '9') { v = v * 10u + (u32)(*p++ - '0'); } return v; }

extern void isr_timer(void); extern void isr_fault(void);
static void setgate(u32 v, void (*h)(void)) {
    volatile u32 *g = (volatile u32 *)(IDT + v * 8u);
    u32 o = (u32)h;
    g[0] = (0x08u << 16) | (o & 0xFFFFu);
    g[1] = (o & 0xFFFF0000u) | 0x8E00u;
}
static void tables(void) {
    volatile u32 *g = (volatile u32 *)GDT;
    g[0] = 0; g[1] = 0;
    g[2] = 0x0000FFFFu; g[3] = 0x00CF9A00u;     /* 0x08: flat 32-bit code */
    g[4] = 0x0000FFFFu; g[5] = 0x00CF9200u;     /* 0x10: flat data */
    for (u32 v = 0; v < 256u; v++) { setgate(v, isr_fault); }
    setgate(0x20u, isr_timer);
    static u8 gp[6], ip[6];
    *(u16 *)gp = 23; *(u32 *)(gp + 2) = GDT;
    *(u16 *)ip = 256 * 8 - 1; *(u32 *)(ip + 2) = IDT;
    __asm__ volatile("lgdt (%0)" : : "r"(gp) : "memory");
    __asm__ volatile("lidt (%0)" : : "r"(ip) : "memory");
    __asm__ volatile("ljmp $0x08, $1f\n1:\n movw $0x10, %%ax\n movw %%ax, %%ds\n movw %%ax, %%es\n movw %%ax, %%ss\n movw %%ax, %%fs\n movw %%ax, %%gs" : : : "eax", "memory");
}
static void pic_init(u8 mmask) {                  /* the virtual 8259 pair through the ports the box traps: vector bases 0x20 and 0x28 */
    outb(0x20, 0x11); outb(0xA0, 0x11);
    outb(0x21, 0x20); outb(0xA1, 0x28);
    outb(0x21, 0x04); outb(0xA1, 0x02);
    outb(0x21, 0x01); outb(0xA1, 0x01);
    outb(0x21, mmask); outb(0xA1, 0xFF);
}

__asm__(".text\n"
        /* the timer's interrupt: the TSC is read before anything else; the end-of-interrupt unless var=S */
        ".globl isr_timer\nisr_timer: pushl %eax\n pushl %edx\n rdtsc\n movl %eax, t2lo\n movl %edx, t2hi\n incl nfired\n"
        " cmpl $0, noeoi\n jne 1f\n movb $0x20, %al\n outb %al, $0x20\n 1: popl %edx\n popl %eax\n iret\n"
        /* any other vector (a fault or a stray): a mark on the UART, then the guest's own halt */
        ".globl isr_fault\nisr_fault: movb $0x21, %al\n movw $0x3f8, %dx\n outb %al, %dx\n cli\n 2: hlt\n jmp 2b\n"
        ".section .text.start, \"ax\"\n"
        ".globl _start\n_start: cli\n cld\n movl $0x180000, %esp\n call main\n 3: cli\n hlt\n jmp 3b\n");

void main(void) {
    const char *cl = (const char *)0x20000;
    const char *p;
    u32 var = 'O', n = 60000;
    if ((p = kfind(cl, "var="))) { var = (u32)*p; }
    if ((p = kfind(cl, "n="))) { n = kdec(p); }
    if (n < 1u || n > 65535u) { n = 60000; }
    tables();
    pic_init(var == 'M' ? 0xFF : 0xFE);           /* line 0 unmasked, except in the masked variant */
    if (var == 'S') { noeoi = 1; }
    uputs("IDLE-GUEST: var="); outb(0x3F8, (u8)var); uputs(" n="); uhex(n, 8); uputs("\n");
    u64 t1 = 0;
    if (var != 'U') {                             /* channel 0, low byte then high byte, binary: mode 0 (one-shot) or mode 2 (periodic) */
        outb(0x43, var == 'S' ? 0x34 : 0x30);
        outb(0x40, (u8)(n & 0xFFu));
        outb(0x40, (u8)(n >> 8));                 /* the counter starts with this write */
        t1 = rdtsc();                             /* T1: the first instruction after the start of the count */
    }
    if (var == 'P') {                             /* the spin: interrupts on, then a pause loop until the stub has run (never halts) */
        __asm__ volatile("sti" : : : "memory");
        while (nfired == 0u) { __asm__ volatile("pause" : : : "memory"); }
    } else {
        __asm__ volatile("sti; hlt" : : : "memory");  /* interrupts on, then the halt: the idle wait the box serves */
    }
    if (var == 'S') {                             /* the first edge came and the line was never ended: halt again, the second edge cannot be delivered */
        uputs("IDLE-S: the first edge was delivered, the line is in service\n");
        __asm__ volatile("sti; hlt" : : : "memory");
        uputs("IDLE-S: UNEXPECTED wake\n");
    }
    __asm__ volatile("cli" : : : "memory");
    uputs("IDLE-N: "); uhex(n, 8); uputs("\n");
    uputs("IDLE-T1: "); uhex(t1, 16); uputs("\n");
    uputs("IDLE-T2: "); uhex(((u64)t2hi << 32) | t2lo, 16); uputs("\n");
    uputs("IDLE-FIRED: "); uhex(nfired, 8); uputs("\n");
    uputs("IDLE-END\n");
}
