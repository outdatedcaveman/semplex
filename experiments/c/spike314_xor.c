/* Spike 314: fast exact count of [2,1] threshold networks computing x1 XOR x2 (m = 2) over u inert inputs.
   Same network family as spike291_thresh.c (hidden weights in [-W,W], thresholds in [-nW, nW+1],
   output v in {-1,0,1}^2, t0 in [-2,3]); counts only f = XOR, using the fact that an XOR network's
   output gate must be an AND or OR of literals of the two hidden units (a gate reading one unit or none
   would make XOR a single threshold function, which it is not).
   usage: spike314_xor u W   -> line "2 u 6 count"      (n = 2 + u <= 6) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
typedef struct { u64 w; u64 c; } Tab;
static Tab *tabs; static int D = 0, cap = 0; static int *ht; static int hsz;
static void add(u64 w) {
  u64 h = w * 0x9E3779B97F4A7C15ULL; int i = (int)(h >> 40) & (hsz - 1);
  while (ht[i] >= 0) { if (tabs[ht[i]].w == w) { tabs[ht[i]].c++; return; } i = (i + 1) & (hsz - 1); }
  if (D == cap) { cap = cap ? cap * 2 : 4096; tabs = realloc(tabs, sizeof(Tab) * cap); }
  tabs[D].w = w; tabs[D].c = 1; ht[i] = D++;
}
int main(int argc, char **argv) {
  int u = atoi(argv[1]), Wt = atoi(argv[2]), m = 2, n = m + u, R = 1 << n, B = 2 * Wt + 1;
  hsz = 1 << 24; ht = malloc(sizeof(int) * hsz); memset(ht, -1, sizeof(int) * hsz);
  u64 full = (R == 64) ? ~0ULL : ((1ULL << R) - 1);
  long nparam = 1; for (int i = 0; i < n; i++) nparam *= B;
  for (long p = 0; p < nparam; p++) {
    int wt[8]; long q = p; for (int i = 0; i < n; i++) { wt[i] = (int)(q % B) - Wt; q /= B; }
    int sums[64]; for (int r = 0; r < R; r++) { int s = 0; for (int i = 0; i < n; i++) if ((r >> i) & 1) s += wt[i]; sums[r] = s; }
    for (int t = -n * Wt; t <= n * Wt + 1; t++) { u64 w = 0; for (int r = 0; r < R; r++) if (sums[r] >= t) w |= 1ULL << r; add(w); }
  }
  /* gate multiplicities over (v1, v2, t0); g index = a | b<<1 */
  u64 gm[16] = {0};
  for (int v1 = -1; v1 <= 1; v1++) for (int v2 = -1; v2 <= 1; v2++) for (int t0 = -2; t0 <= 3; t0++) {
    int g = 0; for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) if (v1 * a + v2 * b >= t0) g |= 1 << (a | (b << 1));
    gm[g]++;
  }
  u64 E = 0; for (int r = 0; r < R; r++) if (((r & 1) ^ ((r >> 1) & 1))) E |= 1ULL << r;   /* XOR of x1, x2 */
  unsigned __int128 total = 0;
  u64 *LA = malloc(8 * D), *LB = malloc(8 * D), *CA = malloc(8 * D), *CB = malloc(8 * D);
  /* AND-type gates: g(a,b) = la & lb, la = a^na, lb = b^nb; OR-type: g = la | lb = ~(~la & ~lb) */
  for (int type = 0; type < 2; type++) for (int na = 0; na < 2; na++) for (int nb = 0; nb < 2; nb++) {
    int g = 0;
    for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) {
      int la = a ^ na, lb = b ^ nb, v = type == 0 ? (la & lb) : (la | lb);
      if (v) g |= 1 << (a | (b << 1));
    }
    if (!gm[g]) continue;
    /* reduce to AND form: target T = E (AND) or ~E (OR, with complemented literals) */
    u64 T = type == 0 ? E : (~E & full);
    int ca = type == 0 ? na : !na, cb = type == 0 ? nb : !nb;   /* literal = table ^ ca (all rows) */
    int nA = 0, nB = 0;
    for (int i = 0; i < D; i++) {
      u64 l = ca ? (~tabs[i].w & full) : tabs[i].w;
      if ((l & T) == T) { LA[nA] = l & ~T & full; CA[nA++] = tabs[i].c; }
      u64 k = cb ? (~tabs[i].w & full) : tabs[i].w;
      if ((k & T) == T) { LB[nB] = k & ~T & full; CB[nB++] = tabs[i].c; }
    }
    unsigned __int128 s = 0;
    for (int i = 0; i < nA; i++) { u64 a = LA[i]; unsigned __int128 si = 0;
      for (int j = 0; j < nB; j++) if (!(a & LB[j])) si += CB[j];
      s += si * CA[i]; }
    total += s * gm[g];
    fprintf(stderr, "gate %d mult %llu |A| %d |B| %d\n", g, gm[g], nA, nB);
  }
  char buf[64]; int k = 63; buf[k] = 0; unsigned __int128 x = total; do { buf[--k] = '0' + (int)(x % 10); x /= 10; } while (x);
  printf("2 %d 6 %s\n", u, buf + k);
  fprintf(stderr, "distinct tables %d\n", D);
  return 0;
}
