"""Spike 345: does one coordinate-wise input gate make a trained MLP ignore irrelevant inputs? (razor law, practical)

Data: (a) sklearn breast cancer (30 features, 60 training points); (b) sklearn digits 3 vs 8 (64 pixel features,
standardised, 100 training points).  u = 0 or 300 added N(0,1) noise features.  6 splits x 3 inits.
Models (ReLU, hidden width 32, logistic loss, full-batch gradient descent with momentum 0.9, lr 0.05, 3000 steps,
L2 weight decay lam = 1e-3 on all weights):
  M1 dense:  x -> relu(W1 x + b1) -> w2
  M2 dense2: x -> relu(W1 x + b1) -> relu(W2 h + b2) -> w3          (deeper dense; Proposition 21 predicts no change)
  M3 gate1:  x -> s * x -> M1                                       (one diagonal factor)
  M4 gate2:  x -> s1 * s2 * x -> M1                                 (two diagonal factors)
Measured: test accuracy; noise share = sum over noise inputs of ||effective first-layer column||^2 / total.
usage: python -m experiments.spike345 check | run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np

RES = Path(__file__).resolve().parent / "results" / "spike345.json"
MODELS = ["dense", "dense2", "gate1", "gate2"]; US = [0, 300]; SPLITS = 6; INITS = 3
H, LR, MOM, STEPS, LAM = 32, 0.05, 0.9, 3000, 1e-3


def dataset(name):
    from sklearn.datasets import load_breast_cancer, load_digits
    if name == "cancer":
        X, y = load_breast_cancer(return_X_y=True); ntr = 60
    else:
        X, y = load_digits(return_X_y=True); keep = (y == 3) | (y == 8); X, y = X[keep], (y[keep] == 3).astype(int); ntr = 100
    sd = X.std(0); sd[sd == 0] = 1
    return (X - X.mean(0)) / sd, y.astype(float), ntr


def init(model, d, rng):
    P = {"W1": rng.standard_normal((H, d)) * np.sqrt(2 / d), "b1": np.zeros(H)}
    if model == "dense2":
        P["W2"] = rng.standard_normal((H, H)) * np.sqrt(2 / H); P["b2"] = np.zeros(H)
    P["w"] = rng.standard_normal(H) / np.sqrt(H); P["c"] = np.zeros(1)
    if model == "gate1":
        P["s1"] = np.ones(d)
    if model == "gate2":
        P["s1"] = np.ones(d); P["s2"] = np.ones(d)
    return P


def gate(model, P):
    if model == "gate1":
        return P["s1"]
    if model == "gate2":
        return P["s1"] * P["s2"]
    return None


def forward_backward(model, P, X, y):
    g = gate(model, P)
    Xg = X * g if g is not None else X
    z1 = Xg @ P["W1"].T + P["b1"]; h1 = np.maximum(z1, 0)
    if model == "dense2":
        z2 = h1 @ P["W2"].T + P["b2"]; h2 = np.maximum(z2, 0); top = h2
    else:
        top = h1
    out = top @ P["w"] + P["c"][0]
    p = 1 / (1 + np.exp(-np.clip(out, -50, 50)))
    n = len(y); dout = (p - y) / n
    G = {"w": top.T @ dout, "c": np.array([dout.sum()])}
    dtop = np.outer(dout, P["w"])
    if model == "dense2":
        dz2 = dtop * (z2 > 0); G["W2"] = dz2.T @ h1; G["b2"] = dz2.sum(0); dh1 = dz2 @ P["W2"]
    else:
        dh1 = dtop
    dz1 = dh1 * (z1 > 0)
    G["W1"] = dz1.T @ Xg; G["b1"] = dz1.sum(0)
    if g is not None:
        dXg = dz1 @ P["W1"]; dg = (dXg * X).sum(0)
        if model == "gate1":
            G["s1"] = dg
        else:
            G["s1"] = dg * P["s2"]; G["s2"] = dg * P["s1"]
    return G


def train(model, X, y, rng):
    P = init(model, X.shape[1], rng); Vel = {k: np.zeros_like(v) for k, v in P.items()}
    for _ in range(STEPS):
        G = forward_backward(model, P, X, y)
        for k in P:
            reg = LAM * P[k] if k not in ("b1", "b2", "c") else 0.0
            Vel[k] = MOM * Vel[k] + G[k] + reg
            P[k] = P[k] - LR * Vel[k]
    return P


def predict(model, P, X):
    g = gate(model, P); Xg = X * g if g is not None else X
    h = np.maximum(Xg @ P["W1"].T + P["b1"], 0)
    if model == "dense2":
        h = np.maximum(h @ P["W2"].T + P["b2"], 0)
    return (h @ P["w"] + P["c"][0]) > 0


def noise_share(model, P, d0):
    g = gate(model, P)
    Weff = P["W1"] * g[None, :] if g is not None else P["W1"]
    col = (Weff ** 2).sum(0)
    return float(col[d0:].sum() / col.sum())


def cell(dname, model, u):
    X0, y, ntr = dataset(dname); acc, sh = [], []
    for s in range(SPLITS):
        rng = np.random.default_rng(345_000 + s)
        X = np.hstack([X0, rng.standard_normal((X0.shape[0], u))])
        idx = rng.permutation(len(y)); tr, te = idx[:ntr], idx[ntr:]
        for i in range(INITS):
            P = train(model, X[tr], y[tr], np.random.default_rng(345_100 + 10 * s + i))
            acc.append(float(np.mean(predict(model, P, X[te]) == (y[te] > 0.5))))
            sh.append(noise_share(model, P, X0.shape[1]) if u else 0.0)
    return acc, sh


def check():
    import time
    X0, y, ntr = dataset("digits")
    rng = np.random.default_rng(0)
    X = np.hstack([X0, rng.standard_normal((X0.shape[0], 30))])
    for model in MODELS:
        P = init(model, X.shape[1], np.random.default_rng(1))
        # finite-difference gradient check on 3 random coordinates of W1 (and s1 if present)
        G = forward_backward(model, P, X[:50], y[:50])
        def loss(P):
            g = gate(model, P); Xg = X[:50] * g if g is not None else X[:50]
            h = np.maximum(Xg @ P["W1"].T + P["b1"], 0)
            if model == "dense2":
                h = np.maximum(h @ P["W2"].T + P["b2"], 0)
            o = h @ P["w"] + P["c"][0]
            return float(np.mean(np.log1p(np.exp(-o)) * y[:50] + np.log1p(np.exp(o)) * (1 - y[:50])))
        errs = []
        for key in ["W1"] + (["s1"] if "s1" in P else []) + (["s2"] if "s2" in P else []):
            for _ in range(3):
                idx = tuple(np.random.default_rng(len(errs)).integers(0, n) for n in P[key].shape)
                e = 1e-6; P[key][idx] += e; lp = loss(P); P[key][idx] -= 2 * e; lm = loss(P); P[key][idx] += e
                errs.append(abs((lp - lm) / (2 * e) - G[key][idx]))
        t0 = time.time(); train(model, X[:ntr], y[:ntr], np.random.default_rng(2))
        print(model, "max grad err", max(errs), "train sec", round(time.time() - t0, 2))


def run():
    res = {"cells": {}}
    for dname in ["cancer", "digits"]:
        for u in US:
            for model in MODELS:
                a, s = cell(dname, model, u)
                res["cells"][f"{dname}_{model}_{u}"] = {"acc": a, "noise_share": s}
                print(dname, model, u, np.mean(a), np.mean(s), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    m = lambda d, k, u, f: float(np.mean(c[f"{d}_{k}_{u}"][f]))
    v1 = v2 = v3 = True; tab = {}
    for d in ["cancer", "digits"]:
        a = {k: m(d, k, 300, "acc") for k in MODELS}; s = {k: m(d, k, 300, "noise_share") for k in MODELS}
        tab[d] = {"acc300": a, "share300": s, "acc0": {k: m(d, k, 0, "acc") for k in MODELS}}
        v1 &= s["dense"] > s["gate1"] > s["gate2"]
        v2 &= a["gate1"] > a["dense"] and a["gate2"] > a["dense"]
        v3 &= abs(a["dense2"] - a["dense"]) <= 0.02 and abs(s["dense2"] - s["dense"]) <= 0.05
    v = {"H345.1": v1, "H345.2": v2, "H345.3": v3}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, table=tab)
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"verdicts": v, "table": tab}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
