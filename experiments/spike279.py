"""Spike 279: real-rootedness and interlacing of program-count polynomials (CF3/CF4, RH form).

python -m experiments.spike279 run   -> experiments/results/spike279.json
Reads the frozen polynomials of Spike 274 (m = 2) and Spike 278 (m = 3).
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike279.json"
SRC = {"m2": ROOT / "experiments" / "results" / "spike274.json",
       "m3": ROOT / "experiments" / "results" / "spike278.json"}
u = sp.Symbol("u")


def roots_of(expr):
    P = sp.Poly(sp.sympify(expr), u)
    coeffs = [float(c) for c in P.all_coeffs()]
    r = np.roots(coeffs)
    tol = 1e-7 * (1 + np.abs(r))
    numeric_real = bool(np.all(np.abs(r.imag) <= tol))
    exact_real = None
    if not numeric_real or np.any(np.abs(r.imag) <= 1e3 * tol) and not numeric_real:
        pass
    # exact confirmation always (cheap for these degrees)
    nreal = len(sp.real_roots(P))
    exact_real = nreal == P.degree()
    return P.degree(), sorted(r.real.tolist()) if exact_real else r.tolist(), exact_real, numeric_real


def interlace(a, b):
    """a: d roots, b: d+1 roots, sorted ascending; b_0 <= a_0 <= b_1 <= ... <= a_{d-1} <= b_d."""
    if len(b) != len(a) + 1:
        return None
    eps = 1e-9
    for i in range(len(a)):
        if not (b[i] - eps <= a[i] <= b[i + 1] + eps):
            return False
    return True


def run():
    res = {}
    allpolys = []
    for tag, path in SRC.items():
        d = json.loads(path.read_text())
        polys = {}
        for r in d["rows"]:
            polys[(r["s"], r["f"])] = r["poly_u"]
        res[tag] = {}
        info = {}
        for (s, f), e in polys.items():
            deg, rts, ex, nu = roots_of(e)
            info[(s, f)] = (deg, rts, ex)
            if deg >= 2:
                allpolys.append((tag, s, f, ex, nu, max(rts) if ex else None))
        pairs, inter = 0, 0
        fails = []
        for (s, f), (deg, rts, ex) in info.items():
            nxt = info.get((s + 1, f))
            if nxt is None or not ex or not nxt[2] or deg < 1 or nxt[0] != deg + 1:
                continue
            pairs += 1
            ok = interlace(sorted(rts), sorted(nxt[1]))
            if ok:
                inter += 1
            else:
                fails.append((s, f))
        res[tag] = {"interlace_pairs": pairs, "interlacing": inter, "interlace_fail": fails[:20]}
    n = len(allpolys)
    nonreal = [(t, s, f) for t, s, f, ex, nu, mx in allpolys if not ex]
    disagree = sum(1 for t, s, f, ex, nu, mx in allpolys if ex != nu)
    maxroot = max(mx for *_, ex, nu, mx in allpolys if ex)
    frac_nonreal = len(nonreal) / n
    v1 = "HELD" if not nonreal else ("BROKEN" if frac_nonreal >= 0.05 else "NEITHER")
    P = sum(res[t]["interlace_pairs"] for t in res)
    I = sum(res[t]["interlacing"] for t in res)
    fi = I / P if P else None
    v2 = ("NO VERDICT" if fi is None else "HELD" if fi >= 0.95 else "BROKEN" if fi < 0.70 else "NEITHER")
    out = {"n_polys_deg_ge_2": n, "nonreal": nonreal[:50], "n_nonreal": len(nonreal), "frac_nonreal": frac_nonreal,
           "numeric_exact_disagreements": disagree, "max_real_root": maxroot,
           "interlace": res, "frac_interlace": fi,
           "verdicts": {"H279.1": v1, "H279.2": v2}}
    OUT.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: out[k] for k in ("n_polys_deg_ge_2", "n_nonreal", "frac_nonreal", "max_real_root",
                                          "frac_interlace", "verdicts")}, indent=1))
    print({t: (res[t]["interlace_pairs"], res[t]["interlacing"]) for t in res})


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
