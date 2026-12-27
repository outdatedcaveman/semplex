"""Spike 299: Theorem 9 and the sharp AND/XOR gadget law against the frozen counts of Spikes 286 and 288.

python -m experiments.spike299 analyse -> experiments/results/spike299.json
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
KMAX, RMAX = 4, 9


def lk_table(m):
    rows = 1 << m
    full = (1 << rows) - 1
    lit = set()
    for v in range(m):
        tt = sum(1 << x for x in range(rows) if (x >> v) & 1)
        lit |= {tt, full ^ tt}
    S = {}
    for k in range(KMAX + 1):
        for r in range(1, RMAX + 1):
            if r == 1:
                cur = set(lit)
            else:
                cur = set()
                for a in range(1, r):
                    for k1 in range(k + 1):
                        for g in S[(k1, a)]:
                            for h in S[(k - k1, r - a)]:
                                cur.add(g & h); cur.add(g ^ h)
            if k >= 1:
                cur |= {full ^ x for x in S[(k - 1, r)]}
                cur |= S[(k - 1, r)]
            S[(k, r)] = cur
    L = {}
    for k in range(KMAX + 1):
        for f in range(1 << rows):
            rs = [r for r in range(1, RMAX + 1) if f in S[(k, r)]]
            L[(k, f)] = min(rs) if rs else None
    return L, full


def sharp(s, f, L):
    best = None
    for k in range(KMAX + 1):
        Lk = L[(k, f)]
        if Lk is None or s < Lk + 2 * k:
            continue
        v = k + max(0, s - Lk - 2 * k - 1)
        best = v if best is None else max(best, v)
    return best


def analyse():
    out, viol, mism, total, attained = {}, [], [], 0, 0
    for m, spike in ((2, "spike286"), (3, "spike288")):
        L, full = lk_table(m)
        d = json.loads((RES / f"{spike}.json").read_text())
        Lx = {int(k): v for k, v in d["L_xor"].items()}
        sanity = [f for f in Lx if f not in (0, full) and L[(0, f)] != Lx[f]]
        for row in d["rows"]:
            s, f, deg = row["s"], row["f"], row["deg_u"]
            if f in (0, full):
                continue
            total += 1
            mu = min(L[(k, f)] + k for k in range(KMAX + 1) if L[(k, f)] is not None)
            ub = s - mu
            pred = sharp(s, f, L)
            if deg > ub:
                viol.append({"m": m, "s": s, "f": f, "deg": deg, "bound": ub})
            if deg == ub:
                attained += 1
            if pred != deg:
                mism.append({"m": m, "s": s, "f": f, "deg": deg, "sharp": pred, "bound": ub,
                             "L": [L[(k, f)] for k in range(KMAX + 1)]})
        out[f"m{m}"] = {"L0_vs_frozen_Lxor_mismatch": sanity}
    v1 = "BROKEN" if viol else "HELD"
    fr = len(mism) / total
    v2 = "HELD" if not mism else "BROKEN" if fr >= 0.05 else "NEITHER"
    res = {"sanity": out, "pairs": total, "theorem9_violations": viol, "theorem9_attained": attained,
           "sharp_mismatches": mism, "sharp_mismatch_fraction": fr, "verdicts": {"H299.1": v1, "H299.2": v2}}
    (RES / "spike299.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "sharp_mismatches"}, indent=1))
    print("mismatches:", len(mism)); [print(x) for x in mism[:25]]


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
