"""Spike 342 (training front; basin switch): does gradient descent show the razor law's depth pattern?

Same data, splits and noise features as Spikes 337/341 (breast cancer, 60 training points, u in {0, 300}).
Logistic loss, full-batch gradient descent, no weight decay, from N(0,1) initialisation (5 inits per split).
Models: depth 1 (theta = w); diagonal depth 2 and 3 (theta_j = prod_l w_jl); dense depth 2 (theta = W^T a, width 8,
W and a scaled by 1/sqrt(fan-in) at init).  Measured at the end: noise share of ||theta||^2 and test accuracy.
usage: python -m experiments.spike342 run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np
from experiments.spike337 import data, NTRAIN

RES = Path(__file__).resolve().parent / "results" / "spike342.json"
MODELS = ["depth1", "diag2", "diag3", "dense2"]; US = [0, 300]; SPLITS = 6; INITS = 5
STEPS, LR = 4000, 0.05


def theta_of(model, P):
    if model == "depth1":
        return P[0]
    if model in ("diag2", "diag3"):
        return np.prod(P[0], axis=1)
    W, a = P
    return W.T @ a


def train(model, X, y, rng):
    d = X.shape[1]
    if model == "depth1":
        P = [rng.standard_normal(d)]
    elif model == "diag2":
        P = [rng.standard_normal((d, 2))]
    elif model == "diag3":
        P = [rng.standard_normal((d, 3))]
    else:
        P = [rng.standard_normal((8, d)), rng.standard_normal(8) / np.sqrt(8)]
    for _ in range(STEPS):
        th = theta_of(model, P)
        z = y * (X @ th)
        g_th = -(X * (y / (1 + np.exp(np.clip(z, -50, 50))))[:, None]).mean(0)   # d loss / d theta
        if model == "depth1":
            P[0] -= LR * g_th
        elif model.startswith("diag"):
            Wd = P[0]; L = Wd.shape[1]
            grads = np.empty_like(Wd)
            for l in range(L):
                others = np.prod(np.delete(Wd, l, axis=1), axis=1)
                grads[:, l] = g_th * others
            P[0] = Wd - LR * grads
        else:
            W, a = P
            gW = np.outer(a, g_th); ga = W @ g_th
            P = [W - LR * gW, a - LR * ga]
    return theta_of(model, P)


def run():
    X0, y = data(); res = {"cells": {}}
    for u in US:
        for model in MODELS:
            acc, sh = [], []
            for s in range(SPLITS):
                rng = np.random.default_rng(10_000 + s)
                noise = rng.standard_normal((X0.shape[0], u))
                Xf = np.hstack([np.ones((X0.shape[0], 1)), X0, noise])
                idx = rng.permutation(X0.shape[0]); tr, te = idx[:NTRAIN], idx[NTRAIN:]
                for i in range(INITS):
                    th = train(model, Xf[tr], y[tr], np.random.default_rng(342_000 + 100 * s + i))
                    acc.append(float(np.mean(np.sign(Xf[te] @ th) == y[te])))
                    sh.append(float((th[31:] ** 2).sum() / (th ** 2).sum()))
            res["cells"][f"{model}_{u}"] = {"acc": acc, "noise_share": sh}
            print(model, u, np.mean(acc), np.mean(sh), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    m = lambda k, f: float(np.mean(c[k][f]))
    sh = {k: m(f"{k}_300", "noise_share") for k in MODELS}; acc = {k: m(f"{k}_300", "acc") for k in MODELS}
    v = {"H342.1": sh["depth1"] > sh["diag2"] > sh["diag3"],
         "H342.2": acc["diag3"] > acc["diag2"] > acc["depth1"],
         "H342.3": abs(sh["dense2"] - sh["depth1"]) <= 0.05 and abs(acc["dense2"] - acc["depth1"]) <= 0.01}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, share300=sh, acc300=acc, acc0={k: m(f"{k}_0", "acc") for k in MODELS})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "share300", "acc300", "acc0"]}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
