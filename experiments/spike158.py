"""Spike 158 (pre-registered in SPIKE_158_REPORT.md): sparse XOR, d = 16, 400 samples; Spike 156's protocol.

  python -m experiments.spike158 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike154 as S154
from experiments import spike156 as S156

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike158_raw"
OUT = ROOT / "experiments" / "results" / "spike158.json"
NT, D, NTR, NTE = 20, 16, 400, 400


def tasks():
    T = []
    for t in range(NT):
        rng = np.random.default_rng(15_800 + t); i, j = rng.choice(D, 2, replace=False)
        X = rng.normal(0, np.sqrt(6 / D), (NTR + NTE, D)); y = (X[:, i] * X[:, j] > 0).astype(float)
        T.append({"pair": [int(i), int(j)], "Xtr": X[:NTR], "ytr": y[:NTR], "Xte": X[NTR:], "yte": y[NTR:]})
    return T


def run():
    RAW.mkdir(parents=True, exist_ok=True); rows = []
    for t, task in enumerate(tasks()):
        fn, on = S154.nets(task, 15_850 + t); ff, of = S154.flow(task, 15_860 + t); kp = S154.kernel_pred(task)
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
    S156.RAW, S156.OUT = RAW, OUT
    S156.analyse()
    res = json.loads(OUT.read_text()); res["verdicts"] = {k.replace("H156", "H158"): v for k, v in res["verdicts"].items()}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res["verdicts"]))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
