"""Spike 284: zero locations of program counts: Hurwitz stability and drift (OC4).

python -m experiments.spike284 run   -> experiments/results/spike284.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike284.json"
SRC = {"m2": ROOT / "experiments" / "results" / "spike274.json",
       "m3": ROOT / "experiments" / "results" / "spike278.json"}
u = sp.Symbol("u")


def run():
    polys = []
    for tag, path in SRC.items():
        for r in json.loads(path.read_text())["rows"]:
            P = sp.Poly(sp.sympify(r["poly_u"]), u)
            if P.degree() < 1:
                continue
            rts = np.roots([float(c) for c in P.all_coeffs()])
            maxre = float(rts.real.max())
            theta = float(np.abs(np.angle(rts)).min())
            zero_check = None
            if abs(maxre) < 1e-9:
                zero_check = bool(P.eval(0) == 0)
            polys.append({"m": tag, "s": r["s"], "f": r["f"], "deg": P.degree(), "max_re": maxre,
                          "theta": theta, "zero_root_exact": zero_check,
                          "closest": [float(rts[np.argmin(np.abs(np.angle(rts)))].real),
                                      float(rts[np.argmin(np.abs(np.angle(rts)))].imag)]})
    n = len(polys)
    bad = [p for p in polys if p["max_re"] >= 0]
    frac = len(bad) / n
    v1 = "HELD" if not bad else ("BROKEN" if frac >= 0.01 else "NEITHER")
    mins = {}
    for p in polys:
        key = f'{p["m"]}_s{p["s"]}'
        mins[key] = min(mins.get(key, np.pi), p["theta"])
    t5, t7 = mins.get("m3_s5"), mins.get("m3_s7")
    v2 = "HELD" if t7 >= t5 - 0.1 else ("BROKEN" if t7 < t5 - 0.3 else "NEITHER")
    glob = min(polys, key=lambda p: p["theta"])
    out = {"n_polys": n, "n_nonhurwitz": len(bad), "frac_nonhurwitz": frac, "max_re_overall": max(p["max_re"] for p in polys),
           "min_theta_by_m_s": mins, "global_min_theta": glob, "polys": polys,
           "verdicts": {"H284.1": v1, "H284.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("n_polys", "n_nonhurwitz", "frac_nonhurwitz", "max_re_overall",
                                          "min_theta_by_m_s", "verdicts")}, indent=1))
    print("global min theta:", {k: glob[k] for k in ("m", "s", "f", "theta", "closest")})


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
