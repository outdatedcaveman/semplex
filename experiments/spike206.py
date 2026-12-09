"""Spike 206 (pre-registered in SPIKE_206_REPORT.md): do dead ReLU units explain the flow law's ReLU bias?

  python -m experiments.spike206 run | analyse
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike36 as S36
from experiments import spike177 as S177
from experiments import spike185 as S185

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike206_raw"
OUT = ROOT / "experiments" / "results" / "spike206.json"
CELLS = [(5, 16), (6, 16), (5, 32), (6, 32)]  # ReLU cells of Spike 185


def flow_W(n, TK, m, seed, steps=300, eta=0.05, refit=10):
    """Spike 177's flow (ReLU), returning final first-layer weights and per-run outputs."""
    K = 1 << n; XT = np.c_[(2 * S36.pts(n) - 1).astype(float), np.ones(K)]; MS = S177.MS
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(MS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(MS)], float)
    B = len(Y); rng = np.random.default_rng(seed)
    W = np.concatenate([rng.normal(0, 0.5, (B, m, n)), rng.normal(0, 0.5, (B, m, 1))], 2); nrm = np.linalg.norm(W, axis=2, keepdims=True)
    for t in range(steps):
        H, D = S177.act(np.einsum("bhn,xn->bxh", W, XT), "relu")
        if t % refit == 0:
            w, F = S177.readout(H, Y, C); A = w[:, :m]
        F = np.concatenate([H, np.ones((B, K, 1))], 2); p = 1 / (1 + np.exp(-np.clip(np.einsum("bxf,bf->bx", F, w), -30, 30)))
        lc = np.sign(A)[:, :, None] * np.einsum("bx,bxh,xn->bhn", (Y - p) * C, D, XT)
        W = W + eta * lc / np.maximum(np.linalg.norm(lc, axis=2, keepdims=True), 1e-12) * nrm
    H, _ = S177.act(np.einsum("bhn,xn->bxh", W, XT), "relu"); w, F = S177.readout(H, Y, C)
    return np.einsum("bxf,bf->bx", F, w) >= 0, (H.max(1) <= 0)  # dead: inactive on every input


def nets_dead(n, TK, m, seed):
    K = 1 << n; XS = (2 * S36.pts(n) - 1).astype(np.float64); SE = S177.SEEDS
    Y = np.array([[(fn >> x) & 1 for x in range(K)] for fn, _ in TK for _ in range(SE)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SE)], float)
    B = len(Y); rng = np.random.default_rng(seed); lr = 0.03 * math.sqrt(8 / m); osc = 0.5 * math.sqrt(8 / m)
    p = {"W1": rng.normal(0, 0.5, (B, m, n)), "b1": rng.normal(0, 0.5, (B, m)), "W2": rng.normal(0, osc, (B, m)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(3000):
        h, d = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], "relu"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d; g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1); s = t + 1
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** s)) / (np.sqrt(ve[k] / (1 - 0.999 ** s)) + 1e-8) - lr * 0.03 * p[k]
    h, _ = S177.act(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], "relu"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
    fit = (((z >= 0) == Y.astype(bool)) | (C == 0)).all(1)
    return (h.max(1) <= 0), fit


def run():
    RAW.mkdir(parents=True, exist_ok=True); res = {}
    for n, m in CELLS:
        TK, occ = S185.tasks(n, *S185.FRESH); ok = S177.occam_kernel(n, "relu", TK, occ)
        fo, fdead = flow_W(n, TK, m, 18_500 + 10 * n + 1 + m)
        ndead, fit = nets_dead(n, TK, m, 18_550 + 10 * n + 1 + m)   # same seeds as Spike 185's nets
        _, per_pred = S185.per_run_fraction(fo, TK, ok, n)
        D = json.loads((S185.RAW / f"nets_n{n}_relu_m{m}.json").read_text())
        _, per_act = S185.actual(n, "relu", TK, ok, np.array(D["out"]).astype(bool), np.array(D["fit"]))
        MS, SE = S177.MS, S177.SEEDS
        rows = []
        for i in range(len(TK)):
            (pd, ps), (d, s) = per_pred[i], per_act[i]
            rows.append({"flow_dead": float(fdead[i * MS:(i + 1) * MS].mean()), "net_dead": float(ndead[i * SE:(i + 1) * SE].mean()),
                         "bias": (ps / pd - s / d) if pd >= 3 and d >= 3 else None})
        res[f"n{n}_m{m}"] = {"flow_dead": float(fdead.mean()), "net_dead": float(ndead.mean()), "rows": rows}
        print(n, m, res[f"n{n}_m{m}"]["flow_dead"], res[f"n{n}_m{m}"]["net_dead"], flush=True)
    (RAW / "rows.json").write_text(json.dumps(res))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    gap = float(np.mean([v["net_dead"] - v["flow_dead"] for v in R.values()]))
    pairs = [(r["net_dead"] - r["flow_dead"], r["bias"]) for v in R.values() for r in v["rows"] if r["bias"] is not None]
    rho = float(spearmanr([a for a, _ in pairs], [b for _, b in pairs])[0])
    v = {"H206.1": "HELD" if gap >= 0.05 else "BROKEN" if gap <= 0 else "NEITHER", "H206.2": "HELD" if rho >= 0.3 else "BROKEN" if rho <= 0 else "NEITHER"}
    res = {"dead_gap_net_minus_flow": gap, "per_cell": {k: {"flow_dead": v["flow_dead"], "net_dead": v["net_dead"]} for k, v in R.items()},
           "rho_deadgap_bias": rho, "n_tasks": len(pairs), "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
