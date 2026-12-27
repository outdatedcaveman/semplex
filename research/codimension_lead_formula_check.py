"""Check the exact leading-coefficient formula (research/CODIMENSION_THEOREM.md, type A + type B).

  lead(s, f) = a_j(s, f) = 4(2L-1) #min(f) tau(s-L)  +  N1(f) d_1(j) + N2(f) d_2(j),   j = s-1-L,

N1 / N2: pairs (psi', leaf) with psi' a relevant-only formula with L+1 leaves computing f and exactly
one / both of [psi'(leaf:=0) == f], [psi'(leaf:=1) == f];  d_g(j): caterpillar decorations with j read-once
fresh leaves, g gate options per step:  d_g(j) = sum over compositions (n_1..n_k) of j of prod c(n_i) (2g)^k,
c(n) = Catalan(n-1) 2^(n-1).  Compared with the exhaustive C counts of Spikes 274 (m=2) and 278 (m=3), s <= 7.
python research/codimension_lead_formula_check.py
"""
from __future__ import annotations

import itertools
import json
import math
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]


def shapes(n):
    if n == 1:
        yield "L"
        return
    for a in range(1, n):
        for l in shapes(a):
            for r in shapes(n - a):
                for g in "&|":
                    yield (g, l, r)


def ev(t, leaves, it):
    if t == "L":
        return leaves[next(it)]
    g, l, r = t
    a = ev(l, leaves, it)
    b = ev(r, leaves, it)
    return (a & b) if g == "&" else (a | b)


def c(n):
    return math.comb(2 * (n - 1), n - 1) // n * 2 ** (n - 1)


def compositions(j):
    if j == 0:
        yield ()
        return
    for first in range(1, j + 1):
        for rest in compositions(j - first):
            yield (first,) + rest


def d(g, j):
    return sum(math.prod(c(n) for n in comp) * (2 * g) ** len(comp) for comp in compositions(j))


def near_minimal_pairs(m, L):
    """N1[f], N2[f] over relevant-only formulas with size L[f]+1 (sizes needed: up to max)."""
    rows = 1 << m
    full = (1 << rows) - 1
    lit = []
    for v in range(m):
        tt = sum(1 << x for x in range(rows) if (x >> v) & 1)
        lit += [tt, full ^ tt]
    lit = np.array(lit, dtype=np.int64)
    N1 = {f: 0 for f in L}
    N2 = {f: 0 for f in L}
    need = {}
    for f, l in L.items():
        need.setdefault(l + 1, set()).add(f)
    for size, fs in sorted(need.items()):
        fs_arr = np.array(sorted(fs), dtype=np.int64)
        idx = np.array(list(itertools.product(range(2 * m), repeat=size)), dtype=np.int64)
        for t in shapes(size):
            leaves = [lit[idx[:, k]] for k in range(size)]
            out = ev(t, leaves, iter(range(size)))
            mask = np.isin(out, fs_arr)
            if not mask.any():
                continue
            sel = np.nonzero(mask)[0]
            outs = out[sel]
            lv = [x[sel] for x in leaves]
            for k in range(size):
                z = ev(t, lv[:k] + [np.zeros_like(outs)] + lv[k + 1:], iter(range(size))) == outs
                o = ev(t, lv[:k] + [np.full_like(outs, full)] + lv[k + 1:], iter(range(size))) == outs
                one = z ^ o
                both = z & o
                for f in np.unique(outs):
                    msk = outs == f
                    N1[int(f)] += int(one[msk].sum())
                    N2[int(f)] += int(both[msk].sum())
    return N1, N2


def check(tag, spike_json, raw_dir, m):
    d_ = json.loads((ROOT / "experiments" / "results" / spike_json).read_text())
    L = {int(k): v for k, v in d_["L"].items()}
    nmin = {int(k): v for k, v in d_["nmin"].items()}
    a = {}
    for p in sorted((ROOT / "experiments" / "results" / raw_dir).glob("s*.txt")):
        for line in p.read_text().split("\n"):
            if line.strip():
                s, f, nf, cnt = map(int, line.split())
                a[(s, f, nf)] = cnt
    full = (1 << (1 << m)) - 1
    tau = {t: a.get((t, full, t - 1), 0) for t in range(2, 8)}
    nonconst = {f: l for f, l in L.items() if f not in (0, full) and l + 2 <= 7}
    N1, N2 = near_minimal_pairs(m, nonconst)
    checked, bad = 0, []
    for f, l in nonconst.items():
        for s in range(l + 2, 8):
            j = s - 1 - l
            pred = 4 * (2 * l - 1) * nmin[f] * tau[s - l] + N1[f] * d(1, j) + N2[f] * d(2, j)
            act = a.get((s, f, j), 0)
            checked += 1
            if pred != act:
                bad.append((s, f, l, act, pred))
    print(f"{tag}: tau={tau}  checked {checked} (s,f) pairs, mismatches {len(bad)}", bad[:8])
    return checked, bad


if __name__ == "__main__":
    print("d_1:", [d(1, j) for j in range(1, 6)], " d_2:", [d(2, j) for j in range(1, 6)])
    r2 = check("m=2", "spike274.json", "spike274_raw", 2)
    r3 = check("m=3", "spike278.json", "spike278_raw", 3)
