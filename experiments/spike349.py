"""Spike 349 (pre-registered in SPIKE_349_REPORT.md): is a margin-capped loss a razor knob, or does training
inherit its initialisation's geometry?

Same data, splits and noise features as Spikes 337/341/342 (breast cancer, 60 training points, u in {0, 300}).
Full-batch gradient descent from N(0,1) initialisation, lr 0.05, 8000 steps, 5 inits per split.
Models: depth1 (theta = w) and diag2 (theta_j = w_j1 * w_j2).  Losses: CE (logistic) and hinge (margin 1, capped).
Weight decay lam in {0, 1e-2} on the raw parameters.  Noise share of ||theta||^2 recorded at 1000, 2000, 4000, 8000.
usage: python -m experiments.spike349 check | run | analyse
"""
import json, sys, time
from pathlib import Path
import numpy as np
from experiments.spike337 import data, NTRAIN

RES = Path(__file__).resolve().parent / "results" / "spike349.json"
MODELS = ["depth1", "diag2"]; LOSSES = ["ce", "hinge"]; LAMS = [0.0, 1e-2]; US = [0, 300]
SPLITS, INITS, STEPS, LR, CKPT = 6, 5, 8000, 0.05, (1000, 2000, 4000, 8000)
NREAL = 31  # bias + 30 real features; noise columns start here


def theta_of(model, P):
    return P if model == "depth1" else P[:, 0] * P[:, 1]


def grad_theta(loss, X, y, th):
    z = y * (X @ th)
    if loss == "ce":
        r = 1 / (1 + np.exp(np.clip(z, -50, 50)))
    else:
        r = (z < 1.0).astype(float)
    return -(X * (y * r)[:, None]).mean(0)


def train(model, loss, lam, X, y, rng):
    d = X.shape[1]
    P = rng.standard_normal(d) if model == "depth1" else rng.standard_normal((d, 2))
    out = {}
    for t in range(1, STEPS + 1):
        g = grad_theta(loss, X, y, theta_of(model, P))
        if model == "depth1":
            G = g
        else:
            G = np.stack([g * P[:, 1], g * P[:, 0]], axis=1)
        P = P - LR * (G + 2 * lam * P)
        if t in CKPT:
            out[t] = theta_of(model, P).copy()
    return out


def share(th):
    return float((th[NREAL:] ** 2).sum() / (th ** 2).sum())


def cell_runs(model, loss, lam, u, splits=SPLITS, inits=INITS):
    X0, y = data(); acc = {t: [] for t in CKPT}; sh = {t: [] for t in CKPT}; tracc = []
    for s in range(splits):
        rng = np.random.default_rng(10_000 + s)
        noise = rng.standard_normal((X0.shape[0], u))
        Xf = np.hstack([np.ones((X0.shape[0], 1)), X0, noise])
        idx = rng.permutation(X0.shape[0]); tr, te = idx[:NTRAIN], idx[NTRAIN:]
        for i in range(inits):
            th = train(model, loss, lam, Xf[tr], y[tr], np.random.default_rng(349_000 + 100 * s + i))
            for t in CKPT:
                acc[t].append(float(np.mean(np.sign(Xf[te] @ th[t]) == y[te])))
                sh[t].append(share(th[t]) if u > 0 else 0.0)
            tracc.append(float(np.mean(np.sign(Xf[tr] @ th[STEPS]) == y[tr])))
    return {"acc": {str(t): acc[t] for t in CKPT}, "share": {str(t): sh[t] for t in CKPT}, "train_acc": tracc}


def check():
    t0 = time.time(); r = cell_runs("diag2", "hinge", 0.0, 300, splits=1, inits=1)
    print(json.dumps({"seconds_one_run": time.time() - t0, "finite": bool(np.isfinite(r["share"]["8000"][0])),
                      "train_acc": r["train_acc"]}, indent=1))


def run():
    res = {"cells": {}}
    for u in US:
        for model in MODELS:
            for loss in LOSSES:
                for lam in LAMS:
                    k = f"{model}_{loss}_{lam}_{u}"; res["cells"][k] = cell_runs(model, loss, lam, u)
                    c = res["cells"][k]
                    print(k, np.mean(c["acc"]["8000"]), np.mean(c["share"]["8000"]), np.mean(c["train_acc"]), flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    m = lambda k, f, t="8000": float(np.mean(c[k][f][t]))
    S = {k: m(k, "share") for k in c if k.endswith("_300")}; A = {k: m(k, "acc") for k in c}
    sh = lambda mo, lo, la: S[f"{mo}_{lo}_{la}_300"]; ac = lambda mo, lo, la: A[f"{mo}_{lo}_{la}_300"]
    lower = [sh(mo, "hinge", 0.0) < sh(mo, "ce", 0.0) for mo in MODELS]
    v1 = "HELD" if all(lower) else ("BROKEN" if not any(lower) else "NEITHER")
    traj = [m("depth1_ce_0.0_300", "share", str(t)) for t in CKPT]
    mono = all(traj[i + 1] < traj[i] for i in range(3)); rise = traj[-1] > traj[0]
    v2 = "HELD" if (mono and traj[0] - traj[-1] >= 0.02) else ("BROKEN" if rise else "NEITHER")
    d3 = abs(sh("depth1", "hinge", 0.01) - sh("depth1", "ce", 0.01))
    v3 = "HELD" if d3 <= 0.05 else "BROKEN"
    agree = [(sh(mo, "hinge", 0.0) < sh(mo, "ce", 0.0)) == (ac(mo, "hinge", 0.0) > ac(mo, "ce", 0.0)) for mo in MODELS]
    v4 = "HELD" if all(agree) else "BROKEN"
    res.update(verdicts={"H349.1": v1, "H349.2": v2, "H349.3": v3, "H349.4": v4},
               share300=S, acc=A, ce_depth1_share_traj=traj, d3=d3,
               train_acc={k: float(np.mean(c[k]["train_acc"])) for k in c})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "share300", "acc", "ce_depth1_share_traj", "d3", "train_acc"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
