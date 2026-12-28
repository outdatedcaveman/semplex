/* Spike 316: exact count of [2,1] threshold networks computing given non-threshold functions f of m inputs,
   over u inert inputs (n = m + u <= 7).  Same family as spike291_thresh.c: hidden weights in [-W,W],
   thresholds in [-nW, nW+1], output v in {-1,0,1}^2, t0 in [-2,3].  For f that is not a threshold function,
   only output gates that are an AND or OR of literals of BOTH units can compute f (a gate reading one unit
   or none would make f a threshold function on the slice y = 0), so only those 8 gates are counted.
   usage: spike316_pair m u W f1 [f2 ...]   -> lines "m u f count" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
typedef unsigned __int128 u128;
typedef struct { u128 w; u64 c; } Tab;
static Tab *tabs; static int D = 0, cap = 0; static int *ht; static int hsz;
static void add(u128 w) {
  u64 lo = (u64)w, hi = (u64)(w >> 64);
  u64 h = (lo * 0x9E3779B97F4A7C15ULL) ^ (hi * 0xC2B2AE3D27D4EB4FULL); int i = (int)(h >> 38) & (hsz - 1);
  while (ht[i] >= 0) { if (tabs[ht[i]].w == w) { tabs[ht[i]].c++; return; } i = (i + 1) & (hsz - 1); }
  if (D == cap) { cap = cap ? cap * 2 : 4096; tabs = realloc(tabs, sizeof(Tab) * cap); }
  tabs[D].w = w; tabs[D].c = 1; ht[i] = D++;
}
int main(int argc, char **argv) {
  int m = atoi(argv[1]), u = atoi(argv[2]), Wt = atoi(argv[3]), n = m + u, R = 1 << n, B = 2 * Wt + 1, M = 1 << m;
  hsz = 1 << 25; ht = malloc(sizeof(int) * hsz); memset(ht, -1, sizeof(int) * hsz);
  u128 full = (R == 128) ? ~(u128)0 : (((u128)1 << R) - 1);
  long nparam = 1; for (int i = 0; i < n; i++) nparam *= B;
  for (long p = 0; p < nparam; p++) {
    int wt[8]; long q = p; for (int i = 0; i < n; i++) { wt[i] = (int)(q % B) - Wt; q /= B; }
    int sums[128]; for (int r = 0; r < R; r++) { int s = 0; for (int i = 0; i < n; i++) if ((r >> i) & 1) s += wt[i]; sums[r] = s; }
    for (int t = -n * Wt; t <= n * Wt + 1; t++) { u128 w = 0; for (int r = 0; r < R; r++) if (sums[r] >= t) w |= (u128)1 << r; add(w); }
  }
  u64 gm[16] = {0};
  for (int v1 = -1; v1 <= 1; v1++) for (int v2 = -1; v2 <= 1; v2++) for (int t0 = -2; t0 <= 3; t0++) {
    int g = 0; for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) if (v1 * a + v2 * b >= t0) g |= 1 << (a | (b << 1));
    gm[g]++;
  }
  u128 *LA = malloc(sizeof(u128) * D), *LB = malloc(sizeof(u128) * D); u64 *CA = malloc(8 * D), *CB = malloc(8 * D);
  for (int k = 4; k < argc; k++) {
    int f = atoi(argv[k]);
    u128 E = 0; for (int r = 0; r < R; r++) if ((f >> (r & (M - 1))) & 1) E |= (u128)1 << r;
    u128 total = 0;
    for (int type = 0; type < 2; type++) for (int na = 0; na < 2; na++) for (int nb = 0; nb < 2; nb++) {
      int g = 0;
      for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) {
        int la = a ^ na, lb = b ^ nb, v = type == 0 ? (la & lb) : (la | lb);
        if (v) g |= 1 << (a | (b << 1));
      }
      if (!gm[g]) continue;
      u128 T = type == 0 ? E : (~E & full);
      int ca = type == 0 ? na : !na, cb = type == 0 ? nb : !nb;
      int nA = 0, nB = 0;
      for (int i = 0; i < D; i++) {
        u128 l = ca ? (~tabs[i].w & full) : tabs[i].w;
        if ((l & T) == T) { LA[nA] = l & ~T & full; CA[nA++] = tabs[i].c; }
        u128 kk = cb ? (~tabs[i].w & full) : tabs[i].w;
        if ((kk & T) == T) { LB[nB] = kk & ~T & full; CB[nB++] = tabs[i].c; }
      }
      u128 s = 0;
      for (int i = 0; i < nA; i++) { u128 a = LA[i]; u128 si = 0;
        for (int j = 0; j < nB; j++) if (!(a & LB[j])) si += CB[j];
        s += si * CA[i]; }
      total += s * gm[g];
    }
    char buf[64]; int kq = 63; buf[kq] = 0; u128 x = total; do { buf[--kq] = '0' + (int)(x % 10); x /= 10; } while (x);
    printf("%d %d %d %s\n", m, u, f, buf + kq); fflush(stdout);
  }
  fprintf(stderr, "distinct tables %d\n", D);
  return 0;
}
