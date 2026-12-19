/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: test-fixture · the guest's /init of C9-P3l (RECOVERED, code byte for byte, from the C9-P3h2 and C9-P3h3 spike diffs; only this leading comment differs).
 * NON-GOAL: no offensive capability. A static, no-libc /init that runs a small script from /h2.conf, one command per line:
 *   say <text>            print a line            load <path>          finit_module of an (uncompressed) module file, prints the return code
 *   sleep_ms <ms>         nanosleep, the argument is MILLISECONDS of the guest's own clock
 *   wait_ms <path> <ms>   poll stat() every 100 ms (guest clock) until the node exists or <ms> guest milliseconds are spent
 *   wait2_ms <pathA> <pathB> <ms>  as wait_ms, either node ends it
 *   procirq <file>        the interrupt-line rows of /proc/interrupts only      rl <path>   readlink
 *   ls <dir>              names in a directory    cat <file>           first 600 bytes of a file      proc <file>   a whole file, one console line per file line
 *   mark <n>              outl(0x500, n)  (the clone's marker port: the box snapshots its counters)
 *   readsec <path>        read the first 512 bytes, print the first 32 as hex and the sha256 of the 512
 *   evwait_ms <path> <ms> open an event node, print its name, print H3-READYKEY, wait for key events, print them (type code value)
 *   done                  print the init's line and halt
 * C9-P3l NOTE: no stage script of this unit calls `mark`: it is an outl to port 0x500, which the finished box declares in no box_ports[] row (src/awigos/body/vmx.c), so it would be a refused row; the command stays here only because the init is recovered, not re-invented.
 * C9-P3h3 CONSOLE PATH (the P3e/P3f init's own: tests/fixtures/c9_p3e_linux/init.c header): each line is sent STRAIGHT TO THE UART PORT
 * (iopl(3) first, then `outb` to 0x3f8, one whole line in one burst), NOT through the tty, whose transmit leaves at the kernel's transmit
 * interrupts, seconds of the guest's clock after the write. Every console line begins "H3-" (the clone's marker lines from the box begin "SPK-"). */
typedef unsigned long ul; typedef unsigned char u8; typedef unsigned int u32; typedef unsigned long long u64;
static long sc(long n, long a, long b, long c, long d, long e) {
    long r; register long r10 __asm__("r10") = d; register long r8 __asm__("r8") = e;
    __asm__ volatile("syscall" : "=a"(r) : "a"(n), "D"(a), "S"(b), "d"(c), "r"(r10), "r"(r8) : "rcx", "r11", "memory");
    return r;
}
static int con = -1, uart_ok = 0;
static ul slen(const char *s) { ul n = 0; while (s[n]) n++; return n; }
static char lbuf[1024]; static ul lfill;
static void lflush(void) {
    if (lfill == 0) { return; }
    if (uart_ok) { for (ul i = 0; i < lfill; i++) { __asm__ volatile("outb %0, %1" : : "a"(lbuf[i]), "Nd"((unsigned short)0x3f8)); } }   /* the UART's THR */
    else if (con >= 0) { sc(1, con, (long)lbuf, (long)lfill, 0, 0); }
    lfill = 0;
}
static void outn(const char *s, ul n) { for (ul i = 0; i < n; i++) { if (lfill == sizeof lbuf) { lflush(); } lbuf[lfill++] = s[i]; if (s[i] == '\n') { lflush(); } } }
static void out(const char *s) { outn(s, slen(s)); }
static void dec(long v) { char t[24]; int n = 0; if (v < 0) { out("-"); v = -v; } if (v == 0) { t[n++] = '0'; } while (v > 0) { t[n++] = (char)('0' + v % 10); v /= 10; } char o[24]; int k = 0; while (n > 0) { o[k++] = t[--n]; } o[k] = 0; out(o); }
static void hex(u64 v, int digits) { char o[20]; const char *hx = "0123456789abcdef"; for (int i = 0; i < digits; i++) { o[i] = hx[(v >> (4 * (digits - 1 - i))) & 15]; } o[digits] = 0; out(o); }
static void outl(unsigned short p, u32 v) { __asm__ volatile("outl %0, %1" : : "a"(v), "Nd"(p)); }
static int streq(const char *a, const char *b) { while (*a && *a == *b) { a++; b++; } return *a == *b; }
static u32 atou(const char *s) { u32 v = 0; while (*s >= '0' && *s <= '9') { v = v * 10 + (u32)(*s++ - '0'); } return v; }
static void msleep(long ms) { long ts[2]; ts[0] = ms / 1000; ts[1] = (ms % 1000) * 1000000L; sc(35, (long)ts, 0, 0, 0, 0); }
static long gclock_ms(void) { long ts[2]; sc(228, 1, (long)ts, 0, 0, 0); return ts[0] * 1000L + ts[1] / 1000000L; }   /* CLOCK_MONOTONIC, the guest's own ms */
static void step(const char *name, long v) { out("H3-STEP "); out(name); out(" unit=ms value="); dec(v); out(" guest-clock-ms="); dec(gclock_ms()); out("\n"); }

/* sha256 */
static const u32 K[64] = {0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define ROR(x,n) (((x) >> (n)) | ((x) << (32 - (n))))
static void sha_block(u32 *h, const u8 *p) {
    u32 w[64], a, b, c, d, e, f, g, hh;
    for (int i = 0; i < 16; i++) { w[i] = ((u32)p[4*i] << 24) | ((u32)p[4*i+1] << 16) | ((u32)p[4*i+2] << 8) | p[4*i+3]; }
    for (int i = 16; i < 64; i++) { u32 s0 = ROR(w[i-15],7) ^ ROR(w[i-15],18) ^ (w[i-15] >> 3), s1 = ROR(w[i-2],17) ^ ROR(w[i-2],19) ^ (w[i-2] >> 10); w[i] = w[i-16] + s0 + w[i-7] + s1; }
    a=h[0]; b=h[1]; c=h[2]; d=h[3]; e=h[4]; f=h[5]; g=h[6]; hh=h[7];
    for (int i = 0; i < 64; i++) { u32 S1 = ROR(e,6) ^ ROR(e,11) ^ ROR(e,25), ch = (e & f) ^ (~e & g), t1 = hh + S1 + ch + K[i] + w[i], S0 = ROR(a,2) ^ ROR(a,13) ^ ROR(a,22), mj = (a & b) ^ (a & c) ^ (b & c), t2 = S0 + mj; hh=g; g=f; f=e; e=d+t1; d=c; c=b; b=a; a=t1+t2; }
    h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=d; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
}
static void sha256_print(const u8 *m, ul len) {
    u32 h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
    u8 buf[128]; ul i = 0;
    for (; i + 64 <= len; i += 64) { sha_block(h, m + i); }
    ul rem = len - i; for (ul k = 0; k < rem; k++) { buf[k] = m[i + k]; }
    buf[rem] = 0x80; ul padlen = (rem < 56) ? 64 : 128;
    for (ul k = rem + 1; k < padlen; k++) { buf[k] = 0; }
    u64 bits = (u64)len * 8; for (int k = 0; k < 8; k++) { buf[padlen - 1 - k] = (u8)(bits >> (8 * k)); }
    sha_block(h, buf); if (padlen == 128) { sha_block(h, buf + 64); }
    for (int k = 0; k < 8; k++) { hex(h[k], 8); }
}

static char cfg[8192];
static void do_load(const char *path) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-LOAD "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    long r = sc(313, fd, (long)"", 0, 0, 0);
    out("H3-LOAD "); out(path); out(" finit_module rc="); dec(r); out(r == 0 ? " OK\n" : " FAILED (negative errno)\n");
    sc(3, fd, 0, 0, 0, 0);
}
static void do_wait(const char *path, long ms) {
    long waited = 0; u8 st[144]; step("wait_ms", ms);
    while (waited <= ms) { if (sc(4, (long)path, (long)st, 0, 0, 0) == 0) { out("H3-WAIT "); out(path); out(" found after "); dec(waited); out(" ms\n"); return; } msleep(100); waited += 100; }
    out("H3-WAIT "); out(path); out(" NOT found within "); dec(ms); out(" ms\n");
}
static void do_wait2(const char *pa, const char *pb, long ms) {
    long waited = 0; u8 st[144]; step("wait2_ms", ms);
    while (waited <= ms) {
        if (sc(4, (long)pa, (long)st, 0, 0, 0) == 0) { out("H3-WAIT "); out(pa); out(" found after "); dec(waited); out(" ms\n"); return; }
        if (sc(4, (long)pb, (long)st, 0, 0, 0) == 0) { out("H3-WAIT "); out(pb); out(" found after "); dec(waited); out(" ms\n"); return; }
        msleep(100); waited += 100; }
    out("H3-WAIT "); out(pa); out(" and "); out(pb); out(" NOT found within "); dec(ms); out(" ms\n");
}
static void do_ls(const char *dir) {
    int fd = (int)sc(2, (long)dir, 0200000, 0, 0, 0);
    if (fd < 0) { out("H3-LS "); out(dir); out(" open-failed rc="); dec(fd); out("\n"); return; }
    static u8 db[4096]; out("H3-LS "); out(dir); out(":");
    for (;;) { long n = sc(217, fd, (long)db, sizeof db, 0, 0); if (n <= 0) { break; }
        for (long o = 0; o < n;) { unsigned short rl = *(unsigned short *)(db + o + 16); const char *nm = (const char *)(db + o + 19); if (!(nm[0] == '.' && (nm[1] == 0 || (nm[1] == '.' && nm[2] == 0)))) { out(" "); out(nm); } o += rl; } }
    out("\n"); sc(3, fd, 0, 0, 0, 0);
}
static void do_cat(const char *path) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-CAT "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    static char b[600]; long n = sc(0, fd, (long)b, 599, 0, 0); out("H3-CAT "); out(path); out(": ");
    if (n > 0) { for (long i = 0; i < n; i++) { if (b[i] == '\n') { b[i] = ' '; } } outn(b, (ul)n); } out("\n"); sc(3, fd, 0, 0, 0, 0);
}
static void do_rl(const char *path) {
    static char b[256]; long n = sc(89, (long)path, (long)b, 255, 0, 0);
    out("H3-RL "); out(path); out(" -> "); if (n > 0) { outn(b, (ul)n); } else { out("(rc="); dec(n); out(")"); } out("\n");
}
/* procirq: /proc/interrupts, ONLY the interrupt-line rows (first non-blank character a digit) -- fewer bytes through the UART port */
static void do_procirq(const char *path) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-IRQ "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    static char b[4096]; long n = sc(0, fd, (long)b, 4095, 0, 0); long ls = 0;
    for (long i = 0; i < n; i++) { if (b[i] == '\n') { long j = ls; while (j < i && b[j] == ' ') { j++; }
        if (j < i && b[j] >= '0' && b[j] <= '9') { out("H3-IRQ| "); outn(b + j, (ul)(i - j)); out("\n"); } ls = i + 1; } }
    sc(3, fd, 0, 0, 0, 0);
}
static void do_proc(const char *path) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-PROC "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    static char b[4096]; long n = sc(0, fd, (long)b, 4095, 0, 0);
    out("H3-PROC "); out(path); out(" bytes="); dec(n); out("\n");
    long ls = 0;
    for (long i = 0; i < n; i++) { if (b[i] == '\n') { out("H3-PROC| "); outn(b + ls, (ul)(i - ls)); out("\n"); ls = i + 1; } }
    if (ls < n) { out("H3-PROC| "); outn(b + ls, (ul)(n - ls)); out("\n"); }
    sc(3, fd, 0, 0, 0, 0);
}
static void do_readsec(const char *path) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-SECTOR "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    static u8 b[512]; long n = sc(0, fd, (long)b, 512, 0, 0);
    out("H3-SECTOR "); out(path); out(" read="); dec(n); out(" first32=");
    for (int i = 0; i < 32 && i < n; i++) { hex(b[i], 2); }
    out(" sha256="); if (n == 512) { sha256_print(b, 512); } else { out("none"); } out("\n"); sc(3, fd, 0, 0, 0, 0);
}
static void do_evwait(const char *path, long ms) {
    int fd = (int)sc(2, (long)path, 0, 0, 0, 0);
    if (fd < 0) { out("H3-EV "); out(path); out(" open-failed rc="); dec(fd); out("\n"); return; }
    char nm[256]; for (int i = 0; i < 256; i++) { nm[i] = 0; }
    long r = sc(16, fd, 0x80FF4506L, (long)nm, 0, 0);
    out("H3-EV "); out(path); out(" name="); if (r >= 0) { out(nm); } else { out("(ioctl rc="); dec(r); out(")"); } out("\n");
    step("evwait_ms", ms); out("H3-READYKEY\n");
    long waited = 0; int got = 0;
    while (waited < ms && got < 6) {
        struct { int fd; short ev, rev; } pf; pf.fd = fd; pf.ev = 1; pf.rev = 0;
        long pr = sc(7, (long)&pf, 1, 1000, 0, 0); waited += 1000;
        if (pr > 0) { u8 e[24 * 8]; long n = sc(0, fd, (long)e, sizeof e, 0, 0);
            for (long o = 0; o + 24 <= n; o += 24) { unsigned short ty = *(unsigned short *)(e + o + 16), cd = *(unsigned short *)(e + o + 18); int v = *(int *)(e + o + 20);
                out("H3-EV event type="); hex(ty, 4); out(" code="); hex(cd, 4); out(" value="); dec(v); out("\n"); got++; } }
    }
    out("H3-EV done events="); dec(got); out("\n"); sc(3, fd, 0, 0, 0, 0);
}
void start_c(ul *sp) {
    (void)sp;
    sc(83, (long)"/dev", 0755, 0, 0, 0);
    sc(133, (long)"/dev/console", 020600, 0x501, 0, 0);
    con = (int)sc(2, (long)"/dev/console", 1, 0, 0, 0);
    long iop = sc(172, 3, 0, 0, 0, 0);                    /* iopl(3) FIRST: every line below goes straight to the UART's port, not through the tty */
    uart_ok = (iop == 0);
    out("H3-INIT: console path="); out(uart_ok ? "uart-port-direct" : "tty-fallback(iopl failed)"); out(" iopl-rc="); dec(iop); out(" guest-clock-ms="); dec(gclock_ms()); out("\n");
    sc(83, (long)"/proc", 0755, 0, 0, 0); sc(83, (long)"/sys", 0755, 0, 0, 0);
    long m1 = sc(165, (long)"devtmpfs", (long)"/dev", (long)"devtmpfs", 0, 0);
    long m2 = sc(165, (long)"proc", (long)"/proc", (long)"proc", 0, 0);
    long m3 = sc(165, (long)"sysfs", (long)"/sys", (long)"sysfs", 0, 0);
    out("H3-INIT: mounts devtmpfs="); dec(m1); out(" proc="); dec(m2); out(" sysfs="); dec(m3); out("\n");
    int fd = (int)sc(2, (long)"/h2.conf", 0, 0, 0, 0);
    long n = fd >= 0 ? sc(0, fd, (long)cfg, sizeof cfg - 1, 0, 0) : -1;
    if (n > 0) {
        cfg[n] = 0;
        for (char *p = cfg; *p;) {
            char *line = p; while (*p && *p != '\n') { p++; } if (*p) { *p++ = 0; }
            if (line[0] == 's' && line[1] == 'a' && line[2] == 'y' && line[3] == ' ') { out("H3-SAY "); out(line + 4); out("\n"); continue; }
            char *w[4] = {0, 0, 0, 0}; int k = 0; char *q = line;
            while (*q && k < 4) { while (*q == ' ') { q++; } if (!*q) { break; } w[k++] = q; while (*q && *q != ' ') { q++; } if (*q) { *q++ = 0; } }
            if (k == 0 || w[0][0] == '#') { continue; }
            if (streq(w[0], "load") && k > 1) { do_load(w[1]); }
            else if (streq(w[0], "sleep_ms") && k > 1) { step("sleep_ms", (long)atou(w[1])); msleep((long)atou(w[1])); }
            else if (streq(w[0], "wait_ms") && k > 2) { do_wait(w[1], (long)atou(w[2])); }
            else if (streq(w[0], "wait2_ms") && k > 3) { do_wait2(w[1], w[2], (long)atou(w[3])); }
            else if (streq(w[0], "ls") && k > 1) { do_ls(w[1]); }
            else if (streq(w[0], "cat") && k > 1) { do_cat(w[1]); }
            else if (streq(w[0], "proc") && k > 1) { do_proc(w[1]); }
            else if (streq(w[0], "procirq") && k > 1) { do_procirq(w[1]); }
            else if (streq(w[0], "rl") && k > 1) { do_rl(w[1]); }
            else if (streq(w[0], "mark") && k > 1) { if (iop == 0) { outl(0x500, atou(w[1])); } out("H3-MARK "); dec(atou(w[1])); out(" guest-clock-ms="); dec(gclock_ms()); out("\n"); }
            else if (streq(w[0], "readsec") && k > 1) { do_readsec(w[1]); }
            else if (streq(w[0], "evwait_ms") && k > 2) { do_evwait(w[1], (long)atou(w[2])); }
            else if (streq(w[0], "done")) { break; }
            else { out("H3-CONF unknown line: "); out(w[0]); out("\n"); }
        }
    } else { out("H3-INIT: /h2.conf not read rc="); dec(n); out("\n"); }
    out("H3-END guest-clock-ms="); dec(gclock_ms()); out("\n");
    out("INIT-LINE: hello from /init (pid 1) in the box\n"); lflush();
    sc(169, 0xfee1dead, 672274793, 0xCDEF0123, 0, 0);
    for (;;) { sc(34, 0, 0, 0, 0, 0); }
}
__asm__(".global _start\n_start:\n  mov %rsp, %rdi\n  and $-16, %rsp\n  call start_c\n");
