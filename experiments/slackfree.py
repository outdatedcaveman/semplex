"""General slack-region counter for [2,1] grid networks, free units allowed (threshold absorbed into the shift)."""
import itertools, sys, time
from collections import Counter, defaultdict
import numpy as np
def count_all(m, W, u, fs):
    n = m + u; M = 1 << m; full = (1 << M) - 1
    lo, hi = -m*W - 1, m*W              # saturation range of shifts
    S = list(range(lo, hi + 1)); L = len(S)
    traj = Counter()
    for a in itertools.product(range(-W, W+1), repeat=m):
        vals = [sum(a[j] for j in range(m) if x >> j & 1) for x in range(M)]
        traj[tuple(sum(1 << x for x in range(M) if vals[x] + s >= 0) for s in S)] += 1
    gm = Counter()
    for v1 in (-1, 0, 1):
        for v2 in (-1, 0, 1):
            for t0 in range(-2, 4):
                gm[sum(1 << (a | b << 1) for a in (0, 1) for b in (0, 1) if v1*a + v2*b >= t0)] += 1
    trl = list(traj.items())
    sig = np.arange(-u*W, u*W + 1)                 # subset-sum range per coordinate
    ts = np.arange(-n*W, n*W + 2)
    vs = [(i, j) for i in range(-W, W+1) for j in range(-W, W+1)]
    memo = {}
    def phi(Rb, side):
        key = (Rb, side)
        if key in memo: return memo[key]
        Rm = np.frombuffer(Rb, dtype=np.bool_).reshape(side, side)
        off = u*W
        inA = lambda p: Rm[p[0]+off, p[1]+off]
        if not inA((0, 0)): memo[key] = 0; return 0
        st = {frozenset([(0, 0)]): 1}
        for _ in range(u):
            nxt = defaultdict(int)
            for Sset, c in st.items():
                for v in vs:
                    add = [(p[0]+v[0], p[1]+v[1]) for p in Sset]
                    if all(abs(q[0]) <= off and abs(q[1]) <= off and inA(q) for q in add):
                        nxt[Sset.union(add)] += c
            st = nxt
        memo[key] = sum(st.values()); return memo[key]
    out = {}
    for f in fs:
        tot = 0
        for g, gmul in gm.items():
            for ta, ca in trl:
                for tb, cb in trl:
                    ok = np.zeros((L, L), dtype=np.bool_)
                    for i in range(L):
                        for j in range(L):
                            Ta, Tb = ta[i], tb[j]
                            r = 0
                            for x in range(M):
                                if g >> ((Ta >> x & 1) | (Tb >> x & 1) << 1) & 1: r |= 1 << x
                            ok[i, j] = (r == f)
                    if not ok.any(): continue
                    for t1 in ts:
                        ia = np.clip(sig - t1 - lo, 0, L-1)
                        for t2 in ts:
                            ib = np.clip(sig - t2 - lo, 0, L-1)
                            Rm = ok[np.ix_(ia, ib)]
                            tot += gmul*ca*cb*phi(Rm.tobytes(), len(sig))
        out[f] = tot
    return out
if __name__ == "__main__":
    m, W, u = map(int, sys.argv[1:4]); fs = list(map(int, sys.argv[4:]))
    t0 = time.time(); print(count_all(m, W, u, fs), round(time.time()-t0, 1))
