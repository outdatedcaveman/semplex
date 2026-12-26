"""Spike 275: wall-components of the [2,1] threshold-network solution set vs minimal circuits (CF8).

python -m experiments.spike275 run      -> experiments/results/spike275.json
See experiments/SPIKE_275_REPORT.md for the pre-registered hypotheses.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from cerp.atlas import ltfs

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike275.json"
FULL = 0xFFFF


class UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        p = self.p
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[a] = b

    def count(self):
        return sum(1 for i in range(len(self.p)) if self.find(i) == i)


def setup():
    L4, _ = ltfs(4)
    L2, _ = ltfs(2)
    G = sorted(L4)
    P = sorted(L2)
    assert len(G) == 1882 and len(P) == 14
    gi = {g: i for i, g in enumerate(G)}
    pi = {p: i for i, p in enumerate(P)}
    nb4 = [[gi[g ^ (1 << x)] for x in range(16) if (g ^ (1 << x)) in gi] for g in G]
    nb2 = [[pi[p ^ (1 << x)] for x in range(4) if (p ^ (1 << x)) in pi] for p in P]
    neg4 = [gi[g ^ FULL] for g in G]

    def remap(p, fn):  # fn maps row index (a | b<<1) -> source row
        return pi[sum(((p >> fn(r)) & 1) << r for r in range(4))]
    # Psi'(a,b) = Psi(b,a): row r=(a,b) reads source (b,a)
    swapP = [remap(p, lambda r: ((r & 1) << 1) | (r >> 1)) for p in P]
    neg1P = [remap(p, lambda r: r ^ 1) for p in P]   # Psi'(a,b) = Psi(1-a,b)
    neg2P = [remap(p, lambda r: r ^ 2) for p in P]
    return G, P, gi, nb4, nb2, neg4, swapP, neg1P, neg2P


def analyse_f(f, S):
    G, P, gi, nb4, nb2, neg4, swapP, neg1P, neg2P = S
    g = np.array(G, dtype=np.int64)
    g1 = g[:, None]
    g2 = g[None, :]
    ng1, ng2 = FULL ^ g1, FULL ^ g2
    cells = [ng1 & ng2, g1 & ng2, ng1 & g2, g1 & g2]   # row index a | b<<1
    ok = np.ones((len(G), len(G)), dtype=bool)
    req = []  # per cell: -1 empty, 0 or 1 required
    for c in cells:
        empty = c == 0
        one = (c & f) == c
        zero = (c & f) == 0
        ok &= empty | one | zero
        r = np.where(empty, -1, np.where(one, 1, 0))
        req.append(r)
    psi_ok = np.zeros((len(G), len(G), len(P)), dtype=bool)
    for k, p in enumerate(P):
        m = ok.copy()
        for r in range(4):
            bit = (p >> r) & 1
            m &= (req[r] == -1) | (req[r] == bit)
        psi_ok[:, :, k] = m
    verts = np.argwhere(psi_ok)
    idx = {tuple(v): n for n, v in enumerate(map(tuple, verts))}
    uf = UF(len(verts))
    for n, (i, j, k) in enumerate(map(tuple, verts)):
        for i2 in nb4[i]:
            m = idx.get((i2, j, k))
            if m is not None:
                uf.union(n, m)
        for j2 in nb4[j]:
            m = idx.get((i, j2, k))
            if m is not None:
                uf.union(n, m)
        for k2 in nb2[k]:
            m = idx.get((i, j, k2))
            if m is not None:
                uf.union(n, m)
    comps_raw = uf.count()
    for n, (i, j, k) in enumerate(map(tuple, verts)):   # quotient by G (order 8)
        for v in ((j, i, swapP[k]), (neg4[i], j, neg1P[k]), (i, neg4[j], neg2P[k])):
            uf.union(n, idx[v])
    comp = uf.count()
    pairs = np.argwhere(psi_ok.any(axis=2))
    pidx = {tuple(v): n for n, v in enumerate(map(tuple, pairs))}
    up = UF(len(pairs))
    for n, (i, j) in enumerate(map(tuple, pairs)):
        for v in ((j, i), (neg4[i], j), (i, neg4[j])):
            up.union(n, pidx[v])
    c = up.count()
    return {"f": int(f), "vertices": int(len(verts)), "ordered_pairs": int(len(pairs)),
            "components_raw": comps_raw, "comp": comp, "c": c}


def run():
    table = json.loads((ROOT / "atlas" / "table_n4.json").read_text())
    cls = [e for e in table if e["neurons_lo"] == e["neurons_hi"] == 3 and e["shape"] == [2, 1]]
    assert len(cls) == 128, len(cls)
    S = setup()
    rows = []
    for n, e in enumerate(cls):
        r = analyse_f(e["class_rep"], S)
        rows.append(r)
        print(n, r, flush=True)
    comp = np.array([r["comp"] for r in rows])
    c = np.array([r["c"] for r in rows])
    eq = float(np.mean(comp == c))
    rho = float(spearmanr(comp, c).correlation) if comp.std() > 0 and c.std() > 0 else None
    v1 = "HELD" if eq >= 0.9 else "BROKEN" if eq < 0.5 else "NEITHER"
    v2 = ("NO VERDICT" if rho is None else "HELD" if rho >= 0.8 else "BROKEN" if rho < 0.4 else "NEITHER")
    ratio = (c / comp).tolist()
    out = {"classes": rows, "frac_equal": eq, "spearman": rho,
           "ratio_c_over_comp": {"min": float(min(ratio)), "median": float(np.median(ratio)), "max": float(max(ratio))},
           "verdicts": {"H275.1": v1, "H275.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("frac_equal", "spearman", "ratio_c_over_comp", "verdicts")}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
