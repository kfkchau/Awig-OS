/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP6a's MEMORY PLAYER (design/74 part P4, the access kind C9-IP5's port player lacks): a freestanding 32-bit protected-mode program wearing
 * the same minimal Linux boot header (hdr.S) and loaded by the box's own Linux loader. It does two things and nothing else: (1) it READS
 * guest-physical memory at the addresses of an act table (macts.c, written by tools/contract/player.py from the ROWS of family LX68-MEM) and
 * prints each value, so a read the box does not answer ends the guest by name and the print never comes; (2) it reads its OWN BOOT
 * PARAMETERS (the pointer the loader hands it in esi) and prints the memory map entries it finds there, so the map the box tells a guest is
 * on the console. It writes no device and no memory, enables no interrupt, and ends on the guest's own halt.
 *
 * IT IS POSITION INDEPENDENT. The layout under test puts guest-physical RAM at the host-physical base, so this image (linked at 0x100000 like
 * the loader's other tiny guests) is entered at BASE + 0x100000: nothing in it names an absolute address but the stack, which is taken from the
 * run-time distance between where it is and where it was linked (`delta`, printed). Built with -fPIC -fvisibility=hidden: data is reached
 * through the program counter (GOTOFF), never by an absolute address; the host test links it at two bases and finds the images equal but for
 * the one immediate in the entry stub. Output is bytes to the UART's port 0x3F8, one line at a time. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;

struct macta { u32 addr; u32 size; };                                      /* one read: guest-physical address, size in bytes (1, 2 or 4) */
extern const struct macta MACTS[] __attribute__((visibility("hidden")));
extern const u32 NMACTS __attribute__((visibility("hidden")));

static inline void outb(u16 p, u8 v) { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(p)); }
static void uputs(const char *s) { while (*s) { outb(0x3F8, (u8)*s++); } }
static void uhex(unsigned long long v) { const char *hx = "0123456789abcdef"; for (int i = 15; i >= 0; i--) { outb(0x3F8, (u8)hx[(unsigned)((v >> (4 * i)) & 15u)]); } }
static void ux(unsigned long long v) { uputs("0x"); uhex(v); }                       /* a hex value with its 0x, as every other line of the box prints one */
static void udec(u32 v) { char t[12]; int n = 0; do { t[n++] = (char)('0' + v % 10u); v /= 10u; } while (v && n < 11); while (n > 0) { outb(0x3F8, (u8)t[--n]); } }

/* the entry: interrupts off, the stack at the same OFFSET into RAM the old players used (0x180000) wherever RAM now starts, esi (the boot
 * parameters) and delta (run-time address minus link address) handed to main as its two arguments */
__asm__(".text\n"
        ".section .text.start, \"ax\"\n"
        ".globl _start\n_start: cli\n cld\n call 1f\n 1: popl %ebx\n subl $1b, %ebx\n leal 0x180000(%ebx), %esp\n pushl %ebx\n pushl %esi\n call main\n 3: cli\n hlt\n jmp 3b\n");

void main(u32 bp, u32 delta) {
    uputs("MEMPLAYER: start acts="); udec(NMACTS); uputs(" esi="); ux(bp); uputs(" delta="); ux(delta); uputs("\n");
    for (u32 i = 0; i < NMACTS; i++) {
        u32 a = MACTS[i].addr, n = MACTS[i].size;
        u32 v = n == 1 ? *(volatile u8 *)a : n == 2 ? *(volatile u16 *)a : *(volatile u32 *)a;
        uputs("MEMPLAYER-READ: i="); udec(i); uputs(" gpa="); ux(a); uputs(" size="); udec(n); uputs(" value="); ux(v); uputs("\n");
    }
    const u8 *b = (const u8 *)bp;                                          /* the boot parameters: e820 entry count at 0x1E8, the table at 0x2D0 (20 bytes each) */
    u32 ne = b[0x1E8];
    uputs("MEMPLAYER-MAP: entries="); udec(ne); uputs("\n");
    for (u32 i = 0; i < ne && i < 128u; i++) {
        const u8 *e = b + 0x2D0 + 20u * i;
        unsigned long long base = 0, len = 0; u32 ty = 0;
        for (int k = 7; k >= 0; k--) { base = (base << 8) | e[k]; len = (len << 8) | e[8 + k]; }
        for (int k = 3; k >= 0; k--) { ty = (ty << 8) | e[16 + k]; }
        uputs("MEMPLAYER-E820: i="); udec(i); uputs(" base="); ux(base); uputs(" len="); ux(len); uputs(" type="); udec(ty); uputs("\n");
    }
    uputs("MEMPLAYER-END\n");
}
