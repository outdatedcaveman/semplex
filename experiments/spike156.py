"""Spike 156 (pre-registered in SPIKE_156_REPORT.md): sparse XOR in Gaussian noise; nets vs flow vs kernel (Spike 154's functions).

  python -m experiments.spike156 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike154 as S154

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike156_raw"
OUT = ROOT / "experiments" / "results" / "spike156.json"
NT, D, NTR, NTE = 20, 10, 60, 400


def tasks():
    T = []
    for t in range(NT):
        rng = np.random.default_rng(15_600 + t); i, j = rng.choice(D, 2, replace=False)
        X = rng.normal(0, np.sqrt(0.6), (NTR + NTE, D)); y = (X[:, i] * X[:, j] > 0).astype(float)
        T.append({"pair": [int(i), int(j)], "Xtr": X[:NTR], "ytr": y[:NTR], "Xte": X[NTR:], "yte": y[NTR:]})
    return T


def run():
    RAW.mkdir(parents=True, exist_ok=True); rows = []
    for t, task in enumerate(tasks()):
        fn, on = S154.nets(task, 15_650 + t); ff, of = S154.flow(task, 15_660 + t); kp = S154.kernel_pred(task)
        N = on[fn]
        if len(N) < 6 or not ff.any():
            rows.append({"task": t, "valid": False, "net_fit": float(fn.mean()), "flow_fit": float(ff.mean())}); continue
        fm = of[ff].mean(0) > 0.5; yte = task["yte"].astype(bool)
        rows.append({"task": t, "valid": True, "net_fit": float(fn.mean()), "flow_fit": float(ff.mean()),
                     "flow": float((N == fm).mean()), "kernel": float((N == kp).mean()),
                     "ceiling": float(np.mean([(N[j] == (np.delete(N, j, 0)[:5].mean(0) > 0.5)).mean() for j in range(5)])),
                     "net_acc": float((N == yte).mean()), "flow_acc": float((fm == yte).mean()), "kernel_acc": float((kp == yte).mean())})
        print(t, {k: round(v, 3) for k, v in rows[-1].items() if isinstance(v, float)}, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r["valid"]]
    m = lambda k: float(np.mean([r[k] for r in R]))
    res = {"n_valid": len(R), **{k: m(k) for k in ("flow", "kernel", "ceiling", "net_acc", "flow_acc", "kernel_acc", "net_fit", "flow_fit")}}
    q = float(np.mean([r["flow"] / r["ceiling"] for r in R])); d = float(np.mean([r["flow"] - r["kernel"] for r in R]))
    w = float(np.mean([r["flow"] > r["kernel"] for r in R])); res.update({"flow_over_ceiling": q, "flow_minus_kernel": d, "share_flow_gt_kernel": w})
    v = {"H156.1": "HELD" if q >= 0.98 else "BROKEN" if q <= 0.93 else "NEITHER"}
    if res["net_acc"] - res["kernel_acc"] < 0.05:
        v["H156.2"] = v["H156.3"] = "NO VERDICT"
    else:
        v["H156.2"] = "HELD" if d >= 0.05 else "BROKEN" if d <= 0 else "NEITHER"
        v["H156.3"] = "HELD" if w >= 0.8 else "BROKEN" if w <= 0.5 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
