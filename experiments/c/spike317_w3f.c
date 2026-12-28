/* Spike 317: exact count of [3,1] unit-weight threshold networks computing ONE function f of m inputs over
   u inert inputs (n = m + u <= 7).  Family as spike292_w3.c: hidden weights {-1,0,1}, thresholds [-n, n+1],
   output v in {-1,0,1}^3, t0 in [-3,4].
   Filter (exact): fixing the inert inputs to any y0 turns a network computing f into a u = 0 network computing f,
   so every slice restriction of every hidden unit lies in S0(f) = the set of m-input unit tables that occur in
   some u = 0 network computing f.  S0 is found by an exhaustive u = 0 pass; only units whose 2^u slice
   restrictions all lie in S0 are kept, then all triples are checked exactly.
   usage: spike317_w3f m u f   -> line "m u f count" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
typedef unsigned __int128 u128;
static u64 GS[256][256];   /* sum of gate multiplicities over gates g with g ⊇ M1 and g ∩ M0 = ∅ */
static u64 gm[256];
typedef struct { u128 w; u64 c; } Tab;
static int collect(int n, Tab **out) {   /* distinct unit tables on n inputs with multiplicities */
  int R = 1 << n, np = 1; for (int i = 0; i < n; i++) np *= 3;
  int hsz = 1 << 22; int *ht = malloc(sizeof(int) * hsz); memset(ht, -1, sizeof(int) * hsz);
  Tab *t = NULL; int D = 0, cap = 0;
  for (int p = 0; p < np; p++) {
    int wt[8], q = p; for (int i = 0; i < n; i++) { wt[i] = q % 3 - 1; q /= 3; }
    int sums[128]; for (int r = 0; r < R; r++) { int s = 0; for (int i = 0; i < n; i++) if ((r >> i) & 1) s += wt[i]; sums[r] = s; }
    for (int th = -n; th <= n + 1; th++) {
      u128 w = 0; for (int r = 0; r < R; r++) if (sums[r] >= th) w |= (u128)1 << r;
      u64 h = ((u64)w * 0x9E3779B97F4A7C15ULL) ^ ((u64)(w >> 64) * 0xC2B2AE3D27D4EB4FULL); int i = (int)(h >> 42) & (hsz - 1);
      while (ht[i] >= 0 && t[ht[i]].w != w) i = (i + 1) & (hsz - 1);
      if (ht[i] >= 0) { t[ht[i]].c++; continue; }
      if (D == cap) { cap = cap ? 2 * cap : 4096; t = realloc(t, sizeof(Tab) * cap); }
      t[D].w = w; t[D].c = 1; ht[i] = D++;
    }
  }
  free(ht); *out = t; return D;
}
static void masks(u128 a, u128 b, u128 c, u128 E, u128 full, int *M1, int *M0) {
  int m1 = 0, m0 = 0;
  for (int pt = 0; pt < 8; pt++) {
    u128 rows = ((pt & 1) ? a : ~a) & ((pt & 2) ? b : ~b) & ((pt & 4) ? c : ~c) & full;
    if (rows & E) m1 |= 1 << pt;
    if (rows & ~E & full) m0 |= 1 << pt;
  }
  *M1 = m1; *M0 = m0;
}
int main(int argc, char **argv) {
  int m = atoi(argv[1]), u = atoi(argv[2]), f = atoi(argv[3]), n = m + u, R = 1 << n, M = 1 << m;
  for (int v1 = -1; v1 <= 1; v1++) for (int v2 = -1; v2 <= 1; v2++) for (int v3 = -1; v3 <= 1; v3++)
    for (int t0 = -3; t0 <= 4; t0++) {
      int g = 0; for (int pt = 0; pt < 8; pt++) if (v1 * (pt & 1) + v2 * ((pt >> 1) & 1) + v3 * ((pt >> 2) & 1) >= t0) g |= 1 << pt;
      gm[g]++;
    }
  for (int M1 = 0; M1 < 256; M1++) for (int M0 = 0; M0 < 256; M0++) { u64 s = 0;
    if (!(M1 & M0)) for (int g = 0; g < 256; g++) if (gm[g] && (g & M1) == M1 && !(g & M0)) s += gm[g];
    GS[M1][M0] = s; }
  /* u = 0 pass: S0 */
  Tab *t0; int D0 = collect(m, &t0);
  u128 full0 = ((u128)1 << M) - 1, E0 = (u128)(unsigned)f;
  char *inS0 = calloc(1 << M, 1);
  for (int i = 0; i < D0; i++) for (int j = 0; j < D0; j++) for (int k = 0; k < D0; k++) {
    int M1, M0; masks(t0[i].w, t0[j].w, t0[k].w, E0, full0, &M1, &M0);
    if (GS[M1][M0]) { inS0[(int)t0[i].w] = inS0[(int)t0[j].w] = inS0[(int)t0[k].w] = 1; }
  }
  /* u pass: filter */
  Tab *tu; int Du = collect(n, &tu);
  u128 full = (R == 128) ? ~(u128)0 : (((u128)1 << R) - 1), E = 0;
  for (int r = 0; r < R; r++) if ((f >> (r & (M - 1))) & 1) E |= (u128)1 << r;
  Tab *F = malloc(sizeof(Tab) * Du); int nF = 0;
  for (int i = 0; i < Du; i++) { int ok = 1;
    for (int y = 0; y < (1 << u) && ok; y++) { int s = 0; for (int x = 0; x < M; x++) if ((tu[i].w >> (y * M + x)) & 1) s |= 1 << x; if (!inS0[s]) ok = 0; }
    if (ok) F[nF++] = tu[i]; }
  unsigned __int128 N = 0;
  for (int i = 0; i < nF; i++) for (int j = 0; j < nF; j++) { u64 cij = F[i].c * F[j].c;
    for (int k = 0; k < nF; k++) { int M1, M0; masks(F[i].w, F[j].w, F[k].w, E, full, &M1, &M0);
      u64 g = GS[M1][M0]; if (g) N += (unsigned __int128)cij * F[k].c * g; } }
  char buf[64]; int kq = 63; buf[kq] = 0; unsigned __int128 x = N; do { buf[--kq] = '0' + (int)(x % 10); x /= 10; } while (x);
  printf("%d %d %d %s\n", m, u, f, buf + kq);
  fprintf(stderr, "D0=%d |S0|=%d Du=%d kept=%d\n", D0, 0, Du, nF);
  return 0;
}
