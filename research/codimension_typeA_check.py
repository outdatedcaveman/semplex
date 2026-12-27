"""Check the exact type-A formula for the leading coefficient (research/CODIMENSION_THEOREM.md).

Claim: for non-constant f and s >= L(f) + 2, the number of canonical top-degree formulas of type A
(L(f) relevant leaves, one fresh variable repeated) is  4 (2L - 1) #min(f) tau(s - L),
where tau(t) = number of canonical formulas with t leaves and t - 1 distinct fresh variables
computing the constant 1 (equal to the count for 0, by duality).
python research/codimension_typeA_check.py
"""
from __future__ import annotations

import itertools
import sys

sys.path.insert(0, "research")
from codimension_theorem_check import M, labelings, shapes, evaluate  # noqa: E402

SMAX = 5


def main():
    a = {}           # (s, f, j) -> count
    typeA = {}       # (s, f) -> count of top candidates with R = L and F = j + 1 (filled later)
    recs = []
    for s in range(1, SMAX + 1):
        for t in shapes(s):
            for labs in labelings(s):
                nvars = max(max(v for v, _ in labs) + 1, M)
                nf = nvars - M
                tt = {}
                ok = True
                for assign in itertools.product((0, 1), repeat=nvars):
                    val = evaluate(t, labs, assign, iter(range(s)))
                    key = assign[:M]
                    if key in tt and tt[key] != val:
                        ok = False
                        break
                    tt[key] = val
                if not ok:
                    continue
                f = sum(tt[k] << (k[0] | (k[1] << 1)) for k in tt)
                F = sum(1 for v, _ in labs if v >= M)
                a[(s, f, nf)] = a.get((s, f, nf), 0) + 1
                recs.append((s, f, nf, F, s - F))
    L = {}
    for f in range(16):
        if f in (0, 15):
            L[f] = 0
        else:
            L[f] = min(s for (s, g, j) in a if g == f and j == 0)
    nmin = {f: a[(L[f], f, 0)] for f in range(16) if f not in (0, 15)}
    tau = {t: a.get((t, 15, t - 1), 0) for t in range(2, SMAX + 1)}
    assert all(tau[t] == a.get((t, 0, t - 1), 0) for t in tau), "duality"
    bad, checked = [], 0
    for f in range(16):
        if f in (0, 15):
            continue
        for s in range(L[f] + 2, SMAX + 1):
            j = s - 1 - L[f]
            nA = sum(1 for (ss, g, nf, F, R) in recs if ss == s and g == f and nf == j and F == j + 1 and R == L[f])
            nB = sum(1 for (ss, g, nf, F, R) in recs if ss == s and g == f and nf == j and F == j and R == L[f] + 1)
            pred = 4 * (2 * L[f] - 1) * nmin[f] * tau[s - L[f]]
            checked += 1
            if nA != pred:
                bad.append((s, f, nA, pred))
            print(f"s={s} f={f:2d} L={L[f]} #min={nmin[f]:2d} tau={tau[s-L[f]]:3d}  A={nA:5d} pred={pred:5d}  B={nB:5d}  lead={a[(s,f,j)]}")
    print("tau:", tau)
    print("type-A formula violations:", bad, "of", checked)


if __name__ == "__main__":
    main()
