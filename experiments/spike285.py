"""Spike 285: local learning coefficient vs circuit cost on the n = 4 atlas (OC3).

python -m experiments.spike285 run   -> experiments/results/spike285.json
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments.spike281 import cost_table

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike285.json"
H, LR, STEPS, INIT = 8, 0.05, 30000, 0.05
NNOM, GAMMA, EPS, CHAINS, SGLD_STEPS, BURN = 1000, 100.0, 1e-4, 4, 3000, 1000


def forward(W1, b1, W2, b2, X):
    Z = np.einsum("rhi,ni->rnh", W1, X) + b1[:, None, :]
    Hh = np.tanh(Z)
    out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
    return Hh, out


def loss_grad(W1, b1, W2, b2, X, T):
    Hh, out = forward(W1, b1, W2, b2, X)
    L = ((out - T) ** 2).mean(axis=1) / 2
    err = (out - T) / X.shape[0]
    gW2 = np.einsum("rn,rnh->rh", err, Hh)
    gb2 = err.sum(axis=1)
    dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
    gW1 = np.einsum("rnh,ni->rhi", dZ, X)
    gb1 = dZ.sum(axis=1)
    return L, out, (gW1, gb1, gW2, gb2)


def run():
    table, cost = cost_table()
    tasks = [e["class_rep"] for e in table
             if e["neurons_lo"] == e["neurons_hi"] and e["neurons_hi"] in (1, 3, 4)]
    X = np.array([[1.0 if (x >> j) & 1 else -1.0 for j in range(4)] for x in range(16)])
    T = np.array([[1.0 if (t >> x) & 1 else -1.0 for x in range(16)] for t in tasks])
    R = len(tasks)
    rng = np.random.default_rng(285)
    W1 = rng.normal(0, INIT, (R, H, 4)); b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H)); b2 = np.zeros(R)
    for _ in range(STEPS):
        L, out, (gW1, gb1, gW2, gb2) = loss_grad(W1, b1, W2, b2, X, T)
        W1 -= LR * gW1; b1 -= LR * gb1; W2 -= LR * gW2; b2 -= LR * gb2
    L0, out, _ = loss_grad(W1, b1, W2, b2, X, T)
    pw = (1 << np.arange(16))
    final = ((out > 0).astype(np.int64) * pw).sum(axis=1)
    keep = [i for i in range(R) if final[i] == tasks[i]]
    # SGLD around each kept solution, CHAINS chains per task
    idx = np.repeat(np.array(keep), CHAINS)
    s = [W1[idx].copy(), b1[idx].copy(), W2[idx].copy(), b2[idx].copy()]
    c = [W1[idx].copy(), b1[idx].copy(), W2[idx].copy(), b2[idx].copy()]
    Tk = T[idx]
    nb = NNOM / math.log(NNOM)
    acc = np.zeros(len(idx)); cnt = 0
    for t in range(SGLD_STEPS):
        L, _, g = loss_grad(*s, X, Tk)
        if t >= BURN:
            acc += L; cnt += 1
        for k in range(4):
            drift = -nb * g[k] - GAMMA * (s[k] - c[k])
            s[k] = s[k] + (EPS / 2) * drift + rng.normal(0, math.sqrt(EPS), s[k].shape)
    meanL = acc / cnt
    lam_chain = nb * (meanL - L0[idx])
    lam = lam_chain.reshape(len(keep), CHAINS).mean(axis=1)
    costs = np.array([int(cost[tasks[i]]) for i in keep])
    rho = float(spearmanr(lam, costs).correlation)
    means = {int(k): float(lam[costs == k].mean()) for k in (1, 3, 4) if (costs == k).any()}
    sds = {int(k): float(lam[costs == k].std()) for k in (1, 3, 4) if (costs == k).any()}
    v1 = "HELD" if rho >= 0.8 else "BROKEN" if rho < 0.6 else "NEITHER"
    if all(k in means for k in (1, 3, 4)):
        m1, m3, m4 = means[1], means[3], means[4]
        line3 = m1 + (m4 - m1) * (3 - 1) / (4 - 1)
        resid = abs(m3 - line3) / abs(m4 - m1) if m4 != m1 else float("inf")
        increasing = m1 < m3 < m4
        v2 = ("BROKEN" if (resid > 0.3 or not increasing) else "HELD" if resid <= 0.1 else "NEITHER")
    else:
        resid, increasing, v2 = None, None, "NO VERDICT"
    out = {"config": {"H": H, "lr": LR, "steps": STEPS, "n_nominal": NNOM, "gamma": GAMMA, "eps": EPS,
                      "chains": CHAINS, "sgld_steps": SGLD_STEPS, "burn": BURN},
           "n_tasks": R, "n_kept": len(keep),
           "per_task": [{"task": int(tasks[i]), "cost": int(cost[tasks[i]]), "L_star": float(L0[i]),
                         "llc": float(l)} for i, l in zip(keep, lam)],
           "spearman": rho, "mean_by_cost": means, "sd_by_cost": sds,
           "cost3_residual_frac": resid, "means_increasing": increasing,
           "frac_negative": float(np.mean(lam < 0)),
           "verdicts": {"H285.1": v1, "H285.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("n_tasks", "n_kept", "spearman", "mean_by_cost", "sd_by_cost",
                                          "cost3_residual_frac", "means_increasing", "frac_negative",
                                          "verdicts")}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
