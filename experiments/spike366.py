"""Spike 366 (pre-registered in SPIKE_366_REPORT.md): theta_nv(t) per optimizer from Spike 365's frozen trajectories.
  python -m experiments.spike366 analyse
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from cerp import loglin
from experiments import spike354 as S354

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike365_raw"
OUT = ROOT / "experiments" / "results" / "spike366.json"
SEEDS = 40
CK = tuple(100 * 2 ** k for k in range(9))
OPTS = ("gd", "adam", "adamw")


def theta_at(F, FIT, k):
    rows = S354.rows_for(8)
    for r in rows:
        idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cn = np.zeros(len(r["comps"]))
        for j in range(SEEDS):
            b = r["task"] * SEEDS + j
            g = int(F[k, b])
            if FIT[k, b] and g in idx:
                cn[idx[g]] += 1
        r["nets"] = cn.tolist()
    th = loglin.fit(S354.groups(rows, "TV"), 4)[0]
    return {"T": float(th[0]), "beta": float(th[1]), "kappa": float(th[2]), "theta_nv": float(th[3]),
            "fit_frac": float(FIT[k].mean()), "n_runs": float(sum(sum(r["nets"]) for r in rows))}


def ols(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); A = np.vstack([np.ones_like(x), x]).T
    c, *_ = np.linalg.lstsq(A, y, rcond=None); p = A @ c
    return float(c[0]), float(c[1]), float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def analyse():
    res = {}; i0 = CK.index(400)
    for opt in OPTS:
        D = np.load(RAW / f"{opt}.npz"); F, FIT = D["F"], D["FIT"]
        cells = {str(t): theta_at(F, FIT, k) for k, t in enumerate(CK)}
        th = [cells[str(t)]["theta_nv"] for t in CK[i0:]]
        a, b, r2 = ols(np.log(CK[i0:]), th)
        res[opt] = {"cells": cells, "a": a, "b": b, "r2": r2,
                    "gate_ok": all(cells[str(t)]["fit_frac"] >= 0.9 for t in CK[i0:])}
        print(opt, [round(x, 3) for x in th], round(b, 3), round(r2, 3), flush=True)
    th = lambda o, t: res[o]["cells"][str(t)]["theta_nv"]
    gap_end = th("gd", 25600) - th("adam", 25600); gap400 = th("gd", 400) - th("adam", 400)
    gate = all(res[o]["gate_ok"] for o in OPTS)
    v = {}
    v["H366.1"] = ("HELD" if gap_end >= 0.2 else ("BROKEN" if gap_end <= 0 else "NEITHER")) if gate else "NEITHER"
    v["H366.2"] = ("HELD" if all(res[o]["b"] > 0 and res[o]["r2"] >= 0.8 for o in ("gd", "adam"))
                   else ("BROKEN" if min(res["gd"]["b"], res["adam"]["b"]) <= 0 else "NEITHER")) if gate else "NEITHER"
    if gate and v["H366.1"] == "HELD":
        v["H366.3"] = "HELD" if gap400 >= 0.75 * gap_end else ("BROKEN" if gap400 <= 0.25 * gap_end else "NEITHER")
    else:
        v["H366.3"] = "NEITHER"
    bw, ba = res["adamw"]["b"], res["adam"]["b"]
    v["H366.4"] = ("HELD" if bw >= ba + 0.05 else ("BROKEN" if bw <= ba else "NEITHER")) if gate else "NEITHER"
    res.update(gap_25600=gap_end, gap_400=gap400, verdicts=v)
    OUT.write_text(json.dumps(res, indent=1))
    print(json.dumps({"gap_400": gap400, "gap_25600": gap_end, "b": {o: res[o]["b"] for o in OPTS},
                      "r2": {o: res[o]["r2"] for o in OPTS}, "verdicts": v}, indent=1))


if __name__ == "__main__":
    analyse()
