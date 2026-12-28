/* Spike 324: exhaustive slack-region capacity computation (Theorem 15) for [3,1] unit-weight threshold networks,
   m = 4.  For each task f read from stdin (one integer per line), over every relevant configuration
   (three unit trajectories + output gate) computing f at u = 0, build the slack region A in Z^3 (box [-R,R]^3)
   and count F_k = #{k-tuples of non-zero inert vectors in {-1,0,1}^3 whose 2^k - 1 non-empty subset sums lie in A},
   k = 0..4, weighted by configuration multiplicities.  Output: "f F0 F1 F2 F3 F4".
   Units constant on the slice y = 0 are excluded: for tasks that need three units they cannot occur.
   Subset sums of <= 4 vectors of {-1,0,1}^3 stay in [-4,4]^3, so R = 4 suffices for k <= 4. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
#define R 4
#define SZ (2*R+1)
#define IDX(a,b,c) ((((a)+R)*SZ+((b)+R))*SZ+((c)+R))
typedef struct { int v[16]; u64 c; unsigned short t0; unsigned short tab[SZ]; } Unit;  /* tab[s+R] = table at shift s */
static Unit units[4096]; static int NU = 0;
static u64 gm[256];
static int tabidx[65536]; static int ntab = 0; static unsigned short tabs[1024];
static int *ulist[1024]; static int ucount[1024];
static int vecs[26][3];
int main(void) {
  /* units grouped by clipped value vector */
  for (int a0 = -1; a0 <= 1; a0++) for (int a1 = -1; a1 <= 1; a1++) for (int a2 = -1; a2 <= 1; a2++) for (int a3 = -1; a3 <= 1; a3++) {
    int al[4] = {a0, a1, a2, a3}, val[16], mn = 99, mx = -99;
    for (int x = 0; x < 16; x++) { int s = 0; for (int j = 0; j < 4; j++) if (x >> j & 1) s += al[j]; val[x] = s; if (s < mn) mn = s; if (s > mx) mx = s; }
    for (int t = mn + 1; t <= mx; t++) {
      int v[16]; for (int x = 0; x < 16; x++) { int q = val[x] - t; if (q < -R - 1) q = -R - 1; if (q > R) q = R; v[x] = q; }
      int found = -1;
      for (int i = 0; i < NU; i++) if (!memcmp(units[i].v, v, sizeof v)) { found = i; break; }
      if (found < 0) { found = NU++; memcpy(units[found].v, v, sizeof v); units[found].c = 0;
        for (int s = -R; s <= R; s++) { unsigned short T = 0; for (int x = 0; x < 16; x++) if (v[x] + s >= 0) T |= 1 << x; units[found].tab[s + R] = T; }
        units[found].t0 = units[found].tab[R]; }
      units[found].c++;
    }
  }
  memset(tabidx, -1, sizeof tabidx);
  for (int i = 0; i < NU; i++) { int T = units[i].t0; if (tabidx[T] < 0) { tabidx[T] = ntab; tabs[ntab++] = T; } }
  for (int k = 0; k < ntab; k++) { ulist[k] = malloc(sizeof(int) * NU); ucount[k] = 0; }
  for (int i = 0; i < NU; i++) { int k = tabidx[units[i].t0]; ulist[k][ucount[k]++] = i; }
  for (int v1 = -1; v1 <= 1; v1++) for (int v2 = -1; v2 <= 1; v2++) for (int v3 = -1; v3 <= 1; v3++) for (int t0 = -3; t0 <= 4; t0++) {
    int g = 0; for (int pt = 0; pt < 8; pt++) if (v1 * (pt & 1) + v2 * ((pt >> 1) & 1) + v3 * ((pt >> 2) & 1) >= t0) g |= 1 << pt; gm[g]++; }
  int nv = 0; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int c = -1; c <= 1; c++) if (a || b || c) { vecs[nv][0] = a; vecs[nv][1] = b; vecs[nv][2] = c; nv++; }
  fprintf(stderr, "units %d tables %d\n", NU, ntab);
  int f; static char A[SZ * SZ * SZ];
  while (scanf("%d", &f) == 1) {
    u64 F[5] = {0};
    for (int i = 0; i < ntab; i++) for (int j = 0; j < ntab; j++) for (int k = 0; k < ntab; k++) {
      unsigned Ta = tabs[i], Tb = tabs[j], Tc = tabs[k]; int M1 = 0, M0 = 0;
      for (int x = 0; x < 16; x++) { int pt = (Ta >> x & 1) | (Tb >> x & 1) << 1 | (Tc >> x & 1) << 2; if (f >> x & 1) M1 |= 1 << pt; else M0 |= 1 << pt; }
      if (M1 & M0) continue;
      for (int g = 0; g < 256; g++) {
        if (!gm[g] || (g & M1) != M1 || (g & M0)) continue;
        for (int ia = 0; ia < ucount[i]; ia++) for (int ib = 0; ib < ucount[j]; ib++) for (int ic = 0; ic < ucount[k]; ic++) {
          Unit *ua = &units[ulist[i][ia]], *ub = &units[ulist[j][ib]], *uc = &units[ulist[k][ic]];
          u64 w = gm[g] * ua->c * ub->c * uc->c;
          for (int s1 = -R; s1 <= R; s1++) for (int s2 = -R; s2 <= R; s2++) for (int s3 = -R; s3 <= R; s3++) {
            unsigned A1 = ua->tab[s1 + R], B1 = ub->tab[s2 + R], C1 = uc->tab[s3 + R]; int ok = 1;
            for (int x = 0; x < 16 && ok; x++) { int pt = (A1 >> x & 1) | (B1 >> x & 1) << 1 | (C1 >> x & 1) << 2; if (((g >> pt) & 1) != ((f >> x) & 1)) ok = 0; }
            A[IDX(s1, s2, s3)] = ok;
          }
          F[0] += w;
          u64 f1 = 0, f2 = 0, f3 = 0, f4 = 0;
          for (int p = 0; p < nv; p++) { int *a = vecs[p]; if (!A[IDX(a[0], a[1], a[2])]) continue; f1++;
            for (int q = 0; q < nv; q++) { int *b = vecs[q];
              if (!A[IDX(b[0], b[1], b[2])] || !A[IDX(a[0] + b[0], a[1] + b[1], a[2] + b[2])]) continue; f2++;
              for (int r = 0; r < nv; r++) { int *c = vecs[r]; int ab[3] = {a[0]+b[0], a[1]+b[1], a[2]+b[2]};
                if (!A[IDX(c[0], c[1], c[2])] || !A[IDX(a[0]+c[0], a[1]+c[1], a[2]+c[2])] || !A[IDX(b[0]+c[0], b[1]+c[1], b[2]+c[2])] ||
                    !A[IDX(ab[0]+c[0], ab[1]+c[1], ab[2]+c[2])]) continue; f3++;
                for (int z = 0; z < nv; z++) { int *d = vecs[z]; int ok = 1;
                  for (int msk = 1; msk < 8 && ok; msk++) { int sx = d[0], sy = d[1], sz = d[2];
                    if (msk & 1) { sx += a[0]; sy += a[1]; sz += a[2]; } if (msk & 2) { sx += b[0]; sy += b[1]; sz += b[2]; } if (msk & 4) { sx += c[0]; sy += c[1]; sz += c[2]; }
                    if (!A[IDX(sx, sy, sz)]) ok = 0; }
                  if (ok && A[IDX(d[0], d[1], d[2])]) f4++; } } } }
          F[1] += w * f1; F[2] += w * f2; F[3] += w * f3; F[4] += w * f4;
        }
      }
    }
    printf("%d %llu %llu %llu %llu %llu\n", f, F[0], F[1], F[2], F[3], F[4]); fflush(stdout);
  }
  return 0;
}
