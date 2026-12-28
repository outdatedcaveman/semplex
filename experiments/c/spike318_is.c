/* Spikes 309/310 (variant of spike300_is.c).
   Spike 318 copy (common random numbers): with PRIOR 0 it also accumulates, from the SAME draws, the estimate under the
   Laplace(0, BETA) prior (weights times exp(-l1/BETA)/(BETA(1-e^{-1/BETA}))^U), and prints three extra columns
   sum_gL sum_gL2 sum_gUgL, so ln P_L - ln P_U has a small paired error.
   Spike 315 copy: PRIOR 2 = Laplace(0, BETA) inert prior truncated to [-1,1] (density, no atom), sampled with the
   uniform adaptive proposal and reweighted by prod 2*rho(b_k) = exp(-l1/BETA) / (BETA (1 - e^{-1/BETA}))^U.  BETA = 8th argument.
   Extra argument PRIOR: 0 = uniform inert prior (Spike 300 adaptive proposal), 1 = spike-and-slab inert prior
   (each inert weight is 0 with prob 1/2, else U[-1,1]); proposal: atom with prob 0.9, slab U[-1,1]; exact weights.
   Also accumulates, over hits, the weighted count of networks whose live width equals 1 (a unit is live if it is
   non-constant over x at y = 0 and flipping it changes the output on some row at y = 0).  prints: ... sum_g sum_g2 sum_w_live1 sum_w_all
   Original header: importance-sampled estimate of P_u(f) for real-weight [2,1] threshold networks (Theorem 7).
   usage: spike309 TASK U SEED MAXN MINPASS K PRIOR   (stop when MINPASS relevant draws have passed, or N = MAXN)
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

static double draw_ss(double *b, double *l1out) {
    double l1 = 0, w = 1.0;
    for (int k = 0; k < U; k++) {
        if (unif01() < 0.9) { b[k] = 0.0; w *= 0.5 / 0.9; }
        else { b[k] = unif(-1, 1); l1 += fabs(b[k]); w *= 0.5 / 0.1; }
    }
    *l1out = l1; return w;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage\n"); return 1; }
    int task = atoi(argv[1]); U = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], 0, 10);
    double maxN = atof(argv[4]); double minpass = atof(argv[5]); int K = atoi(argv[6]); int PRIOR = argc > 7 ? atoi(argv[7]) : 0; double BETA = argc > 8 ? atof(argv[8]) : 0.5;
    double LNORM = log(BETA * (1.0 - exp(-1.0 / BETA)));
    s0 = 0x9E3779B97F4A7C15ULL ^ (seed * 0xD1B54A32D192ED03ULL); s1 = 0xBF58476D1CE4E5B9ULL + seed;
    for (int i = 0; i < 20; i++) nxt();
    double fact = 1; for (int k = 2; k <= U; k++) fact *= k;
    F2 = U >= 1 ? (pow(2.0, U) - U) / fact : 1.0;
    int f[4];
    for (int x = 0; x < 4; x++) { int x1 = x & 1, x2 = (x >> 1) & 1; f[x] = task == 0 ? 1 : task == 1 ? (x1 & x2) : (x1 ^ x2); }
    double T = 2.0 + U;
    double b1[64], b2[64];
    double N = 0, npass = 0, sw = 0, sw2 = 0, swmax = 0, swmin = 0, sg = 0, sg2 = 0, slive1 = 0, sall = 0, sgL = 0, sgL2 = 0, sgUL = 0;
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
        if (U == 0) {
            hits += K; sw += K; sw2 += K; sg += tfac; sg2 += tfac * tfac; sgL += tfac; sgL2 += tfac * tfac; sgUL += tfac * tfac;
            int live = 0;
            for (int i = 0; i < 2; i++) {
                int c0v = (i == 0 ? A1[0] : A2[0]) >= 0, nonconst = 0;
                for (int x = 1; x < 4; x++) if (((i == 0 ? A1[x] : A2[x]) >= 0) != c0v) nonconst = 1;
                if (!nonconst) continue;
                for (int x = 0; x < 4; x++) {
                    int h1 = A1[x] >= 0, h2 = A2[x] >= 0;
                    int o = v1 * h1 + v2 * h2 >= t0;
                    int o2 = i == 0 ? (v1 * (1 - h1) + v2 * h2 >= t0) : (v1 * h1 + v2 * (1 - h2) >= t0);
                    if (o != o2) { live++; break; }
                }
            }
            sall += tfac; if (live == 1) slive1 += tfac;
            continue;
        }
        double m1 = 1e9, m2 = 1e9;
        for (int x = 0; x < 4; x++) { if (fabs(A1[x]) < m1) m1 = fabs(A1[x]); if (fabs(A2[x]) < m2) m2 = fabs(A2[x]); }
        double R1[NR], R2[NR], iF1[NR], iF2[NR];
        for (int j = 0; j < NR; j++) {
            R1[j] = CJ[j] * m1; if (R1[j] > 3.0) R1[j] = 3.0; if (R1[j] < 1e-9) R1[j] = 1e-9;
            R2[j] = CJ[j] * m2; if (R2[j] > 3.0) R2[j] = 3.0; if (R2[j] < 1e-9) R2[j] = 1e-9;
            iF1[j] = exp(-logF(R1[j])); iF2[j] = exp(-logF(R2[j]));
        }
        double gsum = 0, gsumL = 0;
        for (int k = 0; k < K; k++) {
            double la, lb;
            double w = PRIOR == 1 ? draw_ss(b1, &la) * draw_ss(b2, &lb) : draw_b(b1, &la, R1, iF1) * draw_b(b2, &lb, R2, iF2);
            if (PRIOR == 2) w *= exp(-(la + lb) / BETA - 2.0 * U * LNORM);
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
                hits++; sw += w; sw2 += w * w; gsum += w; gsumL += w * exp(-(la + lb) / BETA - 2.0 * U * LNORM);
                {   /* live width at y = 0 */
                    int live = 0;
                    for (int i = 0; i < 2; i++) {
                        int li = 0;
                        /* a unit constant over x at y = 0 is never live (matches ablation-to-mean liveness) */
                        int c0v = (i == 0 ? A1[0] : A2[0]) >= 0, nonconst = 0;
                        for (int x = 1; x < 4; x++) if (((i == 0 ? A1[x] : A2[x]) >= 0) != c0v) nonconst = 1;
                        if (!nonconst) continue;
                        for (int x = 0; x < 4; x++) {
                            int h1 = A1[x] >= 0, h2 = A2[x] >= 0;
                            int o = v1 * h1 + v2 * h2 >= t0;
                            int o2 = i == 0 ? (v1 * (1 - h1) + v2 * h2 >= t0) : (v1 * h1 + v2 * (1 - h2) >= t0);
                            if (o != o2) { li = 1; break; }
                        }
                        live += li;
                    }
                    double wg = tfac * w / K;   /* contribution weight of this hit to P (before / N) */
                    sall += wg; if (live == 1) slive1 += wg;
                }
                double mx = la > lb ? la : lb, mn = la > lb ? lb : la;
                swmax += w * mx; swmin += w * mn;
            }
        }
        double g = tfac * gsum / K; sg += g; sg2 += g * g;
        double gL = tfac * gsumL / K; sgL += gL; sgL2 += gL * gL; sgUL += g * gL;
    }
    printf("%d %d %.0f %.0f %lld %.10e %.10e %.10e %.10e %.10e %.10e %.10e %.10e %.10e %.10e %.10e\n", task, U, N, npass, hits, sw, sw2, swmax, swmin, sg, sg2, slive1, sall, sgL, sgL2, sgUL);
    return 0;
}
