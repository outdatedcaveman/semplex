"""Spike 280: which discrete count equals the solution-set components? Three candidates (CF8; follows 275).

python -m experiments.spike280 run   -> experiments/results/spike280.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp.atlas import transforms
from experiments.spike275 import UF, setup

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike280.json"
FULL = 0xFFFF


def tt_apply(g, idx):
    return sum(((g >> int(idx[x])) & 1) << x for x in range(16))


def analyse_f(f, S, TR):
    G, P, gi, nb4, nb2, neg4, swapP, neg1P, neg2P = S
    g = np.array(G, dtype=np.int64)
    g1, g2 = g[:, None], g[None, :]
    ng1, ng2 = FULL ^ g1, FULL ^ g2
    cells = [ng1 & ng2, g1 & ng2, ng1 & g2, g1 & g2]
    ok = np.ones((len(G), len(G)), dtype=bool)
    req = []
    for c in cells:
        empty = c == 0
        one = (c & f) == c
        zero = (c & f) == 0
        ok &= empty | one | zero
        req.append(np.where(empty, -1, np.where(one, 1, 0)))
    psi_ok = np.zeros((len(G), len(G), len(P)), dtype=bool)
    for k, p in enumerate(P):
        m = ok.copy()
        for r in range(4):
            m &= (req[r] == -1) | (req[r] == ((p >> r) & 1))
        psi_ok[:, :, k] = m
    verts = [tuple(v) for v in np.argwhere(psi_ok)]
    idx = {v: n for n, v in enumerate(verts)}
    uf = UF(len(verts))
    for n, (i, j, k) in enumerate(verts):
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
    for n, (i, j, k) in enumerate(verts):
        for v in ((j, i, swapP[k]), (neg4[i], j, neg1P[k]), (i, neg4[j], neg2P[k])):
            uf.union(n, idx[v])
    comp = uf.count()
    # (a) partial gate types: partial Psi on image cells, modulo G acting on cell indices
    cellmaps = []
    for sw in (0, 1):
        for n1 in (0, 1):
            for n2 in (0, 1):
                def mp(r, sw=sw, n1=n1, n2=n2):
                    a, b = r & 1, r >> 1
                    if sw:
                        a, b = b, a
                    return (a ^ n1) | ((b ^ n2) << 1)
                cellmaps.append(mp)
    pairs = [tuple(v) for v in np.argwhere(psi_ok.any(axis=2))]
    types_a = set()
    for (i, j) in pairs:
        part = tuple(int(req[r][i, j]) for r in range(4))
        canon = min(tuple(part[[mp(r) for r in range(4)].index(t)] for t in range(4)) for mp in cellmaps)
        types_a.add(canon)
    # (b) total gate types: G-orbits of Psi over valid triples
    def psi_orbit(k):
        orb, todo = {k}, [k]
        while todo:
            x = todo.pop()
            for y in (swapP[x], neg1P[x], neg2P[x]):
                if y not in orb:
                    orb.add(y)
                    todo.append(y)
        return min(orb)
    types_b = {psi_orbit(k) for (_, _, k) in verts}
    # (c) quotient both sides by Aut(f)
    aut = [idx_arr for (_, _, idx_arr) in TR if tt_apply(f, idx_arr) == f]
    gmap = [[gi[tt_apply(G[i], a)] for i in range(len(G))] for a in aut]
    for n, (i, j, k) in enumerate(verts):
        for gm in gmap:
            uf.union(n, idx[(gm[i], gm[j], k)])
    comp_aut = uf.count()
    pidx = {v: n for n, v in enumerate(pairs)}
    up = UF(len(pairs))
    for n, (i, j) in enumerate(pairs):
        for v in ((j, i), (neg4[i], j), (i, neg4[j])):
            up.union(n, pidx[v])
        for gm in gmap:
            up.union(n, pidx[(gm[i], gm[j])])
    c_aut = up.count()
    return {"f": int(f), "comp": comp, "t_a": len(types_a), "t_b": len(types_b),
            "aut_order": len(aut), "comp_aut": comp_aut, "c_aut": c_aut}


def run():
    table = json.loads((ROOT / "atlas" / "table_n4.json").read_text())
    cls = [e for e in table if e["neurons_lo"] == e["neurons_hi"] == 3 and e["shape"] == [2, 1]]
    S = setup()
    TR = transforms(4)
    rows = []
    for n, e in enumerate(cls):
        r = analyse_f(e["class_rep"], S, TR)
        rows.append(r)
        print(n, r, flush=True)
    def frac(a, b):
        return float(np.mean([x[a] == x[b] for x in rows]))
    fa, fb, fc = frac("comp", "t_a"), frac("comp", "t_b"), frac("comp_aut", "c_aut")
    v = lambda x: "HELD" if x >= 0.9 else "BROKEN" if x < 0.5 else "NEITHER"
    out = {"classes": rows, "frac": {"a": fa, "b": fb, "c": fc},
           "verdicts": {"H280.a": v(fa), "H280.b": v(fb), "H280.c": v(fc)}}
    OUT.write_text(json.dumps(out, indent=1))
    print(out["frac"], out["verdicts"])


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
