"""Spike 127 (pre-registered in SPIKE_127_REPORT.md): are the fixed points of the iterated local-Chow flow the
minimum circuit's hyperplanes? Pure first-layer flow driven by the fixed label correlation, no readout, no residual.

  python -m experiments.spike127 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike103 as S103
from experiments import spike124 as S124

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike127_raw"
OUT = ROOT / "experiments" / "results" / "spike127.json"
n, K, M, SEEDS = 6, 64, 8, 10
STEPS, ETA = 2000, 0.05
XS = S124.XS


def flow(p, Y, C):
    """W_j <- W_j + ETA * unit-normalised local Chow vector (sign(W2_j) fixed at init); norms kept."""
    W = np.concatenate([p["W1"], p["b1"][:, :, None]], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    q = {k: v.copy() for k, v in p.items()}
    for _ in range(STEPS):
        q["W1"], q["b1"] = W[:, :, :n], W[:, :, n]
        lc = S124.local_chow(q, Y, C)
        W = W + ETA * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
        W = W / np.maximum(np.linalg.norm(W, axis=2, keepdims=True), 1e-12) * nrm
    q["W1"], q["b1"] = W[:, :, :n], W[:, :, n]
    return q


def hidden(p):
    return np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :])


def lock(H, circs):
    return max(float(np.mean([S103._corrs(H, np.array(u)).max() for u in cc])) for cc in circs)


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = S103.tasks(); circ = json.loads((S103.RAW / "circuits.json").read_text())
    occ = json.loads((S36.RAW / "occam_n6.json").read_text()); occ = [o for o in occ if o["cost"] == 3][:len(TK)]
    Y, C = S124.labels(TK); p0 = S124.init(len(Y), 12_700)
    pf = flow(p0, Y, C)
    out_f, fit_f = S124.train(pf, Y, C, first_layer=False)
    out_full, fit_full = S124.train(p0, Y, C)
    H0, Hf = hidden(p0), hidden(pf)
    pfull = S124.train.__wrapped__ if hasattr(S124.train, "__wrapped__") else None
    Th = S36.ntk(n, "tanh"); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        if not circ[i]:
            continue
        mis = circ[(i + 1) % len(TK)] or circ[(i + 2) % len(TK)]
        held = np.array([not (c >> x) & 1 for x in range(K)])
        kp = S36.kpred(Th, n, f, c)[held]; pm = np.array(o["preds"], float).mean(0)[held]
        op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        for j in range(SEEDS):
            b = i * SEEDS + j
            rows.append({"task": i, "lock_init": lock(H0[b], circ[i]), "lock_flow": lock(Hf[b], circ[i]), "lock_flow_mis": lock(Hf[b], mis),
                         "fit_flow": bool(fit_f[b]), "occam_flow": float((out_f[b][held] == op).mean()), "kernel_flow": float((out_f[b][held] == kp).mean()),
                         "fit_full": bool(fit_full[b]), "occam_full": float((out_full[b][held] == op).mean()), "kernel_full": float((out_full[b][held] == kp).mean())})
    (RAW / "rows.json").write_text(json.dumps(rows)); print("rows", len(rows), "fit flow", float(fit_f.mean()))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    med = lambda k, rs=R: float(np.median([r[k] for r in rs]))
    F = [r for r in R if r["fit_flow"]]
    res = {"n": len(R), "median_lock_init": med("lock_init"), "median_lock_flow": med("lock_flow"), "median_lock_flow_mismatched": med("lock_flow_mis"),
           "fit_rate_flow": len(F) / len(R), "occam_flow_fitted": float(np.mean([r["occam_flow"] for r in F])) if F else None,
           "occam_full_same_nets": float(np.mean([r["occam_full"] for r in F])) if F else None,
           "pull_flow_fitted": float(np.mean([r["occam_flow"] - r["kernel_flow"] for r in F])) if F else None,
           "pull_full_same_nets": float(np.mean([r["occam_full"] - r["kernel_full"] for r in F])) if F else None}
    spec = float(np.median([r["lock_flow"] - r["lock_flow_mis"] for r in R]))
    res["median_specificity"] = spec
    tri = lambda v, hi, lo: "NO VERDICT" if v is None else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    d3 = None if res["occam_flow_fitted"] is None else res["occam_flow_fitted"] - res["occam_full_same_nets"]
    res["verdicts"] = {"H127.1": tri(res["median_lock_flow"], 0.85, 0.6), "H127.2": tri(spec, 0.15, 0.0),
                       "H127.3": "NO VERDICT" if d3 is None or len(F) < 100 else "HELD" if d3 >= -0.02 else "BROKEN" if d3 <= -0.08 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
