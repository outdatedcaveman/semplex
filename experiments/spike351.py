"""Spike 351 (pre-registered in SPIKE_351_REPORT.md): the weight-decay depth effect on Spike 347's four datasets,
and an RDZ-style dead-zone loss (Anselmi, arXiv:2611.38168) against CE.

Data, noise features and splits exactly as Spike 347 (same seeds), u = 1000.  Linear models on [1, x]:
depth1 (theta = w), diag2 (theta_j = w_j1 w_j2), diag3 (theta_j = prod of 3).  Full-batch GD from N(0,1), lr 0.05,
8000 steps, 1 init per split.  Cells: CE with lam in {0, 1e-2}; RDZ-style loss with lam = 1e-2.
RDZ-style loss: CE whose gradient is switched off once y*tanh(z) >= 0.98 (a dead zone beyond margin atanh(0.98)).
Recorded: test accuracy and the noise share of ||theta||^2 (coordinates of the 1000 noise features).
usage: python -m experiments.spike351 check | run | analyse
"""
import json, sys, time
from pathlib import Path
import numpy as np
from experiments.spike347 import dataset, DATA, SPLITS

RES = Path(__file__).resolve().parent / "results" / "spike351.json"
R347 = Path(__file__).resolve().parent / "results" / "spike347.json"
U, STEPS, LR = 1000, 8000, 0.05
MODELS = {"depth1": 1, "diag2": 2, "diag3": 3}
CELLS = [("ce", 0.0), ("ce", 1e-2), ("rdz", 1e-2)]
ZCAP = float(np.arctanh(0.98))


def train(L, loss, lam, X, y, rng):
    d = X.shape[1]; P = rng.standard_normal((d, L))
    for _ in range(STEPS):
        th = np.prod(P, axis=1); z = y * (X @ th)
        r = 1 / (1 + np.exp(np.clip(z, -50, 50)))
        if loss == "rdz":
            r = r * (z < ZCAP)
        g = -(X * (y * r)[:, None]).mean(0)
        if L == 1:
            G = g[:, None]
        else:
            G = np.stack([g * np.prod(np.delete(P, l, axis=1), axis=1) for l in range(L)], axis=1)
        P = P - LR * (G + 2 * lam * P)
    return np.prod(P, axis=1)


def one(dname, s, mname, loss, lam):
    X0, y01, ntr = dataset(dname); y = 2 * y01 - 1
    rng = np.random.default_rng(347_000 + s)                      # Spike 347's noise and split, exactly
    X = np.hstack([X0, rng.standard_normal((X0.shape[0], U))])
    idx = rng.permutation(len(y)); tr, te = idx[:ntr], idx[ntr:]
    nreal = 1 + X0.shape[1]; Xb = np.hstack([np.ones((len(y), 1)), X])
    th = train(MODELS[mname], loss, lam, Xb[tr], y[tr], np.random.default_rng(351_000 + 10 * s))
    acc = float(np.mean(np.sign(Xb[te] @ th) == y[te])); sh = float((th[nreal:] ** 2).sum() / (th ** 2).sum())
    tracc = float(np.mean(np.sign(Xb[tr] @ th) == y[tr]))
    return acc, sh, tracc


def check():
    t0 = time.time(); a = one("digits", 0, "diag3", "rdz", 1e-2)
    print(json.dumps({"seconds": time.time() - t0, "acc_share_train": a}, indent=1))


def run():
    res = {"cells": {}}
    for dname in DATA:
        for mname in MODELS:
            for loss, lam in CELLS:
                k = f"{dname}_{mname}_{loss}_{lam}"; out = [one(dname, s, mname, loss, lam) for s in range(SPLITS)]
                res["cells"][k] = {"acc": [o[0] for o in out], "share": [o[1] for o in out], "train_acc": [o[2] for o in out]}
                print(k, np.mean([o[0] for o in out]), np.mean([o[1] for o in out]), np.mean([o[2] for o in out]), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    av = lambda m, lo, la, f: float(np.mean([np.mean(c[f"{d}_{m}_{lo}_{la}"][f]) for d in DATA]))
    A = {f"{m}_{lo}_{la}": av(m, lo, la, "acc") for m in MODELS for lo, la in CELLS}
    S = {f"{m}_{lo}_{la}": av(m, lo, la, "share") for m in MODELS for lo, la in CELLS}
    l1 = float(np.mean([np.mean(json.loads(R347.read_text())["cells"][f"{d}_1000"]["l1logit"]) for d in DATA]))
    a = lambda m, lo="ce", la=0.01: A[f"{m}_{lo}_{la}"]; s = lambda m, lo="ce", la=0.01: S[f"{m}_{lo}_{la}"]
    v1 = (a("diag3") > a("diag2") > a("depth1")) and (s("diag3") < s("diag2") < s("depth1"))
    d2 = a("diag2") - a("diag2", "ce", 0.0)
    up = [s(m, "rdz") > s(m) for m in MODELS]
    v = {"H351.1": "HELD" if v1 else "BROKEN",
         "H351.2": "HELD" if d2 >= 0.05 else ("BROKEN" if d2 <= 0 else "NEITHER"),
         "H351.3": "HELD" if all(up) else ("BROKEN" if not any(up) else "NEITHER"),
         "H351.4": "HELD" if a("diag3") >= l1 - 0.01 else ("BROKEN" if a("diag3") < l1 - 0.03 else "NEITHER")}
    res.update(verdicts=v, acc=A, share=S, l1logit_347=l1, d2=d2)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "acc", "share", "l1logit_347", "d2"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
