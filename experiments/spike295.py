"""Spike 295: m-independence of the inert-support bounds (Theorem 4').

Reuses the frozen enumeration of experiments/spike294.py unchanged.
python -m experiments.spike295 run   -> experiments/results/spike295.json
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

from experiments.spike294 import lift_info, tables

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike295.json"
CONFIGS = {"D": (1, 3, 5), "E": (2, 2, 4)}  # name: (W, m, u_max)
CUT_SECONDS = 1800


def run_one(W, m, u):
    R = 1 << (m + u)
    T, msupp, ml1 = tables(W, m, u)
    lifted = lift_info(T, m, R)
    a_new = W - 1
    a_max = int(ml1[lifted].max()) if lifted.any() else None
    M = None
    pairs = 0
    for k in range(u, -1, -1):
        Tk = T[np.nonzero(msupp >= k)[0]]
        found = False
        for i in range(len(Tk)):
            A = Tk[i:] & Tk[i]
            pairs += len(A)
            if lift_info(A, m, R).any():
                found = True
                break
        if found:
            M = k
            break
    return {"W": W, "m": m, "u": u, "n_tables": int(len(T)), "n_lifted_tables": int(lifted.sum()),
            "a_bound_new": a_new, "a_bound_old": m * W - 1, "a_max_l1": a_max,
            "a_violations": int((ml1[lifted] > a_new).sum()),
            "b_bound_new": 2 * W - 1, "b_bound_old": 2 * m * W - 1, "M": M, "pairs_checked": pairs,
            "b_violation": (M is not None and M > 2 * W - 1)}


def run():
    res, cuts = [], {}
    for name, (W, m, umax) in CONFIGS.items():
        for u in range(1, umax + 1):
            t0 = time.time()
            r = run_one(W, m, u)
            r["config"] = name; r["seconds"] = round(time.time() - t0, 1)
            res.append(r)
            print(json.dumps(r), flush=True)
            if r["seconds"] > CUT_SECONDS and u < umax:
                cuts[name] = u
                break
    h1 = "BROKEN" if any(r["b_violation"] for r in res) else "HELD"
    h2 = "BROKEN" if any(r["a_violations"] for r in res) else "HELD"
    E = [r for r in res if r["config"] == "E"]
    ME = E[-1]["M"] if E else None
    h3 = "NO VERDICT" if ME is None or E[-1]["u"] != 4 else "HELD" if ME >= 3 else "BROKEN" if ME <= 1 else "NEITHER"
    out = {"configs": CONFIGS, "cuts": cuts, "results": res, "M_configE_u4": ME,
           "verdicts": {"H295.1": h1, "H295.2": h2, "H295.3": h3}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out["verdicts"]))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
