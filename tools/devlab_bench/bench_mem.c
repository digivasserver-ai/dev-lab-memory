/* bench_mem.c - memory hierarchy + CPU throughput benchmark for SM-S721B (Exynos 2400)
 *
 * WHY this exists: tuning zram / vm knobs needs the real cache hierarchy and the
 * real bandwidth of THIS device. Generic advice is worthless without the knee.
 *
 * CORRECTNESS RULES baked in (learned the hard way, first run produced 2567 GB/s):
 *   - every timed loop is followed by a read of its result into a volatile sink
 *     AND an asm compiler barrier; otherwise -O2 deletes the work entirely.
 *   - NO taskset pinning of the all-core test: affinity is inherited by threads,
 *     so `taskset -c 9` silently turns 10 threads into one core.
 *
 * modes:
 *   bw  <maxMiB>   sequential read / write / copy ladder
 *   lat <maxMiB>   dependent-load pointer chase ladder (true memory latency)
 *   cpu1           integer + fp throughput, single thread
 *   cpumax         integer throughput on every core (unpinned)
 *
 * build: gcc -O3 -mcpu=native -o bench_mem bench_mem.c -lpthread
 */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <unistd.h>
#include <pthread.h>
#include <sys/mman.h>

static volatile uint64_t g_sink = 0;

#define BARRIER() __asm__ __volatile__("" ::: "memory")

static double now_s(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}

/* ---------------- bandwidth ---------------- */
static double bw_read(const char *buf, size_t n, int reps) {
    const uint64_t *p = (const uint64_t *)buf;
    size_t w = n / 8;
    uint64_t s0 = 0, s1 = 0, s2 = 0, s3 = 0;
    BARRIER();
    double t0 = now_s();
    for (int r = 0; r < reps; r++) {
        for (size_t i = 0; i + 3 < w; i += 4) {
            s0 += p[i]; s1 += p[i + 1]; s2 += p[i + 2]; s3 += p[i + 3];
        }
    }
    double t = now_s() - t0;
    BARRIER();
    g_sink += s0 + s1 + s2 + s3;
    return (double)n * reps / t / 1e9;
}

static double bw_write(char *buf, size_t n, int reps) {
    BARRIER();
    double t0 = now_s();
    for (int r = 0; r < reps; r++) {
        memset(buf, r & 0xff, n);
        BARRIER();
    }
    double t = now_s() - t0;
    g_sink += (unsigned char)buf[0] + (unsigned char)buf[n - 1];
    return (double)n * reps / t / 1e9;
}

static double bw_copy(char *dst, const char *src, size_t n, int reps) {
    BARRIER();
    double t0 = now_s();
    for (int r = 0; r < reps; r++) {
        memcpy(dst, src, n);
        BARRIER();
    }
    double t = now_s() - t0;
    g_sink += (unsigned char)dst[0] + (unsigned char)dst[n - 1];
    return (double)n * reps / t / 1e9;
}

/* ---------------- latency ---------------- */
static uint64_t xs64(uint64_t *s) {
    uint64_t x = *s;
    x ^= x << 13; x ^= x >> 7; x ^= x << 17;
    *s = x;
    return x;
}

static double latency_ns(size_t n, int reps) {
    size_t words = n / sizeof(size_t);
    if (words < 1024) words = 1024;
    size_t *a = NULL;
    uint32_t *perm = NULL;
    if (posix_memalign((void **)&a, 64, words * sizeof(size_t))) return -1;
    perm = malloc(words * sizeof(uint32_t));
    if (!perm) { free(a); return -1; }

    /* TRUE random cycle. A small coprime step (the first version used 3) makes a
       stride-3 linear walk, which the hardware prefetcher hides - that reported
       5 ns for DRAM. Fisher-Yates gives a real permutation: no prefetch, no TLB
       locality, so this measures actual miss latency. */
    for (size_t i = 0; i < words; i++) perm[i] = (uint32_t)i;
    uint64_t seed = 0x9E3779B97F4A7C15ULL ^ (uint64_t)words;
    for (size_t i = words - 1; i > 0; i--) {
        size_t j = (size_t)(xs64(&seed) % (uint64_t)(i + 1));
        uint32_t t = perm[i]; perm[i] = perm[j]; perm[j] = t;
    }
    for (size_t i = 0; i < words; i++)
        a[perm[i]] = perm[(i + 1) % words];

    size_t idx = 0;
    for (int i = 0; i < 1000; i++) idx = a[idx];   /* warm */
    BARRIER();
    double t0 = now_s();
    for (int r = 0; r < reps; r++) {
        idx = a[idx]; idx = a[idx]; idx = a[idx]; idx = a[idx];
        idx = a[idx]; idx = a[idx]; idx = a[idx]; idx = a[idx];
        idx = a[idx]; idx = a[idx]; idx = a[idx]; idx = a[idx];
        idx = a[idx]; idx = a[idx]; idx = a[idx]; idx = a[idx];
    }
    double t = now_s() - t0;
    BARRIER();
    g_sink += idx;                                  /* keeps the chain alive */
    free(a); free(perm);
    return t * 1e9 / ((double)reps * 16.0);
}

/* ---------------- cpu ---------------- */
static double cpu_int_mops(void) {
    uint64_t x = 1;
    BARRIER();
    double t0 = now_s();
    for (uint64_t i = 0; i < 400000000ULL; i++) x = x * 6364136223846793005ULL + 1ULL;
    double t = now_s() - t0;
    BARRIER();
    g_sink += x;
    return 400e6 / t / 1e6;
}

static double cpu_fp_mflops(void) {
    double a = 1.0000001, b = 0.9999999, c = 0.0000001;
    BARRIER();
    double t0 = now_s();
    for (uint64_t i = 0; i < 200000000ULL; i++) { a = a * b + c; __asm__ __volatile__("" : "+w"(a)); }
    double t = now_s() - t0;
    BARRIER();
    g_sink += (uint64_t)a;
    return 200e6 * 2.0 / t / 1e6;
}

static void *thread_int(void *arg) {
    (void)arg;
    double *out = malloc(sizeof(double));
    *out = cpu_int_mops();
    return out;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s bw|lat <MiB> | anon <MiB> | cpu1 | cpumax\n", argv[0]); return 2; }
    const char *mode = argv[1];

    if (!strcmp(mode, "bw") || !strcmp(mode, "lat")) {
        size_t maxsz = ((size_t)atoi(argc > 2 ? argv[2] : "256")) << 20;
        char *a = NULL, *b = NULL;
        if (posix_memalign((void **)&a, 64, maxsz) || posix_memalign((void **)&b, 64, maxsz)) {
            fprintf(stderr, "alloc failed\n"); return 1;
        }
        memset(a, 1, maxsz); memset(b, 2, maxsz);

        for (size_t sz = 4UL << 10; sz <= maxsz; sz <<= 2) {
            if (!strcmp(mode, "bw")) {
                long reps = (long)((512UL << 20) / sz);
                if (reps < 3) reps = 3;
                if (reps > 100000) reps = 100000;
                double r = bw_read(a, sz, (int)reps);
                double w = bw_write(b, sz, (int)reps);
                double c = bw_copy(b, a, sz, (int)reps);
                printf("{\"bench\":\"bw\",\"bytes\":%zu,\"read_gbs\":%.2f,"
                       "\"write_gbs\":%.2f,\"copy_gbs\":%.2f}\n", sz, r, w, c);
            } else {
                int reps = 200000;
                if (sz >= (4UL << 20)) reps = 20000;
                if (sz >= (64UL << 20)) reps = 4000;
                printf("{\"bench\":\"lat\",\"bytes\":%zu,\"ns\":%.2f}\n", sz, latency_ns(sz, reps));
            }
            fflush(stdout);
        }
        free(a); free(b);
        return 0;
    }

    /* ---------------- anon / swap pressure ----------------
     * WHY: with zram capped, the question is what an extra MiB of anonymous
     * memory COSTS once RAM is full. Dirtying N MiB measures exactly that:
     * up to MemAvailable it is plain page allocation, past it every new page
     * forces a zram compress + a likely eviction. This is the number that
     * decides whether the cap is right.
     *
     * SAFETY: refuses unless MiB <= MemAvailable - 1536. The lab runs 17
     * supervised services; an OOM kill here would restart the whole stack and
     * the measurement would be worthless anyway (killed probe = INCONCLUSIVE).
     */
    if (!strcmp(mode, "anon")) {
        long want = argc > 2 ? atol(argv[2]) : 256;
        long avail = -1;
        FILE *mf = fopen("/proc/meminfo", "r");
        if (mf) {
            char line[256];
            while (fgets(line, sizeof line, mf)) {
                if (!strncmp(line, "MemAvailable:", 13)) { avail = atol(line + 13) / 1024; break; }
            }
            fclose(mf);
        }
        if (avail < 0) { fprintf(stderr, "cannot read MemAvailable\n"); return 1; }
        const long FLOOR = 1536;
        if (want > avail - FLOOR) {
            printf("{\"bench\":\"anon\",\"mib\":%ld,\"skipped\":true,"
                   "\"memavailable_mib\":%ld,\"reason\":\"would risk OOM\"}\n", want, avail);
            return 3;
        }
        size_t n = (size_t)want << 20;
        char *p = mmap(NULL, n, PROT_READ | PROT_WRITE,
                       MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (p == MAP_FAILED) { fprintf(stderr, "mmap failed\n"); return 1; }
        BARRIER();
        double t0 = now_s();
        for (size_t i = 0; i < n; i += 4096) p[i] = (char)(i >> 12);
        double t = now_s() - t0;
        BARRIER();
        g_sink += (unsigned char)p[0] + (unsigned char)p[n - 4096];
        munmap(p, n);
        printf("{\"bench\":\"anon\",\"mib\":%ld,\"sec\":%.3f,"
               "\"dirty_gbs\":%.3f,\"ns_per_page\":%.1f,"
               "\"memavailable_before_mib\":%ld}\n",
               want, t, (double)n / t / 1e9,
               t * 1e9 / ((double)n / 4096.0), avail);
        return 0;
    }

    if (!strcmp(mode, "cpu1")) {
        printf("{\"bench\":\"cpu\",\"threads\":1,\"int_mops\":%.1f,\"fp_mflops\":%.1f}\n",
               cpu_int_mops(), cpu_fp_mflops());
        return 0;
    }

    if (!strcmp(mode, "cpumax")) {
        long nc = sysconf(_SC_NPROCESSORS_ONLN);
        pthread_t *th = calloc((size_t)nc, sizeof(pthread_t));
        BARRIER();
        double t0 = now_s();
        for (long i = 0; i < nc; i++) pthread_create(&th[i], NULL, thread_int, NULL);
        for (long i = 0; i < nc; i++) { void *r; pthread_join(th[i], &r); free(r); }
        double t = now_s() - t0;
        printf("{\"bench\":\"cpu\",\"threads\":%ld,\"wall_s\":%.2f,\"int_mops_total\":%.1f}\n",
               nc, t, nc * 400e6 / t / 1e6);
        free(th);
        return 0;
    }

    fprintf(stderr, "unknown mode %s\n", mode);
    return 2;
}
