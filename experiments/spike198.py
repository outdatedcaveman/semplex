"""Spike 198 (pre-registered in SPIKE_198_REPORT.md): the flow law prospectively at n = 10 (reuses Spike 192's code).

  python -m experiments.spike198 predict | nets | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import pearsonr

from experiments import spike36 as S36
from experiments import spike185 as S185
from experiments import spike192 as S192

ROOT = pathlib.Path(__file__).resolve().parent.parent
S192.N = 10
S192.CELLS = [("n10_s80", a, m) for m in (16, 32) for a in ("tanh", "relu")]
S192.RAW = ROOT / "experiments" / "results" / "spike198_raw"
S192.OUT = ROOT / "experiments" / "results" / "spike198.json"


def occam_kernel(a, TK, occ):
    Th = S36.ntk(10, a, samples=100_000); out = []
    for (f, c), o in zip(TK, occ):
        kp = S36.kpred(Th, 10, f, c); pm = np.array(o["p"], float)
        out.append((kp, np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))))
    return out


S192.occam_kernel = occam_kernel


def analyse():
    P = json.loads((S192.RAW / "predictions.json").read_text()); cells = {}; pp, aa = [], []
    for cell, a, m in S192.CELLS:
        key = f"{cell}_{a}_m{m}"; TK, occ = S192.cell_tasks(cell); ok = occam_kernel(a, TK, occ); D = json.loads((S192.RAW / f"nets_{key}.json").read_text())
        fr, per = S185.actual(10, a, TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
        cells[key] = {"predicted": P[key]["predicted_fraction"], "actual": fr, "abs_err": abs(P[key]["predicted_fraction"] - fr), "fit": float(np.mean(D["fit"]))}
        for (pd, ps), (d, s) in zip(P[key]["per_task"], per):
            if pd >= 3 and d >= 3:
                pp.append(ps / pd); aa.append(s / d)
    fe = [v["abs_err"] for v in cells.values()]; r = float(pearsonr(pp, aa)[0])
    v = {"H198.1": "HELD" if sum(e <= 0.03 for e in fe) >= 3 else "BROKEN" if sum(e >= 0.10 for e in fe) >= 2 else "NEITHER",
         "H198.2": "HELD" if r >= 0.6 else "BROKEN" if r <= 0.2 else "NEITHER"}
    res = {"cells": cells, "per_task_r": r, "n_tasks_r": len(pp), "verdicts": v}
    S192.OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"predict": S192.predict, "nets": S192.nets, "analyse": analyse}[sys.argv[1]]()
