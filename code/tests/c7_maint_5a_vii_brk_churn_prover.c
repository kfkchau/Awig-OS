/* Awig OS — THE BRK GROW/SHRINK CHURN PROVER (C7-MAINT-5A-VII-BRK-PLANT-REHOME; design/54 §5 L19).
 *
 * WHY THIS PROVER EXISTS. The brk-down-reclaim plant (serve.c PLANT_BRK_DOWN_LEAK — the pre-fix break act at
 * BOTH folded sites: a shrinking break leaves its pages mapped and their frames unfreed, and the next growing
 * break maps FRESH frames over those still-present pages, orphaning the old ones) needs a prover whose break
 * grow/shrink churn genuinely EXCEEDS the 256 MiB frame pool when the reclaim is disabled, so that disabling
 * it REDS the run by a REAL mechanism (a real out-of-memory), and enabling it runs green (the shrink returns
 * the frames and the next grow reuses them). It was homed on test_ep26 at 5a-vii's close, where the plant
 * drained the pool (low-water 0x38, 4x MemoryError). MEASURED since, on the body with read-only counters
 * (planning/evidence/C7-MAINT-5A-VII-BRK-PLANT-REHOME/): the plant still disables the reclaim, but today's
 * test_ep26 shrinks its break 29 times (7,991 pages) where the 5a-vii-close tree shrank it 48 times (14,825
 * pages), so under the plant it orphans 7,689 frames (~30 MiB) against ~12,800 frames (~50 MiB) of green
 * headroom and completes 77 OK. That home became a check that cannot fail. This ordinary real-libc program
 * is the measured prover instead — the munmap precedent (c7_p3b_5a_vii_mmap_churn_prover.c), same build
 * path, same idiom.
 *
 * IT IS NOT WRITTEN TO FIT THE BODY (L19). It is an ordinary dynamically-linked glibc program compiled by the
 * guest's own `gcc -O2 -pthread -no-pie` against the real C library (the P3b-4d DYNAMIC build path). Every
 * line is ordinary glibc C: two real threads under a real mutex (so the dynamic floor's scheduler conditions
 * hold on the clean run, exactly as the 4d and munmap provers), then a loop of LARGE malloc/memset/free on
 * the main thread's arena. Setting the mmap threshold ABOVE the buffer size and a small trim threshold
 * (mallopt, the standard documented knobs) is how a program that manages large transient heap buffers keeps
 * them on the main heap and hands the memory back when it frees them: the malloc grows the break (brk up),
 * the free merges the buffer into the heap top and glibc's trim lowers the break (brk down, a negative
 * sbrk). The body serves both acts at serve_brk. With the reclaim, the shrink frees the frames and the next
 * grow maps fresh ones over absent pages, so the pool holds; with the plant, every round orphans a whole
 * buffer's frames and the pool drains, the break cannot grow, glibc's mmap fallback cannot be backed either,
 * and malloc returns NULL — the program reports its own OOM by a real mechanism, never a body-side flag.
 *
 * THE PROGRAM CHECKS ITS OWN CHURN IS THE BREAK (so a green run cannot pass by some other path). Each round
 * it reads the break (sbrk(0), a real brk query) before the malloc, after it, and after the free, and counts
 * a round only when the break GREW by at least half the buffer and then SHRANK by at least half again. If glibc
 * ever served the buffer by mmap instead (a drifted threshold, a different allocator), the counts fall short
 * and the run reports BRKCHURN-NOT-BRK rather than a green that never touched the site under test.
 *
 * Its source lives under tests/ (never src/awigos/body), so it is never a signed member; only the built binary is
 * staged (sealed by its sha256, carried by the -initrd sealed image), exactly like the 4d and munmap provers.
 */
#define _GNU_SOURCE
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <stdlib.h>
#include <malloc.h>
#include <pthread.h>

static void out(const char *s) { (void)write(1, s, strlen(s)); }

static void outdec(unsigned long u) {
    char b[24];
    int i = (int)sizeof(b);
    b[--i] = '\0';
    if (u == 0) { b[--i] = '0'; }
    while (u) { b[--i] = (char)('0' + (u % 10)); u /= 10; }
    out(&b[i]);
}

/* two real threads under a real mutex — genuine concurrency, so the dynamic floor's PASS conditions
 * (>=2 threads created and exited, preemption observed) hold on the clean run, as the 4d prover does. */
#define ITERS 2000L
static pthread_mutex_t g_mtx = PTHREAD_MUTEX_INITIALIZER;
static long g_counter;

static void *worker(void *arg) {
    (void)arg;
    for (long i = 0; i < ITERS; i++) {
        pthread_mutex_lock(&g_mtx);
        g_counter++;
        pthread_mutex_unlock(&g_mtx);
    }
    return NULL;
}

/* CHUNK is well BELOW the mmap threshold set below, so every allocation is served from the main heap by
 * growing the break, and every free (the buffer merges into the heap top, far above the trim threshold)
 * lowers the break again. ROUNDS * CHUNK far exceeds the 256 MiB pool, so with the brk-down reclaim
 * disabled the pool drains mid-run; with it, only ~one CHUNK is ever live and the run completes. */
#define CHUNK  (8u * 1024u * 1024u)      /* 8 MiB per round                                          */
#define ROUNDS 64                         /* 64 * 8 MiB = 512 MiB churned — ~2x the 256 MiB pool       */

int main(void) {
    out("BRKCHURN-START\n");

    /* genuine concurrency first (pool healthy), so the floor's scheduler PASS conditions hold. */
    pthread_t t0, t1;
    if (pthread_create(&t0, NULL, worker, NULL) != 0) { out("BRKCHURN-THREADS: FAIL\n"); return 2; }
    if (pthread_create(&t1, NULL, worker, NULL) != 0) { out("BRKCHURN-THREADS: FAIL\n"); return 2; }
    pthread_join(t0, NULL);
    pthread_join(t1, NULL);
    if (g_counter != 2 * ITERS) { out("BRKCHURN-THREADS: FAIL\n"); return 2; }
    out("BRKCHURN-THREADS: OK\n");

    /* the buffer stays on the main heap (threshold above CHUNK; setting it explicitly also disables glibc's
     * dynamic threshold growth) and a free hands the heap top back by trimming the break (small threshold,
     * no top pad) — the documented knobs, so the churn is deterministic. */
    mallopt(M_MMAP_THRESHOLD, 32 * 1024 * 1024);
    mallopt(M_TRIM_THRESHOLD, 128 * 1024);
    mallopt(M_TOP_PAD, 0);

    unsigned long churned_mib = 0, grew = 0, shrank = 0;
    for (int r = 0; r < ROUNDS; r++) {
        uintptr_t b0 = (uintptr_t)sbrk(0);
        unsigned char *p = (unsigned char *)malloc(CHUNK);
        if (!p) {
            out("BRKCHURN-OOM round="); outdec((unsigned long)r);
            out(" churned_mib="); outdec(churned_mib); out("\n");
            return 7;                         /* the pool drained — a REAL out-of-memory, not a flag */
        }
        uintptr_t b1 = (uintptr_t)sbrk(0);
        memset(p, 0xB7, CHUNK);               /* touch every page — a genuinely PRESENT+USER mapping */
        { volatile unsigned char sink = (unsigned char)(p[0] ^ p[CHUNK - 1]); (void)sink; }
        free(p);                              /* merges into the heap top -> trim -> a negative sbrk   */
        uintptr_t b2 = (uintptr_t)sbrk(0);
        /* half a buffer is the bar both ways: the first round's grow is short by whatever small top the
         * heap already held, every later round grows by the whole buffer (the previous trim left no top). */
        int up = (b1 >= b0 + CHUNK / 2);
        if (up) { grew++; }                               /* the malloc grew the break                */
        if (up && b2 + CHUNK / 2 <= b1) { shrank++; }     /* ...and the free lowered it again         */
        churned_mib += CHUNK >> 20;
    }
    if (grew != ROUNDS || shrank != ROUNDS) {
        out("BRKCHURN-NOT-BRK grew="); outdec(grew); out(" shrank="); outdec(shrank); out("\n");
        return 3;                             /* the churn did not go through the break — not this site */
    }
    out("BRKCHURN-DONE churned_mib="); outdec(churned_mib);
    out(" brk_grew="); outdec(grew); out(" brk_shrank="); outdec(shrank); out("\n");
    return 0;
}
