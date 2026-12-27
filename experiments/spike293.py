"""Spike 293: live width and inert weights of trained networks (A9).

python -m experiments.spike293 run   -> experiments/results/spike293.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike293.json"
H, LR, STEPS, INIT, SEEDS, M, U = 8, 0.05, 30000, 0.05, 3, 4, 4
WSTAR = {1: 1, 3: 2, 4: 3}


def run():
    table = json.loads((ROOT / "atlas" / "table_n4.json").read_text())
    tasks = [(e["class_rep"], e["neurons_hi"]) for e in table
             if e["neurons_lo"] == e["neurons_hi"] and e["neurons_hi"] in WSTAR]
    n = M + U
    rows = np.array([[1.0 if (r >> j) & 1 else -1.0 for j in range(n)] for r in range(1 << n)])
    xidx = np.arange(1 << n) & ((1 << M) - 1)
    runs = [(f, c, s) for (f, c) in tasks for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (f >> int(x)) & 1 else -1.0 for x in xidx] for f, c, s in runs])
    rng = np.random.default_rng(293)
    W1 = rng.normal(0, INIT, (R, H, n)); b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H)); b2 = np.zeros(R)
    NR = rows.shape[0]
    for _ in range(STEPS):
        Z = np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :]
        Hh = np.tanh(Z)
        out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
        err = (out - T) / NR
        gW2 = np.einsum("rn,rnh->rh", err, Hh); gb2 = err.sum(axis=1)
        dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
        gW1 = np.einsum("rnh,ni->rhi", dZ, rows); gb1 = dZ.sum(axis=1)
        W1 -= LR * gW1; b1 -= LR * gb1; W2 -= LR * gW2; b2 -= LR * gb2
    Z = np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :]
    Hh = np.tanh(Z)
    out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
    res = []
    for r, (f, c, s) in enumerate(runs):
        conv = bool(np.all(np.sign(out[r]) == T[r]))
        live = []
        for i in range(H):
            Ha = Hh[r].copy(); Ha[:, i] = Ha[:, i].mean()
            o2 = Ha @ W2[r] + b2[r]
            live.append(bool(np.any(np.sign(o2) != np.sign(out[r]))))
        ratios = [float(np.linalg.norm(W1[r, i, M:]) / max(np.linalg.norm(W1[r, i, :M]), 1e-12)) for i in range(H)]
        res.append({"task": int(f), "cost": int(c), "w_star": WSTAR[c], "seed": s, "converged": conv,
                    "live_width": int(sum(live)),
                    "inert_ratio_live": [ratios[i] for i in range(H) if live[i]],
                    "inert_ratio_dead": [ratios[i] for i in range(H) if not live[i]]})
    conv = [x for x in res if x["converged"]]
    f1 = float(np.mean([x["live_width"] == x["w_star"] for x in conv])) if conv else None
    means = {w: float(np.mean([x["live_width"] for x in conv if x["w_star"] == w])) for w in (1, 2, 3)
             if any(x["w_star"] == w for x in conv)}
    mono = all(k in means for k in (1, 2, 3)) and means[1] < means[2] < means[3]
    live_r = [v for x in conv for v in x["inert_ratio_live"]]
    dead_r = [v for x in conv for v in x["inert_ratio_dead"]]
    med_live = float(np.median(live_r)) if live_r else None
    med_dead = float(np.median(dead_r)) if dead_r else None
    v1 = "NO VERDICT" if f1 is None else "HELD" if f1 >= 0.6 else "BROKEN" if f1 <= 0.25 else "NEITHER"
    v2 = "HELD" if mono else "BROKEN"
    v3 = "NO VERDICT" if med_live is None else "HELD" if med_live <= 0.10 else "BROKEN" if med_live >= 0.30 else "NEITHER"
    dist = {}
    for x in conv:
        k = x["live_width"] - x["w_star"]
        dist[k] = dist.get(k, 0) + 1
    out_j = {"config": {"H": H, "lr": LR, "steps": STEPS, "init": INIT, "seeds": SEEDS, "m": M, "u": U},
             "n_runs": R, "n_converged": len(conv), "frac_live_eq_wstar": f1, "mean_live_by_wstar": means,
             "live_minus_wstar_hist": {str(k): v for k, v in sorted(dist.items())},
             "median_inert_ratio_live": med_live, "median_inert_ratio_dead": med_dead, "runs": res,
             "verdicts": {"H293.1": v1, "H293.2": v2, "H293.3": v3}}
    OUT.write_text(json.dumps(out_j, indent=1))
    print(json.dumps({k: v for k, v in out_j.items() if k != "runs"}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
