/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · the guest's own first program.
 * NON-GOAL: no offensive capability. The /init of the C9 P3e-A Linux module (extended by C9 P3f): static, no libc.
 * With NO `p3f_loop=` on the kernel command line (the kernel hands an unknown `key=value` option to /init in its
 * environment) it prints one line and halts, as in P3e. With `p3f_loop=<cycles>` it first reads the guest's own TSC,
 * prints it as `TSC1: <16 hex>`, spins until its TSC has advanced that many cycles, reads it again and prints
 * `TSC2: <16 hex>`, then the init's line and the halt. The two printed readings are EVIDENCE LINES on the console:
 * the box stamps the host's TSC and its ledger at the transmit of each line, and a check reads the guest's own
 * delta against the host's less the ledger (C9 P3f, A2). No record of the box carries them.
 * EACH READING IS SENT THROUGH THE UART'S PORT DIRECTLY (iopl, then `out`), NOT through the tty, and AS ONE SEQUENCE: the six-byte
 * tag, then the reading, then its digits. A line the tty writes is queued and leaves at the kernel's transmit interrupts, which
 * on this lab arrive seconds of the guest's own time after the write; and every exit the guest takes is followed by the
 * interrupts that are pending, so the more exits stand between the reading and the box's stamp the more of the guest's own
 * time lies between them (measured, C9 P3f A0 (viii)). The box stamps the FIRST DIGIT's exit, one exit after the reading.
 * C9 P3j adds ONE option, `p3j_wait=<ms>`: the same two readings with a nanosleep of that many milliseconds between them instead of the
 * spin (the guest then has nothing to run and halts with interrupts on, which the box serves as an idle wait). It is read from the same
 * environment and is ignored when `p3f_loop=` is also given. */
typedef unsigned long ul;
static long sys5(long n, long a, long b, long c, long d, long e) {
    long r; register long r10 __asm__("r10") = d; register long r8 __asm__("r8") = e;
    __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c), "r"(r10), "r"(r8) : "rcx", "r11", "memory");
    return r;
}
static long wr(int fd, const char *s, ul n) { return sys5(1, fd, (long)s, (long)n, 0, 0); }
static ul slen(const char *s) { ul n = 0; while (s[n]) n++; return n; }
static ul rdtsc(void) { unsigned lo, hi; __asm__ volatile("rdtsc" : "=a"(lo), "=d"(hi)); return ((ul)hi << 32) | lo; }
/* the value of `key` (`p3f_loop=` or `p3j_wait=`) in the environment (0 when absent) */
static ul env_val(const char *const *envp, const char *k) {
    for (; *envp; envp++) {
        const char *e = *envp;
        ul i = 0;
        while (k[i] && e[i] == k[i]) i++;
        if (k[i] == 0) { ul v = 0; for (e += i; *e >= '0' && *e <= '9'; e++) v = v * 10 + (ul)(*e - '0'); return v; }
    }
    return 0;
}
static void fmt(char *b, const char *tag, ul v) {
    const char *hx = "0123456789abcdef"; ul i;
    for (i = 0; i < 6; i++) { b[i] = tag[i]; }            /* "TSC1: " */
    for (i = 0; i < 16; i++) { b[6 + i] = hx[(v >> (60 - 4 * i)) & 15]; }
    b[22] = '\n';
}
static void emit(const char *b, ul from, ul to) {
    ul i;
    for (i = from; i < to; i++) { __asm__ volatile("outb %0, %1" : : "a"(b[i]), "Nd"((unsigned short)0x3f8)); }   /* the UART's THR */
}
/* one reading: (after the wait, if any) the six-byte tag is sent, the TSC is read, formatted, and its sixteen digits and the newline sent; the box
 * stamps the first digit's exit, the one exit that follows the reading by a few instructions */
static ul reading(const char *tag, ul t1, ul loop) {
    char b[24]; ul t;
    fmt(b, tag, 0);                                       /* touch the code and the stack once, before the timed reading */
    if (t1 != 0) { while (rdtsc() - t1 < loop) { __asm__ volatile("pause"); } }
    emit(b, 0, 6);
    t = rdtsc();
    fmt(b, tag, t); emit(b, 6, 23);
    return t;
}
void start_c(ul *sp) {
    const char *const *envp = (const char *const *)(sp + 1 + (long)sp[0] + 1);
    sys5(83, (long)"/dev", 0755, 0, 0, 0);                    /* mkdir /dev */
    sys5(133, (long)"/dev/console", 020600, 0x501, 0, 0);     /* mknod /dev/console c 5 1 */
    int c = (int)sys5(2, (long)"/dev/console", 1, 0, 0, 0);
    const char *line = "INIT-LINE: hello from /init (pid 1) in the box\n";
    ul loop = env_val(envp, "p3f_loop="), wait = env_val(envp, "p3j_wait=");
    if (c >= 0 && (loop || wait) && sys5(172, 3, 0, 0, 0, 0) == 0) {    /* iopl(3): the init may use the UART's port itself */
        ul t1 = reading("TSC1: ", 0, 0);
        if (!loop) {                                          /* p3j_wait: sleep `wait` milliseconds on the guest's own clock, then the second reading */
            long ts[2]; ts[0] = (long)(wait / 1000); ts[1] = (long)(wait % 1000) * 1000000L;
            sys5(35, (long)ts, 0, 0, 0, 0);                   /* nanosleep */
            reading("TSC2: ", 0, 0);
        } else {
            reading("TSC2: ", t1, loop);                      /* spins until the TSC has advanced `loop` */
        }
    }
    if (c >= 0) { wr(c, line, slen(line)); }
    sys5(169, 0xfee1dead, 672274793, 0xCDEF0123, 0, 0);       /* reboot(LINUX_REBOOT_CMD_HALT) */
    for (;;) { sys5(34, 0, 0, 0, 0, 0); }                     /* pause */
}
__asm__(".global _start\n_start:\n  mov %rsp, %rdi\n  and $-16, %rsp\n  call start_c\n");
