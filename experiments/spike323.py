"""Spike 323: computer-assisted proof of gauge capacity for all u (Theorem 15 at width 3, m = 4, unit weights).

For each task f, every relevant configuration c (three unit trajectories + output gate) computing f is enumerated,
its slack region A(c) in Z^3 is built, and the full-support counts F_k = sum_c #{k non-zero inert vectors in
{-1,0,1}^3 whose subset sums lie in A(c)} are computed until they vanish.  Then N_u(f) = sum_k C(u,k) F_k for ALL u.

python -m experiments.spike323 run      -> experiments/results/spike323_raw.jsonl
python -m experiments.spike323 analyse  -> experiments/results/spike323.json
"""
import itertools, sys, time
from collections import Counter, defaultdict
import numpy as np
m, W = 4, 1
R = m*W + 2
S = range(-R, R+1)
traj = Counter()
for a in itertools.product(range(-W, W+1), repeat=m):
    vals = [sum(a[j] for j in range(m) if x >> j & 1) for x in range(1 << m)]
    for t in range(min(vals)+1, max(vals)+1):
        traj[tuple(sum(1 << x for x in range(16) if vals[x] + s >= t) for s in S)] += 1
by0 = defaultdict(list)
for T, c in traj.items(): by0[T[R]].append((T, c))
tabs = np.array(sorted(by0), dtype=np.int64)
gm = Counter()
for v in itertools.product((-1, 0, 1), repeat=3):
    for t0 in range(-3, 5):
        gm[sum(1 << pt for pt in range(8) if v[0]*(pt & 1) + v[1]*(pt >> 1 & 1) + v[2]*(pt >> 2 & 1) >= t0)] += 1
gates = list(gm.items())
def apply(g, Ta, Tb, Tc):
    out = 0
    for x in range(16):
        pt = (Ta >> x & 1) | (Tb >> x & 1) << 1 | (Tc >> x & 1) << 2
        out |= (g >> pt & 1) << x
    return out
vecs = [v for v in itertools.product(range(-W, W+1), repeat=3) if any(v)]
def capF(A, kmax):
    st = {frozenset([(0, 0, 0)]): 1}; F = [1]
    for _ in range(kmax):
        nxt = defaultdict(int)
        for Sset, c in st.items():
            for v in vecs:
                add = [(p[0]+v[0], p[1]+v[1], p[2]+v[2]) for p in Sset]
                if all(q in A for q in add):
                    nxt[Sset.union(add)] += c
        st = nxt; F.append(sum(st.values()))
        if not st: break
    return F + [0]*(kmax+1-len(F))
def triples(f):
    n = len(tabs); out = []
    on = [x for x in range(16) if f >> x & 1]; off = [x for x in range(16) if not f >> x & 1]
    B = [((tabs >> x) & 1) for x in range(16)]
    for i in range(n):
        M1 = np.zeros((n, n), dtype=np.int64); M0 = np.zeros((n, n), dtype=np.int64)
        bi = [int(tabs[i] >> x & 1) for x in range(16)]
        for x in range(16):
            pt = bi[x] + 2*B[x][:, None] + 4*B[x][None, :]
            if x in on: M1 |= (1 << pt)
            else: M0 |= (1 << pt)
        ok = (M1 & M0) == 0
        for j, k in zip(*np.nonzero(ok)):
            m1, m0 = int(M1[j, k]), int(M0[j, k])
            gs = [(g, c) for g, c in gates if (g & m1) == m1 and not (g & m0)]
            if gs: out.append((int(tabs[i]), int(tabs[j]), int(tabs[k]), gs))
    return out
def task(f, kmax=5):
    memo = {}; F = [0]*(kmax+1)
    for ta, tb, tc, gs in triples(f):
        for g, gmult in gs:
            for Ta, ca in by0[ta]:
                for Tb, cb in by0[tb]:
                    for Tc, cc in by0[tc]:
                        A = frozenset((i-R, j-R, k-R) for i in range(2*R+1) for j in range(2*R+1) for k in range(2*R+1)
                                      if apply(g, Ta[i], Tb[j], Tc[k]) == f)
                        if A not in memo: memo[A] = capF(A, kmax)
                        w = gmult*ca*cb*cc
                        for k in range(kmax+1): F[k] += w*memo[A][k]
    return F


def task_lists():
    import random
    from experiments.spike317 import classes
    from experiments.spike302 import single_neuron, ROOT as _R
    from experiments.spike311 import FULL
    cl, c0 = classes()
    w2 = {int(l.split()[2]) for l in (_R / "experiments/results/spike291_raw/A_u0.txt").read_text().split("\n") if l.strip()}
    sn = single_neuron(4)
    three = {f for f, c in c0.items() if c > 0 and f not in w2 and f not in sn and f not in (0, FULL)}
    pool = sorted(three - set(cl["slice_gap"]) - set(cl["weight2"]) - set(cl["non"]))
    rnd = random.Random(323)
    return {"slice_gap": cl["slice_gap"], "weight2": cl["weight2"], "non": cl["non"] + sorted(rnd.sample(pool, 400))}, c0


def run():
    import json, pathlib
    out = pathlib.Path(__file__).resolve().parents[1] / "experiments" / "results" / "spike323_raw.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(l)["f"] for l in out.read_text().split("\n") if l.strip()}
    lists, _ = task_lists()
    with out.open("a") as fh:
        for cls, fs in lists.items():
            for f in fs:
                if f in done:
                    continue
                F = task(f, 5)
                fh.write(json.dumps({"f": f, "class": cls, "F": F}) + "\n"); fh.flush()


def analyse():
    import json, pathlib
    root = pathlib.Path(__file__).resolve().parents[1]
    rows = [json.loads(l) for l in (root / "experiments/results/spike323_raw.jsonl").read_text().split("\n") if l.strip()]
    lists, c0 = task_lists()
    kap = lambda F: max(k for k in range(len(F)) if F[k] > 0)
    by = {r["f"]: r for r in rows}
    sg = [by[f] for f in lists["slice_gap"]]; w2 = [by[f] for f in lists["weight2"]]; nn = [by[f] for f in lists["non"]]
    d1 = [r["f"] for r in sg if r["F"][:3] != [384, 96, 0] or kap(r["F"]) != 1]
    d2 = [r["f"] for r in w2 if r["F"][:4] != [7488, 1968, 192, 0] or kap(r["F"]) != 2]
    d3 = [r["f"] for r in nn if kap(r["F"]) != 0 or r["F"][0] != c0[r["f"]]]
    v = lambda d, b: "HELD" if not d else "BROKEN" if len(d) >= b else "NEITHER"
    res = {"n": {"slice_gap": len(sg), "weight2": len(w2), "non": len(nn)}, "diff_slice": d1, "diff_w2": d2, "diff_non": d3,
           "verdicts": {"H323.1": v(d1, 5), "H323.2": v(d2, 5), "H323.3": v(d3, 5)}}
    (root / "experiments/results/spike323.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    import sys as _s
    {"run": run, "analyse": analyse}[_s.argv[1]]()
