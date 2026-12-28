"""slackfree with fast paths: box regions counted by a closed product formula; DP only for non-box regions."""
import itertools, sys, time
from collections import Counter, defaultdict
from functools import lru_cache
import numpy as np

def interval_count(u, W, p, n):
    # sequences of u integers in [-W, W] whose positive parts sum to <= p and negative parts to >= -n
    @lru_cache(None)
    def comp(k, s):  # k-tuples in [1,W] with sum <= s
        if k == 0: return 1 if s >= 0 else 0
        if s < k: return 0
        return sum(comp(k - 1, s - v) for v in range(1, W + 1))
    from math import comb
    tot = 0
    for i in range(u + 1):
        for j in range(u + 1 - i):
            tot += comb(u, i) * comb(u - i, j) * comp(i, p) * comp(j, n)
    return tot

def count_all(m, W, u, fs):
    n_ = m + u; M = 1 << m
    lo, hi = -m * W - 1, m * W
    S = list(range(lo, hi + 1)); L = len(S)
    traj = Counter()
    for a in itertools.product(range(-W, W + 1), repeat=m):
        vals = [sum(a[j] for j in range(m) if x >> j & 1) for x in range(M)]
        traj[tuple(sum(1 << x for x in range(M) if vals[x] + s >= 0) for s in S)] += 1
    gm = Counter()
    for v1 in (-1, 0, 1):
        for v2 in (-1, 0, 1):
            for t0 in range(-2, 4):
                gm[sum(1 << (a | b << 1) for a in (0, 1) for b in (0, 1) if v1 * a + v2 * b >= t0)] += 1
    trl = list(traj.items())
    off = u * W
    sig = np.arange(-off, off + 1)
    ts = np.arange(-n_ * W, n_ * W + 2)
    vs = [(i, j) for i in range(-W, W + 1) for j in range(-W, W + 1)]
    memo = {}
    def phi(Rm):
        key = Rm.tobytes()
        if key in memo: return memo[key]
        if not Rm[off, off]: memo[key] = 0; return 0
        rows = np.where(Rm.any(axis=1))[0]; cols = np.where(Rm.any(axis=0))[0]
        r0, r1, c0, c1 = rows.min(), rows.max(), cols.min(), cols.max()
        if Rm[r0:r1 + 1, c0:c1 + 1].all():   # box
            pa, na = r1 - off, off - r0; pb, nb = c1 - off, off - c0
            val = interval_count(u, W, pa, na) * interval_count(u, W, pb, nb)
            memo[key] = val; return val
        # multiset enumeration: the set of subset sums depends only on the multiset of non-zero vectors, and valid
        # multisets are closed under removal, so a pruned DFS over multisets suffices; each valid multiset with
        # counts c contributes u! / (prod c_v! * (u - |c|)!) ordered sequences.
        from math import factorial
        nz = [v for v in vs if v != (0, 0)]
        total = 0
        def inA(q):
            return abs(q[0]) <= off and abs(q[1]) <= off and Rm[q[0] + off, q[1] + off]
        def dfs(start, Sset, used, denom):
            nonlocal total
            total += factorial(u) // (denom * factorial(u - used))
            if used == u:
                return
            for k in range(start, len(nz)):
                v = nz[k]
                add = {(p[0] + v[0], p[1] + v[1]) for p in Sset}
                if all(inA(q) for q in add):
                    # count of v in the multiset so far (needed for the multinomial denominator)
                    cnt = mult.get(v, 0) + 1
                    mult[v] = cnt
                    dfs(k, Sset | add, used + 1, denom * cnt)
                    mult[v] = cnt - 1
        mult = {}
        dfs(0, frozenset([(0, 0)]), 0, 1)
        memo[key] = total; return total
    out = {}
    oks = {}
    for g in gm:
        for ia, (ta, ca) in enumerate(trl):
            for ib, (tb, cb) in enumerate(trl):
                ok = np.zeros((L, L), dtype=np.int64)
                for i in range(L):
                    for j in range(L):
                        Ta, Tb = ta[i], tb[j]; r = 0
                        for x in range(M):
                            if g >> ((Ta >> x & 1) | (Tb >> x & 1) << 1) & 1: r |= 1 << x
                        ok[i, j] = r
                oks[(g, ia, ib)] = ok
    for f in fs:
        tot = 0
        for (g, ia, ib), okv in oks.items():
            ok = okv == f
            if not ok.any(): continue
            ca, cb = trl[ia][1], trl[ib][1]
            for t1 in ts:
                iax = np.clip(sig - t1 - lo, 0, L - 1)
                for t2 in ts:
                    ibx = np.clip(sig - t2 - lo, 0, L - 1)
                    tot += gm[g] * ca * cb * phi(ok[np.ix_(iax, ibx)])
        out[f] = tot
    return out

if __name__ == "__main__":
    m, W, u = map(int, sys.argv[1:4]); fs = list(map(int, sys.argv[4:]))
    t0 = time.time(); print(u, count_all(m, W, u, fs), round(time.time() - t0, 1), flush=True)
