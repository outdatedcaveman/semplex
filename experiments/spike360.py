"""Spike 360 (pre-registered in SPIKE_360_REPORT.md): is depth 3's shortfall (Spikes 351, 355) an optimisation limit?
Train 4x longer (32000 steps).  A verbatim copy of Spike 351's train/one with the step count as a parameter; Spike 347's
datasets, noise (u = 1000) and splits; CE; lr 0.05; lambda in {0.01, 0.03} (diag3's and diag2's best in Spike 355).
  python -m experiments.spike360 run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np
from experiments.spike347 import dataset, DATA, SPLITS

RES = Path(__file__).resolve().parent / "results" / "spike360.json"
R355 = Path(__file__).resolve().parent / "results" / "spike355.json"
U, LR, STEPS = 1000, 0.05, 32000
MODELS = {"diag2": 2, "diag3": 3}; LAMS = (0.01, 0.03)


def train(L, lam, X, y, rng, steps):
    d = X.shape[1]; P = rng.standard_normal((d, L))
    for _ in range(steps):
        th = np.prod(P, axis=1); z = y * (X @ th)
        r = 1 / (1 + np.exp(np.clip(z, -50, 50)))
        g = -(X * (y * r)[:, None]).mean(0)
        G = np.stack([g * np.prod(np.delete(P, l, axis=1), axis=1) for l in range(L)], axis=1)
        P = P - LR * (G + 2 * lam * P)
    return np.prod(P, axis=1)


def one(dname, s, mname, lam, steps):
    X0, y01, ntr = dataset(dname); y = 2 * y01 - 1
    rng = np.random.default_rng(347_000 + s)
    X = np.hstack([X0, rng.standard_normal((X0.shape[0], U))])
    idx = rng.permutation(len(y)); tr, te = idx[:ntr], idx[ntr:]
    nreal = 1 + X0.shape[1]; Xb = np.hstack([np.ones((len(y), 1)), X])
    th = train(MODELS[mname], lam, Xb[tr], y[tr], np.random.default_rng(351_000 + 10 * s), steps)
    return (float(np.mean(np.sign(Xb[te] @ th) == y[te])), float((th[nreal:] ** 2).sum() / (th ** 2).sum()),
            float(np.mean(np.sign(Xb[tr] @ th) == y[tr])))


def run():
    res = {"cells": {}}
    for lam in LAMS:
        for m in MODELS:
            for d in DATA:
                out = [one(d, s, m, lam, STEPS) for s in range(SPLITS)]
                res["cells"][f"{d}_{m}_{lam}"] = {"acc": [o[0] for o in out], "share": [o[1] for o in out], "train_acc": [o[2] for o in out]}
                print(lam, m, d, np.mean([o[0] for o in out]), np.mean([o[2] for o in out]), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]; r355 = json.loads(R355.read_text())["acc"]
    av = lambda m, lam, f: float(np.mean([np.mean(c[f"{d}_{m}_{lam}"][f]) for d in DATA]))
    acc = {m: {str(l): av(m, l, "acc") for l in LAMS} for m in MODELS}
    best = {m: max(acc[m].values()) for m in MODELS}
    blam3 = max(LAMS, key=lambda l: acc["diag3"][str(l)])
    tr3 = {d: float(np.mean(c[f"{d}_diag3_{blam3}"]["train_acc"])) for d in DATA}
    gain = acc["diag3"]["0.01"] - r355["diag3"]["0.01"]
    v = {"H360.1": "HELD" if best["diag3"] >= best["diag2"] - 0.005 else ("BROKEN" if best["diag3"] < best["diag2"] - 0.03 else "NEITHER"),
         "H360.2": "HELD" if min(tr3.values()) >= 0.99 else ("BROKEN" if min(tr3.values()) < 0.95 else "NEITHER"),
         "H360.3": "HELD" if gain >= 0.02 else ("BROKEN" if gain <= 0 else "NEITHER")}
    res.update(acc=acc, best=best, diag3_best_lambda=blam3, diag3_train_acc=tr3, gain_diag3_001_vs_8000=gain, verdicts=v)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "acc", "best", "diag3_train_acc", "gain_diag3_001_vs_8000"]}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
