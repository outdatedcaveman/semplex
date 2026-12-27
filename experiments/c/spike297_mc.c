/* Spike 297: Monte Carlo estimate of P_u(f) for real-weight [2,1] threshold networks (Theorem 7).
   usage: spike297_mc TASK U SEED MAXN MAXHITS K
   TASK 0 = constant 1, 1 = x1 AND x2, 2 = x1 XOR x2.  m = 2.
   Relevant parameters (a_i, t_i, v, t0) are drawn first and checked on the y = 0 rows; each passing
   draw gets K independent inert-weight draws (b_1, b_2), checked on all rows with early exit.
   P_u estimate = (sum over relevant draws of hits/K) / N.
   prints: task u N npass hits_raw weighted_hits sum_min_l1 sum_max_l1 sum_min_l1_sq sum_max_l1_sq */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

static uint64_t s0, s1;
static inline uint64_t nxt(void) {
    uint64_t x = s0, y = s1; s0 = y; x ^= x << 23; s1 = x ^ y ^ (x >> 17) ^ (y >> 26); return s1 + y;
}
static inline double unif(double lo, double hi) { return lo + (hi - lo) * ((nxt() >> 11) * 0x1.0p-53); }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    int task = atoi(argv[1]), u = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], 0, 10);
    double maxN = atof(argv[4]); long long maxhits = atoll(argv[5]); int K = atoi(argv[6]);
    s0 = 0x9E3779B97F4A7C15ULL ^ (seed * 0xD1B54A32D192ED03ULL); s1 = 0xBF58476D1CE4E5B9ULL + seed;
    for (int i = 0; i < 20; i++) nxt();
    int f[4];
    for (int x = 0; x < 4; x++) {
        int x1 = x & 1, x2 = (x >> 1) & 1;
        f[x] = task == 0 ? 1 : task == 1 ? (x1 & x2) : (x1 ^ x2);
    }
    int ny = 1 << u;
    double T = 2.0 + u;
    double B1[64], B2[64], b1[8], b2[8];
    double N = 0, npass = 0, whits = 0, smin = 0, smax = 0, smin2 = 0, smax2 = 0;
    long long hits = 0;
    while (N < maxN && hits < maxhits) {
        N += 1;
        double a11 = unif(-1, 1), a12 = unif(-1, 1), a21 = unif(-1, 1), a22 = unif(-1, 1);
        double t1 = unif(-T, T), t2 = unif(-T, T);
        double v1 = unif(-1, 1), v2 = unif(-1, 1), t0 = unif(-2, 2);
        double A1[4], A2[4];
        int ok = 1;
        for (int x = 0; x < 4 && ok; x++) {
            A1[x] = a11 * (x & 1) + a12 * ((x >> 1) & 1) - t1;
            A2[x] = a21 * (x & 1) + a22 * ((x >> 1) & 1) - t2;
            int h1 = A1[x] >= 0, h2 = A2[x] >= 0;
            int o = v1 * h1 + v2 * h2 >= t0;
            if (o != f[x]) ok = 0;
        }
        if (!ok) continue;
        npass += 1;
        int kh = 0;
        for (int k = 0; k < K; k++) {
            double l1a = 0, l1b = 0;
            for (int j = 0; j < u; j++) {
                b1[j] = unif(-1, 1); b2[j] = unif(-1, 1);
                l1a += fabs(b1[j]); l1b += fabs(b2[j]);
            }
            B1[0] = 0; B2[0] = 0;
            for (int y = 1; y < ny; y++) {
                int low = __builtin_ctz(y);
                B1[y] = B1[y & (y - 1)] + b1[low];
                B2[y] = B2[y & (y - 1)] + b2[low];
            }
            int good = 1;
            for (int y = 1; y < ny && good; y++)
                for (int x = 0; x < 4; x++) {
                    int h1 = A1[x] + B1[y] >= 0, h2 = A2[x] + B2[y] >= 0;
                    int o = v1 * h1 + v2 * h2 >= t0;
                    if (o != f[x]) { good = 0; break; }
                }
            if (good) {
                kh++; hits++;
                double mn = l1a < l1b ? l1a : l1b, mx = l1a < l1b ? l1b : l1a;
                smin += mn; smax += mx; smin2 += mn * mn; smax2 += mx * mx;
            }
        }
        whits += (double)kh / K;
    }
    printf("%d %d %.0f %.0f %lld %.6f %.6f %.6f %.6f %.6f\n", task, u, N, npass, hits, whits, smin, smax, smin2, smax2);
    return 0;
}
