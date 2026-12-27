/* Spike 301: importance sampling + Russian roulette on relevant draws (follows Spike 300).
   Spike 300's estimator, plus: each passing relevant draw is processed with probability
   pi = min(1, (m1*m2/Q)^u) and weighted 1/pi, Q = 99th percentile of m1*m2 over a pilot of passing draws.
   Original header: importance-sampled estimate of P_u(f) for real-weight [2,1] threshold networks (Theorem 7).
   usage: spike300_is TASK U SEED MAXN MINPASS K   (stop when MINPASS relevant draws have passed, or N = MAXN)
   TASK 0 = constant 1, 1 = x1 AND x2, 2 = x1 XOR x2; m = 2.  Prior as in Spike 297.
   Inert weights of each neuron: adaptive mixture 0.2 Uniform(cube) + 0.2 each Uniform({|b|_1 <= c m} ∩ cube),\n   c = 0.7, 1, 1.4, 2, m = the neuron's margin min_x |a.x - t| (radius capped at 3);
   weight p/q per neuron, p = uniform on the cube.  Unbiased.
   prints: task u N npass hits sum_w sum_w2 sum_w_maxl1 sum_w_minl1 sum_g sum_g2
   (g = per-relevant-draw estimate (1/K) sum_k w 1[valid]; P = sum_g / N; SE from sum_g2) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

static uint64_t s0, s1;
static inline uint64_t nxt(void) {
    uint64_t x = s0, y = s1; s0 = y; x ^= x << 23; s1 = x ^ y ^ (x >> 17) ^ (y >> 26); return s1 + y;
}
static inline double unif01(void) { return ((nxt() >> 11) + 0.5) * 0x1.0p-53; }
static inline double unif(double lo, double hi) { return lo + (hi - lo) * unif01(); }

static int U; static double F2;  /* F_u(2) = (2^u - u)/u! */
/* adaptive mixture per neuron (given its margin m = min_x |a.x - t|):
   component 0 = uniform cube (prob PI0); components j = uniform on {|b|_1 <= R_j} ∩ cube, R_j = C_j * m (capped). */
#define NR 4
static const double CJ[NR] = {0.7, 1.0, 1.4, 2.0};
static const double PI0 = 0.2, PIB = 0.2;

/* log of F_u(R) = vol{x in [0,1]^u : sum x <= R} (Irwin-Hall CDF) */
static double logF(double R) {
    if (R >= U) return 0.0;
    if (R <= 1.0) return U * log(R) - lgamma(U + 1.0);
    double sum = 0, binom = 1;
    for (int k = 0; k <= (int)floor(R); k++) {
        if (k > 0) binom *= (double)(U - k + 1) / k;
        sum += ((k & 1) ? -1.0 : 1.0) * binom * pow(R - k, U);
    }
    return log(sum) - lgamma(U + 1.0);
}

static double draw_b(double *b, double *l1out, const double *Rj, const double *invF) {
    double l1 = 0, uu = unif01();
    if (uu < PI0) {
        for (int k = 0; k < U; k++) { b[k] = unif(-1, 1); l1 += fabs(b[k]); }
    } else {
        int j = (int)((uu - PI0) / PIB); if (j >= NR) j = NR - 1;
        double R = Rj[j], e[64];
        for (;;) {
            double S = 0; int ok = 1;
            for (int k = 0; k <= U; k++) { e[k] = -log(unif01()); S += e[k]; }
            l1 = 0;
            for (int k = 0; k < U; k++) { double x = R * e[k] / S; if (x > 1.0) { ok = 0; break; } b[k] = x; l1 += x; }
            if (ok) break;
        }
        for (int k = 0; k < U; k++) if (nxt() & 1) b[k] = -b[k];
    }
    *l1out = l1;
    double ratio = PI0;  /* q(b)/p(b) */
    for (int j = 0; j < NR; j++) if (l1 <= Rj[j]) ratio += PIB * invF[j];
    return 1.0 / ratio;
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    int task = atoi(argv[1]); U = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], 0, 10);
    double maxN = atof(argv[4]); double minpass = atof(argv[5]); int K = atoi(argv[6]);
    s0 = 0x9E3779B97F4A7C15ULL ^ (seed * 0xD1B54A32D192ED03ULL); s1 = 0xBF58476D1CE4E5B9ULL + seed;
    for (int i = 0; i < 20; i++) nxt();
    double fact = 1; for (int k = 2; k <= U; k++) fact *= k;
    F2 = U >= 1 ? (pow(2.0, U) - U) / fact : 1.0;
    int f[4];
    for (int x = 0; x < 4; x++) { int x1 = x & 1, x2 = (x >> 1) & 1; f[x] = task == 0 ? 1 : task == 1 ? (x1 & x2) : (x1 ^ x2); }
    double T = 2.0 + U;
    double b1[64], b2[64];
    /* pilot: margins of passing relevant draws, to set Q */
    double Q = 1.0;
    if (U > 0) {
        int np = 0, NP = 20000; double *mm = malloc(sizeof(double) * NP);
        while (np < NP) {
            double a11 = unif(-1, 1), a12 = unif(-1, 1), a21 = unif(-1, 1), a22 = unif(-1, 1), t1, t2;
            if (task == 2) { t1 = unif(-2, 2); t2 = unif(-2, 2); } else { t1 = unif(-T, T); t2 = unif(-T, T); }
            double v1 = unif(-1, 1), v2 = unif(-1, 1), t0 = unif(-2, 2), m1 = 1e9, m2 = 1e9; int ok = 1;
            for (int x = 0; x < 4 && ok; x++) {
                double A1 = a11 * (x & 1) + a12 * ((x >> 1) & 1) - t1, A2 = a21 * (x & 1) + a22 * ((x >> 1) & 1) - t2;
                if (v1 * (A1 >= 0) + v2 * (A2 >= 0) >= t0 != f[x]) ok = 0;
                if (fabs(A1) < m1) m1 = fabs(A1); if (fabs(A2) < m2) m2 = fabs(A2);
            }
            if (ok) mm[np++] = m1 * m2;
        }
        for (int i = 1; i < NP; i++) { double v = mm[i]; int j = i - 1; while (j >= 0 && mm[j] > v) { mm[j + 1] = mm[j]; j--; } mm[j + 1] = v; }
        Q = mm[(int)(0.99 * NP)]; if (Q <= 0) Q = 1e-12;
        free(mm);
    }
    double nproc = 0;
    double N = 0, npass = 0, sw = 0, sw2 = 0, swmax = 0, swmin = 0, sg = 0, sg2 = 0;
    long long hits = 0;
    unsigned long ny = 1UL << U;
    while (N < maxN && npass < minpass) {
        N += 1;
        double a11 = unif(-1, 1), a12 = unif(-1, 1), a21 = unif(-1, 1), a22 = unif(-1, 1);
        /* XOR: a network passing the y = 0 check has both neurons non-constant at y = 0, so t_i in (-2, 2];
           draw t_i there and reweight by (4 / 2T)^2 (exact).  Other tasks: full prior range. */
        double t1, t2, tfac = 1.0;
        if (task == 2) { t1 = unif(-2, 2); t2 = unif(-2, 2); tfac = (4.0 / (2.0 * T)) * (4.0 / (2.0 * T)); }
        else { t1 = unif(-T, T); t2 = unif(-T, T); }
        double v1 = unif(-1, 1), v2 = unif(-1, 1), t0 = unif(-2, 2);
        double A1[4], A2[4]; int ok = 1;
        for (int x = 0; x < 4 && ok; x++) {
            A1[x] = a11 * (x & 1) + a12 * ((x >> 1) & 1) - t1;
            A2[x] = a21 * (x & 1) + a22 * ((x >> 1) & 1) - t2;
            int o = v1 * (A1[x] >= 0) + v2 * (A2[x] >= 0) >= t0;
            if (o != f[x]) ok = 0;
        }
        if (!ok) continue;
        npass += 1;
        if (U == 0) { hits += K; sw += K; sw2 += K; sg += tfac; sg2 += tfac * tfac; continue; }
        double m1 = 1e9, m2 = 1e9;
        for (int x = 0; x < 4; x++) { if (fabs(A1[x]) < m1) m1 = fabs(A1[x]); if (fabs(A2[x]) < m2) m2 = fabs(A2[x]); }
        double pi = pow(m1 * m2 / Q, U); if (pi > 1.0) pi = 1.0;
        if (unif01() >= pi) continue;  /* roulette: unprocessed draws contribute 0 */
        nproc += 1;
        double R1[NR], R2[NR], iF1[NR], iF2[NR];
        for (int j = 0; j < NR; j++) {
            R1[j] = CJ[j] * m1; if (R1[j] > 3.0) R1[j] = 3.0; if (R1[j] < 1e-9) R1[j] = 1e-9;
            R2[j] = CJ[j] * m2; if (R2[j] > 3.0) R2[j] = 3.0; if (R2[j] < 1e-9) R2[j] = 1e-9;
            iF1[j] = exp(-logF(R1[j])); iF2[j] = exp(-logF(R2[j]));
        }
        double gsum = 0;
        for (int k = 0; k < K; k++) {
            double la, lb;
            double w = draw_b(b1, &la, R1, iF1) * draw_b(b2, &lb, R2, iF2);
            /* pre-check the four extreme inert patterns */
            double ext[4][2]; double p1 = 0, n1 = 0, p2 = 0, n2 = 0, q12 = 0, q21 = 0, r12 = 0, r21 = 0;
            for (int j = 0; j < U; j++) {
                if (b1[j] > 0) { p1 += b1[j]; q12 += b2[j]; } else { n1 += b1[j]; r12 += b2[j]; }
                if (b2[j] > 0) { p2 += b2[j]; q21 += b1[j]; } else { n2 += b2[j]; r21 += b1[j]; }
            }
            ext[0][0] = p1; ext[0][1] = q12; ext[1][0] = n1; ext[1][1] = r12;
            ext[2][0] = q21; ext[2][1] = p2; ext[3][0] = r21; ext[3][1] = n2;
            int good = 1;
            for (int e = 0; e < 4 && good; e++)
                for (int x = 0; x < 4; x++) {
                    int o = v1 * (A1[x] + ext[e][0] >= 0) + v2 * (A2[x] + ext[e][1] >= 0) >= t0;
                    if (o != f[x]) { good = 0; break; }
                }
            if (good) {
                unsigned long y = 0; double B1 = 0, B2 = 0;
                for (unsigned long g = 1; g < ny && good; g++) {
                    int bit = __builtin_ctzl(g);
                    if (y >> bit & 1UL) { B1 -= b1[bit]; B2 -= b2[bit]; } else { B1 += b1[bit]; B2 += b2[bit]; }
                    y ^= 1UL << bit;
                    for (int x = 0; x < 4; x++) {
                        int o = v1 * (A1[x] + B1 >= 0) + v2 * (A2[x] + B2 >= 0) >= t0;
                        if (o != f[x]) { good = 0; break; }
                    }
                }
            }
            if (good) {
                hits++; sw += w; sw2 += w * w; gsum += w;
                double mx = la > lb ? la : lb, mn = la > lb ? lb : la;
                swmax += w * mx; swmin += w * mn;
            }
        }
        double g = tfac * gsum / K / pi; sg += g; sg2 += g * g;
    }
    printf("%d %d %.0f %.0f %lld %.10e %.10e %.10e %.10e %.10e %.10e %.0f %.6e\n", task, U, N, npass, hits, sw, sw2, swmax, swmin, sg, sg2, nproc, Q);
    return 0;
}
