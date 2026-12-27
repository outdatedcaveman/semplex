"""Spike 298: L1 pressure on output weights vs minimal live width (follows Spike 296).

Reuses the frozen task list and statistics of experiments/spike296.py.
python -m experiments.spike298 run L1   -> experiments/results/spike298_l1_{L1}.json
python -m experiments.spike298 analyse  -> experiments/results/spike298.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments.spike296 import H, INIT, LR, M, SEEDS, STEPS, cell_stats, tasks

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES = ROOT / "experiments" / "results"
U = 4
CELLS = [0.001, 0.003]


def path(l1):
    return RES / f"spike298_l1_{l1:g}.json"


def run(l1):
    tk = tasks()
    n = M + U
    rows = np.array([[1.0 if (r >> j) & 1 else -1.0 for j in range(n)] for r in range(1 << n)])
    xidx = np.arange(1 << n) & ((1 << M) - 1)
    runs = [(f, w, s) for (f, w) in tk for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (f >> int(x)) & 1 else -1.0 for x in xidx] for f, w, s in runs])
    rng = np.random.default_rng(29600 + U)  # same initialisation as Spike 296, u = 4
    W1 = rng.normal(0, INIT, (R, H, n)); b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H)); b2 = np.zeros(R)
    init_inert = np.linalg.norm(W1[:, :, M:], axis=2)
    init_rel = np.linalg.norm(W1[:, :, :M], axis=2)
    NR = rows.shape[0]
    for _ in range(STEPS):
        Z = np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :]
        Hh = np.tanh(Z)
        out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
        err = (out - T) / NR
        gW2 = np.einsum("rn,rnh->rh", err, Hh) + l1 * np.sign(W2); gb2 = err.sum(axis=1)
        dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
        gW1 = np.einsum("rnh,ni->rhi", dZ, rows); gb1 = dZ.sum(axis=1)
        W1 -= LR * gW1; b1 -= LR * gb1; W2 -= LR * gW2; b2 -= LR * gb2
    Hh = np.tanh(np.einsum("rhi,ni->rnh", W1, rows) + b1[:, None, :])
    out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
    fin_inert = np.linalg.norm(W1[:, :, M:], axis=2)
    fin_rel = np.linalg.norm(W1[:, :, :M], axis=2)
    res = []
    for r, (f, w, s) in enumerate(runs):
        live = []
        for i in range(H):
            Ha = Hh[r].copy(); Ha[:, i] = Ha[:, i].mean()
            live.append(bool(np.any(np.sign(Ha @ W2[r] + b2[r]) != np.sign(out[r]))))
        res.append({"task": f, "w_star": w, "seed": s, "converged": bool(np.all(np.sign(out[r]) == T[r])),
                    "live": live, "live_width": int(sum(live)),
                    "init_inert": init_inert[r].tolist(), "init_rel": init_rel[r].tolist(),
                    "fin_inert": fin_inert[r].tolist(), "fin_rel": fin_rel[r].tolist(),
                    "abs_w2": np.abs(W2[r]).tolist()})
    path(l1).write_text(json.dumps({"l1": l1, "u": U, "runs": res}, indent=0))


def analyse():
    cells = {}
    for l1 in CELLS:
        p = path(l1)
        if p.exists():
            d = json.loads(p.read_text())
            st = cell_stats(d)
            conv = [x for x in d["runs"] if x["converged"]]
            st["frac_live_below_wstar"] = float(np.mean([x["live_width"] < x["w_star"] for x in conv])) if conv else None
            st["frac_converged"] = len(conv) / len(d["runs"])
            cells[f"l1_{l1:g}"] = st
    c1 = cells.get("l1_0.001", {}); c3 = cells.get("l1_0.003", {})
    if not c1 or c1.get("n_conv", 0) < c1.get("n", 1) / 2:
        v1 = "NO VERDICT"
    else:
        fr = c1["frac_live_eq_wstar"]
        v1 = "HELD" if fr >= 0.70 else "BROKEN" if fr <= 0.576 else "NEITHER"
    if not c3:
        v2 = "NO VERDICT"
    else:
        fc, below = c3["frac_converged"], c3.get("frac_live_below_wstar")
        if fc < 0.70 or (below is not None and below >= 0.25):
            v2 = "BROKEN"
        elif fc >= 0.90 and below is not None and below <= 0.10:
            v2 = "HELD"
        else:
            v2 = "NEITHER"
    out = {"cells": cells, "baseline_spike296_l0_u4": 0.5757575757575758,
           "verdicts": {"H298.1": v1, "H298.2": v2}}
    (RES / "spike298.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(float(sys.argv[2]))
    else:
        analyse()
