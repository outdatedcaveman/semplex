"""Exhaustive check of the codimension theorem's corollary (research/CODIMENSION_THEOREM.md).

For m = 2 and s <= 5, enumerate And/Or formulas with canonical fresh variables and confirm:
  (1) the maximal number of distinct fresh variables is s - 1 - L(f) for s >= L(f) + 2;
  (2) every top-degree formula of a non-constant f has F in {j, j+1} fresh leaves,
      with R = L(f) when F = j+1 and R = L(f)+1 when F = j.
python research/codimension_theorem_check.py
"""
from __future__ import annotations

import itertools

M, SMAX = 2, 5


def shapes(n):
    if n == 1:
        yield "L"
        return
    for a in range(1, n):
        for l in shapes(a):
            for r in shapes(n - a):
                for g in "&|":
                    yield (g, l, r)


def labelings(s):
    def rec(pos, k, acc):
        if pos == s:
            yield list(acc)
            return
        for v in range(M):
            for ng in (0, 1):
                yield from rec(pos + 1, k, acc + [(v, ng)])
        for j in range(k):
            for ng in (0, 1):
                yield from rec(pos + 1, k, acc + [(M + j, ng)])
        yield from rec(pos + 1, k + 1, acc + [(M + k, 0)])
    yield from rec(0, 0, [])


def evaluate(t, labs, assign, it):
    if t == "L":
        v, ng = labs[next(it)]
        return assign[v] ^ ng
    g, l, r = t
    a = evaluate(l, labs, assign, it)
    b = evaluate(r, labs, assign, it)
    return (a & b) if g == "&" else (a | b)


def main():
    best = {}       # (s, f) -> max j
    tops = {}       # (s, f) -> list of (F, R, j)
    seen_L = {}
    for s in range(1, SMAX + 1):
        for t in shapes(s):
            for labs in labelings(s):
                nvars = max(v for v, _ in labs) + 1
                nvars = max(nvars, M)
                nf = nvars - M
                f = None
                ok = True
                tt = {}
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
                R = s - F
                if nf == 0:
                    seen_L.setdefault(f, s)
                k = (s, f)
                if nf > best.get(k, -1):
                    best[k] = nf
                    tops[k] = []
                if nf == best[k]:
                    tops[k].append((F, R, nf))
    L = {f: (0 if f in (0, 15) else seen_L[f]) for f in range(16)}
    bad1 = [(s, f, j, s - 1 - L[f]) for (s, f), j in best.items() if s >= L[f] + 2 and j != s - 1 - L[f]]
    bad2 = []
    for (s, f), lst in tops.items():
        if f in (0, 15) or s < L[f] + 2:
            continue
        for F, R, j in lst:
            if not ((F == j + 1 and R == L[f]) or (F == j and R == L[f] + 1)):
                bad2.append((s, f, F, R, j))
    print("L:", L)
    print("degree-law violations:", bad1)
    print("corollary violations:", bad2[:10], "of", sum(len(v) for v in tops.values()), "top-degree formulas")


if __name__ == "__main__":
    main()
