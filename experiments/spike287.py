"""Spike 287: Katkova-Vishnyakova ratio check behind the Hurwitz stability of program counts.

python -m experiments.spike287 run   -> experiments/results/spike287.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike287.json"
SRC = {"and_or_m2": "spike274.json", "and_or_m3": "spike278.json", "and_xor_m2": "spike286.json"}
BETA = 0.4655
u = sp.Symbol("u")


def run():
    rows = []
    for tag, fn in SRC.items():
        for r in json.loads((ROOT / "experiments" / "results" / fn).read_text())["rows"]:
            P = sp.Poly(sp.sympify(r["poly_u"]), u)
            if P.degree() < 1:
                continue
            a = [int(c) for c in reversed(P.all_coeffs())]   # a_0 .. a_d
            rts = np.roots([float(c) for c in P.all_coeffs()])
            row = {"src": tag, "s": r["s"], "f": r["f"], "deg": P.degree(), "max_re": float(rts.real.max())}
            if P.degree() >= 3 and all(x > 0 for x in a):
                row["rho_max"] = max(a[k - 1] * a[k + 2] / (a[k] * a[k + 1]) for k in range(1, len(a) - 2))
            rows.append(row)
    kv = [r for r in rows if "rho_max" in r]
    fail = [r for r in kv if r["rho_max"] > BETA]
    frac = len(fail) / len(kv)
    v1 = "HELD" if not fail else ("BROKEN" if frac >= 0.10 else "NEITHER")
    xor = [r for r in rows if r["src"] == "and_xor_m2"]
    xbad = [r for r in xor if r["max_re"] >= 0]
    v2 = "HELD" if not xbad else ("BROKEN" if len(xbad) / len(xor) >= 0.01 else "NEITHER")
    andor = [r for r in rows if r["src"] != "and_xor_m2"]
    low = sum(1 for r in andor if r["deg"] <= 2)
    rh = [r["rho_max"] for r in kv]
    out = {"n_polys": len(rows), "n_deg_ge3": len(kv), "kv_fail": len(fail), "frac_kv_fail": frac,
           "rho_max_quantiles": {q: float(np.quantile(rh, q)) for q in (0.0, 0.5, 0.9, 1.0)},
           "andor_deg_le2_share": low / len(andor), "xor_polys": len(xor), "xor_nonhurwitz": len(xbad),
           "xor_max_re": max(r["max_re"] for r in xor), "rows": rows,
           "verdicts": {"H287.1": v1, "H287.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
