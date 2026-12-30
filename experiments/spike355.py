"""Spike 355 (pre-registered in SPIKE_355_REPORT.md): weight-decay sweep per depth; does the optimal lambda fall with
depth, and does depth 3 match or beat depth 2 once lambda is tuned?

Reuses Spike 351's training (imported unchanged): Spike 347's four datasets, its noise (u = 1000) and splits; linear
depth1 / diag2 / diag3; CE; GD from N(0,1), lr 0.05, 8000 steps.  lambda in {1e-3, 3e-3, 1e-2, 3e-2, 1e-1}.
usage: python -m experiments.spike355 run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np
from experiments.spike351 import one, MODELS
from experiments.spike347 import DATA, SPLITS

RES = Path(__file__).resolve().parent / "results" / "spike355.json"
LAMS = (1e-3, 3e-3, 1e-2, 3e-2, 1e-1)


def run():
    res = {"cells": {}}
    for lam in LAMS:
        for m in MODELS:
            for d in DATA:
                out = [one(d, s, m, "ce", lam) for s in range(SPLITS)]
                res["cells"][f"{d}_{m}_{lam}"] = {"acc": [o[0] for o in out], "share": [o[1] for o in out], "train_acc": [o[2] for o in out]}
            print(lam, m, np.mean([np.mean(res["cells"][f"{d}_{m}_{lam}"]["acc"]) for d in DATA]), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    av = lambda m, lam, f: float(np.mean([np.mean(c[f"{d}_{m}_{lam}"][f]) for d in DATA]))
    acc = {m: {str(l): av(m, l, "acc") for l in LAMS} for m in MODELS}
    sh = {m: {str(l): av(m, l, "share") for l in LAMS} for m in MODELS}
    best = {m: max(LAMS, key=lambda l: acc[m][str(l)]) for m in MODELS}
    A = {m: acc[m][str(best[m])] for m in MODELS}; S = {m: sh[m][str(best[m])] for m in MODELS}
    v1 = A["diag3"] >= A["diag2"] - 0.005 and A["diag2"] > A["depth1"] + 0.05
    v2 = best["depth1"] >= best["diag2"] >= best["diag3"] and best["diag3"] < best["depth1"]
    v2b = best["diag3"] > best["depth1"]
    v3 = S["diag3"] < S["diag2"] < S["depth1"]
    res.update(acc=acc, share=sh, best_lambda={m: best[m] for m in MODELS}, best_acc=A, best_share=S,
               verdicts={"H355.1": "HELD" if v1 else "BROKEN", "H355.2": "HELD" if v2 else ("BROKEN" if v2b else "NEITHER"),
                         "H355.3": "HELD" if v3 else "BROKEN"})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "best_lambda", "best_acc", "best_share"]}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
