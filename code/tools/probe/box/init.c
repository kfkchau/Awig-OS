/* Awig OS provenance · FRAME: systems-architecture · CORPUS-CLASS: build-tooling · the stick's worker /init: a static, no-libc /init of the boxed Linux guest. It reads /drivers.list (the one declared list of
 * driver files, its copy in the initramfs), loads each listed file in the list's order by finit_module, writes ONE line a load in the kept form, and then STANDS (a loop on pause). Its start and its loader are the
 * C9-P3l fixture's own (tests/fixtures/c9_p3l_linux/init.c, read only): the console path (iopl(3), then every line straight to the UART's port), the three mounts, the loader and its failure text. It has no shell, no
 * network, no test command, no mark, no sha code, no event cap and no reboot; only /dev, /proc and /sys are mounted. Its one duty after the loads is to READ THE KEYS (AWIG-SH1 P5K): it waits, with no time cap,
 * for the node /dev/input/event0, opens it, writes ONE READY FORM, then reads the node's 24-byte events for ever and writes each key event (type 1) as ONE FOUR-BYTE FORM to the box's key port by one 32-bit write: the code
 * as two bytes little-endian, the value as one byte (0 up, 1 down, 2 repeat), the marker 0x4B; the ready form is code 0, value 0, the marker 0x52. Nothing of a key goes to the UART. NON-GOAL: no
 * offensive capability. Built in the lab guest only; validate by reading and by the stick boot. · SPDX-License-Identifier: GPL-3.0-or-later · Copyright (C) Kelvin Chau · see LICENSE and LICENSING.md */
typedef unsigned long ul;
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
static long gclock_ms(void) { long ts[2]; sc(228, 1, (long)ts, 0, 0, 0); return ts[0] * 1000L + ts[1] / 1000000L; }   /* CLOCK_MONOTONIC, the guest's own ms */

static void msleep(long ms) { long ts[2]; ts[0] = ms / 1000; ts[1] = (ms % 1000) * 1000000L; sc(35, (long)ts, 0, 0, 0, 0); }   /* nanosleep: the guest's own clock */
#define KEY_PORT 0x0B00                                   /* the box's key port for a standing guest (src/awigos/body/vmx.c SH1_P5K_KEY_PORT) */
static void key_out(unsigned code, unsigned value, unsigned marker) {
    unsigned w = (code & 0xFFFFu) | ((value & 0xFFu) << 16) | (marker << 24);
    __asm__ volatile("outl %0, %1" : : "a"(w), "Nd"((unsigned short)KEY_PORT));
}
static void read_keys(void) {
    int fd;
    for (;;) { fd = (int)sc(2, (long)"/dev/input/event0", 0, 0, 0, 0); if (fd >= 0) { break; } msleep(100); }   /* no time cap: the keyboard binds when the controller's driver does */
    key_out(0, 0, 0x52);                                  /* the road's open event, once */
    static unsigned char ev[24 * 8];
    for (;;) {
        long n = sc(0, fd, (long)ev, sizeof ev, 0, 0);
        if (n < 24) { msleep(100); continue; }
        for (long o = 0; o + 24 <= n; o += 24) {
            unsigned short ty = *(unsigned short *)(ev + o + 16), cd = *(unsigned short *)(ev + o + 18);
            int v = *(int *)(ev + o + 20);
            if (ty == 1) { key_out(cd, (unsigned)v, 0x4B); }   /* EV_KEY only: synchronisation and scan-code events are not keys */
        }
    }
}

static char cfg[8192];
static char path[128];
static void do_load(const char *p) {
    int fd = (int)sc(2, (long)p, 0, 0, 0, 0);
    if (fd < 0) { out("H3-LOAD "); out(p); out(" open-failed rc="); dec(fd); out("\n"); return; }
    long r = sc(313, fd, (long)"", 0, 0, 0);
    out("H3-LOAD "); out(p); out(" finit_module rc="); dec(r); out(r == 0 ? " OK\n" : " FAILED (negative errno)\n");
    sc(3, fd, 0, 0, 0, 0);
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
    int fd = (int)sc(2, (long)"/drivers.list", 0, 0, 0, 0);
    long n = fd >= 0 ? sc(0, fd, (long)cfg, sizeof cfg - 1, 0, 0) : -1;
    long loaded = 0;
    if (n > 0) {
        cfg[n] = 0;
        for (char *p = cfg; *p;) {
            char *line = p; while (*p && *p != '\n') { p++; } if (*p) { *p++ = 0; }
            while (*line == ' ') { line++; }
            if (*line == 0 || *line == '#') { continue; }                     /* a blank line or a comment */
            ul k = 0; while (line[k] && line[k] != ' ' && k < 100) { k++; }     /* the first word of the line is the file's name; the rest is its duty */
            if (line[k] && line[k] != ' ') { out("H3-LIST name too long\n"); continue; }
            char *d = path; const char *pre = "/m/"; while (*pre) { *d++ = *pre++; }
            for (ul i = 0; i < k; i++) { *d++ = line[i]; }
            const char *suf = ".ko"; while (*suf) { *d++ = *suf++; } *d = 0;
            do_load(path); loaded++;
        }
    } else { out("H3-INIT: /drivers.list not read rc="); dec(n); out("\n"); }
    out("H3-STAND: loads="); dec(loaded); out(" guest-clock-ms="); dec(gclock_ms()); out("\n"); lflush();
    if (uart_ok) { read_keys(); }                            /* the one duty: read the keys (it does not return) */
    for (;;) { sc(34, 0, 0, 0, 0, 0); }                      /* pause: the init stands, it does not reboot */
}
__asm__(".global _start\n_start:\n  mov %rsp, %rdi\n  and $-16, %rsp\n  call start_c\n");
