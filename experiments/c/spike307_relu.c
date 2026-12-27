/* Spike 307 (copy of spike305_relu.c with V = 2, C0 = 4):  importance-sampled P_u(f) for one-hidden-layer ReLU networks [2,1] computing f with margin 1
   (test of Theorem 8).  m = 2.  Prior: a_i in [-1,1]^2, b_i in [-1,1]^u, t_i in [-(2+u), 2+u],
   v_i in [-2,2], c0 in [-4,4] (c0 integrated out).  g(x,y) = sum_i v_i max(0, a_i.x + b_i.y - t_i) + c0.
   Computes f iff g >= 1 where f = 1 and g <= -1 where f = 0, for every y.
   usage: spike305_relu TASK U SEED MAXN MINPASS K      TASK 0 = const 1, 1 = AND, 2 = XOR
   Estimator: thresholds from the mixture 1/2 U[-T,T] + 1/2 U[-3,3] with exact weights; c0 integrated out exactly (interval of valid c0, weight length/8); relevant draws checked at y = 0; Russian roulette pi = min(1, (rho/Q)^u), rho = product over
   units not off at y = 0 of min(1, Gamma/|v_i|) (Gamma = output slack), Q = 99th pct from a pilot;
   K inert draws per processed draw from an adaptive mixture (uniform cube + l1-balls of radius c*Gamma/|v_i|),
   exact Irwin-Hall weights.  prints: task u N npass nproc hits sum_g sum_g2 Q */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>

static uint64_t s0, s1;
static inline uint64_t nxt(void) { uint64_t x = s0, y = s1; s0 = y; x ^= x << 23; s1 = x ^ y ^ (x >> 17) ^ (y >> 26); return s1 + y; }
static inline double unif01(void) { return ((nxt() >> 11) + 0.5) * 0x1.0p-53; }
static inline double unif(double lo, double hi) { return lo + (hi - lo) * unif01(); }
static int U;
#define NR 4
static const double CJ[NR] = {0.7, 1.0, 1.4, 2.0};
static const double PI0 = 0.2, PIB = 0.2;

static double logF(double R) {
    if (R >= U) return 0.0;
    if (R <= 1.0) return U * log(R) - lgamma(U + 1.0);
    double sum = 0, binom = 1;
    for (int k = 0; k <= (int)floor(R); k++) { if (k > 0) binom *= (double)(U - k + 1) / k; sum += ((k & 1) ? -1.0 : 1.0) * binom * pow(R - k, U); }
    return log(sum) - lgamma(U + 1.0);
}
static double draw_b(double *b, const double *Rj, const double *invF) {
    double l1 = 0, uu = unif01();
    if (uu < PI0) { for (int k = 0; k < U; k++) { b[k] = unif(-1, 1); l1 += fabs(b[k]); } }
    else {
        int j = (int)((uu - PI0) / PIB); if (j >= NR) j = NR - 1;
        double R = Rj[j], e[64];
        for (;;) { double S = 0; int ok = 1; for (int k = 0; k <= U; k++) { e[k] = -log(unif01()); S += e[k]; }
            l1 = 0; for (int k = 0; k < U; k++) { double x = R * e[k] / S; if (x > 1.0) { ok = 0; break; } b[k] = x; l1 += x; }
            if (ok) break; }
        for (int k = 0; k < U; k++) if (nxt() & 1) b[k] = -b[k];
    }
    double ratio = PI0; for (int j = 0; j < NR; j++) if (l1 <= Rj[j]) ratio += PIB * invF[j];
    return 1.0 / ratio;
}
static int f4[4];
static inline int okrow(double g, int fx) { return fx ? g >= 1.0 : g <= -1.0; }

typedef struct { double a[2][2], t[2], v[2], c0, A[2][4], G, rho, wc; int pass; } Rel;
static void draw_rel(Rel *r, double T) {
    /* c0 is integrated out: for fixed (a, t, v) the valid c0 form an interval [lo, hi] within [-4, 4];
       weight wc = (hi - lo)/8 and c0 ~ Uniform(lo, hi).  Unbiased. */
    double wt = 1.0;
    for (int i = 0; i < 2; i++) {
        r->a[i][0] = unif(-1, 1); r->a[i][1] = unif(-1, 1); r->v[i] = unif(-2, 2);
        /* threshold proposal: 1/2 U[-T,T] + 1/2 U[-3,3] (exact weight p/q; unbiased) */
        if (T > 3.0 && (nxt() & 1)) r->t[i] = unif(-3, 3); else r->t[i] = unif(-T, T);
        if (T > 3.0) { double q = 0.5 / (2 * T) + (fabs(r->t[i]) <= 3.0 ? 0.5 / 6.0 : 0.0); wt *= (1.0 / (2 * T)) / q; }
    }
    double h[4], lo = -4.0, hi = 4.0;
    for (int x = 0; x < 4; x++) {
        h[x] = 0;
        for (int i = 0; i < 2; i++) { r->A[i][x] = r->a[i][0] * (x & 1) + r->a[i][1] * ((x >> 1) & 1) - r->t[i]; h[x] += r->v[i] * fmax(0, r->A[i][x]); }
        if (f4[x]) { if (1.0 - h[x] > lo) lo = 1.0 - h[x]; } else { if (-1.0 - h[x] < hi) hi = -1.0 - h[x]; }
    }
    if (lo >= hi) { r->pass = 0; return; }
    r->pass = 1; r->wc = wt * (hi - lo) / 8.0; r->c0 = unif(lo, hi);
    r->G = 1e9;
    for (int x = 0; x < 4; x++) { double g = h[x] + r->c0, sl = f4[x] ? g - 1.0 : -1.0 - g; if (sl < r->G) r->G = sl; }
    r->rho = 1.0;
    for (int i = 0; i < 2; i++) {
        int off = 1; for (int x = 0; x < 4; x++) if (r->A[i][x] > 0) off = 0;
        if (!off) { double ri = r->G / fmax(fabs(r->v[i]), 1e-12); r->rho *= (ri < 1 ? ri : 1); }
    }
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    int task = atoi(argv[1]); U = atoi(argv[2]); uint64_t seed = strtoull(argv[3], 0, 10);
    double maxN = atof(argv[4]), minpass = atof(argv[5]); int K = atoi(argv[6]);
    s0 = 0x9E3779B97F4A7C15ULL ^ (seed * 0xD1B54A32D192ED03ULL); s1 = 0xBF58476D1CE4E5B9ULL + seed;
    for (int i = 0; i < 20; i++) nxt();
    for (int x = 0; x < 4; x++) { int x1 = x & 1, x2 = (x >> 1) & 1; f4[x] = task == 0 ? 1 : task == 1 ? (x1 & x2) : (x1 ^ x2); }
    double T = 2.0 + U;
    double Q = 1.0;
    if (U > 0) {
        int np = 0, NP = 2000; double *mm = malloc(sizeof(double) * NP); Rel r;
        while (np < NP) { draw_rel(&r, T); if (r.pass) mm[np++] = r.rho; }
        for (int i = 1; i < NP; i++) { double v = mm[i]; int j = i - 1; while (j >= 0 && mm[j] > v) { mm[j + 1] = mm[j]; j--; } mm[j + 1] = v; }
        Q = mm[(int)(0.99 * NP)]; if (Q <= 0) Q = 1e-12; free(mm);
    }
    double N = 0, npass = 0, nproc = 0, sg = 0, sg2 = 0; long long hits = 0;
    double b[2][64]; unsigned long ny = 1UL << U;
    while (N < maxN && npass < minpass) {
        N += 1; Rel r; draw_rel(&r, T);
        if (!r.pass) continue;
        npass += 1;
        if (U == 0) { sg += r.wc; sg2 += r.wc * r.wc; hits++; continue; }
        double pi = pow(r.rho / Q, U); if (pi > 1.0) pi = 1.0;
        if (unif01() >= pi) continue;
        nproc += 1;
        double Rj[2][NR], iF[2][NR];
        for (int i = 0; i < 2; i++) for (int j = 0; j < NR; j++) {
            double R = CJ[j] * r.G / fmax(fabs(r.v[i]), 1e-12); if (R > 3.0) R = 3.0; if (R < 1e-9) R = 1e-9;
            Rj[i][j] = R; iF[i][j] = exp(-logF(R)); }
        double gsum = 0;
        for (int k = 0; k < K; k++) {
            double w = draw_b(b[0], Rj[0], iF[0]) * draw_b(b[1], Rj[1], iF[1]);
            int good = 1; unsigned long y = 0; double B0 = 0, B1 = 0;
            for (unsigned long gc = 1; gc < ny && good; gc++) {
                int bit = __builtin_ctzl(gc);
                if (y >> bit & 1UL) { B0 -= b[0][bit]; B1 -= b[1][bit]; } else { B0 += b[0][bit]; B1 += b[1][bit]; }
                y ^= 1UL << bit;
                for (int x = 0; x < 4; x++) {
                    double g = r.c0 + r.v[0] * fmax(0, r.A[0][x] + B0) + r.v[1] * fmax(0, r.A[1][x] + B1);
                    if (!okrow(g, f4[x])) { good = 0; break; }
                }
            }
            if (good) { hits++; gsum += w; }
        }
        double g = r.wc * gsum / K / pi; sg += g; sg2 += g * g;
    }
    printf("%d %d %.0f %.0f %.0f %lld %.10e %.10e %.6e\n", task, U, N, npass, nproc, hits, sg, sg2, Q);
    return 0;
}
