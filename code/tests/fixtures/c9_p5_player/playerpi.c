/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · NON-GOAL: no offensive capability.
 * C9-IP5's PLAYER (design/74 part P4): a freestanding 32-bit protected-mode program wearing a minimal Linux boot header (hdr.S), loaded by the
 * box's own Linux loader. It INTERPRETS AN ACT TABLE (acts.c, written by tools/contract/player.py from a family's PLAY events): per act, in order,
 * one port access repeated n times (an IN act with `until` repeats at most n times and stops when (value & mask) == want), the access the box
 * serves or refuses and a recorder on a scratch clone prints. It never enables interrupts, programs no device beyond the table, and ends on the
 * guest's own halt. Output is bytes to the UART's port 0x3F8: a banner, one PLAYER-ACT line per act (how many accesses were made, and the guest's
 * cycle counter across the act: an observation of the player's own, never an act and never compared by the tuner), PLAYER-END.
 *
 * C9-MAINT-15: THIS IS THE POSITION-INDEPENDENT PLAYER, beside player.c (which is untouched: its module bytes are pinned by the filed IP5 boots' hashes). It is
 * player.c with two changes and nothing else: the entry stub takes `delta` (the run-time distance from the link address, which is where the guest's RAM now
 * sits: the layout of C9-IP6a tells a guest its RAM at the host-physical base) and puts the stack at delta + 0x180000 (nothing else needs it); the act table is reached as a hidden
 * symbol. Built -fPIC -fvisibility=hidden by buildpi.sh, linked to an ELF and flattened by objcopy. It prints the same lines as player.c. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;

struct act { u32 value; u32 n; u32 mask; u32 want; u16 port; u8 op; u8 size; u8 until; u8 pad0; u8 pad1; u8 pad2; };   /* op: 0 = OUT, 1 = IN */
extern const struct act ACTS[] __attribute__((visibility("hidden")));
extern const u32 NACTS __attribute__((visibility("hidden")));

static inline void outb(u16 p, u8 v)  { __asm__ volatile("outb %0, %1" : : "a"(v), "Nd"(p)); }
static inline void outw(u16 p, u16 v) { __asm__ volatile("outw %0, %1" : : "a"(v), "Nd"(p)); }
static inline void outl(u16 p, u32 v) { __asm__ volatile("outl %0, %1" : : "a"(v), "Nd"(p)); }
static inline u8  inb(u16 p) { u8 v;  __asm__ volatile("inb %1, %0" : "=a"(v) : "Nd"(p)); return v; }
static inline u16 inw(u16 p) { u16 v; __asm__ volatile("inw %1, %0" : "=a"(v) : "Nd"(p)); return v; }
static inline u32 inl(u16 p) { u32 v; __asm__ volatile("inl %1, %0" : "=a"(v) : "Nd"(p)); return v; }

static inline unsigned long long rdtsc(void) { u32 lo, hi; __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi)); return ((unsigned long long)hi << 32) | lo; }
static void uhex(unsigned long long v) { const char *hx = "0123456789abcdef"; for (int i = 15; i >= 0; i--) { outb(0x3F8, (u8)hx[(unsigned)((v >> (4 * i)) & 15u)]); } }
static void uputs(const char *s) { while (*s) { outb(0x3F8, (u8)*s++); } }
static void udec(u32 v) { char t[12]; int n = 0; do { t[n++] = (char)('0' + v % 10u); v /= 10u; } while (v && n < 11); while (n > 0) { outb(0x3F8, (u8)t[--n]); } }

static u32 do_in(u8 size, u16 port) { return size == 1 ? inb(port) : size == 2 ? inw(port) : inl(port); }
static void do_out(u8 size, u16 port, u32 v) { if (size == 1) { outb(port, (u8)v); } else if (size == 2) { outw(port, (u16)v); } else { outl(port, v); } }

/* the entry: interrupts off, delta from a call/pop, the stack at the same OFFSET into RAM the old player used (0x180000) wherever RAM now starts */
__asm__(".text\n"
        ".section .text.start, \"ax\"\n"
        ".globl _start\n_start: cli\n cld\n call 1f\n 1: popl %ebx\n subl $1b, %ebx\n leal 0x180000(%ebx), %esp\n call main\n 3: cli\n hlt\n jmp 3b\n");

void main(void) {
    uputs("PLAYER: start acts="); udec(NACTS); uputs("\n");
    for (u32 i = 0; i < NACTS; i++) {
        const struct act *a = &ACTS[i];
        u32 made = 0, last = 0;
        unsigned long long t0 = rdtsc();
        if (a->op == 0) {
            for (u32 k = 0; k < a->n; k++) { do_out(a->size, a->port, a->value); made++; }
        } else {
            for (u32 k = 0; k < a->n; k++) {
                last = do_in(a->size, a->port);
                made++;
                if (a->until && (last & a->mask) == a->want) { break; }
            }
        }
        unsigned long long t1 = rdtsc();
        uputs("PLAYER-ACT: i="); udec(i); uputs(a->op ? " IN" : " OUT"); uputs(" made="); udec(made); uputs(" tsc="); uhex(t1 - t0); uputs("\n");
    }
    uputs("PLAYER-END\n");
}
